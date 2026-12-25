// All positions are wing-local, in metres. The animated fire is a bounded
// participating medium, integrated through the grate from the current eye.
// Existing room lights supply the bounce on the stone and surrounding furniture.
function buildHearth({wing,scene,T,renderer,clock}){
  const root=new T.Group(),base=new T.Vector3(-6.075,5.731,-15)
  root.name='R08_Hearth / ash, split birch, convection'
  root.position.copy(base)
  const fuel=[]
  wing.traverse(o=>{
    if(!o.isMesh)return
    const id=(o.parent?.name.match(/^R\d\d/)||o.name.match(/^R\d\d/)||[])[0]
    if(id==='R08'){
      if(o.material.name==='coal')fuel.push(o)
      else o.visible=false
    }
    // R07 shares one wood primitive between the dial and the original
    // firewood. Only retain its upper triangles when adding the charred logs.
    if(id==='R07'&&o.material.name==='wood'){
      const g=o.geometry,idx=g.index?.array,p=g.attributes.position,out=[]
      for(let j=0;j<(idx?.length??p.count);j+=3){
        let a=idx?idx[j]:j
        if(p.getY(a)>7)out.push(a,idx?idx[j+1]:j+1,idx?idx[j+2]:j+2)
      }
      if(out.length){o.geometry=g.clone();o.geometry.setIndex(out)}
      else o.visible=false
    }
  })
  wing.add(root)
  let seed=3245503
  const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  const n=64,data=new Uint8Array(n*n*n*4)
  for(let j=0;j<data.length;j++)data[j]=Math.floor(256*random())
  const noise=new T.Data3DTexture(data,n,n,n)
  noise.format=T.RGBAFormat;noise.type=T.UnsignedByteType
  noise.wrapS=noise.wrapT=noise.wrapR=T.RepeatWrapping
  noise.magFilter=noise.minFilter=T.LinearFilter;noise.needsUpdate=true
  const t={value:clock?.value||0},shared={fireTime:t,flowField:{value:noise}}
  // Broken stave edges, not perfect cylinders. The grain runs along the log;
  // oxidation reaches the interior at the longitudinal and transverse splits.
  const cinder=new T.MeshStandardMaterial({color:0x261e1c,roughness:.94,side:T.DoubleSide})
  cinder.name='Clinker'
  cinder.customProgramCacheKey=()=>'clinker.2'
  cinder.onBeforeCompile=s=>{
    Object.assign(s.uniforms,shared)
    s.vertexShader='varying vec3 cinderP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ncinderP=position;')
    s.fragmentShader='varying vec3 cinderP;uniform highp sampler3D flowField;uniform float fireTime;\n'+s.fragmentShader
      .replace('#include <normal_fragment_maps>',`
        #include <normal_fragment_maps>
        vec3 uvw=cinderP*vec3(.45,.45,.095);
        vec3 scar=texture(flowField,uvw*.71).rgb;
        vec3 charR=texture(flowField,uvw*3.+scar*.027).rgb;
        vec3 fibre=texture(flowField,uvw*9.3+charR*.01).rgb;
        float seam=abs(fract(cinderP.y*28.+3.01*scar.r+.51*charR.r)-.5);
        float rip=abs(fract(cinderP.z*7.2+.61*scar.g+.19*charR.g)-.5);
        float cleft=min(rip,seam);
        float split=1.-smoothstep(.011,.081,cleft);
        float heat=smoothstep(.19,.76,scar.b*.67+charR.b*.33);
        float pulse=.82+.19*sin(fireTime*5.6+8.*scar.r)+.1*cos(fireTime*10.+cinderP.z*22.);
        float lit=pow(heat,2.)*(.065+1.45*split+.93*smoothstep(.73,.89,charR.r))*pulse;
        totalEmissiveRadiance+=vec3(2.27,.235,.012)*lit*(.21+.84*fibre.g);
        diffuseColor.rgb*=.35+fibre.r+charR.g;
        normal=normalize(normal+mat3(viewMatrix)*(.52*(fibre-.5)+.36*(charR-.5)));
      `)
  }
  for(const o of fuel)o.material=cinder
  const pos=[],idx=[]
  function log(a,b,radius){
    const v=new T.Vector3(...a),w=new T.Vector3(...b)
    const axis=w.clone().sub(v).normalize()
    const up=new T.Vector3(0,1,0).cross(axis).normalize()
    const perp=axis.clone().cross(up).normalize()
    const N=23,M=11
    let start=pos.length/3,phase=random()*6.283
    const ring=Array.from({length:N},(_,i)=>{
      const a=i*6.283185/N+phase
      const x=radius*Math.cos(a),y=radius*Math.sin(a)
      const cut=(i%6===1?.72:1)*(.86+.16*random())
      return [x*cut,Math.min(y,radius*.54)*cut]
    })
    for(let j=0;j<M;j++)for(let k=0;k<N;k++){
      let [x,y]=ring[k],s=(j+random()*.21)/(M-1),g=.9+.2*random()
      const u=v.clone().lerp(w,s).addScaledVector(up,x*g).addScaledVector(perp,y*g)
      pos.push(u.x,u.y,u.z)
      const p=start+j*N+k,q=start+j*N+(k+1)%N
      if(j<M-1)idx.push(p,q,p+N,p+N,q,q+N)
    }
    for(let k=1;k<N-1;k++){
      const end=start+(M-1)*N
      idx.push(start,start+k+1,start+k,end,end+k,end+k+1)
    }
  }
  log([-.266,.017,-.74],[-.15,.115,.78],.117)
  log([.148,.064,-.86],[.058,.035,.77],.111)
  log([.16,.082,-.68],[-.164,.234,.36],.104)
  log([-.18,.095,-.47],[.199,.184,.53],.098)
  log([.156,.087,.88],[.018,.277,.13],.087)
  log([.227,.017,-.74],[.291,.073,-.24],.052)
  log([.21,.021,.46],[.243,.033,.76],.04)
  const char=new T.BufferGeometry()
  char.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  char.setIndex(idx);char.computeVertexNormals()
  const wood=new T.Mesh(char,cinder);wood.receiveShadow=true;wood.name='Split birch';root.add(wood)
  // Place the stove lining in front of the original dark reveal. Its joints
  // remain separate and it is lit by the same animated light as the room.
  const lining=new T.InstancedMesh(new T.BoxGeometry(1,1,1),new T.MeshStandardMaterial({color:0x332723,roughness:.965}),60)
  const dummy=new T.Object3D()
  let rowCount=0
  for(let row=0;row<10;row++){
    const z0=-1.205-.242*(row%2)
    for(let j=0;j<6;j++){
      const a=Math.max(z0+j*.482,-1.204),b=Math.min(z0+(j+1)*.482,1.204)
      if(b-a<.02)continue
      dummy.position.set(-.572+.005*random(),-.082+row*.178,.5*(a+b))
      dummy.scale.set(.051+random()*.008,.168+random()*.004,b-a-.012)
      dummy.rotation.x=(random()-.5)*.013
      dummy.updateMatrix();lining.setMatrixAt(rowCount,dummy.matrix)
      lining.setColorAt(rowCount++,new T.Color().setScalar((.51+random()*.4)*(1-.65*row/10)))
    }
  }
  lining.material.onBeforeCompile=s=>{
    Object.assign(s.uniforms,shared)
    s.vertexShader='varying vec3 sootP;\n'+s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nsootP=(instanceMatrix*vec4(position,1.)).xyz;')
    s.fragmentShader='varying vec3 sootP;uniform highp sampler3D flowField;\n'+s.fragmentShader
      .replace('#include <normal_fragment_maps>',`
        #include <normal_fragment_maps>
        vec3 caked=texture(flowField,sootP*.081).rgb;
        vec3 grime=texture(flowField,sootP*.471+caked*.036).rgb;
        vec3 pores=texture(flowField,sootP*3.83+grime*.013).rgb;
        float soot=smoothstep(.13,.74,sootP.y*.47+.48*caked.r-.27*abs(sootP.z));
        diffuseColor.rgb*=(.09+.77*grime.r+.45*pores.g)*(1.-.86*soot);
        normal=normalize(normal+mat3(viewMatrix)*(.52*(pores-.5)+.5*(grime-.5)));
      `)
  }
  lining.count=rowCount;lining.receiveShadow=true;root.add(lining)
  // Physical width of the grate is 1.96 m. Flame height is modulated by
  // the changing supply from several hot pockets in the ember bed.
  const volume=new T.BoxGeometry(.756,1.68,2.226)
  volume.translate(-.033,.778,0)
  const medium=new T.ShaderMaterial({
    transparent:true,depthWrite:false,depthTest:true,premultipliedAlpha:true,
    uniforms:shared,
    vertexShader:`
      varying vec3 theEye;varying vec3 firstHit;
      void main(){
        firstHit=position;
        theEye=(inverse(modelViewMatrix)*vec4(0.,0.,0.,1.)).xyz;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
      }`,
    fragmentShader:`
      varying vec3 theEye;varying vec3 firstHit;
      uniform highp sampler3D flowField;
      uniform float fireTime;
      vec4 field(vec3 p){return texture(flowField,p*.015625)-.5;}
      void main(){
        vec3 ray=normalize(firstHit-theEye);
        vec3 farCorner=vec3(-.033,.778,0.)+sign(ray)*vec3(.378,.84,1.113);
        vec3 span=(farCorner-firstHit)/(ray+vec3(1.e-8));
        float lengthInFire=max(0.,min(span.x,min(span.y,span.z)));
        float steps=clamp(ceil(lengthInFire*55.),24.,82.);
        float ds=lengthInFire/steps;
        float jitter=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
        vec3 p=firstHit+ray*ds*(.433+.134*jitter);
        float trans=1.;
        vec3 colour=vec3(0.);
        float t=fireTime;
        for(int j=0;j<82;j++,p+=ray*ds){
          if(float(j)>=steps||trans<.018)break;
          float h=max(.0,p.y);
          vec3 drift=vec3(.13*t,-t*.97,.13*t);
          vec3 q=p*vec3(1.,.527,1.);
          vec4 sweep=field(q*3.9+drift*2.4);
          vec4 curls=field(q*9.4+drift*5.68+1.92*sweep.yzx);
          vec4 wisps=field(q*21.7+drift*12.8+1.73*curls.xyz+sweep.xyz);
          vec4 fine=field(q*48.7+drift*25.+curls.yzw*2.);
          vec2 air=p.xz+vec2(.029+.099*h,-.045*h);
          air+=(sweep.xz*.396+curls.xy*.209+wisps.zw*.093+fine.rg*.044)*(.37+.81*h);
          float lift=.165*sin(4.73*t+air.y*5.3)+.098*sin(8.27*t+air.y*12.7);
          float band=(air.y+.046*sin(air.x*8.+h*1.6)+.038*sin(air.y*18.+t*1.83+h*1.72))*.5+.5;
          float wave=abs(fract(band*7.29+.162*curls.x)-.5);
          float chimney=.895+lift+.61*sweep.w+.46*curls.z+.22*wisps.y+.09*fine.g;
          chimney*=1.-.74*abs(air.y);
          chimney+=.307*(1.-smoothstep(.015,.179,abs(air.y-.158)))+.191*(1.-smoothstep(.012,.158,abs(air.y+.33)));
          float temp=chimney-h-abs(air.x)*4.32-wave*(1.27+.46*min(1.,h)+.32*sweep.z);
          float skirt=(1.-smoothstep(.19,.349,abs(p.x+.033)))*(1.-smoothstep(.794,1.022,abs(p.z)));
          skirt*=smoothstep(-.053,.06,p.y)*(1.-smoothstep(1.36,1.603,h));
          float sheet=smoothstep(-.072,.061,temp)*(1.-smoothstep(.046,.217,temp));
          float gas=smoothstep(-.039,.24,temp);
          float shadowed=.055+.945*smoothstep(.048,.23,h+.09*sweep.w+.091*curls.x-.051*cos(p.z*12.));
          float density=(sheet*.61+gas*.49)*skirt*shadowed;
          float a=1.-exp(-density*ds*10.5);
          float hazeGas=.127*exp(-5.6*abs(air.x)-3.1*abs(air.y))*skirt;
          float smoke=ds*hazeGas*smoothstep(.52,1.1,h)*smoothstep(-.31,.27,sweep.x+curls.g*.43);
          colour+=trans*smoke*vec3(.417,.219,.096);
          trans*=1.-smoke;
          vec3 flame=mix(vec3(2.42,.076,.002),vec3(7.53,1.38,.055),smoothstep(-.105,.24,temp));
          flame+=vec3(6.28,4.52,.83)*smoothstep(.24,.71,temp);
          flame*=1.-.68*smoothstep(.17,1.14,h);
          colour+=trans*a*flame;
          trans*=1.-a;
        }
        if(trans>.9997)discard;
        gl_FragColor=vec4(colour,1.-trans);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  })
  const flame=new T.Mesh(volume,medium)
  flame.name='Fire / optical depth';flame.renderOrder=2;root.add(flame)
  const embers=new T.BufferGeometry()
  const trail=[]
  for(let j=0;j<74;j++)trail.push((random()-.5)*.54,random(),(random()-.5)*1.65)
  embers.setAttribute('position',new T.Float32BufferAttribute(trail,3))
  embers.boundingSphere=new T.Sphere(new T.Vector3(0,.83,0),1.5)
  const resolution={value:new T.Vector2()}
  const sparks=new T.Points(embers,new T.ShaderMaterial({
    uniforms:{...shared,resolution},blending:T.AdditiveBlending,transparent:true,depthWrite:false,
    vertexShader:`
      uniform vec2 resolution;uniform float fireTime;varying float heat;
      void main(){
        float i=float(gl_VertexID)*2.3817;
        float u=fract(position.y+fireTime*(.56+.17*sin(i)));
        vec3 p=vec3(position.x+.049,.147,position.z);
        p.y+=u*(1.21+.316*sin(i*4.12));
        p.x+=.07*sin(6.*u+i)-.12*u;
        p.z+=.142*u*sin(3.*u+i)+.039*cos(u*15.+i);
        vec4 v=modelViewMatrix*vec4(p,1.);
        gl_Position=projectionMatrix*v;
        gl_PointSize=clamp(resolution.y*.00362*projectionMatrix[1][1]*(1.+.26*cos(i))/-v.z,1.3,26.);
        heat=smoothstep(.02,.28,u)*(1.-smoothstep(.58,1.,u))*(.63+.34*sin(i*4.+11.*u));
      }`,
    fragmentShader:`
      varying float heat;
      void main(){
        vec2 p=(gl_PointCoord-.5)*vec2(2.8,1.16);
        float ember=exp(-14.*dot(p,p));
        gl_FragColor=vec4(9.1,2.37,.33,heat*ember);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  }))
  sparks.name='Updraft';sparks.renderOrder=3;root.add(sparks)
  function updateHearth(f){
    t.value=Number.isFinite(f?.i)?(f.i+.5)/60:clock?.value??performance.now()*.001
    renderer.getDrawingBufferSize(resolution.value)
  }
  updateHearth()
  return updateHearth
}

export { buildHearth }
