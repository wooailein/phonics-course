// CDP 回归测试：逐节走完 7 屏，对照 _expect.json 检查 DOM，并捕获 JS 报错
// 用法: node _test.js [w] [h]
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

// 支持用环境变量覆盖；Windows 默认路径只作最后兜底，不写死平台假设
const CHROME = process.env.CHROME_PATH || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const PORT = 9333 + (process.pid % 400);
const DIR = path.resolve('.');
const EXP = JSON.parse(fs.readFileSync(path.join(DIR, '_expect.json'), 'utf8'));

function get(url) {
  return new Promise((res, rej) => {
    http.get(url, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => res(d)); })
      .on('error', rej);
  });
}
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const w = process.argv[2] || '1180', h = process.argv[3] || '820';
  const file = 'file:///' + path.join(DIR, 'index.html').replace(/\\/g, '/');
  const prof = path.join(DIR, '_chrome_profile', 't' + Date.now());
  fs.mkdirSync(prof, { recursive: true });

  const chrome = spawn(CHROME, [
    '--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars',
    '--disable-gpu', '--force-device-scale-factor=1', '--allow-file-access-from-files',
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
    sock.onmessage = ev => {
      const m = JSON.parse(ev.data);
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
          errors.push(`[${tag}] exception: ` + ((d.exception && d.exception.description) || d.text));
        } else if (e.method === 'Log.entryAdded' && e.params.entry.level === 'error') {
          errors.push(`[${tag}] log: ` + e.params.entry.text);
        } else if (e.method === 'Runtime.consoleAPICalled' && e.params.type === 'error') {
          errors.push(`[${tag}] console.error: ` + e.params.args.map(a => a.value || a.description).join(' '));
        }
      });
      events = [];
    }

    await send('Page.enable');
    await send('Runtime.enable');
    await send('Log.enable');
    await send('Emulation.setDeviceMetricsOverride',
      { width: +w, height: +h, deviceScaleFactor: 1, mobile: false });
    await send('Page.navigate', { url: file + '#/home' });
    await sleep(1800);
    drain('boot');

    // 首页地图：22 个节点都该是 data-go
    const home = await ev(`(function(){
      var nd=document.querySelectorAll('#mapBox .nd');
      var go=document.querySelectorAll('#mapBox .nd[data-go]');
      var soon=document.querySelectorAll('#mapBox .nd.soon');
      return {nd:nd.length, go:go.length, soon:soon.length, total:document.getElementById('totalN').textContent};
    })()`);
    console.log('首页地图: 节点', home.nd, '/ 可点', home.go, '/ 未开放', home.soon, '/ 总数', home.total);

    const rows = [];
    for (const E of EXP) {
      await send('Page.navigate', { url: file + '#/l/' + E.id + '/0' });
      await sleep(380);
      const r = await ev(`(function(){
        try{
          var out={id:'${E.id}'};
          var g=function(s){var e=document.querySelector(s);return e?e.textContent:null};
          out.badge=g('#lvBadge'); out.need=g('#warmNeed'); out.h0=g('#h0');
          out.grid=document.querySelectorAll('#grid26 .lb').length;
          out.tease=document.querySelectorAll('#tease .chip').length;
          out.needState=window.__l1.state.need;
          // 屏 1
          window.__l1.go(1);
          var s=document.querySelector('#op1');
          out.opts=s?s.querySelectorAll('.opt').length:0;
          var hl=document.querySelector('#q1 .stim .word s');
          out.hl=hl?hl.textContent:null;
          out.qhead=g('#q1 .qhead span');
          // 屏 2
          window.__l1.go(2);
          out.slots=document.querySelectorAll('#sl .slot').length;
          out.tiles=document.querySelectorAll('#tl .tile').length;
          // 屏 3
          window.__l1.go(3);
          out.picOpts=document.querySelectorAll('#oppic .opt').length;
          // 屏 4
          window.__l1.go(4);
          out.q3Opts=document.querySelectorAll('#op3 .opt').length;
          // 屏 5
          window.__l1.go(5);
          out.rec=document.querySelectorAll('#recBtn').length;
          // 屏 6 结算
          window.__l1.go(6);
          out.tips=document.querySelectorAll('#tips .tip').length;
          out.tipsHtml=(document.getElementById('tips').innerHTML||'').length;
          out.nextBtn=!!document.getElementById('goNext');
          out.stars=g('#st5');
          out.rail=document.querySelectorAll('#rail i').length;
          out.docTitle=document.title;
          window.__l1.go(0);
          return out;
        }catch(e){ return {id:'${E.id}', fatal:e.message+' @ '+(e.stack||'').split('\\n')[1]}; }
      })()`);
      const bad = [];
      if (r.fatal) bad.push('FATAL ' + r.fatal);
      else {
        if (r.badge !== E.badge) bad.push('badge=' + r.badge + '≠' + E.badge);
        if (String(r.need) !== String(E.need)) bad.push('need=' + r.need + '≠' + E.need);
        if (r.needState !== E.need) bad.push('state.need=' + r.needState);
        if (r.grid !== E.grid) bad.push('grid=' + r.grid + '≠' + E.grid);
        if (r.tease !== E.tease) bad.push('tease=' + r.tease + '≠' + E.tease);
        if (r.opts !== 2) bad.push('opts=' + r.opts);
        if (r.hl !== E.hl) bad.push('高亮=' + r.hl + '≠' + E.hl);
        if (!new RegExp('/ ' + E.n1 + ' 题').test(r.qhead || '')) bad.push('题数=' + r.qhead);
        if (r.slots !== r.tiles) bad.push('slots/tiles 不等');
        if (r.picOpts !== 3) bad.push('picOpts=' + r.picOpts);
        if (r.q3Opts !== 2) bad.push('q3Opts=' + r.q3Opts);
        if (r.rec !== 1) bad.push('rec=' + r.rec);
        if (!(r.tips >= 2)) bad.push('tips=' + r.tips);
        if (!r.nextBtn && E.id !== 'u6b') bad.push('缺下一节按钮');
        if (r.nextBtn && E.id === 'u6b') bad.push('末节不该有下一节按钮');
        if (r.rail !== 7) bad.push('rail=' + r.rail);
        if (!/·/.test(r.docTitle || '')) bad.push('title=' + r.docTitle);
      }
      rows.push({ id: E.id, bad });
      drain(E.id);
      console.log((bad.length ? '  ✗ ' : '  ✓ ') + E.id.padEnd(4) + ' ' + E.badge.padEnd(4) +
        'need=' + E.need + ' ' + (bad.length ? bad.join(' | ') : 'ok'));
    }

    console.log('\n=== JS 报错 ===');
    if (errors.length) errors.slice(0, 40).forEach(e => console.log('  ' + e));
    else console.log('  无');

    const fail = rows.filter(r => r.bad.length);
    console.log('\n=== 结论 ===');
    console.log('  通过 ' + (rows.length - fail.length) + '/' + rows.length);
    if (fail.length) process.exitCode = 1;
  } catch (e) {
    console.log('FAIL ' + (e && e.message));
    process.exitCode = 1;
  } finally {
    try { if (sock) sock.close(); } catch (e) {}
    try { chrome.kill(); } catch (e) {}
  }
})();
