// Move whole piles by their floor position to uncover the original U16 doors.
function clearStacks(T,obj){
 if(!obj.isMesh||!obj.geometry.index||obj.material.isShaderMaterial)return
 const g=obj.geometry.clone(),p=g.attributes.position
 const index=g.index.array,root=new Int32Array(p.count),link=new Map()
 const find=i=>{while(root[i]!==i){root[i]=root[root[i]];i=root[i]}return i}
 for(let j=0;j<p.count;j++){
   const x=p.getX(j),z=p.getZ(j)
   root[j]=j
   if(x< -24||x> -17.8||z<.81||z>5.24)continue
   const key=[x,p.getY(j),z].map(v=>Math.round(v*3000)).join(',')
   if(link.has(key))root[j]=link.get(key);else link.set(key,j)
 }
 for(let i=0;i<index.length;i+=3){
   const a=find(index[i])
   root[find(index[i+1])]=a;root[find(index[i+2])]=a
 }
 const spans=new Map()
 for(let i=0;i<p.count;i++){
   const k=find(i),x=p.getX(i),z=p.getZ(i)
   const b=spans.get(k)||[Infinity,-Infinity,Infinity,-Infinity]
   b[0]=Math.min(b[0],x);b[1]=Math.max(b[1],x);b[2]=Math.min(b[2],z);b[3]=Math.max(b[3],z);spans.set(k,b)
 }
 for(let i=0;i<p.count;i++){
   const b=spans.get(find(i)),x=.5*(b[0]+b[1]),s=.5*(b[2]+b[3])
   if(x< -19.26&&x> -22.99&&s>1.11&&s<3.6)p.setZ(i,p.getZ(i)+2.45)
 }
 g.computeBoundingBox();g.computeBoundingSphere();obj.geometry=g
}
function shiftHoard(T,wing){
 const root=wing.getObjectByName('Hoard')
 if(!root||root.userData.passage)return
 root.userData.passage=true
 root.traverse(o=>clearStacks(T,o))
}
function cabinetPair({T,wing,clock,study=false}){
 shiftHoard(T,wing)
 const originals=[]
 wing.traverse(o=>{
   if(!o.isMesh)return
   const id=(o.parent.name.match(/^U1[456]/)||o.name.match(/^U1[456]/)||[])[0]
   if(id==='U16')originals.push(o)
   if(id==='U14'||id==='U15')clearStacks(T,o)
 })
 const helpers=[],patina=new Map()
 function finish(m){
   if(!/^(oak|wood|walnut|bronze|gold)$/.test(m.name))return m
   if(!patina.has(m)){
     const a=m.clone()
     if(/bronze|gold/.test(m.name)){
       a.color.multiply(new T.Color(.79,.8,.76));a.metalness=.78;a.roughness=.53
     }else{
       a.color.multiply(new T.Color(.173,.24,.265));a.roughness=.49
       if(m.map)a.roughnessMap=m.roughnessMap||m.map
       a.onBeforeCompile=s=>{
        s.vertexShader='varying vec3 ageing;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nageing=position;')
        s.fragmentShader='varying vec3 ageing;\n'+s.fragmentShader.replace('#include <color_fragment>',`
         #include <color_fragment>
         vec3 grainPhase=ageing*vec3(93.,12.,97.);
         float chips=sin(grainPhase.z+2.5*sin(grainPhase.y+grainPhase.x))*.23+.26*sin(grainPhase.y*1.84+grainPhase.z*1.59)+.24*cos(grainPhase.x*4.2-grainPhase.z*3.7+grainPhase.y*.91);
         diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.112,.053,.025),smoothstep(.49,.72,chips)*.61);
        `)
       }
     }
     patina.set(m,a)
   }
   return patina.get(m)
 }
 function build(dx,dy,returning){
  const root=new T.Group();root.name=returning?'Paired cabinet':'U16 • hinged doors'
  wing.add(root)
  const wings=[-1,1].map(d=>{
   const obj=new T.Group();obj.position.set(-23.512,0,2.46+d*.796);root.add(obj);return obj
  })
  for(let item of originals){
    const g=item.geometry,P=g.attributes.position,I=g.index.array,sets=[[],[],[]]
    for(let i=0;i<I.length;i+=3){
      const ids=[I[i],I[i+1],I[i+2]]
      const x=ids.reduce((a,j)=>a+P.getX(j)/3,0),h=ids.reduce((a,j)=>a+P.getY(j)/3,0),z=ids.reduce((a,j)=>a+P.getZ(j)/3,0)-2.46
      let slot=2
      if(x> -23.583&&h>.404&&h<3.12&&Math.abs(z)<.784)slot=z<0?0:1
      sets[slot].push(...ids)
    }
    for(let k=0;k<3;k++){
      if(!sets[k].length)continue
      const o=new T.Mesh(g.clone().setIndex(sets[k]),finish(item.material))
      o.name='Carved door • '+item.material.name
      o.receiveShadow=true
      const par=k<2?wings[k]:root
      o.position.copy(par.position).negate()
      par.add(o)
    }
  }
  root.position.set(dx,0,-dy)
  const u={t:clock,open:{value:0}}
  const film=new T.ShaderMaterial({uniforms:u,vertexShader:`varying vec2 pos;
     void main(){pos=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
     fragmentShader:`varying vec2 pos;uniform float t,open;
     float seed(vec2 p){vec3 q=fract(p.xyx*vec3(.1327,.111,.1993));q+=dot(q,q.zxy+19.63);return fract((q.x+q.y)*q.z);}
     float smog(vec2 p){vec2 q=floor(p),s=smoothstep(vec2(0.),vec2(1.),fract(p));return mix(mix(seed(q),seed(q+vec2(1.,0.)),s.x),mix(seed(q+vec2(0.,1.)),seed(q+1.),s.x),s.y);}
     void main(){
       vec2 p=(pos-.5)*vec2(1.,1.48);
       float r=length(p),a=atan(p.y,p.x),fall=pow(max(0.,sin(pos.x*3.14159)*sin(pos.y*3.14159)),.63);
       vec2 q=vec2(a*.66,log(.12+r)*2.86+t*.53);
       float drift=smog(p*4.+q.y*.17+sin(t*.49))*1.1;
       float fold=smog(p*8.7+drift+vec2(.23,-.17)*t)+smog(p*19.+drift*3.-vec2(.29,.11)*t)*.45;
       float f=pow(clamp(.5+.35*cos(3.*a+q.y*2.8+fold*5.)+.27*fold,0.,1.),2.);
       vec3 color=mix(vec3(.014,.031,.029),vec3(.051,.108,.10),f)*fall;
       color+=vec3(.09,.12,.11)*pow(max(.0,1.-3.38*r),4.)*(.7+.3*fold);
       vec2 star=p*41.+vec2(0.,-t*.41);
       color+=vec3(.84,.66,.21)*step(.92,seed(floor(star)))*(1.-smoothstep(.012,.098,length(fract(star)-.5)))*fall;
       gl_FragColor=vec4(mix(vec3(.003,.002,.001),color,open),1.);
       #include <tonemapping_fragment>
       #include <colorspace_fragment>
     }`})
  const interior=new T.Mesh(new T.PlaneGeometry(1.524,2.609),film)
  interior.rotation.y=Math.PI/2;interior.position.set(-23.572,1.789,2.46);root.add(interior)
  // Original cabinet panels rotate about their own hinge lines.
  helpers.push({root,set(a){u.open.value=a;wings.forEach((b,k)=>b.rotation.y=(k===0?1:-1)*a*1.496)}})
 }
 build(0,0,false)
 if(study)build(-48.906,2.46,true)
 for(let o of originals){o.visible=false;o.userData.dormant=true}
 let active=false,goal=0,last=-1
 return {helpers,originals,toggle(v){active=v},isOpen:()=>goal>.936,open:()=>active,
  show(v){helpers[0].root.visible=v;for(const o of originals)o.visible=false},
  tick(t){
   if(!study){
     const a=T.MathUtils.smootherstep(t,72.1,74.21)*(1-T.MathUtils.smootherstep(t,75.4,76.82))
     helpers[0].set(a)
   }else{
     const dt=last<0?0:Math.max(0,Math.min(.13,t-last));last=t
     goal=T.MathUtils.clamp(goal+(active?1:-1)*dt*.97,0,1)
     for(const h of helpers)h.set(T.MathUtils.smootherstep(goal,0,1))
   }
  }
 }
}
export { cabinetPair, shiftHoard }
