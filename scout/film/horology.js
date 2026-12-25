// C15 belfry. Local axes are east, up and south. All metres, including apertures.
// A single view-independent motion clock drives both escapement trains.
function buildClock({model,scene,T,renderer,clock,haze,mist}){
  const root=new T.Group(),PI=Math.PI,tau=2*PI,sin=Math.sin,cos=Math.cos
  root.name='C15 • Open escapement chamber'
  root.position.set(-93.1,33.77,-19.97)
  model.add(root)
  const vec=(...v)=>new T.Vector3(...v),Y=vec(0,1,0),Z=vec(0,0,1)
  const tracks=[],sheets=[]
  const dye={
    stone:[0x998268,.93,.02], ash:[0x7b6953,.87,.03], edge:[0xbfaa8b,.79,.02],
    wood:[0x462619,.69,.02], timber:[0x331d13,.78,.01], plank:[0x533523,.75,.01],
    black:[0x211d18,.51,.53],iron:[0x484037,.43,.73], silver:[0xb2ab94,.34,.7],
    bronze:[0x9b612d,.38,.78],gilt:[0xe1ac5e,.27,.79],gold:[0xffcf79,.21,.77],
    old:[0x69442c,.46,.72], enamel:[0x274249,.35,.38], light:[0xffba71,.54,0],ember:[0xffce86,.39,0]
  }
  const palette={}
  for(const [k,[hex,r,m]] of Object.entries(dye))palette[k]={
    rgb:new T.Color(hex),surface:[r,m,/^(wood|timber|plank)$/.test(k)?1:k==='light'?2:k==='ember'?3:0]
  }
  let seed=7391
  const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  const grain=new Uint8Array(256*256*4)
  for(let i=0;i<grain.length;i++)grain[i]=(rnd()*256)|0
  const relief=new T.DataTexture(grain,256,256,T.RGBAFormat,T.UnsignedByteType)
  relief.wrapS=relief.wrapT=T.RepeatWrapping;relief.generateMipmaps=true
  relief.magFilter=T.LinearFilter;relief.minFilter=T.LinearMipmapLinearFilter
  relief.needsUpdate=true
  const finish=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide})
  finish.name='C15 • Waxed oak, iron, gilt and verdigris'
  finish.customProgramCacheKey=()=> 'c15-bronze-2'
  finish.onBeforeCompile=s=>{
    s.uniforms.cGrain={value:relief};s.uniforms.cAir=haze;s.uniforms.cClock=clock;s.uniforms.cMist=mist
    s.vertexShader='attribute vec3 cSpec;varying vec3 cSurface;varying vec3 cRoom;varying vec3 cRest;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      cSurface=cSpec;cRest=position;
      cRoom=(modelMatrix*vec4(position,1.)).xyz-vec3(-93.1,33.77,-19.97);
    `)
    s.fragmentShader='uniform sampler2D cGrain;uniform vec3 cAir;uniform float cClock;uniform float cMist; varying vec3 cRoom; varying vec3 cRest; varying vec3 cSurface;\n'+s.fragmentShader
    const after=(slot,glsl)=>{const tag='#include <'+slot+'>';s.fragmentShader=s.fragmentShader.replace(tag,tag+'\n'+glsl+'\n')}
    after('metalnessmap_fragment',`
      vec2 cUV=cRest.xy+cRest.z*vec2(.514,.793);
      vec4 age=texture2D(cGrain,cUV*.0147);
      vec4 mark=texture2D(cGrain,cUV*.1264);
      vec4 grit=texture2D(cGrain,cUV*.918);
      vec4 cPatina=texture2D(cGrain,cUV*.0473);
      float mould=smoothstep(.416,.72,.29*age.r+.24*mark.b+.146*grit.g+.324*cPatina.a);
      float cWood=1.-step(.1,abs(cSurface.z-1.));
      float streak=texture2D(cGrain,cUV*vec2(.67,.0173)).a;
      diffuseColor.rgb*=.417+.617*age.b+.34*mark.r+.31*(grit.g-.5)+cWood*(.54*streak-.245);
      float cutStone=1.-smoothstep(.04,.226,cSurface.y+cWood);
      vec2 bond=vec2(max(abs(cRoom.x),abs(cRoom.z))>abs(cRoom.x)?cRoom.x:cRoom.z,cRoom.y);
      bond+=.005*(mark.xy+grit.ba-1.);
      bond.y*=2.22;
      bond.x=bond.x*.948+mod(floor(bond.y),2.)*.46;
      vec2 mortar=abs(fract(bond+.5)-.5);
      vec2 aa=clamp(fwidth(bond),vec2(.0001),vec2(.11));
      vec2 gap=1.-smoothstep(vec2(.003,.008)-aa,vec2(.016,.035)+aa,mortar);
      float seam=max(gap.x,gap.y);
      float pat=texture2D(cGrain,(floor(bond)+.5)/256.).a;
      diffuseColor.rgb*=1.-cutStone*(.136+.71*seam+.38*(pat-.5)+.366*(cPatina.b-.5));
      
      
      diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.011,.038,.033),mould*cSurface.y*.98);
      roughnessFactor=clamp(cSurface.x+.15*(grit.a-.5)+.13*mould,.185,.98);
      metalnessFactor=cSurface.y*(1.-.64*mould);
    `)
    after('normal_fragment_maps',`
      normal=normalize(normal+mat3(viewMatrix)*(grit.rgb-.5)*(.279-.186*metalnessFactor));
    `)
    after('emissivemap_fragment',`
      vec3 cL=vec3(abs(cRoom.x)-3.23,cRoom.y-.56,abs(cRoom.z)-2.21);
      float flicker=1.+.04*sin(5.9*cClock+sign(cRoom.x)*1.3)+.02*cos(13.11*cClock);
      vec3 dirToLamp=normalize(vec3(-cL.x*sign(cRoom.x),-cL.y,-cL.z*sign(cRoom.z)));
      vec3 wn=normalize(normal*mat3(viewMatrix));
      float nLamp=.11+.89*max(0.,dot(wn,dirToLamp));
      float lamp=1.36*flicker/(.31+dot(cL,cL))*nLamp;
      vec3 cEye=normalize(cameraPosition-cRoom-vec3(-93.1,33.77,-19.97));
      float halfVec=max(0.,dot(wn,normalize(cEye+dirToLamp)));
      float gleam=pow(halfVec,47.)*.424+pow(halfVec,156.)*2.4;
      totalEmissiveRadiance+=vec3(1.,.66,.24)*gleam*lamp*metalnessFactor;
      float glow=step(1.8,cSurface.z)*mix(2.43,6.,step(2.9,cSurface.z));
      float rim=max(0.,1.-length(cRoom.xy)/3.23)*smoothstep(3.,6.5,abs(cRoom.z));
      vec3 cBounce=vec3(1.,.467,.151)*lamp+vec3(.029,.027,.024)+rim*vec3(.19,.17,.14);
      totalEmissiveRadiance+=diffuseColor.rgb*cBounce+glow*vec3(1.,.46,.131)*flicker;
    `)
    s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
      vec3 wall=abs(cRoom);
      float joint=smoothstep(5.69,6.91,wall.z)*smoothstep(2.6,3.6,wall.y);
      float support=exp(-1.82*length(vec2(wall.x-3.67,wall.z-2.93)));
      float foot=smoothstep(2.2,3.61,wall.y)*max(smoothstep(5.,6.68,wall.z),smoothstep(5.,6.68,wall.x));
      float back=smoothstep(3.51,4.13,wall.z)*(1.-smoothstep(4.55,6.,wall.z))*smoothstep(2.1,3.45,wall.x);
      float jamb=smoothstep(5.76,6.61,wall.x)*smoothstep(1.41,2.29,wall.z);
      float sector=exp(-3.4*abs(length(cRoom.xy)-3.315))*smoothstep(6.05,6.48,wall.z);
      float occlusion=.336*support+.48*foot+.226*back+.19*jamb+.52*sector+.28*joint;
      outgoingLight*=mix(.82,1.,step(1.8,cSurface.z))*clamp(1.-occlusion,.135,1.);
      outgoingLight*=1.-.24*metalnessFactor*mould;
      outgoingLight=mix(cAir,outgoingLight,exp(-.00042*length(vViewPosition)*cMist));
      #include <opaque_fragment>`)
  }
  function sheet(name,pos=[0,0,0]){
    const node=new T.Mesh(new T.BufferGeometry(),finish)
    node.name=name;node.position.set(...pos);node.receiveShadow=true;node.castShadow=false
    root.add(node)
    const record={node,p:[],n:[],c:[],surface:[],ix:[]}
    sheets.push(record);return record
  }
  const frame=sheet('Clock room • stone surrounds, timber rack and work lights')
  let dest=frame
  const unitBox=new T.BoxGeometry(),unitCylinder=new T.CylinderGeometry(1,1,1,24),unitBall=new T.SphereGeometry(1,10,6)
  const axis=new T.Quaternion(),identity=new T.Quaternion(),alongZ=new T.Quaternion().setFromAxisAngle(vec(1,0,0),PI/2)
  const temp=new T.Vector3(),mat=new T.Matrix4(),normal=new T.Matrix3()
  function lay(geo,pos,dimensions,colour,rotation=identity){
    const {rgb,surface}=palette[colour]
    const {p,n,c,surface:spec,ix}=dest,offset=p.length/3
    mat.compose(vec(...pos),rotation,vec(...dimensions));normal.getNormalMatrix(mat)
    const a=geo.attributes.position,b=geo.attributes.normal
    for(let i=0;i<a.count;i++){
      temp.fromBufferAttribute(a,i).applyMatrix4(mat);p.push(temp.x,temp.y,temp.z)
      temp.fromBufferAttribute(b,i).applyNormalMatrix(normal);n.push(temp.x,temp.y,temp.z)
      c.push(rgb.r,rgb.g,rgb.b);spec.push(...surface)
    }
    if(geo.index)for(const i of geo.index.array)ix.push(offset+i)
    else for(let i=0;i<a.count;i++)ix.push(offset+i)
  }
  const box=(x,y,z,w,h,d,col,a=0)=>lay(unitBox,[x,y,z],[w,h,d],col,a?axis.setFromAxisAngle(Z,a):identity)
  const drum=(x,y,z,r,d,col)=>lay(unitCylinder,[x,y,z],[r,d,r],col,alongZ)
  const stud=(x,y,z,r,col)=>lay(unitBall,[x,y,z],[r,r,r],col)
  const ring=(x,y,z,r,d,col,steps=96)=>lay(new T.TorusGeometry(r,d,8,steps),[x,y,z],[1,1,1],col)
  function bar(a,b,w,col,round=false){
    const v=vec(...a),u=vec(...b),t=u.clone().sub(v),len=t.length()
    const center=v.lerp(u,.5).toArray()
    lay(round?unitCylinder:unitBox,center,[w,len,w],col,axis.setFromUnitVectors(Y,t.normalize()))
  }
  function trim(a,b,r,c){bar(a,b,r,c,true)}
  function cut(shape,x,y,z,d,col,bevel=.008){
    const g=new T.ExtrudeGeometry(shape,{depth:d,bevelEnabled:!!bevel,bevelSegments:1,bevelThickness:bevel,bevelSize:bevel,curveSegments:56})
    lay(g,[x,y,z-d*.5],[1,1,1],col)
    g.dispose()
  }
  function radial(a,r,z=0){return [r*sin(a),r*cos(a),z]}
  function notch(a,r,z,w,h,d,col){box(...radial(a,r,z),w,h,d,col,-a)}
  // The side cheeks stop at ±1.40 m. Sills and heads stop at ±2.10 m.
  for(let s of [-1,1]){
    for(let e of [-1,1])box(6.83*s,-.095,e*4.263,.59,7.35,5.725,'stone')
    box(6.83*s,-2.935,0,.59,1.67,2.8,'ash')
    box(6.83*s,2.84,0,.59,1.48,2.8,'stone')
    for(let j=0;j<9;j++)for(let e of [-1,1]){
      box(6.825*s,-1.862+j*.466,e*1.617,.836,.451,.422,j%3?'stone':'edge')
    }
    for(let e of [-1,1]){
      box(6.83*s,2.236*e,0,.94,.272,3.92,'edge')
      box(6.83*s,2.44*e,0,.824,.148,3.737,'ash')
      box(6.83*s,2.583*e,0,.921,.136,3.989,'stone')
      box(6.83*s,3.54*e,0,.79,.24,14.5,'edge')
    }
    for(let e of [-1,1])for(let y=0;y<15;y++){
      const zz=1.95+e*.05
      box(6.856*s,-3.473+.462*y,e*(zz+2.46),.573,.443,4.99,y%2?'stone':'ash')
    }
  }
  const wall=new T.Shape()
  wall.moveTo(-7.125,-3.77);wall.lineTo(7.125,-3.77);wall.lineTo(7.125,3.58);wall.lineTo(-7.125,3.58);wall.closePath()
  const opening=new T.Path();opening.absarc(0,0,3.075,0,tau,true);wall.holes.push(opening)
  for(const s of [-1,1]){
    cut(wall,0,0,s*6.85,.55,'stone',0)
    for(let t of [-1,1])for(let k=0;k<18;k++){
      const x=t*5.26,y=k*.391-3.44
      box(x,y,s*6.865,3.674,.371,.56,k%3?'stone':'ash')
    }
    for(const side of [-1,1]){
      const d=s*6.85+side*.305
      ring(0,0,d,3.285,.125,'edge')
      ring(0,0,d,3.091,.128,'ash')
      ring(0,0,d,2.968,.077,'bronze')
      for(let i=0;i<48;i++)notch(tau*i/48,3.204,d,.400,.213,.182,i%3?'ash':'stone')
    }
  }
  box(0,-3.651,0,14.26,.241,14.26,'timber')
  box(0,3.461,0,14.26,.239,14.26,'timber')
  for(let j=-21;j<=21;j++){
    const x=.315*j
    box(x,-3.497,0,.306,.103,13.34,j%3?'wood':'plank')
    box(x,3.323,0,.307,.078,13.34,j%4?'timber':'wood')
  }
  for(let j=-3;j<=3;j++){
    box(j*2.07,3.175,0,.293,.297,13.31,'wood')
    for(let s of [-1,1]){
      box(j*2.07,3.17,s*2.936,.356,.336,.261,'black')
      stud(j*2.07,3.006,s*2.936,.066,'bronze')
    }
  }
  for(let s of [-1,1])for(let e of [-1,1]){
    const x=s*3.67,z=e*2.93
    box(x,-.19,z,.397,6.601,.437,'timber')
    box(0,2.923,z,13.1,.331,.459,'wood')
    box(0,-3.11,z,13.1,.293,.42,'timber')
    box(s*5.91,-.107,e*5.71,.505,6.737,.528,'wood')
    bar([x,1.44,z],[s*5.2,2.946,z],.242,'wood')
    bar([x,-2.067,z],[s*5.03,-3.146,z],.226,'wood')
    for(let y of [-3.07,-1.02,.94,2.66]){
      box(x,y,z,.474,.191,.511,'iron')
      for(let dx of [-.12,.12])stud(x+dx,y,z-.253*e,.039,'bronze')
    }
    // Hand lanterns on forged brackets; local bounce in the surface shader.
    const lx=s*3.23,lz=e*2.21
    bar([x,.96,z],[lx,.96,lz],.072,'iron')
    for(let y of [.271,.85]){
      box(lx,y,lz,.374,.083,.374,'bronze')
      box(lx,y+.067,lz,.313,.026,.313,'iron')
    }
    for(let a of [-1,1])for(let b of [-1,1])box(lx+a*.141,.56,lz+b*.141,.03,.56,.03,'black')
    box(lx,.557,lz,.224,.523,.224,'light')
    stud(lx,.97,lz,.089,'gilt')
  }
  // The skeleton dials use open sectors and a very light tint over clear glazing.
  // The Roman numerals are actual strokes at the annulus, visible on both sides.
  const labels=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']
  for(let s of [-1,1]){
    const z=6.69*s
    const clear=new T.Mesh(new T.CircleGeometry(2.938,128),new T.MeshStandardMaterial({
      side:T.DoubleSide,transparent:true,depthWrite:false,opacity:.098,roughness:.29,
      metalness:.11,color:0xe9d9ac,emissive:0xbb9955,emissiveIntensity:.24
    }))
    clear.position.z=z+.171*s;clear.material.forceSinglePass=true
    clear.name='C15 • light-transmitting dial glass';root.add(clear)
    for(let [r,d,m] of [[2.926,.122,'iron'],[2.817,.037,'gilt'],[2.267,.069,'black'],[2.202,.029,'gold'],[1.984,.037,'bronze'],[.471,.072,'black'],[.381,.051,'gilt']]){
      ring(0,0,z,r,d,m,128)
    }
    for(let i=0;i<60;i++){
      const a=i*tau/60
      notch(a,2.086,z,i%5?.035:.067,i%5?.117:.218,.076,i%5?'iron':'gilt')
      if(i%5===0){
        notch(a+PI/12,2.547,z,.049,.568,.069,'iron')
        notch(a,1.214,z,.061,1.609,.095,'iron')
        notch(a,.821,z,.118,.172,.112,'gilt')
        stud(...radial(a,2.248,z-.057*s),.066,'gilt')
        stud(...radial(a+PI/12,2.847,z-.041*s),.051,'gold')
        const p=radial(a+PI/12,1.778,z)
        ring(...p,.211,.025,'bronze',32)
        for(let d of [-1,1]){
          bar(radial(a,1.198,z),radial(a+d*PI/20,1.71,z),.041,'bronze')
          bar(radial(a,1.964,z),radial(a+d*PI/20,1.822,z),.046,'bronze')
        }
      }
    }
    for(let i=0;i<12;i++){
      const text=labels[i],a=-s*i*tau/12
      function stroke(x1,y1,x2,y2,w=.048){
        const p=(x,y)=>[-s*x*cos(a)+(2.533+y)*sin(a),s*x*sin(a)+(2.533+y)*cos(a),z-.022*s]
        bar(p(x1,y1),p(x2,y2),w,'black')
      }
      for(let j=0;j<text.length;j++){
        const x=(j-(text.length-1)/2)*.213
        const h=.182
        if(text[j]==='I'){
          stroke(x,-h,x,h,.059);stroke(x-.061,h,x+.061,h,.033);stroke(x-.061,-h,x+.061,-h,.033)
        }else if(text[j]==='V'){
          stroke(x-.089,h,x,-h,.052);stroke(x+.089,h,x,-h,.038)
        }else{
          stroke(x-.089,h,x+.089,-h,.061);stroke(x+.089,h,x-.089,-h,.039)
        }
      }
    }
    drum(0,0,z,.319,.984,'bronze')
    drum(0,0,z-.479*s,.214,.188,'iron')
    stud(0,0,z-.591*s,.106,'gold')
    for(let hand=0;hand<2;hand++){
      dest=sheet(hand?'Minute pointer':'Hour pointer',[0,0,z-s*(.226+.133*hand)])
      const L=hand?2.163:1.536,w=hand?.07:.111
      box(0,L*.39,0,w,L*1.17,.091,'black')
      box(0,L*.44,-s*.051,.021,L*.967,.014,'gilt')
      box(0,L-.163,0,.232,.232,.073,'bronze',PI*.25)
      box(0,L-.163,-s*.042,.143,.143,.041,'gilt',PI*.25)
      ring(0,-.427,0,.127,.039,'bronze',32)
      const pointer=dest.node
      tracks.push(t=>{pointer.rotation.z=s*((hand?8/60:10.1333/12)*tau+tau*t/(hand?3600:43200))})
      dest=frame
    }
  }
  // Cut true spoke openings through the plate. Root and tip radii follow a common
  // circular pitch. Adjacent wheels carry opposite angular velocities and a half-tooth offset.
  function wheel(x,y,z,N,col,teethPerSec,offset,spokes){
    const R=N*.032,depth=.147,pitch=tau/N
    const shape=new T.Shape()
    for(let i=0;i<N;i++)for(const [f,d] of [[-.5,-.059],[-.321,-.059],[-.151,.049],[.151,.049],[.321,-.059]]){
      const a=pitch*(i+f)
      const px=(R+d)*cos(a),py=(R+d)*sin(a)
      if(!i&&f===-.5)shape.moveTo(px,py);else shape.lineTo(px,py)
    }
    shape.closePath()
    const inner=.225*R,outer=R-.161
    for(let k=0;k<spokes;k++){
      const start=tau*k/spokes,end=tau*(k+1)/spokes
      const hole=new T.Path()
      hole.absarc(0,0,outer,end-.063,start+.063,true)
      hole.absarc(0,0,inner,start+.172,end-.172,false)
      hole.closePath();shape.holes.push(hole)
    }
    dest=sheet('C15 • '+N+'T pierced wheel',[x,y,z])
    cut(shape,0,0,0,depth,col,.006)
    for(let sign of [-1,1]){
      ring(0,0,sign*.077,R-.119,.014,'gilt',72)
      drum(0,0,sign*.107,inner*.857,.083,'bronze')
      ring(0,0,sign*.14,inner*.783,.029,'gilt',40)
      for(let k=0;k<spokes;k++){
        const a=tau*k/spokes
        stud((R-.145)*cos(a),(R-.145)*sin(a),sign*.08,.027,'gold')
      }
    }
    const drive=dest.node
    tracks.push(t=>{drive.rotation.z=pitch*(offset+teethPerSec*t)})
    dest=frame
    drum(x,y,z,.087,.96,'iron')
    drum(x,y,z-Math.sign(z)*.445,.129,.109,'bronze')
    stud(x,y,z-Math.sign(z)*.5,.078,'gilt')
  }
  for(let side of [-1,1])for(let e of [-1,1]){
    const z=side*4.031,sp=e*side*(side<0?2.35:3.72)
    const cx=e*3.039,cy=-1.427
    // The centres sit on the pitch lines N*.032 m from a common tangent.
    wheel(cx,cy,z,40,'bronze',sp,0,8)
    wheel(cx,cy+1.92,z,20,'iron',-sp,.5,5)
    wheel(cx+e*1.664,cy+1.92,z,32,'bronze',sp,0,8)
    wheel(cx+e*1.664,cy+1.92+1.536,z,16,'iron',-sp,.5,4)
    for(let [x,y] of [[cx,cy],[cx,cy+1.92],[cx+e*1.664,cy+1.92],[cx+e*1.664,cy+3.456]]){
      const p=z+side*.39
      box(x,y,p,.521,.511,.27,'iron')
      box(x,y,p-side*.142,.391,.391,.069,'bronze',PI*.25)
      for(let dx of [-1,1])for(let dy of [-1,1])stud(x+.201*dx,y+.201*dy,p-side*.159,.037,'silver')
      bar([x,y,p],[e*5.96,y,p],.154,'wood')
    }
    for(let x of [cx,cx+e*1.664])box(x,-.139,z+side*.38,.217,6.41,.245,'timber')
    for(let j=0;j<2;j++){
      const x=e*(5.13+.519*j),z=side*2.344
      trim([x,3.071,z],[x,-.883+j*.74,z],.026,'iron')
      lay(unitCylinder,[x,-1.327+j*.74,z],[.181,1.14,.181],'bronze')
      for(let dy of [-1,1])lay(unitCylinder,[x,-1.327+j*.74+dy*.459,z],[.21,.105,.21],'gilt')
    }
  }
  // A two-second half swing, with the bob on a rigid ladder rod.
  const zBob=2.63
  drum(0,2.856,zBob,.291,.81,'iron');drum(0,2.856,zBob-.456,.178,.161,'bronze')
  dest=sheet('C15 • compensated pendulum',[0,2.856,zBob])
  for(let i=-1;i<=1;i++)box(.062*i,-2.482,0,.029,4.94,.062,i?'bronze':'iron')
  for(let i=0;i<6;i++)box(0,-.33-i*.782,0,.203,.086,.107,'gilt')
  drum(0,-4.813,0,.498,.19,'bronze')
  ring(0,-4.813,-.109,.463,.044,'gold',64)
  ring(0,-4.813,-.108,.311,.018,'gold',64)
  for(let j=0;j<24;j++){
    const a=j*tau/24
    box(.38*sin(a),-4.813+.38*cos(a),-.114,.028,.107,.033,j%3?'old':'gold',-a)
  }
  stud(0,-4.813,-.12,.174,'gilt')
  box(0,-5.408,0,.099,.239,.102,'iron')
  const pendulum=dest.node
  tracks.push(t=>{pendulum.rotation.z=.259*Math.sin(Math.sqrt(9.81/4.813)*(t-83.66)+.24)})
  for(const {node,p,n,c,surface,ix} of sheets){
    const g=node.geometry
    for(const [key,value] of [['position',p],['normal',n],['color',c],['cSpec',surface]])
      g.setAttribute(key,new T.Float32BufferAttribute(value,3))
    g.setIndex(ix);g.computeBoundingSphere()
  }
  // Absolute time keeps gears in phase across render batches.
  return function update(f){
    const t=Number.isFinite(clock.value)?clock.value:f.i/60
    for(const pose of tracks)pose(t)
  }
}

export { buildClock }
