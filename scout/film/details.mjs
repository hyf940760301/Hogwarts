import * as T from 'three';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js'
import fs from 'node:fs'
import path from 'node:path'
const outDir=path.resolve(process.argv[2]||'.')
fs.mkdirSync(outDir,{recursive:true})
globalThis.FileReader=class {readAsArrayBuffer(blob){blob.arrayBuffer().then(value=>{this.result=value;this.onloadend?.()})}}
const scene=new T.Scene(),model=new T.Group()
const file=fs.readFileSync('../../assets/HBP.glb'),hdr=file.readUInt32LE(12),doc=JSON.parse(file.subarray(20,20+hdr))
const rgb={}
function get(i){
 const a=doc.accessors[i],b=doc.bufferViews[a.bufferView]
 const D=({5126:Float32Array,5123:Uint16Array,5125:Uint32Array,5121:Uint8Array})[a.componentType]
 return new T.BufferAttribute(new D(file.buffer,file.byteOffset+hdr+28+(a.byteOffset||0)+(b.byteOffset||0),a.count*(a.type==='VEC3'?3:1)),a.type==='VEC3'?3:1)
}
for(let m of doc.materials){
 let v=m.pbrMetallicRoughness.baseColorFactor||[.27,.21,.16],v1=m.name
 if(m.pbrMetallicRoughness.baseColorTexture)v=v1.startsWith('slate')?[.052,.065,.089]:[.33,.29,.239]
 rgb[v1]=new T.MeshStandardMaterial({name:v1,color:new T.Color(...v),roughness:.82})
}
let water
for(let node of doc.nodes){
 if(node.mesh==null)continue
 for(let item of doc.meshes[node.mesh].primitives){
  const mat=doc.materials[item.material].name
  if(!/^T0[123]|^Q10|^C[0-9]{2}/.test(node.name)&&mat!=='lake')continue
  const g=new T.BufferGeometry().setIndex(get(item.indices)).setAttribute('position',get(item.attributes.POSITION))
  const o=new T.Mesh(g,rgb[mat]);o.name=node.name;model.add(o)
  if(mat==='lake')water=o
 }
}
const f=(name,fn)=>Function(fs.readFileSync(name+'.js','utf8').split('export {')[0]+';return '+fn)()
const ctx={T,model,scene,clock:{value:0},track:JSON.parse(fs.readFileSync('../../reference/Flight-OneTake-Cameras.json')).frames,renderer:{capabilities:{getMaxAnisotropy:()=>2}},haze:{value:new T.Color()},mist:{value:1}}
if(ctx.track.length!==7200)throw new Error('Expected 7200 camera samples')
const fresh=new T.Scene()
const ranges=f('north','makeRanges')(ctx)
ranges.children.forEach(o=>o.material=rgb[o.name.slice(6)]||rgb.stone)
fresh.add(ranges)
f('hills','buildHighlands')(ctx)
let high=model.children.at(-1)
f('river','createLake')(ctx)
// Sample the same topographic shoreline mask as the lake shader. The camera
// at frame one anchors the concentric rings for this static layout preview.
const shader={uniforms:{},vertexShader:'#include <begin_vertex>',fragmentShader:'#include <opaque_fragment>'}
water.material.onBeforeCompile(shader,ctx.renderer)
const grass=shader.uniforms.lakeShore.value.image
const {data:shore,width:W,height:H}=grass
function shoreDistance(x,z){
 const sx=W*(x/1024+.5)-.5,sy=H*(z/1024+.5)-.5
 const i=Math.floor(sx),j=Math.floor(sy),u=sx-i,v=sy-j
 if(i<0||j<0||i>=W-1||j>=H-1)return 12
 const at=(a,b)=>shore[b*W+a]*12/255
 return (at(i,j)*(1-u)+at(i+1,j)*u)*(1-v)+(at(i,j+1)*(1-u)+at(i+1,j+1)*u)*v
}
water.material=new T.MeshStandardMaterial({name:'Loch • static waves',color:0x364854,roughness:.22,metalness:.44})
let p=water.geometry.attributes.position
const eye=ctx.track[0].p,sm=T.MathUtils.smoothstep
for(let k=0;k<p.count;k++){
 const x=p.getX(k)+eye[0],z=p.getZ(k)-eye[1],level=p.getY(k)
 const d=Math.hypot(p.getX(k),p.getZ(k),level-eye[2])
 const waves=.037*(1-sm(d,110,380))*Math.sin(.183*x+.281*z+.72)+
   .024*(1-sm(d,84,265))*Math.sin(-.312*x+.496*z+3.91)+
   .013*(1-sm(d,57,175))*Math.sin(.142*x+.854*z+1.84)+
   .0057*(1-sm(d,37,115))*Math.sin(-.691*x+1.418*z+4.56)
 p.setXYZ(k,x,level+waves*(.46+.54*sm(shoreDistance(x,z),.15,9))*(1-sm(d,47,113)),z)
}
console.log('Lake vertices',p.count,'shore',W,H,'centre',eye)
water.geometry.computeVertexNormals();water.name='Loch • capillary rings';fresh.add(water)
for(let o of high.children.slice()){
 if(!o.isInstancedMesh){o.material=new T.MeshStandardMaterial({name:'Schist',color:0x636450});fresh.add(o);continue}
 const g=o.geometry,attr=g.attributes.position,n=attr.count,idx=g.index.array,a=new Float32Array(n*3*o.count),b=new Uint32Array(idx.length*o.count),m=new T.Matrix4(),v=new T.Vector3()
 for(let i=0;i<o.count;i++){
  o.getMatrixAt(i,m)
  for(let j=0;j<n;j++)v.fromBufferAttribute(attr,j).applyMatrix4(m).toArray(a,(i*n+j)*3)
  for(let j=0;j<idx.length;j++)b[i*idx.length+j]=idx[j]+i*n
 }
 const t=new T.BufferGeometry().setAttribute('position',new T.BufferAttribute(a,3)).setIndex(new T.BufferAttribute(b,1))
 const tre=new T.Mesh(t,new T.MeshStandardMaterial({color:0x2c4037,side:T.DoubleSide,roughness:.94,name:'Spruce'}));tre.name='Woodland '+o.name;fresh.add(tre)
}
const out=await new GLTFExporter().parseAsync(fresh,{binary:true})
fs.writeFileSync(path.join(outDir,'details.glb'),new Uint8Array(out))
console.log('size',out.byteLength)
