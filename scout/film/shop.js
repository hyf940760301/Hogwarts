// Night storefront on the other end of the paired passage. Dimensions in wing metres.
function shopLights(){
  const honey=[1,.562,.242],gold=[1,.686,.422],night=[.43,.724,1]
  return [[[-61.2,.6,3.65],772,night],[[-61.4,-2.9,2.71],315,night],[[-61.6,3.17,2.38],345,night],
    [[-64.42,1.34,2.37],291,honey],[[-67.93,1.86,1.87],204,gold],[[-70.83,-2.28,2.64],291,honey],
    [[-71.13,1.81,3.2],272,gold],[[-72.3,-.48,2.63],144,night],[[-66.67,-3.4,2.27],195,honey],
    [[-65.3,-.4,4.55],190,night],[[-69.65,3.46,2.1],117,honey]]
}
function buildShop({T,wing,clock}){
 const old=wing.getObjectByName('Shop')
 if(old)return old
 const g=new T.Group();g.name='Shop'
 const library={},batches={},cache={}
 wing.traverse(o=>{if(o.isMesh&&o.material?.name)library[o.material.name]=o.material})
 let seed=456129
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
 const lamp='ember',pane='wetPane',rug='rug',bottleGlass='bottle'
 const custom={
  ember:new T.MeshBasicMaterial({color:new T.Color(4.66,2.22,.69),name:'Brass lamp / wax'}),
  bottle:new T.MeshStandardMaterial({color:0x2f8778,roughness:.19,metalness:.22,transparent:true,opacity:.74,depthWrite:false,name:'Cased glass'}),
  rug:new T.MeshStandardMaterial({color:0x662c27,roughness:.94,name:'Dyed coir'}),
  wetPane:new T.ShaderMaterial({name:'Night / rain panes',uniforms:{t:clock||{value:0}},
    vertexShader:`varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`
    varying vec3 v; uniform float t;
    float h(vec2 p){p=fract(p*vec2(.1931,.11369));p+=dot(p,p.yx+12.8);return fract(p.x*p.y*37.82);}
    float n(vec2 p){vec2 f=fract(p);p=floor(p);f=f*f*(3.-2.*f);
     return mix(mix(h(p),h(p+vec2(1,0)),f.x),mix(h(p+vec2(0,1)),h(p+1.),f.x),f.y);}
    void main(){
      vec2 q=vec2(-v.z,v.y);
      float seed=h(vec2(floor(q.x*26.),4.5));
      vec2 drops=vec2(26.*q.x+sin(q.y*5.7+23.*seed)*.054,3.62*q.y+t*(.74+.63*seed)+seed*16.);
      vec2 d=(fract(drops)-.5)*vec2(1.,4.);
      float rain=exp(-dot(d,d)*24.)*(.18+.82*seed);
      vec2 u=q+.11*rain+.08*vec2(n(q*6.),n(q*3.9));
      float fog=n(u*1.35)*.42+.38*n(u*6.4)+.2*n(u*27.);
      vec3 col=vec3(.148,.26,.386)*(.63+.47*fog+.31*u.y);
      float j=floor((u.x+3.2)*.539);float ht=2.15+2.*h(vec2(91.4,j))+1.25*(.5-abs(fract((u.x+3.2)*.539)-.5));
      float cover=1.-smoothstep(ht-.08,ht+.065,u.y);
      col*=1.-cover*.731;
      vec2 house=u*vec2(2.9,1.48);vec2 win=abs(fract(house)-.5);
      float glow=(1.-smoothstep(.11,.39,win.x))*(1.-smoothstep(.18,.49,win.y));
      col+=cover*smoothstep(.55,.84,h(floor(house)))*glow*vec3(.76,.382,.13);
      col+=vec3(.081,.142,.214)*rain+vec3(.11,.14,.17)*fog;
      gl_FragColor=vec4(col,1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`})
 }
 function apothecary(x,y,z,scale=1){
   const h=(.24+rand()*.38)*scale,r=(.058+rand()*.081)*scale,m=pick([bottleGlass,'patina','blue','green','bronze'])
   C(x,y,z+.286*h,r,r*.987,h*.572,m)
   C(x,y,z+.649*h,r,.38*r,h*.156,m)
   C(x,y,z+.804*h,r*.37,r*.399,h*.176,m)
   C(x,y,z+.894*h,r*.472,.482*r,h*.052,'gold')
   C(x,y,z+.944*h,r*.329,.361*r,h*.094,'oak')
   if(rand()<.73)C(x,y,z+.31*h,1.015*r,1.001*r,h*.178,'paper')
 }
 function wax(x,y,z,h=.27){
   C(x,y,z+.024,.095,.08,.048,'bronze');C(x,y,z+.085,.036,.032,.09,'gold')
   C(x,y,z+.137,.088,.083,.028,'bronze')
   C(x,y,z+.14+h/2,.04,.037,h,'paper')
   S(x,y,z+.199+h,.022,lamp,.024,.061)
 }
 function lantern(x,y,z){
   rod([x,y,6.19],[x,y,z+.5],.019,'iron')
   ring(x,y,z+.49,.098,.018,'bronze')
   for(let [v,a,b,m] of [[.32,.238,.052,'bronze'],[-.34,.068,.229,'walnut']])C(x,y,z+v,a,b,.182,m,8)
   for(let s of [-1,1])C(x,y,z+s*.249,.215,.216,.035,'gold',8)
   C(x,y,z,.157,.172,.472,lamp,8)
   for(let i=0;i<8;i++){
    const a=tau*i/8
    rod([x+.199*cos(a),y+.199*sin(a),z-.25],[x+.202*cos(a),y+.202*sin(a),z+.25],.014,'iron')
   }
   S(x,y,z-.462,.058,'gold')
 }
 function drawers(x,y,z,w,n,rows){
   const sw=w/n
   for(let i=0;i<n;i++)for(let j=0;j<rows;j++){
     const X=x-w*.5+sw*(i+.5),Z=z+.183*(j+.5),Y=y+rand()**9*.091
     B(X,Y,Z,sw-.011,.21,.175,pick(['oak','wood','walnut']))
     B(X,Y+.113,Z,.117,.016,.063,'bronze')
     B(X,Y+.122,Z+.002,.078,.004,.032,'paper')
     S(X,Y+.141,Z-.036,.021,'gold')
   }
 }
 function casework(x,y,theta,w,H,rows,mode){
  at(x,y,0,theta,()=>{
    B(0,-.092,H*.5,w,.126,H,'dark')
    for(let s of [-1,1]){
      B(s*(w/2-.039),.192,H*.5,.089,.562,H,'oak')
      C(s*(w/2-.048),.507,H*.5,.053,.046,H,'walnut')
      for(let z of [.16,.254,.74,H-.19,H-.08])C(s*(w/2-.048),.507,z,.069,.068,.033,'gold')
    }
    for(let [h,a,m] of [[.071,.137,'wood'],[.796,.088,'oak'],[H,.105,'walnut'],[H+.08,.043,'bronze'],[H+.143,.076,'oak']])B(0,.192,h,w+.093,.62,a,m)
    drawers(0,.351,.098,w-.23,6,3)
    for(let j=0;j<rows;j++){
       let z=.818+j*((H-.806)/rows)
       B(0,.187,z,w-.119,.516,.06,'walnut');B(0,.452,z,w-.127,.025,.028,'bronze')
       for(let xx=-w/2+.289;xx<w/2-.208;xx+=.408){
          let b=z+.035,r=rand()
          if(r<.07)continue
          if(mode===1&&r<.54)folios(xx,.21,b,2+(rand()*5|0),.785)
          else if(r<.35)chalice(xx,.254,b,.69+.48*rand())
          else if(r<.45){
             C(xx,.205,b+.05,.161,.135,.10,'oak')
             S(xx,.205,b+.237,.146,pick(['patina','gold','silver','blue']))
             ring(xx,.205,b+.237,.179,.011,'bronze',rand(),rand())
          }else apothecary(xx,.24,b)
       }
    }
  })
 }
 function chime(x,y,z,r){
   for(let j=0;j<2;j++)ring(x,y,z,r-j*.039,.025-j*.016,'bronze',0,tau*j/9)
   rod([x-r,y,z],[x+r,y,z],.019,'gold')
   for(let i=-4;i<=4;i++){
      const h=.93*r*(1.-i*i/20),X=x+i*r*.214
      C(X,y,z-.5*h,.015,.017,h,'gold')
      S(X,y,z-h-.067,.047,'patina')
   }
 }
 // Stone cellar, dark joists, uneven oak floor, inset red runner.
 B(-67,0,-.16,14,10,.18,'stone')
 for(let i=0;i<40;i++)for(let j=0;j<5;j++)B(-72.6+j*2.8,-4.875+i*.25,-.037,2.795,.247,.074,pick(['wood','walnut','oak']))
 B(-67,0,.008,9.28,2.215,.016,rug)
 for(let s of [-1,1])for(let k of [0,1,2]){
   B(-67,s*(1.063-k*.054),.017,9.24,.01+k*.004,.002,k===1?'bronze':'oak')
   B(-67+s*(4.589-k*.054),0,.017,.014,2.106,.002,k===1?'bronze':'oak')
 }
 for(let i=-11;i<=11;i++)for(let s of [-1,1]){
   let x=-67+i*.378
   line([[x-.13,s*.868,.018],[x,.731*s,.018],[x+.13,s*.868,.018]],.008,'bronze')
 }
 for(let r of [.397,.49,.556,.605])ring(-67,0,.019,r,.006,'bronze',tau*.25)
 for(let i=0;i<8;i++){
   let a=i*tau/8
   ring(-67+.193*cos(a),.193*sin(a),.019,.187,.007,'bronze',tau*.25)
 }
 B(-67,0,6.29,14,10,.12,'walnut')
 for(let i=0;i<=33;i++)B(-73.8+i*.4115,0,6.211,.04,10,.071,'wood')
 for(let s of [-1,1]){
  B(-67,s*4.944,3.155,14,.112,6.31,'stone2')
  B(-67,s*4.819,.678,14,.185,1.355,'oak')
  B(-67,s*4.762,1.371,14,.247,.097,'walnut')
  for(let j=0;j<12;j++)B(-73.45+1.16*j,s*4.677,.62,.094,.089,1.202,'wood')
 }
 B(-73.92,0,3.153,.16,10,6.306,'stone')
 for(let h of [.224,4.95,5.144,5.83])B(-73.735,0,h,.178,9.883,.171,'walnut')
 for(let x of [-73.53,-70.36,-67.19,-64.02,-60.85]){
   B(x,0,5.978,.31,9.89,.385,'oak')
   for(let s of [-1,1]){
    B(x,s*4.705,3.01,.316,.312,5.992,'wood')
    rod([x,s*4.682,4.207],[x,s*2.954,5.938],.142,'walnut',8)
    for(let z of [1.35,3.916,4.066,5.41])B(x,s*4.696,z,.38,.382,.073,'bronze')
   }
 }
 // Leaded lancets in the eastern shopfront. All muntins are raised geometry.
 at(-60.1,0,0,tau/4,()=>{
   B(0,-.043,3.1,10,.108,6.22,'dark')
   for(let m=-1;m<=1;m++){
     let X=m*2.97
     B(X,.021,2.672,2.628,.017,3.944,pane)
     for(let s of [-1,1]){
        B(X+s*1.342,.092,2.653,.093,.153,4.052,'walnut')
        for(let j=0;j<14;j++){
          let u=(j+.5)/14,r=1.325*(1-u*u),v=3.364+1.223*u
          B(X+s*(r+1.342)*.5,.057,v,Math.max(.07,1.342-r),.062,.096,'walnut')
        }
        line(Array.from({length:20},(_,i)=>[X+s*1.308*(1-(i/19)**2),.106,3.362+1.232*i/19]),.057,'oak')
     }
     B(X,.11,.685,2.896,.26,.155,'oak');B(X,.089,4.661,2.79,.21,.139,'walnut')
     for(let j=-3;j<=3;j++)B(X+j*.304,.085,2.081,.022,.06,2.71,'iron')
     for(let j=0;j<6;j++)B(X,.083,.723+j*.505,2.615,.068,.022,'iron')
     B(X,.116,3.367,2.652,.073,.084,'oak')
     for(let r of [.484,.414])ring(X,.104,3.886,r,.023,'bronze')
     for(let j=0;j<8;j++)ring(X+.217*cos(tau*j/8),.1,3.884+.217*sin(tau*j/8),.109,.017,'gold')
   }
 })
 casework(-71.84,-4.43,0,2.795,3.84,4,1)
 casework(-68.76,-4.43,0,2.763,4.41,5,2)
 casework(-65.64,-4.43,0,2.85,3.31,4,1)
 casework(-71.95,4.46,tau/2,2.548,3.44,4,2)
 casework(-65.42,4.45,tau/2,2.69,4.12,5,1)
 casework(-73.43,2.94,-tau/4,1.86,3.51,4,2)
 at(-72.89,-2.721,0,-1.17,longcase)
 at(-68.668,4.599,0,tau/2,()=>painting(0,.083,3.079,2.22,2.863,'oil_435596'))
 at(-62.483,-4.373,0,-.21,()=>painting(0,.083,2.766,1.77,2.623,'oil_437421'))
 at(-73.562,0,0,-tau/4,()=>{dial(0,0,5.418,.469)})
 ladder(-69.181,-3.175,4.657,-1)
 // One long counter on the north side, a receipt book, open scales and loose papers.
 at(-66.95,2.603,0,.078,()=>{
   B(0,0,.554,5.25,1.002,1.103,'walnut')
   B(0,0,1.137,5.41,1.155,.098,'oak')
   B(0,-.493,.968,5.343,.135,.063,'bronze')
   B(0,-.501,.124,5.385,.128,.115,'wood')
   for(let i=-2;i<=2;i++){
      B(i*1.014,-.523,.565,.909,.073,.678,'wood')
      B(i*1.014,-.569,.58,.793,.041,.524,'walnut')
      ring(i*1.014,-.599,.596,.123,.017,'bronze')
      S(i*1.014,-.599,.596,.044,'gold')
   }
   folios(-1.97,.18,1.19,4)
   wax(-1.21,-.286,1.19,.411);wax(-1.427,-.214,1.19,.26)
   B(-.642,-.163,1.204,.531,.357,.026,'wine')
   for(let s of [-1,1]){
     B(-.647+s*.127,-.159,1.245,.243,.348,.045,'paper',s*.135)
     for(let k=0;k<9;k++)B(-.647+s*.126,-.305+.033*k,1.269+s*.001,.143+.05*rand(),.005,.004,'walnut',s*.135)
   }
   C(-.187,-.189,1.25,.079,.046,.117,'patina')
   rod([-.187,-.189,1.25],[-.058,-.112,1.725],.01,'gold')
   for(let j=1;j<14;j++)rod([-.105,-.13,1.52+j*.015],[-.134-j*.001,-.13,1.534+j*.015],.008,'paper')
   C(.671,.042,1.25,.278,.147,.113,'iron')
   C(.671,.042,1.74,.026,.018,1,'gold')
   finial(.671,.042,2.17)
   rod([.164,.042,2.126],[1.178,.042,2.242],.025,'bronze')
   for(let s of [-1,1]){
      const x=.671+s*.454,z=1.676+s*.057
      C(x,.042,z,.153,.203,.081,'bronze')
      for(let j=0;j<3;j++)rod([x+.195*cos(tau*j/3),.042+.195*sin(tau*j/3),z+.04],[x,.042,z+.45],.005,'gold')
   }
   for(let j=0;j<5;j++)apothecary(1.5+.21*j,(j%2?-.223:.193),1.191)
 })
 at(-67.23,3.742,0,2.82,()=>chair(0,.492))
 at(-70.58,-2.435,0,.23,()=>{
   libraryStool(.973);orrery(0,0,.976,.655)
 })
 at(-63.24,-2.712,0,-.37,()=>{
   libraryStool(1.08);folios(.259,0,1.086,3,.73)
   for(let i=0;i<3;i++)wax(-.429+.14*i,.18-.09*i,1.086,.217+.186*rand())
 })
 at(-66.13,-2.911,0,.27,()=>{chair(0,.38);folios(.017,0,.587,6,.711)})
 for(let [x,y,z] of [[-64.42,1.38,2.93],[-70.79,-2.28,3.22],[-67.59,-3.44,3.166],[-71.57,2.26,3.67]])lantern(x,y,z)
 for(let [x,y,z,r] of [[-61.44,2.77,3.64,.649],[-62.58,2.,3.19,.358],[-61.72,-2.44,4.11,.512]]){
    rod([x,y,6.112],[x,y,z+r],.011,'iron');at(x,y,z,.9,()=>chime(0,0,0,r))
 }
 const colors={gold:0xb78f4f,bronze:0x986241,walnut:0x532e22,wood:0x784d29,oak:0x68402e,paper:0xbfb297,green:0x25463e,patina:0x38665b,blue:0x293e54,iron:0x251c1e,dark:0x1b1211,silver:0x807978}
 for(let [m,b] of Object.entries(batches)){
   const geo=new T.BufferGeometry()
   for(let [name,values,stride] of [['position',b.p,3],['normal',b.n,3],['uv',b.u,2]])geo.setAttribute(name,new T.Float32BufferAttribute(values,stride))
   geo.setIndex(b.i)
   const mat=custom[m]||library[m]||new T.MeshStandardMaterial({name:m,color:colors[m]||0x592720,roughness:.73,metalness:['gold','silver','bronze','patina','iron'].includes(m)?.72:.02})
   const mesh=new T.Mesh(geo,mat)
   mesh.name='Curiosity • '+m
   mesh.castShadow=mesh.receiveShadow=true
   g.add(mesh)
 }
 wing.add(g)
 return g
}
export { buildShop, shopLights }
