import {installArt} from './film/paintings.js'
import {buildStudy} from './film/office.js'
import {buildDeep} from './film/deep.js'
import {stableNear,stabilizeWindows} from './film/stable.js'
import {dressHall} from './film/vault.js'
import {skyControls} from './weather.js'
let vaultControl
import {buildHighlands} from './film/hills.js'
import {buildClock} from './film/horology.js'
import {carve} from './film/fit.js'
import {createLake} from './film/river.js'
import {buildPitch} from './film/field.js'
let localPass=null
function installScenery(){
 const clock={value:0},ctx={model,renderer,clock,T,scene,camera,mist,haze}
 for(const o of all){
   const name=o.parent.name+o.name
   if(!/C(15|11|13|16|37)_/.test(name))continue
   o.geometry=carve(T,o.geometry,[-100.8,-85.4,12,27.94,30,37.35])
   o.geometry=carve(T,o.geometry,[-85.48,-78.35,17.96,21.98,31.29,37])
 }
 const skyMat=dressHall({...ctx,fire})
 stabilizeWindows({model,T})
 vaultControl=skyControls(skyMat,clock)
 if(fire){scene.remove(fire);fire.geometry.dispose();fire.material.dispose();fire=null}
 const tick=buildClock(ctx)
 buildPitch(ctx)
 const hills=buildHighlands(ctx)
 const lake=createLake(ctx)
 installArt(T,buildStudy(ctx)).then(invalidate)
 const deep=buildDeep(ctx)
 const close=new T.Vector3(-93.1,33.77,-19.97)
 const pause=()=>document.hidden||mode!=='live'
 let next=0
 function loop(t){
    if(!pause()&&t>next&&model.visible&&(camera.position.distanceTo(close)<16||camera.position.distanceTo(hallPos)<23||camera.position.y< -35.2)){next=t+40;invalidate()}
    requestAnimationFrame(loop)
 }
 requestAnimationFrame(loop)
 return ()=>{
   deep.root.visible=false; if(!model.visible)return
   clock.value=performance.now()*.001
   tick({});hills();vaultControl.tick()
   if(!cut&&!renderer.clippingPlanes.length&&$('surface').value==='pbr'&&!budgetGPU)lake.update({})
   deep.tick(clock.value,camera)
 }
}
import {explorer} from './walk.js'
let tour
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
import * as T from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'

const $=id=>document.getElementById(id)
const paths={
  overlay:'M3 4h15v13H3z M6 13l4-4 5 5 M7 20h14V8 M14 7h.1',
  help:'M12 2a10 10 0 1 1 0 20a10 10 0 1 1 0-20 M9 9a3 3 0 1 1 5 2.2q-2 1.4-2 3 M12 17h.1',
  snap:'M3 6h5l2-3h4l2 3h5v14H3z M16.4 13a4.4 4.4 0 1 0-8.8 0a4.4 4.4 0 0 0 8.8 0',
  save:'M12 3v12m-5-5l5 5 5-5M4 15v5h16v-5',
  sun:'M12 2v2m0 16v2m10-10h-2M4 12H2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5 M12 7a5 5 0 1 1 0 10a5 5 0 1 1 0-10',
  cube:'M3 7l9-5 9 5v10l-9 5-9-5z M3 7l9 5 9-5 M12 12v10',
  slice:'M2 13l10-6 10 6-10 6z M12 3v6m0 8v5 M6 7V4l6-2 6 3v2 M6 15v4l6 3 6-3v-4',
  drag:'M9 7l-5 5 5 5m6-10l5 5-5 5',
  expand:'M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6',
  reset:'M4 10a8.5 8.5 0 1 1 1.5 7M3 4v7h7',
  x:'M5 5l14 14M5 19L19 5',
  aperture:'M12 2a10 10 0 1 1 0 20a10 10 0 1 1 0-20M14 2.5L8 12m13-4H10m10 10-6-10m-4 13.5l6-10M3 16h11M4 6l6 10',
  orbit:'M12 8a4 4 0 1 1 0 8a4 4 0 1 1 0-8 M5 9C-4 12 4 19 15 17s9-9 2-9 M17 4v5h5',
  prev:'M15 5l-7 7 7 7',next:'M9 5l7 7-7 7'}
document.querySelectorAll('[data-i]').forEach(el=>el.insertAdjacentHTML('afterbegin','<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[el.dataset.i]+'"/></svg>'))
const buttons=[...document.querySelectorAll('[data-mode]')]
const survey=JSON.parse($('dataset').textContent),shots=survey.cameras,stage=$('stage'),canvas=$('canvas'),photo=$('photo')
$('dataset').remove()
let index=0,mode='live',cut=false,free=false,renderPending=false,split=.5,toastTimer,ready=false,focal=36
let renderer,camera,scene,controls,model,sun,hemi,sky,all=[],lights=[],hiddenNames=[],clip=new T.Plane()
const haze={value:new T.Color(.228,.295,.307)},mist={value:1}
let bare=false,fire=null,budgetGPU=false
const cloths=[]
const hallPos=new T.Vector3(-62,7,37), hallLayers=[]
const scenePoint=([x,y,z])=>new T.Vector3(x,z,-y)
const sceneArray=v=>[v.x,-v.z,v.y].map(n=>Number(n.toFixed(6)))
const width=36,rad=T.MathUtils.degToRad
let plateAspect=0,plateURL=''
const gateWidth=()=>plateAspect&&mode==='live'?36:width*Math.max(1,camera.aspect/(16/9))
const held=new Set()
const pad=i=>String(i).padStart(2,'0')
function toast(t){$('toast').textContent=t;$('toast').hidden=false;clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').hidden=true,2200)}
function invalidate(){if(!renderPending&&ready){renderPending=true;requestAnimationFrame(draw)}}
function draw(){
  renderPending=false
  if(!ready||mode==='render')return
  const height=camera.position.y
  const gate=Math.min(camera.position.distanceTo(hallPos),camera.position.distanceTo(scenePoint([-284,255,26])),camera.position.distanceTo(scenePoint([48,0,0])))
  const near=height< -35.7?.069:stableNear(camera,T,T.MathUtils.clamp(Math.max((height-112)*.031,(gate-145)*.009),.065,3.5))
  if(Math.abs(near-camera.near)>.0001){camera.near=near;camera.updateProjectionMatrix()}
  const distant=!cut&&camera.position.distanceTo(hallPos)>108
  for(const h of hallLayers)h.visible=!distant
  if(fire)fire.visible=model.visible&&!distant&&!cut&&$('surface').value==='pbr'
  tour?.beforeDraw()
  localPass?.()
  if(!tour?.renderInterior())renderer.render(scene,camera)
  $('height').textContent='Z '+sceneArray(camera.position)[2].toFixed(1)+' m'
}
function makeRenderer(){
  renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false,preserveDrawingBuffer:true,powerPreference:'high-performance'})
  const gl=renderer.getContext(),dbg=gl.getExtension('WEBGL_debug_renderer_info')
  budgetGPU=!!(dbg&&/swiftshader|llvmpipe|software/i.test(gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL)))
  renderer.setPixelRatio(Math.min(devicePixelRatio,budgetGPU?1:1.65))
  renderer.outputColorSpace=T.SRGBColorSpace
  renderer.toneMapping=T.AgXToneMapping
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
  renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true
  renderer.localClippingEnabled=true
  scene=new T.Scene()
  camera=new T.PerspectiveCamera(45,1,.055,6800)
  controls=new OrbitControls(camera,canvas)
  controls.minDistance=.06;controls.maxDistance=1400
  controls.zoomSpeed=.8;controls.rotateSpeed=.60
  controls.addEventListener('change',invalidate)
  // The HDRI is embedded in the local page, like the camera stills and geometry.
  const hdr=atob($('env').textContent.trim());$('env').remove()
  const buf=new Uint8Array(hdr.length)
  for(let i=0;i<buf.length;i++)buf[i]=hdr.charCodeAt(i)
  const raw=new HDRLoader().parse(buf.buffer)
  sky=new T.DataTexture(raw.data,raw.width,raw.height,T.RGBAFormat,raw.type)
  sky.colorSpace=T.LinearSRGBColorSpace
  sky.minFilter=sky.magFilter=T.LinearFilter;sky.flipY=true
  sky.mapping=T.EquirectangularReflectionMapping;sky.needsUpdate=true
  scene.background=sky
  // Retain the 2K visible sky, reduce the size of the prefiltered light probe.
  const step=budgetGPU?4:2,w=raw.width/step,h=raw.height/step,env=new Uint16Array(w*h*4)
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const b=(y*raw.width+x)*step*4
    env.set(raw.data.subarray(b,b+4),4*(y*w+x))
  }
  const ibl=new T.DataTexture(env,w,h,T.RGBAFormat,raw.type)
  ibl.colorSpace=sky.colorSpace;ibl.minFilter=ibl.magFilter=T.LinearFilter
  ibl.mapping=sky.mapping;ibl.flipY=true;ibl.needsUpdate=true
  scene.environment=ibl
  scene.environmentRotation.set(.11,2.28,0)
  scene.backgroundRotation.copy(scene.environmentRotation)
  hemi=new T.HemisphereLight(0xffeeee,0x796958,1.4)
  sun=new T.DirectionalLight(0xffebc6,3);sun.position.set(-286,128,90);sun.target.position.set(0,22,0)
  sun.castShadow=true;sun.shadow.mapSize.setScalar(budgetGPU?1536:3072)
  Object.assign(sun.shadow.camera,{left:-145,right:145,top:144,bottom:-144,near:30,far:530})
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.bias=-.00013;sun.shadow.normalBias=.039;sun.shadow.radius=1.6
  scene.add(sun.target,sun,hemi)
  function fill(p,c,w,d){
    const l=new T.PointLight(c,w,d,2);l.position.copy(scenePoint(p));scene.add(l);lights.push(l)
  }
  for(let x of [-48,-55,-62,-69,-76])fill([x,-37,4.25],0xffb35d,33,11)
  fill([44.91,18.34,70.04],0xffe7be,3.8,6.8)
  fill([43.52,16.45,64.71],0xffba71,5.7,4.6)
  fill([42.2,14.8,69.64],0xe3f2ff,6.6,6.1)
  fill([-76.28,-37,3.35],0xffcb8c,12,7.4)
}
function grade(){
  if(!renderer)return
  const v=$('sun').value
  const p=v==='blue'?[.116,.115,0x7b9bc9,0x414759,.28,0xbcdafa,.59,.97]:v==='flat'?[.48,.42,0xe4ebf6,0xbdb9af,.87,0xe5e9f2,1.08,1.09]:[.238,.227,0xb4d2e4,0x756b63,.57,0xffdcaf,3.31,1.04]
  const room=[3,4,9,10,19].includes(index),hall=[5,6,11].includes(index)
  const f=v==='flat'?1:hall?.27:room?.55:1
  scene.environmentIntensity=p[0]*f;scene.backgroundIntensity=p[1]
  haze.value.setRGB(...(v==='blue'?[.062,.117,.196]:v==='flat'?[.34,.4,.44]:[.228,.295,.307]))
  mist.value=v==='flat'?.57:1
  hemi.color.set(p[2]);hemi.groundColor.set(p[3]);hemi.intensity=p[4]*f;sun.color.set(p[5]);sun.intensity=p[6]*(hall?.28:1.)
  renderer.toneMappingExposure=p[7]
  invalidate()
}
function focusLight(){
  const pitch=index>=16&&index<=18
  const room=[3,4,9,10,19].includes(index),hall=[5,6,11].includes(index)
  const center=pitch?[-284,255,15]:room?[44,19,65]:hall?[-62,-37,5]:[0,0,22]
  const r=pitch?125:room?21:hall?29:166
  sun.target.position.copy(scenePoint(center));sun.position.copy(sun.target.position).add(new T.Vector3(-286,106,90))
  Object.assign(sun.shadow.camera,{left:-r,right:r,top:r,bottom:-r,near:30,far:780})
  sun.shadow.camera.updateProjectionMatrix();sun.shadow.normalBias=room||hall?.009:.046
  renderer.shadowMap.needsUpdate=true
}
const clay=new T.MeshStandardMaterial({color:0xc6c1b6,roughness:.86,side:T.DoubleSide})
const wire=new T.MeshBasicMaterial({color:0x1e3738,wireframe:true,side:T.DoubleSide})
const normal=new T.MeshNormalMaterial({side:T.DoubleSide})
const areas={}
for(const [key,c] of Object.entries({A:0xe3ac62,H:0x407db5,C:0xd3d0c5,T:0x516e64,Q:0x9b5051}))areas[key]=new T.MeshStandardMaterial({color:c,side:T.DoubleSide})
function surface(){
  const mode=$('surface').value
  const map={pbr:null,clay,wire,normal}
  all.forEach(o=>{o.material=mode==='group'?(areas[o.region]||clay):map[mode]||o.orig})
  invalidate()
}
function setupMesh(){
  const treated=new Set(),fires=new Map();model.updateMatrixWorld(true)
  model.traverse(o=>{
    if(!o.isMesh)return
    all.push(o);o.orig=o.material;o.region=(o.parent.name.match(/^[AHCTQ]\d/)||o.name.match(/^[AHCTQ]\d/)||['C'])[0][0]
    if(o.region==='H')hallLayers.push(o)
    if(/^Q08/.test(o.parent.name)||/^Q08/.test(o.name))cloths.push(o)
    let m=o.material
    o.castShadow=o.region!=='T'||!/^T0[12]/.test(o.parent.name+o.name)
    o.receiveShadow=true
    if(/^T03/.test(o.parent.name)||/^T03/.test(o.name))o.castShadow=false
    if(m.name==='flame'){
      const attr=o.geometry.attributes.position
      for(let n=0;n<attr.count;n++){
        const v=new T.Vector3().fromBufferAttribute(attr,n).applyMatrix4(o.matrixWorld)
        const id=[v.x,v.y,v.z].map(x=>Math.round(x*3)).join(',')
        if(!fires.has(id))fires.set(id,{v,count:1})
        else{const h=fires.get(id);h.v.add(v);h.count++}
      }
    }
    if(treated.has(m))return
    treated.add(m)
    for(const t of [m.map,m.normalMap,m.roughnessMap])if(t)t.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),4)
    let key='other'
    if(/^stone|^ashlar|^trim|^rock|^slate|^floor|^tile|^wood|^walnut|^oak/.test(m.name))key='masonry'
    if(/^turf|^pine|^hill|^qgrass|^qmud/.test(m.name))key='natural'
    if(m.name==='lake'){key='lake';m.metalness=.056;m.roughness=.252;m.envMapIntensity=.22}
    if(['bronze','gold','iron','silver','patina'].includes(m.name))key=m.name==='patina'?'patina':'metal'
    if(['flame','starlight'].includes(m.name))m.emissiveIntensity=7.2
    if(['stained','amber','ruby','azure','skyvault'].includes(m.name))key='glass'
    if(/^q(red|green|silver|gold|blue|black|cream)/.test(m.name))key='fabric'
    m.customProgramCacheKey=()=>key
    m.onBeforeCompile=s=>{
      s.uniforms.uMist=mist;s.uniforms.uAir=haze
      s.vertexShader='varying vec3 vLand;\n'+s.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvLand=(modelMatrix*vec4(transformed,1.)).xyz;')
      s.fragmentShader=`uniform float uMist;uniform vec3 uAir;varying vec3 vLand;
        float hsh(vec3 a){a=fract(a*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
        float grain(vec3 a){vec3 p=floor(a);vec3 f=fract(a);f=f*f*(3.-2.*f);
        return mix(mix(mix(hsh(p),hsh(p+vec3(1,0,0)),f.x),mix(hsh(p+vec3(0,1,0)),hsh(p+vec3(1,1,0)),f.x),f.y),mix(mix(hsh(p+vec3(0,0,1)),hsh(p+vec3(1,0,1)),f.x),mix(hsh(p+vec3(0,1,1)),hsh(p+vec3(1)),f.x),f.y),f.z);}
        float densityAt(float f){return exp(-.05556*max(0.,mix(cameraPosition.y,vLand.y,f)+37.));}
        `+s.fragmentShader
      const inject=(slot,src)=>{let tag='#include <'+slot+'>';s.fragmentShader=s.fragmentShader.replace(tag,tag+'\n'+src+'\n')}
      if(key==='lake')inject('normal_fragment_maps',`
        vec2 q=vLand.xz;float a=grain(vLand*vec3(.21,.1,1.2))-.5;
        float c=grain(vLand*vec3(.43,.11,2.03))-.5;
        normal=normalize(normal+mat3(viewMatrix)*vec3(.014*c,0.,.067*a+.039*c));`)
      if(key==='masonry')inject('color_fragment',`
        float wash=.65*grain(vLand*vec3(.26,.042,.26))+.23*grain(vLand*.83)+.12*grain(vLand*6.47);
        diffuseColor.rgb*=mix(.38,1.42,smoothstep(.13,.82,wash));`)
      if(key==='natural'||key==='fabric')inject('color_fragment',key==='natural'?
        'diffuseColor.rgb*=.45+.55*grain(vLand*.068)+.37*grain(vLand*.38)+.23*grain(vLand*3.6);':
        'diffuseColor.rgb*=.6+.38*grain(vLand*1.28)+.3*grain(vLand*14.);')
      if(key==='glass')inject('emissivemap_fragment','totalEmissiveRadiance*=.38+.48*grain(vLand*.67)+.39*grain(vLand*4.);')
      if(key==='metal'||key==='patina')inject('metalnessmap_fragment',`
        float fleck=grain(vLand*vec3(5.,3.7,5.))*.57+grain(vLand*42.)*.29+grain(vLand*137.)*.14;
        float polished=smoothstep(.29,.67,fleck);
        vec3 burnish=diffuseColor.rgb*(.59+1.32*polished);
        diffuseColor.rgb=mix(vec3(.018,.035,.031),burnish,smoothstep(.24,.49,fleck));
        `+(key==='patina'?'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.34,.21,.094),smoothstep(.6,.76,fleck));':'')+`
        metalnessFactor=mix(.21,.92,polished);
        roughnessFactor=clamp(roughnessFactor+.22-.32*polished,.205,.82);`)
      if(key==='lake')inject('lights_fragment_end','reflectedLight.indirectSpecular*=.19;')
      s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
        float sightLine=length(cameraPosition-vLand);
        float low=.277778*(densityAt(.112702)+densityAt(.887298))+.444444*densityAt(.5);
        float extinction=mix(.000129,.00063,clamp((sightLine-180.)/1470.,0.,1.))+.00119*low;
        outgoingLight=mix(uAir,outgoingLight,exp(-extinction*sightLine*uMist));
        outgoingLight=mix(vec3(dot(outgoingLight,vec3(.21,.72,.07))),outgoingLight,.855);
        #include <opaque_fragment>`)
    }
  })
  scene.add(model)
  // Only the clustered flame positions are used to draw the local scattering highlight.
  if(fires.size){
    const g=new T.BufferGeometry()
    const centers=[...fires.values()].filter(a=>a.count>6).map(a=>a.v.multiplyScalar(1/a.count))
    g.setFromPoints(centers)
    const sm=new T.ShaderMaterial({blending:T.AdditiveBlending,transparent:true,depthTest:true,depthWrite:false,
      vertexShader:`void main(){vec4 v=modelViewMatrix*vec4(position,1.);v.z+=.044;
        gl_Position=projectionMatrix*v;gl_PointSize=clamp(256.*projectionMatrix[1][1]/max(-v.z,.001),3.,80.);}`,
      fragmentShader:`void main(){float d=distance(gl_PointCoord,vec2(.5))*2.;
        float g=max(0.,exp(-5.5*d)-.005);gl_FragColor=vec4(1.,.675,.311,g*.61);}`})
    fire=new T.Points(g,sm);fire.renderOrder=3;scene.add(fire)
  }
}
function applyCut(){
  const axis=$('axis').value,val=Number($('level').value)
  clip.normal.copy(scenePoint(axis==='z'?[0,0,-1]:axis==='x'?[-1,0,0]:[0,-1,0]));clip.constant=val
  $('limit').textContent=val.toFixed(1)+' m'
  const planes=cut?[clip]:[]
  for(let m of new Set([clay,wire,normal,...Object.values(areas),...all.map(o=>o.orig)])){
    m.clippingPlanes=planes;m.clipShadows=true
  }
  $('cutPanel').hidden=!cut;$('cut').classList.toggle('on',cut)
  if(renderer)renderer.shadowMap.needsUpdate=true
  invalidate()
}
function presetCut(){
  const a=$('axis').value
  let [min,max,val]=a==='z'?[-38,101,[3,4,5,10,11].includes(index+1)?68:9]:a==='x'?[-404,119,shots[index].eye[0]]:[-120,341,shots[index].eye[1]]
  if(a!=='z')val=Math.max(min,Math.min(max,shots[index].at[a==='x'?0:1]))
  Object.assign($('level'),{min,max,value:val});applyCut()
}
function resize(){
  let w=stage.clientWidth,h=stage.clientHeight
  if(mode!=='live'||plateAspect){const aspect=mode==='live'?plateAspect:16/9;w=Math.min(w,h*aspect);h=w/aspect}
  $('frame').style.width=w+'px';$('frame').style.height=h+'px'
  if(!renderer)return
  renderer.setSize(Math.round(w),Math.round(h),false);camera.aspect=w/h;setFocal(focal)
}
function setFocal(lens){
  focal=Number(lens);$('focal').value=focal
  $('fnum').textContent=$('lensValue').textContent=focal+' mm'
  if(!camera)return
  // When the full-window stage is wider than the reference, expand the gate horizontally.
  $('gate').textContent='焦距 · 片门 '+gateWidth().toFixed(1)+' mm'
  camera.fov=T.MathUtils.radToDeg(2*Math.atan(gateWidth()/(2*focal*camera.aspect)))
  camera.updateProjectionMatrix();invalidate()
}
function refreshUI(){
  const s=shots[index]
  for(let [i,el] of [...$('rail').children].entries())el.classList.toggle('on',i===index)
  const el=$('rail').children[index]
  if(el)el.scrollIntoView({block:'nearest',inline:'nearest',behavior:'smooth'})
  $('index').textContent=s.id+' / '+shots.length
  $('shotName').textContent=s.title
  $('station').textContent=s.id+'   /   '+s.label.toUpperCase()
  photo.src=s.img
  $('lensPanel').hidden=true
  $('height').textContent='Z '+s.eye[2].toFixed(1)+' m'
  $('timber').hidden=mode!=='live'||index<16||index>18;$('look').hidden=mode==='render';$('status').hidden=mode!=='live'
  $('plateBtn').hidden=mode!=='live';$('plate').hidden=$('plateTools').hidden=!plateAspect||mode!=='live'
  $('reset').hidden=mode!=='live';$('bgTip').hidden=mode==='live'
  $('bgTip').textContent=mode==='compare'?'CYCLES   /   THREE.JS':'CYCLES   ·   '+s.lens+' mm'
  $('hint').textContent=mode==='compare'?'拖动分隔线，对照同一机位的离线渲染和实时画面':mode==='render'?'Cycles 静帧　·　方向键切换机位　·　H 净画面':'拖动环绕　·　右键平移　·　滚轮推进　·　双击选取目标　·　WASD 移动'
}
function pick(i){
  index=(i+shots.length)%shots.length
  const shot=shots[index]
  if(controls){
    focusLight();grade()
    camera.position.copy(scenePoint(shot.eye));controls.target.copy(scenePoint(shot.at));controls.update()
    controls.enabled=mode==='live'&&!free
  }
  if(cut){cut=false;applyCut()}
  setFocal(shot.lens);refreshUI();invalidate()
}
function setMode(next){
  if(tour?.active())tour.leave()
  if(next!=='render'&&!ready)return
  const reset=mode==='compare'||next==='compare'||mode==='render'
  mode=next;buttons.forEach(b=>b.classList.toggle('on',b.dataset.mode===mode))
  $('wipe').hidden=mode!=='compare';photo.hidden=mode==='live';canvas.hidden=mode==='render'
  setSplit(.5)
  resize()
  if(reset)pick(index)
  else refreshUI()
  if(controls)controls.enabled=mode==='live'&&!free
}
function setSplit(x){
  split=Math.min(.995,Math.max(.005,x))
  $('bar').style.left=(split*100)+'%';photo.style.clipPath=mode==='compare'?'inset(0 '+((1-split)*100)+'% 0 0)':'none'
}
function saveBlob(blob,file){
  const url=URL.createObjectURL(blob);const a=document.createElement('a')
  a.href=url;a.download=file;a.click();setTimeout(()=>URL.revokeObjectURL(url),15000)
}
function exportCamera(){
  const s=shots[index],live=mode==='live'
  const info={format:'HBP-camera-1',eye:live?sceneArray(camera.position):s.eye,at:live?sceneArray(controls.target):s.at,
    lens:live?focal:s.lens,sensorWidth:live?gateWidth():width,aspect:live?camera.aspect:16/9,station:s.id,...(tour?.active()?tour.info():{})}
  saveBlob(new Blob([JSON.stringify(info,null,2)],{type:'application/json'}),'HBP_'+s.id+'_camera.json')
}
async function snap(){
  const c=document.createElement('canvas'),ctx=c.getContext('2d')
  if(mode==='render'){
    await photo.decode();c.width=photo.naturalWidth;c.height=photo.naturalHeight;ctx.drawImage(photo,0,0)
  }else{
    draw();c.width=canvas.width;c.height=canvas.height;ctx.drawImage(canvas,0,0)
    if(mode==='live'&&plateAspect){
      ctx.globalAlpha=Number($('alpha').value)/100;ctx.drawImage($('plate'),0,0,c.width,c.height);ctx.globalAlpha=1
    }
    if(mode==='compare'){
      await photo.decode();ctx.beginPath();ctx.rect(0,0,split*c.width,c.height);ctx.clip()
      ctx.drawImage(photo,0,0,c.width,c.height)
    }
  }
  c.toBlob(blob=>saveBlob(blob,'HBP_'+shots[index].id+'_'+mode+'.png'))
}
function clean(on=!document.body.classList.contains('clean')){
  document.body.classList.toggle('clean',on)
  if(on)toast('H 或 Esc 恢复界面')
  resize()
}
function bind(){
  shots.forEach((s,i)=>{
    const b=document.createElement('button')
    b.className='shot';b.title=s.label
    b.innerHTML='<span class="img"><img draggable="false" alt=""><span class="num">'+s.id+'</span></span><span class="cap">'+s.title+'<small>'+s.lens+' mm</small></span>'
    b.querySelector('img').src=s.img;b.onclick=()=>pick(i);$('rail').appendChild(b)
  })
  $('rail').addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){e.preventDefault();$('rail').scrollLeft+=e.deltaY}},{passive:false})
  for(const v of [14,18,24,35,50,85]){
    const b=document.createElement('button');b.innerText=v;b.onclick=()=>setFocal(v);$('primes').appendChild(b)
  }
  function clearPlate(){
    if(plateURL)URL.revokeObjectURL(plateURL)
    plateURL='';plateAspect=0;$('plate').removeAttribute('src')
    $('plate').hidden=$('plateTools').hidden=true;$('plateBtn').classList.remove('on')
    resize()
  }
  $('plateBtn').onclick=()=>$('localFile').click()
  $('localFile').onchange=async e=>{
    const file=e.target.files[0];if(!file)return
    e.target.value=''
    if(!/^image\/(png|jpeg|webp)$/.test(file.type)){toast('请选择 PNG、JPEG 或 WebP 图片');return}
    clearPlate()
    try{
      const img=$('plate');plateURL=URL.createObjectURL(file);img.src=plateURL;await img.decode()
      plateAspect=img.naturalWidth/img.naturalHeight
      img.hidden=$('plateTools').hidden=false;$('plateBtn').classList.add('on');resize()
    }catch(e){clearPlate();toast('无法解码这张参考图')}
  }
  $('alpha').oninput=()=>{
    $('pct').textContent=$('alpha').value+'%';$('plate').style.opacity=Number($('alpha').value)/100
  }
  $('removePlate').onclick=clearPlate
  $('prev').onclick=()=>pick(index-1);$('next').onclick=()=>pick(index+1)
  $('reset').onclick=()=>pick(index)
  $('timber').onclick=()=>{
    bare=!bare
    for(const o of cloths)o.visible=!bare
    $('timber').textContent=bare?'展示帷幕':'查看木构'
    $('timber').classList.toggle('on',bare);renderer.shadowMap.needsUpdate=true;invalidate()
  }
  $('cut').onclick=()=>{cut=!cut;if(cut)presetCut();else applyCut()}
  $('level').oninput=applyCut;$('axis').onchange=presetCut
  $('focal').oninput=()=>setFocal($('focal').value)
  $('lens').onclick=()=>$('lensPanel').hidden=!$('lensPanel').hidden
  $('drive').onclick=()=>{
    free=!free;controls.enabled=!free
    $('drive').classList.toggle('on',free);$('drive').lastChild.textContent=free?'自由':'环绕'
    $('hint').textContent=free?'拖动改变视线　·　WASD 移动　·　Q / E 升降　·　Shift 加速':'拖动环绕　·　右键平移　·　滚轮推进　·　双击选取目标　·　WASD 移动'
  }
  $('surface').onchange=surface;$('sun').onchange=grade
  $('export').onclick=exportCamera;$('capture').onclick=snap
  $('help').onclick=()=>$('manual').showModal();$('dismiss').onclick=()=>$('manual').close()
  $('clean').onclick=()=>clean();$('exitClean').onclick=()=>clean(false)
  $('manual').onclick=e=>{if(e.target===$('manual')&&(e.offsetX<0||e.offsetY<0||e.offsetX>$('manual').offsetWidth||e.offsetY>$('manual').offsetHeight))$('manual').close()}
  buttons.forEach(b=>b.onclick=()=>setMode(b.dataset.mode))
  $('handle').onpointerdown=e=>$('handle').setPointerCapture(e.pointerId)
  $('handle').onpointermove=e=>{
    if(!$('handle').hasPointerCapture(e.pointerId))return
    const rect=$('frame').getBoundingClientRect();setSplit((e.clientX-rect.left)/rect.width)
  }
  const v=new T.Vector3(),ray=new T.Raycaster()
  canvas.addEventListener('dblclick',e=>{
    if(mode!=='live'||!ready||tour?.active())return
    const r=canvas.getBoundingClientRect()
    ray.setFromCamera({x:(e.clientX-r.left)*2/r.width-1,y:1-(e.clientY-r.top)*2/r.height},camera)
    const hit=ray.intersectObjects(all,false).find(x=>x.object.visible&&(!cut||clip.distanceToPoint(x.point)>=0))
    if(!hit)return
    controls.target.copy(hit.point);controls.update();invalidate()
    const name=hit.object.parent.name.match(/^[ACTHQ]\d/)?hit.object.parent.name:hit.object.name
    toast(name+'   ·   '+hit.distance.toFixed(2)+' m')
  })
  let p0=null
  canvas.addEventListener('pointerdown',e=>{
    if(free&&mode==='live'&&ready){p0=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)}
  })
  canvas.addEventListener('lostpointercapture',()=>p0=null)
  canvas.addEventListener('pointermove',e=>{
    if(!p0||!free||mode!=='live'||!ready)return
    const dx=e.clientX-p0[0],dy=e.clientY-p0[1];p0=[e.clientX,e.clientY]
    const angles=new T.Euler().setFromQuaternion(camera.quaternion,'YXZ')
    angles.y-=.003*dx;angles.x=T.MathUtils.clamp(angles.x-.003*dy,-1.555,1.555);angles.z=0
    camera.quaternion.setFromEuler(angles)
    const d=controls.target.distanceTo(camera.position)
    controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(v),d)
    invalidate()
  })
  canvas.addEventListener('wheel',e=>{
    if(!free||mode!=='live'||!ready)return
    const speed=Math.min(25,Math.max(.52,camera.position.distanceTo(controls.target)*.09))
    camera.getWorldDirection(v).multiplyScalar(-Math.sign(e.deltaY)*speed)
    controls.target.add(v);camera.position.add(v);invalidate()
  })
  addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey||$('manual').open||!$('loader').hidden)return
    const k=e.key.toLowerCase()
    if(k==='escape'){clean(false);$('lensPanel').hidden=true}
    if(e.target.matches('select:focus,input:focus')&&k.startsWith('arrow'))return
    if($('paper').open)return
    if(k==='h'&&!e.repeat)clean()
    if(tour?.active())return
    if(k==='r')pick(index)
    if(k==='arrowleft')pick(index-1)
    if(k==='arrowright')pick(index+1)
    if(/^[1-9]$/.test(k))pick(+k-1)
    if(!e.repeat&&['w','a','s','d','q','e','shift'].includes(k)&&ready&&mode==='live'){
      held.add(k);if(held.size===1){last=performance.now();requestAnimationFrame(move)}
    }
  })
  addEventListener('keyup',e=>held.delete(e.key.toLowerCase()))
  addEventListener('blur',()=>held.clear())
  new ResizeObserver(resize).observe(stage)
}
let last=0
const forward=new T.Vector3(),right=new T.Vector3(),delta=new T.Vector3()
function move(now){
  if(!held.size||mode!=='live'||!ready){held.clear();return}
  const d=camera.position.distanceTo(controls.target)
  let speed=T.MathUtils.clamp(d*.24,2.7,38)*(held.has('shift')?4:1)*Math.min(.08,(now-last)/1000)
  last=now
  camera.getWorldDirection(forward);right.crossVectors(forward,camera.up).normalize()
  delta.set(0,+held.has('e')-held.has('q'),0)
  delta.addScaledVector(right,+held.has('d')-held.has('a'))
  delta.addScaledVector(forward,+held.has('w')-held.has('s')).normalize().multiplyScalar(speed)
  camera.position.add(delta);controls.target.add(delta);invalidate()
  requestAnimationFrame(move)
}
async function main(){
  bind();refreshUI()
  try{
    photo.src=shots[0].img
    $('loader').innerHTML='<div>载入三维模型</div>'
    $('loader').style.background='linear-gradient(#0b10144a,#0b10145c),url('+shots[0].img+') center/cover'
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))
    const raw=atob($('asset').textContent.trim())
    const bytes=new Uint8Array(raw.length)
    for(let i=0;i<bytes.length;i++)bytes[i]=raw.charCodeAt(i)
    $('asset').remove()
    const glb=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
    $('loader').firstChild.textContent='读取网格和贴图'
    const result=await new GLTFLoader().parseAsync(glb,'')
    $('loader').firstChild.textContent='准备实时光照'
    model=result.scene;makeRenderer();setupMesh();grade();resize();localPass=installScenery()
    ready=true;pick(0)
    tour=explorer({$,scene,vaultControl,renderer,model,camera,controls,canvas,stage,all,sun,hemi,mist,lights,invalidate,toast,resize,clean,setFocal,grade,focusLight,
      prepare(){
        if(free)$('drive').click()
        if(plateAspect)$('removePlate').click()
        held.clear()
        if(cut){cut=false;applyCut()}
        if(mode!=='live')setMode('live')
        $('surface').value='pbr';surface();controls.enabled=false
      },
      getIndex:()=>index,lightIndex:i=>{index=i;grade();focusLight()},
      exit:i=>{pick(i);resize()},
      library:async()=>{
        let raw=atob($('wing').textContent.trim())
        const bytes=new Uint8Array(raw.length)
        for(let i=0;i<raw.length;i++)bytes[i]=raw.charCodeAt(i)
        const glb=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
        const wing=(await new GLTFLoader().parseAsync(glb,'')).scene
        $('wing').remove()
        return wing
      }
    })
    draw()
    document.documentElement.dataset.ready='webgl'
  }catch(err){
    console.error(err);ready=false;renderer=null;camera=null;controls=null;setMode('render')
    buttons.filter(b=>b.dataset.mode!=='render').forEach(b=>b.disabled=true)
    toast('此浏览器未能加载 WebGL 2，已切换至 Cycles 静帧。')
    document.documentElement.dataset.ready='stills'
  }
  $('loader').hidden=true
}
main()
