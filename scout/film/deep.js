// Underwater section of the loch. Coordinates below are Three.js world metres.
// The flight and the free swimmer share the same bed, scattering and waterline.
function buildDeep({T,scene,clock}){
 const root=new T.Group();root.name='Loch • submerged channel';scene.add(root);root.visible=false
 let seed=308612
 const R=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
 const {sin,cos,PI}=Math,tau=PI*2
 const axis=z=>-127.8+(266-z)*.116+.0063*Math.max(0,231-z)**2
 const bed=(x,z)=>-55.54+.016*(266-z)+.233*sin(x*.81+z*.13)+.177*cos(z*.64)+.104*cos(x*2.6-z*1.53)+Math.min(3.8,Math.max(0,Math.abs(x-axis(z))-3.5)*.19)
 const uniform={sec:clock}
 const water=`
  uniform float sec;
  float h2(vec2 a){
    vec3 p=fract(a.xyx*vec3(.1031,.1030,.0973));p+=dot(p,p.yzx+31.32);
    return fract((p.x+p.y)*p.z);
  }
  float waterNoise(vec2 p){
    vec2 s=floor(p),w=fract(p);w*=w*(3.-2.*w);
    return mix(mix(h2(s),h2(s+vec2(1.,0.)),w.x),mix(h2(s+vec2(0.,1.)),h2(s+1.),w.x),w.y);
  }
  float ripple(vec2 p){
    float t=sec*.56;
    vec2 q=p+vec2(sin(.8*p.y+t),cos(.62*p.x+t))*.82;
    float a=waterNoise(q*1.83+vec2(t*.27,t*.128));
    return a*.48+.33*waterNoise(q*4.15+vec2(-.36*t,1.3*a))+.19*waterNoise(q*9.64+vec2(.59*t,a*2.3));
  }
  vec3 scatter(vec3 d){
    float depth=max(0.,-37.-cameraPosition.y);
    float sky=smoothstep(-.64,.97,d.y);
    float light=exp(-.128*depth);
    vec2 o=(cameraPosition.xz+vec2(.22,-.24)*sec)*.133;
    float density=.74+.19*waterNoise(d.xz*3.74+o)+.11*waterNoise(d.xy*6.1-o*.43);
    vec3 base=mix(vec3(.0057,.0063,.0035),vec3(.097,.076,.032),sky);
    vec3 air=base*(.921+.667*light)*density;
    float coverage=smoothstep(.14,.94,d.y);
    if(coverage>.001){
      vec2 hit=o+(d.xz/max(d.y,.12))*(2.03+depth*.91);
      float s=ripple(hit*vec2(1.,1.61));
      air+=vec3(.275,.232,.123)*coverage*(.20+light*.74)*(.085+s*s*1.44);
    }
    return mix(air,air*vec3(.9,1.04,1.5),light*.68);
  }
  float curtain(vec3 d){
    float h=cameraPosition.y+37.;
    float w=.078*sin(sec*11.3+d.x*14.)+.076*sin(sec*7.1+d.x*7.);
    return 1.-smoothstep(-.158,.331,h+.73*d.y+w-.168);
  }
  `
 const dome=new T.Mesh(new T.SphereGeometry(75,44,24),new T.ShaderMaterial({
   depthTest:false,depthWrite:false,side:T.BackSide,transparent:true,uniforms:uniform,
   vertexShader:`varying vec3 direction;void main(){direction=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
   fragmentShader:water+`
    varying vec3 direction;
    void main(){
     vec3 d=normalize(direction),light=scatter(d);float a=curtain(d);
     light+=vec3(.047,.047,.033)*pow(4.*a*(1.-a),3.);
     gl_FragColor=vec4(light,a);
     #include <tonemapping_fragment>
     #include <colorspace_fragment>
    }`}))
 dome.name='Water column';dome.renderOrder=-100;dome.frustumCulled=false;root.add(dome)
 let P=[],C=[],I=[],Tide=[]
 function pt(x,y,z,r,g,b,m=0){
   const i=P.length/3;P.push(x,y,z);C.push(r,g,b);Tide.push(m);return i
 }
 function face(i,j,k,l){I.push(i,j,k,i,k,l)}
 function finish(name){
   const geo=new T.BufferGeometry()
   geo.setAttribute('position',new T.Float32BufferAttribute(P,3))
   geo.setAttribute('color',new T.Float32BufferAttribute(C,3))
   geo.setAttribute('flow',new T.Float32BufferAttribute(Tide,1))
   geo.setIndex(I);geo.computeVertexNormals();geo.computeBoundingSphere()
   const m=new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide,transparent:true,depthWrite:true})
   m.forceSinglePass=true
   m.onBeforeCompile=s=>{
     s.uniforms.sec=clock
     s.vertexShader=`
      attribute float flow;uniform float sec;varying vec3 wp;varying vec3 albedo;varying vec3 vn;
      void main(){
       wp=position;vn=normal;albedo=color.rgb;
       float u=.44*sec+position.x*.55+position.z*.24;
       wp.x+=flow*(.48*sin(u+position.y*.71)+.14*sin(position.y*2.2+1.38*sec));
       wp.z+=flow*.43*cos(u+position.y*.65);
       gl_Position=projectionMatrix*viewMatrix*vec4(wp,1.);
      }`
     s.fragmentShader=water+`
      varying vec3 wp;varying vec3 albedo;varying vec3 vn;
      void main(){
       vec3 view=wp-cameraPosition;float l=length(view);vec3 d=normalize(view);
       vec3 n=normalize(vn);if(dot(d,n)>0.)n=-n;
       vec2 q=wp.xz+wp.y*vec2(.46,-.71);
       float grain=waterNoise((q+wp.y*.76)*34.);
       float fleck=waterNoise(q*5.12);
       float caustic=pow(1.-min(1.,abs(ripple(q*.91)-.53)*5.1),5.);
       float lamp=.18+.77*waterNoise(q*.46+sec*.15)+.22*caustic;
       float facing=max(0.,dot(n,normalize(vec3(.36,.78,-.29))));
       float lum=(.25+1.32*facing)*(.37+.58*grain+.69*fleck)*lamp;
       vec3 rock=albedo*vec3(1.22,1.03,.64)*lum;
       rock+=vec3(.037,.032,.015)*pow(1.-abs(dot(n,d)),3.)*lamp;
       vec3 transmission=exp(-vec3(.178,.15,.187)*l);
       vec3 col=mix(scatter(d),rock,transmission);
       gl_FragColor=vec4(col,curtain(d));
       #include <tonemapping_fragment>
       #include <colorspace_fragment>
      }`
   }
   m.customProgramCacheKey=()=> 'lochDepthV4'
   const obj=new T.Mesh(geo,m);obj.name=name;obj.renderOrder=-89;root.add(obj)
   P=[];C=[];I=[];Tide=[]
 }
 for(let j=0;j<=212;j++)for(let i=0;i<=106;i++){
   let z=170+j*.565,x=-155+i*.62,y=bed(x,z)+.122*R(),c=.041+R()*.058
   const n=pt(x,y,z,c,c*.95,c*.63)
   if(i&&j)face(n-108,n-1,n,n-107)
 }
 function rock(x,y,z,w,h,b,n=9,crag=false){
   const a=R()*tau,lean=(R()-.5)*w*.67,c=.046+R()*.068
   const levels=crag?[[0,1.29],[.16,1.07],[.34,.81],[.79,.76],[.94,.58],[1,.21],[1.04,.01]]:[[0,.68],[.39,1],[.83,.73],[1,.02]]
   for(let j=0;j<levels.length;j++)for(let k=0;k<n;k++){
     const [e,r]=levels[j],th=k*tau/n+a,rad=r*(.63+R()*.51),f=c*(.4+.47*R()+e*.45)
     const i=pt(x+lean*e+cos(th)*w*rad,y+h*(e+R()*(crag?.046:.116)),z+sin(th)*b*rad,f*.72,f,f*.79)
     let next=k===n-1?1-n:1
     if(j)face(i-n,i,i+next,i+next-n)
   }
 }
 for(let i=0;i<2150;i++){
    const z=207+R()*73,x=axis(z)+(R()-.5)*36,w=.038+R()**4*.84
    rock(x,bed(x,z)-.19*w,z,w,w*(.46+R()*.56),w*(.48+R()),6)
 }
 for(let i=0;i<122;i++){
    const z=189+R()*92,x=axis(z)+(i%2?1:-1)*(7.2+R()*17),w=.55+R()*2.11
    rock(x,bed(x,z)-1.54,z,w,3.9+R()*10,w*1.16,11,true)
 }
 finish('Bed • outcrops')
 for(let i=0;i<1760;i++){
   const z=187+R()*96,s=i%2?1:-1,x=axis(z)+s*(3.12+R()**1.47*19),base=bed(x,z)-.19
   const height=(.7+R()**1.6*9.4)*(.7+.35*sin(z*.69+x*.5))
   for(let blade=0;blade<5;blade++){
     const r=R()*tau,thickness=.043+R()*.128,spread=.21+R()*.92,H=height*(.52+R()*.63)
     const c=.041+R()*.151,segments=Math.ceil(H*2.3+5)
     for(let k=0;k<=segments;k++){
       const u=k/segments
       const y=base+u*H,t=r+u*4.36+.41*sin(y*2.36),w=thickness*(.29+.71*sin(PI*u)**.51)*(1.+.28*sin(y*4.96+r))
       const g=x+.31*u*sin(y*1.3+r)+cos(r)*spread*u,f=z+sin(r)*u*spread+.26*sin(y*1.84+r)*u
       const a=c*(.36+.57*u)*(.71+R()*.35)
       for(let l=-1;l<=1;l++){
         const b=(l?.79:1.13)*a
         let n=pt(g+l*w*cos(t),y+(l?.039:0),f+l*w*sin(t),b*.76,b,b*.34,u)
         if(k&&l>-1)face(n-4,n-1,n,n-3)
       }
     }
   }
 }
 finish('Kelp • current')
 const dustP=[],dustSeed=[]
 for(let i=0;i<19500;i++){
    const z=173+R()*105
    dustP.push(axis(z)+R()*26-13,-55+R()*18,z);dustSeed.push(R())
 }
 const dust=new T.BufferGeometry()
 dust.setAttribute('position',new T.Float32BufferAttribute(dustP,3));dust.setAttribute('rnd',new T.Float32BufferAttribute(dustSeed,1))
 const motes=new T.Points(dust,new T.ShaderMaterial({
   uniforms:uniform,depthWrite:false,transparent:true,blending:T.AdditiveBlending,
   vertexShader:`
   uniform float sec;attribute float rnd;varying float amp,gas;
   void main(){
     vec3 p=position;gas=step(.94,rnd);
     p.x+=.26*sin(1.16*sec+p.y*1.12);p.y=-55.+mod(p.y+55.+sec*(.13*rnd+gas*.77),18.);
     vec4 v=viewMatrix*vec4(p,1.);float l=-v.z;
     gl_Position=projectionMatrix*v;gl_PointSize=clamp((3.7+15.*rnd+gas*26.)/l,1.,45.);
     amp=(.17+.64*rnd)*smoothstep(.31,2.5,l)*(1.-smoothstep(4.,17.,l))*(1.-smoothstep(-37.5,-36.78,cameraPosition.y));
   }`,fragmentShader:`
    varying float amp,gas;
    void main(){vec2 d=gl_PointCoord-.5;float l=length(d);
     float a=mix(.39*(1.-smoothstep(.04,.5,l)),max(0.,.32-d.y)*exp(-58.*abs(l-.37)),gas);
     gl_FragColor=vec4(.68,.56,.31,amp*a);
    }`}))
 motes.name='Suspension and microbubbles';motes.renderOrder=-74;root.add(motes)
 return {root,tick(t,camera){
    const p=camera.position
    root.visible=p.y< -35.3&&p.z>149&&p.z<312
    if(root.visible)dome.position.copy(p)
 }}
}
export { buildDeep }
