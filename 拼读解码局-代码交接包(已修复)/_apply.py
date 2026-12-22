# -*- coding: utf-8 -*-
"""把 _bak/master-v2.raw.html（用户改造版）加工成可上线的 index.html：
   1) 剥离编辑器注入的 <style id="qw-theme">
   2) 修 bug、加 id
   3) 注入 22 节课程数据 + 通用引擎
   4) 路由改为 #/l/<lessonId>/<step>
   可重复运行（每次都从 raw 重新生成）。
"""
import re, os, io, json, sys, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, '_bak', 'master-v2.raw.html')
OUT = os.path.abspath(os.path.join(HERE, '..', 'phonics', 'index.html'))
OUT2 = os.path.join(HERE, 'index.html')

sys.path.insert(0, HERE)
from _content import LESSONS

src = io.open(RAW, encoding='utf-8').read()

# ---------- 1. 剥离主题 ----------
src = re.sub(r'<style id="qw-theme">.*?</style>', '', src, flags=re.S)

def rep(old, new, cnt=1, label=''):
    global src
    assert old in src, '未找到：' + (label or old[:60])
    n = src.count(old)
    assert n == cnt, '出现 %d 次（期望 %d）：%s' % (n, cnt, label or old[:60])
    src = src.replace(old, new)

# ---------- 2. HTML：加 id、补第 7 个进度点 ----------
rep('<div class="brand">拼读<b>解码局</b> <span class="badge">L1</span></div>',
    '<div class="brand">拼读<b>解码局</b> <span class="badge" id="lvBadge">L1</span></div>',
    label='brand')

rep('<div class="rail" id="rail"><i></i><i></i><i></i><i></i><i></i><i></i></div>',
    '<div class="rail" id="rail">' + '<i></i>' * 7 + '</div>',
    label='rail')

rep('<h2>热身：把 26 个字母的<em>工作音</em>唤醒</h2>',
    '<h2 id="h0">热身：把 26 个字母的<em>工作音</em>唤醒</h2>', label='h0')

rep('<p class="sub">点字母 → 听到它的<b>名字</b>，下面亮出它在单词里的<b>工作音</b>。点满 8 个就进入正课。</p>',
    '<p class="sub" id="s0">点字母 → 听到它的<b>名字</b>，下面亮出它在单词里的<b>工作音</b>。点满 8 个就进入正课。</p>',
    label='s0')

rep('<div class="pill">已唤醒 <b id="warmN">0</b> / 8</div>',
    '<div class="pill">已唤醒 <b id="warmN">0</b> / <b id="warmNeed">8</b></div>', label='warmNeed')

rep('<div style="font-size:13px;color:var(--dim);margin-bottom:9px">今天要解决的就是这件事 —— 点一点，听它怎么工作：</div>',
    '<div id="teaseTx" style="font-size:13px;color:var(--dim);margin-bottom:9px">今天要解决的就是这件事 —— 点一点，听它怎么工作：</div>',
    label='teaseTx')

rep('<h2>核心：每个字母都有<em>两个身份</em></h2>',
    '<h2 id="h1">核心：每个字母都有<em>两个身份</em></h2>', label='h1')

rep('<p class="sub">这是很多人发音不准的根源——只记住了「名字」，没记住「工作音」。</p>',
    '<p class="sub" id="s1">这是很多人发音不准的根源——只记住了「名字」，没记住「工作音」。</p>',
    label='s1')

rep('''          <div class="big">B</div>
          <div class="ipa">/biː/</div>
          <div class="tag">身份① <b>名字</b><br>唱字母歌、单独点它时用的</div>
          <button class="play" data-say="B">听名字</button>''',
    '''          <div class="big" id="idA">B</div>
          <div class="ipa" id="idAipa">/biː/</div>
          <div class="tag" id="idAtag">身份① <b>名字</b><br>唱字母歌、单独点它时用的</div>
          <button class="play" id="sayA" data-say="B">听名字</button>''', label='idbox A')

rep('''          <div class="big">b</div>
          <div class="ipa">/b/</div>
          <div class="tag">身份② <b>工作音</b><br>它站在单词里，发「波波」</div>
          <button class="play" data-say="bed">听它工作（bed）</button>''',
    '''          <div class="big" id="idB">b</div>
          <div class="ipa" id="idBipa">/b/</div>
          <div class="tag" id="idBtag">身份② <b>工作音</b><br>它站在单词里，发「波波」</div>
          <button class="play" id="sayB" data-say="bed">听它工作（bed）</button>''', label='idbox B')

# ---------- 3. 数据数组改为可替换 ----------
for name in ['LETTERS', 'Q_ID', 'Q_BUILD', 'Q_PIC', 'Q_EAR', 'READ_TIP']:
    rep('const %s=[' % name, 'let %s=[' % name, label=name)
rep("const READ=['cat','bed','cup'];", "let READ=['cat','bed','cup'];", label='READ')

# ---------- 4. 状态加字段 ----------
rep("let S={step:0,warm:{},ok:0,no:0,coin:0,t0:Date.now(),q1i:0,q1ok:0,q2i:0,qpi:0,q3i:0,q4i:0,fast:false};",
    "let S={step:0,warm:{},ok:0,no:0,coin:0,t0:Date.now(),q1i:0,q1ok:0,q2i:0,qpi:0,q3i:0,q4i:0,fast:false,\n"
    "       need:8,finished:false};", label='S')

# ---------- 5. 热身网格改为可重建 ----------
rep('''const grid=$('#grid26');
LETTERS.forEach(function(L,idx){''',
    '''const grid=$('#grid26');
function buildGrid(chars){
  grid.innerHTML='';
  chars.forEach(function(ch,idx){
    var L=LETTERS.find(function(x){return x[0]===ch});
    if(!L) return;''', label='grid head')

# 热身计数改用格子位置做键：u3c 的 grid 是 o/o/u（去重后只剩 2 个），
# 用字母做键会让 need=3 永远点不满 → 热身死锁、主按钮一直禁用。
rep('  b.dataset.k=L[0];',
    '  b.dataset.k=idx;   /* 用格子位置做键：同一个字母出现两次，各算一次 */',
    label='warm key')

rep('''  grid.appendChild(b);
});''',
    '''  grid.appendChild(b);
  });
}
buildGrid(LETTERS.map(function(x){return x[0]}));''', label='grid tail')

# 8 → S.need
rep("$('#warmN').textContent=Math.min(8,Object.keys(S.warm).length);",
    "$('#warmN').textContent=Math.min(S.need,Object.keys(S.warm).length);", label='warmN')
rep("if(first&&Object.keys(S.warm).length===8){unlock();toastMsg('热身完成，可以开始了')}\n    else if(Object.keys(S.warm).length>8){$('#warmN').textContent=Object.keys(S.warm).length}",
    "if(first&&Object.keys(S.warm).length>=S.need){unlock();toastMsg('热身完成，可以开始了')}\n"
    "    else if(Object.keys(S.warm).length>S.need){$('#warmN').textContent=Object.keys(S.warm).length}",
    label='unlock8')

rep("if(n===0){btn.textContent='开始';btn.disabled=Object.keys(S.warm).length<8}",
    "if(n===0){btn.textContent='开始';btn.disabled=Object.keys(S.warm).length<S.need}", label='go0')

# ---------- 6. 例词胶囊改为可重建 ----------
rep('''/* ============ 例词胶囊 ============ */
(function(){
  var T=[['bed','b'],['sun','s'],['cat','c'],['pig','p'],['gum','g']];
  var html='';
  T.forEach(function(x){
    var L=LETTERS.find(function(y){return y[0]===x[1]});
    html+='<div class="chip" data-w="'+x[0]+'" data-c="'+x[1]+'"><b><s>'+x[1]+'</s>'+x[0].slice(1)+'</b><span>'+L[1]+'</span></div>';
  });
  $('#tease').innerHTML=html;
  $$('#tease .chip').forEach(function(el){
    el.addEventListener('click',function(){
      SFX.tap();
      var L=LETTERS.find(function(y){return y[0]===el.dataset.c});
      say(el.dataset.w,{rate:0.72});
      toastMsg(el.dataset.c+' 在这里发 '+L[3]+' · '+L[1]);
    });
  });
})();''',
    '''/* ============ 例词胶囊（按课程重建） ============ */
/* 数据结构：[词, 高亮串, 中文近似?, IPA?, 高亮起点?]
   中文/IPA 缺省时退化为"该字母的工作音"；oo / sh / 词尾 l 这类必须显式给，
   否则 book 底下会写成 o 的"啊啊"、ship 底下写成 s 的"丝丝"。 */
function buildTease(list){
  var html='';
  (list||[]).forEach(function(x){
    var w=x[0], grp=x[1];
    var hit=LETTERS.find(function(y){return y[0]===grp.charAt(0)})||['','','','',''];
    var lab=(x[2]!==undefined)?x[2]:(hit[1]||'');
    var ipa=(x[3]!==undefined)?x[3]:(hit[3]||'');
    var i=(x.length>4&&typeof x[4]==='number')?x[4]:w.toLowerCase().indexOf(grp.toLowerCase());
    if(i<0)i=0;
    var inner=w.slice(0,i)+'<s>'+w.substr(i,grp.length)+'</s>'+w.slice(i+grp.length);
    html+='<div class="chip" data-w="'+w+'" data-g="'+grp+'" data-lab="'+lab+'" data-ipa="'+ipa+'">'+
          '<b>'+inner+'</b><span>'+lab+'</span></div>';
  });
  $('#tease').innerHTML=html;
  $$('#tease .chip').forEach(function(el){
    el.addEventListener('click',function(){
      SFX.tap();
      say(el.dataset.w,{rate:0.72});
      toastMsg(el.dataset.g+' 在这里读 '+(el.dataset.ipa||'')+' · '+(el.dataset.lab||''));
    });
  });
}
buildTease([['bed','b'],['sun','s'],['cat','c'],['pig','p'],['gum','g']]);''', label='tease')

# ---------- 7. 结算：每节文案 + 只记一次 ----------
rep('''function finish(){
  SFX.level();
  confettiBurst();
  const total=S.ok+S.no;''',
    '''function finish(){
  if(!S.finished){ SFX.level(); confettiBurst(); }
  const total=S.ok+S.no;''', label='finish head')

rep('''  const wrongTips=[];
  $('#tips').innerHTML=
    '<h3>家长 60 秒检查单</h3>'+
    tipRow(ICON.tooth,'<b>V 与 W 别混</b>：V 是上牙轻咬下唇（咬住才会响）；W 是圆唇、牙齿碰不到嘴唇。让孩子摸着自己的嘴唇念 <i>very / west</i>。')+
    tipRow(ICON.nose,'<b>词尾别加"呃"</b>：<i>bad</i> 不要念成 ba-de；<i>cat</i> 不要念成 ca-te。结尾辅音要短促收住。')+
    tipRow(ICON.lips,'<b>M 与 N 收尾</b>：M 收尾时嘴唇要闭住（him），N 收尾时嘴要张着、舌尖抵上牙龈（sun）。')+
    tipRow(ICON.short,'<b>字母名 ≠ 工作音</b>：b 的名字是 /biː/，但在 <i>bed</i> 里只发「波波」/b/。这是很多孩子"听起来像拼音"的根源。')+
    '<h3 style="margin-top:16px">下一节</h3>'+
    '<p style="margin:0;font-size:13.5px;line-height:1.6;color:#C7D6DC">L2 · 短元音 a：<i>cat / bag / hat</i>，开始独立拼读 —— 从"认音"走向"见词能读"。</p>';
  save();
  try{ if(window.PROG) window.PROG.checkin(); }catch(e){}   // 修复：学完一节课也算"今天来过"，不会出现"学完了但树苗还在打哈欠"
  try{ if(window.PROG) window.PROG.lessonDone('l1',{ok:S.ok,no:S.no,step:5}) }catch(e){}
}''',
    '''  const L=LESSON;
  $('#tips').innerHTML=
    '<h3>家长 60 秒检查单</h3>'+
    L.tips.map(function(t){return tipRow(ICON[t[0]]||ICON.lips,t[1])}).join('')+
    '<h3 style="margin-top:16px">下一节</h3>'+
    '<p style="margin:0;font-size:13.5px;line-height:1.6;color:#C7D6DC">'+nextTip(L.id)+'</p>';

  save();
  if(!S.finished){
    S.finished=true;
    try{ if(window.PROG){
      window.PROG.checkin();
      window.PROG.lessonDone(LESSON_ID,{ok:S.ok,no:S.no,step:6});
    } }catch(e){}
  }
}
function nextTip(id){
  var i=-1;
  for(var k=0;k<ORDER.length;k++) if(ORDER[k]===id) i=k;
  if(i<0) return '继续下一节吧。';
  if(i>=ORDER.length-1) return '全部 22 节学完了 —— 接下来可以开始读最简单的英文绘本了。';
  var nx=LESSONS[ORDER[i+1]];
  return nx.badge+' · '+nx.name+'：'+nx.sub0.replace(/<[^>]+>/g,'');
}''', label='finish tips')

# ---------- 8. 路由与对外接口 ----------
rep('''/* ============ 启动 ============ */
go(0);
window.__l1={
  go:go,state:S,
  say:say,
  reset:function(){try{localStorage.removeItem(SAVE_KEY)}catch(e){}location.reload()}
};''',
    '''/* ============ 启动 ============ */
go(0);
window.__l1={
  go:go,state:S,say:say,
  load:loadLesson,restart:restartLesson,
  stopRec:forceStopRec,
  name:function(id){ return (LESSONS[id]||LESSONS.l1).name; },
  ids:ORDER.slice(),
  reset:function(){
    try{ localStorage.removeItem(SAVE_KEY); localStorage.removeItem('phonics_prog_v1'); }catch(e){}
    location.reload();
  }
};''', label='__l1')

rep('''/* ===== 路由 ===== */
(function(){
  "use strict";
  var VIEWS=['home','l1','parent','rules','vowels','notes','card'];
  var titles={home:'我的拼读地图',l1:'L1 字母的两个身份',parent:'家长区',
              rules:'第二课 五条拼读规则',vowels:'第三课 17 个母音',
              notes:'教学法手册',card:'26 字母音口诀卡'};
  function show(k,step){
    if(VIEWS.indexOf(k)<0)k='home';
    [].forEach.call(document.querySelectorAll('.view'),function(v){
      v.classList.toggle('on',v.id==='view-'+k);
    });
    if(k!=='l1'){ try{speechSynthesis.cancel()}catch(e){} }
    document.title=titles[k]+' · 拼读解码局';
    window.scrollTo(0,0);
    if(k==='l1'&&step!==null&&!isNaN(step)&&window.__l1&&window.__l1.go){
      window.__l1.go(Math.max(0,Math.min(5,step)));
    }
  }
  function route(){
    var h=(location.hash||'').replace(/^#[/]?/,'');
    var seg=h.split('/');
    var step=seg.length>1?parseInt(seg[1],10):null;
    show(seg[0]||'home',step);
  }
  window.__nav=show;
  window.addEventListener('hashchange',route);
  if(!location.hash)location.replace('#/home');
  route();
})();''',
    '''/* ===== 路由 ===== */
(function(){
  "use strict";
  var VIEWS=['home','l1','parent','rules','vowels','notes','card'];
  var titles={home:'我的拼读地图',l1:'拼读课',parent:'家长区',
              rules:'第二课 五条拼读规则',vowels:'第三课 17 个母音',
              notes:'教学法手册',card:'26 字母音口诀卡'};
  function show(k){
    if(VIEWS.indexOf(k)<0)k='home';
    [].forEach.call(document.querySelectorAll('.view'),function(v){
      v.classList.toggle('on',v.id==='view-'+k);
    });
    if(k!=='l1'){
      try{speechSynthesis.cancel()}catch(e){}
      try{ window.__l1&&window.__l1.stopRec&&window.__l1.stopRec(); }catch(e){}
    }
    document.title=(titles[k]||'')+' · 拼读解码局';
    window.scrollTo(0,0);
  }
  function route(){
    var h=(location.hash||'').replace(/^#[/]?/,'');
    var seg=h.split('/');

    // #/l/<lessonId>/<step>   以及兼容旧链接 #/l1/<step>
    if(seg[0]==='l' || seg[0]==='l1'){
      var id = seg[0]==='l1' ? 'l1' : (seg[1]||'l1');
      var step = seg[0]==='l1' ? (seg[1]||0) : (seg[2]||0);
      step = parseInt(step,10); if(isNaN(step)) step=0;
      step = Math.max(0,Math.min(6,step));
      show('l1');
      if(window.__l1){
        var changed=window.__l1.load(id);
        if(changed||step===0) window.__l1.restart();
        window.__l1.go(step);
        document.title=window.__l1.name(id)+' · 拼读解码局';
      }
      return;
    }
    show(seg[0]||'home');
  }
  window.__nav=show;
  window.addEventListener('hashchange',route);
  if(!location.hash)location.replace('#/home');
  route();
})();''', label='route')

# 首页卡片：改为 #/l/<id>/<step>
rep("      location.hash='#/'+id+'/'+step;", "      location.hash='#/l/'+id+'/'+step;", label='home card link')

# ---------- 9. 注入课程数据与 loadLesson ----------
lesson_js = []
for L in LESSONS:
    lesson_js.append(json.dumps(L, ensure_ascii=False))

data_block = r'''/* ============ 22 节课程数据（由 _content.py 生成，勿手改） ============ */
const LESSONS={
''' + ',\n'.join("%s:%s" % (L['id'], s) for L, s in zip(LESSONS, lesson_js)) +r'''
};
const ORDER=['l1','u1a','u1b','u1c','u1d','u1e','u2','u3a','u3b','u3c','u3d','u3e','u3f','u4a','u4b','u4c','u4d','u4e','u5a','u5b','u6a','u6b'];
let LESSON_ID='l1';
let LESSON=LESSONS.l1;

/* 字母名字的音标（"名字 vs 工作音"那道题的选项要用） */
const NAME_IPA={a:'eɪ',b:'biː',c:'siː',d:'diː',e:'iː',f:'ef',g:'dʒiː',h:'eɪtʃ',i:'aɪ',j:'dʒeɪ',
  k:'keɪ',l:'el',m:'em',n:'en',o:'əʊ',p:'piː',q:'kjuː',r:'ɑːr',s:'es',t:'tiː',u:'juː',v:'viː',
  w:'ˈdʌbljuː',x:'eks',y:'waɪ',z:'ziː'};
/* 把选项标签压成纯文字，用于"正确答案：…" */
function plainOpt(h){
  return String(h).replace(/<small>[\s\S]*?<\/small>/g,'').replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim();
}

/* 切换到某一节：替换题库 + 文案 + 例词（不动成绩，由路由决定是否重开） */
function loadLesson(id){
  var L=LESSONS[id]; if(!L){ id='l1'; L=LESSONS.l1; }
  var changed = (LESSON_ID!==id);
  LESSON_ID=id; LESSON=L;

  Q_ID=L.q1; Q_BUILD=L.build; Q_PIC=L.pic; Q_EAR=L.ear;
  READ=L.read.map(function(x){return x[0]});
  READ_TIP=L.read;

  $('#lvBadge').textContent=L.badge;
  $('#h0').innerHTML=L.h0;
  $('#s0').innerHTML=L.sub0;
  $('#h1').innerHTML=L.core.h;
  $('#s1').textContent=L.core.sub;
  $('#warmNeed').textContent=L.need;
  $('#idA').textContent=L.core.a;   $('#idAipa').textContent=L.core.aipa;
  $('#idAtag').innerHTML=L.core.atag;
  $('#idB').textContent=L.core.b;   $('#idBipa').textContent=L.core.bipa;
  $('#idBtag').innerHTML=L.core.btag;
  $('#sayA').dataset.say=L.core.asay; $('#sayA').textContent='听 '+L.core.asay;
  $('#sayB').dataset.say=L.core.bsay; $('#sayB').textContent='听它工作（'+L.core.bsay+'）';

  S.need=L.need;                      // 修复：热身"点满 N 个"必须跟本节走，否则非 8 个字母的课永远解锁不了
  buildTease(L.tease);
  if(changed) buildGrid(L.grid);
  return changed;
}

/* 重开本节：清空成绩、重建热身格 */
function restartLesson(){
  S.need=LESSON.need;
  buildGrid(LESSON.grid);
  resetState();
}

/* 清空本轮成绩与热身，避免「再来一次」累计上一次的分数 */
function resetState(){
  S.warm={}; S.ok=0; S.no=0; S.coin=0; S.t0=Date.now();
  S.q1i=0; S.q1ok=0; S.q2i=0; S.qpi=0; S.q3i=0; S.q4i=0;
  S.finished=false; S.step=0;
  $('#warmN').textContent='0';
  $('#warmLast').innerHTML='上次：—';
  $('#btnNext').disabled=true;
  $('#btnNext').textContent='开始';
  $$('#grid26 .lb').forEach(function(b){b.classList.remove('tapped')});
}

/* ============ 数据 ============ */
'''

rep('/* ============ 数据 ============ */\n', data_block, label='data insert')
# 注：data_block 结尾本身重新带了一份同样的 "/* 数据 */" 注释（见 data_block 开头
#     定义处的末尾），所以上面这一次 rep() 换血之后，这行注释并不会消失或重复，
#     后面接着的就是原来紧跟注释的 `const LETTERS=[...]`。
#     这里原来还有一句 src.replace('/* 数据 */\nconst LETTERS=[', 'const LETTERS=[', 1)，
#     想"去掉重复的注释行"，但此时 src 里早已是 `let LETTERS=[`（被前面第 3 步的
#     rep('const %s=[','let %s=[') 改过了），这句 replace 永远匹配不到、静默空操作——
#     是 HANDOFF 里点名要查的"保护机制被绕开"的真实案例，直接删掉，不留死代码。


# ==========================================================================
# 10. 修引擎：写死的题数、丢掉的课程 id、热身解锁条件、结算的下一节
# ==========================================================================

# ---- 10.1 学习记录：每节都要写自己的 id，不能一律记成 l1 ----
rep("try{ if(window.PROG) window.PROG.touch('l1',n) }catch(e){}",
    "try{ if(window.PROG && n>0) window.PROG.touch(LESSON_ID,n) }catch(e){}", label='touch id')

# ---- 10.2 第 1 关的题数写死成 3 ----
rep("else if(n===1){btn.textContent='进入拼读';btn.disabled=S.q1i<3}",
    "else if(n===1){btn.textContent='进入拼读';btn.disabled=S.q1i<Q_ID.length}", label='go q1 len')

rep("""function doneQ1(){ $('#q1').innerHTML='<div class="card" style="text-align:center;padding:22px"><div style="font-size:15px;color:var(--cyan);font-weight:800">这一关完成</div><div style="font-size:13px;color:var(--dim);margin-top:6px">答对 '+S.q1ok+' / 3 · 继续下一关</div></div>'; unlock() }""",
    """function doneQ1(){ $('#q1').innerHTML='<div class="card" style="text-align:center;padding:22px"><div style="font-size:15px;color:var(--cyan);font-weight:800">这一关完成</div><div style="font-size:13px;color:var(--dim);margin-top:6px">答对 '+S.q1ok+' / '+Q_ID.length+' · 继续下一关</div></div>'; unlock() }""",
    label='doneQ1 len')

# ---- 10.3 其余三关的"5 个词 / 5 组 / 3 个" ----
rep("""<div style="font-size:13px;color:var(--dim);margin-top:6px">5 个词都拼出来了</div>""",
    """<div style="font-size:13px;color:var(--dim);margin-top:6px">'+Q_BUILD.length+' 个词都拼出来了</div>""",
    label='q2 done')
rep("""<div style="font-size:13px;color:var(--dim);margin-top:6px">5 组易混词都过了一遍</div>""",
    """<div style="font-size:13px;color:var(--dim);margin-top:6px">'+Q_EAR.length+' 组易混词都过了一遍</div>""",
    label='q3 done')
rep("""<div style="font-size:13px;color:var(--dim);margin-top:6px">3 个词都录过了</div>""",
    """<div style="font-size:13px;color:var(--dim);margin-top:6px">'+READ.length+' 个词都录过了</div>""",
    label='q4 done')

# ---- 10.4 重写 renderQ1：支持子串高亮 + 每题自带选项对 ----
RENDER_Q1_NEW = r'''function renderQ1(){
  const box=$('#q1'), q=Q_ID[S.q1i];
  if(!q){doneQ1();return}
  const lw=q.w.toLowerCase();
  const cw=(q.c||'').toLowerCase();
  let hi=(typeof q.i==='number')?q.i:(cw?lw.indexOf(cw):-1);
  if(hi<0) hi=0;
  const hlen=cw?cw.length:1;
  const wordHTML=
    '<div class="word">'+q.w.slice(0,hi)+'<s>'+q.w.substr(hi,hlen)+'</s>'+q.w.slice(hi+hlen)+'</div>';
  const isSingle=q.w.length===1;
  let o0,o1;
  if(q.o0&&q.o1){ o0=q.o0; o1=q.o1; }
  else{
    const key=cw.charAt(0);
    const snd=(LETTERS.find(function(x){return x[0]===key})||['','','','/?/'])[3]||'/?/';
    o0='/'+(NAME_IPA[key]||'?')+'/<small>名字</small>';
    o1=snd+'<small>工作音</small>';
  }
  box.innerHTML=
    '<div class="qhead"><span>第 '+(S.q1i+1)+' / '+Q_ID.length+' 题</span><span class="prog">'+q.w.toUpperCase()+'</span></div>'+
    '<div class="stim">'+wordHTML+'<div class="zh">'+
      (isSingle?'单独一个字母：这时候用它哪个身份？':'高亮的'+(hlen>1?'字母组合':'字母')+'，在这里发哪个音？')+
    '</div></div>'+
    '<div class="opts" id="op1">'+
      '<button class="opt" data-v="0">'+o0+'</button>'+
      '<button class="opt" data-v="1">'+o1+'</button>'+
    '</div>';
  $$('#op1 .opt').forEach(function(btn){
    btn.addEventListener('click',function(){
      const v=+btn.dataset.v, right=(v===q.ans);
      $$('#op1 .opt').forEach(function(b){b.disabled=true});
      const ansTx=plainOpt(q.ans?o1:o0);
      if(right){SFX.ok();btn.classList.add('ok');burstStar(btn);S.ok++;S.coin+=2;say(q.w)}
      else{SFX.no();btn.classList.add('no');$$('#op1 .opt')[q.ans].classList.add('ok');S.no++}
      explain(right,(right?'<b>对。</b>':'正确答案：<b>'+ansTx+'</b>。')+q.tip,function(){
        S.q1i++;S.q1ok+=right?1:0;
        renderQ1();
      },right?7:10);
    });
  });
}'''

m = re.search(r'function renderQ1\(\)\{.*?\n\}\n(?=function doneQ1)', src, re.S)
assert m, '未找到 renderQ1'
pass
src = src[:m.start()] + RENDER_Q1_NEW + '\n' + src[m.end():]

# ---- 10.5 拼读答对后的解析条：4 秒太短，孩子读不完「单词 + 音标 + 意思」----
rep("""            renderQ2();
          },4);""",
    """            renderQ2();
          },6);""", label='q2 explain secs')

# ---- 10.5b 结算屏：底部「再来一次」降为描边，主操作只剩页内「去下一节」 ----
rep("  else {btn.textContent='再来一次';btn.disabled=false}",
    "  else {btn.textContent='再来一次';btn.disabled=false}\n"
    "  btn.classList.toggle('sub', n===6);   /* 结算屏：主操作是页内「去下一节」 */",
    label='sub btn class')

rep('</head>',
    '<style>#view-l1 .dock .btn.sub{background:transparent;border:1px solid var(--line);'
    'color:var(--dim);box-shadow:none}</style>\n</head>',
    label='sub btn css')

# ---- 10.6 结算页：给出「去下一节」，别让孩子自己找 ----
rep("""    '<h3 style="margin-top:16px">下一节</h3>'+
    '<p style="margin:0;font-size:13.5px;line-height:1.6;color:#C7D6DC">'+nextTip(L.id)+'</p>';""",
    """    '<h3 style="margin-top:16px">下一节</h3>'+
    '<p style="margin:0;font-size:13.5px;line-height:1.6;color:#C7D6DC">'+nextTip(L.id)+'</p>'+
    nextBtnHTML(L.id);

  const gn=$('#goNext');
  if(gn) gn.addEventListener('click',function(){
    SFX.tap();
    const i=ORDER.indexOf(LESSON_ID);
    location.hash='#/l/'+(ORDER[i+1]||ORDER[i])+'/0';
  });""",
    label='finish next btn')

rep("""function nextTip(id){""",
    """function nextBtnHTML(id){
  var i=ORDER.indexOf(id);
  if(i<0||i>=ORDER.length-1) return '';
  var nx=LESSONS[ORDER[i+1]];
  return '<button class="btn" id="goNext" style="margin-top:14px;width:100%">去下一节 · '+nx.badge+' '+nx.name+' →</button>';
}
function nextTip(id){""", label='nextBtnHTML')


# ==========================================================================
# 10.7 老设备（iOS ≤ 13）缺 Emoji 12+ 字形 → 渲染成豆腐块
# ==========================================================================
# 现象：首页「再学 2 节就能长成「盆栽」」前面显示两个方框。
# 原因：🪴 是 Emoji 13.0（2020），旧 iPadOS 根本没有这个字形。
# 同类字符还有 🪑🪓🪚🟢🟤🪀🪁（Emoji 12.0），散落在字母格与看图选词里。
# 对策：① 伙伴改成「参数化生长的树」（内联 SVG，不依赖表情字体）
#       ② 其余字符在数据层换成老字符；末尾再做一次全局兜底 + 断言

# ---- 成长树：一棵真的会长的树 ----
# size 0-4 → 株高 / 分枝数 / 叶片数
# deco 0-3 → 无 · 花苞 · 盛开 · 结果
# 全部几何写死在数组里，不用随机数：每次重新渲染必须一模一样，否则会闪。
# 成长树的绘制代码单独放 _plant.js：页面和 App 图标共用同一份，改形态只改一个地方
PLANT_JS = io.open(os.path.join(HERE, '_plant.js'), encoding='utf-8').read()

rep("  /* 课程地图：22 节。play=1 表示这节课已经能玩 */",
    PLANT_JS + "\n  /* 课程地图：22 节。play=1 表示这节课已经能玩 */",
    label='注入成长树')

# 伙伴图标：从「5 张静态图 + 后缀花」换成按 size/deco 实时生成
rep("""    var gw=P.growth();
    var MOOD_SUF={new:'',fresh:'',tired:'💤',sleep:'😴'};
    var ico=gw.sizeIco;
    if(gw.mood==='sleep'||gw.mood==='tired') ico+=MOOD_SUF[gw.mood];
    else if(gw.deco>0) ico+=gw.decoIco;
    $('#partnerIco').textContent=ico;""",
    """    var gw=P.growth();
    var MOOD_SUF={new:'',fresh:'',tired:'💤',sleep:'😴'};
    var ico=plantSVG(gw.size,gw.deco);
    if(gw.mood==='sleep'||gw.mood==='tired') ico+='<b class="pmood">'+MOOD_SUF[gw.mood]+'</b>';
    $('#partnerIco').innerHTML=ico;""",
    label='伙伴改成成长树')

# 下一阶段预览：同样用树，只是用下一档的 size
rep("$('#npIco').textContent=gw.nextPreview.ico;",
    "$('#npIco').innerHTML=plantSVG(gw.nextPreview.size,gw.nextPreview.deco);",
    label='预览用成长树')

rep("        ico: SIZE_ICO[size+1] + (deco>0?DECO_ICO[deco]:''),",
    "        size: size+1, deco: deco,",
    label='nextPreview 带 size/deco')

# ---- 成长面板：点伙伴那棵树放大看，面板里能回放完整的生长过程 ----
rep('  <div class="hm-scroll">\n    <p class="say" id="say"></p>',
    '''    <div class="sheet" id="growSheet">
      <div class="in">
        <button class="close" id="btnGrowClose">✕</button>
        <h3 id="growTitle">你的学习树</h3>
        <p class="bsub" id="growSub"></p>
        <div class="gstage" id="growStage"></div>
        <div class="gcap" id="growCap"></div>
        <button class="gbtn" id="btnPlayGrow" type="button">看它怎么长大的</button>
      </div>
    </div>

    <div class="hm-scroll">
    <p class="say" id="say"></p>''',
    label='成长面板 HTML')

# deco 有三档，不能一律说"长出果实"：2 档只是开花，说成果实孩子会等着摘
rep("""    if(gw.deco>0 && gw.sizeNext) sub+=' · 平均 '+gw.avgStar.toFixed(1)+' 星，长出了果实';""",
    """    if(gw.deco>0) sub+=' · 平均 '+gw.avgStar.toFixed(1)+' 星，'+
      (['','冒花苞了','开花了','结果了'][gw.deco]||'');""",
    label='deco 文案分档')

rep("""  $('#badgeSheet').addEventListener('click',function(e){ if(e.target.id==='badgeSheet')$('#badgeSheet').classList.remove('on'); });""",
    """  $('#badgeSheet').addEventListener('click',function(e){ if(e.target.id==='badgeSheet')$('#badgeSheet').classList.remove('on'); });

  /* 成长树：点图标放大看；面板里回放「树苗→长高→分叉→开花→结果」 */
  $('#partnerIco').addEventListener('click',function(e){ e.stopPropagation(); if(window.SFX)window.SFX.tap(); plantOpen(); });
  $('#btnGrowClose').addEventListener('click',function(){ if(window.SFX)window.SFX.tap(); plantClose(); });
  $('#growSheet').addEventListener('click',function(e){ if(e.target.id==='growSheet')plantClose(); });
  $('#btnPlayGrow').addEventListener('click',function(){
    if(window.SFX)window.SFX.tap();
    var btn=this, running=plantPlay();
    btn.textContent=running?'停止':'看它怎么长大的';
    if(running){
      var t=setInterval(function(){
        if(!_growTimer){ clearInterval(t); btn.textContent='再看一遍'; }
      },380);
    }
  });""",
    label='成长面板交互')

# 成长面板与树图标的样式
rep('</head>',
    '<style>'
    '#view-home .partner-ico{position:relative;cursor:pointer;-webkit-tap-highlight-color:transparent;font-size:44px;'
    'display:flex;align-items:center;justify-content:center;width:50px;height:50px}'
    '#view-home .partner-ico:active{transform:scale(.94)}'
    # 注入的样式在 </head> 最末，会盖掉原文件里的小屏媒体查询，这里补一份
    '@media (max-width:640px){#view-home .partner-ico{font-size:34px;width:40px;height:40px}}'
    '#view-home .pmood{position:absolute;right:-5px;top:-6px;font-style:normal;font-size:12px;line-height:1.2;'
    'background:#0F2130;border-radius:7px;padding:0 2px}'
    # .partner-next 自带 display:inline-flex，会把 hidden 属性压掉：
    # 满级时 nextPreview 为 null，只设 hidden 藏不住，占位文案会一直露在外面
    '#view-home .partner-next[hidden]{display:none!important}'
    '#view-home .gstage{display:grid;place-items:center;height:250px;margin:10px 0 2px;'
    'background:radial-gradient(ellipse at 50% 88%,rgba(54,214,166,.13),transparent 64%)}'
    '#view-home .gstage svg{width:212px;height:254px}'
    '#view-home .gstage.pop svg{animation:gpop .52s cubic-bezier(.2,.9,.3,1.2)}'
    '@keyframes gpop{0%{transform:scale(.88) translateY(6px);opacity:.35}100%{transform:none;opacity:1}}'
    '#view-home .gcap{text-align:center;font-size:13px;font-weight:800;color:var(--cyan);min-height:20px}'
    '#view-home .gbtn{width:100%;margin-top:14px;padding:13px 16px;border-radius:13px;cursor:pointer;'
    'font:inherit;font-size:14px;font-weight:800;color:#062420;border:0;'
    'background:linear-gradient(180deg,#5BF0E0,#2ECDBE);box-shadow:0 6px 18px rgba(46,205,190,.28)}'
    '#view-home .gbtn:active{transform:scale(.98)}'
    '</style>\n</head>',
    label='成长面板样式')


# ==========================================================================
# 10.8 学习记录备份 / 主屏图标 / 版本号
# ==========================================================================

# ---- 备份与恢复：记录只在本机，换设备、换网址就丢，必须能搬走 ----
rep('  <div class="dgr">',
    '''  <h2>备份与恢复</h2>
  <div class="bk">
    <p class="bkhint">学习记录只存在<b>这台设备</b>上：换 iPad、换网址（尤其 http 改 https）、或在设置里清理网站数据，都会丢。建议每周导出一次，存到备忘录或微信收藏里。</p>
    <div class="bkrow">
      <button class="bkbtn" id="btnExport" type="button">导出记录</button>
      <button class="bkbtn" id="btnImport" type="button">导入记录</button>
    </div>
    <textarea id="bkArea" spellcheck="false" hidden placeholder="把之前导出的整段内容粘贴到这里，再点「确认导入」"></textarea>
    <div class="bkrow" id="bkOps" hidden>
      <button class="bkbtn pri" id="btnDoImport" type="button" hidden>确认导入</button>
      <button class="bkbtn pri" id="btnCopy" type="button" hidden>复制</button>
      <button class="bkbtn" id="btnBkCancel" type="button" hidden>取消</button>
      <span class="bkmsg" id="bkMsg"></span>
    </div>
  </div>

  <div class="dgr">''',
    label='备份区 HTML')

rep('  <div class="dgr">\n    <button id="btnReset">清空这台设备上的学习记录</button>\n  </div>',
    '  <div class="dgr">\n    <button id="btnReset">清空这台设备上的学习记录</button>\n'
    '    <p class="ver" id="verLine"></p>\n  </div>',
    label='版本号占位')

rep('</body>',
    '''<script>
/* 家长区附加功能：导出/导入学习记录 + 版本号
   独立脚本，不动原有家长区逻辑；也不用原生 prompt/confirm/alert。 */
(function(){
  "use strict";
  var KEY='phonics_prog_v1';
  var area=document.getElementById('bkArea');
  var ops=document.getElementById('bkOps');
  var msg=document.getElementById('bkMsg');
  var bDo=document.getElementById('btnDoImport');
  var bCopy=document.getElementById('btnCopy');
  var bCancel=document.getElementById('btnBkCancel');
  if(!area) return;

  function say(t,ok){ msg.textContent=t; msg.className='bkmsg '+(ok?'ok':'no'); }
  function reset(){
    area.hidden=true; ops.hidden=true; area.value='';
    bDo.hidden=true; bCopy.hidden=true; bCancel.hidden=true; msg.textContent='';
  }

  document.getElementById('btnExport').addEventListener('click',function(){
    var raw='';
    try{ raw=localStorage.getItem(KEY)||''; }catch(e){}
    if(!raw){ ops.hidden=false; bCancel.hidden=false; say('还没有学习记录可以导出',false); return; }
    try{ raw=JSON.stringify(JSON.parse(raw),null,1); }catch(e){}
    area.value=raw; area.hidden=false; ops.hidden=false;
    bCopy.hidden=false; bDo.hidden=true; bCancel.hidden=false;
    say('已导出 '+(raw.length/1024).toFixed(1)+' KB，点「复制」存到别处',true);
  });

  document.getElementById('btnImport').addEventListener('click',function(){
    area.value=''; area.hidden=false; ops.hidden=false;
    bDo.hidden=false; bCopy.hidden=true; bCancel.hidden=false;
    say('把导出的内容整段粘贴进来，再点「确认导入」',true);
  });

  bCancel.addEventListener('click',reset);

  bCopy.addEventListener('click',function(){
    var t=area;
    t.hidden=false; t.focus(); t.select();
    var done=false;
    try{ done=document.execCommand('copy'); }catch(e){}
    if(done){ say('已复制到剪贴板',true); return; }
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(t.value).then(function(){ say('已复制到剪贴板',true); },
        function(){ say('复制失败，请长按文本全选后手动复制',false); });
      return;
    }
    say('复制失败，请长按文本全选后手动复制',false);
  });

  bDo.addEventListener('click',function(){
    var txt=(area.value||'').trim();
    if(!txt){ say('粘贴框是空的',false); return; }
    var data;
    try{ data=JSON.parse(txt); }catch(e){ say('这段内容不是有效记录（解析失败）',false); return; }
    if(!data||typeof data!=='object'||(!data.lessons&&!data.days)){
      say('这段内容不像是本课程的学习记录',false); return;
    }
    var n=0,k,ls=data.lessons||{};
    for(k in ls){ if(ls[k]&&ls[k].done)n++; }
    if(this.dataset.armed!=='1'){
      this.dataset.armed='1';
      this.textContent='再点一次覆盖导入（'+n+' 节）';
      var self=this;
      setTimeout(function(){ self.dataset.armed=''; self.textContent='确认导入'; },5000);
      return;
    }
    try{
      localStorage.setItem(KEY,JSON.stringify(data));
      say('导入成功，正在刷新…',true);
      setTimeout(function(){ location.reload(); },600);
    }catch(e){ say('写入失败：浏览器不允许保存数据',false); }
  });

  var ver=document.getElementById('verLine');
  if(ver) ver.textContent='__BUILD__';
})();
</script>
</body>''',
    label='备份脚本')

rep('</head>',
    '<style>'
    '#view-parent .bk{margin-top:4px}'
    '#view-parent .bkhint{font-size:12px;line-height:1.7;color:var(--dim);margin:0 0 10px}'
    '#view-parent .bkhint b{color:var(--amber)}'
    '#view-parent .bkrow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:8px}'
    '#view-parent .bkbtn{font:inherit;font-size:12.5px;font-weight:700;color:var(--ink);'
    'background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:9px 14px;cursor:pointer}'
    '#view-parent .bkbtn:active{transform:scale(.97)}'
    '#view-parent .bkbtn.pri{background:rgba(57,225,212,.14);border-color:rgba(57,225,212,.45);color:var(--cyan)}'
    '#view-parent #bkArea{width:100%;height:110px;margin-top:9px;padding:10px 11px;box-sizing:border-box;'
    'border-radius:11px;border:1px solid var(--line);background:#0A1322;color:var(--ink);'
    'font:12px/1.5 ui-monospace,Menlo,Consolas,monospace;resize:vertical;-webkit-user-select:text!important}'
    '#view-parent .bkmsg{font-size:12px;line-height:1.5}'
    '#view-parent .bkmsg.ok{color:var(--cyan)}'
    '#view-parent .bkmsg.no{color:var(--amber)}'
    '#view-parent .ver{margin:14px 0 0;font-size:11px;color:var(--dim);opacity:.75;letter-spacing:.3px}'
    '</style>\n</head>',
    label='备份区样式')

# 主屏图标 + manifest：没有 apple-touch-icon 时 iOS 会拿页面截图当图标，缩小后很糊
rep('<meta name="theme-color" content="#0C1626">',
    '<meta name="theme-color" content="#0C1626">\n'
    '<link rel="apple-touch-icon" sizes="180x180" href="icon-180.png">\n'
    '<link rel="manifest" href="manifest.webmanifest">',
    label='主屏图标与 manifest')

# 26 字母格上的两个 Emoji 12.0 图标
rep("['k','咳咳','同 c','/k/','🪁']", "['k','咳咳','同 c','/k/','🎈']", label='k 图标')
rep("['y','耶耶','起音像「衣」','/j/','🪀']", "['y','耶耶','起音像「衣」','/j/','🌀']", label='y 图标')

# 颜色题改用色块：🔴🔵 在老设备上是圆、换成 CSS 圆后四个选项形状完全一致，
# 孩子只能靠颜色区分 —— 这才是这道题想考的。
rep('</head>',
    '<style>.opt .sw{display:inline-block;width:.82em;height:.82em;border-radius:50%;'
    'vertical-align:-.04em;box-shadow:inset 0 0 0 2px rgba(255,255,255,.22)}</style>\n</head>',
    label='色块样式')

# 全局兜底：任何遗漏的 Emoji 12+ 都换成老字符，最后断言一个不剩
EMOJI_FIX = {
    '🪴': '🌱', '🪀': '🌀', '🪁': '🎈', '🪑': '💺',
    '🪓': '🔨', '🪚': '✂️', '🟢': '💚', '🟤': '🌰',
}
for _a, _b in EMOJI_FIX.items():
    if _a in src:
        print('  兜底替换 %s -> %s ×%d' % (_a, _b, src.count(_a)))
        src = src.replace(_a, _b)
_left = [c for c in EMOJI_FIX if c in src]
assert not _left, '仍残留缺字形 emoji：%r' % _left


# ==========================================================================
# 11. 课程地图：22 节全部可玩；地图按钮改成「课内快速换课」面板
# ==========================================================================

# 11.1 首页地图：原本只有 L1 一个 play:1，其余 21 个写着"还在做"
n_play = src.count('play:0')
assert n_play == 21, 'play:0 出现 %d 次（期望 21）' % n_play
src = src.replace('play:0', 'play:1')

# 11.2 课内那张 sheet 原来是一份手抄的静态目录（还写着"正在学"），改成按 ORDER 动态生成
OLD_SHEET = """/* ============ 课程地图 ============ */
const MAP=[
 ['单元 0 · 先搞清概念',['字母名 ≠ 字母音（L1 · 本节）']],
 ['单元 1 · 26 个字母音口诀',['A–E','F–J','K–O','P–T','U–Z']],
 ['单元 2 · 四个双读字母',['L M N R 的字首 / 字尾']],
 ['单元 3 · 第二课 五条拼读规则',['规则 1 词尾 e 不发音','规则 2 母音 + r','规则 3 oo 的两种读法','规则 4 au ou aw ow','规则 5 th ch sh ph ng nk','第三课 17 个母音 + 重音弱读']],
 ['单元 4 · 五个短元音 + CVC',['短元音 a：cat bag hat','短元音 e：bed pen ten','短元音 i：pig sit big','短元音 o：hot dog box','短元音 u：cup bus sun']],
 ['单元 5 · 辅音连缀',['bl cl fl gr','st sp nd mp']],
 ['单元 6 · 高频词',['sight words ① ','sight words ②']]
];
(function(){
  let html='',idx=0;
  MAP.forEach(function(u){
    html+='<div class="unit"><div class="uh">'+u[0]+'</div><ol>';
    u[1].forEach(function(t){
      idx++;
      const now=idx===1;
      html+='<li class="'+(now?'now':'')+'"><i>'+(now?'▶':idx)+'</i><span>'+t+(now?'　（正在学）':'')+'</span></li>';
    });
    html+='</ol></div>';
  });
  $('#mapList').innerHTML=html;
})();
$('#btnMap').addEventListener('click',function(){
  if(window.__nav){location.hash='#/home';return}
  $('#sheet').classList.add('on');
});"""

NEW_SHEET = """/* ============ 课程地图（课内快速换课） ============ */
const MAPGROUPS=[
 ['单元 0 · 先搞清一件事',['l1']],
 ['单元 1 · 26 个字母音口诀',['u1a','u1b','u1c','u1d','u1e']],
 ['单元 2 · 四个双读字母',['u2']],
 ['单元 3 · 五条拼读规则',['u3a','u3b','u3c','u3d','u3e','u3f']],
 ['单元 4 · 五个短元音',['u4a','u4b','u4c','u4d','u4e']],
 ['单元 5 · 辅音连缀',['u5a','u5b']],
 ['单元 6 · 高频词',['u6a','u6b']]
];
function renderMapList(){
  let html='';
  MAPGROUPS.forEach(function(u){
    html+='<div class="unit"><div class="uh">'+u[0]+'</div><ol>';
    u[1].forEach(function(id){
      const L=LESSONS[id]; if(!L) return;
      let r=null; try{ r=window.PROG?window.PROG.get(id):null }catch(e){}
      const done=!!(r&&r.done);
      const now=(id===LESSON_ID);
      const tag=now?'正在学':(done?'已学完 '+P_starStr(r.stars):'');
      html+='<li class="'+(now?'now':'')+'" data-go="'+id+'" style="cursor:pointer">'+
              '<i>'+(now?'▶':L.badge.replace('L',''))+'</i>'+
              '<span>'+L.name+(tag?'　（'+tag+'）':'')+'</span></li>';
    });
    html+='</ol></div>';
  });
  $('#mapList').innerHTML=html;
}
function P_starStr(n){ let s=''; for(let i=0;i<3;i++) s+= i<n?'★':'☆'; return s }
renderMapList();
$('#mapList').addEventListener('click',function(e){
  const li=e.target.closest?e.target.closest('li[data-go]'):null;
  if(!li) return;
  SFX.tap();
  $('#sheet').classList.remove('on');
  location.hash='#/l/'+li.getAttribute('data-go')+'/0';
});
$('#btnMap').addEventListener('click',function(){
  SFX.tap();
  renderMapList();
  $('#sheet').classList.add('on');
});"""

rep(OLD_SHEET, NEW_SHEET, label='sheet map')

# sheet 顶部补一个"回到拼读地图"的出口（用内联样式，避免撞 .back 的两种定义）
rep("""    <p class="sub" style="margin:6px 0 0">标准顺序：音 → 拼 → 读 → 用。每节 8–10 分钟。</p>
    <div id="mapList"></div>""",
    """    <p class="sub" style="margin:6px 0 0">标准顺序：音 → 拼 → 读 → 用。每节 8–10 分钟。</p>
    <a href="#/home" id="mapToHome" style="display:inline-block;margin:9px 0 0;font-size:13px;color:var(--cyan);text-decoration:none;font-weight:800">← 回到我的拼读地图</a>
    <div id="mapList"></div>""",
    label='sheet home link')



# ---- 版本号：家长区底部一眼看出 iPad 上跑的是不是最新那一版 ----
_BUILD = '版本 v%s · %d 节 · 构建于 %s' % (
    datetime.datetime.now().strftime('%Y.%m.%d'),
    len(LESSONS),
    datetime.datetime.now().strftime('%m-%d %H:%M'),
)
n_build = src.count('__BUILD__')
assert n_build == 1, '版本号占位异常：出现 %d 次（期望 1 次），和其它补丁统一用 rep() 的严格校验标准' % n_build
src = src.replace('__BUILD__', _BUILD)

io.open(OUT, 'w', encoding='utf-8').write(src)
io.open(OUT2, 'w', encoding='utf-8').write(src)
print('wrote', OUT, os.path.getsize(OUT), 'bytes')
print('wrote', OUT2, os.path.getsize(OUT2), 'bytes')
print('lessons', len(LESSONS))
