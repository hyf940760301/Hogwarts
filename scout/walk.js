import {studyStops,inStudy,studyGround,studyHint,studyF} from './studyWalk.js'
import {buildBath} from './film/bath.js'
import {gildedEgg} from './film/egg.js'
import {buildHoard} from './film/hoard.js'
import {fitPart} from './film/fit.js'
import {cabinetPair} from './film/cabinet.js'
import {buildShop,shopLights} from './film/shop.js'
import {innerFinish,westLights} from './film/additions.js'
import {makeThreshold} from './film/seventh.js'
import {buildHearth} from './film/hearth.js'
import {interior} from './interior.js'
import {meter} from './meter.js'
import * as T from 'three'
import {point,tower,indexMeshes,walkSurface,walk} from './ground.js'
import {life} from './life.js'
import wingData from '../assets/wing.json'
const entries=[
 ['dorm','五床宿舍',[.12,22.79,5.4],[-.16,28.6,6.76]],
 ['rest','壁炉休息室',[-.12,15.2,5.4],[-5.81,15.16,6.9]],
 ['desk','窗边书桌',[1.83,15,5.4],[3.8,15,6.36]],
 ['sill','休息室门槛',[0,9.41,5.4],[0,7.91,5.41]],
 ['vista','楼梯厅回望',[-.33,9.13,5.4],[3.51,0,6.83]],
 ['gallery','东侧画廊',[5.265,-4.17,7.92],[6.937,-3.352,8.971]],
 ['pivot','旋转梯枢轴',[0,2.18,5.4],[4.8,1.42,8.6]],
 ['stairs','楼梯厅',[.6,-5,0],[-1.5,3.27,4.76]],
 ['south','楼梯厅南门',[0,-6.57,0],[0,1,2.04]],
 ['class','魔药教室',[9.36,-.79,0],[20.78,.44,1.53]],
 ['pot','魔药操作台',[13.72,.43,0],[14.94,1.93,1.01]],
 ['seventh','七楼挂毯长廊',[-5.45,-3.3,0],[-7.1,0,1.66]],
 ['threshold','七楼双扇门',[-3.85,0,0],[-7.16,0,1.96]],
 ['vault','有求必应屋',[-11.1,0,0],[-19.1,0,1.92]],
 ['wish','西翼门廊',[-8.3,0,0],[-20,0,2.15]],
 ['magic','咒语练习室',[-12.1,0,0],[-21,4.8,1.17]],
 ['cabinet','消失柜前',[-19.9,.11,0],[-23.5,-2.46,1.77]],
 ['bath','级长盥洗室',[-26.1,0,0],[-33.1,2.8,1.73]],
 ['egg','金蛋近看',[-32.3,4.73,0],[-32.3,2.4,.61]],
 ['shop','古董店',[-70.65,0,.016],[-64.17,.76,1.66]],
 ['shopDoor','古董店消失柜',[-69.34,0,.016],[-72.44,0,1.72]],
 ['court','礼堂前院',[-32,-23.8,.069],[-41,-37,2.48],'campus'],
 ['gate','大礼堂正门',[-35,-37,.069],[-48,-37,2.41],'campus'],
 ['skyhall','大礼堂魔法天顶',[-63.05,-37,.0246],[-70.01,-38.16,18.9],'campus'],
 ['hall','大礼堂长桌',[-48,-37,.0246],[-77,-37,5.96],'campus'],
 ['high','教授席',[-73.4,-37,.0246],[-46,-37,4.27],'campus'],
 ['bridge','高架桥',[-12,-25.58,.075],[30,-16,3.5],'campus'],
 ['cloister','中庭',[44.656,-11,.04],[44.656,16,8],'campus'],
 ['timber','木廊桥',[-16.6,20.3,.15],[14,32,1.86],'campus'],
 ['belfry','钟楼机械室',[-93.1,20.66,30.325],[-93.1,12.85,33.66],'campus'],
 ...studyStops,
 ['blacklake','黑湖水下',[-127,-262,-53.24],[-125,-245,-51.4],'campus'],
 ['westyard','西回廊',[-74.5,2,.039],[-86.4,0,3.49],'campus'],
 ['cliff','船屋崖阶',[-70,-65,-2.81],[-47,-65,-11.83],'campus'],
 ['quay','船屋栈道',[-78.38,-91,-35.495],[-78.38,-108,-34.1],'campus'],
 ['boarding','低位登船台',[-78.48,-111.3,-36.491],[-75,-94,-31.89],'campus'],
 ...tower.starts.map(s=>[s.id,s.title,s.foot,s.look,'tower']),
 ['grass','球场草坪',[-297,256,5.008],[-355,255,19],'campus'],
 ['trail','高地入口',[-289.46,167,4.975],[-281.72,188,9.5],'campus'],
 ['seat','北看台',[-284,297.1,43.418],[-317,245,23],'campus']
]
export const stops=Object.fromEntries(entries.map(([id,title,start,look,area='school'])=>[id,{id,title,start,look,area}]))
const clamp=T.MathUtils.clamp
const unique=new T.Vector3()
export function explorer(ctx){
 const {$,scene,renderer,camera,controls,canvas,stage,toast,model,sun,hemi,lights}=ctx
 let kind='',area='',home='dorm',foot=[0,0,0],yaw=0,pitch=0,oldIndex=0,oldSun,lightMode,switched=0
 let wing,school,campus,schoolData,loading,ground,substance,loc,aim
 let mx=0,my=0,base=0,elevation=0,global=false,markers=[],pointer,keys=new Set(),last=0,moving=false
 const exterior=lights.map(l=>[l.position.clone(),l.intensity,l.color.clone(),l.distance])
 const cut=new T.Plane(new T.Vector3(0,-1,0),1)
 // The live wing has one transforming chamber. Its west neighbour sits
 // 18 m east of the film set's bath, beside the original chamber.
 function studyAction(){
   studyF(home,foot,jump,at=>{
     const v=point(at).sub(point(foot));v.y-=1.63
     yaw=Math.atan2(-v.x,-v.z);pitch=Math.atan2(v.y,Math.hypot(v.x,v.z));sync()
   })
 }
 const diveControls=['q','e'].map((key,i)=>{
   const b=document.createElement('button')
   b.type='button';b.dataset.key=key;b.hidden=true
   b.textContent=i?'E 上浮':'Q 下潜';$('places').parentElement.insertBefore(b,$('book'));return b
 })
 const westClock={value:0}
 // Reuse the real point-light pool so the room, brass and water share one
 // lighting pass and returning to the campus restores every old fixture.
 const studyLights=[
   [[-106.9,19.55,33.75],0x72edff,7.4,5.1],
   [[-113.2,20.65,34.4],0xffbc6a,18,8],
   [[-108.2,16,35.2],0xffc885,12,8],
   [[-111.05,24.96,36.78],0x8aaec8,24,9.2],
   [[-104.89,20.9,36.16],0x96b7d5,16,8.3]
 ].map(([v,c,w,d])=>({p:point(v),c:new T.Color(c),w,d}))
 function illuminateStudy(map){
   sun.intensity=map?.34:.094
   scene.environmentIntensity=map?.26:.119
   hemi.color.set(0x9fb9ca);hemi.intensity=map?.81:.253
   renderer.toneMappingExposure=map?1.09:1.04
   lights.forEach((l,i)=>{
     const f=studyLights[i]
     if(!f){l.intensity=0;return}
     l.position.copy(f.p);l.color.copy(f.c)
     l.intensity=f.w*(map?.61:1);l.distance=f.d
   })
 }
 let egg,cabinets,hoard,store,baths,gate
 let gateWanted=false,afterGate=0
 function openGate(v){
   if(gateWanted===v)return
   gateWanted=v;gate.setOpen(v);afterGate=performance.now()+4200
 }
 function approachGate(){
   if(area!=='school')return
   if(foot[0]>0)openGate(false)
   else if(foot[0]<-2.5&&Math.abs(foot[1])<2.7&&foot[2]<2.4)openGate(true)
 }
 const extras=[]
 const west={
   open:()=>cabinets?.open(),
   ready:()=>cabinets?.isOpen(),
   set:v=>{cabinets.toggle(v);sync()},
   egg:()=>egg?.isOpen,
   dive:()=>{egg.toggle();sync()}
 }
 // A rose window closes the live west end. The flight uses a through portal here.
 function westGlass(group){
   const panel=document.createElement('canvas')
   panel.width=1024;panel.height=1792
   const draw=panel.getContext('2d')
   const rng=(()=>{let s=18463;return ()=>((s=Math.imul(s,1664525)+1013904223>>>0)/4294967296)})()
   const shades=['#165467','#205466','#356c7b','#275a61','#56878b','#336878','#2b5466']
   draw.fillStyle='#1a2123';draw.fillRect(0,0,1024,1792)
   const poly=(v,c,sw=6)=>{
     draw.beginPath();for(const [x,y] of v)draw.lineTo(x,y)
     draw.closePath();draw.fillStyle=c;draw.fill()
     draw.lineWidth=sw;draw.strokeStyle='#1e2221';draw.stroke()
   }
   for(let i=0;i<=14;i++)for(let j=-1;j<23;j++){
     const x=72*i+36*(j&1),y=86*j
     poly([[x-36,y],[x,y-86],[x+36,y],[x,y+86]],rng()<.074?'#c9a25c':shades[Math.floor(rng()*shades.length)])
   }
   for(let i=0;i<2;i++){
     draw.save();draw.translate(512,i?1283:545)
     draw.scale(i?.465:1,i?.465:1)
     for(let j=0;j<24;j++){
       const brass=j%2?'#c6994a':'#95642d'
       poly([[-60,341],[0,433],[60,341],[0,322]],brass)
       poly([[0,43],[-49,226],[0,j%3===0?367:292],[49,226]],j%3===0?'#f0cf8d':'#91b4ad')
       poly([[0,64],[-22,212],[0,272],[22,212]],j%3===0?'#b07d3d':'#427581')
       draw.rotate(Math.PI/12)
     }
     for(let r of [422,327,104,87,63]){
       draw.beginPath();draw.arc(0,0,r,0,Math.PI*2)
       if(r===63){draw.fillStyle='#ffe6a9';draw.fill()}
       draw.lineWidth=14;draw.strokeStyle='#201e18';draw.stroke()
       draw.lineWidth=6;draw.strokeStyle='#c2a164';draw.stroke()
     }
     draw.restore()
   }
   const texture=new T.CanvasTexture(panel);texture.colorSpace=T.SRGBColorSpace
   const light=new T.MeshBasicMaterial({map:texture,side:T.DoubleSide})
   const lead=new T.MeshStandardMaterial({color:0x453a2b,metalness:.62,roughness:.47})
   const pane=new T.Mesh(new T.PlaneGeometry(5.45,9.28),light)
   pane.rotation.y=Math.PI*.5;pane.position.set(-59.054,4.5,0);group.add(pane)
   function muntin(y,z,h,w){
     const bar=new T.Mesh(new T.BoxGeometry(.134,h,w),lead)
     bar.position.set(-58.977,y,z);group.add(bar)
   }
   for(let y of [1.2,3.48,4.1])muntin(y,0,.067,5.13)
   for(let z of [-1.84,-1.03,1.03,1.84])muntin(2,z,4.13,.085)
   for(let r of [2.24,1.76,.57]){
     const ring=new T.Mesh(new T.TorusGeometry(r,.045,7,64),lead)
     ring.position.set(-58.953,6.32,0);ring.rotation.y=Math.PI/2;group.add(ring)
   }
 }
 function installWest(){
   for(const mesh of meshes){
     const code=stateKey(mesh)
     if(/^U1/.test(code))mesh.geometry=fitPart(T,mesh.geometry,code)
     if(code==='D03'){
       // Move the star wheel away from the newly opened teaching-room door.
       const g=mesh.geometry.clone(),p=g.attributes.position
       for(let i=0;i<p.count;i++)if(p.getX(i)<-22.57)p.setZ(i,p.getZ(i)-2.63)
       g.computeBoundingBox();g.computeBoundingSphere();mesh.geometry=g
     }
   }
   const clock=westClock
   innerFinish({T,wing})
   hoard=buildHoard({T,wing,clock})
   baths=new T.Group();baths.name='West gallery';baths.position.x=18;wing.add(baths)
   buildBath({T,clock,wing:baths})
   egg=gildedEgg({T,clock,wing:baths});egg.setOpen(false)
   westGlass(baths)
   cabinets=cabinetPair({T,wing,clock,study:true})
   store=buildShop({T,wing,clock})
   gate=makeThreshold({T,wing,clock,study:true});gate.setOpen(false)
   {
     const sill=new T.Mesh(new T.BoxGeometry(.82,.122,2.49),new T.MeshStandardMaterial({color:0xa29982,roughness:.79}))
     sill.name='Bath threshold';sill.position.copy(point([-25.16,0,-.062]));wing.add(sill)
   }
   for(const [p,w,c] of [...westLights().map(([[x,y,z],w,c])=>[[x+18,y,z],w,c]),...shopLights()]){
     spots.push({p:point(p),w,c:new T.Color(...c)})
   }
   const original=new Set(meshes)
   wing.traverse(o=>{if((o.isMesh||o.isPoints)&&!original.has(o))extras.push(o)})
   // Only baked geometry belongs in the triangle walker. The dynamically
   // hinged cabinets and the translated pool use their own ground extents.
   schoolData = indexMeshes(wing).filter(h=>!h.o.userData.dormant &&
     (original.has(h.o)||h.o.parent===hoard&&!h.o.material.isShaderMaterial))
   const archiveFloor=walkSurface(schoolData)
   const storeFloor=walkSurface(indexMeshes(store).filter(h=>!h.o.material.isShaderMaterial))
   school=(x,y,z)=>{
     const across=Math.abs(y)
     if(x> -7.75&&x< -6.3&&across<1.3&&z<2.4&&(!gateWanted||!gate.isOpen()))return null
     if(x< -50){
       if(x< -73.34||x> -60.64||across>4.39||x< -71.27&&across<1.31)return null
       return storeFloor(x,y,z)
     }
     if(x< -24.38){
       if(x> -25.59)return across<.989?0:null
       const dx=Math.abs(x+33)
       if(dx>7.48||across>6.74||dx<5.59&&across<4.34)return null
       if(Math.abs(dx-5.96)<.421&&Math.abs(across-4.92)<.427)return null
       if(Math.abs(dx-3.93)<1.69&&Math.abs(across-6.21)<.592)return null
       return 0
     }
     if(!day.practice&&x< -22.32&&Math.abs(y+2.46)<1.158)return null
     return archiveFloor(x,y,z)
   }
 }
 const way=life({$,jump,effect,toast,west}),day=way.state
 const spots=wingData.lights.map(([v,w,c])=>({p:point(v),w,c:new T.Color(...c)}))
 const stateKey=o=>o.parent.name.match(/^[RSDU]\d\d/)?.[0]||o.name.slice(0,3)
 const meshes=[],menisci=[]
 $('vaultWeather').addEventListener('change',e=>{
   ctx.vaultControl.change(Number(e.target.value));ctx.invalidate()
 })
 $('lookSky').addEventListener('click',()=>{
   if(pitch>.76){pitch=.116}
   else {yaw=foot[0]<-69?-Math.PI/2:Math.PI/2;pitch=1.187}
   sync()
 })
 let stove
 let lens=25
 const shading=interior(renderer)
 let contact=true
 $('contact').onclick=()=>{
   contact=!contact
   $('contact').setAttribute('aria-pressed',String(contact))
   if(!contact)shading.release()
   ctx.invalidate()
 }
 const tool=meter(ctx,()=>area==='school'?[...meshes,...extras.filter(o=>{
   if(!o.isMesh||o.material.isShaderMaterial)return false
   for(let p=o.parent;p;p=p.parent)if(!p.visible)return false
   return true
 })]:ctx.all)
 $('optic').onclick=()=>{lens=lens===25?28:lens===28?35:lens===35?22:25;$('optic').textContent=lens+' mm';ctx.setFocal(lens);sync()}
 let fullRatio=renderer.getPixelRatio()
 let group
 for(let {id,title,area} of Object.values(stops)){
    if(!group||group.dataset.area!==area){
      group=document.createElement('optgroup')
      group.dataset.area=area
      group.label={school:'教学与宿舍楼',campus:id==='grass'?'魁地奇球场':'城堡与湖区',tower:'天文塔'}[area]
      $('places').append(group)
    }
    group.append(new Option(title,id))
 }
 async function loadWing(){
   if(wing)return
   $('loader').hidden=false;$('loader').style.background='#0e1519df'
   $('loader').innerHTML='<div>载入教学楼与宿舍</div>'
   try{
     loading??=ctx.library()
     wing=await loading
     wing.visible=false
     const materials=new Set()
     wing.traverse(o=>{
       if(!o.isMesh)return
       meshes.push(o)
       const m=o.material
       if(materials.has(m))return
       materials.add(m)
       m.side=T.DoubleSide
       if(/^(oak|wood|walnut|floor|tile)$/.test(m.name)){
         m.roughness=Math.max(m.roughness,.81)
         if(['oak','walnut','wood'].includes(m.name)){
            const luma=m.color.r*.22+m.color.g*.71+m.color.b*.07
            m.color.lerp(new T.Color(luma*1.14,luma*1.02,luma*.85),.28)
         }
         m.envMapIntensity=.49
       }
       if(['bronze','gold','iron','silver','patina'].includes(m.name)){
         m.roughness=Math.max(m.roughness,m.name==='iron'?.76:.61)
         m.metalness=m.name==='gold'?.88:m.name==='iron'?.68:.79
         m.envMapIntensity=.68
       }
       for(const t of [m.map,m.normalMap,m.roughnessMap])if(t)t.anisotropy=Math.min(renderer.capabilities.getMaxAnisotropy(),4)
       if(['flame','lit'].includes(m.name))m.emissiveIntensity=m.name==='flame'?6:1.56
       if(/^(velvet|moss|wool|linen|oxblood|tassel|rug|rugtrim|wine|red|cloth)$/.test(m.name)){
          m.roughness=.94
          m.customProgramCacheKey=()=>'weave'
          m.onBeforeCompile=s=>{
             s.vertexShader='varying vec3 fabric;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nfabric=position;')
             s.fragmentShader='varying vec3 fabric;\n'+s.fragmentShader.replace('#include <color_fragment>',`
               #include <color_fragment>
               vec3 f=fabric*809.;
               float thread=.92+.066*sin(f.x+f.y+sin(f.z))+.067*cos(f.z*1.8+sin(f.y*1.23));
               float nap=abs(dot(normalize(vViewPosition),normalize(vNormal)));
               diffuseColor.rgb*=thread*(.92+.085*cos(fabric.z*7.+sin(fabric.x*5.)));
               diffuseColor.rgb+=vec3(.055,.031,.018)*pow(1.-nap,4.);
             `)
          }
       }
     })
     schoolData=indexMeshes(wing);school=walkSurface(schoolData)
     installWest()
     scene.add(wing)
     stove=buildHearth({wing,scene,T,renderer})
     let next=0
     function hearthTick(t){
       if(!document.hidden&&wing.visible&&kind==='first'&&(foot[1]>6&&foot[1]<24||foot[0]<-7||t<afterGate)&&t>=next){
          next=t+40;ctx.invalidate()
       }
       requestAnimationFrame(hearthTick)
     }
     requestAnimationFrame(hearthTick)
     // Liquid in the seven physical cauldrons. Each disc lies just above the original meniscus.
     const liquid=new T.MeshStandardMaterial({color:0x307055,roughness:.19,metalness:.17})
     substance=liquid
     for(let x of [10.69,14.8,18.91,22.4])for(let sign of [-1,1]){
       if(x===22.4&&sign<0)continue
       let o=new T.Mesh(new T.CircleGeometry(.143,32),liquid)
       o.rotation.x=-Math.PI/2;o.position.copy(point([x,sign*1.81,1.207]));wing.add(o);menisci.push(o)
     }
   }finally{$('loader').hidden=true}
 }
 function updateWing(){
   if(!wing)return
   for(let o of meshes){
      const id=stateKey(o)
      if(id.startsWith('D'))o.visible=day.practice
      if(/^U1[3-9]/.test(id))o.visible=!day.practice
      if(id==='S20'){
        o.position.z=day.west?-2.84:0
        o.rotation.y=day.west?Math.PI:0
        o.updateMatrixWorld(true)
      }
   }
   hoard.visible=!day.practice
   for(const item of hoard.children)item.visible=hoard.visible
   cabinets.show(!day.practice)
   for(let h of schoolData)if(h.pivot)h.refresh()
   substance.color.set([0x267256,0x7d3eab,0xe69214,0x39dbd5][day.steps])
   substance.emissive.copy(substance.color).multiplyScalar(day.steps?.68:.04)
 }
 function relight(){
    const inside=area==='school',map=kind==='plan'
    let light=area==='tower'?3:foot[0]< -160?16:foot[0]< -41&&foot[0]>-82&&Math.abs(foot[1]+37)<7?5:0
    if(inside||global)light=0
    if(lightMode!==light){
      lightMode=light;ctx.lightIndex(light)
    }
    $('sun').value=day.period===3?'blue':'day'
    ctx.grade()
    if(inside){
      sun.intensity=0
      scene.environmentIntensity=map?.34:[.108,.132,.085,.062][day.period]
      hemi.intensity=map?.94:[.235,.28,.2,.148][day.period]
      hemi.color.set([0xffedde,0xffecdb,0xe5c2b2,0xa5bcdc][day.period])
      renderer.toneMappingExposure=map?1.14:1.09
      for(let m of meshes)if(m.material.name==='stained'||m.material.name==='azure')m.material.emissiveIntensity=[1.58,1.9,.89,.29][day.period]
    }else if(inStudy(home)&&!global){
      illuminateStudy(map)
    }else{
      if(day.period===0){sun.color.set(0xffe5c2);sun.intensity*=.84;scene.backgroundIntensity*=1.17}
      if(day.period===1){hemi.intensity*=1.2;scene.environmentIntensity*=1.28;sun.color.set(0xfff1df)}
      if(map){scene.environmentIntensity=.31;hemi.intensity=.85;ctx.mist.value=.06;sun.intensity=1.66}
      if(map&&!global&&home==='blacklake')renderer.toneMappingExposure=2.68
    }
 }
 function effect(){
   updateWing();relight();sync()
 }
 function lighting(){
   if(area!=='school')return
   const origin=point(foot);origin.y+=1.58
   const special=day.practice&&day.glow
   const pool=spots.map(s=>({...s}))
   if(special)for(let y of [-5.42,5.42])for(let x of [-12,-16,-20])pool.push({p:point([x,y-Math.sign(y)*.83,1.48]),w:240,c:new T.Color(.16,.8,1)})
   for(let s of pool){
     const d=s.p.distanceToSquared(origin)
     s.power=s.w*(s.c.b>s.c.r?[1.13,1.4,.52,.19][day.period]:1)
     s.weight=s.power/(4+d)
   }
   pool.sort((a,b)=>b.weight-a.weight)
   lights.forEach((l,i)=>{
     const s=pool[i]
     l.position.copy(s.p);l.color.copy(s.c)
     // Zero influence at the pool boundary, including when lights swap places.
     const cutoff=pool[lights.length]?.weight||0
     const fade=cutoff?T.MathUtils.smoothstep(s.weight,cutoff,cutoff*1.38):1
     l.intensity=s.power*fade*(kind==='plan'?.024:.058)
     if(s.w===291){const t=performance.now()*.001;l.intensity*=1.24+.145*Math.sin(11*t)+.095*Math.cos(17.6*t)}
     l.distance=s.w>450?11:8
   })
 }
 function outside(){
   lights.forEach((l,i)=>{
     const [p,w,c,d]=exterior[i]
     l.position.copy(p);l.intensity=w;l.color.copy(c);l.distance=d
   })
 }
 function ui(k){
   $('contact').hidden=k!=='first'||area!=='school'||!shading.available()
   if($('contact').hidden)shading.release()
   kind=k;pointer=null;keys.clear();tool.cancel();$('optic').hidden=k==='plan'
   document.body.classList.toggle('touring',!!k)
   $('tour').hidden=!k
   $('scope').hidden=$('north').hidden=k!=='plan'
   $('first').classList.toggle('on',k==='first')
   $('plan').classList.toggle('on',k==='plan')
   document.querySelector('[data-mode="live"]').classList.toggle('on',!k)
   if(!k){canvas.style.cursor='';$('pins').replaceChildren();markers=[]}
   renderer.setPixelRatio(k?Math.min(fullRatio,1.15):fullRatio)
   ctx.resize()
 }
 function leave(){
   ++switched
   if(!kind)return
   way.close();ui('');model.visible=true
   if(wing)wing.visible=false
   outside();$('sun').value=oldSun;lightMode=null
   renderer.clippingPlanes=[]
   ctx.exit(oldIndex)
 }
 async function jump(id,k='first'){
   const p=stops[id]
   if(!p)return
   const ticket=++switched
   way.close();keys.clear()
   try{
     if(p.area==='school')await loadWing()
     if(p.area==='campus'&&!campus)campus=walkSurface(indexMeshes(model))
   }catch(e){loading=null;console.error(e);toast('此设备无法载入楼翼。可先从俯视进入校园。');return}
   if(ticket!==switched)return
   if(!kind){
     oldIndex=ctx.getIndex();oldSun=$('sun').value;ctx.prepare()
   }
   home=id;area=p.area;ground=area==='school'?school:campus
   if(['magic','vault','cabinet'].includes(id)){day.practice=id==='magic';way.save()}
   if(area==='school'){
     const behind=p.start[0]< -7.5
     if(behind)openGate(true)
     if(!behind||day.practice)cabinets.toggle(false)
   }
   model.visible=area!=='school'
   if(wing)wing.visible=!model.visible
   updateWing()
   if(model.visible)outside()
   foot=p.start.slice()
   if(inStudy(home))ground=studyGround
   if(home==='blacklake')ground=(x,y,h)=>y>=-269&&y<=-230&&Math.abs(x+127.8-(y+266)*.116)<=2?h:null
   if(home==='belfry')ground=(x,y,z)=>Math.abs(x+93.1)<5.6&&Math.abs(y-19.97)<1.37?30.325:null
   if(area!=='tower'){
      const z=ground(...foot)
      if(z!=null)foot[2]=z
   }
   const view=id==='pivot'&&day.west?[-p.look[0],...p.look.slice(1)]:p.look
   const v=point(view).sub(point(foot));v.y-=1.63
   yaw=Math.atan2(-v.x,-v.z);pitch=Math.atan2(v.y,Math.hypot(v.x,v.z))
   $('places').value=''
   $('homeFoot').title='回到'+p.title+' · R'
   ui(k);global=false
   if(k==='plan')mapPose(id==='bridge')
   else firstPose()
 }
 function firstPose(){
    global=false
    renderer.clippingPlanes=[]
    $('pins').replaceChildren();markers=[];$('walker').hidden=true
    ctx.setFocal(lens);relight();sync()
 }
 const storey=()=>foot[2]>7.7?7.92:foot[2]>4.8?5.4:0
 const backWall=new T.Plane(new T.Vector3(0,0,1),8.35)
 function mapPose(wide=false,layer){
   global=wide&&area==='campus'
   ctx.setFocal(30)
   ;[mx,my,base]=foot
   if(global){mx=-141;my=118;base=0;elevation=1.27*Math.max(550,500*camera.aspect)}
   else if(home==='blacklake'){
     // Keep the plan camera below the surface; the channel is drawn only
     // underwater. Anchor the map to the bed even if the swimmer surfaced.
     ctx.setFocal(11);base=-55.5;elevation=10.5
   }else if(inStudy(home)){
     mx=-110.64;my=18.51;elevation=32
   }else elevation=home==='belfry'||area==='tower'?32:area==='school'?54:home==='grass'||home==='seat'?200:106
   if(area==='school'){
      base=layer??storey()
      mx=0;my=base===5.4?12:0
      elevation=base>7.7?Math.max(25,20*camera.aspect):base>4.8?Math.max(54,47*camera.aspect):Math.max(64,22*camera.aspect)
      if(base===0){
        mx=-8
        if(foot[0]<-50){mx=-67;elevation=Math.max(18,15*camera.aspect)}
        else if(foot[0]<-24.5){mx=-33;elevation=Math.max(21,19*camera.aspect)}
        else if(foot[0]<-6.5){mx=-20;elevation=Math.max(45,20*camera.aspect)}
      }
   }
   const sliced=area!=='campus'||((home==='belfry'||home==='blacklake'||inStudy(home))&&!global)||(!global&&Math.abs(foot[0]+62)<43&&Math.abs(foot[1]+37)<20)
   cut.constant=base+(area==='school'&&base>4.8?1.66:2.06)
   if(home==='blacklake'&&!global)cut.constant=-37.44
   renderer.clippingPlanes=area==='school'&&base>7.7?[cut,backWall]:sliced?[cut]:[]
   $('scope').textContent=area==='school'?(base>7.7?'看宿舍层':base>4.8?'看底层':'看画廊层'):area==='tower'?(base>64?'看下层':'看上层'):global?'回到局部':'全校'
   relight();pins();sync()
 }
 function pins(){
    $('pins').replaceChildren();markers=[]
    let ids=area==='school'?(base>7.7?['gallery','pivot']:base>4.8?['dorm','rest','pivot']:foot[0]<-50?['shop','shopDoor']:foot[0]<-24.5?['egg','bath','cabinet','vault']:['class','stairs','vault','bath','cabinet','seventh','egg','shop']):area==='tower'?(base>64?['upper','descending']:['lower','ascending']):['hall','court','bridge','cloister','timber','belfry','study','blacklake','westyard','quay','grass','trail','seat','upper']
    if(global)ids=['hall','upper','grass','quay','blacklake','study']
    else if(inStudy(home))ids=[...studyStops.map(v=>v[0]),'belfry']
    else if(home==='blacklake')ids=['blacklake']
    for(const id of ids){
       const p=stops[id]
       const b=document.createElement('button')
       b.className='pin';b.textContent=p.title;b.onclick=()=>jump(id)
       $('pins').append(b)
       const pin=point(p.start)
       if(id==='shopDoor')pin.set(-72.4,1.72,0)
       if(id==='shop')pin.set(-65.4,1,0)
       if(id==='bath')pin.set(-30.13,0,1.8)
       if(id==='egg')pin.set(-32.3,.47,-2.4)
       if(id==='seventh')pin.set(-5.44,0,3.3)
       if(id==='cabinet')pin.set(-23.49,1.7,2.46)
       markers.push([b,pin])
    }
 }
 function projected(){
    camera.updateMatrixWorld()
    const boxes=[]
    function move(el,p){
       const q=unique.copy(p).project(camera),x=(q.x+1)*.5*stage.clientWidth,y=(1-q.y)*.5*stage.clientHeight
       el.style.left=x+'px';el.style.top=y+'px'
       el.hidden=q.z>1||q.z< -1||x<15||x>stage.clientWidth-15||y<16||y>stage.clientHeight-16
       return {x,y}
    }
    const at=point(foot)
    if(home==='blacklake'&&!global)at.y=base+.4
    const walker=move($('walker'),at)
    if(area==='school'&&base!==storey())$('walker').hidden=true
    for(const [el,p] of markers){
       let {x,y}=move(el,p)
       if(!el.hidden&&!$('walker').hidden&&Math.abs(walker.x-x)<53&&Math.abs(walker.y-y)<32){
          y=walker.y+(walker.y>stage.clientHeight-58?-39:39)
          el.style.top=y+'px'
       }
       if(!el.hidden){
          if(boxes.some(([a,b])=>Math.abs(a-x)<88&&Math.abs(b-y)<31))el.hidden=true
          else boxes.push([x,y])
       }
    }
    $('walker').style.transform='translate(-50%,-50%) rotate('+(-yaw)+'rad)'
 }
 function placeLabel(){
   const [x,y,z]=foot
   if(area==='school'&&x< -50)return '古董店'
   if(area==='school'&&x< -24.6)return '级长盥洗室'
   if(area==='school'&&x< -2.5&&x>=-7.5&&z<.24)return '七楼挂毯长廊'
   if(area==='school')return y>22?'五床宿舍':y>8?'壁炉休息室':x>7?'魔药教室':x< -7?(day.practice?'咒语练习室':'有求必应屋'):z>7.7?'上层画廊':z>5.21?'旋转楼梯':z>.18?'西侧石阶':'楼梯厅'
   if(area==='tower')return z>65.99?'天文塔上层':z<62.36?'天文塔下层':'天文塔侧阶'
   if(inStudy(home))return '校长办公室'
   if(home==='blacklake')return foot[2]+1.63>-37?'黑湖水面':'黑湖水下'
   if(home==='belfry'&&area==='campus')return '钟楼机械室'
   if(x< -183)return '魁地奇球场'
   if(x< -42&&x> -82&&Math.abs(y+37)<7)return '大礼堂'
   return y< -81?'船屋':y< -54?'临湖石阶':x>33?'中庭':y>14?'木廊桥':x< -55?'西回廊':x> -22?'高架桥':'礼堂前院'
 }
 function hint(){
    if(kind==='plan')return '拖动平移 · 滚轮缩放 · 点地标落地 · P 返回'
    if(area==='school'){
      if(foot[0]<-50)return '消失柜在店铺西侧 · 回到柜前按 F'
      if(foot[0]<-24.6)return '金蛋在北侧池边 · 东门通往'+(day.practice?'练习室':'有求必应屋')
      if(loc==='七楼挂毯长廊')return gateWanted?'向西穿过双扇门 · 门廊可切换陈设':'靠近西墙的双扇门，门会自动打开'
      if(foot[1]>22)return '向南穿过门洞去壁炉间 · J 课表'
      if(foot[1]>8)return '北面是宿舍 · 南门右转沿西梯下楼'
      if(foot[0]< -10.35)return (day.practice?'东门廊可切换陈设':'西南角是消失柜')+' · 西门通向盥洗室'
      if(foot[0]< -7.5)return '按 F 切换陈设 · 西门通向盥洗室'
      if(foot[0]>7)return '靠近操作台按 F · 东墙是黑板'
      if(foot[2]>7.7)return '沿南廊通往另一侧 · 从接驳处下楼'
      if(foot[2]>5.2)return '北面是休息室 · 向西转下楼 · 枢轴可转梯'
      return '西侧藏物 · 东侧魔药 · 南门去礼堂 · 西北角上楼'
    }
    if(loc==='大礼堂')return '仰望可看魔法天顶 · 顶栏切换天气'
    if(inStudy(home)||home==='belfry')return studyHint(home,foot)
    if(home==='blacklake')return 'WASD 游动 · Q 下潜 · E 上浮 · R 回到起点'
    if(loc==='中庭')return '沿北廊走向天文塔入口 · J 课表'
    return area==='tower'?'东侧有楼梯 · 沿窄梯换层':loc==='礼堂前院'?'西面是礼堂 · 北面回宿舍楼':'WASD 步行 · 拖动转头 · M 俯视 · J 课表'
 }
 function sync(){
   if(!kind)return
   approachGate()
   loc=placeLabel()
   const canSeeSky=loc==='大礼堂'&&kind==='first'
   $('vaultWeather').hidden=$('lookSky').hidden=!canSeeSky
   $('lookSky').textContent=pitch>.76?'平视':'仰望'
   $('places').title='当前位置 · '+loc
   if(kind==='first'){
     camera.position.copy(point(foot));camera.position.y+=1.63
     camera.rotation.set(pitch,yaw,0,'YXZ')
     controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(unique),5)
   }else{
     if(home==='blacklake'&&!global){
       elevation=clamp(elevation,7.2,14.2)
       mx=clamp(mx,-138,-114);my=clamp(my,-275,-224)
     }
     camera.position.set(mx,base+elevation,-my+.002)
     controls.target.set(mx,base,-my)
     camera.lookAt(controls.target)
     projected()
   }
   $('where').textContent=kind==='plan'?(global?'校园总览':area==='school'?(base>7.7?'画廊层':base>4.8?'宿舍层':foot[0]<-50?'古董店':foot[0]<-24.6?'级长盥洗室':foot[0]<-3.29?'七楼西翼':'教室层'):loc):loc
   const compass=['北','东北','东','东南','南','西南','西','西北'][((Math.round(-4*yaw/Math.PI)%8)+8)%8]
   $('bearing').textContent=kind==='plan'?Math.round(elevation)+' m':compass+'   ·   第 '+day.day+' 天'
   $('guide').textContent=hint()
   for(const b of diveControls)b.hidden=home!=='blacklake'||kind!=='first'
   let extra
   if(home==='belfry'&&foot[0]<-96.3)extra=['进入校长办公室',studyAction]
   if(inStudy(home)){
     const text=studyHint(home,foot)
     extra=[text.startsWith('F · ')?text.slice(4).split(' · ')[0]:'俯看冥想盆',studyAction]
   }
   way.context(area,foot,kind==='first',extra)
   ctx.invalidate()
 }
 function first(){if(kind){ui('first');firstPose()}else jump('dorm')}
 function top(){if(!kind)jump('bridge','plan');else if(kind==='plan')first();else{ui('plan');mapPose()}}
 $('first').disabled=$('plan').disabled=false
 $('first').onclick=first;$('plan').onclick=top;$('places').onchange=e=>{jump(e.target.value);e.target.blur()}
 $('homeFoot').onclick=()=>jump(home)
 $('scope').onclick=()=>{
   if(area==='school')mapPose(false,base>7.7?5.4:base>4.8?0:7.92)
   else if(area==='tower')jump(base>64?'lower':'upper','plan')
   else mapPose(!global)
 }
 $('quiet').onclick=()=>ctx.clean(true)
 function step(now){
    if(!kind||!keys.size||$('paper').open||$('manual').open){keys.clear();moving=false;return}
    let dt=clamp((now-last)/1000,.001,.12);last=now
    let get=k=>Number(keys.has(k)),u=get('d')-get('a'),v=get('w')-get('s')
    if(kind==='first'){
       yaw+=dt*1.8*(get('arrowleft')-get('arrowright'))
       pitch=clamp(pitch+dt*1.33*(get('arrowup')-get('arrowdown')),-1.47,1.47)
       let speed=(get('shift')?4.5:1.92)*dt/Math.max(1,Math.hypot(u,v))
       if(home==='blacklake'){
         speed*=1.89
         foot[2]=clamp(foot[2]+(get('e')-get('q'))*dt*(get('shift')?6.8:3.75),-55.03,-37.43)
       }
       if(u||v){
         let old=loc
         foot=walk(foot,speed*(u*Math.cos(yaw)-v*Math.sin(yaw)),speed*(u*Math.sin(yaw)+v*Math.cos(yaw)),ground,area==='tower')

         if(area==='campus'&&old!==placeLabel())relight()
       }
    }else{
       const rate=elevation*dt*.46
       mx+=rate*(u+get('arrowright')-get('arrowleft'));my+=rate*(v+get('arrowup')-get('arrowdown'))
       elevation=clamp(elevation+rate*(get('e')-get('q')),10,1600)
    }
    sync();requestAnimationFrame(step)
 }
 function press(k){keys.add(k);if(!moving){moving=true;last=performance.now()-12;requestAnimationFrame(step)}}
 for(const b of [...document.querySelectorAll('.joy button'),...diveControls]){
   b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);press(b.dataset.key)}
   b.onlostpointercapture=()=>keys.delete(b.dataset.key)
 }
 addEventListener('keydown',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey||!$('loader').hidden||$('manual').open||$('paper').open||e.target.matches('input,select'))return
    let k=e.key.toLowerCase()
    if(k==='p'&&!e.repeat)first()
    if(k==='m'&&!e.repeat)top()
    if(!kind)return
    if(e.repeat)return
    if(k==='r')jump(home)
    if(k==='j')way.journal()
    if(k==='f')way.act()
    if(['w','a','s','d','q','e','shift','arrowup','arrowdown','arrowleft','arrowright'].includes(k)){e.preventDefault();press(k)}
 })
 addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()))
 addEventListener('blur',()=>keys.clear())
 canvas.addEventListener('pointerdown',e=>{
    if(!kind)return
    document.activeElement?.blur()
    pointer=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)
 })
 canvas.addEventListener('lostpointercapture',()=>pointer=null)
 canvas.addEventListener('pointermove',e=>{
    if(!kind||!pointer)return
    let dx=e.clientX-pointer[0],dy=e.clientY-pointer[1]
    pointer=[e.clientX,e.clientY]
    if(kind==='first'){yaw-=.0041*dx;pitch=clamp(pitch-.0041*dy,-1.48,1.48)}
    else{const rate=2*elevation*Math.tan(T.MathUtils.degToRad(camera.fov/2))/canvas.clientHeight;mx-=dx*rate;my+=dy*rate}
    sync()
 })
 canvas.addEventListener('wheel',e=>{
   if(kind!=='plan')return
   e.preventDefault();elevation=clamp(elevation*Math.exp(clamp(e.deltaY*.0018,-.32,.32)),10,1650);sync()
 },{passive:false})
 return {active:()=>!!kind,leave,info:()=>({source:area==='school'?'School.blend':'HBP_Study.blend',station:home,mode:kind,foot,west:day.west,practice:day.practice}),
   renderInterior(){
     if(area!=='school'||kind!=='first'||!contact)return false
     const done=shading.draw(scene,camera)
     $('contact').hidden=!done
     return done
   },
   beforeDraw(){
     if(!kind)return
     if(kind==='plan')projected()
     if(area==='school'){
       // A portal can frame any adjoining room. Walking never culls by foot position.
       const upperCut=kind==='plan'&&base>4.8
       for(const m of meshes)m.layers.set(upperCut&&/^[UD]/.test(stateKey(m))?1:0)
       for(const m of menisci)m.layers.set(upperCut?1:0)
       const t=westClock.value=performance.now()*.001
       const ready=cabinets.isOpen()
       cabinets.tick(t);egg.tick(t);gate.tick(t)
       if(ready!==cabinets.isOpen()&&foot[0]<-10.3)way.context(area,foot,kind==='first')
       for(const m of extras)m.layers.set(upperCut||kind==='plan'&&m.material.isShaderMaterial?1:0)
       stove?.();lighting()
     }
   }}
}
