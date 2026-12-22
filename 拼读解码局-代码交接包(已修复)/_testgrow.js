// 验证成长回放：点开面板 → 点「看它怎么长大的」→ 每秒读一次状态
// 用法: TARGET_URL=file:///... node _testgrow.js
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

// 支持用环境变量覆盖；Windows 默认路径只作最后兜底，不写死平台假设
const CHROME = process.env.CHROME_PATH || 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const PORT = 9333 + (process.pid % 400);
const get = url => new Promise((res, rej) => {
  http.get(url, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => res(d)); })
    .on('error', rej);
});
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const url = process.env.TARGET_URL;
  if (!url) { console.error('缺 TARGET_URL'); process.exit(1); }
  const dir = path.resolve('.');
  const prof = path.join(dir, '_chrome_profile', 'grow' + Date.now());
  fs.mkdirSync(prof, { recursive: true });

  const chrome = spawn(CHROME, [
    '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
    '--force-device-scale-factor=1', '--allow-file-access-from-files',
    '--remote-debugging-port=' + PORT, '--user-data-dir=' + prof,
    '--window-size=1180,820', 'about:blank'
  ], { stdio: 'ignore' });

  try {
    let tabs = null;
    for (let i = 0; i < 60; i++) {
      try { tabs = JSON.parse(await get('http://127.0.0.1:' + PORT + '/json')); break; }
      catch (e) { await sleep(200); }
    }
    if (!tabs) throw new Error('chrome 没起来');
    const page = tabs.find(t => t.type === 'page');
    const sock = new WebSocket(page.webSocketDebuggerUrl);
    await new Promise((res, rej) => { sock.onopen = res; sock.onerror = rej; });

    let id = 0; const pending = new Map();
    sock.onmessage = ev => {
      const m = JSON.parse(ev.data);
      if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
    };
    const send = (method, params = {}) => new Promise(res => {
      const myId = ++id; pending.set(myId, res);
      sock.send(JSON.stringify({ id: myId, method, params }));
    });
    const ev2 = async expr => {
      const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
      if (r.result && r.result.exceptionDetails) return 'ERR ' + JSON.stringify(r.result.exceptionDetails.text);
      return r.result && r.result.result ? r.result.result.value : undefined;
    };

    await send('Page.enable');
    await send('Page.navigate', { url });
    await sleep(2200);

    // 种进度：16 节满星 → 大树 + 结果
    await ev2(`(function(){
      var ids=['l1','u1a','u1b','u1c','u1d','u1e','u2','u3a','u3b','u3c','u3d','u3e','u3f','u4a','u4b','u4c'];
      var d={v:1,days:{},lessons:{},best:0,freeze:1};
      ids.forEach(function(k){d.lessons[k]={ok:9,no:0,total:9,stars:3,n:1,step:6,done:1}});
      localStorage.setItem('phonics_prog_v1',JSON.stringify(d));
      return 'seeded';
    })()`);

    const read = `(function(){
      var cap=document.getElementById('growCap');
      var svg=document.querySelector('#growStage svg');
      var on=document.getElementById('growSheet').classList.contains('on');
      return JSON.stringify({on:on,cap:cap?cap.textContent:'',svg:!!svg,
        ratio:svg?Math.round(svg.getBoundingClientRect().width):0});
    })()`;

    console.log('未打开:', await ev2(read));

    await ev2("document.getElementById('partnerIco').click(); 'opened'");
    await sleep(300);
    console.log('打开后:', await ev2(read));

    await ev2("document.getElementById('btnPlayGrow').click(); 'playing'");
    for (let i = 0; i < 7; i++) {
      await sleep(800);
      console.log('t=' + ((i + 1) * 0.8).toFixed(1) + 's', await ev2(read));
    }
    await sleep(900);
    console.log('结束:', await ev2(read));
    console.log('按钮:', await ev2("document.getElementById('btnPlayGrow').textContent"));
  } catch (e) {
    console.error('FAIL', e.message);
    process.exitCode = 1;
  } finally {
    chrome.kill();
  }
})();
