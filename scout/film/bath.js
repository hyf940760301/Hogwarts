// Bathing hall. Local Three axes, x east, y up, z south. Batched indexed
// geometry with vertex colour so the same mesh can be exported to Blender.
function buildBath({T,clock,wing}){
 const bath=new T.Group();bath.name='Bath';wing.add(bath)
 const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),PI=Math.PI,tau=2*PI,{sin,cos,sqrt,abs}=Math
 let seed=2931
 function rand(){return (seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296}
 const cube=new T.BoxGeometry(),sph=new T.SphereGeometry(1,12,8),rod=new T.CylinderGeometry(1,1,1,9)
 const tmp=V(),up=V(0,1,0),one=new T.Quaternion(),q=new T.Quaternion(),axis=V(),M=new T.Matrix4(),N=new T.Matrix3()
 const materials={},parts={}
 const noise=`
 varying vec3 bathP;uniform float bathTime;
 float bathHash(vec3 p){p=fract(p*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
 float bathNoise(vec3 p){
  vec3 c=floor(p),v=fract(p);v=v*v*(3.-2.*v);
  vec3 i=vec3(1,0,0),j=i.yxz,k=i.yzx;
  return mix(mix(mix(bathHash(c),bathHash(c+i),v.x),mix(bathHash(c+j),bathHash(c+i+j),v.x),v.y),
             mix(mix(bathHash(c+k),bathHash(c+i+k),v.x),mix(bathHash(c+j+k),bathHash(c+i+j+k),v.x),v.y),v.z);
 }
 float bathCloud(vec3 p){return .52*bathNoise(p)+.29*bathNoise(p*2.2)+.13*bathNoise(p*5.1)+.06*bathNoise(p*11.);}
 `
 function finish(key,roughness,metalness,emission,code=''){
   const m=new T.MeshStandardMaterial({name:'Bath / '+key,vertexColors:true,roughness,metalness,side:T.DoubleSide})
   m.customProgramCacheKey=()=> 'bath/'+key
   m.onBeforeCompile=s=>{
     s.uniforms.bathTime=clock
     s.vertexShader='varying vec3 bathP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nbathP=position+vec3(51.,0.,0.);')
     s.fragmentShader=noise+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
       vec3 bp=bathP;float t=bathTime;
       float variation=bathCloud(bp*3.);
       float grain=bathNoise(bp*102.);
       float ao=1.-.31*smoothstep(6.8,7.55,abs(bp.z))-.23*smoothstep(7.23,8.,abs(bp.x));
       ao*=.68+.32*smoothstep(0.,.28,bp.y);
       ${code}
       totalEmissiveRadiance+=diffuseColor.rgb*${Number(emission).toFixed(3)}*ao;
       diffuseColor.rgb*=ao;`)
   }
   parts[key]={p:[],n:[],c:[],i:[]};materials[key]=m
 }
 finish('ashlar',.86,.02,.044,`
   diffuseColor.rgb*=.46+.85*variation+.19*grain;
   roughnessFactor+=.17*(grain-.5);`)
 finish('alabaster',.35,.02,.114,`
   float vein=abs(sin(bp.x*2.4+bp.z*.85+bp.y*5.2+8.*bathCloud(bp*.87)+.94*variation));
   diffuseColor.rgb*=(.81+.33*variation+.07*grain)*(.74+.26*smoothstep(.0,.157,vein));
   roughnessFactor+=.14*variation-.085*vein;`)
 finish('brass',.26,.81,.118,`
   diffuseColor.rgb*=.74+.26*variation+.13*grain;
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.09,.23,.169),.55*smoothstep(.65,.82,variation));
   roughnessFactor+=.13*grain-.07;`)
 finish('leaded glass',.36,.085,1.28,`
   diffuseColor.rgb*=.39+.89*variation+.095*grain+.18*bathNoise(bp*vec3(9.,.62,27.));`)
 finish('waxlight',.33,0,4.9)
 finish('linen',.94,.01,.088,`diffuseColor.rgb*=.8+.15*grain+.18*variation;`)
 finish('flow',.12,.12,.47,`
   float streak=bathNoise(vec3(bp.xz*118.,bp.y*21.+t*12.));
   diffuseColor.rgb*=.46+streak*.95+smoothstep(.66,.73,streak);`)
 function add(key,col,g,x,y,z,w,h,d,rot=one,tint=1){
   const a=parts[key],start=a.p.length/3,c=new T.Color(col).multiplyScalar(tint)
   const p=g.attributes.position,n=g.attributes.normal,I=g.index
   M.compose(V(x-51,y,z),rot,V(w,h,d));N.getNormalMatrix(M)
   for(let j=0;j<p.count;j++){
     tmp.fromBufferAttribute(p,j).applyMatrix4(M);a.p.push(tmp.x,tmp.y,tmp.z)
     tmp.fromBufferAttribute(n,j).applyMatrix3(N).normalize();a.n.push(tmp.x,tmp.y,tmp.z)
     a.c.push(c.r,c.g,c.b)
   }
   if(I)for(let j=0;j<I.count;j++)a.i.push(start+I.getX(j))
   else for(let j=0;j<p.count;j++)a.i.push(start+j)
 }
 function quad(key,col,a,b,c,d,tint=1){
   const g=parts[key],k=g.p.length/3,rgb=new T.Color(col).multiplyScalar(tint)
   const n=V().crossVectors(V().subVectors(b,a),V().subVectors(c,a)).normalize()
   for(let p of [a,b,c,d]){g.p.push(p.x-51,p.y,p.z);g.n.push(n.x,n.y,n.z);g.c.push(rgb.r,rgb.g,rgb.b)}
   g.i.push(k,k+1,k+2,k,k+2,k+3)
 }
 const ivory=0xe8e1cb,stone=0x8b8274,trim=0xbaab90,teal=0x205552,gold=0xd5a251,iron=0x291c17
 const rock='ashlar',marble='alabaster',metal='brass',glow='waxlight',glass='leaded glass'
 function box(x,y,z,w,h,d,c=stone,key=rock,tint=1){add(key,c,cube,x,y,z,w,h,d,one,tint)}
 function ball(x,y,z,w,h,d,c=gold,key=metal){add(key,c,sph,x,y,z,w,h,d)}
 function edge(a,b,r,c=trim,key=rock,depth=0){
   axis.subVectors(b,a);let len=axis.length();if(len<1e-6)return
   q.setFromUnitVectors(up,axis.normalize())
   add(key,c,depth?cube:rod,(a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2,r,len,depth||r,q)
 }
 function path(points,r,c=trim,key=rock){for(let j=1;j<points.length;j++)edge(points[j-1],points[j],r,c,key)}
 function arc(p,f,r,c,key,n=22){path(Array.from({length:n+1},(_,i)=>p(i*f/n)),r,c,key)}
 // Staggered pavers and an inlaid border around the steps.
 box(0,-.16,0,16,.29,15.2,0x38342c)
 for(let j=-9;j<9;j++)for(let i=-8;i<=8;i++){
   const x=i+(j&1)*.5,z=(j+.5)*.84
   if(abs(x)>8||abs(x)<4.5&&abs(z)<3.08)continue
   box(x*.972,-.041,z,.964,.082,.832,(j+i)%2?0x91877b:0xc0b49d,marble,.84+rand()*.23)
 }
 for(let sign of [-1,1]){
   box(0,.002,sign*4.74,11.8,.008,.158,teal,marble);box(sign*5.82,.002,0,.158,.008,9.53,teal,marble)
   for(let d of [-.077,.077]){
     box(0,.009,sign*(4.74+d),11.8,.008,.014,gold,metal)
     box(sign*(5.82+d),.009,0,.014,.008,9.53,gold,metal)
   }
 }
 // Five complete transverse ribs and a coursed vault. Warm gold fillets and
 // blue bosses follow the inner surface. The west end has a tall landing arch.
 function vault(x,a,r=0){return V(x,(4.5-r)*cos(a)+4.49,(7.47-r)*sin(a))}
 const bays=[-7.66,-2.55,2.55,7.66]
 for(let j=0;j<30;j++){
   let a=-PI/2+j*PI/30,b=a+PI/30,offset=(j%2)*.5
   for(let k=-1;k<14;k++){
     let x=Math.max(-8,(k+offset)*1.23-8),X=Math.min(8,(k+1+offset)*1.23-8)
     if(X<=x)continue
     quad(rock,0x766757,vault(x,a),vault(X,a),vault(X,b),vault(x,b),.72+rand()*.32)
   }
 }
 for(let x of bays){
   for(let [off,r,depth,c,m] of [[0,.2,.1,trim,rock],[-.18,.057,.125,stone,rock],[.18,.057,.125,stone,rock],[0,.042,.305,gold,metal]])
     arc(a=>vault(x+off,a-PI/2,depth),PI,r,c,m,44)
   for(let sign of [-1,1]){
      let z=sign*7.124
      box(x,2.25,z,.52,4.5,.50,stone)
      edge(V(x,.1,z),V(x,4.48,z),.318,0xbeb09c,marble)
      for(let d of [-.259,.259])edge(V(x+d,.2,z-sign*.23),V(x+d,4.408,z-sign*.23),.093,trim)
      for(let [h,r,dh] of [[.17,.84,.34],[.39,.72,.115],[.51,.60,.08],[4.08,.74,.15],[4.28,.82,.22],[4.46,.92,.145]])box(x,h,z,r,dh,r,trim)
   }
 }
 for(let i=0;i<3;i++){
   const x=bays[i]+.5*(bays[i+1]-bays[i])
   for(let d of [-1,1])for(let s of [-1,1]){
     arc(t=>vault(x+2.55*d*t,s*t*PI/2,.056),1,.074,0xb29b7a,rock,26)
     arc(t=>vault(x+2.55*d*t,s*t*PI/2,.131),1,.018,gold,metal,26)
   }
   ball(x,8.73,0,.3,.27,.3,gold);ball(x,8.53,0,.14,.17,.14,teal,marble)
 }
 for(let a of [0,.54,-.54]){
   edge(vault(-8,a,.03),vault(8,a,.03),.091,trim)
   edge(vault(-8,a,.119),vault(8,a,.119),.022,gold,metal)
 }
 for(let sign of [-1,1]){
   const x=sign*7.88,r=sign>0?1.3:2.36,spring=sign>0?4.14:6.53
   for(let j=0;j<18;j++)for(let i=0;i<16;i++){
     let z=-7.55+i*.95,Z=z+.95
     if(j*.5<spring+r && z<r&&Z>-r){
       if(z>=-r&&Z<=r)continue
       if(z<-r)Z=-r;else z=r
     }
     box(x,(j+.5)*.5,(z+Z)*.5,.26,.496,Z-z-.006,stone,rock,.78+rand()*.3)
   }
   for(let s of [-1,1]){
     box(x,(9-(spring+r))*.5+spring+r,s*r*.5,.28,9-(spring+r),r,stone)
     for(let j=0;j<18;j++){
       let a=j*PI/36,b=(j+1)*PI/36,X=x-sign*.147
       quad(rock,stone,V(X,spring+r*cos(a),s*r*sin(a)),V(X,spring+r*cos(b),s*r*sin(b)),V(X,spring+r,s*r*sin(b)),V(X,spring+r,s*r*sin(a)))
     }
   }
   for(let [d,w,c,k] of [[.13,.125,trim,rock],[.335,.09,0xb6a284,marble],[.232,.026,gold,metal]]){
     let X=x-sign*.18
     arc(a=>V(X,spring+(r+d)*cos(a-PI/2),(r+d)*sin(a-PI/2)),PI,w,c,k,44)
     for(let s of [-1,1])edge(V(X,.02,s*(r+d)),V(X,spring,s*(r+d)),w,c,k)
   }
 }
 // Nautical lancets, each small coloured light is an independent polygon.
 // Lead bars separate adjacent lenses. The outlines of the sailing ships,
 // compass rose, constellations and surf are all part of the geometry.
 function chart(x,s,k){
   const wall=s*7.317,bottom=1.04,top=4.19,w=1.884
   const p=(u,v,d=0)=>V(x+u,bottom+v,wall-s*d)
   const height=u=>top+.795*(sqrt(Math.max(0,4*w*w-(abs(u)+w)**2))-sqrt(3)*w)
   const outline=d=>Array.from({length:49},(_,j)=>{
     const u=-w+w*j/24;return p(u*(1+d/w),height(u)+d,d*.03+.038)
   })
   for(let [d,r,c,m] of [[0,.082,0x3a2e20,metal],[.113,.108,trim,rock],[.24,.046,gold,metal]]){
     let vv=outline(d);path(vv,r,c,m)
     for(let i of [0,48]) edge(vv[i],V(vv[i].x,bottom,vv[i].z),r,c,m)
   }
   box(x,bottom-.08,s*7.21,4.42,.16,.46,ivory,marble)
   box(x,bottom-.18,s*7.22,4.54,.074,.57,stone)
   const mid=k===1,moonX=mid?-.58:k===0?.36:-.29
   const sky=[0x274f66,0x406f8a,0x3c8c91,0x598e9a,0x589395,0x469085,0xb1a47f,0x465589]
   function pane(u,v){
     let sea=1.17+.14*sin(4*u+k)
     if(abs(u)>w-.15 || v<.14 || v>height(u)-.16)return rand()>.4?0xc08331:0x8d351e
     if(v<sea)return [0x50aca0,0x216078,0x273962,0x488286,0x428479,0x5b9ca5][Math.floor(rand()*6)]
     let distance=Math.hypot(u-moonX,v-2.91)
     if(distance<.42)return 0xf5d488
     if(distance<.54)return 0xc18b3a
     let a=Math.atan2(u-moonX,v-2.91)
     if(distance<1.5&&cos(12*a)>.43&&rand()>.32)return 0x769e9e
     return sky[Math.floor(rand()*(mid?6:8))]
   }
   let n=22,m=29
   const pts=Array.from({length:n+1},(_,i)=>Array.from({length:m+1},(_,j)=>{
      let u=w*(2*(i+(i*(n-i)?(rand()-.5)*.44:0))/n-1)
      return [u,(j+(j*(m-j)?(rand()-.5)*.42:0))*height(u)/m]
   }))
   for(let i=0;i<n;i++)for(let j=0;j<m;j++){
     let cell=[pts[i][j],pts[i+1][j],pts[i+1][j+1],pts[i][j+1]]
     let u=0,v=0
     for(let [a,b] of cell){u+=a*.25;v+=b*.25}
     quad(glass,pane(u,v),...cell.map(([a,b])=>p(u+.935*(a-u),v+.939*(b-v))),.62+rand()*.68)
   }
   for(let i=0;i<8;i++){
     arc(u=>p(u-w,.22+i*.129+.093*sin(3.8*(u+i*.25))+.062*sin(6*u+k),.024),w*2,.014,i%3?0x93c6ae:0xd2af60,glass,34)
   }
   for(let R of [.49,.585,1.335])arc(a=>p(moonX+cos(a)*R,2.91+sin(a)*R,.03),tau,.019,0xebb85d,metal,54)
   function motif(points,c,d){
     const a=points.map(([u,v])=>p(u,v,d))
     quad(glass,c,...a,.96);path([...a,a[0]],.024,iron,metal)
   }
   if(mid){
     motif([[-1.21,1.43],[1.17,1.38],[.74,.99],[-.79,1.03]],0x903e20,.07)
     edge(p(-.14,1.12,.103),p(-.14,3.45,.103),.046,iron,metal)
     edge(p(.706,1.27,.103),p(.706,2.75,.103),.037,iron,metal)
     motif([[-.13,3.34],[-.25,1.56],[-1.25,1.58],[-1.06,2.33]],0xeece92,.081)
     motif([[.0,2.99],[.547,2.23],[.55,1.6],[.02,1.54]],0xf2d7a0,.083)
     motif([[.72,2.66],[1.27,1.91],[1.26,1.49],[.72,1.59]],0xc68b49,.082)
     motif([[-.14,3.41],[.65,3.3],[.275,3.21],[-.14,3.16]],0xa43f21,.094)
   }else{
     for(let j=0;j<12;j++){
       let a=j*PI/6
       const r=(d,a)=>[moonX+d*sin(a),2.91+d*cos(a)]
       motif([r(.21,a),r(.45,a-.21),r(j%3?.94:1.105,a),r(.45,a+.21)],j%3?0xc18931:0xe3cc96,.08)
     }
   }
   for(let j of [-1,1])edge(p(j*1.432,0,.165),p(j*1.432,height(1.432),.165),.055,trim,rock)
   for(let j of [.18,1.03,1.51,3.67])edge(p(-((j>3)?1.395:w),j,.132),p(j>3?1.395:w,j,.132),.019,iron,metal)
 }
 for(let s of [-1,1]){
   box(0,3.15,s*7.536,16,6.3,.29,0x242423)
   for(let x of [-5.11,0,5.11])chart(x,s,x===0?1:x<0?0:2)
   for(let i=0;i<48;i++){
     let x=(i-23.5)*.33
     box(x,.52,s*7.32,.324,.73,.113,i%2?teal:0x224848,marble)
     box(x,.77,s*7.25,.099,.104,.072,gold,metal)
   }
   box(0,.12,s*7.228,16,.23,.338,0x434033,marble)
 }
 // Pool shell, three stepped reveals, wide white coping and brass inlay.
 for(let s of [-1,1]){
   for(let [d,y,w,h,c,k] of [[.40,.032,.38,.064,trim,marble],[.282,.098,.34,.073,ivory,marble],[.212,.203,.411,.14,0x9eaba1,marble],[.225,.267,.443,.021,gold,metal],[.221,.328,.486,.102,ivory,marble],[.335,.382,.036,.009,gold,metal],[.04,.382,.016,.01,teal,marble]]){
     box(0,y,s*(3.6+d),9.6+2*d+w,h,w,c,k)
     box(s*(4.8+d),y,0,w,h,7.2+2*d-w,c,k)
   }
   for(let j=-9;j<=9;j++){
     const x=j*.513
     box(x,.185,s*3.58,.499,.179,.09,j%2?0x295d56:0x428173,marble)
     box(x,.333,s*3.57,.015,.105,.026,0x8d805f,marble)
   }
 }
 const profile=[[.105,0],[.116,.018],[.106,.045],[.081,.052],[.078,.083],[.079,.117],[.05,.139],[.046,.241],[.081,.264],[.088,.308],[.058,.337],[.059,.438],[.103,.453],[.093,.482],[.058,.501],[.05,.576],[.037,.606]]
 const spindle=new T.LatheGeometry(profile.map(([r,h])=>new T.Vector2(r,h)),16)
 const drops=[]
 function faucet(x,z,dx,dz,j){
   let h=.38,scale=j%3===0?1.18:1
   const a=(d,y,u=0)=>V(x+d*dx-u*dz,h+y*scale,z+d*dz+u*dx)
   add(metal,gold,spindle,x,h,z,1,scale,1)
   const B=a(.03,.287),C=a(.577,.157)
   const curve=new T.CubicBezierCurve3(B,a(.466,.83),a(.55,.39),C)
   add(metal,gold,new T.TubeGeometry(curve,15,.042,9,false),0,0,0,1,1,1)
   for(let [d,y,r] of [[.577,.163,.068],[.575,.20,.056],[.573,.226,.051]]){
     edge(a(d,y),a(d,y+.02),r,gold,metal)
   }
   for(let sign of [-1,1]){
     edge(a(0,.58),a(0,.58,.168*sign),.022,gold,metal)
     let end=a(0,.58,.166*sign)
     ball(end.x,end.y,end.z,.037,.032,.037,ivory,marble)
   }
   ball(x,h+.628*scale,z,.058,.055,.058,j%3===0?teal:ivory,marble)
   if((j+1)%3!==0){
     const b=a(.61,-.215)
     const jet=new T.QuadraticBezierCurve3(C,a(.616,.075),b)
     add('flow',0xb0e0d6,new T.TubeGeometry(jet,10,.014+.011*rand(),8,false),0,0,0,1,1,1)
     drops.push(b)
     for(let k=0;k<11;k++){
       const r=.014+rand()*.04
       ball(b.x+(rand()-.5)*.35,.241+rand()*.029,b.z+(rand()-.5)*.35,r,r*.67,r,0xd2eade,'flow')
     }
   }
 }
 for(let s of [-1,1]){
   for(let i=0;i<14;i++)faucet((i-6.5)*.676,3.837*s,0,-s,i)
   for(let i=0;i<10;i++)if(i<4||i>5)faucet(5.037*s,(i-4.5)*.677,-s,0,i)
 }
 // Raised steps into the water at both ends. Low whirlpool and multiple
 // interfering point waves are procedural; camera movement drives reflection.
 const pool=new T.MeshStandardMaterial({name:'Bath / mineral water',color:0x377d78,roughness:.136,metalness:.27,side:T.DoubleSide})
 pool.customProgramCacheKey=()=> 'bathRipple'
 pool.onBeforeCompile=s=>{
   s.uniforms.bathTime=clock
   s.vertexShader='varying vec3 bathP;uniform float bathTime;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      bathP=position+vec3(51.,0.,0.);
      transformed.y+=.0065*sin(5.2*bathP.x+2.06*bathP.z+bathTime*1.15)
                   +.0048*sin(7.7*bathP.z+1.95*bathP.x-bathTime*1.21);`)
   s.fragmentShader=noise+`
     float bathRing(vec2 p,vec2 centre,float t){
        float r=length(p-centre);
        return sin(65.*r-9.*t)*exp(-3.73*r);
     }
     vec2 nozzle(vec2 p){
       vec2 k=clamp(floor(p/.676),vec2(-7.,-5.),vec2(6.,4.));
       return vec2((k.x+.5)*.676,(k.y+.5)*.677);
     }
     float ripple(vec2 p,float t){
       vec2 a=nozzle(p);
       float d=bathRing(p,vec2(a.x,sign(p.y)*3.227),t);
       float e=bathRing(p,vec2(sign(p.x)*4.427,a.y),t);
       return (.18*d+.14*e+.21*sin(p.x*4.+p.y*8.+t*1.94)+.145*cos(9.7*p.x-p.y*4.-t*2.1)
         +.28*bathNoise(vec3(p*13.,t))+.19*bathNoise(vec3(p*21.,t*1.31)));
     }
     `+s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
      vec2 uvPool=bathP.xz;
      float t=bathTime;
      float dh=ripple(uvPool,t);
      vec2 slope=vec2(ripple(uvPool+vec2(.011,0.),t)-dh,ripple(uvPool+vec2(0.,.011),t)-dh);
      vec3 nWorld=normalize(vec3(-slope.x*.9,1.,-slope.y*.9));
      normal=mat3(viewMatrix)*nWorld;
      vec3 eye=normalize(transpose(mat3(viewMatrix))*vViewPosition);
      vec3 ray=reflect(-eye,nWorld);
      float fresnel=.048+.92*pow(1.-max(0.,dot(nWorld,eye)),4.);
      float a=abs(uvPool.x),b=abs(uvPool.y);
      float depth=min(4.81-a,3.61-b);
      vec2 centre=nozzle(uvPool);
      float radius=min(length(vec2(uvPool.x-centre.x,b-3.227)),length(vec2(uvPool.y-centre.y,a-4.427)));
      float foam=(1.-smoothstep(.02,.21,radius+.05*dh))*smoothstep(.21,.64,bathNoise(vec3(uvPool*41.,t*3.)));
      vec2 tiles=(uvPool+slope*.41+ray.xz*.17)*4.7;
      float grout=1.-smoothstep(.445,.492,max(abs(fract(tiles.x)-.5),abs(fract(tiles.y)-.5)));
      float slow=bathCloud(vec3(uvPool*1.6+dh*.65,t*.27));
      float caustic=pow(max(0.,1.-abs(slow-.5)*8.),3.);
      vec3 bed=mix(vec3(.008,.078,.079),vec3(.068,.242,.18),slow+.27*dh);
      bed*=.8+.20*grout;
      bed+=vec3(.068,.116,.111)*caustic;
      bed*=.43+.57*smoothstep(0.,.48,depth);
      float distSide=(7.33-sign(ray.z)*uvPool.y)/max(.001,abs(ray.z));
      vec3 mural=vec3(uvPool.x,.24,uvPool.y)+ray*distSide;
      float localX=mod(mural.x+2.555,5.11)-2.555;
      float aperture=(1.-smoothstep(1.77,1.93,abs(localX)))*smoothstep(.97,1.23,mural.y)
                    *(1.-smoothstep(5.87,6.13,mural.y+abs(localX)*1.10))*step(abs(mural.x),7.4);
      vec3 glassColor=mix(vec3(.067,.328,.39),vec3(.83,.46,.12),smoothstep(.53,.79,bathNoise(mural*1.3)));
      vec3 reflected=mix(vec3(.094,.067,.032),glassColor*1.96,aperture);
      float distEnd=(7.63-sign(ray.x)*uvPool.x)/max(.001,abs(ray.x));
      vec3 door=vec3(uvPool.x,.24,uvPool.y)+ray*distEnd;
      reflected+=vec3(.46,.303,.109)*(1.-smoothstep(1.71,2.41,abs(door.z)))*(1.-smoothstep(4.6,7.25,door.y));
      diffuseColor.rgb=mix(bed,reflected,fresnel)*.76+vec3(.38,.49,.54)*foam;`)
     .replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
       totalEmissiveRadiance+=diffuseColor.rgb*.85+vec3(.14,.26,.22)*foam;`)
 }
 const grid=new T.PlaneGeometry(9.61,7.21,126,91)
 grid.rotateX(-PI*.5);grid.translate(-51,.24,0)
 const surface=new T.Mesh(grid,pool);surface.name='Bath / plunge';surface.receiveShadow=true;bath.add(surface)
 for(let sign of [-1,1]){
   for(let j=0;j<3;j++){
     box(sign*(5.54-j*.154),.045+j*.075,0,.205,.087,1.26,ivory,marble)
     box(sign*(5.624-j*.154),.083+j*.075,0,.015,.015,1.271,gold,metal)
   }
   for(let side of [-1,1]){
     const a=sign*5.96,z=side*4.92
     // Wall side benches, folded towels and woven rolls.
     const linen='linen'
     for(let x of [3.93]){
       const sideX=x*side
       box(sideX,.474,sign*6.21,2.85,.12,.646,0x573827)
       for(let d of [-1,1])for(let k of [-1,1])edge(V(sideX+1.18*d,.013,sign*6.21+k*.226),V(sideX+1.18*d,.435,sign*6.21+k*.226),.052,0x69462e)
       for(let k=0;k<3;k++){
         let y=.598+k*.106
         let x0=sideX+rand()*.054-.52
         box(x0,y,6.2*sign,.572,.102,.411,ivory,linen)
         edge(V(x0-.291,y,sign*6.41),V(x0+.291,y,sign*6.41),.05,ivory,linen)
         for(let j of [-1,1])box(x0+.218*j,y,6.2*sign,.015,.104,.419,teal,linen)
       }
       for(let k=0;k<3;k++){
         let start=V(sideX+.445+(k%2)*.236,.628,sign*5.96)
         if(k===2)start.add(V(.118,.19,0))
         edge(start,start.clone().add(V(0,0,sign*.48)),.122,k===2?teal:ivory,linen)
         for(let v of [.07,.28]){
           let a=start.clone().add(V(0,0,sign*v))
           edge(a,a.clone().add(V(0,0,sign*.019)),.124,k===2?gold:teal,linen)
         }
       }
     }
     // Four standing cressets. Fluted bowls with individual candles.
     edge(V(a,0,z),V(a,2.04,z),.055,gold,metal)
     for(let [y,h,r] of [[.085,.14,.232],[.238,.17,.124],[.38,.123,.089],[.84,.091,.104],[1.42,.14,.096],[1.81,.078,.161],[1.95,.071,.307],[2.04,.048,.347]]){
       edge(V(a,y-h/2,z),V(a,y+h/2,z),r,gold,metal)
     }
     for(let i=0;i<7;i++){
       let x=a+.249*cos(i*tau/7),w=z+.249*sin(i*tau/7),h=2.23+rand()*.16
       edge(V(x,2.06,w),V(x,h,w),.035,0xf4dca5,marble)
       ball(x,h+.049,w,.025,.057,.025,0xffcc78,glow)
     }
     // Brass chains suspend a domed pendant above each corner of the bath.
     const px=3.69*sign,pz=4.446*side
     edge(V(px,4.41,pz),V(px,8.32,pz),.026,gold,metal)
     for(let y of [4.24,4.47,4.87]){
       edge(V(px,y-.055,pz),V(px,y+.024,pz),y===4.87?.109:.29,gold,metal)
     }
     ball(px,4.266,pz,.222,.325,.222,0xffc279,glow)
     for(let k=0;k<8;k++){
       let x=px+.244*cos(k*PI/4),z=pz+.244*sin(k*PI/4)
       edge(V(x,4.045,z),V(x,4.456,z),.021,gold,metal)
       edge(V(x,4.456,z),V(px,4.726,pz),.016,gold,metal)
     }
   }
 }
 for(let [key,g] of Object.entries(parts)){
   const geometry=new T.BufferGeometry()
   for(let [k,a] of [['position',g.p],['normal',g.n],['color',g.c]])geometry.setAttribute(k,new T.Float32BufferAttribute(a,3))
   geometry.setIndex(g.i)
   const mesh=new T.Mesh(geometry,materials[key]);mesh.name='Bath / '+key
   mesh.receiveShadow=true;mesh.castShadow=key!==glow&&key!==glass&&key!=='flow'
   bath.add(mesh)
 }
 return bath
}
export { buildBath }
