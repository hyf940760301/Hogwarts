// The archive uses the wing's metric positions. All solids are material-batched,
// with a clear centre aisle. Reuse timber, bindings and oil studies from School.
function buildHoard({T,wing,clock}){
 const old=wing.getObjectByName('Hoard')
 if(old)return old
 const g=new T.Group();g.name='Hoard'
 const library={},batches={},cache={}
 wing.traverse(o=>{if(o.isMesh&&o.material?.name)library[o.material.name]=o.material})
 let seed=173129
 const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
 const pick=a=>a[Math.floor(rand()*a.length)],tau=2*Math.PI,cos=Math.cos,sin=Math.sin
 const vec=(x,y,z)=>new T.Vector3(x,z,-y)
 let root=new T.Matrix4()
 const up=vec(0,0,1)
 function at(x,y,z,angle,fn){
   let m=root
   root=root.clone().multiply(new T.Matrix4().makeRotationY(angle).setPosition(vec(x,y,z)))
   fn();root=m
 }
 const cube=new T.BoxGeometry(),ball=new T.SphereGeometry(1,12,8)
 const q=new T.Quaternion(),p=new T.Vector3(),n=new T.Vector3(),mat=new T.Matrix4(),norm=new T.Matrix3()
 function add(geo,m,x,y,z,w,d,h,rotation){
   const b=batches[m]||={p:[],n:[],u:[],i:[]},start=b.p.length/3
   const s=geo.attributes.position,ns=geo.attributes.normal,uv=geo.attributes.uv
   mat.compose(vec(x,y,z),rotation||q,vec(w,-d,h)).premultiply(root)
   norm.getNormalMatrix(mat)
   for(let i=0;i<s.count;i++){
     p.fromBufferAttribute(s,i).applyMatrix4(mat)
     n.fromBufferAttribute(ns,i).applyNormalMatrix(norm)
     b.p.push(p.x,p.y,p.z);b.n.push(n.x,n.y,n.z)
     if(m.startsWith('oil_'))b.u.push(uv.getX(i),uv.getY(i))
     else b.u.push((Math.abs(n.x)>.61?p.z:p.x)*.583,(Math.abs(n.y)>.6?p.z:p.y)*.583)
   }
   for(let j of geo.index.array)b.i.push(j+start)
 }
 const B=(x,y,z,w,d,h,m='oak',r=0,t=0)=>add(cube,m,x,y,z,w,d,h,new T.Quaternion().setFromEuler(new T.Euler(t,0,r)))
 const S=(x,y,z,r,m,d=r,h=r)=>add(ball,m,x,y,z,r,d,h)
 function C(x,y,z,r1,r2,h,m='bronze',s=12){
   let f=r2/r1,key=s+':'+f
   add(cache[key]||=new T.CylinderGeometry(f,1,1,s),m,x,y,z,r1,r1,h)
 }
 function rod(a,b,r,m='gold',s=7){
   const u=vec(...a),v=vec(...b),d=v.sub(u),len=d.length()
   if(len<.00001)return
   u.addScaledVector(d,.5)
   add(cache['L'+s]||=new T.CylinderGeometry(1,1,1,s),m,u.x,-u.z,u.y,r,r,len,new T.Quaternion().setFromUnitVectors(up,d.normalize()))
 }
 function ring(x,y,z,r,a,m,tilt=0,spin=0){
   const t=r>.5?40:24,key='r'+a/r+':'+t
   add(cache[key]||=new T.TorusGeometry(1,a/r,6,t),m,x,y,z,r,r,r,new T.Quaternion().setFromEuler(new T.Euler(tilt,spin,0)))
 }
 function line(v,r,m){for(let i=1;i<v.length;i++)rod(v[i-1],v[i],r,m)}
 function finial(x,y,z,r=.074){
   C(x,y,z+.022,r,r,.044,'bronze');C(x,y,z+.098,.92*r,.41*r,.115,'gold')
   S(x,y,z+.18,.7*r,'gold');C(x,y,z+.25,.49*r,.004,.147,'bronze')
 }
 const leathers=['green','wine','walnut','red','blue','oak','oxblood']
 function folios(x,y,z,levels,scale=1){
   for(let i=0;i<levels;i++){
     const w=(.271+rand()*.175)*scale,h=(.043+rand()*.071)*scale,d=w*.69,m=pick(leathers)
     at(x+(rand()-.5)*.047,y+(rand()-.5)*.039,z+ h*.5,(rand()-.5)*.69,()=>{
       B(0,0,0,w-.019,d-.017,h-.02,'paper')
       for(let s of [-1,1])B(0,0,s*(h-.01)/2,w,d,.010,m)
       B(0,d/2,0,w,.018,h,m)
       for(let k of [-1,1])B(k*w*.336,d/2+.0098,0,.014,.006,h-.007,'bronze')
       if(i%2===0)B(0,d/2+.010,0,w*.34,.004,h*.38,'gold')
     })
     z+=h
   }
   return z
 }
 function chalice(x,y,z,s=1){
   let m=pick(['gold','patina','silver','bronze'])
   const profile=[[0,.115],[.026,.121],[.106,.034],[.189,.029],[.227,.119],[.322,.155],[.403,.157],[.467,.123],[.489,.142]]
   for(let i=1;i<profile.length;i++){
     let [a,f]=profile[i-1],[b,t]=profile[i]
     C(x,y,z+(a+b)*.5*s,f*s,t*s,(b-a)*s,i===7?'gold':m,14)
   }
   C(x,y,z+.49*s,.126*s,.126*s,.002,'dark',14)
   S(x,y,z+.143*s,.051*s,'bronze')
 }
 function dial(x,y,z,r){
   rod([x,y-.066,z],[x,y,z],r,'patina',40)
   rod([x,y,z],[x,y+.018,z],r*.913,'paper',40)
   for(let [v,s,m] of [[1,.056,'bronze'],[.905,.029,'gold'],[.695,.015,'iron'],[.58,.012,'bronze']])ring(x,y+.033,z,r*v,r*s,m)
   for(let k=0;k<60;k++){
     let a=tau*k/60,u=sin(a),v=cos(a),wide=k%5===0
     let l=wide?.705:.829
     rod([x+r*u*l,y+.033,z+r*v*l],[x+r*u*.87,y+.033,z+r*v*.87],r*(wide?.033:.009),'dark',5)
     if(wide)S(x+r*u*.618,y+.035,z+r*v*.618,.021*r,'bronze')
   }
   for(let [a,len] of [[1.13,.72],[-.61,.53]]){
     const u=cos(a),v=sin(a)
     rod([x-.161*r*v,y+.059,z-.161*r*u],[x+len*r*v,y+.059,z+len*r*u],.022*r,'iron')
     S(x+len*.75*r*v,y+.065,z+len*.75*r*u,.055*r,'bronze')
   }
   S(x,y+.075,z,.094*r,'gold')
 }
 function longcase(){
   B(0,0,1.81,.923,.554,3.62,'walnut')
   B(0,.28,1.71,.68,.063,1.855,'dark')
   for(let side of [-1,1]){
     let x=.392*side
     C(x,.314,1.719,.059,.054,2.049,'oak')
     for(let h of [.64,.72,.858,2.616,2.728])C(x,.314,h,.074,.074,.039,'bronze')
     finial(x,.12,3.774)
   }
   for(let [z,w,h,m] of [[.08,1.1,.16,'oak'],[.205,1.034,.063,'gold'],[.445,.988,.392,'wood'],[.657,1.046,.057,'bronze'],[2.746,1.11,.123,'oak'],[2.847,1.15,.057,'gold'],[3.338,1.094,.953,'wood'],[3.797,1.17,.093,'bronze']])B(0,0,z,w,.733,h,m)
   for(let k of [-1,0,1]){
     let x=k*.165,z=k===0?1.207:1.931+k*.18
     rod([x,.337,2.726],[x,.337,z],.017,k?'bronze':'gold')
     if(k)C(x,.337,z,.049,.049,.338,'bronze')
     else{rod([0,.29,z],[0,.38,z],.204,'gold',24);ring(0,.391,z,.148,.014,'bronze')}
   }
   dial(0,.435,3.32,.488)
   for(let s of [-1,1])rod([s*.556,.286,3.839],[0,.286,4.188],.053,'oak')
   finial(0,.286,4.178)
 }
 function reliquary(){
   B(0,0,1.675,1.37,.626,3.35,'walnut')
   for(let j of [-1,1]){
     const x=j*.319
     B(x,.339,1.71,.608,.069,2.865,'wood')
     B(x,.377,1.77,.487,.021,2.583,'dark')
     for(let k of [-1,1]){
       const t=x+k*.114
       B(t,.402,1.516,.201,.036,1.98,'oak')
       line([[t-.108,.435,.449],[t-.108,.435,2.54],[t,.435,2.878],[t+.108,.435,2.54],[t+.108,.435,.449]],.017,'bronze')
     }
     ring(x,.431,2.936,.105,.026,'gold')
     for(let z of [.623,1.19,2.189,3.1]){
       B(x,.448,z,.597,.046,.039,'bronze')
       for(let i of [-1,0,1])S(x+i*.221,.485,z,.022,'gold')
     }
     for(let i of [0,1]){
       C(j*(.692+.05*i),.302,1.742,.042,.048,3.022,'oak',8)
       finial(j*(.692+.05*i),.302,3.442+.095*i)
     }
     rod([.819*j,.363,3.353],[0,.363,4.534],.077,'oak')
     rod([.73*j,.421,3.351],[0,.421,4.401],.023,'gold')
     ring(j*.095,.488,1.559,.049,.013,'gold')
   }
   for(let k=0;k<20;k++)B(0,.015,3.341+.055*k,(20-k)*.071,.614,.057,'wood')
   for(let [z,m,w] of [[.111,'oak',1.503],[.227,'bronze',1.592],[.318,'wood',1.479],[3.23,'oak',1.546],[3.346,'bronze',1.624]])B(0,0,z,w,.811,.116,m)
   for(let i=0;i<6;i++)ring(.123*cos(tau*i/6),.445,3.731+.123*sin(tau*i/6),.083,.017,'bronze')
   ring(0,.444,3.731,.257,.023,'gold')
   finial(0,.366,4.515,.089)
 }
 function orrery(x,y,z,r){
   const center=z+1.26*r
   C(x,y,z+.06,.67*r,.61*r,.12,'walnut',20)
   C(x,y,z+.154,.54*r,.42*r,.076,'gold',22)
   S(x,y,center,.596*r,'patina')
   for(let j of [-2,-1,0,1,2])ring(x,y,center+j*r*.192,r*Math.sqrt(.6*.6-(j*.192)**2),.011*r,'gold',tau/4)
   for(let j=0;j<6;j++)ring(x,y,center,.603*r,.009*r,'bronze',0,j*tau/12)
   for(let [u,v,l] of [[0,.21,.96],[.457,-.38,.889],[-1.08,.25,1.02],[-.29,1.22,.786]]){
       ring(x,y,center,l*r,.037*r,'bronze',u,v)
       ring(x,y,center,(l-.067)*r,.011*r,'gold',u,v)
   }
   rod([x,y,z+.16],[x,y,center+1.06*r],.041,'gold')
   S(x,y,center+1.098*r,.063,'gold')
 }
 function chair(z,tilt){
   at(0,0,z,tilt,()=>{
     B(0,0,.48,.561,.529,.085,'oak')
     B(0,0,.548,.521,.498,.072,'wine')
     for(let j of [-1,1])for(let k of [-1,1]){
       C(j*.224,k*.214,.249,.028,.022,.494,'walnut')
       for(let h of [.04,.368,.426])C(j*.224,k*.214,h,.036,.036,.043,'bronze')
       if(k<0){
         C(j*.226,-.217,.926,.027,.026,.856,'oak')
         finial(j*.226,-.217,1.361,.049)
       }
     }
     B(0,-.219,1.293,.521,.062,.075,'wood')
     for(let j=-2;j<=2;j++)C(j*.074,-.221,.944,.014,.017,.655,'oak',8)
     B(0,-.226,1.031,.321,.071,.463,'green')
     ring(0,-.177,1.043,.108,.015,'gold')
   })
 }
 function painting(x,y,z,w,h,asset){
   B(x,y,z,w,.069,h,'oak')
   B(x,y+.042,z,w-.082,.042,h-.082,asset)
   for(let s of [-1,1]){
     B(x+s*(w/2-.037),y+.071,z,.065,.061,h,'bronze')
     B(x,y+.073,z+s*(h/2-.037),w,.063,.066,'gold')
     B(x+s*(w/2-.084),y+.082,z,.014,.018,h-.147,'gold')
     for(let j of [-1,1])S(x+s*(w/2-.037),y+.116,z+j*(h/2-.037),.043,'gold')
   }
 }
 function libraryStool(z){
   for(let j of [-1,1])for(let k of [-1,1])C(j*.44,k*.307,z/2,.054,.037,z,'walnut')
   for(let h of [.183,z-.052])B(0,0,h,1.104,.781,.099,'oak')
   B(0,0,z-.131,1.045,.758,.055,'bronze')
   folios(-.207,.052,.235,4)
 }
 function ladder(x,y,z,sign){
   for(let i of [-1,1])rod([x+.268*i,y,0],[x+.268*i+.322,y+.712*sign,z],.042,'oak')
   for(let h=.216;h<z-.072;h+=.295){
     let d=y+h/z*.712*sign,u=x+.322*h/z
     rod([u-.262,d,h],[u+.262,d,h],.029,'wood')
     for(let j of [-1,1])rod([u+.24*j,d,h],[u+.293*j,d,h],.035,'bronze')
   }
 }
 // Distinct artefacts present their carved fronts to an approaching traveller.
 at(-12.554,-2.108,0,-.958,longcase)
 at(-13.089,2.328,0,-2.401,reliquary)
 at(-18.183,-2.411,0,-.838,reliquary)
 at(-18.168,2.382,0,-2.218,()=>{libraryStool(1.466);orrery(0,0,1.462,.92)})
 at(-22.816,2.36,0,-2.279,longcase)
 at(-8.334,2.166,0,-2.43,()=>{libraryStool(.981);orrery(0,0,.983,.584)})
 at(-8.31,-2.13,0,-1.16,()=>{chair(0,.26);folios(.037,0,.59,6,.892)})
 for(let [x,y,r] of [[-13.68,-2.126,-.74],[-19.246,-1.973,-.55],[-14.454,2.119,-2.585],[-23.261,3.525,-2.77]]){
   at(x,y,0,r,()=>{libraryStool(1.023);chair(1.027,.36);folios(-.331,.163,1.025,7,.782)})
 }
 for(let [x,y,n] of [[-8.69,-1.584,11],[-9.06,1.583,9],[-11.98,1.644,24],[-13.925,1.647,31],[-14.251,-1.628,36],[-14.741,-1.585,19],[-17.418,1.604,25],[-17.126,-1.635,32],[-18.979,1.644,28],[-19.325,1.61,12],[-19.708,-1.639,26],[-22.501,-1.705,37],[-22.437,1.551,17]]){
    let h=folios(x,y,0,n);chalice(x,y,h,.6+rand()*.5)
 }
 for(let [i,x] of [-10.42,-15.95,-20.865].entries())for(let s of [-1,1]){
   at(x,s*2.299,0,s>0?-tau/2:0,()=>{
     B(0,0,3.653,2.67,.289,.122,'oak')
     B(0,.151,3.664,2.67,.015,.041,'gold')
     painting(-.393,.092,2.981,.921,1.129,'oil_'+[435596,436621,437055,436254,437421,435948][i*2+(s>0?1:0)])
     for(let k=0;k<3;k++)chalice(.617-k*.427,.019,3.72,.68+rand()*.45)
     folios(-.994,.03,3.719,6,.73)
   })
 }
 ladder(-10.095,-1.537,4.239,-1);ladder(-15.82,1.535,4.351,1);ladder(-21.163,-1.517,4.127,-1)
 for(let s of [-1,1]){
   for(let x of [-9.25,-13.67,-18.4,-22.7]){
      at(x,s*3.884,0,s<0?.133:3.12,()=>{
        libraryStool(.873)
        if(rand()<.5)chair(.875,.75)
        else orrery(0,0,.875,.514)
      })
   }
   for(let x of [-11.69,-16.02,-20.28]){
      B(x,2.84*s,4.812,.133,2.34,.154,'walnut')
      rod([x,s*1.731,4.85],[x,s*3.819,3.991],.064,'oak')
   }
   B(-16,s*1.776,4.902,16.427,.155,.157,'oak')
 }
 // A suspended constellation of salvaged brass hoops and old navigational spheres.
 for(let i=0;i<9;i++){
   let x=-8.84-i*1.736,y=(i%2?1:-1)*1.688,z=3.961+rand()*.292,r=.237+rand()*.231
   rod([x,y,z],[x,y,5.912],.011,'bronze')
   S(x,y,z,r*.246,'gold')
   for(let k=0;k<3;k++)ring(x,y,z,r*(1-k*.142),.012,'bronze',k*.628,k*1.473)
   for(let k=0;k<4;k++)S(x+r*cos(k*tau/4),y,z+r*sin(k*tau/4),.032,'gold')
 }
 const colors={gold:0xb78f4f,bronze:0x986241,walnut:0x532e22,wood:0x784d29,oak:0x68402e,paper:0xbfb297,green:0x25463e,patina:0x38665b,blue:0x293e54,iron:0x251c1e,dark:0x1b1211,silver:0x807978}
 for(let [m,b] of Object.entries(batches)){
   const geo=new T.BufferGeometry()
   for(let [name,values,stride] of [['position',b.p,3],['normal',b.n,3],['uv',b.u,2]])geo.setAttribute(name,new T.Float32BufferAttribute(values,stride))
   geo.setIndex(b.i)
   const mat=library[m]||new T.MeshStandardMaterial({name:m,color:colors[m]||0x592720,roughness:.73,metalness:['gold','silver','bronze','patina','iron'].includes(m)?.72:.02})
   const mesh=new T.Mesh(geo,mat)
   mesh.name='Salvage • '+m
   mesh.castShadow=mesh.receiveShadow=true
   g.add(mesh)
 }
 // Film and interactive visitors see the same shafts through the clerestory.
 // The export pipeline receives only the solid meshes.
 if(typeof document!=='undefined'){
   const rays=[],tc=[],idx=[],motes=[]
   const time=clock&&typeof clock==='object'&&'value' in clock?clock:{value:0}
   for(let [x,side,dx] of [[-9.63,1,2.182],[-13.88,1,2.31],[-18.13,1,1.76],[-22.38,1,2.229],[-13.88,-1,1.918],[-18.13,-1,1.644]]){
     // Light stops short of the opposite row. Each sample casts its own depth test.
     const start=vec(x,side*7.556,4.308),dir=vec(dx,-side*9.01,-3.628)
     const span=vec(.097,side*.403,-.984).normalize()
     const lateral=dir.clone().cross(span).normalize()
     for(let k=-2;k<=2;k++){
       let base=rays.length/3
       for(let t of [0,1])for(let j of [-1,1]){
         let point=start.clone().addScaledVector(dir,t).addScaledVector(span,j*(.641+t*.552)).addScaledVector(lateral,k*.206)
         rays.push(point.x,point.y,point.z);tc.push(j,t,.003*(1.1-.15*Math.abs(k))*(side<0?.56:1.))
       }
       idx.push(base,base+1,base+3,base+3,base+2,base)
     }
     for(let j=0;j<157;j++){
       let t=rand()*.91,u=rand()-.5,w=rand()-.5
       let v=start.clone().addScaledVector(dir,t).addScaledVector(span,u*1.25).addScaledVector(lateral,w*1.29)
       motes.push(v.x,v.y,v.z)
     }
   }
   const shaftGeo=new T.BufferGeometry().setIndex(idx)
   shaftGeo.setAttribute('position',new T.Float32BufferAttribute(rays,3))
   shaftGeo.setAttribute('shaft',new T.Float32BufferAttribute(tc,3))
   const shaders={transparent:true,depthWrite:false,blending:T.AdditiveBlending,uniforms:{time}}
   const shaft=new T.ShaderMaterial({...shaders,side:T.DoubleSide,forceSinglePass:true,
     vertexShader:`
       attribute vec3 shaft;
       varying vec3 beam;
       varying float depth;
       void main(){
         vec4 v=modelViewMatrix*vec4(position,1.);
         depth=-v.z;beam=shaft;gl_Position=projectionMatrix*v;
       }`,
     fragmentShader:`
       varying vec3 beam;
       varying float depth;
       void main(){
         float u=beam.x;
         float curtain=(1.-smoothstep(.41,1.,abs(u)))*(.81+.19*cos(u*37.2));
         float falloff=smoothstep(.0,.16,beam.y)*(1.-smoothstep(.57,1.,beam.y));
         float alpha=curtain*falloff*smoothstep(.42,2.4,depth)*beam.z;
         gl_FragColor=vec4(.49,.612,.681,alpha);
       }`})
   const beams=new T.Mesh(shaftGeo,shaft);beams.name='Clerestory • shafts'
   g.add(beams)
   const moteGeo=new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(motes,3))
   const particulate=new T.ShaderMaterial({...shaders,
     vertexShader:`
       uniform float time;
       varying float alpha;
       void main(){
         float n=float(gl_VertexID);
         vec3 p=position+.104*vec3(sin(n*1.21+.28*time),sin(time*.49+n*.813),sin(n*.9-.31*time));
         vec4 v=modelViewMatrix*vec4(p,1.);
         gl_Position=projectionMatrix*v;
         gl_PointSize=clamp((4.3+13.*fract(.618*n))/max(.28,-v.z),1.,11.);
         alpha=(.14+.12*sin(n*.79+time*.54))*smoothstep(.31,2.,-v.z)*(1.-smoothstep(8.,16.,-v.z));
       }`,
     fragmentShader:`
       varying float alpha;
       void main(){
         float d=distance(gl_PointCoord,vec2(.5));
         gl_FragColor=vec4(.907,.75,.502,alpha*(1.-smoothstep(.06,.5,d)));
       }`})
   const haze=new T.Points(moteGeo,particulate);haze.name='Archive • drifting dust'
   g.add(haze)
 }
 wing.add(g)
 return g
}
export { buildHoard }
