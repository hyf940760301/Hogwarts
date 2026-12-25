import fs from 'node:fs'
import * as T from 'three'
import {indexMeshes,walkSurface,walk,tower} from './ground.js'
function read(name){
 const b=fs.readFileSync(require('node:path').join(__dirname,'../assets/'+name+'.glb')),n=b.readUInt32LE(12),d=JSON.parse(b.toString('utf8',20,20+n)),s=new T.Group()
 function attr(id){
   const a=d.accessors[id],v=d.bufferViews[a.bufferView],size=a.type==='VEC3'?3:1,ctor={5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType]
   return new T.BufferAttribute(new ctor(b.buffer,b.byteOffset+n+28+(v.byteOffset||0)+(a.byteOffset||0),a.count*size),size)
 }
 for(const node of d.nodes)if(node.mesh!=null){
    if(node.rotation||node.scale||node.translation)throw new Error('Unexpected mesh transform '+node.name)
    let parent=new T.Group();s.add(parent);parent.name=node.name
    for(let p of d.meshes[node.mesh].primitives){
       const g=new T.BufferGeometry();g.setAttribute('position',attr(p.attributes.POSITION));g.setIndex(attr(p.indices))
       const m=new T.Mesh(g);m.material.name=d.materials[p.material].name;parent.add(m)
    }
 }
 return indexMeshes(s)
}
import {stops} from './walk.js'
const castle=read('HBP')
const real=walkSurface(castle)
let failed=0
function route(id,v,t=real,obs=false){
 let a=v[0]
 if(!obs&&t(...a)==null){console.log('SPAWN FAILED',id,a);failed++;return}
 for(let p of v.slice(1)){
   let b=walk(a,p[0]-a[0],p[1]-a[1],t,obs)
   if(Math.hypot(b[0]-p[0],b[1]-p[1])>.02||p[2]!=null&&Math.abs(b[2]-p[2])>.13){
     console.log('BLOCKED',id,a,'to',p,'at',b);failed++;return
   }
   a=b
 }
 console.log(id,'OK',a.map(n=>+n.toFixed(2)))
}
const ramp=[[-70,-54,0],[-70,-57.3,.072],[-70,-65,-2.81],[-47,-65,-14.75],[-47,-74,-18.38],[-75,-74,-33.26],[-75,-80.8,-35.45],[-75,-85.95,-35.365],[-78.48,-85.95,-35.411],[-78.48,-91,-35.495],[-78.38,-99],[-78.38,-103],[-78.48,-104.4],[-78.48,-111.94,-36.491]]
const courtyard=[[-45,-37,.0246],[-34,-37],[-32,-36],[-27,-29],[36,-14.6],[44.656,-11],[44.656,13]]
route('hall',[[-34,-37,.069],[-75.16,-37,.517],[-73.94,-37],[-73.94,-34.15],[-46,-34.15],[-46,-39.85],[-73.8,-39.85]])
route('court',courtyard)
route('entrance',[[-32,-23,.07],[-32,-37],[-58,-37]])
route('timber',[[-20,19,.14],[14,32]])
route('west',[[-84,1,.04],[-69,1]])
route('boat',ramp);route('return by boat',ramp.slice().reverse())
route('pitch',[[-297,256,5.008],[-228,255]])
route('approach',[[-289.46,167,4.975],[-286.4,178],[-281.72,188],[-281.61,194],[-283.82,201],[-288.54,209],[-291.11,213],[-292.26,219],[-292.11,234]])
route('seat',[[-284,297.1,43.418],[-284,300]])
route('tower',tower.route,real,true);route('reverse',tower.route.slice().reverse(),real,true)
for(let p of tower.starts)route(p.title,[p.foot,[p.foot[0]+.025,p.foot[1],p.foot[2]]],real,true)
{
 const wing=read('School')
 for(let h of wing)if(h.code[0]==='D')h.o.visible=false
 const t=walkSurface(wing)
 // Probe down onto both walnut handrails, halfway between the ends and near the
 // upper station. Testing the walking corridor alone would miss buried rails.
 const probe=new T.Ray(new T.Vector3(),new T.Vector3(0,-1,0))
 let checks=0
 for(const [code,x,y,z,dx,dy,dz,n,half] of [
   ['S02',-5.72,1.4,0,0,4.54,3.06,17,.935],
   ['S03',-4.62,6.965,3.06,3.45,0,2.34,13,.918],
   ['S20',1.06,1.42,5.4,3.65,0,2.52,14,.81]
 ]){
   const run=Math.hypot(dx,dy)
   for(const side of [-1,1])for(const t of [.18,.42,.73,.91]){
     const along=.06+(run-.12)*t,px=x+(along*dx-side*half*dy)/run,py=y+(along*dy+side*half*dx)/run
     const top=z+dz/n+(dz-dz/n)*t+1.027
     probe.origin.set(px,top+.08,-py)
     const hits=wing.some(h=>h.code===code&&h.o.material.name==='walnut'&&h.tree().raycastFirst(probe,T.DoubleSide,.078,.082))
     if(!hits)throw new Error('Handrail height '+[code,side,t,px,py,top])
     checks++
   }
 }
 console.log('Handrail samples',checks)
 for(let {id,area,start} of Object.values(stops)){
  if(area!=='tower'&&(area==='school'?t:real)(...start)==null){console.log('spawn failed',id,start);failed++}
 }
 const stair=[[0,-7.16,0],[0,0],[-5.72,0],[-5.72,1.29,0],[-5.72,5.94,3.06],[-5.72,6.89,3.06],[-4.72,6.89,3.06],[-1.17,6.89,5.4],[0,6.89,5.4],[0,8,5.4],[0,28.33,5.4]]
 route('stair',stair,t);route('descent',stair.slice().reverse(),t)
 route('school',[[-22,0,.02],[22,0]],t)
 for(let i of [1,-1]){
    for(let h of wing)if(h.pivot){h.o.position.z=i<0?-2.84:0;h.o.rotation.y=i<0?Math.PI:0;h.o.updateMatrixWorld(true);h.refresh()}
    route('pivot '+i,[[0,8,5.4],[0,1.42],[i*5.7,1.42,7.92],[0,1.42,5.4]],t)
 }
 const wall=walk([0,24,5.4],0,25,t),bed=walk([0,28,5.4],8,0,t)
 if(wall[1]>28.63||wall[1]<28.25||bed[0]>1.45)throw new Error('Collision barrier failed')
 route('gallery',[[5.70,1.42,7.92],[5.70,-6.78],[-5.70,-6.78],[-5.70,1.42,7.92]],t)
 for(let h of wing){
   if(h.code[0]==='D')h.o.visible=true
   if(/^U1[3-9]/.test(h.code))h.o.visible=false
 }
 route('practice room',[[0,0,0],[-22,0],[-7,0],[0,0,0]],t)
 for(let [k,v] of Object.entries(stops))if(v.area==='school'&&t(...v.start)==null)throw new Error('Alternate layout blocked '+k)
 console.log('Destinations',Object.keys(stops).length)
}
console.log('failed',failed)

if(failed)process.exitCode=1
