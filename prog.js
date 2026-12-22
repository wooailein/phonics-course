/* 学习记录 + 打卡（单机，localStorage）
   暴露 window.PROG，供课程地图、L1 等视图共用。
   数据结构：
   {
     v:1,
     days:{ '2026-11-30':1, ... },           // 签到过的日期
     lessons:{ l1:{ok,total,stars,step,n,done,last} },
     best:0,                                  // 历史最长连续
     freeze:1                                 // 剩余补签次数
   }
*/
(function(){
  "use strict";
  var KEY='phonics_prog_v1';
  var D=null;

  function today(){ var d=new Date(); d.setHours(0,0,0,0); return d; }
  function key(d){ return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2); }
  function shift(d,n){ var x=new Date(d.getTime()); x.setDate(x.getDate()+n); return x; }

  function load(){
    try{
      D=JSON.parse(localStorage.getItem(KEY)||'null');
    }catch(e){ D=null; }
    if(!D||typeof D!=='object'){
      D={v:1,days:{},lessons:{},best:0,freeze:1};
    }
    if(!D.days) D.days={};
    if(!D.lessons) D.lessons={};
    if(typeof D.best!=='number') D.best=0;
    if(typeof D.freeze!=='number') D.freeze=1;
    return D;
  }
  function save(){
    try{ localStorage.setItem(KEY,JSON.stringify(D)); }catch(e){}
  }
  function emit(){
    try{ window.dispatchEvent(new Event('prog')); }catch(e){}
  }

  /* 连续天数：从今天（今天没签则从昨天）往前数 */
  function streakNow(){
    var d=today();
    if(!D.days[key(d)]) d=shift(d,-1);
    var n=0;
    while(D.days[key(d)]){ n++; d=shift(d,-1); if(n>3650)break; }
    return n;
  }

  function info(){
    var cur=streakNow();
    var y=key(shift(today(),-1));
    var db=key(shift(today(),-2));
    var canFreeze = D.freeze>0 && !D.days[y] && !!D.days[db];
    return {cur:cur,best:Math.max(D.best,cur),canFreeze:canFreeze};
  }

  var PROG={
    init:function(){ load(); },

    didToday:function(){ load(); return !!D.days[key(today())]; },

    checkin:function(){
      load();
      var k=key(today()), fresh=false;
      if(!D.days[k]){ D.days[k]=1; fresh=true; }
      var cur=streakNow();
      if(cur>D.best) D.best=cur;
      /* 每连续 7 天送 1 次补签，最多存 3 次 */
      if(fresh && cur>0 && cur%7===0 && D.freeze<3) D.freeze++;
      save();
      if(fresh) emit();
      return {fresh:fresh, cur:cur};
    },

    useFreeze:function(){
      load();
      var y=key(shift(today(),-1)), db=key(shift(today(),-2));
      if(D.freeze<=0 || D.days[y] || !D.days[db]) return false;
      D.days[y]=1; D.freeze--;
      var cur=streakNow();
      if(cur>D.best) D.best=cur;
      save(); emit();
      return true;
    },

    info:function(){ load(); return info(); },
    streakInfo:function(){ load(); return info(); },

    recent:function(n){
      load();
      var out=[], t=key(today());
      for(var i=n-1;i>=0;i--){
        var k=key(shift(today(),-i));
        out.push({key:k,on:!!D.days[k],today:k===t});
      }
      return out;
    },

    get:function(id){
      load();
      return D.lessons[id]||null;
    },

    stats:function(){
      load();
      var done=0,stars=0;
      for(var k in D.lessons){
        if(D.lessons[k]&&D.lessons[k].done){ done++; stars+=D.lessons[k].stars||0; }
      }
      return {done:done,stars:stars};
    },

    starStr:function(n){
      var s='';
      for(var i=0;i<3;i++) s+= i<n?'★':'☆';
      return s;
    },

    /* 一节课结束：记录成绩（取历史最好星级） */
    lessonDone:function(id,r){
      load();
      var l=D.lessons[id]||{};
      var ok=r.ok||0, no=r.no||0, total=ok+no;
      var acc=total?ok/total:0;
      var star=acc>=0.9?3:(acc>=0.7?2:1);
      l.ok=ok; l.no=no; l.total=total;
      l.stars=Math.max(l.stars||0,star);
      l.n=(l.n||0)+1;
      l.step=(typeof r.step==='number')?r.step:l.step||0;
      l.done=1;
      l.last=key(today());
      D.lessons[id]=l;
      save(); emit();
      return l;
    },

    /* 学到哪一屏（用于断点续学） */
    touch:function(id,step){
      load();
      var l=D.lessons[id]||{};
      l.step=step;
      l.last=key(today());
      D.lessons[id]=l;
      save();
    },

    reset:function(){
      try{ localStorage.removeItem(KEY); }catch(e){}
      load(); emit();
    }
  };

  load();
  window.PROG=PROG;
})();
