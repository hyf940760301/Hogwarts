const canvas=document.getElementById('c'),clock={value:0},gradeNode={value:'day'},$=()=>gradeNode
let index=0,hdrData,wing,meshes=[],spots
async function run(){
 const {w,h,queue,track}=await fetch('queue').then(r=>r.json())
 hdrData=await fetch('textures/wasteland_clouds_puresky_2k.hdr').then(r=>r.arrayBuffer())
 makeRenderer()
 const gl=renderer.getContext()
 console.log('GPU',gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL))
 renderer.setSize(w,h,false);camera.aspect=w/h
 const loader=new GLTFLoader()
 model=(await loader.loadAsync('assets/HBP.glb')).scene
 setupMesh()
 const optics=lensPass(renderer,w,h)
   wing=(await loader.loadAsync('assets/School.glb')).scene
   /*wing*/
   const plumes=[],vapor=new T.BufferGeometry()
   for(let x of [10.69,14.8,18.91,22.4])for(let side of [-1,1]){
     if(x===22.4&&side<0)continue
     for(let i=0;i<76;i++)plumes.push(x,1.212,-side*1.81)
   }
   vapor.setAttribute('position',new T.Float32BufferAttribute(plumes,3))
   const vaporMat=new T.ShaderMaterial({uniforms:{t:clock},transparent:true,depthWrite:false,blending:T.AdditiveBlending,vertexShader:`
     uniform float t;varying float a;
     void main(){
       float seed=float(gl_VertexID);float u=fract(t*.317+seed*.618033);
       float theta=seed*4.615;
       vec3 p=position+vec3(.045*sin(theta),u*.61,.044*cos(theta));
       p.x+=.078*u*sin(7.*u+t*1.5)+.04*sin(theta)*u+.09*u*u;
       p.z+=.037*u*sin(9.*u-t*1.7);
       vec4 v=modelViewMatrix*vec4(p,1.);
       gl_Position=projectionMatrix*v;gl_PointSize=clamp((94.+182.*u)*float(1.)/-v.z,1.,319.);
       a=.012*smoothstep(0.,.21,u)*(1.-smoothstep(.26,1.,u));
     }`,fragmentShader:`
     varying float a;void main(){float r=length(gl_PointCoord-.5);gl_FragColor=vec4(.69,.87,.78,a*(1.-smoothstep(.03,.5,r)));}`})
   wing.add(new T.Points(vapor,vaporMat))
   scene.add(wing)

 joinSchool(T,model,wing)
 const ext=makeRanges({model,wing,T})
 const position=wing.position
 spots=(await fetch('assets/wing.json').then(r=>r.json())).lights.flatMap(([p,w,c])=>{
  const s={p:scenePoint(p).add(position),w,c:new T.Color(...c)}
  return p[0]<-8?[s,{...s,p:s.p.clone().add(new T.Vector3(-18,0,0))}]:[s]
 })
 spots.push({p:scenePoint([45.4,70.04,27.56]),w:182,c:new T.Color(.51,.76,1)})
 spots.push({p:scenePoint([7,43,22.7]),w:236,c:new T.Color(.45,.68,1)})
 const motes=[]
 let r=439
 const rnd=()=>((r=(Math.imul(r,1664525)+1013904223)>>>0)/4294967296)
 for(let i=0;i<5100;i++)motes.push(rnd()*52-26,rnd()*11,9-rnd()*42)
 let moteMat=new T.ShaderMaterial({uniforms:{t:clock},transparent:true,depthWrite:false,blending:T.AdditiveBlending,
 vertexShader:`uniform float t;varying float visibleOpacity;void main(){vec3 p=position;p.y+=.18*sin(t*.91+p.x+p.y);p.x+=.44*sin(t*.53+p.z);
 vec4 v=modelViewMatrix*vec4(p,1.);gl_Position=projectionMatrix*v;float z=-v.z;gl_PointSize=clamp(16./z,1.,12.);visibleOpacity=smoothstep(.3,1.5,z)*(1.-smoothstep(5.,11.,z))*(.7+.3*sin(2.*t+p.y*14.));}`,
 fragmentShader:`varying float visibleOpacity;void main(){float a=length(gl_PointCoord-.5);gl_FragColor=vec4(.92,.75,.4,.24*visibleOpacity*(1.-smoothstep(.05,.5,a)));}`})
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(motes,3))
 let dust=new T.Points(g,moteMat);wing.add(dust)
 enhanceSurfaces({model,wing,clock,T,renderer})
 innerFinish({T,wing})
 const trove=buildHoard({T,wing,clock})
 buildBath({T,wing,clock})
 const cupboard=cabinetPair({T,wing,clock})
 const threshold=makeThreshold({T,wing,clock})
 const egg=gildedEgg({T,wing,clock})
 spots.push({p:scenePoint([-21.83,-1.7,2.52]).add(position),w:188,c:new T.Color(1,.50,.19)})
 spots.push({p:scenePoint([-22.88,-2.42,1.8]).add(position),w:39,c:new T.Color(.24,.59,.71)})
 for(let [p,w,c] of westLights())spots.push({p:scenePoint(p).add(position),w,c:new T.Color(...c)})
 dressHall({model,clock,T,fire})
 const ctx={model,scene,wing,T,renderer,clock,haze,mist,track}
 const updateHills=buildHighlands(ctx)
 buildPitch(ctx)
 const updateClock=buildClock(ctx),updateHearth=buildHearth(ctx)
 const outside=lights.map(l=>[l.position.clone(),l.color.clone(),l.intensity,l.distance])
 const lake=createLake({renderer,scene,model,camera,clock,T})
 const depthPass=buildDeep(ctx)
 const updateLive=buildLive()
 const study=buildStudy({T,model,clock})
 await installArt(T,study)
 stabilizeWindows({model,T})
 for(const o of hallLayers)o.visible=true
 if(fire)fire.visible=false
 grade()
 sun.shadow.mapSize.setScalar(5120)
 sun.target.position.set(-135,19,-98)
 sun.position.copy(sun.target.position).add(new T.Vector3(-518,194,158))
 Object.assign(sun.shadow.camera,{left:-288,right:288,top:194,bottom:-194,near:12,far:1250})
 sun.shadow.camera.updateProjectionMatrix()
 sun.shadow.bias=-.000052;sun.shadow.normalBias=.032
 renderer.shadowMap.needsUpdate=true
 const {lerp,smootherstep:sm}=T.MathUtils
 const warm=new T.Color(0xe4d3b0),dusk=new T.Color(0xe9ac7a),cold=new T.Color(0x9ebce9)
 const blueSky=new T.Color(0x92acae),nightSky=new T.Color(0x718ba7)
 let pending=Promise.resolve(),seen=-2
 for(const f of queue){
   const {i,p,at,lens,roll,room,tower,school,dial}=f,t=i/60
   clock.value=t;threshold.tick(t);cupboard.tick(t);egg.tick(t)
   camera.position.copy(scenePoint(p));camera.near=stableNear(camera,T,.069+.139*sm(p[2],74,115))
   camera.fov=T.MathUtils.radToDeg(2*Math.atan(18/(camera.aspect*lens)))
   camera.updateProjectionMatrix();camera.lookAt(scenePoint(at));camera.rotateZ(roll*Math.PI/180);camera.updateMatrixWorld(true)
   // Continuous photometric changes. No background swaps, cuts or visibility tricks.
   const evening=sm(t,87,113),night=sm(t,113,119.7),morning=1-sm(t,3,14)
   sun.color.copy(warm).lerp(dusk,evening*.83).lerp(cold,night)
   sun.intensity=(2.45-.46*morning-.41*evening-1.39*night)*(1-.945*room-.997*school-.55*dial)
   hemi.color.copy(blueSky).lerp(nightSky,night)
   hemi.intensity=(.49-.102*night)*(1-.79*room-.43*tower-.71*school-.39*dial)
   scene.backgroundIntensity=.099-.024*evening-.033*night
   scene.environmentIntensity=(.168-.036*evening-.031*night)*(1-.66*room-.44*tower-.617*school-.39*dial)
   haze.value.setRGB(.112+evening*.026-night*.104,.153-evening*.018-night*.061,.157-evening*.028+.008*night)
   mist.value=.899+.05*sm(t,8,30)+.041*night
   renderer.toneMappingExposure=1.042-.064*morning+.098*evening+.115*night-.037*room+.125*tower+.096*school+.031*dial-.165*sm(t,77.31,78.75)*(1.-sm(t,81.85,83.04))

   if(f.wing){
     for(let s of spots)s.weight=s.w/(4+s.p.distanceToSquared(camera.position))
     spots.sort((a,b)=>b.weight-a.weight)
     const cutoff=spots[lights.length].weight
     lights.forEach((l,j)=>{const s=spots[j];l.position.copy(s.p);l.color.copy(s.c)
       l.distance=s.w>450?11:8;l.intensity=.059*s.w*T.MathUtils.smoothstep(s.weight,cutoff,cutoff*1.41)
       if(s.w===291)l.intensity*=1.36+.18*Math.sin(11*t)+.11*Math.cos(t*17.6)+.069*Math.sin(t*26.2)
     })
   }else for(const [j,l] of lights.entries()){
     const [pos,c,w,d]=outside[j];l.position.copy(pos);l.color.copy(c);l.intensity=w;l.distance=d
   }
   if(t>28.5&&t<46.7){
     const amount=sm(t,28.5,32.7)*(1-sm(t,42.65,46.7))
     ;[[47.25,27.02,64.48],[49.95,20.76,67.84],[47.13,21.41,64.59],[43.45,16.61,69.4]].forEach((a,n)=>{
        const l=lights[n];l.position.copy(scenePoint(a));l.distance=7;l.color.set(n===3?0xffe7c6:0xffb065);l.intensity=amount*(n===3?9:6.8)
     })
   }
   if(t>89.7&&t<94.8){
     const amount=sm(t,89.7,90.93)*(1-sm(t,93.3,94.8))
     hemi.intensity*=1-.43*amount;scene.environmentIntensity*=1-.42*amount;sun.intensity*=1-.83*amount
     ;[[-106.9,19.55,33.75,5,0x8adaec],[-113.2,20.65,34.4,16,0xffbd76],[-108.2,16,35.2,11,0x8c96e6],[-111.25,24.15,36.2,26,0xffb366],[-115.1,19.08,37.4,58,0x999df0]].forEach(([x,y,z,w,c],j)=>{const l=lights[j];l.position.copy(scenePoint([x,y,z]));l.intensity=w*amount;l.distance=8;l.color.set(c)})
   }
   updateHills();updateClock(f);updateHearth(f)
   updateLive(f,false)
   depthPass.root.visible=false
   lake.update(f)
   depthPass.tick(t,camera)
   updateLive(f,true)
   optics(f,seen);seen=i
   const blob=await new Promise(res=>canvas.toBlob(res,'image/jpeg',.981))
   if(!blob||blob.size<1000||gl.isContextLost())throw Error('Bad frame '+i)
   await pending
   const bytes=blob
   pending=fetch('frame-'+i,{method:'POST',body:bytes}).then(a=>a.text())
   if(i%120===119){await pending;await window.shed()}
 }
 await pending;window.done=true
}
run().catch(e=>{console.error(e.stack);window.problem=String(e)})
function invalidate(){}
