"""Create an offline, self-contained comparison of two rendered shot sets.

    python3 source/compare.py
    python3 source/compare.py --previous ../HBP_Studio --output Compare.html

Requires the V1 and V2 review/NN.jpg files and assets/survey.json for each.
Camera comparisons use world-space positions, viewing directions and focal
lengths. No image registration or resampling is performed.
"""
import argparse
import base64
import io
import json
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def cameras(path):
    doc = json.loads((path / 'assets' / 'survey.json').read_text(encoding='utf8'))
    return {str(c['id']).zfill(2): c for c in doc['cameras']}


def dimensions(data):
    stream = io.BytesIO(data)
    if stream.read(2) != b'\xff\xd8' or not data.endswith(b'\xff\xd9'):
        raise ValueError('Incomplete or invalid JPEG')
    while stream.tell() < len(data):
        if stream.read(1) != b'\xff':
            break
        marker = stream.read(1)
        while marker == b'\xff':
            marker = stream.read(1)
        size = struct.unpack('>H', stream.read(2))[0]
        if marker in (b'\xc0', b'\xc1', b'\xc2'):
            height, width = struct.unpack('>xHH', stream.read(5))
            return width, height
        if size < 2:
            break
        stream.seek(size-2, 1)
    raise ValueError('Missing JPEG SOF marker')


def plate(base, key, camera):
    path = base / ('studies' if '-' in key else 'review') / (key + '.jpg')
    data = path.read_bytes()
    w, h = dimensions(data)
    if abs(w - h*16/9) > 1:
        raise ValueError(f'Expected 16:9 plate: {path} ({w} x {h})')
    return dict(w=w, h=h, lens=camera['lens'],
                src='data:image/jpeg;base64,' + base64.b64encode(data).decode('ascii'))


def direction(camera):
    vector = [b-a for a,b in zip(camera['eye'], camera['at'])]
    length = math.sqrt(sum(v*v for v in vector))
    return [v/length for v in vector]


def compare(a,b):
    if a is None:
        return '新增机位，仅 V2'
    changed = []
    if math.dist(a['eye'],b['eye'])>.001:
        changed.append('位置')
    if math.dist(direction(a),direction(b))>.0001:
        changed.append('朝向')
    if abs(a['lens']-b['lens'])>.001:
        changed.append('焦距')
    return '、'.join(changed)+'有调整' if changed else '机位参数相同'


def collect(v1,v2):
    earlier, later = cameras(v1), cameras(v2)
    shots = []
    for n in range(1,21):
        k = f'{n:02d}'
        a,b = earlier[k] if n<=16 else None, later[k]
        label = compare(a,b)
        shots.append(dict(id=k, title=b['title'], note=label,
                          old=plate(v1,k,a) if a else None, new=plate(v2,k,b),
                          gate=plate(v2,k+'-gate',a) if k in ('01','04') else None))
    return shots


HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>霍格沃茨 · 版本审片</title>
<style>
*{box-sizing:border-box}
:root{color-scheme:dark;--base:#111719;--ink:#f1eee4;--mid:#b3bcbd;--soft:#879395;--gold:#e3c590;--line:#f1eee420;--mono:ui-monospace,"SFMono-Regular",Consolas,monospace}
html,body{margin:0;background:#070a0b;color:var(--ink);overflow:hidden;width:100%;height:100%}
body{font:13px/1.4 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;user-select:none;-webkit-user-select:none;display:flex;flex-direction:column;height:100dvh}
body,button{-webkit-tap-highlight-color:transparent}
button{color:inherit;display:inline-flex;align-items:center;justify-content:center;gap:7px;background:none;border:0;margin:0;white-space:nowrap;font:inherit;cursor:pointer;padding:0 10px;border-radius:5px;min-height:34px}
button:disabled{opacity:.36;cursor:default}
button:hover:not(:disabled){color:white;background:#ffffff12}
button:focus-visible,[role=slider]:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
button svg,.brand svg{width:17px;height:17px;fill:none;stroke:currentColor;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round;flex-shrink:0}
header,footer{flex:none;background:var(--base);display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;z-index:3}
header{padding:0 22px;height:59px;border-bottom:1px solid var(--line)}
footer{padding:0 20px;height:55px;border-top:1px solid var(--line)}
.brand,.controls,.nav,.actions,.meta,.tabs{display:flex;align-items:center;gap:8px}
.brand{gap:12px;line-height:1.05;white-space:nowrap}
.brand svg{color:var(--gold);width:32px;height:36px;stroke-width:1.2}
.brand b{font:17px/1 Georgia,serif;letter-spacing:2.6px}
.brand small{display:block;color:var(--gold);font:9px/1.1 var(--mono);letter-spacing:1.65px;margin-top:4px}
.tabs{border-radius:7px;background:#070b0d;padding:3px;border:1px solid #ffffff19;gap:2px}
.tabs button{gap:7px;color:var(--mid);min-height:30px;padding:0 14px;font-size:12px}
.tabs button[aria-pressed=true],.tabs button[aria-pressed=true]:hover{background:#343c3f;color:white}
.tabs b{font:500 12px var(--mono);color:var(--gold)}
.tabs svg{width:15px;height:15px}
.controls,.actions{justify-content:flex-end;color:var(--mid);gap:2px}
.controls button{min-width:32px;padding:0 8px}
#press{padding:0 12px;touch-action:none;color:var(--gold);border:1px solid #d9bb8259;margin-right:6px}
#press[aria-pressed=true]{background:var(--gold);color:#141717}
kbd{font:10px var(--mono);border:1px solid #c7c1ae55;border-bottom-width:2px;padding:1px 4px;border-radius:4px}
#stage{position:relative;flex:1;min-height:0;overflow:hidden;display:grid;place-items:center;touch-action:none}
#frame{position:absolute;overflow:hidden;--split:50%;cursor:zoom-in;background:#070a0b}
#frame.zoom{cursor:grab}
#frame.zoom.grabbing{cursor:grabbing}
#frame.compare:not(.zoom){cursor:ew-resize}
#frame img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;transform-origin:0 0;pointer-events:none;transform:var(--transform);-webkit-user-drag:none}
#before{display:none;position:absolute;inset:0;pointer-events:none}
#frame.original #before,#frame.compare #before{display:block}
#frame.compare #before{clip-path:inset(0 calc(100% - var(--split)) 0 0)}
#divider{display:none;position:absolute;top:0;left:var(--split);width:40px;margin-left:-20px;bottom:0;cursor:ew-resize;touch-action:none;background:linear-gradient(90deg,transparent 18px,#0003 18px 19px,#fcf4df 19px 21px,#0003 21px 22px,transparent 22px);align-items:center;justify-content:center}
#frame.compare #divider{display:flex}
#divider span{display:grid;place-items:center;background:#fff9e9;width:33px;height:33px;border-radius:100%;box-shadow:0 2px 12px #0006}
#divider svg{width:23px;height:23px;fill:none;stroke:#272928;stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}
.mark{display:none;pointer-events:none;position:absolute;top:16px;font:11px var(--mono);padding:6px 9px;background:#0b1215d9;color:white;border:1px solid #ffffff29;border-radius:4px}
#markA{left:16px}#markB{right:16px;color:var(--gold)}
#frame.compare .mark,body.peeking #markA{display:block}
.meta{font-size:12px;color:var(--mid);gap:14px;white-space:nowrap}
#glass{font:12px var(--mono);color:var(--gold)}
#difference{padding-left:13px;border-left:1px solid var(--line)}
#difference.changed{color:var(--gold)}
.nav{gap:4px}
.nav button{min-height:34px}
#menu{padding:0 11px 0 12px;min-width:183px;gap:12px}
#counter{color:var(--gold);font:12px var(--mono)}
#title{flex:1;font-weight:500;font-size:14px;letter-spacing:1px}
#menu svg{width:13px;color:var(--mid)}
#menu[aria-expanded=true] svg{transform:rotate(180deg)}
.actions{font-size:12px;gap:12px}
.actions button{padding:0 6px}
#format{font:11px var(--mono);color:var(--soft)}
#zoom{min-width:56px}
#strip{display:flex;flex:none;background:var(--base);border-top:1px solid var(--line);overflow:auto;gap:9px;padding:12px 18px 8px;scroll-padding-inline:18px;scrollbar-width:thin;scrollbar-color:#566164 transparent}
#strip button{flex:none;width:121px;flex-direction:column;align-items:stretch;padding:4px;gap:5px;border-radius:5px;color:var(--mid);border:1px solid transparent}
#strip img{width:100%;border-radius:2px;aspect-ratio:16/9;object-fit:contain}
#strip span{font-size:11px;text-align:left;overflow:hidden;text-overflow:ellipsis}
#strip button[aria-current=true]{background:#e1bc7b10;border:1px solid #e3c59099;color:var(--gold)}
#strip button b{font:11px var(--mono);margin:0 6px 0 2px}
#restore{position:absolute;top:10px;right:12px;border:1px solid #ffffff36;background:#0b1012d9;z-index:5;opacity:0;pointer-events:none}
body.clean header,body.clean footer,body.clean #strip,[hidden]{display:none!important}
body.clean.show #restore,body.clean #restore:focus-visible{opacity:.96;pointer-events:auto}
body:not(.clean) #restore{display:none}
@media(max-width:1060px){
 .meta{gap:9px}#format,#press kbd{display:none}.brand b{font-size:15px}
 header,footer{padding:0 12px}.tabs button{padding:0 10px}.controls{gap:0}
}
@media(max-width:850px){
 .brand small,.brand svg,#cleanText,#glass{display:none}
 .brand b{font-size:13px;letter-spacing:1.7px}.tabs button{padding:0 9px}
 #difference{padding:0;border:none}.actions{gap:4px}
 #press{margin-right:2px;padding:0 8px}.controls button{padding:0 5px}
}
@media(max-width:690px){
 header,footer{padding:0 10px;gap:3px}.brand{display:none}
 header{grid-template-columns:auto 1fr;height:50px}.tabs button{padding:0 8px;gap:4px}.tabs b{font-size:11px}
 .nav{gap:0}.nav button{padding:0 5px}.nav svg{width:16px}#menu{min-width:145px;gap:6px}
 footer{grid-template-columns:auto 1fr auto}.meta{font-size:11px}
 .actions{gap:0}#zoom{min-width:35px}#zoom svg{display:none}#press{font-size:12px}
}
@media(max-width:560px) and (orientation:portrait){
 header{grid-template-columns:auto 1fr;grid-template-rows:42px 41px;height:94px;padding:4px 13px 6px}
 .brand{display:flex}.brand b{font-size:15px;letter-spacing:2px}.tabs{grid-column:1/3;grid-row:2;justify-content:stretch}
 .tabs button{flex:1}#menu{min-width:164px;gap:10px}#press{min-height:31px}
 footer{height:92px;grid-template-columns:1fr auto;grid-template-rows:40px 32px;gap:0 6px;padding:5px 12px 11px}
 .nav{grid-row:1;grid-column:1/3;justify-content:space-between}.nav button{padding:0 10px}
 .meta{grid-row:2;grid-column:1;gap:8px}.actions{grid-row:2;grid-column:2}
 #glass{display:block;font-size:11px}#strip button{width:105px}
 .mark{top:9px;font-size:10px;padding:4px 6px}#markA{left:9px}#markB{right:9px}
 #divider span{width:29px;height:29px}
}
@media(max-height:515px) and (orientation:landscape){
 header{height:43px}footer{height:42px}#strip{padding-block:4px}#strip button{width:87px}
}
@media(max-width:570px) and (orientation:landscape){
 .meta,.brand,.tabLabel,#zoom{display:none!important}footer{display:flex;justify-content:center}.actions{position:absolute;right:4px}
}
</style>
</head>
<body>
<header>
 <div class="brand"><svg viewBox="0 0 36 40"><circle cx="18" cy="20" r="13.6"/><circle cx="18" cy="20" r="10.2"/><path d="M18 1v6m0 26v6M1 20h5m24 0h5M8.4 10.4l3 3m13.2 13.2 3 3M8.4 29.6l3-3m13.2-13.2 3-3"/><path d="m13.2 25.5 4.3-16 1.8 7.6 3.5 8.4-4.8-3.1zM11 30.4h14M18 22v8"/></svg>
   <div><b>HOGWARTS</b><small>HBP · 2009 / REVIEW</small></div>
 </div>
 <div class="tabs" role="group" aria-label="版本查看方式">
   <button id="v1" title="只看初版（1）"><b>V1</b><span class="tabLabel">初版</span></button>
   <button id="wipe" title="左右拉片对照（2）"><svg viewBox="0 0 20 20"><rect x="2" y="3" width="16" height="14" rx="2"/><path d="M10 1v18m-5-9h2m6 0h2"/></svg>拉片对照</button>
   <button id="v2" title="只看新版（3）"><b>V2</b><span class="tabLabel">新版</span></button>
 </div>
 <div class="controls">
   <button id="press" title="按住显示初版，松开恢复（空格）" aria-pressed="false">按住看 V1<kbd>空格</kbd></button>
   <button id="clean" title="隐藏工具栏（H）" aria-label="隐藏工具栏"><svg viewBox="0 0 20 20"><path d="M2 7V3h5M2 13v4h5m11-10V3h-5m5 10v4h-5M7 10h6"/></svg></button>
   <button id="full" title="全屏（F）" aria-label="切换全屏"><svg viewBox="0 0 20 20"><path d="M2 7V2h5m6 0h5v5M2 13v5h5m6 0h5v-5"/></svg></button>
 </div>
</header>
<main id="stage">
  <div id="frame" aria-label="静帧审片" title="双击放大或还原，滚轮缩放，放大后拖动平移">
    <img id="later" draggable="false" alt="新版画面">
    <div id="before"><img id="earlier" draggable="false" alt="初版画面"></div>
    <span id="markA" class="mark">V1</span><span id="markB" class="mark">V2</span>
    <div id="divider" tabindex="0" role="slider" aria-label="两版分界线" aria-valuemin="2" aria-valuemax="98">
      <span><svg viewBox="0 0 24 24"><path d="m8 8-4 4 4 4m8-8 4 4-4 4M12 5v14"/></svg></span>
    </div>
  </div>
</main>
<button id="restore" title="显示工具栏（H）">显示工具栏</button>
<div id="strip" hidden aria-label="镜头目录"></div>
<footer>
 <div class="meta"><span id="glass"></span><span id="difference"></span></div>
 <div class="nav">
   <button id="previous" title="上一机位（←）" aria-label="上一机位"><svg viewBox="0 0 20 20"><path d="m13 4-6 6 6 6"/></svg></button>
   <button id="menu" aria-expanded="false" aria-controls="strip" title="打开镜头目录（M）"><span id="counter"></span><span id="title" aria-live="polite"></span><svg viewBox="0 0 20 20"><path d="m4 13 6-6 6 6"/></svg></button>
   <button id="next" title="下一机位（→）" aria-label="下一机位"><svg viewBox="0 0 20 20"><path d="m7 4 6 6-6 6"/></svg></button>
 </div>
 <div class="actions"><span id="format"></span>
   <button id="zoom" title="放大两倍或恢复适屏（Z）"><svg viewBox="0 0 20 20"><circle cx="8" cy="8" r="5.8"/><path d="m12.4 12.4 5 5M5.6 8h4.8M8 5.6v4.8"/></svg><span id="mag">2×</span></button>
 </div>
</footer>
<script id="plates" type="application/json">__PLATES__</script>
<script>
'use strict';
const $ = id=>document.getElementById(id);
const shots=JSON.parse($('plates').textContent);
const frame=$('frame'),stage=$('stage'),strip=$('strip'),divider=$('divider');
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
let index=0, preferred='v2', peek=false, split=50, zoom=1, tx=0, ty=0, drag=null, timer;
function mode(){
 return !shots[index].old?'v2':peek?'v1':preferred;
}
function paint(){
 const s=shots[index], old=!!s.old, m=mode();
 const gate=s.gate&&preferred==='wipe',v=gate?s.gate:s.new,img=m==='v1'?s.old:v;
 const key=s.id+(gate?'gate':'new')
 if($('later').dataset.source!==key){$('later').src=v.src;$('later').dataset.source=key}
 $('markB').textContent=gate?'V2 · 原机位':'V2';
 frame.classList.toggle('original',m==='v1');
 frame.classList.toggle('compare',m==='wipe');
 document.body.classList.toggle('peeking',peek);
 for(const id of ['v1','wipe','v2']){
   $(id).disabled=!old&&id!=='v2';
   $(id).setAttribute('aria-pressed',id===m);
 }
 $('press').disabled=!old||preferred==='v1';
 $('press').setAttribute('aria-pressed',peek);
 $('difference').textContent=gate?'原参数复拍':s.note;
 $('difference').classList.toggle('changed',s.note!=='机位参数相同');
 $('glass').textContent=(m==='wipe'&&s.old.lens!==v.lens?s.old.lens+' → '+v.lens:img.lens)+' mm';
 $('format').textContent=m==='wipe'&&s.old.w!==v.w?s.old.w+' → '+v.w+' px':img.w+' × '+img.h;
 $('counter').textContent=s.id+' / '+shots.length;
 $('title').textContent=s.title;
 $('menu').title='镜头目录（M） · '+s.note;
 frame.setAttribute('aria-label',s.title+' · '+s.note);
}
function dividerAt(v){
 split=clamp(v,2,98);
 frame.style.setProperty('--split',split+'%');
 divider.setAttribute('aria-valuenow',Math.round(split));
}
function translate(){
 const w=frame.clientWidth,h=frame.clientHeight;
 tx=clamp(tx,w*(1-zoom),0);ty=clamp(ty,h*(1-zoom),0);
 frame.style.setProperty('--transform','translate('+tx+'px,'+ty+'px) scale('+zoom+')');
 frame.classList.toggle('zoom',zoom>1);
 $('mag').textContent=zoom>1?'适屏':'2×';
}
function scaleAt(z,x=frame.clientWidth/2,y=frame.clientHeight/2){
 const next=clamp(z,1,6);
 tx=x-(x-tx)*next/zoom;ty=y-(y-ty)*next/zoom;zoom=next;translate();
}
function fit(){
 const w=Math.min(stage.clientWidth,stage.clientHeight*16/9);
 frame.style.width=w+'px';frame.style.height=w*9/16+'px';
 scaleAt(1);
}
function engage(m){if(m!=='v2'&&!shots[index].old)return;preferred=m;peek=false;paint()}
function flash(v){
 peek=v&&!!shots[index].old&&preferred!=='v1';paint();
}
function choose(i){
 index=(i+shots.length)%shots.length;
 const s=shots[index];
 peek=false;drag=null;
 $('later').dataset.source='';
 if(s.old)$('earlier').src=s.old.src;else $('earlier').removeAttribute('src');
 $('later').alt='新版 · '+s.title;
 $('earlier').alt='初版 · '+s.title;
 [...strip.children].forEach((el,j)=>el.setAttribute('aria-current',j===index));
 if(!strip.hidden)strip.children[index].scrollIntoView({block:'nearest',inline:'center'});
 paint();fit();dividerAt(50);
 document.title=s.id+' '+s.title+' · 霍格沃茨版本审片';
}
for(const [j,s] of shots.entries()){
 const el=document.createElement('button'),image=document.createElement('img');
 image.src=s.new.src;image.alt='';image.draggable=false;
 const title=document.createElement('span'),number=document.createElement('b');
 number.textContent=s.id;title.append(number,s.title);el.append(image,title);
 el.title=s.title+' · '+s.note;
 el.onclick=()=>{choose(j);if(innerWidth<700)toggleStrip(false)};
 strip.append(el);
}
function toggleStrip(on=strip.hidden){
 strip.hidden=!on;$('menu').setAttribute('aria-expanded',on);
 if(on)strip.children[index].scrollIntoView({block:'nearest',inline:'center'});fit();
}
strip.addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){e.preventDefault();strip.scrollLeft+=e.deltaY}},{passive:false});
for(const id of ['v1','wipe','v2'])$(id).onclick=()=>engage(id);
$('previous').onclick=()=>choose(index-1);
$('next').onclick=()=>choose(index+1);
$('press').onpointerdown=e=>{
 if(e.button!==0)return;e.preventDefault();$('press').setPointerCapture(e.pointerId);flash(true);
};
for(const name of ['pointerup','pointercancel','lostpointercapture'])$('press').addEventListener(name,()=>flash(false));
$('press').oncontextmenu=e=>e.preventDefault();
$('press').onkeydown=e=>{if(e.code==='Enter')flash(true)};
$('press').onkeyup=e=>{if(e.code==='Enter')flash(false)};
$('menu').onclick=()=>toggleStrip();
function showHandle(){
 if(!document.body.classList.contains('clean'))return;
 document.body.classList.add('show');clearTimeout(timer);
 timer=setTimeout(()=>document.body.classList.remove('show'),1450);
}
function clean(){
 document.body.classList.toggle('clean');showHandle();fit();
}
$('clean').onclick=clean;$('restore').onclick=clean;
document.addEventListener('pointermove',showHandle);
document.addEventListener('pointerdown',showHandle);
function fullscreen(){
 if(!document.fullscreenEnabled){clean();return}
 if(document.fullscreenElement)document.exitFullscreen().catch(()=>{});
 else document.documentElement.requestFullscreen().catch(clean);
}
if(!document.fullscreenEnabled)$('full').hidden=true;
$('full').onclick=fullscreen;
$('zoom').onclick=()=>scaleAt(zoom>1?1:2);
frame.onwheel=e=>{
 e.preventDefault();const r=frame.getBoundingClientRect();
 scaleAt(zoom*Math.exp(-e.deltaY*.0018),e.clientX-r.left,e.clientY-r.top);
};
frame.ondblclick=e=>{
 if(divider.contains(e.target)){dividerAt(50);return}
 const r=frame.getBoundingClientRect();scaleAt(zoom>1?1:2,e.clientX-r.left,e.clientY-r.top);
};
function pointer(e){
 if(!drag||e.pointerId!==drag.id)return;
 const r=frame.getBoundingClientRect();
 if(drag.mode==='wipe')dividerAt((e.clientX-r.left)*100/r.width);
 else if(drag.mode==='pan'){tx=drag.tx+e.clientX-drag.x;ty=drag.ty+e.clientY-drag.y;translate()}
}
frame.onpointerdown=e=>{
 if(e.button!==0)return;
 const op=mode()==='wipe'&&(divider.contains(e.target)||zoom===1)?'wipe':zoom>1?'pan':'swipe';
 drag={id:e.pointerId,mode:op,tx,ty,x:e.clientX,y:e.clientY};
 frame.setPointerCapture(e.pointerId);frame.classList.toggle('grabbing',op==='pan');pointer(e);
};
frame.onpointermove=pointer;
frame.onpointerup=e=>{
 if(!drag||e.pointerId!==drag.id)return;
 const dx=e.clientX-drag.x;
 if(drag.mode==='swipe'&&Math.abs(dx)>50&&Math.abs(dx)>Math.abs(e.clientY-drag.y))choose(index+(dx<0?1:-1));
 drag=null;frame.classList.remove('grabbing');
};
frame.onpointercancel=()=>{drag=null;frame.classList.remove('grabbing')};
window.addEventListener('keydown',e=>{
 if(e.metaKey||e.ctrlKey||e.altKey)return;
 if(e.code==='Space'){e.preventDefault();if(!e.repeat)flash(true);return}
 if(e.code==='ArrowLeft'||e.code==='ArrowRight'){
   e.preventDefault();const d=e.code==='ArrowLeft'?-1:1;
   if(e.shiftKey&&mode()==='wipe')dividerAt(split+2*d);else choose(index+d);return
 }
 if(e.repeat)return;
 const k=e.key.toLowerCase();
 if(k==='home')choose(0);
 if(k==='end')choose(shots.length-1);
 if(k==='1')engage('v1');
 if(k==='2')engage('wipe');
 if(k==='3')engage('v2');
 if(k==='z')$('zoom').click();
 if(k==='h')clean();
 if(k==='m'){if(document.body.classList.contains('clean'))clean();toggleStrip()}
 if(k==='f')fullscreen();
 if(k==='escape'){
   if(document.body.classList.contains('clean'))clean();
   else if(!strip.hidden)toggleStrip(false);
   else scaleAt(1);
 }
});
window.addEventListener('keyup',e=>{if(e.code==='Space')flash(false)});
window.addEventListener('blur',()=>flash(false));
new ResizeObserver(fit).observe(stage);
choose(index);
document.documentElement.dataset.ready='yes';
</script>
</body>
</html>
'''


def main():
    parser = argparse.ArgumentParser(description='Build the offline HBP plate viewer.')
    parser.add_argument('--previous', type=Path, default=ROOT.parent/'HBP_Studio')
    parser.add_argument('--current', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=ROOT/'Compare.html')
    args=parser.parse_args()
    if args.output.suffix.lower() != '.html':
        parser.error('--output must be an HTML file')
    shots=collect(args.previous,args.current)
    payload=json.dumps(shots,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
    args.output.write_text(HTML.replace('__PLATES__',payload),encoding='utf8')
    print(f'Wrote {args.output}  ({len(shots)} shots, 16 pairs, {args.output.stat().st_size:,} bytes)')


if __name__ == '__main__':
    main()
