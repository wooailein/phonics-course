/* ============================================================
   成长树（页面与 App 图标共用这一份，改形态只改这里）
   size 0-4 → 株高 / 分枝层数 / 叶片密度
   deco 0-3 → 无 · 花苞 · 盛开 · 结果
   所有几何写死在数组里，不用随机数：每次渲染必须一模一样，否则会闪。
   ============================================================ */

/* 一片叶子：从 (x,y) 长出，朝 rot 方向 */
function _leaf(x,y,len,w,rot,fill){
  return '<path d="M0 0C'+w+' '+(-len*0.30)+' '+w+' '+(-len*0.72)+' 0 '+(-len)+
         'C'+(-w)+' '+(-len*0.72)+' '+(-w)+' '+(-len*0.30)+' 0 0Z" fill="'+fill+
         '" transform="translate('+x+' '+y+') rotate('+rot+')"/>';
}

/* 一簇叶子：六片，朝不同角度摊开，深浅交替才有体积感 */
function _cluster(x,y,sc,dir){
  var base = dir>0 ? 6 : -6, out='', i;
  var ang=[-64,-34,-6,22,52], rad=[0.86,1,1.04,0.96,0.8];
  for(i=0;i<5;i++){
    out+=_leaf(x,y,10.4*sc*rad[i],3.6*sc*rad[i],
               base+(dir>0?ang[i]:-ang[i]),
               (i%2)?'#4CAF50':'#2E8B45');
  }
  /* 压一片高光叶，模拟叠叶受光 */
  out+=_leaf(x+dir*1.2,y-0.8,9.0*sc,3.1*sc, base+(dir>0?-14:14), '#66C86E');
  return out;
}

/* 一朵五瓣花 */
function _bloom(x,y,r,deep){
  var p='', i;
  for(i=0;i<5;i++){
    p+='<ellipse cx="0" cy="'+(-r*0.56)+'" rx="'+(r*0.50)+'" ry="'+(r*0.60)+
       '" fill="'+(deep?'#F06FA8':'#F8AECB')+'" transform="rotate('+(i*72)+')"/>';
  }
  return '<g transform="translate('+x+' '+y+')">'+p+
         '<circle r="'+(r*0.34)+'" fill="#FFC93C"/>'+
         '<circle cx="'+(r*0.10)+'" cy="'+(-r*0.12)+'" r="'+(r*0.12)+'" fill="#FFE9A8"/></g>';
}

/* 一颗果实：带高光和一小段果柄 */
function _berry(x,y,r){
  return '<g transform="translate('+x+' '+y+')">'+
    '<path d="M0 '+(-r)+'q'+(r*0.28)+' '+(-r*0.66)+' '+(r*0.62)+' '+(-r*0.08)+
    '" stroke="#2E8B45" stroke-width="'+(r*0.28)+'" fill="none" stroke-linecap="round"/>'+
    '<circle r="'+r+'" fill="#D9442F"/>'+
    '<circle cx="'+(-r*0.30)+'" cy="'+(-r*0.34)+'" r="'+(r*0.30)+'" fill="#FF9B7E" opacity=".9"/>'+
    '<circle cx="'+(r*0.26)+'" cy="'+(r*0.22)+'" r="'+(r*0.22)+'" fill="#7A1F13" opacity=".25"/>'+
    '</g>';
}

var _TRUNK_H=[34,50,64,76,86];
var _TRUNK_W=[3.0,3.3,3.6,3.9,4.2];

/* [需要的 size, 挂点高度(占树干的 0-1), 方向, 横长, 上抬, 粗细]
   用比例而不是绝对高度——树在长高，绝对高度会让枝条跑到树顶外面去。
   分叉从 size=2 才开始：size=1 这一档应该只是「长高了、叶子多一对」，
   提前分叉会让第 2 帧看着像第 3 帧。 */
var _BRANCH=[
  [2,0.66,-1,17,-10,1.6],[2,0.66,1,17,-10,1.6],
  [3,0.50,-1,22,-12,1.8],[3,0.50,1,22,-12,1.8],
  [4,0.34,-1,25,-11,1.7],[4,0.34,1,25,-11,1.7],
  [4,0.20,-1,21,-10,1.5],[4,0.20,1,21,-10,1.5],
  [4,0.84,-1,15, -9,1.4],[4,0.84,1,15, -9,1.4]
];

function plantSVG(size,deco){
  size=Math.max(0,Math.min(4,size|0));
  deco=Math.max(0,Math.min(3,deco|0));

  var GY=112, H=_TRUNK_H[size], TW=_TRUNK_W[size], topY=GY-H, s='', i, b;

  /* 地面投影 */
  s+='<ellipse cx="50" cy="'+(GY+1.5)+'" rx="'+(10+size*3.2)+'" ry="2.4" fill="#000" opacity=".15"/>';

  /* 树干：底部粗、往上收；右缘压一条暗边当受光方向 */
  s+='<path d="M'+(50-TW)+' '+GY+
     'Q'+(50-TW*0.92)+' '+(GY-H*0.52)+' '+(50-TW*0.28)+' '+topY+
     'L'+(50+TW*0.28)+' '+topY+
     'Q'+(50+TW*0.92)+' '+(GY-H*0.52)+' '+(50+TW)+' '+GY+'Z" fill="#8A5A3B"/>';
  s+='<path d="M'+(50+TW*0.30)+' '+GY+
     'Q'+(50+TW*0.80)+' '+(GY-H*0.52)+' '+(50+TW*0.24)+' '+topY+
     'L'+(50+TW*0.28)+' '+topY+
     'Q'+(50+TW*0.92)+' '+(GY-H*0.52)+' '+(50+TW)+' '+GY+'Z" fill="#6E4429" opacity=".5"/>';
  /* 树皮纹理：两三道短线，别太规整 */
  if(size>=2){
    var bark=[[-TW*0.35,0.30,0.16],[TW*0.10,0.48,0.13],[-TW*0.12,0.66,0.10]];
    for(i=0;i<bark.length;i++){
      var bx=50+bark[i][0], by=GY-H*bark[i][1];
      s+='<path d="M'+bx+' '+by+'l'+(TW*0.5)+' 0" stroke="#6E4429" stroke-width="0.7" '+
         'opacity=".5" stroke-linecap="round"/>';
    }
  }

  /* 分枝 */
  var tips=[];
  for(i=0;i<_BRANCH.length;i++){
    b=_BRANCH[i];
    if(size<b[0]) continue;
    var ay=GY-H*b[1];                 /* 挂点：按树干高度的比例，树长高它跟着上移 */
    if(ay<topY+2) continue;           /* 高过树顶就不画，避免枝条悬空 */
    var x2=50+b[2]*b[3], y2=ay+b[4];
    s+='<path d="M50 '+ay+'C'+(50+b[2]*b[3]*0.35)+' '+(ay+b[4]*0.35)+' '+
       (50+b[2]*b[3]*0.72)+' '+(ay+b[4]*0.72)+' '+x2+' '+y2+
       '" stroke="#8A5A3B" stroke-width="'+b[5]+'" fill="none" stroke-linecap="round"/>';
    tips.push([x2,y2,b[2]]);
    /* 大一点的树，枝条中段也长叶，不然枝间空得发慌 */
    if(size>=3) tips.push([50+b[2]*b[3]*0.52, ay+b[4]*0.52, b[2]]);
  }

  /* 树冠：顶上叠几簇，才不会只有两条光杆 */
  tips.push([50,topY,-1]);
  tips.push([50-8.5,topY+6.5,1]);
  tips.push([50+8.5,topY+6.5,-1]);
  if(size>=2) tips.push([50,topY+13,1]);
  /* size=1 还没分叉，靠这两簇侧叶体现「叶子多了一对」，
     否则第 1 帧到第 2 帧只是树干变长，看不出在长大 */
  if(size===1){
    tips.push([50-7,topY+17,1]);
    tips.push([50+7,topY+17,-1]);
  }
  tips.sort(function(p,q){return p[1]-q[1]});

  /* 叶簇：小树苗的叶子也要够大，不然 40px 的图标里只剩一根杆 */
  var sc=0.86+size*0.07;
  for(i=0;i<tips.length;i++){
    s+=_cluster(tips[i][0], tips[i][1], sc, tips[i][2]||1);
  }

  /* 花 / 果：散布在树冠各处，不能全挤在顶上一条带里。
     先按距离去重（8px 以内算同一处），再按高度从上往下取。 */
  if(deco>0){
    var spots=[], j, p, far, dx, dy;
    for(i=0;i<tips.length && spots.length<9;i++){
      p=tips[i]; far=true;
      for(j=0;j<spots.length;j++){
        dx=p[0]-spots[j][0]; dy=p[1]-spots[j][1];
        if(dx*dx+dy*dy < 64){ far=false; break; }
      }
      if(far) spots.push(p);
    }
    if(deco===3){
      var rf=3.3+size*0.20;
      for(i=0;i<spots.length;i++) s+=_berry(spots[i][0], spots[i][1]-4.6, rf);
    }else{
      var n = deco===1 ? Math.min(spots.length,3) : spots.length;
      var rr= deco===1 ? 3.0 : 4.4+size*0.14;
      for(i=0;i<n;i++) s+=_bloom(spots[i][0], spots[i][1]-4.6, rr, deco>1);
    }
  }

  /* 画布按这一档的树高与树冠宽度裁切：树苗、大树都撑满图标框，
     不然固定 0-120 的画布会让小树小到看不见。 */
  var halfW = 20 + size * 8;                  /* 树冠半宽 */
  var vbTop = Math.max(2, topY - 16);
  var vbH   = (GY + 8) - vbTop;
  var vbW   = Math.min(96, halfW * 2);

  return '<svg viewBox="'+(50-vbW/2)+' '+vbTop+' '+vbW+' '+vbH+'" width="1em" height="1em" '+
         'style="vertical-align:-.1em;overflow:visible">'+s+'</svg>';
}

/* ---------- 成长回放（只有首页那个面板用） ---------- */
var _GROW_SEQ=[
  [0,0,'一棵小树苗'],
  [1,0,'长高了，多出一对叶子'],
  [2,0,'开始分叉'],
  [3,0,'枝越来越多'],
  [4,0,'长成一棵大树'],
  [4,1,'枝头冒出花苞'],
  [4,2,'花朵变大、变多'],
  [4,3,'花谢了，结出果实']
];
var _growTimer=null, _growIdx=0;

/* 画出某一帧；caption 是图下面那行字 */
function plantShow(size,deco,cap){
  var box=document.getElementById('growStage');
  var c=document.getElementById('growCap');
  if(box){
    box.innerHTML=plantSVG(size,deco);
    box.classList.remove('pop'); void box.offsetWidth; box.classList.add('pop');
  }
  if(c) c.textContent=cap||'';
}

function plantBig(step){
  var f=_GROW_SEQ[step]||_GROW_SEQ[0];
  plantShow(f[0],f[1],f[2]);
}

function plantPlay(){
  if(_growTimer){ clearInterval(_growTimer); _growTimer=null; return false; }
  plantOpen();
  _growIdx=0; plantBig(0);
  _growTimer=setInterval(function(){
    _growIdx++;
    if(_growIdx>=_GROW_SEQ.length){ clearInterval(_growTimer); _growTimer=null; return; }
    plantBig(_growIdx);
  },760);
  return true;
}

function plantOpen(){
  var g=window.PROG; if(!g) return;
  var box=document.getElementById('growSheet'); if(!box) return;
  var gw=g.growth();
  document.getElementById('growTitle').textContent='你的学习树 · '+gw.sizeName;
  var leftTxt = gw.sizeNext
    ? ('再学 '+gw.nextPreview.need+' 节，就长成「'+gw.nextPreview.name+'」')
    : '已经是最高的样子了';
  document.getElementById('growSub').textContent =
    '学完 '+gw.done+' 节 · 连续 '+gw.streak+' 天 · 平均 '+gw.avgStar.toFixed(1)+' 星　'+leftTxt;

  /* 打开时先给「现在长什么样」，不是从树苗开始 —— 回放才从第 1 帧走 */
  var state = gw.deco===3 ? '已结果' : gw.deco===2 ? '正在开花' : gw.deco===1 ? '打花苞了' : '还在长枝叶';
  plantShow(gw.size, gw.deco, '现在：'+gw.sizeName+' · '+state);
  _growIdx=0;
  box.classList.add('on');
}

function plantClose(){
  var box=document.getElementById('growSheet');
  if(box) box.classList.remove('on');
  if(_growTimer){ clearInterval(_growTimer); _growTimer=null; }
}

/* 调试与截图用：外部可以直接指定看哪一帧（__plant.show(size,deco,'说明')） */
if(typeof window!=='undefined'){
  window.__plant={svg:plantSVG, show:plantShow, open:plantOpen, play:plantPlay};
}
