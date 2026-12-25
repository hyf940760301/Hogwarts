'use strict'
// node work/film/check.cjs [track.json] [--json] [--strict] [--radius=.24]
// Frame IDs are absolute, zero-based at 60 fps. Input p and at in Blender metres.
// Optional practice/west booleans switch the School layout and pivot pose.
const fs=require('node:fs'), path=require('node:path')
const T=require('three'), {MeshBVH}=require('three-mesh-bvh')
const argv=process.argv.slice(2)
const trackFile=argv.find(a=>!a.startsWith('--'))||path.join(__dirname,'../../reference/Flight-OneTake-Cameras.json')
const radius=Number(argv.find(a=>a.startsWith('--radius='))?.slice(9)??.24)
const root=path.resolve(__dirname,'../../assets')
const fps=60, V=T.Vector3, pt=([x,y,z])=>new V(x,z,-y), xyz=p=>[p.x,-p.z,p.y].map(n=>Number(n.toFixed(4)))
const up=new V(0,1,0), flat=new V(0,0,1)
const scenes=new Map()
const patch=new Function(fs.readFileSync(path.join(__dirname,'fit.js'),'utf8').split('export {')[0]+';return fitPart')()
function readScene(wing){
  if(scenes.has(wing))return scenes.get(wing)
  const file=path.join(root,wing?'School.glb':'HBP.glb')
  const b=fs.readFileSync(file), n=b.readUInt32LE(12), doc=JSON.parse(b.toString('utf8',20,n+20)), items=[]
  function attr(i){
    const a=doc.accessors[i], v=doc.bufferViews[a.bufferView], size=a.type==='VEC3'?3:1
    const ArrayType={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType]
    if(!ArrayType||a.sparse||v.byteStride&&v.byteStride!==size*ArrayType.BYTES_PER_ELEMENT)throw Error('Unexpected accessor '+i)
    return new T.BufferAttribute(new ArrayType(b.buffer,b.byteOffset+n+28+(v.byteOffset||0)+(a.byteOffset||0),a.count*size),size)
  }
  for(const node of doc.nodes)if(node.mesh!=null){
    if(node.scale||node.translation||node.rotation||node.matrix||node.children)throw Error('Expected world-space mesh '+node.name)
    const code=node.name.split('_')[0]
    for(const p of doc.meshes[node.mesh].primitives){
      const mat=doc.materials[p.material].name
      if(mat==='flame'||mat==='starlight')continue
      const a=doc.accessors[p.attributes.POSITION]
      const add=offset=>{
        const box=new T.Box3(new V(...a.min),new V(...a.max))
        if(['C01','C02','C03','C28','C29','C30','C31','H03','H04','H06','H16','H17','H14'].includes(code))box.max.y+=8
        if(wing)box.translate(new V(48+offset,19,-43))
        let bvh
        items.push({code,mat,box,tree(){
          if(!bvh){
            let g=new T.BufferGeometry()
            g.setAttribute('position',attr(p.attributes.POSITION));g.setIndex(attr(p.indices))
            g=patch(T,g,code)
            if(['C01','C02','C03','C28','C29','C30','C31','H03','H04','H06','H16','H17','H14'].includes(code)){
              const p=g.attributes.position.clone()
              for(let k=0;k<p.count;k++){
                const z=p.getY(k)
                p.setY(k,code==='H14'?z+2.12+.32*(z-5.4):z>6?6+(z-6)*1.18:z)
              }
              g.setAttribute('position',p)
            }
            if(wing){
              g.setAttribute('position',g.attributes.position.clone())
              g.translate(48+offset,19,-43)
            }
            if(!g.index.count)return {raycastFirst:()=>null,shapecast:()=>false,closestPointToPoint:()=>null}
            bvh=new MeshBVH(g,{indirect:true,maxLeafTris:12})
          }
          return bvh
        }})
      }
      add(code.startsWith('D')?-18:0)
      if(/^U1[012]$/.test(code))add(-18)
    }
  }
  scenes.set(wing,items)
  return items
}
// Native solids in the archive and bath. The avatar clearance test also
// includes a smaller rectangular envelope for each arched doorway.
function additions(){
 const parts=[]
 const wing=new T.Group()
 wing.position.set(48,19,-43)
 for(const [name,sec] of [['Bath',80],['Hoard',72]]){
   const file=path.join(__dirname,name.toLowerCase()+'.js')
   const code=fs.readFileSync(file,'utf8').replace(/^export[ \t]*\{.*$/gm,'')
   const build=new Function(code+';return build'+name)()
   build({T,wing,clock:{value:sec}})
 }
 for(const [x,span,z] of [[-43,1.25,4.1],[-59,2.3,6.5]]){
   const bounds=[[0,(z+9)/2,15.2,9-z],...[-1,1].map(s=>[s*(7.6+span)/2,z/2,7.6-span,z])]
   for(const [offset,y,w,h] of bounds){
     const cap=new T.Mesh(new T.BoxGeometry(.32,h,w))
     cap.position.set(x,y,offset)
     cap.name='Aperture'
     wing.add(cap)
   }
 }
 wing.updateMatrixWorld(true)
 wing.traverse(o=>{
   if(!o.isMesh)return
   let group=o
   while(group.parent&&group.parent!==wing)group=group.parent
   const code=group.name||'Bath'
   const mesh=o.geometry.clone().applyMatrix4(o.matrixWorld)
   mesh.computeBoundingBox()
   let bvh
   parts.push({code,mat:o.name||o.material.name||code,box:mesh.boundingBox,tree(){
     return bvh??=new MeshBVH(mesh,{indirect:true,maxLeafTris:12})
   }})
 })
 return parts
}
function active(){return [...readScene(true),...readScene(false),...additions()]}
const ray=new T.Ray(), temp=new V(), q=new V()
function first(items,p,direction,max){
  ray.origin.copy(p); ray.direction.copy(direction)
  let best=null
  for(const item of items){
    const b=item.box
    if(!b.containsPoint(p)&&(!ray.intersectBox(b,temp)||temp.distanceToSquared(p)>max*max))continue
    const hit=item.tree().raycastFirst(ray,T.DoubleSide,0,max)
    if(hit&&hit.distance<=max){
      max=hit.distance
      best={distance:max,group:item.code,mat:item.mat,point:hit.point,
            back:hit.face.normal.dot(direction)>1e-6}
    }
  }
  return best
}
const line=new T.Line3(), bounds=new T.Box3(), wall=new V(), lens=new V()
function sweep(items,a,b){
  line.set(a,b)
  bounds.makeEmpty().expandByPoint(a).expandByPoint(b).expandByScalar(radius)
  const delta=q.subVectors(b,a),len=delta.length()
  const near=items.filter(h=>h.box.intersectsBox(bounds))
  if(len>1e-8){
    // Triangle.closestPointToSegment only considers the edges and endpoints.
    // Raycast first to catch a segment that crosses a triangle in its interior.
    const hit=first(near,a,delta.normalize(),len+1.e-7)
    if(hit)return {...hit,kind:'CROSS',along:hit.distance/len,distance:0}
  }
  let found=null,cap=radius
  for(const item of near){
    if(len<1.e-8){
      const hit=item.tree().closestPointToPoint(a,{},0,cap)
      if(hit&&hit.distance<cap){
        cap=hit.distance
        found={group:item.code,mat:item.mat,distance:cap,point:hit.point,along:1}
      }
    }else{
      item.tree().shapecast({
        intersectsBounds:b=>b.intersectsBox(bounds),
        intersectsTriangle:tri=>{
          const d=tri.closestPointToSegment(line,wall,lens)
          if(d<cap){
            cap=d;found={group:item.code,mat:item.mat,distance:d,point:wall.clone(),along:lens.distanceTo(a)/len}
          }
          return cap<1e-6
        }
      })
    }
  }
  if(found)found.kind=cap<.065?'CLIP':'NEAR'
  return found
}
// At a cut, the very first frame may already lie inside a closed solid.
// Six outgoing backfaces are a heuristic, not a proof for nonmanifold meshes.
function inside(items,p){
  let best=null
  for(const a of [[1,.037,.013],[-1,-.037,-.013],[.013,1,.037],[-.013,-1,-.037],[.037,.013,1],[-.037,-.013,-1]]){
    const h=first(items,p,new V(...a).normalize(),120)
    if(!h?.back)return null
    if(!best||h.distance<best.distance)best=h
  }
  return {...best,kind:'INSIDE?'}
}
// A centre ray and 8 rays +/-14 degrees horizontal, +/-8 degrees vertical.
// The look target need not itself be visible. Only report strong foreground
// coverage well short of the target, or a single very near axis obstruction.
function foreground(items,p,t){
  const axis=t.sub(p), focus=axis.length()
  if(focus<1.e-6)throw Error('Eye and target coincide')
  axis.normalize()
  const limit=Math.max(.65,Math.min(3.5,.50*focus),Math.min(27,focus*.16))
  const region=items.filter(({box})=>box.distanceToPoint(p)<limit+.0001)
  if(!region.length)return null
  const centre=first(region,p,axis,limit)
  if(!centre)return null
  const r=new V().crossVectors(axis,Math.abs(axis.y)<.995?up:flat).normalize()
  const u=new V().crossVectors(r,axis)
  const dir=new V()
  let count=1
  for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)if(i||j){
    dir.copy(axis).addScaledVector(r,.24933*i).addScaledVector(u,.14054*j).normalize()
    if(first(region,p,dir,limit))count++
  }
  if(centre.distance>.65&&count<6)return null
  return {...centre,kind:'BLOCK?',count,focus}
}
function validate(frames){
  if(!Number.isFinite(radius)||radius<=0)throw Error('Radius must be positive')
  if(!Array.isArray(frames)||!frames.length)throw Error('Expected a nonempty frame array')
  const vector=a=>Array.isArray(a)&&a.length===3&&a.every(Number.isFinite)
  for(let j=0;j<frames.length;j++){
    const f=frames[j]
    if(!Number.isSafeInteger(f.i)||f.i<0||j&&f.i<=frames[j-1].i||typeof f.id!=='string'||!f.id||
       typeof f.wing!=='boolean'||!vector(f.p)||!vector(f.at))throw Error('Invalid or unordered frame at array offset '+j)
    if(f.p.every((n,k)=>n===f.at[k]))throw Error('Eye and target coincide at '+f.i)
  }
}
function check(frames){
  validate(frames)
  const shots=[]
  let last=null,prev=null,shot=null,items=[]
  for(const f of frames){
    const cut=!last||last.id!==f.id||!!last.practice!==!!f.practice||!!last.west!==!!f.west
    if(cut){
      items=active(f)
      shot={id:f.id,wing:f.wing,first:f.i,last:f.i,flags:[]}
      shots.push(shot)
    }
    shot.last=f.i
    const p=pt(f.p), a=cut?p:prev
    function flag(h){
      if(!h)return
      const along=h.along??1
      const start=!cut&&along<1?last.i:f.i
      const frame=cut?f.i:last.i+(f.i-last.i)*along
      const record={frame:+frame.toFixed(3),time:+(frame/fps).toFixed(4),
          distance:+h.distance.toFixed(4),group:h.group,mat:h.mat,eye:xyz(new V().lerpVectors(a,p,along)),surface:xyz(h.point)}
      if(h.count)Object.assign(record,{coverage:h.count,focus:+h.focus.toFixed(3)})
      let event=shot.flags.findLast(ev=>ev.kind===h.kind&&ev.end>=start-1)
      if(!event){
        event={kind:h.kind,start,end:f.i,groups:[],worst:record}
        shot.flags.push(event)
      }
      event.end=f.i
      if(!event.groups.includes(h.group))event.groups.push(h.group)
      if(h.distance<event.worst.distance)event.worst=record
    }
    if(cut)flag(inside(items,p))
    flag(sweep(items,a,p))
    flag(foreground(items,p,pt(f.at)))
    prev=p;last=f
  }
  const all=shots.flatMap(s=>s.flags)
  // Preserve the raw waterline flags. The shot starts below the surface and
  // must ascend through it exactly once. Only the two water events qualify.
  const crossings=all.filter(e=>e.kind==='CROSS'&&e.worst.mat==='lake')
  const surface=crossings.length===1&&frames[0].p[2]<-37&&frames.at(-1).p[2]>-37
  for(const e of all){
    if(surface&&['CROSS','CLIP'].includes(e.kind)&&e.worst.mat==='lake'&&e.groups.length===1&&e.groups[0]==='T01'&&Math.abs(e.worst.frame-crossings[0].worst.frame)<1.5)e.intentional=true
  }
  return {fps,radius,frames:frames.length,alerts:all.length,waterline:crossings.map(e=>e.worst.frame),
          critical:all.filter(e=>!e.intentional&&['CROSS','CLIP','INSIDE?'].includes(e.kind)).length,shots}
}
function print(result){
  const tc=f=>((f/fps).toFixed(2)+'s')
  console.log(result.frames+' frames · '+result.shots.length+' shots · '+result.alerts+' intervals · '+result.critical+' critical')
  for(const s of result.shots){
    console.log('['+s.id+'] '+s.first+'–'+s.last+(s.flags.length?'':' OK'))
    for(const e of s.flags){
      const w=e.worst
      console.log(e.intentional?'  WATERLINE':' ',e.kind,'f'+e.start+'–'+e.end,tc(e.start)+'–'+tc(e.end),e.groups.join(','),'worst f'+w.frame,
        w.group+'/'+w.mat,w.distance.toFixed(3)+'m','eye ['+w.eye+']','hit ['+w.surface+']',
        w.coverage?w.coverage+'/9 rays, target '+w.focus+'m':'')
    }
  }
}
if(require.main===module){
  const data=JSON.parse(fs.readFileSync(trackFile,'utf8')),result=check(data.frames||data)
  if(argv.includes('--json'))console.log(JSON.stringify(result,null,2))
  else print(result)
  if(argv.includes('--strict')&&result.critical)process.exitCode=1
}
module.exports={check}
