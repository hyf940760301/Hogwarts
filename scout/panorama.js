import * as T from 'three'

const $=id=>document.getElementById(id)
const {maps,views}=JSON.parse($('maps').textContent)
$('maps').remove()
const canvas=$('sphere'), img=$('fallback'), status=$('progress')
const deg=T.MathUtils.radToDeg, rad=T.MathUtils.degToRad
const clamp=T.MathUtils.clamp
const camera=new T.PerspectiveCamera(70,1,.01,12), scene=new T.Scene()
const mat=new T.ShaderMaterial({
  uniforms:{plate:{value:null}},side:T.BackSide,
  vertexShader:'varying vec3 dir;void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec3 dir;uniform sampler2D plate;void main(){
    vec3 r=normalize(dir);
    vec2 uv=vec2(.5+atan(r.x,-r.z)/6.283185307,.5+asin(clamp(r.y,-1.,1.))/3.14159265);
    // Use the shorter longitudinal derivative across the ±180 degree wrap.
    vec2 dx=dFdx(uv),dy=dFdy(uv);
    dx.x-=floor(dx.x+.5);dy.x-=floor(dy.x+.5);
    gl_FragColor=textureGrad(plate,uv,dx,dy);
    #include <colorspace_fragment>
  }`
})
scene.add(new T.Mesh(new T.SphereGeometry(4,64,36),mat))
const nav=views.map((v,j)=>{
  const b=document.createElement('button'),n=document.createElement('i')
  n.textContent=v.file.slice(0,2)
  b.append(n,v.title)
  b.setAttribute('aria-keyshortcuts',String(j+1))
  b.title=v.title+'（'+(j+1)+'）'
  b.onclick=()=>choose(j)
  document.querySelector('nav').appendChild(b)
  return b
})
let renderer,yaw=0,pitch=0,fov=70,i=0,tid=0,ready=false,selected=null
const cache=[], loader=new T.TextureLoader(), pointers=new Map()
const heading=()=>Math.atan2(views[i].forward[0],views[i].forward[1])
const clean=value=>document.body.classList.toggle('clean',value)
function fallback(){
  renderer=null; canvas.hidden=true; img.hidden=false
  document.querySelector('.toolbar').hidden=true
  $('note').hidden=true
  $('readout').textContent='WebGL 2 不可用，显示全景展开图'
  clean(false)
}
try{
  renderer=new T.WebGLRenderer({canvas})
  renderer.setPixelRatio(Math.min(2,devicePixelRatio))
}catch{fallback()}

function draw(){
  if(!renderer||!ready)return
  pitch=clamp(pitch,rad(-89.95),rad(89.95))
  fov=clamp(fov,25,109)
  camera.fov=fov
  camera.rotation.set(pitch,-yaw,0,'YXZ')
  camera.updateProjectionMatrix()
  renderer.render(scene,camera)
  const azimuth=(Math.round(deg(yaw+heading()))%360+360)%360
  $('readout').textContent='方位 '+String(azimuth).padStart(3,'0')+'°　俯仰 '+Math.round(deg(pitch))+'°　垂直视角 '+Math.round(fov)+'°'
  Array.from($('looks').children).forEach((b,j)=>b.setAttribute('aria-pressed',j===selected))
}
function resize(){
  if(!renderer)return
  renderer.setSize(innerWidth,innerHeight,false)
  camera.aspect=innerWidth/Math.max(1,innerHeight)
  draw()
}
function reset(){
  selected=null; yaw=0; pitch=rad(views[i].pitch); fov=views[i].fov
  draw()
}
function look(k){
  const [,at,lens]=views[i].looks[k]
  const [x,y,z]=at.map((v,j)=>v-views[i].eye[j])
  yaw=Math.atan2(x,y)-heading()
  pitch=Math.atan2(z,Math.hypot(x,y))
  fov=lens;selected=k; draw()
}
function choose(k){
  const target=i=(k+views.length)%views.length, token=++tid
  const view=views[i]
  nav.forEach((b,j)=>b.setAttribute('aria-pressed',i===j))
  document.querySelector('h1').textContent=view.title
  $('info').textContent=view.label+'  /  Z '+view.eye[2].toFixed(2)+' m'
  $('looks').replaceChildren(...view.looks.map(([label],j)=>{
    const b=document.createElement('button')
    b.textContent=label;b.onclick=()=>look(j)
    return b
  }))
  if(!renderer){
    img.src=maps[i];status.hidden=true
    document.documentElement.dataset.view=i;return
  }
  ready=false; status.hidden=false; status.textContent='加载全景…'
  delete document.documentElement.dataset.view
  const show=tex=>{
    if(token!==tid||!renderer)return
    mat.uniforms.plate.value=tex;ready=true
    reset();status.hidden=true;document.documentElement.dataset.view=i
  }
  if(cache[i])return show(cache[i])
  loader.load(maps[i],tex=>{
    tex.colorSpace=T.SRGBColorSpace
    tex.wrapS=T.RepeatWrapping
    tex.anisotropy=Math.min(4,renderer?.capabilities.getMaxAnisotropy()||1)
    cache[target]=tex; show(tex)
  },undefined,()=>{
    if(token===tid)status.textContent='图像未能载入，请重新选择机位'
  })
}
// The Blender camera has horizontal sensor fit. The target lies ten metres
// along the sightline. Its position is for orientation, not a scene depth pick.
function exportCamera(){
  if(!renderer||!ready)return
  const eye=views[i].eye, a=heading()+yaw, c=Math.cos(pitch)
  const at=[c*Math.sin(a),c*Math.cos(a),Math.sin(pitch)].map((v,j)=>eye[j]+v*10)
  const aspect=camera.aspect
  const data={format:'HBP-camera-1',eye,at,aspect,sensorWidth:36,
    lens:18/(Math.tan(rad(fov*.5))*aspect),station:views[i].file,source:'HBP-Panorama-04'}
  const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}))
  const aLink=document.createElement('a')
  aLink.href=url;aLink.download='HBP_360_'+views[i].file+'.json'
  document.body.appendChild(aLink);aLink.click();aLink.remove()
  setTimeout(()=>URL.revokeObjectURL(url),2500)
}
function zoom(amount){
  fov+=amount;selected=null;draw()
}
$('export').onclick=exportCamera
$('home').onclick=reset
$('in').onclick=()=>zoom(-6)
$('out').onclick=()=>zoom(6)
$('clean').onclick=()=>clean(true)
$('show').onclick=()=>clean(false)
function span(){
  const [p,q]=pointers.values()
  return Math.hypot(p.x-q.x,p.y-q.y)
}
let tap=null
canvas.onpointerdown=e=>{
  if(e.button!==0)return
  canvas.setPointerCapture(e.pointerId)
  pointers.set(e.pointerId,e)
  tap=pointers.size===1?e:null
}
canvas.onlostpointercapture=e=>pointers.delete(e.pointerId)
canvas.onpointercancel=e=>{pointers.delete(e.pointerId);tap=null}
canvas.onpointerup=e=>{
  pointers.delete(e.pointerId)
  if(tap&&Math.hypot(e.x-tap.x,e.y-tap.y)<5)clean(false)
  tap=null
}
canvas.onpointermove=e=>{
  if(!pointers.has(e.pointerId))return
  const origin=pointers.get(e.pointerId), d=pointers.size===2?span():1
  pointers.set(e.pointerId,e);selected=null
  if(pointers.size===2){
    fov=deg(2*Math.atan(Math.tan(rad(fov/2))*Math.max(d,1)/Math.max(span(),1)))
  }else{
    const rate=2*Math.tan(rad(fov/2))/Math.max(1,innerHeight)
    yaw-=(e.x-origin.x)*rate
    pitch+=(e.y-origin.y)*rate
  }
  draw()
}
canvas.ondblclick=reset
canvas.addEventListener('wheel',e=>{
  e.preventDefault()
  zoom(Math.sign(e.deltaY)*3)
},{passive:false})
addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.altKey||e.defaultPrevented||document.querySelector('dialog[open]'))return
  const key=e.key.toLowerCase()
  if(key>='1'&&key<='9'&&Number(key)<=views.length)return choose(Number(key)-1)
  if(key==='['||key===']')return choose(i+(key==='['?-1:1))
  if(!renderer)return
  if(key==='escape')return clean(false)
  if(key==='h'&&!e.repeat)return clean(!document.body.classList.contains('clean'))
  if(key==='r'||key==='home')return reset()
  if(key==='+'||key==='=')return zoom(-4)
  if(key==='-')return zoom(4)
  if(!['arrowleft','arrowright','arrowup','arrowdown'].includes(key))return
  e.preventDefault()
  const change=rad(e.shiftKey?1:5)
  if(key==='arrowleft')yaw-=change
  if(key==='arrowright')yaw+=change
  if(key==='arrowup')pitch+=change
  if(key==='arrowdown')pitch-=change
  selected=null;draw()
})
addEventListener('resize',resize)
canvas.addEventListener('webglcontextrestored',()=>{resize();draw()})
function readPlace(){
 const current=views.findIndex(v=>v.file===location.hash.slice(1))
 choose(Math.max(0,current))
}
addEventListener('hashchange',readPlace)
resize();readPlace()
