// Loch. The original waterline remains at its surveyed elevation, and the
// adaptive mesh is sampled in world metres, independent of the camera track.
function createLake({renderer,scene,model,camera,clock,T}){
  const water=[],mats=new Set()
  model.updateMatrixWorld(true)
  model.traverse(o=>{
    if(o.isMesh && o.material.name==='lake'){
      water.push(o);mats.add(o.material)
    }
  })
  if(!water.length)return {update(){}}
  for(const m of mats){m.side=T.FrontSide;m.needsUpdate=true}
  const skyLight=scene.children.find(o=>o.isDirectionalLight)
  const mirror=new T.PerspectiveCamera(), up=new T.Vector3(0,1,0)
  const eye=new T.Vector3(), aim=new T.Vector3(), camUp=new T.Vector3()
  const plane=new T.Plane(),clip4=new T.Vector4(),farCorner=new T.Vector4()
  const surface=new T.Vector3().fromBufferAttribute(water[0].geometry.attributes.position,0)
  water[0].localToWorld(surface)
  // A single fan of concentric rings. Fine under the lens and increasingly
  // coarse toward the horizon. Long-range waves continue as filtered normals.
  function rings(){
    const slices=464,rows=242,geo=new T.BufferGeometry()
    const pos=[0,surface.y,0],n=[0,1,0],index=[]
    for(let j=0;j<rows;j++){
      const r=j===rows-1?8200:j>=rows-4?135*Math.pow(2.9,j-(rows-5)):1.97*Math.expm1((j+1)*.01761)
      const first=1+j*slices
      for(let k=0;k<slices;++k){
        const th=Math.PI*2*k/slices
        pos.push(r*Math.cos(th),surface.y,r*Math.sin(th));n.push(0,1,0)
        const a=first+k,b=first+(k+1)%slices
        if(!j)index.push(0,b,a)
        else index.push(a-slices,b,a,a-slices,b-slices,b)
      }
    }
    geo.setAttribute('position',new T.Float32BufferAttribute(pos,3))
    geo.setAttribute('normal',new T.Float32BufferAttribute(n,3))
    geo.setIndex(index)
    geo.computeBoundingSphere()
    return geo
  }
  for(const o of water){
    o.geometry=rings().applyMatrix4(new T.Matrix4().copy(o.matrixWorld).invert())
    o.frustumCulled=false;o.castShadow=false
  }
  // Water-level contour of actual triangles, including the bridge piers,
  // scree and boathouse. Store the distance to the contour in metres. This
  // gives both leeward wind attenuation and a thin moving film on the rocks.
  function bathymetry(){
    const N=2048,scale=2,half=N/2,limit=12*scale
    const d=new Uint8Array(N*N);d.fill(255)
    const v=[new T.Vector3(),new T.Vector3(),new T.Vector3()]
    function segment(x,z,u,w){
      const dx=u-x,dz=w-z,inv=1/Math.max(.000001,dx*dx+dz*dz)
      const i0=Math.max(0,Math.floor(Math.min(x,u)-limit)),i1=Math.min(N-1,Math.ceil(Math.max(x,u)+limit))
      const j0=Math.max(0,Math.floor(Math.min(z,w)-limit)),j1=Math.min(N-1,Math.ceil(Math.max(z,w)+limit))
      for(let j=j0;j<=j1;++j)for(let i=i0;i<=i1;++i){
        const f=Math.min(1,Math.max(0,((i-x)*dx+(j-z)*dz)*inv))
        const a=i-x-f*dx,b=j-z-f*dz,dist=a*a+b*b
        if(dist<limit*limit)d[j*N+i]=Math.min(d[j*N+i],Math.round(255*Math.sqrt(dist)/limit))
      }
    }
    model.traverse(o=>{
      if(!o.isMesh||o.isInstancedMesh||!o.visible||!/^([TC]\d\d)/.test(o.parent.name+o.name)&&!/^([TC]\d\d)/.test(o.name))return
      if(/^T0[13]/.test(o.parent.name)||/^T0[13]/.test(o.name))return
      const g=o.geometry,p=g.attributes.position,idx=g.index?.array
      if(!g.boundingBox)g.computeBoundingBox()
      const b=g.boundingBox.clone().applyMatrix4(o.matrixWorld)
      if(b.min.y>surface.y||b.max.y<surface.y)return
      const size=idx?idx.length:p.count
      for(let i=0;i<size;i+=3){
        for(let j=0;j<3;j++)v[j].fromBufferAttribute(p,idx?idx[i+j]:i+j).applyMatrix4(o.matrixWorld)
        let x,z
        for(let j=0;j<3;j++){
          const a=v[j],b=v[(j+1)%3]
          if((a.y>surface.y)===(b.y>surface.y))continue
          const f=(surface.y-a.y)/(b.y-a.y)
          const u=(a.x+(b.x-a.x)*f)*scale+half-.5,w=(a.z+(b.z-a.z)*f)*scale+half-.5
          if(x!==undefined)segment(x,z,u,w)
          x=u;z=w
        }
      }
    })
    const t=new T.DataTexture(d,N,N,T.RedFormat)
    t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true
    t.needsUpdate=true
    return t
  }
  // Two independent directional spectra. Integer frequencies tile without
  // a border seam. Each pair of channels stores the two partial derivatives
  // of a scalar surface. Their mips suppress unresolved glitter on the flyby.
  function capillaries(){
    let seed=783463
    const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
    const N=256,p=new Float32Array(N*N*4),out=new Uint8Array(p.length)
    for(let j=0;j<2;j++)for(let k=0;k<79;k++){
      const angle=(random()+random()+random()-1.5)*1.16+(j?.43:-.29)
      const f=3.31*Math.pow(20,random()),x=Math.round(f*Math.sin(angle)),z=Math.round(f*Math.cos(angle))
      const start=random()*6.283185,weight=(.47+random()*.93)/f
      const table=new Float32Array(N)
      for(let t=0;t<N;t++)table[t]=weight*Math.cos(start+t*2*Math.PI/N)
      for(let a=0;a<N;a++)for(let b=0;b<N;b++){
        const s=table[(a*z+b*x)&(N-1)],i=4*(a*N+b)+j*2
        p[i]+=x*s;p[i+1]+=z*s
      }
    }
    for(let i=0;i<p.length;i++)out[i]=Math.max(0,Math.min(255,Math.round(127.5+p[i]*6.8)))
    const t=new T.DataTexture(out,N,N,T.RGBAFormat)
    t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.generateMipmaps=true
    t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;t.needsUpdate=true
    return t
  }
  const uniforms={
    lakeColor:{value:null},lakeDepth:{value:null},lakeOn:{value:0},
    lakeVP:{value:new T.Matrix4()},lakeInv:{value:new T.Matrix4()},
    lakeClock:clock,lakeToSun:{value:new T.Vector3(-.896,.332,.282)},
    lakeWarmth:{value:new T.Color(1,.73,.42)},lakeLevel:{value:surface.y},
    lakeShore:{value:bathymetry()},lakeChop:{value:capillaries()}
  }
  // Gravity-wave phase speeds from omega^2 = g k. Keep phase in world
  // coordinates even as the tessellation follows the camera across the lake.
  const waves=`
    uniform float lakeClock;
    uniform sampler2D lakeShore;
    vec3 lakeWaves(vec2 p,float d){
      vec4 kx=vec4(.183,-.312,.142,-.691);
      vec4 kz=vec4(.281,.496,.854,1.418);
      vec4 phi=p.x*kx+p.y*kz-lakeClock*vec4(1.814,2.398,2.914,3.934)+vec4(.72,3.91,1.84,4.56);
      vec4 A=vec4(.037,.024,.013,.0057)*(1.-smoothstep(vec4(110.,84.,57.,37.),vec4(380.,265.,175.,115.),vec4(d)));
      vec4 deriv=A*cos(phi);
      return vec3(dot(A,sin(phi)),dot(deriv,kx),dot(deriv,kz));
    }
  `
  const header=waves+`
    uniform sampler2D lakeColor, lakeDepth, lakeChop;
    float hsh(vec3 a);
    float grain(vec3 a);
    uniform mat4 lakeVP, lakeInv;
    uniform float lakeLevel, lakeOn;
    uniform vec3 lakeToSun, lakeWarmth;
    vec3 lakeSurface(vec3 base,vec3 location){
      vec3 toEye=cameraPosition-location;
      float distanceToEye=max(length(toEye),.01);
      toEye/=distanceToEye;
      vec2 p=location.xz;
      vec2 dp=fwidth(p);
      float footprint=max(dp.x,dp.y);
      float small=1.-smoothstep(.029,.52,footprint);
      float time=lakeClock;
      float bank=texture2D(lakeShore,p/1024.+.5).x*12.;
      float fetchFactor=.46+.54*smoothstep(.15,9.,bank);
      vec3 seas=lakeWaves(p,distanceToEye);
      vec2 swell=-seas.yz*(1.-smoothstep(.78,4.8,footprint));
      vec2 drift=vec2(sin(dot(p,vec2(.227,.191))-.54*time),cos(dot(p,vec2(-.109,.337))-.73*time));
      vec2 wind=p+drift*.195;
      vec2 chop=(texture2D(lakeChop,(wind-vec2(-.286,1.26)*time)/11.7).xy-.5)*.041;
      chop+=(texture2D(lakeChop,(wind-vec2(.243,.647)*time)/6.87).zw-.5)*.036;
      vec2 fine=(texture2D(lakeChop,(p+.049*drift-vec2(-.151,.346)*time)/1.81).xy-.5)*.021;
      fine+=(texture2D(lakeChop,(p-.033*drift-vec2(.084,.231)*time)/.791).zw-.5)*.014;
      float catspaw=grain(vec3(p.x*.103,.11*time,p.y*.037-.069*time));
      float gust=.57+1.12*smoothstep(.13,.84,catspaw);
      // Refraction changes across smooth wind shadows, capillary waves and longer fetch.
      float band=grain(vec3(p.x*.033-.078*time,p.y*.009+.087*p.x*.014,.031*time));
      float strip=smoothstep(.21,.82,band+.12*(catspaw-.5));
      vec2 cap=texture2D(lakeChop,(p*vec2(1.16,2.84)+drift*.194-vec2(.211,.446)*time)/3.6).xw-.5;
      vec2 slope=fetchFactor*(swell*(.86+.34*strip)+(chop+fine*small+cap*.018*small)*gust*(.51+1.1*strip));
      // One-off expanding rings occasionally cut through the cross swell.
      vec2 cell=floor(p/9.);
      float seed=hsh(vec3(cell,13.1));
      vec2 center=9.*(cell+.33+.34*vec2(seed,fract(seed*7.33)));
      float age=fract(time*.101+seed)*9.901;
      float radius=length(p-center);
      float front=radius-age*.81;
      float packet=smoothstep(-.61,-.18,front)*(1.-smoothstep(-.18,.12,front));
      slope+=(p-center)/max(.11,radius)*.024*packet*sin(front*39.)*small*(1.-smoothstep(.29,2.4,age));
      vec3 ripple=normalize(vec3(slope.x,1.,slope.y));
      // Project through the virtual point on the opposite side of the mean
      // plane. Near masonry the displacement vanishes with optical path.
      vec3 virtualPoint=vec3(location.x,2.*lakeLevel-location.y,location.z);
      vec4 hit=lakeVP*vec4(virtualPoint,1.);
      vec2 uv=hit.xy/max(hit.w,.001)*.5+.5;
      float z=texture2D(lakeDepth,uv).x;
      vec4 projected=lakeInv*vec4(2.*uv-1.,2.*z-1.,1.);
      float segment=length(projected.xyz-virtualPoint*projected.w)/max(abs(projected.w),1.e-6);
      float reach=z>=.999995?1.:segment/(segment+distanceToEye);
      vec3 r=reflect(-toEye,ripple);
      vec3 delta=r-vec3(-toEye.x,toEye.y,-toEye.z);
      vec4 displaced=hit+lakeVP*vec4(delta*(.77*reach*distanceToEye),0.);
      vec2 sampleUV=displaced.xy/max(displaced.w,.001)*.5+.5;
      vec2 border=min(sampleUV,1.-sampleUV);
      float mask=smoothstep(.001,.035,min(border.x,border.y));
      float facing=clamp(dot(toEye,ripple),.0,1.);
      float fresnel=.067+.858*pow(1.-facing,4.24);
      float lod=.14+reach*(.43+.21*small+.52*gust+.23*strip);
      vec3 reflection=textureLod(lakeColor,clamp(sampleUV,.001,.999),lod).rgb*vec3(.803,.924,.975);
      vec2 axis=vec2(.000215,.00087)*reach*(.6+.97*strip);
      vec3 blurRays=.5*(textureLod(lakeColor,clamp(sampleUV+axis,.001,.999),lod+.24).rgb+
                           textureLod(lakeColor,clamp(sampleUV-axis,.001,.999),lod+.24).rgb);
      reflection=mix(reflection,blurRays*vec3(.72,.864,.93),.33*strip);
      float sunAngle=max(dot(r,lakeToSun),0.);
      float sparkle=pow(sunAngle,410.)*.203+pow(sunAngle,2100.)*1.06;
      float crest=smoothstep(.014,.031,abs(slope.y));
      float sky=smoothstep(.116,.46,dot(reflection,vec3(.213,.715,.072)));
      reflection+=lakeWarmth*(sparkle+.052*crest*sky*small);
      float surf=1.-smoothstep(.00,.043,abs(toEye.y));
      float deepen=smoothstep(.17,10.78,bank+.46*(catspaw-.5));
      vec3 deep=mix(vec3(.048,.079,.075),vec3(.011,.028,.030),deepen);
      vec3 below=mix(base,deep,.43)*(.86+.17*gust)*(.86+.25*band);
      vec3 col=mix(below,reflection,fresnel*mask);
      col*=1.+(.081-.141*surf)*(.97-gust)+(.033*crest-.006)*small;
      col=mix(col,min(col,vec3(.52,.49,.43)),surf);
      col=mix(col,mix(min(base,vec3(.33,.35,.365)),vec3(.156,.204,.216),.13),smoothstep(32.,245.,distanceToEye)*surf*.934);
      float wake=grain(vec3(1.1*p.x,.21*time,1.19*p.y));
      float littoral=1.-smoothstep(.12,3.7,bank);
      float lip=1.-smoothstep(.11,.93,bank+.1*sin(time*2.3+drift.y)+.34*(wake-.5));
      col*=1.-.27*lip;
      col+=vec3(.005,.0125,.0118)*littoral*(.22+.78*wake)*(1.-surf);
      col+=vec3(.046,.053,.046)*lip*smoothstep(.48,.8,wake)*(1.-surf);
      float swash=bank-.66-.22*sin(time*1.52+dot(p,vec2(.317,.245)))+.97*(wake-.5);
      float lace=(1.-smoothstep(.019,.29,abs(swash)))*smoothstep(.36,.81,wake)*(1.-smoothstep(.29,2.,footprint));
      col+=vec3(.125,.134,.124)*lace*(1.-surf);
      // View-dependent blue-green upwelling and distant wind lanes visible from above.
      float aerial=smoothstep(.27,.84,facing)*smoothstep(28.,115.,distanceToEye);
      float stipple=grain(vec3(p.x*.048-.07*time,.02*time,p.y*.113));
      float streaks=grain(vec3(.024*p.x+.016*p.y,.042*time,.061*p.y+.023*p.x));
      col=col*(1.+aerial*(.42*(streaks-.5)+.16*(stipple-.5)+.17*(band-.5)))+
          aerial*vec3(.005,.013,.012)*smoothstep(.33,.8,band*.5+.5*streaks);
      return col;
    }
  `
  for(const m of mats){
    const previous=m.onBeforeCompile
    const key=m.customProgramCacheKey()
    m.customProgramCacheKey=()=>key+'|loch-displaced-v3'
    m.onBeforeCompile=function(shader,r){
      previous.call(this,shader,r)
      Object.assign(shader.uniforms,uniforms)
      shader.vertexShader=waves+shader.vertexShader.replace('#include <begin_vertex>',`
        #include <begin_vertex>
        vec2 pLake=(modelMatrix*vec4(transformed,1.)).xz+cameraPosition.xz;
        float dLake=length(vec3(pLake.x,(modelMatrix*vec4(transformed,1.)).y,pLake.y)-cameraPosition);
        float bank=textureLod(lakeShore,pLake/1024.+.5,0.).x*12.;
        float crest=lakeWaves(pLake,dLake).x*(.46+.54*smoothstep(.15,9.,bank))*(1.-smoothstep(47.,113.,dLake));
        transformed+=inverse(mat3(modelMatrix))*vec3(cameraPosition.x,crest,cameraPosition.z);
      `)
      shader.fragmentShader=header+shader.fragmentShader.replace('#include <opaque_fragment>',`
        if(lakeOn>.0001){
          outgoingLight=mix(outgoingLight,lakeSurface(outgoingLight,vLand),lakeOn);
        }
        #include <opaque_fragment>`)
    }
    m.needsUpdate=true
  }
  let target,checked=false,unavailable=false
  const size=new T.Vector2()
  function allocate(){
    renderer.getDrawingBufferSize(size)
    const w=Math.max(128,Math.min(2048,Math.round(size.x*.55)))
    const h=Math.max(64,Math.round(w*size.y/size.x))
    target=new T.WebGLRenderTarget(w,h,{
      depthTexture:new T.DepthTexture(w,h,T.UnsignedIntType),
      type:renderer.extensions.has('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,
      minFilter:T.LinearMipmapLinearFilter,magFilter:T.LinearFilter,
      generateMipmaps:true,samples:0
    })
    target.texture.colorSpace=T.LinearSRGBColorSpace
    target.texture.generateMipmaps=true
    target.depthTexture.magFilter=target.depthTexture.minFilter=T.NearestFilter
    target.texture.name='Loch | linear reflection'
    uniforms.lakeColor.value=target.texture
    uniforms.lakeDepth.value=target.depthTexture
  }
  function update(f){
    uniforms.lakeOn.value=0
    if(unavailable||!model.visible||!water.some(o=>o.visible))return
    camera.updateMatrixWorld(true)
    eye.setFromMatrixPosition(camera.matrixWorld)
    if(eye.y<=surface.y+.10)return
    // A spatial gate, keyed to the actual flight, not a particular edit.
    // Skip the costly reflection on the inland moor or in enclosed rooms.
    const ss=T.MathUtils.smootherstep
    const open=1-ss(Math.max(Number(f.room)||0,Number(f.wing)||0),.04,.94)
    const coast=ss(eye.z,-179,-83)
    const horizon=Math.max(ss(eye.z,32,77),ss(eye.y,34,74),ss(Math.abs(eye.x),45,78))
    const strength=open*coast*horizon
    if(strength<.00001)return
    mirror.position.copy(eye)
    mirror.position.y=2*surface.y-eye.y
    aim.set(0,0,-1).transformDirection(camera.matrixWorld).reflect(up).add(mirror.position)
    camUp.set(0,1,0).transformDirection(camera.matrixWorld).reflect(up).negate()
    mirror.up.copy(camUp)
    mirror.lookAt(aim)
    mirror.near=camera.near;mirror.far=camera.far
    mirror.layers.mask=camera.layers.mask
    mirror.updateMatrixWorld(true)
    const proj=mirror.projectionMatrix.copy(camera.projectionMatrix)
    // Overscan retains room for ripple offsets at all four frame edges.
    const e=proj.elements
    e[0]/=1.17;e[5]/=1.28
    plane.setFromNormalAndCoplanarPoint(up,surface).applyMatrix4(mirror.matrixWorldInverse)
    clip4.set(plane.normal.x,plane.normal.y,plane.normal.z,plane.constant+.006)
    farCorner.set(Math.sign(clip4.x),Math.sign(clip4.y),1,1)
    farCorner.applyMatrix4(mirror.projectionMatrixInverse.copy(proj).invert())
    const span=clip4.dot(farCorner)
    if(span<=.00001)return
    clip4.multiplyScalar(2/span)
    e[2]=clip4.x;e[6]=clip4.y;e[10]=1+clip4.z;e[14]=clip4.w
    mirror.projectionMatrixInverse.copy(proj).invert()
    uniforms.lakeVP.value.multiplyMatrices(proj,mirror.matrixWorldInverse)
    uniforms.lakeInv.value.copy(uniforms.lakeVP.value).invert()
    if(skyLight){
      uniforms.lakeToSun.value.subVectors(skyLight.position,skyLight.target.position).normalize()
      uniforms.lakeWarmth.value.copy(skyLight.color)
    }
    if(!target)allocate()
    const current=renderer.getRenderTarget(),auto=renderer.shadowMap.autoUpdate
    const state=water.map(o=>o.visible)
    try{
      for(const o of water)o.visible=false
      renderer.shadowMap.autoUpdate=false
      renderer.setRenderTarget(target)
      if(!checked){
        const gl=renderer.getContext()
        checked=true
        if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE){
          unavailable=true
          console.warn('Loch: reflection framebuffer unavailable, using base water')
          return
        }
      }
      if(!renderer.autoClear)renderer.clear()
      renderer.render(scene,mirror)
      uniforms.lakeOn.value=strength
    }finally{
      renderer.setRenderTarget(current)
      renderer.shadowMap.autoUpdate=auto
      water.forEach((o,i)=>o.visible=state[i])
    }
  }
  return {update}
}

export { createLake }
