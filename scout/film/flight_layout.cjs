// Geometry exchange for the stadium, clock, archive and bath. Components
// store positions, per-vertex colour and finish, plus UVs for the archive.
// Usage: node flight_layout.cjs /path/to/film/scripts /path/to/staging-directory
const path=require('path'),fs=require('fs')
const film=path.resolve(process.argv[2]),out=path.resolve(process.argv[3])
const T=require(require.resolve('three',{paths:[film,__dirname,process.cwd()]}))
const model=new T.Group(),clock={value:0}
const ctx={model,scene:new T.Scene(),clock,T,renderer:{capabilities:{getMaxAnisotropy:()=>4}},haze:{},mist:{}}
const fps=60,sampleCount=120*fps
const load=(script,name)=>Function(fs.readFileSync(path.join(film,script+'.js'),'utf8').split('export {')[0]+';return '+name)()
load('field','buildPitch')(ctx)
const update=load('horology','buildClock')(ctx)
const wing=new T.Group()
wing.position.set(48,19,-43)
const hoard=load('hoard','buildHoard')({...ctx,wing})
load('cabinet','shiftHoard')(T,wing)
const bath=load('bath','buildBath')({...ctx,wing})
const westLights=load('additions','westLights')().map(([p,watts,c])=>[[p[0]+48,p[1]+43,p[2]+19],watts,c])
model.updateMatrixWorld(true)
wing.updateMatrixWorld(true)
const frames=JSON.parse(fs.readFileSync(path.resolve(film,'../../reference/Flight-OneTake-Cameras.json'),'utf8')).frames
if(frames.length!==sampleCount)throw new Error('Unexpected camera duration')
// Record the door hinges and the gilded vessel only while they move.
// Convert world poses from Three Y-up to Blender Z-up once per sample.
const animation=new Map(),eye=new T.Vector3(),attitude=new T.Quaternion(),scale=new T.Vector3()
function record(root,tick,begin,stop,moving=()=>true){
 const parts=[],animated=[]
 root.traverse(o=>{
   if(!o.isMesh||o.material?.isShaderMaterial)return
   parts.push(o)
   if(!moving(o))return
   animated.push(o)
   animation.set(o,{first:begin+1,keys:new Float32Array(7*(stop-begin+1))})
 })
 for(let k=begin;k<=stop;k++){
   clock.value=k/fps
   tick(clock.value)
   root.updateWorldMatrix(true,true)
   for(const o of animated){
     const {keys}=animation.get(o),offset=(k-begin)*7
     o.matrixWorld.decompose(eye,attitude,scale)
     if(Math.abs(scale.x-1)+Math.abs(scale.y-1)+Math.abs(scale.z-1)>.0001)throw new Error('Animated scale on '+o.name)
     const {x,y,z,w}=attitude
     const sign=offset&&keys[offset-4]*w+keys[offset-3]*x-keys[offset-2]*z+keys[offset-1]*y<0?-1:1
     keys.set([eye.x,-eye.z,eye.y,sign*w,sign*x,-sign*z,sign*y],offset)
   }
 }
 clock.value=0
 return parts
}
const vessel=load('egg','gildedEgg')({...ctx,wing})
const vesselMeshes=record(vessel.root,vessel.tick,75*fps,85*fps)
const door=load('seventh','makeThreshold')({...ctx,wing})
const doorMeshes=record(door.group,door.tick,68*fps,70*fps,o=>o.parent!==door.group)
// Keep the annex in world coordinates and preserve its finish as vertex colour.
const studyMeshes=[],libraryModel=new T.Group()
const study=load('office','buildStudy')({...ctx,model:libraryModel})
libraryModel.updateMatrixWorld(true)
libraryModel.traverse(o=>{
  if(o.isMesh&&!o.material?.isShaderMaterial)studyMeshes.push(o)
})
const submerged=[]
{
 const deep=load('deep','buildDeep')({...ctx,track:frames})
 deep.root.updateWorldMatrix(true,true)
 deep.root.traverse(o=>{
   if(!o.isMesh||!o.geometry?.attributes.color||o.material?.isShaderMaterial)return
   submerged.push(o)
 })
}
const records=[],chunks=[]
let total=0
function dump(array){
  const n=array.byteLength
  chunks.push(Buffer.from(array.buffer,array.byteOffset,n));total+=n
  return [total-n,n/4]
}
for(const [i,group] of [...model.children,hoard,bath,{children:vesselMeshes},{children:submerged},{children:studyMeshes},{children:doorMeshes}].entries()){
 const section=["pitch","clock","archive","bath","vessel","deep","study","door"][i]
 const south=i===1,inWorld=section==='study'||section==='deep'
 const keys=group.children.map(()=>new Float32Array(south?sampleCount:1))
 if(south)for(let f=0;f<sampleCount;f++){
   clock.value=f/fps;update({i:f})
   group.children.forEach((o,k)=>keys[k][f]=-o.rotation.z)
 }
 for(const [k,o] of group.children.entries()){
   const g=o.geometry,attr=g.attributes,ni=o.isInstancedMesh?o.count:1
   if(!attr.normal)g.computeVertexNormals()
   const n=attr.position.count,nt=g.index?g.index.count:n,N=n*ni
   const p=new Float32Array(N*3),normal=new Float32Array(N*3),col=new Float32Array(N*4),ix=new Uint32Array(nt*ni)
   const uv=["archive","study","door"].includes(section)&&attr.uv?new Float32Array(N*2):null
   const spec=attr.cSpec?new Float32Array(N*3):null
   const t=new T.Vector3(),c=new T.Color(),bn=new T.Matrix3(),m=new T.Matrix4(),mul=new T.Color()
   // Preserve the amber balance of deep.js while leaving dynamic scattering
   // and caustics to the renderer.
   if(section==='deep')mul.setRGB(1.22,1.03,.64)
   for(let j=0;j<ni;j++){
     if(o.isInstancedMesh)o.getMatrixAt(j,m)
     if(inWorld)m.premultiply(o.matrixWorld)
     if(o.instanceColor)o.getColorAt(j,mul)
     bn.getNormalMatrix(m)
     for(let v=0;v<n;v++){
       const id=j*n+v
       t.fromBufferAttribute(attr.position,v).applyMatrix4(m)
       p[id*3]=t.x;p[id*3+1]=-t.z;p[id*3+2]=t.y
       t.fromBufferAttribute(attr.normal,v).applyNormalMatrix(bn)
       normal[id*3]=t.x;normal[id*3+1]=-t.z;normal[id*3+2]=t.y
       if(attr.color)c.fromBufferAttribute(attr.color,v);else c.setRGB(1,1,1)
       c.multiply(mul);if(o.material.color)c.multiply(o.material.color)
       col[id*4]=c.r;col[id*4+1]=c.g;col[id*4+2]=c.b;col[id*4+3]=1
       if(uv){uv[2*id]=attr.uv.getX(v);uv[2*id+1]=attr.uv.getY(v)}
       if(spec)t.fromBufferAttribute(attr.cSpec,v).toArray(spec,id*3)
     }
     for(let v=0;v<nt;v++)ix[j*nt+v]=(g.index?g.index.getX(v):v)+j*n
   }
   const P=inWorld?new T.Vector3():o.getWorldPosition(t)
   const motion=animation.get(o),label=section==='door'?'Threshold '+k+' • '+o.name:section==='vessel'?'Gilded vessel • '+k+' '+o.name:section==='deep'?'Depths '+k+' • '+o.name:section==='study'?'Study '+k+' • '+o.name:o.name
   records.push({section,art:o.userData?.art,uv:uv?dump(uv):null,slot:section==='door'?o.name.replace(/^Door /,''):o.material.name,clock:south,name:label,motion:motion?dump(motion.keys):null,first:motion?.first??null,where:[P.x,-P.z,P.y],r:o.material.roughness??.86,m:o.material.metalness??0,glow:o.material.emissiveIntensity??0,emission:o.material.emissive?.toArray(),alpha:o.material.opacity??1,
     p:dump(p),n:dump(normal),c:dump(col),ix:dump(ix),s:spec?dump(spec):null,
     key:south&&keys[k][0]!==keys[k][sampleCount-1]?dump(keys[k]):null})
 }
}
const b=Buffer.from(JSON.stringify({fps,sampleCount,records,westLights}),'utf8'),len=Buffer.alloc(4)
len.writeUInt32LE(b.length)
fs.mkdirSync(out,{recursive:true})
fs.writeFileSync(path.join(out,'components.bin'),Buffer.concat([len,b,...chunks]))
console.log('Geometry',records.length,'objects',records.filter(m=>m.key||m.motion).length,'animated',submerged.length,'submerged',studyMeshes.length,'study',total,'bytes')
