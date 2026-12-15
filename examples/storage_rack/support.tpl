<!DOCTYPE html><html lang="LANGUAGE"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>TITLE</title>
<style>
*{box-sizing:border-box}body{background:#edf2f5;margin:0;color:#142f41;font:15px/1.65 -apple-system,BlinkMacSystemFont,"PingFang SC","Segoe UI",sans-serif}main{max-width:1000px;margin:24px auto 46px;background:white;border-radius:14px;overflow:hidden;box-shadow:0 5px 24px #132f4112}svg{display:block;width:100%;font-family:"Helvetica Neue","PingFang SC",Arial,sans-serif}article{padding:22px 30px 30px}#tools{display:flex;align-items:center;gap:16px;flex-wrap:wrap}input{accent-color:#007f77;min-width:120px;flex:1}button{border:1px solid #c6d6df;background:white;padding:10px 15px;color:#16364d;font:inherit;border-radius:7px;font-weight:600;cursor:pointer}button:hover{background:#f3f7f9}button.active,#replay{background:#0c6970;border-color:#0c6970;color:white}h2{font-size:20px;margin:20px 0 10px}p{margin:5px 0}#detail{padding:12px 18px;border-left:4px solid #00847a;background:#f3f8fa;margin:12px 0 16px}#tabs{display:flex;gap:7px;flex-wrap:wrap}li{margin:7px 0}ul{padding-left:22px}#warning{color:#912f19;font-weight:600}small{color:#557086}strong{font-weight:700}@media(max-width:700px){main{margin:0;border-radius:0}article{padding:14px}button{font-size:13px;padding:7px 10px}#tools{gap:10px}#tools label{flex-basis:100%}.chart{overflow:auto}svg{min-width:680px}}
</style><main><div class="chart"><svg viewBox="0 0 840 560" xmlns="http://www.w3.org/2000/svg" role="img" id="viz" aria-label="TITLE"></svg></div><article>
<div id="tools"><button id="replay"></button><input type="range" id="offset" min="0" max="100" value="100"><label><input style="min-width:0" type="checkbox" checked id="zoom"><span id="scale"></span></label></div>
<h2 id="pick"></h2><div id="tabs"></div><div id="detail" aria-live="polite"></div><h2 id="limits"></h2><ul id="assumptions"></ul><p id="warning"></p><small id="source"></small>
</article></main>
<script>
const zh=ISZH,L=(a,b)=>zh?a:b,$=id=>document.getElementById(id);
const names=[L("2020 · 无背撑","2020 · No bracing"),L("2020 + 背部双 X","2020 + Rear double X")];
const vals=[4.482826,1.839967],back=[3.653251,.347368],colors=['#bf5426','#00796c'],ink='#122f40',muted='#486475',white='#ffffff';
const descriptions=[
 L("无背撑时，前左柱顶部向右移动约 4.48 mm。这个模型省略了墙固，只用于比较背撑的作用。禁止对未墙固的实架装箱或推拉。","Without braces, the model predicts 4.48 mm of rightward movement at the top of the front left post. Both models omit wall anchors to isolate the effect of bracing. Never load, push or pull an unanchored rack."),
 L("同一架体仅在背面加上下两组 X 形拉带。最大侧移约 1.84 mm，比无背撑少约 2.64 mm，降幅约 59%。拉带松弛会削弱效果。侧移减小不代表承重提高，双 X 也不能替代墙固。","The same frame gains two stacked X braces on the back. Maximum lateral movement drops to 1.84 mm, about 2.64 mm or 59% less. Slack straps reduce the benefit. Less movement does not establish a higher load rating. Braces cannot replace wall anchors.")];
function render(f=1){
const z=$('zoom').checked?100:1;
let s='';
function rect(x,y,w,h,c,r=0){s+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+c+'"/>'}
function txt(x,y,t,fs,c=ink,b=500,a='start'){s+='<text x="'+x+'" y="'+y+'" font-size="'+fs+'" fill="'+c+'" font-weight="'+b+'" text-anchor="'+a+'">'+t+'</text>'}
function line(x,y,u,v,c,w=1,d=''){s+='<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+c+'" stroke-width="'+w+'" stroke-dasharray="'+(d||'none')+'"/>'}
function poly(p,c){s+='<polygon points="'+p.map(a=>a.join(',')).join(' ')+'" fill="'+c+'"/>'}
function dot(x,y,r,c){s+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'}
rect(0,0,840,560,white);rect(0,0,840,76,ink);
txt(22,31,L("只加背部双 X，最大侧移减少约 59%","Rear X braces cut lateral shift by about 59%"),22,white,700);
txt(818,29,L("原搭接版  /  静力估算","Original shelves  /  Static estimate"),14,'#9ee1d6',650,'end');
txt(22,58,L("两组均按无墙固计算    ·    9 层 × 2 箱 × 8 kg    ·    前左柱离地 2390 mm 处向右施加 20 N 静力","Neither model has wall anchors    ·    9 tiers × 2 boxes × 8 kg    ·    20 N to the right at 2,390 mm, front left post"),14,'#dbe7ec');
line(420,94,420,463,'#cddbe1');
for(let i=0;i<2;i++){
const center=210+i*420,c=colors[i],v=vals[i],B=443,k=.121,W=710*k;
txt(center-180,106,names[i],19,ink,700);
txt(center-180,129,i?L("背面上下各一组交叉拉带","Two stacked pairs of straps"):L("九层全 2020 框架","Nine tiers of 20 × 20 mm profiles"),13,muted,500);
txt(center+180,109,v.toFixed(2)+' mm',29,c,700,'end');
txt(center+180,129,L("最大左右位移","Max. lateral shift"),13,muted,500,'end');
const base=center-65,b=base+23;
const fx=h=>base+v*f*z*k*h/2390;
const rx=h=>b+back[i]*f*z*k*h/2390;
const y=h=>B-h*k,ry=h=>y(h)-8;
for(let r=0;r<=9;r++)line(center-180,y(32+r*262),center+180,y(32+r*262),'#dfebee',.75,'2 4');
line(center-174,B+1,center+174,B+1,'#b5c6ce',1.5);
line(base-4,B,base-4,145,'#97acb9',1,'4 4');
line(base+W+3,B,base+W+3,145,'#97acb9',1,'4 4');
for(let end of [0,W]){
 line(b+end,ry(0),rx(2390)+end,ry(2390),'#86a1af',3);
 line(base+end,B,b+end,ry(0),'#7392a3',2.5);
}
for(let j=0;j<=9;j++){
 const h=32+j*262,a=fx(h),u=rx(h),q=y(h),w=ry(h);
 line(u,w,u+W,w,'#8fa9b7',2);
 if(j<9){
  poly([[a,q],[u,w],[u+W,w],[a+W,q]],'#bed0d6');
  for(let l=0;l<2;l++){
   const xx=a+3.6+l*39.93,yy=q-27,ww=38.72,tt=24.2;
   poly([[xx,yy],[xx+16,yy-5],[xx+ww+16,yy-5],[xx+ww,yy]],'#f3dfbd');
   poly([[xx+ww,yy],[xx+ww+16,yy-5],[xx+ww+16,yy+tt-5],[xx+ww,yy+tt]],'#c2a073');
   rect(xx,yy,ww,tt,'#e3c393',1);
   rect(xx+14,yy,7,5,'#f9e7be');
   rect(xx+4,yy+11,10,5,'#fff0cf');
  }
  line(a,q-1.8,a+W,q-1.8,'#956b40',1.6);
 }
 line(a+W,q,u+W,w,'#608396',2.2);
 line(a,q,a+W,q,'#38586b',3);
 line(a,q-.45,a+W,q-.45,'#c5d4dc',1.1);
}
for(let end of [0,W]){
 line(base+end,B,fx(2390)+end,y(2390),'#284d61',3.8);
 line(base+end-.5,B,fx(2390)+end-.5,y(2390),'#c1d7df',1.3);
 rect(base+end-4,B-2,8,3,'#284457',.8);
}
if(i===1){
 for(let [lo,hi] of [[32,1342],[1342,2390]]){
  for(let side of [0,W]){
   line(rx(lo)+side,ry(lo),rx(hi)+W-side,ry(hi),white,4.5);
   line(rx(lo)+side,ry(lo),rx(hi)+W-side,ry(hi),c,2.5);
   for(let [h,pos] of [[lo,side],[hi,W-side]])dot(rx(h)+pos,ry(h),3.2,c);
  }
 }
}
const tip=fx(2390)-5,ay=y(2390);
if(f>.015){line(tip-67*f,ay,tip,ay,c,2.7);poly([[tip,ay],[tip-8,ay-4.4],[tip-8,ay+4.4]],c)}
dot(fx(2390),ay,3.1,c);
rect(center-173,455,346,7,'#e7edf1',3);
if(f>0)rect(center-173,455,346*v/vals[0]*f,7,c,3);
}
txt(420,483,L("横向位移放大 "+z+" 倍   ·   双 X 透视显示   ·   侧移减小不代表承重提高","Lateral shift ×"+z+"   ·   Rear braces shown through boxes   ·   Less movement does not imply a higher load rating"),13,muted,500,'middle');
rect(0,496,840,64,'#fff1e7');
txt(420,520,L("必须四点墙固。严禁未固定装箱或推拉。双 X 不能替代墙固。","Use four wall anchors. Never load, push or pull an unanchored rack, even with X braces."),15,'#942f15',700,'middle');
txt(420,544,L("原搭接版为静力估算，未做实测或振动分析。新版齐平内嵌层板尚未复核。","Original overlapping shelves only. Static estimate, not a physical test. New flush shelves are unverified."),13,'#8e492f',500,'middle');
$('viz').innerHTML=s;
}
$('replay').textContent=L('重播静力示意','Replay static loading');
$('offset').ariaLabel=L('变形示意进度','Illustration progress');
$('scale').textContent=L('位移放大 100 倍','Magnify shift 100×');
$('pick').textContent=L('两种背撑配置','Compare the two frames');
$('limits').textContent=L('这组数字能说明什么？','What the estimates cover');
$('warning').textContent=L('实际安装须在两根后柱各设置中、上两处可靠墙固，复核后才能装箱。禁止对未固定的空架做推拉试验。','Secure each rear post to the wall at mid-height and near the top. Verify all four attachments before loading. Never push or pull an unanchored empty rack.');
$('source').textContent=L('数据来自原搭接层板版《全 2020 受力对比》中的 PyNite 静力计算，取全 2020、满载、向右工况。','Source: the original overlapping-shelf rack’s PyNite static comparison, all-2020 section, full load, rightward force.');
const notes=[
 L("原搭接版宽 710、深 280、高 2400 mm，每层两箱，共九层。18 箱总计 144 kg 是计算假设，未核定允许承重。","The original rack measures 710 × 280 × 2,400 mm. Two boxes per tier give an assumed 144 kg payload across nine tiers. This is not a rated capacity."),
 L("模型在前左柱离地 2390 mm 处施加向右 20 N 的力。图中数字始终是表中该工况的最大节点侧移。滑块只控制静态示意进度，不代表实际时间或新的计算工况。","The model applies 20 N to the right at 2,390 mm on the front left post. The numbers always show the maximum lateral shift at that load. The slider changes the illustration, not elapsed time or the load case."),
 L("梁端转动刚度 1000 N·m/rad，脚底静摩擦系数 0.30。为单独比较背撑的作用，两种计算都省略墙固。双 X 的四条拉带分别连接背部上下两段。","Beam-end rotational stiffness is 1,000 N·m/rad and static foot friction is 0.30. Both cases exclude wall anchors to isolate the effect of the four diagonal straps across the upper and lower spans."),
 L("示意图按前后左柱顶点侧移绘制，层间形状仅作说明。未评估冲击、碰壁、长期松动、锚固和连接件强度。原版层板 668 × 278 × 12 mm，新齐平板 668 × 236 × 12 mm 的托件及结构需另行验算。","The drawing illustrates front and rear left post-top shifts. Intermediate shapes are schematic. Impacts, wall contact, loosening and connection strength are outside the comparison. The original 668 × 278 × 12 mm boards differ from the flush 668 × 236 × 12 mm boards, whose brackets and frame require a new check.")];
notes.forEach(t=>{let li=document.createElement('li');li.textContent=t;$('assumptions').append(li)});
function select(i){document.querySelectorAll('#tabs button').forEach((btn,j)=>{btn.classList.toggle('active',j===i);btn.setAttribute('aria-pressed',j===i)});$('detail').textContent=descriptions[i];$('detail').style.borderLeftColor=colors[i]}
names.forEach((name,i)=>{let b=document.createElement('button');b.textContent=name+' · '+vals[i].toFixed(2)+' mm';b.onclick=()=>select(i);$('tabs').append(b)});
let raf;function show(){cancelAnimationFrame(raf);render($('offset').value/100)}
$('offset').oninput=show;$('zoom').onchange=show;
$('replay').onclick=()=>{cancelAnimationFrame(raf);let start=performance.now();function step(now){let t=Math.min(1,Math.max(0,(now-start)/1700));$('offset').value=t*100;render(t);if(t<1)raf=requestAnimationFrame(step)}raf=requestAnimationFrame(step)};
select(1);show()
</script></html>
