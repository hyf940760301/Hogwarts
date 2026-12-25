// A permanently visible, inward-opening pair fitted to the surveyed arch.
// No invisible trigger wall and no pass counter. Dimensions in metres.
function makeThreshold({T,wing,clock,study=false}){
 const group=new T.Group(); group.name='Upper corridor • double doors';wing.add(group)
 const lib={}; wing.traverse(o=>{if(o.isMesh&&o.material?.name)lib[o.material.name]=o.material})
 const q=new T.Quaternion(),norm=new T.Matrix3(),mat=new T.Matrix4(),u=new T.Vector3(),v=new T.Vector3()
 let batch={}
 const cube=new T.BoxGeometry(),boss=new T.SphereGeometry(1,10,6),rod=new T.CylinderGeometry(1,1,1,7)
 const vec=(x,y,z)=>new T.Vector3(x,z,-y)
 function push(g,m,p,scale,rot=q){
   const b=batch[m]||={p:[],n:[],i:[],uv:[]},start=b.p.length/3
   mat.compose(p,rot,scale);norm.getNormalMatrix(mat)
   const {normal,position}=g.attributes
   for(let i=0;i<position.count;i++){
     u.fromBufferAttribute(position,i).applyMatrix4(mat);v.fromBufferAttribute(normal,i).applyNormalMatrix(norm)
     b.p.push(...u.toArray());b.n.push(...v.toArray());b.uv.push((Math.abs(v.x)>.58?u.z:u.x)*.6,(Math.abs(v.y)>.61?u.x:u.y)*.6)
   }
   for(let i of g.index.array)b.i.push(start+i)
 }
 function flush(parent){
  for(const [name,b] of Object.entries(batch)){
   const g=new T.BufferGeometry();g.setIndex(b.i)
   for(let [k,a,d] of [['position',b.p,3],['normal',b.n,3],['uv',b.uv,2]])g.setAttribute(k,new T.Float32BufferAttribute(a,d))
   const o=new T.Mesh(g,lib[name]||lib.walnut||new T.MeshStandardMaterial({color:0x553a23,roughness:.74}))
   o.name='Door '+name;o.receiveShadow=true;parent.add(o)
  }
  batch={}
 }
 const B=(x,y,z,d,w,h,m)=>push(cube,m,vec(x,y,z),new T.Vector3(d,h,w))
 const S=(x,y,z,r,m)=>push(boss,m,vec(x,y,z),new T.Vector3(r*.61,r,r))
 const line=(x,path,r,m)=>{
  for(let i=1;i<path.length;i++){
   const a=vec(x,...path[i-1]),b=vec(x,...path[i]),d=b.clone().sub(a)
   push(rod,m,a.lerp(b,.5),new T.Vector3(r,d.length()+r*.24,r),new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),d.normalize()))
  }
 }
 const arc=(n,fn)=>Array.from({length:n+1},(_,i)=>fn(i/n))
 const leaves=[]
 for(const s of [-1,1]){
  const leaf=new T.Group();leaf.position.copy(vec(-7.138,-s*1.287,0));leaves.push([s,leaf]);group.add(leaf)
  const top=y=>3.186+1.046*Math.sqrt(Math.max(0,1-((1.287-y)/1.294)**2))
  for(let j=0;j<44;j++){
    const y=(j+.5)*1.282/44,h=top(y)-.016
    B(0,y*s,.016+h*.5,.121,1.282/44+.00012,h,'walnut')
    if(j%4===1)B(.061,s*y,.016+h*.5,.021,.005,h,'wood')
  }
  for(const f of [1,-1]){
    for(let y of [.058,1.22]){
      const h=top(y)-.056;B(f*.083,s*y,h/2+.018,.067,.111,h,'oak')
      for(let e of [-1,1])B(f*.117,s*(y+.044*e),h/2+.018,.019,.013,h,'bronze')
    }
    for(let h of [.12,.837,3.087])B(f*.083,.64*s,h,.064,1.158,.113,'oak')
    for(let i=0;i<3;i++){
     const y=(.291+i*.342)*s
     for(let k of [-1,1]){
       const edge=y+k*.151
       line(.093*f,[[edge,.91],[edge,2.73],[y+.114*k,2.881],[y,3.011]],.025,'wood')
     }
     for(let j of [0,1,2,3])line(.104*f,arc(14,t=>[y+Math.cos(6.283*t)*.053+.052*Math.cos(j*1.571),2.766+Math.sin(6.283*t)*.053+.052*Math.sin(j*1.571)]),.011,'bronze')
    }
    for(let k=0;k<3;k++)line(f*.094,arc(30,t=>[s*(1.287-(1.252-k*.066)*Math.cos(t*1.56)),3.178+(1.006-k*.071)*Math.sin(t*1.56)]),.029,k===1?'bronze':'oak')
    for(let h of [.505,1.518,2.48,3.227]){
      B(.127*f,s*.541,h,.034,1.063,.053,'iron')
      for(let j=0;j<6;j++)S(f*.151,(.078+j*.184)*s,h,.02,'bronze')
      for(let a of [-1,1])for(let k=0;k<2;k++){
       const r=k?.164:.245,begin=.124+k*.452
       const curl=arc(36,t=>[s*(begin+r*1.56+t*.09+Math.sin(t*7.25)*r*(1.-.843*t)),h+a*r*(1.-Math.cos(t*7.25)*(1.-.843*t))])
       line(.127*f,[[s*begin,h],...curl],.023,'iron')
       S(f*.14,...curl[36],.038,'bronze')
      }
    }
    for(let r of [.112,.092])line(.139*f,arc(30,t=>[s*1.071+r*Math.cos(6.283*t),1.316+r*Math.sin(6.283*t)]),.015,'bronze')
    S(.175*f,1.073*s,1.32,.078,'bronze')
    line(.208*f,arc(26,t=>[s*1.071+.083*Math.cos(6.283*t),1.229+.111*Math.sin(6.283*t)]),.019,'gold')
  }
  flush(leaf)
 }
 // Textile on the facing elevation above the east return, kept out of the route.
 B(6.74,0,6.35,.065,3.52,3.1,'wine')
 for(let s of [-1,1])for(let k of [0,1,2])B(6.697,(1.689-k*.064)*s,6.35,.027,.019,3.03,'tassel')
 for(let k of [0,1])for(let d of [-1,1])B(6.693,0,6.35+d*(1.418-k*.052),.028,3.31,.021,'tassel')
 for(let i=-7;i<=7;i++)for(let h=-5;h<=5;h++){
   const y=i*.199,z=6.35+h*.225
   line(6.697,[[y,z-.09],[y+.072,z],[y,z+.09],[y-.072,z],[y,z-.09]],.009,(i+h)%3?'oxblood':'tassel')
 }
 B(6.668,0,7.93,.114,3.894,.093,'bronze')
 flush(group)
 let desired=0,progress=0,prior
 const ease=T.MathUtils.smootherstep
 function tick(t){
   if(study){
    const delta=prior==null?.04:Math.max(0,Math.min(.16,t-prior));prior=t
    progress+=T.MathUtils.clamp(desired-progress,-delta/1.07,delta/1.07)
   }else progress=T.MathUtils.clamp((t-68.44)/1.496,0,1)
   for(const [s,o] of leaves)o.rotation.y=1.548*s*ease(progress,0,s===1?.942:1)
 }
 tick(0)
 return {tick,group,setOpen(v){desired=v?1:0},isOpen(){return progress>.87}}
}
export { makeThreshold }
