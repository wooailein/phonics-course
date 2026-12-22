// 预置进度后截图：首页伙伴行 / 成长面板 / 8 帧成长序列
// 用法: node _shootstate.js [doneCount] [stars]
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const http = require('http');

const CHROME = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe';
const PORT = 9333 + (process.pid % 400);
const get = url => new Promise((res, rej) => {
  http.get(url, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => res(d)); })
    .on('error', rej);
});
const sleep = ms => new Promise(r => setTimeout(r, ms));

const DONE = process.argv[2] || '16';
const STARS = process.argv[3] || '3';

(async () => {
  const url = process.env.TARGET_URL;
  if (!url) { console.error('缺 TARGET_URL'); process.exit(1); }
  const dir = path.resolve('.');
  const prof = path.join(dir, '_chrome_profile', 'sh' + Date.now());
  fs.mkdirSync(prof, { recursive: true });
  const shotDir = path.join(dir, '_shots');
  fs.mkdirSync(shotDir, { recursive: true });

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
    const shot = async name => {
      // 关掉入场动画，避免截到 translateY(40px) 的起始帧
      await ev2("document.querySelectorAll('.screen,.card,.lesson,.partner').forEach(function(e){e.style.transform='none';e.style.animation='none';e.style.opacity=1;}); 1");
      const r = await send('Page.captureScreenshot', { format: 'png' });
      const o = path.join(shotDir, name);
      fs.writeFileSync(o, Buffer.from(r.result.data, 'base64'));
      console.log('SHOT', name, (fs.statSync(o).size / 1024).toFixed(1) + 'KB');
    };

    await send('Page.enable');
    await send('Page.navigate', { url });
    await sleep(2000);

    await ev2(`(function(){
      var ids=['l1','u1a','u1b','u1c','u1d','u1e','u2','u3a','u3b','u3c','u3d','u3e','u3f','u4a','u4b','u4c'];
      var n=${DONE}, st=${STARS};
      var d={v:1,days:{},lessons:{},best:0,freeze:1};
      ids.slice(0,n).forEach(function(k){d.lessons[k]={ok:9,no:0,total:9,stars:st,n:1,step:6,done:1}});
      localStorage.setItem('phonics_prog_v1',JSON.stringify(d));
      return 'seeded '+n;
    })()`);
    // 只改 hash 不会重载文档，必须带一个变化的查询串，否则页面还是空进度那一版
    await send('Page.navigate', { url: url + '?_=' + Date.now() + '#/home' });
    await sleep(1800);
    await shot('s-home.png');

    console.log('growth:', await ev2("JSON.stringify(window.PROG.growth())"));

    // 成长面板
    await ev2("document.getElementById('partnerIco').click(); 1");
    await sleep(450);
    await shot('s-panel.png');
  } catch (e) {
    console.error('FAIL', e.message);
    process.exitCode = 1;
  } finally {
    chrome.kill();
  }
})();
