import * as T from 'three'
import {MeshBVH} from 'three-mesh-bvh'
import tower from './paths.json'
export {tower}
export const point=([x,y,z])=>new T.Vector3(x,z,-y)
const ray=new T.Ray(new T.Vector3(),new T.Vector3(0,-1,0))
const column=new T.Line3(), bounds=new T.Box3()
const q=new T.Vector3(),r=new T.Vector3()
const radius=.245
function contains(x,y,pts){
  let inside=false
  for(let i=0,j=pts.length-1;i<pts.length;j=i++){
    let [a,b]=pts[i],[c,d]=pts[j]
    if(Math.abs((x-a)*(d-b)-(y-b)*(c-a))<1e-7&&x>=Math.min(a,c)-1e-7&&x<=Math.max(a,c)+1e-7&&y>=Math.min(b,d)-1e-7&&y<=Math.max(b,d)+1e-7)return true
    if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)inside=!inside
  }
  return inside
}
function towerHeight(x,y,z){
  const s=tower.stair
  if(x>=s.xMin&&x<=s.xMax&&y>=s.yTop&&y<=s.yBottom){
    const h=s.zTop-(y-s.yTop)*(s.zTop-s.zBottom)/(s.yBottom-s.yTop)
    if(Math.abs(h-z)<.14)return h
  }
  for(const f of tower.planes)if(f.z!=null&&Math.abs(f.z-z)<.1&&contains(x,y,f.polygon))return f.z
  return null
}
export function indexMeshes(root){
  const data=[]
  root.updateMatrixWorld(true)
  root.traverse(o=>{
    if(!o.isMesh)return
    let code=(o.parent.name.match(/^[A-Z]\d\d/)||o.name.match(/^[A-Z]\d\d/)||[''])[0]
    if(['T01','A09','A10','H14','H17'].includes(code)||o.material.name==='flame')return
    let g=o.geometry
    if(!g.boundingBox)g.computeBoundingBox()
    const entry={code,o,g,box:new T.Box3(),pivot:code==='S20',tree(){
      if(!g.boundsTree)g.boundsTree=new MeshBVH(g,{indirect:true,maxLeafTris:12})
      return g.boundsTree
    },refresh(){
      this.box.copy(g.boundingBox).applyMatrix4(o.matrixWorld)
      this.reversed=this.pivot&&o.matrixWorld.elements[0]<0
    }}
    entry.refresh()
    data.push(entry)
  })
  return data
}
// Coordinates here are in Blender metres. Mesh acceleration structures use glTF Y-up.
// Meshes are baked in world coordinates. S20 additionally supports the second docking pose.
export function walkSurface(data){
  let hits=[]
  const blocking={
    intersectsBounds:b=>b.intersectsBox(bounds),
    intersectsTriangle:t=>t.closestPointToSegment(column,q,r)<radius
  }
  function test(x,y,z){
    const minZ=x> -79.72&&x< -77.24&&y< -104.85&&y> -112.44?-36.58:-36.35
    if(z<=minZ)return null
    hits.length=0
    for(const h of data){
      const b=h.box
      if(!h.o.visible||b.max.x<x-.27||b.min.x>x+.27||b.max.z< -y-.27||b.min.z> -y+.27||b.max.y<z-.43||b.min.y>z+2.21)continue
      hits.push(h)
    }
    function sample(x,y){
      let floor=-Infinity
      for(const h of hits){
        const {min:a,max:b}=h.box
        if(x<a.x||x>b.x||-y<a.z||-y>b.z||a.y>z+.28||b.y<floor)continue
        ray.origin.set(h.reversed?-x:x,z+.28,h.reversed?y-2.84:-y)
        const f=h.tree().raycastFirst(ray,T.DoubleSide,0,.699)
        if(f&&Math.abs(f.face.normal.y)>.61)floor=Math.max(floor,z+.28-f.distance)
      }
      return floor
    }
    let floor=sample(x,y)
    if(!Number.isFinite(floor)){
      // Allow the fine joints in the quay and bridge only where both lips are present.
      const a=sample(x-.052,y),b=sample(x+.052,y)
      if(Math.abs(a-b)<.21)floor=(a+b)/2
      else{
        const c=sample(x,y-.052),d=sample(x,y+.052)
        if(Math.abs(c-d)<.21)floor=(c+d)/2
      }
    }
    if(!Number.isFinite(floor)||floor<minZ)return null
    for(const h of hits){
      if(h.box.max.y<floor+.22||h.box.min.y>floor+1.845)continue
      const u=h.reversed?-x:x,v=h.reversed?y-2.84:-y
      column.start.set(u,floor+.494,v)
      column.end.set(u,floor+1.59,v)
      bounds.makeEmpty().expandByPoint(column.start).expandByPoint(column.end).expandByScalar(radius)
      if(h.tree().shapecast(blocking))return null
    }
    return floor
  }
  return test
}
export function walk(foot,dx,dy,surface,towerMode=false){
  const n=Math.ceil(Math.hypot(dx,dy)/(towerMode?.037:.072))
  const sample=towerMode?towerHeight:surface
  let [x,y,z]=foot
  function tryStep(u,v){
    const t=sample(x+u,y+v,z)
    if(t==null)return false
    x+=u;y+=v;z=t;return true
  }
  for(let i=0;i<n;i++)if(!tryStep(dx/n,dy/n)){
    if(dx&&dy){if(!tryStep(dx/n,0))tryStep(0,dy/n)}
    else break
  }
  return [x,y,z]
}
