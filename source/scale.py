"""Build the offline lens review after exporting shot lists and scale audits."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf8"))


def readings(name):
    """Collect the measured downward and nearest distances, in metres."""
    report = (ROOT / "reference" / f"scale-{name}.md").read_text(encoding="utf8")
    out = {}
    for line in report.split("### 眼点附近的实体", 1)[1].split("\n## ", 1)[0].splitlines():
        cells = [col.strip() for col in line.strip("|").split("|")]
        if len(cells) == 5 and " · " in cells[1] and cells[0] != "机位":
            group, value = cells[1].split(" · ")
            out[cells[0].split()[0]] = [group, float(value), float(cells[3].split(" · ")[1])]
    return out


def build():
    school, campus = readings("school"), readings("campus")
    wing = {s[0]: s[1:] for s in load("assets/wing.json")["shots"]}
    shots = []
    for k in ("Dorm", "Potions", "Bed", "Bench", "Hearth", "Stairs", "Archive", "Practice"):
        title, eye, target, lens = wing[k]
        shots.append(dict(id=k, title=title, eye=eye, at=target, lens=lens,
                          path=f"studies/{k}.jpg", ray=school[k], old={"Dorm":17,"Potions":19}.get(k)))
    for c in load("assets/survey.json")["cameras"]:
        k = c["id"]
        shots.append(dict(c, path=f"review/{k}.jpg", ray=campus[k],
                          air=k in "01 02 03 08 09 13 15 16 17 18".split()))
    assert len(shots) == len({s["id"] for s in shots}) == 28
    for s in shots:
        x,y,z = [a-b for a,b in zip(s["at"], s["eye"])]
        s["pitch"] = round(math.degrees(math.atan2(z, math.hypot(x,y))), 1)
    data = json.dumps(shots, ensure_ascii=False, allow_nan=False).replace("<", r"\u003c")
    (ROOT / "Scale.html").write_text(PAGE.replace("__SHOTS__", data), encoding="utf8")


PAGE = r"""<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>镜头尺度检查 · 霍格沃茨</title>
<style>
:root{color-scheme:dark;--line:#303437;--ink:#f1eee8;--muted:#a3a8a9;--gold:#e5be83;--back:#131516}
*{box-sizing:border-box}
body{margin:0;background:var(--back);color:var(--ink);font:14px/1.6 system-ui,"PingFang SC",sans-serif;font-variant-numeric:tabular-nums;height:100vh;height:100dvh;display:grid;grid-template-rows:62px minmax(0,1fr) auto}
a,button,select{color:inherit;text-decoration:none;font:inherit;cursor:pointer}
button,select{border:1px solid var(--line);background:#1c1f21;border-radius:5px;padding:5px 12px}
a:hover,button:hover,select:hover{color:var(--gold)}
:focus-visible{outline:2px solid var(--gold);outline-offset:2px}
header,nav,.tools,.controls,footer,.rail,.toggle{display:flex;align-items:center;gap:14px;min-width:0}
header,.tools{justify-content:space-between}
header{border-bottom:1px solid var(--line);padding:0 24px}
.brand{display:flex;align-items:center;gap:12px;font-size:16px;font-weight:540;letter-spacing:.08em}
svg{stroke:var(--gold);fill:none;stroke-width:1.6}
nav{font-size:13px;color:var(--muted);gap:26px}
nav a:last-child{color:var(--gold)}
main{display:grid;grid-template-columns:minmax(0,1fr) 302px;min-height:0}
section{display:grid;grid-template-rows:minmax(0,1fr) auto;background:#090a0b;min-width:0;min-height:0}
.stage{display:grid;place-items:center;min-height:0;container-type:size;position:relative}
figure{position:relative;margin:0;width:min(100cqw,177.77778cqh);aspect-ratio:16/9}
figure img{display:block;width:100%;height:100%;object-fit:contain}
.guides:after{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(to right,#fff6 1px,transparent 1px),linear-gradient(#fff6 1px,transparent 1px);background-size:33.33333% 33.33333%}
.tools{background:var(--back);padding:12px 20px;border-top:1px solid var(--line);font-size:13px}
.controls{gap:6px}
.controls button{min-width:36px;padding:5px 9px}
select{width:174px;max-width:40vw}
aside{overflow:auto;border-left:1px solid var(--line);padding:24px}
small,.mono,dt{color:var(--muted)}
.mono,dd{font-family:ui-monospace,Menlo,monospace;letter-spacing:-.035em}
.kicker{font-size:11px;letter-spacing:.15em;color:var(--gold);text-transform:uppercase}
h1{font:normal 28px/1.4 "Songti SC",serif;margin:6px 0 16px}
.toggle{gap:0}
.toggle button{flex:1;padding:6px 0;font-size:13px;border-radius:4px 0 0 4px}
.toggle button+button{border-radius:0 4px 4px 0}
button[aria-pressed=true]{background:var(--gold);border-color:var(--gold);color:#211e19}
p{color:var(--muted);font-size:12px;line-height:1.8;margin:10px 0}
dl{display:grid;grid-template-columns:1fr 1fr;gap:16px 8px;border-block:1px solid var(--line);padding:18px 0;margin:18px 0}
dt{font-size:12px}dd{font-size:20px;margin:0}
dd small{font-size:12px;margin-left:4px}
.note{font-size:13px;color:#d0d2d2;line-height:1.8}
.warn{color:var(--gold)}
footer{border-top:1px solid var(--line);padding:12px 20px 8px}
.rail{gap:10px;overflow-x:auto;scrollbar-width:thin;scrollbar-color:#45494c transparent;padding:2px 2px 7px}
.rail button{flex:none;text-align:left;background:none;border:0;padding:0;color:var(--muted);font-size:12px}
.rail img{display:block;width:120px;aspect-ratio:16/9;object-fit:cover;margin-bottom:4px;border-radius:3px;opacity:.67}
.rail :is(button:hover,[aria-current=true]) img{opacity:1;outline:2px solid var(--gold)}
.rail [aria-current=true]{color:var(--gold)}
[hidden]{display:none!important}
@media(max-width:850px),(max-height:520px){
 body{height:auto;display:flex;flex-direction:column}
 main{display:contents}header{height:54px;padding:0 12px}
 .stage{aspect-ratio:16/9;width:100%}.tools{padding:9px 12px}
 aside{order:4;padding:16px 18px;border-left:none;border-top:1px solid var(--line)}
 nav{gap:12px;font-size:12px}.brand{font-size:14px;gap:6px;letter-spacing:0}
 footer{padding:8px 10px 2px}.rail img{width:100px}
 dl{grid-template-columns:repeat(4,1fr);margin:12px 0;padding:12px 0}
 dd{font-size:16px}.kicker{float:right;padding-top:8px}h1{font-size:21px;margin:0 0 10px}
}
@media(max-width:570px){.wide{display:none}nav{gap:10px}.brand svg{width:22px}select{width:35vw;padding:5px}.tools{gap:4px}dl{grid-template-columns:1fr 1fr}.kicker{letter-spacing:.07em}}
</style>
<header>
 <div class="brand"><svg width="29" height="29" viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="13.5"/><path d="M16 0v8m0 16v8M0 16h8m16 0h8M10 12h12v8H10z"/></svg>镜头尺度检查</div>
 <nav><a href="reference/scale-school.md">校舍<span class="wide">实测</span></a><a href="reference/scale-campus.md">校园<span class="wide">实测</span></a><a href="Scout.html">勘景 ↗</a></nav>
</header>
<main>
 <section>
  <div class="stage"><figure id="frame"><a id="original" target="_blank" rel="noopener" title="在新标签页中打开原图"><img id="photo" alt=""></a></figure></div>
  <div class="tools">
   <div class="controls"><button id="prev" aria-label="上一镜">←</button><select id="pick" aria-label="选择镜头"></select><button id="next" aria-label="下一镜">→</button></div>
   <div class="controls"><button id="grid" aria-pressed="false">三分线</button><a class="wide" id="open" target="_blank" rel="noopener">　原图 ↗</a></div>
  </div>
 </section>
 <aside aria-live="polite">
  <div id="kicker" class="kicker mono"></div>
  <h1 id="title"></h1>
  <div id="compare">
   <div class="toggle"><button id="before"></button><button id="after"></button></div>
   <p>焦距与构图均有调整。可比较空间观感，前后画面无法叠图对位。</p>
  </div>
  <dl>
   <div><dt>镜头焦距</dt><dd id="lens"></dd></div>
   <div><dt>水平视场</dt><dd id="fov"></dd></div>
   <div><dt>距地眼高</dt><dd id="height"></dd></div>
   <div><dt>世界 Z</dt><dd id="world"></dd></div>
  </dl>
  <div id="advice" class="note"></div>
  <p id="ray"></p>
  <p>按 36 mm 片宽计算水平视场。世界 Z 是相机在本场景中的标高。</p>
 </aside>
</main>
<footer><div id="rail" class="rail" aria-label="镜头列表"></div></footer>
<script>
'use strict';
const shots=__SHOTS__, el=id=>document.getElementById(id), pad=n=>String(n).padStart(2,'0');
let index=0;
function metric(id,value,unit){
 const node=el(id);
 node.textContent=value??'—';
 if(value!=null){const u=document.createElement('small');u.textContent=unit;node.appendChild(u)}
}
function show(i,old=false){
 index=(i+shots.length)%shots.length;
 const s=shots[index], lens=old?s.old:s.lens, angle=360*Math.atan(18/lens)/Math.PI;
 const [group,down,near]=s.ray;
 const src=old?s.path.replace('.jpg','-before.jpg'):s.path;
 el('photo').alt=s.title+(old?' · 改前':'')+' · '+lens+' mm';
 el('photo').src=el('original').href=el('open').href=src;
 el('title').textContent=s.title;
 el('kicker').textContent=(s.label?'校园':'教学与生活区')+'　/　'+s.id+(old?'　改前':'');
 el('compare').hidden=!s.old;
 if(s.old){
  el('before').textContent='改前 '+s.old+' mm';el('after').textContent='当前 '+s.lens+' mm';
  el('before').setAttribute('aria-pressed',old);el('after').setAttribute('aria-pressed',!old);
 }
 metric('lens',lens,'mm');metric('fov',angle.toFixed(1),'°');
 metric('world',old?null:s.eye[2].toFixed(2),'m');
 metric('height',old||s.air?null:down.toFixed(3),'m');
 let notes=[];
 if(angle>=90)notes.push('水平视场超过 90°，边缘拉伸明显，判断尺寸请参考中央区域与实测值。');
 if(old)notes.push('改前仅保留焦距记录，无法核实旧机位的眼高。');
 else if(s.air)notes.push('空中机位。向下射线的距离不代表站立眼高。');
 else if(down>2)notes.push('机位高于常规站姿，俯看时会多见一部分台面和地面。');
 else if(!notes.length)notes.push('眼高取光心至正下方首个表面的距离，地毯、铺板或踏步会影响读数。');
 el('advice').textContent=notes.join(' ');el('advice').classList.toggle('warn',angle>=90||!!s.air||down>2);
 el('ray').textContent=old?'':'俯仰 '+(s.pitch>0?'+':'')+s.pitch.toFixed(1)+'°　·　最近表面 '+near.toFixed(3)+' m\n向下首面 '+group+'　·　'+down.toFixed(3)+' m';
 el('ray').style.whiteSpace='pre-line';
 el('pick').selectedIndex=index;
 const rail=el('rail'),btn=rail.children[index];
 for(const b of rail.children)b.setAttribute('aria-current',b===btn);
 rail.scrollLeft+=btn.getBoundingClientRect().left-rail.getBoundingClientRect().left-(rail.clientWidth-btn.offsetWidth)/2;
}
shots.forEach((s,i)=>{
 const btn=document.createElement('button'),img=document.createElement('img');
 img.src=s.path;img.alt='';btn.append(img,pad(i+1)+'　'+s.title);btn.onclick=()=>show(i);
 el('rail').append(btn);
 el('pick').add(new Option(pad(i+1)+' / '+shots.length+'　'+s.title,i));
});
el('pick').onchange=e=>show(+e.target.value);
el('prev').onclick=()=>show(index-1);el('next').onclick=()=>show(index+1);
el('before').onclick=()=>show(index,true);el('after').onclick=()=>show(index);
el('grid').onclick=()=>el('grid').setAttribute('aria-pressed',el('frame').classList.toggle('guides'));
document.addEventListener('keydown',e=>{
 if(e.target===el('pick')||e.ctrlKey||e.altKey||e.metaKey)return;
 if(['ArrowLeft','ArrowRight'].includes(e.key)){e.preventDefault();show(index+(e.key==='ArrowLeft'?-1:1))}
});
show(0);
</script>
</html>"""

if __name__ == "__main__":
    build()
