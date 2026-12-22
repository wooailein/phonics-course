// CDP 交互测试：真点一节课走到底，检查计分 / 学习记录 / 打卡 / 首页状态
// 用法: node _test2.js <lessonId>
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

// 支持用环境变量覆盖；Windows 默认路径只作最后兜底，不写死平台假设
const CHROME = process.env.CHROME_PATH || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const PORT = 9333 + (process.pid % 400);
const DIR = path.resolve('.');

function get(url) {
  return new Promise((res, rej) => {
    http.get(url, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => res(d)); })
      .on('error', rej);
  });
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const LID = process.argv[2] || 'u4a';
  const w = '1180', h = '820';
  const file = 'file:///' + path.join(DIR, 'index.html').replace(/\\/g, '/');
  const prof = path.join(DIR, '_chrome_profile', 'i' + Date.now());
  fs.mkdirSync(prof, { recursive: true });

  const chrome = spawn(CHROME, [
    '--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars',
    '--disable-gpu', '--force-device-scale-factor=1', '--allow-file-access-from-files',
    '--autoplay-policy=no-user-gesture-required',
    '--remote-debugging-port=' + PORT, '--user-data-dir=' + prof,
    '--window-size=' + w + ',' + h, 'about:blank'
  ], { stdio: 'ignore' });

  let sock = null;
  const errors = [];
  try {
    let tabs = null;
    for (let i = 0; i < 60; i++) {
      try { tabs = JSON.parse(await get('http://127.0.0.1:' + PORT + '/json')); break; }
      catch (e) { await sleep(200); }
    }
    if (!tabs) throw new Error('chrome 没起来');
    const page = tabs.find(t => t.type === 'page');
    sock = new WebSocket(page.webSocketDebuggerUrl);
    await new Promise((res, rej) => { sock.onopen = res; sock.onerror = rej; });

    let id = 0;
    const pending = new Map();
    let events = [];
    sock.onmessage = e => {
      const m = JSON.parse(e.data);
      if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
      else if (m.method) events.push(m);
    };
    const send = (method, params = {}) => new Promise(res => {
      const myId = ++id;
      pending.set(myId, res);
      sock.send(JSON.stringify({ id: myId, method, params }));
    });
    const ev = async (expr, awaitP) => {
      const r = await send('Runtime.evaluate',
        { expression: expr, returnByValue: true, awaitPromise: !!awaitP, userGesture: true });
      if (r.result && r.result.exceptionDetails) {
        const d = r.result.exceptionDetails;
        return { __err: (d.exception && d.exception.description) || d.text };
      }
      return r.result && r.result.result ? r.result.result.value : undefined;
    };
    function drain(tag) {
      events.forEach(e => {
        if (e.method === 'Runtime.exceptionThrown') {
          const d = e.params.exceptionDetails;
          errors.push(`[${tag}] ` + ((d.exception && d.exception.description) || d.text));
        } else if (e.method === 'Runtime.consoleAPICalled' && e.params.type === 'error') {
          errors.push(`[${tag}] console.error: ` + e.params.args.map(a => a.value || a.description).join(' '));
        }
      });
      events = [];
    }
    const click = async sel => {
      const r = await ev(`(function(){var e=document.querySelector(${JSON.stringify(sel)});if(!e)return 'NO';e.click();return 'OK'})()`);
      if (r !== 'OK') throw new Error('点不到 ' + sel + ' → ' + r);
    };
    const state = async () => ev(`(function(){var s=window.__l1.state;
      return {step:s.step,ok:s.ok,no:s.no,coin:s.coin,q1:s.q1i,q2:s.q2i,pi:s.qpi,q3:s.q3i,q4:s.q4i,need:s.need}})()`);

    await send('Page.enable');
    await send('Runtime.enable');
    await send('Emulation.setDeviceMetricsOverride',
      { width: +w, height: +h, deviceScaleFactor: 1, mobile: false });
    await send('Page.navigate', { url: file + '#/l/' + LID + '/0' });
    await sleep(1600);
    drain('boot');

    const s0 = await state();
    console.log(`== ${LID}  need=${s0.need}`);
    console.log('  初始：按钮禁用', await ev(`document.getElementById('btnNext').disabled`),
      '| 已建记录', await ev(`Object.keys(JSON.parse(localStorage.getItem('phonics_prog_v1')||'{}').lessons||{}).join(',')||'(空)'`));

    // ---- 0 热身 ----
    for (let i = 0; i < s0.need; i++) await click(`#grid26 .lb:nth-child(${i + 1})`);
    await sleep(120);
    console.log('  热身满：按钮禁用', await ev(`document.getElementById('btnNext').disabled`),
      '| 计数', await ev(`document.getElementById('warmN').textContent+'/'+document.getElementById('warmNeed').textContent`));

    // ---- 1 双身份：先故意点错一题，验证纠错与解析 ----
    await click('#btnNext');
    await click('#op1 .opt:nth-child(1)');
    await sleep(120);
    let e1 = await ev(`(function(){
      var ex=document.getElementById('expl');
      return {on:ex.classList.contains('on'), cls:ex.className,
              tx:ex.textContent.slice(0,80),
              marked:document.querySelectorAll('#op1 .opt.ok').length,
              btn:(document.getElementById('explBtn')||{}).textContent};
    })()`);
    console.log('  答题反馈：', JSON.stringify(e1));
    if (await ev(`!!document.getElementById('explBtn')`)) await click('#explBtn');
    await sleep(120);

    // ---- 走完全部关卡 ----
    let stalled = null;
    for (let guard = 0; guard < 60; guard++) {
      const st = await state();
      const dis = await ev(`document.getElementById('btnNext').disabled`);
      if (!dis) { if (st.step >= 6) break; await click('#btnNext'); await sleep(150); continue; }
      if (st.step === 1) await click('#op1 .opt:nth-child(2)');
      else if (st.step === 2) {
        const ids = await ev(`[].map.call(document.querySelectorAll('#tl .tile:not(.gone)'),function(t){return +t.dataset.id}).sort(function(a,b){return a-b})`);
        for (const k of ids) { await click(`#tl .tile[data-id="${k}"]`); await sleep(30); }
      } else if (st.step === 3) await click('#oppic .opt[data-ok="1"]');
      else if (st.step === 4) await click('#op3 .opt:nth-child(1)');
      else if (st.step === 5) {
        await click('#recBtn'); await sleep(650);
        const okRate = await ev(`!document.querySelector('#rate button').disabled`);
        if (!okRate) { stalled = '麦克风未回落到手动评价'; break; }
        await click('#rate button[data-r="2"]'); await sleep(1000); continue;
      }
      await sleep(80);
      if (await ev(`!!document.getElementById('explBtn')`)) { await click('#explBtn'); await sleep(110); }
    }
    console.log('  终局 state：', JSON.stringify(await state()), stalled ? ('停住：' + stalled) : '');

    const fin = await ev(`(function(){
      var D=JSON.parse(localStorage.getItem('phonics_prog_v1')||'{}');
      var t=new Date(); var k=t.getFullYear()+'-'+('0'+(t.getMonth()+1)).slice(-2)+'-'+('0'+t.getDate()).slice(-2);
      return {lessonKeys:Object.keys(D.lessons||{}), rec:D.lessons&&D.lessons['${LID}'],
              checkedToday:!!(D.days&&D.days[k]),
              tips:document.querySelectorAll('#tips .tip').length,
              nextBtn:!!document.getElementById('goNext'),
              nextTx:(document.getElementById('goNext')||{}).textContent||'',
              starHTML:document.getElementById('st5').innerHTML,
              coin:document.getElementById('tCoin').textContent};
    })()`);
    console.log('  结算：', JSON.stringify(fin));
    drain('finish');

    // ---- 首页 ----
    await ev(`location.hash='#/home'`);
    await sleep(700);
    console.log('  首页：', JSON.stringify(await ev(`(function(){
      var nds=document.querySelectorAll('#mapBox .nd');
      var d=[].filter.call(nds,function(n){return n.classList.contains('done')});
      var pl=[].filter.call(nds,function(n){return n.classList.contains('play')});
      return {done:d.length, doneTx:d[0]?d[0].querySelector('.st').textContent:null,
              play:pl.length, playTx:pl[0]?pl[0].querySelector('.st').textContent:null,
              progress:document.getElementById('doneN').textContent+'/'+document.getElementById('totalN').textContent,
              today:document.getElementById('todayTx').textContent};
    })()`)));
    drain('home');

    // ---- 课内地图面板 ----
    await ev(`location.hash='#/l/${LID}/0'`);
    await sleep(400);
    await click('#btnMap');
    await sleep(200);
    console.log('  课内面板：', JSON.stringify(await ev(`(function(){
      var s=document.getElementById('sheet');
      var li=s.querySelectorAll('#mapList li');
      return {on:s.classList.contains('on'), items:li.length, now:!!s.querySelector('#mapList li.now'),
              homeLink:!!document.getElementById('mapToHome')};
    })()`)));
    if (await ev(`!!document.getElementById('mapToHome')`)) { await click('#mapToHome'); await sleep(300); }
    console.log('  点「回到地图」后 hash：', await ev(`location.hash`));
    drain('sheet');

    console.log('\n=== JS 报错 ===');
    if (errors.length) errors.forEach(e => console.log('  ' + e));
    else console.log('  无');
  } catch (e) {
    console.log('FAIL ' + (e && e.message));
    process.exitCode = 1;
  } finally {
    try { if (sock) sock.close(); } catch (e) {}
    try { chrome.kill(); } catch (e) {}
  }
})();
