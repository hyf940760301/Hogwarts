// Upper library and its two circular side rooms. Blender world coordinates with z up. One static
// batch per finish. The tower was surveyed against a 60 Hz camera path.
function buildStudy({T,model,clock}){
 const old=model.getObjectByName('Study')
 if(old)return old
 const g=new T.Group();g.name='Study';model.add(g)
 const batches={},cache={}
 let pictureCount=0,seed=456129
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
   if(!m)m='oak'
   const b=batches[m]||={p:[],n:[],u:[],i:[],c:[]},start=b.p.length/3
   const rgb=new T.Color(colors[m]||0x85592f).multiplyScalar(.82+rand()*.33);
   const s=geo.attributes.position,ns=geo.attributes.normal,uv=geo.attributes.uv
   mat.compose(vec(x,y,z),rotation||q,vec(w,-d,h)).premultiply(root)
   norm.getNormalMatrix(mat)
   for(let i=0;i<s.count;i++){
     p.fromBufferAttribute(s,i).applyMatrix4(mat)
     n.fromBufferAttribute(ns,i).applyNormalMatrix(norm)
     b.p.push(p.x,p.y,p.z);b.n.push(n.x,n.y,n.z);b.c.push(rgb.r,rgb.g,rgb.b)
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
 const leathers=['green','wine','walnut','red','blue','oak','oxblood','black','hide']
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
 const colors={clay:0x7e807c,caseGlass:0x6f888d,vial:0x468485,memory:0x68b6c1,silvered:0x9bbfc1,ink:0x412816,back:0x17272a,oak:0x58351f,wood:0x764b2d,walnut:0x442514,black:0x261917,iron:0x36322d,bronze:0x966024,gold:0xb18d60,patina:0x28555b,silver:0x978773,red:0x76332a,green:0x294535,oxblood:0x521e19,wine:0x442c28,hide:0x9b7647,blue:0x233849,paper:0xd1b990,stone:0x73776f,slate:0x374146,shadow:0x1f201c,dark:0x211813,cream:0x8f978c,amber:0x99b1ae,rose:0x688089,sky:0x7e9da8,light:0xffce79,pewter:0x838681,cup:0x857963,tide:0x59b1af}
 const X=-109.15,Y=19.97,Z=31.8,A=8.35,half=A*Math.tan(tau/16)
 const lamp=(x,y,z,h)=>{
    C(x,y,z+.083,.122,.031,.166,'bronze')
    C(x,y,z+.168,.076,.082,.034,'gold')
    C(x,y,z+.176+h*.5,.041,.038,h,'paper')
    S(x,y,z+.229+h,.022,'light',.021,.064)
 }
 function bay(w,d,o,kind){
   const r=w/2
   B(0,-.147,d/2,w,.31,d,'stone')
   B(0,.031,d/2,w-.09,.076,d-.073,'dark')
   for(let j=0;j<5;j++){
     const x=(j-2)*w*.175
     B(x,.073,d*.433,w*.164,.045,d*.744,j%2?'amber':kind)
   }
   for(let i=0;i<16;i++){
     const t=(i+.5)/16,v=cos(t*1.12),z=d*(.785+.191*t)
     B(0,.075,z,w*.865*v,.048,d*.014,i%6===1?kind:'amber')
   }
   for(let s of [-1,1]){
     C((r-.075)*s,.185,d*.384,.052,.061,d*.791,'cream',9)
     line(Array.from({length:16},(_,i)=>[s*r*.91*(1-(i/15)**1.67),.187,d*(.748+.228*i/15)]),.056,'stone')
     for(let j=1;j<3;j++)B(w*s*.173*j,.108,d*.451,.028,.048,d*.724,'iron')
   }
   for(let j=0;j<11;j++)B(0,.108,d*(.107+.057*j),w*.889,.052,.019,'bronze')
   for(let j=-3;j<=3;j++){
     let x=j*.115*w
     for(let n=0;n<5;n++){
       let h=d*(.094+.115*n)
       line([[x,.143,h],[x+.11*w,.143,h+.059*d],[x,.143,h+.118*d],[x-.11*w,.143,h+.059*d],[x,.143,h]],.009,'iron')
     }
   }
   for(let r1 of [.263,.218])ring(0,.154,d*.793,w*r1,.029,'iron')
   for(let j=0;j<6;j++)ring(.125*w*cos(tau*j/6),.161,d*.793+.125*w*sin(tau*j/6),w*.087,.015,'bronze')
   for(let h of [.068,d-.056])B(0,.163,h,w+.066,.359,.117,'cream')
 }
 function shelf(x,z,width,n){
    at(x,0,z,0,()=>{
     const H=n*.518+.124
     B(0,.13,H/2,width,.232,H,'black')
     for(let s of [-1,1]){
       let x=s*(width*.5-.082)
       B(x,.362,H/2,.152,.522,H,'walnut')
       C(x,.657,H/2,.066,.054,H,'wood',8)
       for(let h of [.14,.197,H-.197,H-.14])C(x,.655,h,.081,.081,.038,'bronze')
       finial(x,.56,H,.062)
     }
     for(let j=0;j<=n;j++){
       const h=.06+.518*j
       B(0,.373,h,width-.061,.528,.075,'oak')
       B(0,.654,h,width-.09,.031,.017,'gold')
       if(j===n)break
       let u=-width*.5+.174
       while(u<width*.5-.271){
         const w=.064+.097*rand(),d=.261+.119*rand(),a=.215+.215*rand(),y=.221+.5*d+.04*rand(),m=pick(leathers),x=u+w*.5
         B(x,y,h+.04+a/2,w-.004,d,a,m)
         if(rand()<.83){
            B(x,y+d*.5+.004,h+.04+a*.741,w*.731,.011,.022,pick(['gold','hide','bronze']))
            B(x,y+d*.5+.004,h+.04+a*.182,w*.803,.012,.013,'bronze')
         }
         u+=w+.012*rand()
       }
     }
     B(0,.617,H*.5,width-.158,.009,H-.074,'caseGlass')
     B(0,.655,H*.5,.044,.049,H,'wood')
     B(0,.411,H+.011,width+.134,.664,.133,'wood')
     for(let n=0;n<5;n++){
       let x=(n-2)*width*.173
       line([[x-width*.083,.728,H-.025],[x,.729,H+.124],[x+width*.083,.728,H-.025]],.016,'bronze')
     }
    })
 }
 // The side rooms are bounded by semicircular arrays of short, tangent
 // bookcase bays. All stairs and upper landings are independent solid treads.
 function shaft(x,y,H,r){
   C(x,y,H/2,r,r*.936,H,'stone',16)
   for(let i=0;i<8;i++){
     let a=tau*i/8
     C(x+.818*r*cos(a),y+.818*r*sin(a),.5*H,.244*r,.227*r,H-.088,'clay',9)
   }
   for(let [z,d,w,k] of [[.119,1.38,.238,'clay'],[.257,1.26,.066,'cup'],[.434,1.13,.286,'stone'],[.617,1.238,.079,'clay'],[H-.523,1.14,.09,'cup'],[H-.33,1.21,.31,'stone'],[H-.154,1.315,.082,'clay'],[H-.053,1.346,.109,'stone']])C(x,y,z,r*d,r*d,w,k,16)
 }
 function pointed(r,h,d,y,z,m,l=.064){
   for(let side of [-1,1])line(Array.from({length:17},(_,i)=>{
     let a=i/16
     return [side*r*(1-Math.pow(a,1.83)),y,z+h*a]
   }),l,m)
 }
 function vaultArc(x,y,w,H,ang){
  at(x,y,0,ang,()=>{
   for(let s of [-1,1]){
     shaft(s*w,0,H,.402)
     shaft(s*(w-.337),-.176,H-.196,.149)
   }
   for(let [r,d,F,h,M] of [[0,.012,'stone',.238,0],[-.18,.12,'clay',.11,-.16],[.182,.128,'cup',.086,.051],[-.322,.084,'stone',.074,-.22],[.326,-.024,'stone',.139,.217]]){
       pointed(w+r,2.539,0,d,H+M,F,h)
   }
   for(let s of [-1,1]){
    for(let i=1;i<=9;i++){
     let q=i/9.56
     const x=s*w*(1-Math.pow(q,1.83)),z=H+q*2.539
     rod([x,.277,z],[x,.324,z],.074,'clay',7)
    }
    rod([s*w,.008,H+.123],[s*w,.008,10.72],.204,'stone',12)
   }
   for(let d of [.18,-.083])rod([0,d,H+2.51],[0,d,10.91],.139,'clay',8)
  })
 }
 // Pointed sash. Clear opening between 5.66 and 8.10 on the actual surveyed
 // camera pass, with a solid sill, deep reveals and leaded side lights.
 function casement(){
    const r=1.497,sill=5.62,spring=7.814
    B(0,-.104,sill*.5,2*half+.035,.56,sill,'stone')
    for(let k of [-1,1]){
       B(k*(r+half)*.5,-.123,8.586,half-r+.057,.499,6.322,'stone')
       at(k*2.293,.211,5.692,0,()=>bay(1.531,3.769,0,'sky'))
       C(k*1.474,.249,6.931,.084,.084,2.451,'clay',12)
       for(let z of [5.727,7.75,7.91])C(k*1.474,.254,z,.123,.13,.098,'cup',12)
    }
    for(let j=0;j<20;j++){
       let v=(j+.5)/20
       let w=1.45*(1-Math.pow(v,1.83))
       for(let k of [-1,1])B(k*(1.57+w)/2,-.136,spring+1.537*v,1.57-w,.45,.083,'stone')
    }
    B(0,-.185,10.613,3.122,.402,2.54,'stone')
    for(let [z,w,h,k] of [[5.404,.754,.171,'clay'],[5.537,.899,.127,'stone'],[5.628,.958,.063,'cup'],[5.693,.728,.081,'clay']])B(0,.083,z,6.73,w,h,k)
    pointed(1.476,1.531,0,.254,spring,'stone',.071)
    pointed(1.38,1.519,0,.304,spring-.079,'iron',.042)
    for(let s of [-1,1]){
      B(s*1.384,.251,6.904,.071,.183,2.323,'oak')
      ring(s*.766,.285,8.021,.253,.039,'bronze')
      line([[s*1.36,.328,7.144],[s*1.115,.328,7.573],[s*.628,.328,7.821],[0,.328,8.527]],.048,'iron')
      B(s*1.228,.237,6.892,.034,.023,2.31,'iron')
      for(let j=0;j<4;j++)B(s*1.327,.236,6.098+j*.36,.259,.027,.028,'iron')
    }
    ring(0,.198,8.896,.352,.042,'bronze')
    for(let i=0;i<4;i++)ring(.153*cos(i*tau/4),.219,8.896+.153*sin(i*tau/4),.141,.023,'bronze')
    for(let j of [-1,0,1])shelf(j*2.008,.463,1.997,7)
    for(let z of [.202,.436,4.358,4.591])B(0,.428,z,6.581,.847,.102,'oak')
    for(let i=0;i<34;i++)C(-3.18+.192*i,.962,4.932,.028,.028,.757,'bronze',7)
    B(0,.962,5.306,6.468,.089,.093,'walnut')
 }
 function portrait(x,y,z,w,h){
   const index=pictureCount++
   const name='Study / Portrait '+String(index).padStart(2,'0')
   const geo=new T.PlaneGeometry(w,h)
   geo.rotateY(Math.PI)
   geo.translate(x,z,-y)
   geo.applyMatrix4(root)
   const mat=new T.MeshStandardMaterial({name,roughness:.725,color:0xffffff})
   const mesh=new T.Mesh(geo,mat)
   mesh.name=name;mesh.userData.art=index;mesh.receiveShadow=true
   g.add(mesh)
   B(x,y-.036,z,w+.074,.052,h+.052,'black')
   for(let [off,r,t,k] of [[.004,.035,.018,'bronze'],[.032,.027,.037,'gold'],[.072,.067,.021,'walnut'],[.105,.021,.029,'bronze'],[.128,.031,.011,'wood']]){
     for(let s of [-1,1]){
       B(x+s*(.5*w+off),y+t,z,r,.047,h+off*2+r,k)
       B(x,y+t,z+s*(.5*h+off),w+off*2,.049,r,k)
     }
   }
   for(let s of [-1,1])for(let t of [-1,1]){
     const xx=x+s*(w/2+.067),zz=z+t*(h/2+.064)
     S(xx,y+.066,zz,.033,'gold',.023,.033)
     for(let k=1;k<=3;k++){
       S(xx-k*s*.044,y+.044,zz,.016,'bronze')
       S(xx,y+.044,zz-k*t*.044,.016,'bronze')
     }
   }
 }
 function stairTower(){
   // Twin flights wrap the perimeter, meeting on the library landing.
   const top=3.16,steps=19,step=2.053/steps
   for(let s of [-1,1]){
     let prev=null,bottom=null
     for(let i=0;i<steps;i++){
       const a=.92-(i+.5)*step,h=(i+1)*top/steps
       at(0,0,h,s===1?a:Math.PI-a,()=>{
         for(let j=0;j<4;j++)at(0,0,0,(j-1.5)*step/4,()=>{
           B(1.845,0,-.093,1.312,.069,.179,'clay')
           B(1.843,0,-.009,1.336,.072,.03,'stone')
         })
         B(1.198,0,-.116,.081,.166,.169,'stone')
         C(1.213,0,.394,.031,.033,.819,'bronze',8)
         for(let z of [.043,.136,.662])C(1.213,0,z,.052,.056,.063,'cup',7)
       })
       const pt=[s*1.213*cos(a),1.213*sin(a),h+.837],bt=[pt[0],pt[1],h-.119]
       if(prev){rod(prev,pt,.057,'walnut',9);rod(bottom,bt,.097,'stone',8)}
       else finial(pt[0],pt[1],pt[2],.065)
       prev=pt;bottom=bt
     }
   }
   for(let i=0;i<32;i++){
      let b=-3.154+(i+.5)*.111
      let x=Math.min((b>-.876?1.184:1.777),Math.sqrt(Math.max(0,10.05-b*b)))
      B(0,b,top-.104,2*x,.116,.212,'oak')
   }
   for(let z of [2.812,3.043,3.154])B(0,.395,z,2.41,.137,.088,z===3.043?'bronze':'wood')
   for(let s of [-1,1])shaft(.964*s,-.024,2.798,.154)
   C(0,-.57,top+.08,.602,.643,.166,'wood',28)
   orrery(0,-.57,top+.154,.949)
   for(let i=0;i<24;i++){
     let a=tau*i/24
     rod([.827*cos(a),-.57+.827*sin(a),4.507],[.932*cos(a),-.57+.932*sin(a),4.507],.019,'gold')
   }
   ring(0,-.57,4.507,.938,.038,'gold',tau/4)
 }
 function roundLibrary(spiral){
    const d=3.233,panels=9,w=2*d*Math.tan(tau/(4*panels))
    C(0,0,-.148,3.384,3.38,.236,'stone',32)
    C(0,0,-.012,3.326,3.33,.038,'wood',32)
    C(0,0,-13.156,2.591,3.294,25.829,'stone',32)
    for(let h of [-5,-.429,9.919])C(0,0,h,3.378,3.432,.259,'cup',32)
    C(0,0,12.133,3.477,.064,4.353,'slate',32)
    C(0,0,11.331,3.408,1.128,2.85,'stone',32)
    for(let i=0;i<panels;i++){
       const a=-Math.PI+(i+.5)*Math.PI/panels
       at(d*cos(a),d*sin(a),0,a+tau/4,()=>{
         B(0,-.129,5.116,w+.052,.316,10.233,'stone')
         if(i%2===0){
           if(!spiral||i!==4)shelf(0,.228,w-.031,spiral?5:7)
           else at(0,.162,.284,0,()=>bay(w-.06,3.846,0,'sky'))
           if(i===4)shelf(0,spiral?3.175:4.807,w-.036,7)
           else at(0,.122,4.706,0,()=>bay(w-.04,4.735,0,'sky'))
         }else{
           at(0,.122,.383,0,()=>bay(w-.04,3.995,0,'sky'))
           shelf(0,4.814,w-.02,7)
         }
         C(w*.501,.19,5.085,.077,.083,10.121,'clay',9)
         if(spiral&&i%2===0)portrait(0,.768,5.41+(i%4)*.307,.709,1.18)
         for(let z of [spiral?3.064:4.168,spiral?3.168:4.296,9.808])B(0,.168,z,w+.158,.69,.098,'wood')
       })
    }
    if(!spiral)for(let u=0;u<31;u++){
       const a=-Math.PI+(u+.5)*Math.PI/31
       at(0,0,0,a,()=>{
        B(2.494,0,4.463,1.539,.311,.207,'oak')
        B(1.739,0,4.428,.129,.216,.27,'wood')
        if(!spiral||u<16||u>22){
          C(1.776,0,5.011,.034,.024,.892,'bronze',7)
          B(1.783,0,5.46,.114,.197,.08,'oak')
        }
       })
    }
    if(spiral)stairTower()
    for(let s of [-1,1]){
       B(3.197*s,0,5.136,.301,.371,10.27,'clay')
       for(let h of [.269,4.361,5.492,9.453])B(3.197*s,0,h,.414,.462,.166,'cup')
    }
    B(0,-.021,10.945,6.872,.436,1.814,'stone')
 }
 function cabinet(){
  // Thirty stoppered vessels per ledge with individual ivory tags.
  const width=3.318,n=30
  B(0,-.065,1.82,width,.468,3.644,'walnut')
  B(0,.196,1.954,width-.128,.167,2.838,'back')
  for(let side of [-1,1]){
    let x=side*1.659
    B(x,.068,1.918,.148,.631,3.841,'oak')
    for(let j=0;j<=2;j++){
       let xx=x+side*(j-1)*.053
       C(xx,.376,1.904,.036,.038,3.627,j===1?'bronze':'walnut',10)
       finial(xx,.315,3.834,.049)
    }
  }
  for(let [z,w,m,h] of [[.068,3.682,'wood',.131],[.184,3.572,'bronze',.062],[.521,3.493,'oak',.112],[.623,3.643,'bronze',.054],[3.43,3.515,'oak',.17],[3.532,3.652,'bronze',.044],[3.611,3.693,'wood',.091]])B(0,.117,z,w,.746,h,m)
  for(let j=0;j<8;j++){
    const z=.697+j*.331
    B(0,.36,z,width-.171,.258,.034,'wood')
    B(0,.499,z,width-.152,.033,.024,'bronze')
    for(let i=0;i<n;i++){
      const x=(i-(n-1)/2)*.102,h=.204+rand()*.057,r=.031+rand()*.012,y=.373+.028*rand(),base=z+.024
      let k=pick(['memory','silvered','vial','memory'])
      C(x,y,base+h*.29,r,r*.989,.58*h,k,9)
      C(x,y,base+h*.643,r,.018,h*.128,k,9)
      C(x,y,base+h*.793,.015,.016,h*.212,k,8)
      C(x,y,base+h*.924,.022,.024,h*.051,'pewter',8)
      C(x,y,base+h,.016,.018,.038,'oak',7)
      const a=(rand()-.5)*.54,sz=.048+rand()*.021
      B(x,y+r+.008,base+h*.373,.071,.006,sz,'paper',a)
      for(let q of [-1,1])B(x,y+r+.012,base+h*.373+.008*q,.025+rand()*.029,.004,.005,'ink',a)
    }
  }
  for(let x of [-1.582,-.511,.511,1.582]){
    B(x,.514,1.992,.034,.077,2.749,'walnut')
    B(x,.562,1.99,.017,.027,2.703,'gold')
  }
  for(let x of [-1.039,0,1.039]){
    B(x,.506,2.011,.995,.009,2.618,'caseGlass')
    B(x,.348,.348,.975,.148,.221,'wood')
    S(x,.445,.377,.041,'bronze')
    pointed(.457,.341,0,.534,3.603,'oak',.044)
  }
  for(let s of [-1,1])rod([s*1.804,.189,3.688],[0,.189,4.431],.073,'walnut')
  for(let i=0;i<13;i++)B(0,.072,3.642+.056*i,3.312-i*.249,.592,.059,'wood')
  ring(0,.409,3.932,.201,.028,'bronze')
 }
 at(X,Y,Z,0,()=>{
   // Clock-side and flying-side portals are centered on the polygon normals.
   const R=A/Math.cos(tau/16)
   at(0,0,0,tau/16,()=>C(0,0,-19.24,R,R,38.191,'stone',8))
   at(0,0,0,tau/16,()=>C(0,0,-.088,R,R,.169,'oak',8))
   for(let [r,z,m,h] of [[8.31,-.016,'wood',.024],[6.91,.005,'walnut',.017],[6.73,.018,'wood',.016],[5.98,.028,'wine',.013],[2.35,.04,'walnut',.025],[1.92,.055,'oak',.019]])C(0,0,z,r,r,h,m,80)
   for(let r of [1.485,1.66,1.91,2.16,2.338,5.581,5.644,5.794,5.926,6.726])ring(0,0,.066,r,.015,'bronze',tau/4)
   for(let i=0;i<48;i++)at(0,0,.059,i*tau/48,()=>{
      line([[5.83,-.281,0],[5.48,0,0],[5.83,.281,0]],.008,'gold')
      if(i%2===0)rod([5.983,0,-.026],[8.27,0,-.026],.011,'walnut')
   })
   for(let i=0;i<8;i++){
     let ang=i*tau/8
     at(A*cos(ang),A*sin(ang),0,ang+tau/4,()=>{
       let entry=i===0, exit=i===3
       if(exit){
          casement()
          for(let [x,z,w,h] of [[-2.17,2.746,1.208,1.694],[-.457,2.265,1.39,1.97],[1.073,2.93,1.003,1.326],[2.417,2.31,.854,1.187],[-2.367,1.24,.747,.805],[.995,1.511,.852,.757],[2.451,3.717,.701,.909]])portrait(x,.822,z,w,h)
       }else if(i===4||i===6){
          roundLibrary(i===4)
       }else if(entry){
          let s=entry?1.88:2.43,H=entry?4.81:9.39
          for(let k of [-1,1]){
            B(k*(s+half)*.5,-.137,5.888,half-s+.05,.392,11.781,'stone')
            C(k*(s+.087),.149,H*.5,.151,.131,H,'oak')
            for(let z of [H-.33,H-.22,.23,.52])C(k*(s+.087),.154,z,.169,.172,.067,'bronze')
            line(Array.from({length:18},(_,i)=>[k*s*(1-(i/17)**1.57),.174,H-.52+1.286*i/17]),.132,'oak')
          }
          B(0,-.161,(11.79+H+.734)/2,2*s,.419,11.79-H-.734,'stone')
          if(entry){at(0,.10,6.04,0,()=>bay(2.9,4.685,0,'amber'))}
          B(0,.032,-.131,s*2+1,1.105,.268,'oak')
       }else{
          B(0,-.265,5.874,2*half+.25,.535,11.766,'stone')
          if(i===4){
             B(0,.025,1.02,6.7,.113,2.045,'oak')
             for(let j of [-1,0,1])at(j*1.932,.264,2.054,0,()=>bay(1.89,7.253,0,j?'sky':'amber'))
          }else{
             B(0,.05,.448,6.789,.254,.882,'walnut')
             for(let j of [-1,0,1])shelf(j*2.008,.608,1.997,7)
             if(i===2||i===5||i===1){
               const sites=i===2?[[-1.929,2.203,1.01,1.45],[.02,2.83,1.223,1.596],[2.06,2.64,1.083,1.78],[.02,1.309,.641,.825],[1.82,1.159,.764,.572]]:[[-1.91,2.788,1.13,1.561],[1.93,2.31,.974,1.471]]
               for(let [x,z,w,h] of sites)portrait(x,.826,z,w,h)
             }
             if(i%2){
               for(let j of [-1,0,1])at(j*1.896,.266,5.157,0,()=>bay(1.821,4.967,0,j?'amber':'rose'))
             }else{
               for(let j of [-1,0,1])shelf(j*2.008,5.064,1.997,7)
             }
             for(let z of [.255,.476,4.653,4.838])B(0,.477,z,6.844,.901,.117,'oak')
             for(let n=0;n<=31;n++){
                let x=-3.038+n*.196
                C(x,.944,5.288,.025,.023,.761,'bronze',6)
                if(n%4===0)S(x,.944,5.678,.065,'gold')
             }
             B(0,.948,5.657,6.159,.089,.095,'walnut')
          }
       }
       for(let s of [-1,1]){
          const x=s*(half-.187)
          C(x,.336,5.724,.193,.169,11.446,'oak')
          C(x,.511,5.724,.069,.064,11.446,'wood')
          for(let z of [.26,.347,4.648,5.134,9.176,9.325,10.659])C(x,.366,z,.231,.246,.106,'bronze')
          rod([x,.334,9.22],[x*.58,3.81,12.413],.152,'walnut')
          C(x,-.532,-12.18,.443,.299,46.51,'stone',8)
          for(let z of [-32,-21,-11,-2,1.1,7.5,10.7])C(x,-.532,z,.469,.437,.198,'slate',8)
       }
       for(let z of [10.551,10.707,11.594])B(0,.039,z,2*half+.47,.81,.141,'wood')
       if(!entry&&!exit&&i!==4&&i!==6){
         for(let z of [1.74,6.41]){
            B(0,-.577,z+1.12,.751,.138,2.241,'shadow')
            B(0,-.668,z-.064,.932,.28,.166,'stone')
            for(let x of [-.29,0,.29])B(x,-.681,z+1.059,.027,.084,2.207,'bronze')
         }
       }
     })
   }
   C(0,0,14.595,8.904,.892,6.015,'walnut',32)
   C(0,0,15.643,9.54,.041,8.117,'slate',32)
   for(let i=0;i<16;i++)at(0,0,0,i*tau/16,()=>{
     rod([8.664,0,11.546],[.422,0,17.209],.117,'oak')
     rod([9.48,0,11.681],[.147,0,19.593],.058,'iron')
   })
   for(let h of [11.61,11.751])C(0,0,h,9.427,9.356,.117,'slate',32)
   finial(0,0,19.687,.293)
   // Desk dais, divided arches opening to the two adjoining circular rooms.
   C(-3.34,.28,.077,3.09,3.09,.185,'clay',80)
   C(-3.34,.28,.204,2.904,2.904,.104,'walnut',80)
   for(let r of [2.84,2.766])ring(-3.34,.28,.26,r,.017,'bronze',tau/4)
   vaultArc(-5.844,0,2.87,4.94,-tau/4)
   vaultArc(-2.11,.28,3.686,5.242,-tau/4)
   at(-3.155,.28,0,-tau/4,()=>{
       for(let i=0;i<3;i++)pointed(4.232+i*.142,2.581,0,-.117+.141*i,5.074+i*.104,'stone',.092)
       for(let s of [-1,1]){
          shaft(s*4.37,0,5.118,.211)
          rod([s*4.37,0,5.067],[s*4.37,0,10.788],.12,'clay')
       }
   })
   vaultArc(0,-6.337,2.853,4.92,0)
   at(-.617,-3.164,.043,-.691,cabinet)
   // The memory cabinet is on the southern side of the basin.
   // Raised mineral basin, concentric scale divisions and illuminated surface.
   at(1.47,-.42,0,0,()=>{
      for(let [z,a,b,h,m] of [[.134,.831,.829,.144,'cup'],[.242,.758,.697,.081,'bronze'],[.462,.57,.349,.372,'cup'],[.684,.421,.433,.084,'gold'],[.790,.453,.599,.137,'cream'],[.996,.616,1.049,.295,'cup'],[1.138,1.071,1.078,.055,'bronze'],[1.207,1.04,1.091,.092,'cream']])C(0,0,z,a,b,h,m,64)
      for(let r of [.994,1.078])ring(0,0,1.254,r,.013,'gold',tau/4)
      C(0,0,1.264,.971,.971,.012,'tide',96)
      for(let i=0;i<54;i++)at(0,0,0,tau*i/54,()=>{
        rod([.998,0,1.274],[1.069,0,1.274],.009,'bronze')
        line([[1.013,-.043,1.099],[1.069,0,1.175],[1.013,.043,1.099]],.012,'gold')
        if(i%6===0)S(.847,0,.944,.062,'patina')
      })
   })
   at(-3.34,.28,.255,-tau/4,()=>{
     B(0,0,.946,3.841,1.451,.128,'oak')
     B(0,.46,.453,3.62,.158,.833,'walnut')
     for(let j=-5;j<=5;j++){
       const x=j*.317
       B(x,.563,.464,.271,.057,.684,'black')
       B(x,.614,.455,.173,.041,.471,'wood')
       for(let s of [-1,1]){
          C(x+s*.114,.642,.342,.021,.024,.477,'oak',7)
          rod([x+s*.113,.648,.572],[x,.653,.751],.023,'bronze')
       }
       at(x,.682,.474,0,()=>{
          for(let s of [-1,1])C(s*.078,0,-.132,.014,.011,.327,'bronze',6)
          pointed(.083,.144,0,.006,.027,'wood',.015)
          ring(0,.01,.034,.045,.009,'bronze')
          S(0,.006,.211,.021,'gold')
       })
     }
     B(0,.648,.111,3.745,.087,.082,'oak')
     B(0,.754,.914,3.971,.099,.087,'wood')
     B(0,.768,.992,3.994,.127,.017,'bronze')
     for(let s of [-1,1]){
       B(s*1.409,0,.46,.786,1.166,.918,'walnut')
       for(let i=0;i<4;i++){
         B(s*1.409,.625,.174+i*.195,.674,.114,.172,'wood')
         S(s*1.409,.699,.174+i*.195,.042,'bronze')
       }
       if(s>0)B(0,0,.845,3.897,1.461,.053,'bronze')
       lamp(s*1.57,.362,1.018,.474)
       folios(s*1.073,.158,1.021,5,.961)
       B(s*.168,.091,1.048,.337,.537,.045,'paper',s*.083)
       for(let j=0;j<8;j++)B(s*.168,.272-.056*j,1.076,.257,.008,.006,'iron',s*.066)
     }
     at(0,-1.34,.018,0,()=>{
       chair(0,0);B(0,-.289,1.326,.821,.198,1.702,'wine')
       B(0,-.186,1.689,.706,.091,1.141,'walnut')
       for(let i=-2;i<=2;i++){
          let x=i*.131,h=2.441-.116*Math.abs(i)
          B(x,-.129,1.126+(h-1.126)/2,.113,.085,h-1.126,'walnut')
          C(x,-.082,1.842,.019,.022,h-1.568,'bronze',6)
       }
       for(let s of [-1,1]){
          C(s*.468,-.229,1.304,.067,.071,2.624,'walnut',12)
          finial(s*.469,-.228,2.574,.112)
          rod([s*.39,-.074,2.149],[0,-.085,2.604],.064,'wood',8)
       }
       for(let k of [-1,1]){C(k*.397,-.24,1.096,.046,.039,1.633,'oak');finial(k*.397,-.24,1.923)}
       line([[-.385,-.228,1.829],[0,-.229,2.137],[.385,-.228,1.829]],.046,'bronze')
     })
     C(.624,.29,1.083,.088,.047,.14,'blue')
     rod([.624,.29,1.121],[.862,.281,1.618],.016,'gold')
     for(let i=0;i<21;i++)rod([.706+.0072*i,.286,1.294+i*.015],[.664+i*.0061,.287,1.409+i*.014],.012,'paper')
     orrery(-.632,-.33,1.022,.351)
   })
   for(let [x,y,r] of [[2.772,4.124,.681],[3.898,-3.691,.53]]){
      C(x,y,.124,.72,.63,.181,'oak');C(x,y,.58,.23,.14,.772,'walnut')
      C(x,y,1.04,.63,.684,.102,'bronze')
      orrery(x,y,1.096,r)
      lamp(x+.47,y+.31,1.09,.25)
   }
   for(let j of [-1,1]){
      for(let i=0;i<2;i++){
        if(i===0)continue;const x=1.977,y=j*3.72
        rod([x,y,4.139],[x,y,11.75],.019,'bronze')
        ring(x,y,4.049,.437,.031,'gold',tau/4)
        for(let k=0;k<6;k++)lamp(x+.431*cos(tau*k/6),y+.431*sin(tau*k/6),4.067,.216)
      }
   }
 })
 const watts=clock||{value:0}
 const glass=['amber','rose','sky']
 for(let [key,b] of Object.entries(batches)){
   const geo=new T.BufferGeometry()
   for(let [name,values,stride] of [['position',b.p,3],['normal',b.n,3],['uv',b.u,2],['color',b.c,3]])geo.setAttribute(name,new T.Float32BufferAttribute(values,stride))
   geo.setIndex(b.i)
   const metal=['bronze','gold','patina','silver','iron'].includes(key)
   const wood=['oak','wood','walnut'].includes(key)
   const lit=key==='light',window=glass.includes(key),water=key==='tide'
   const bottle=['memory','vial','silvered'].includes(key),cabinetPane=key==='caseGlass',carpet=key==='wine'
   const mat=new T.MeshStandardMaterial({
     vertexColors:true,transparent:cabinetPane,depthWrite:!cabinetPane,opacity:cabinetPane?.083:1,
     roughness:metal?.443:water?.133:bottle?.193:cabinetPane?.125:.752,metalness:metal?.778:water?.34:bottle?.167:cabinetPane?.41:.017,
     name:'Study / '+key,side:T.DoubleSide
   })
   mat.customProgramCacheKey=()=> 'study'+(wood?'grain':bottle?'vial':water?'pool':carpet?'carpet':metal?'cast':lit?'flame':window?'pane':'solid')
   mat.onBeforeCompile=s=>{
     s.uniforms.studyTime=watts
     s.vertexShader='varying vec3 stp;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n stp=position-vec3(-109.15,31.8,-19.97);')
     s.fragmentShader=`
       varying vec3 stp;uniform float studyTime;
       float stHash(vec2 p){vec3 p3=fract(p.xyx*.1031);p3+=dot(p3,p3.yzx+31.8);return fract((p3.x+p3.y)*p3.z);}
       float stNoise(vec2 p){
         vec2 a=floor(p),u=fract(p);u=u*u*(3.-2.*u);
         return mix(mix(stHash(a),stHash(a+vec2(1.,0.)),u.x),mix(stHash(a+vec2(0.,1.)),stHash(a+1.),u.x),u.y);
       }
       float stFbm(vec2 p){return .543*stNoise(p)+.281*stNoise(p*2.19)+.136*stNoise(p*4.37)+.073*stNoise(p*9.55);}
     `+s.fragmentShader
     s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
        vec3 P=stp;
        float puddle=stFbm(P.xz*3.63+P.y*.8);
        vec2 stUv=vec2(P.x+.68*P.z,P.y+.422*P.z);
        float pits=stNoise(stUv*91.);
        float dye=stFbm(stUv*3.);
        float fine=smoothstep(.011,.064,length(fwidth(stUv)));
        pits=mix(pits,.5,fine);
        diffuseColor.rgb*=.61+.421*dye+.227*pits;
        vec2 bruise=stUv*2.4;
        float stains=stFbm(bruise*.349+2.55*dye);
        float mineral=smoothstep(.43,.812,stains+mix(pits,.48,fine)*.121);
        diffuseColor.rgb*=mix(vec3(1.13,1.092,1.038),vec3(.632,.721,.734),mineral);
        float mottled=stNoise(bruise*21.);
        normal=normalize(normal+.092*(mottled-.5)*(1.-fine)*vec3(.412,.915,.39));
        roughnessFactor=clamp(roughnessFactor+.09*(dye+pits-1.),.065,.97);
        ${wood?`
        float knots=stNoise(stUv*.8);
        float woodPhase=88.*stUv.y+6.*puddle+7.*dye+9.*knots;
        float grain=sin(woodPhase)*(1.-smoothstep(.546,2.41,fwidth(woodPhase)));
        diffuseColor.rgb*=.746+.391*knots+.083*grain*(1.-fine);
        roughnessFactor=clamp(.682-.211*knots+.18*pits,.376,.832);
        normal=normalize(normal+.017*grain*(1.-fine)*vec3(.3,.84,.5));
        `:carpet?`
        if(P.y<.1){
          float dist=length(P.xz);
          float bearing=atan(P.z,P.x);
          vec2 weave=vec2(dist-.238*cos(24.*bearing),sin(12.*bearing)*P.x);
          float scroll=sin(13.*dist+3.7*cos(24.*bearing)+.5*cos(38.*dist));
          float plume=smoothstep(.909,.993,scroll)*(.61+.39*sin(36.*bearing));
          float foliage=smoothstep(1.76,1.928,sin(31.*bearing+1.49*cos(5.*dist))+cos(11.*dist+.571*cos(10.*bearing)));
          vec3 thread=mix(vec3(.122,.05,.016),vec3(.246,.112,.051),puddle);
          diffuseColor.rgb=mix(diffuseColor.rgb,thread,.499*plume+.557*foliage);
          diffuseColor.rgb*=.68+.517*dye+.29*(pits-.5);
        }
        `:metal?`
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.037,.095,.072),.37*smoothstep(.52,.84,dye));
        `:''}
      `)
     s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
         vec3 k=stp;
         vec3 field=vec3(.131,.154,.168);
         field+=vec3(.629,.742,.809)*exp(-.17*length(k-vec3(-6.,4.88,0.)));
         field+=vec3(.253,.236,.182)*exp(-.22*length(k-vec3(2.,3.5,-4.)));
         field+=vec3(.058,.32,.31)*exp(-1.14*length(k-vec3(1.47,1.47,.42)));
         field+=vec3(.14,.182,.217)*exp(-.377*abs(k.y-5.3));
         vec3 studyV=k-vec3(0.,1.,0.);
         field*=1.-smoothstep(11.1,12.43,length(k.xz))*.625;
         vec3 wn=normalize((vec4(normal,0.)*viewMatrix).xyz);
         vec3 incident=vec3(-5.92,4.96,.115)-k;
         vec3 rim=vec3(2.68,3.88,-3.41)-k;
         float day=.108+.617*max(0.,dot(wn,normalize(incident)))+.22*max(0.,dot(wn,normalize(rim)));
         float gap=clamp((length(k.xz)-5.54)*.327,0.,1.);
         float westEdge=smoothstep(4.68,7.98,-k.x)*.62;
         float carving=.547+.205*stFbm(stUv*.66)+.43*stFbm(stUv*13.);
         field+=vec3(.129,.251,.243)*exp(-.587*length(k-vec3(-.617,2.05,2.637)));
         field+=vec3(.474,.421,.321)*exp(-.533*length(k-vec3(-8.31,2.65,-.04)));
         field+=vec3(.411,.435,.418)*exp(-.496*length(k-vec3(.12,3.71,8.34)));
         vec3 dyed=field*day*carving;
         vec3 sil=vec3(.743,.85,1.)*pow(max(0.,dot(wn,normalize(incident)+vec3(.0,.01,0.))),6.)*.142;
         if(k.y<.103&&k.y>-.012){
            float edge=length(k.xz-vec2(-3.34,-.28)*vec2(1.,1.));
            float desk=length((k.xz+vec2(3.34,.28))*vec2(1.02,.503));
            float pens=length(k.xz-vec2(1.47,.42));
            float stain=exp(-.736*desk*desk)*.91+.866*exp(-1.71*pens*pens);
            stain+=.795*exp(-1.422*dot(k.xz-vec2(-.617,3.164),k.xz-vec2(-.617,3.164)));
            stain+=.79*exp(-2.36*dot(k.xz-vec2(2.772,-4.124),k.xz-vec2(2.772,-4.124)));
            
            float stripe=smoothstep(.027,.466,cos(k.z*1.12+k.x*.49))*smoothstep(-4.,1.,k.x);
            dyed*=.784+.64*stripe;
            sil*=.69;
            float occlusionFactor=1.-clamp(stain,.0,.879);
            diffuseColor.rgb*=occlusionFactor;
         }
         totalEmissiveRadiance+=diffuseColor.rgb*(dyed+sil)*smoothstep(-1.,.19,k.y);
         
         ${lit?`totalEmissiveRadiance+=vec3(4.7,2.24,.76)*(.947+.059*sin(studyTime*10.+stp.x));`:window?`
          totalEmissiveRadiance+=diffuseColor.rgb*(.272+.84*stNoise(stp.xy*3.+stp.z*.81)+.362*stNoise(stp.yz*17.));
         `:bottle?`
           float gleam=pow(1.-abs(dot(normal,normalize(vViewPosition))),2.3);
           totalEmissiveRadiance+=diffuseColor.rgb*(.28+.19*stNoise(k.xy*4.+k.z)+gleam*.771);
          `:water?`
           vec2 pt=k.xz-vec2(1.47,.42);
           float t=studyTime;
           float r=length(pt),a=atan(pt.y,pt.x);
           float phase=.344*t+2.*r;
           vec2 uvp=mat2(cos(phase),-sin(phase),sin(phase),cos(phase))*pt;
           float A=stFbm(uvp*3.91+vec2(.2*t,-.18*t));
           float B=stFbm(uvp*6.6+A*3.+vec2(.083*t,.037*t));
           float tide=sin(44.*r-3.6*t+5.*A+.38*sin(a*7.+t));
           float l=pow(1.-abs(sin(B*11.36-A*2.93+t*.21+tide*.167)),3.);
           totalEmissiveRadiance+=.52*mix(vec3(.012,.144,.152),vec3(.29,1.02,1.16),A*A)+vec3(.38,.67,.72)*(l+pow(.5+.5*tide,6.)*.22)+.058*vec3(.422,.669,.701)*sin(253.*r+A*.165);
          `:''}
       `)
   }
   const mesh=new T.Mesh(geo,mat);mesh.name='Study / '+key;mesh.castShadow=!lit&&!water&&!cabinetPane;mesh.receiveShadow=true
   g.add(mesh)
 }
 return g
}
export { buildStudy }
