// The loch catchment in glTF coordinates: Y up, north toward -Z, metres.
// Deterministic placement. Split edges are welded across the four GLB ground
// materials so the bank, moraine and distant ridge share one continuous skin.
function buildHighlands({model,scene,T,renderer,clock,haze,mist,track=[]}) {
  const start=performance.now(),land=[],oldTrees=[]
  model.traverse(o=>{
    if(!o.isMesh)return
    if(/^T02/.test(o.name)||/^T02/.test(o.parent?.name))land.push(o)
    if(/^T03/.test(o.name)||/^T03/.test(o.parent?.name))oldTrees.push(o)
  })
  if(!land.length)throw Error('Missing T02 glen')
  const group=new T.Group()
  group.name='Glen / schist, moor and woodland'
  model.add(group)
  const sm=T.MathUtils.smoothstep,lerp=T.MathUtils.lerp
  const {hypot,min,max,floor,abs,sin,cos,sqrt,PI}=Math
  let seed=1783493
  const random=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296)
  const f=new Float32Array(65536)
  for(let i=0;i<f.length;i++)f[i]=random()
  function noise(x,z){
    let a=floor(x),b=floor(z),u=x-a,v=z-b
    u=u*u*(3-2*u);v=v*v*(3-2*v)
    let p=a&255,q=(a+1)&255,j=(b&255)*256,k=((b+1)&255)*256
    return lerp(lerp(f[j+p],f[j+q],u),lerp(f[k+p],f[k+q],u),v)
  }
  // Optional flight exclusion, in plan. The set includes whole approach
  // strips to keep the crown limits reproducible across render batches.
  const route=new Set(),grid=(x,z)=>floor(x/7)*65536+floor(z/7)
  for(const {p} of track)if(p&&p[2]<140){
    let k=grid(p[0],-p[1])
    for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)route.add(k+i*65536+j)
  }
  const pitch=(x,z)=>hypot((x+284)/118,(z+255)/73)
  function verge(x,z){
    return z<-130&&z>-226?sm(abs(x+284-5.5*sin((-z-183)*.092)),8,18):1
  }
  const pos=[],faces=[],ids=new Map(),edges=new Map()
  function vertex(x,h,z){
    const key=x+','+z+','+h
    let n=ids.get(key)
    if(n===undefined){n=pos.length/3;pos.push(x,h,z);ids.set(key,n)}
    return n
  }
  function half(i,j){
    const key=min(i,j)*1000000+max(i,j)
    let k=edges.get(key)
    if(k===undefined){
      k=pos.length/3;edges.set(key,k)
      for(let a=0;a<3;a++)pos.push((pos[3*i+a]+pos[3*j+a])*.5)
    }
    return k
  }
  for(const o of land){
    const p=o.geometry.attributes.position,idx=o.geometry.index.array
    const verts=new Uint32Array(p.count)
    for(let i=0;i<p.count;i++)verts[i]=vertex(p.getX(i),p.getY(i),p.getZ(i))
    for(let i=0;i<idx.length;i+=3){
      const a=verts[idx[i]],b=verts[idx[i+1]],c=verts[idx[i+2]]
      const u=half(a,b),v=half(b,c),w=half(c,a)
      faces.push(a,u,w,u,b,v,w,v,c,u,v,w)
    }
  }
  edges.clear();ids.clear()
  for(let i=0;i<pos.length;i+=3){
    const x=pos[i],z=pos[i+2],y=pos[i+1],d=hypot(x,z)
    let amp=sm(y,-37,-29)*sm(d,113,219)*sm(pitch(x,z),1.03,1.59)*verge(x,z)
    if(amp===0||route.has(grid(x,z)))continue
    const fold=sm(d,460,1550),shoulder=sm(d,185,710)
    const u=x*.8+z*.6,v=z*.8-x*.6
    const warp=noise(u*.011,v*.007)*.81+noise(u*.034,v*.017)*.24
    const ridge=(a,b)=>.30-abs(2*noise(a+warp,b)-1)
    const s=ridge(u/106,v/259)*(.13*shoulder+.87*fold)*48+
          ridge(u/43,v/98)*(1.6+4.1*shoulder+10.5*fold)+
          ridge(u/17,v/31)*(1.72+2.05*shoulder+3.3*fold)+
          ridge(u/7,v/12)*(.72+1.39*shoulder)+
          (noise(x*.31,z*.18)-.5)*.64
    pos[i+1]=y+amp*(s+fold*max(0,y-95)*.127
      +sm(d,230,925)*(23*ridge((u+.38*v)/69,v/216)+8*ridge(u/26,(v+u*.27)/34))
      +sm(d,320,1200)*max(0,y-88)*.36*(noise(u/326,v/271)-.43))
  }
  const ground=new T.BufferGeometry()
  ground.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  ground.setIndex(faces)
  ground.computeVertexNormals();ground.computeBoundingSphere()
  // Terrain-locked diffuse occlusion and long shadows. The key light does
  // not move on this shot. Building this map once also covers distant trees
  // outside the range of the high-resolution architectural shadow pass.
  const aoN=2048,ao=new Uint8Array(aoN*aoN);ao.fill(255)
  function drawShadow(x,z,h,w){
    let n=h*1.81
    for(let j=0;j<6;j++){
      let t=j*.2,dx=x+.954*n*t+aoN*.5,dz=z-.30*n*t+aoN*.5
      let r=w*(1.84-.95*t)+.65,inv=1/(r*r)
      for(let a=floor(dx-r);a<dx+r;a++)for(let b=floor(dz-r);b<dz+r;b++){
        if(a<0||b<0||a>=aoN||b>=aoN)continue
        const v=max(0,1-((a-dx)**2+(b-dz)**2)*inv),k=b*aoN+a
        ao[k]=max(46,ao[k]*(1-(j===0?.68:.395)*v))
      }
    }
  }
  const groves=new Map(),occupied=new Set()
  let count=0
  // Distribute by triangle area, independent of the radial tessellation.
  // Barycentric heights reflect the final, displaced ground.
  for(let i=0;i<faces.length;i+=3){
    const a=faces[i]*3,b=faces[i+1]*3,c=faces[i+2]*3
    const x=pos[a],z=pos[a+2],y=pos[a+1]
    if(y< -39||y>192||x*x+z*z>855**2)continue
    const ux=pos[b]-x,uz=pos[b+2]-z,uy=pos[b+1]-y
    const vx=pos[c]-x,vz=pos[c+2]-z,vy=pos[c+1]-y
    const area=abs(ux*vz-vx*uz)*.5
    if(area<.001)continue
    const n=floor(area*.101+random())
    for(let j=0;j<n;j++){
      const r=sqrt(random()),s=r*random(),t=r-s
      const X=x+s*ux+t*vx,Z=z+s*uz+t*vz,Y=y+s*uy+t*vy
      const d=hypot(X,Z)
      if(d<133||d>908||Y< -35.8||Y>167||pitch(X,Z)<1.006||
         verge(X,Z)<.34||route.has(grid(X,Z)))continue
      const density=noise(X/111,Z/97)*.45+noise(X/46,Z/42)*.35+noise(X/18,Z/15)*.2
      const zone=sm(density,.305,.64)*sm(Y,-36,-27)*(1-sm(Y,69,158))*
        (1-sm(d,513,903))*(Z<10?1:.81)
      if(random()>zone)continue
      const key=floor(X/2.56)*65536+floor(Z/2.56)
      if(occupied.has(key))continue
      occupied.add(key)
      const h=(5.65+random()**1.55*9.8)*(.77+.52*density)
      const width=h*(.143+random()*.129)*(.87+.35*noise(X/23,Z/26))
      const nearside=d<360||pitch(X,Z)<2.16
      const bin=floor(X/216)*10000+floor(Z/216)+(nearside?1000000:0)
      if(!groves.has(bin))groves.set(bin,{near:nearside,trees:[]})
      const golden=noise(X*.033-23,Z*.042)>.68&&random()<.46
      groves.get(bin).trees.push({X,Y,Z,h,width,golden})
      drawShadow(X,Z,h,width)
      count++
    }
  }
  // The stadium shoulder has a separately authored row. Keep the existing
  // timber trunks and replace the stacked cones at their surveyed anchors.
  const vergeTrees=new Map()
  model.traverse(o=>{
    if(!o.isMesh||!/^Q10/.test(o.parent?.name)&&!/^Q10/.test(o.name))return
    if(/^pine/.test(o.material.name))oldTrees.push(o)
    if(o.material.name!=='wood')return
    const p=o.geometry.attributes.position
    for(let i=0;i<p.count;i++){
      const y=p.getY(i)
      if(y<7)continue
      if(!vergeTrees.has(y))vergeTrees.set(y,[])
      vergeTrees.get(y).push([p.getX(i),p.getZ(i)])
    }
  })
  const flank=[]
  for(const [top,points] of vergeTrees){
    const X=points.reduce((a,p)=>a+p[0],0)/points.length
    const Z=points.reduce((a,p)=>a+p[1],0)/points.length
    const h=(top-4.57)/.785,width=h*.205
    flank.push({X,Z,Y:4.94,h,width,golden:false})
    drawShadow(X,Z,h,width)
    count++
  }
  if(flank.length)groves.set('gate',{near:true,trees:flank})
  function map(a,n,fmt){
    const tex=new T.DataTexture(a,n,n,fmt,T.UnsignedByteType)
    tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.magFilter=T.LinearFilter
    tex.minFilter=T.LinearMipmapLinearFilter;tex.generateMipmaps=true;tex.needsUpdate=true
    return tex
  }
  const shadow=map(ao,aoN,T.RedFormat)
  shadow.wrapS=shadow.wrapT=T.ClampToEdgeWrapping
  // Periodic octave field in linear data space. A rock band, a ridge mask
  // and two independent fine-grain channels share the same mip chain.
  const n=512,fields=new Uint8Array(n*n*4)
  for(let j=0;j<n;j++)for(let i=0;i<n;i++){
    const k=(j*n+i)*4
    const layer=(f,a=0)=>{const x=i*f/n,z=j*f/n,ix=floor(x),iz=floor(z)
      let u=x-ix,v=z-iz;u=u*u*(3-2*u);v=v*v*(3-2*v)
      const val=(p,q)=>noise((p%f)+a,(q%f)+41)
      return lerp(lerp(val(ix,iz),val(ix+1,iz),u),lerp(val(ix,iz+1),val(ix+1,iz+1),u),v)}
    const band=.54*layer(12)+.255*layer(24)+.13*layer(48)+.075*layer(96)
    fields[k]=band*255
    fields[k+1]=(1-abs(2*(.43*layer(21,115)+.305*layer(43,106)+.185*layer(86,129)+.08*layer(172,148))-1))*255
    fields[k+2]=random()*255;fields[k+3]=random()*255
  }
  const detail=map(fields,n,T.RGBAFormat)
  const mat=new T.MeshStandardMaterial({color:0x777777,roughness:.91,side:T.DoubleSide})
  const orig=land.find(o=>o.material.name==='hill')||land[0]
  mat.customProgramCacheKey=()=>'moorland-r4'
  mat.onBeforeCompile=function(s,r){
    orig.material.onBeforeCompile.call(this,s,r)
    s.uniforms.cragField={value:detail};s.uniforms.groveShadow={value:shadow}
    s.vertexShader='varying vec3 cragN;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ncragN=normal;')
    s.fragmentShader='varying vec3 cragN;uniform sampler2D cragField;uniform sampler2D groveShadow;\n'+s.fragmentShader.replace('#include <normal_fragment_maps>',`
      #include <normal_fragment_maps>
      vec3 rockP=vLand;
      vec3 slopeN=normalize(cragN);
      float rise=length(slopeN.xz);
      vec2 bed=vec2(dot(rockP.xz,vec2(.89,.46)),rockP.y+dot(rockP.xz,vec2(.14,-.19)));
      vec4 ravine=texture2D(cragField,rockP.xz*.00184);
      vec4 ridge=texture2D(cragField,(rockP.xz+rockP.y*vec2(.25,-.48))*.00847+ravine.r*.021);
      vec4 shale=texture2D(cragField,bed*vec2(.0065,.021)+.017*ridge.rg);
      vec4 grit=texture2D(cragField,rockP.xz*.023);
      vec4 lichen=texture2D(cragField,(rockP.xz+rockP.y*vec2(.123,-.331))*.133+ridge.gr*.023);
      float slate=smoothstep(.27,.63,rise+.66*(ravine.r-.5)+.3*(ridge.r-.5)+.085*(shale.g-.6));
      float snow=smoothstep(194.,354.,rockP.y+(ridge.r-.5)*139.+(ravine.r-.5)*213.)*
        (1.-smoothstep(.29,.72,rise+.35*(shale.r-.5)));
      float doone=texture2D(groveShadow,rockP.xz/2048.+.5).r;
      vec3 heath=mix(vec3(.034,.054,.031),vec3(.178,.133,.068),smoothstep(.32,.84,.67*ravine.r+.33*ridge.r));
      vec3 schist=mix(vec3(.046,.052,.055),vec3(.174,.169,.145),shale.r*shale.g+.23*ridge.g);
      float bedLine=1.-smoothstep(.915,.997,shale.g);
      // Fallen strata and shaded melt gullies track the ravine rather than the UV grid.
      vec2 cleft=vec2(rockP.x+.55*rockP.z,rockP.y-.16*rockP.z+.2*rockP.x);
      vec3 foldA=texture2D(cragField,cleft*vec2(.00091,.0047)+ravine.ba*.019).rgb;
      vec3 foldB=texture2D(cragField,cleft*vec2(.0049,.011)+foldA.rb*.026).rgb;
      float slab=1.-smoothstep(.017,.085,abs(foldB.x-.55));
      float stain=smoothstep(.42,.74,foldA.x+shale.x*.18-.06);
      schist*=(.57+.57*bedLine+.25*(ridge.r-.5))*(.80+.46*stain-.29*slab);
      schist=mix(schist,vec3(.096,.114,.115),.23*(1.-stain));
      snow*=.45+.55*smoothstep(.31,.62,shale.x+.18*ridge.g);
      heath*=.74+.52*foldB.z;
      vec3 groundDye=mix(heath,schist,slate);
      groundDye=mix(groundDye,vec3(.59,.655,.708),snow*.63);
      diffuseColor.rgb=groundDye*(.35+.53*ridge.r+.29*grit.r+.22*grit.g+.18*grit.b)*doone*(.5+.62*lichen.r+.24*lichen.g);
      vec3 chips=.25*(lichen.rga-vec3(.5,.72,.5))+.39*(ridge.rga-vec3(.5,.745,.5))+.195*(grit.rba-.5)+slate*.29*(shale.rba-.5);
      normal=normalize(normal+mat3(viewMatrix)*chips);
      float soaked=1.-smoothstep(-36.72,-34.8,rockP.y+.29*shale.g);
      diffuseColor.rgb*=1.-soaked*.52;
      roughnessFactor=.93-.14*slate-.41*soaked;
    `).replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.indirectSpecular*=.31*doone;')
     .replace('#include <opaque_fragment>',`
        float elevationVeil=smoothstep(410.,2450.,length(cameraPosition-vLand));
        vec3 farTone=mix(vec3(.046,.058,.066),vec3(.187,.18,.13),smoothstep(.12,.31,uAir.r));
        float erosion=texture2D(cragField,vec2(vLand.x+vLand.z*.57,vLand.y*.76-vLand.z*.29)*vec2(.0021,.0031)).r;
        outgoingLight=mix(outgoingLight,farTone*(.58+erosion*.63),.42*elevationVeil);
        #include <opaque_fragment>`)
     .replace(/(float extinction=mix\()[^,]+,[^,]+,/,'$1.000167,.000426,')
  }
  const mesh=new T.Mesh(ground,mat);mesh.name='T02_Folded_Highlands';mesh.receiveShadow=true
  group.add(mesh)
  for(const o of [...land,...oldTrees])o.visible=false
  // Each spruce has a tapered bark core and a spiral of independent drooping
  // boughs. The fine side shoots are coverage-tested by a mip-filtered brush.
  const brushN=256,brushData=new Uint8Array(brushN*brushN)
  for(let y=0;y<brushN;y++)for(let x=0;x<brushN;x++){
    const u=(x+.5)/brushN,v=abs((y+.5)/brushN-.5)*2
    const t=abs(((u-v*.137)*19+.29*sin(63*u+4*v))%1-.5)
    const env=(1-u)**.56*(.82+.25*noise(u*17,v*2))
    const edge=(env-v)+.93*(.266-t)+.209*(noise(u*54,v*21)-.5)+.053*(random()-.5)
    brushData[y*brushN+x]=255*sm(edge,-.02,.02)
  }
  const brush=map(brushData,brushN,T.RedFormat)
  brush.wrapS=brush.wrapT=T.ClampToEdgeWrapping
  function crown(near){
    const xyz=[],tone=[],tex=[],idx=[]
    function vert(x,y,z,b,u=-1,v=0){
      xyz.push(x,y,z);tone.push(b);tex.push(u,v)
      return tone.length-1
    }
    // Four-sided fluted bark spine and a low-cost interior needle mass.
    for(let j=0;j<4;j++)vert(.052*cos(j*PI*.5),-.12,.052*sin(j*PI*.5),-.46)
    vert(0,1.012,0,-1)
    for(let j=0;j<4;j++)idx.push(j,(j+1)%4,4)
    const spoke=near?9:6
    for(let j=0;j<spoke;j++){
      let a=j*2*PI/spoke
      vert(.38*cos(a),.182+random()*.159,.38*sin(a),.42+.18*random())
    }
    for(let j=0;j<spoke;j++)idx.push(j+5,(j+1)%spoke+5,4)
    // Spiral phyllotaxis breaks up regular tier shadows in a top-down pass.
    const branches=near?57:21
    for(let j=0;j<branches;j++){
      const t=(j+.5)/branches,h=.204+.79*t,a=j*2.39996+.21*random()
      const dx=cos(a),dz=sin(a)
      const r=(1.28-.43*random())*(1-t)**.695*(.91+.14*cos(41*t))
      const span=(near?.56:.83)*r
      const bend=(.083+.17*random())*(1-.76*t)
      const b=.52+.68*random()+.12*t
      const k=vert(.04*dx-span*dz,h-bend*.28,.04*dz+span*dx,b*.73,0,1)
      vert(.04*dx+span*dz,h-bend*.22,.04*dz-span*dx,b*.66,0,0)
      vert(dx*r+span*dz,h-bend,dz*r-span*dx,b,1,0)
      vert(dx*r-span*dz,h-bend,dz*r+span*dx,b,1,1)
      idx.push(k,k+1,k+2,k,k+2,k+3)
      if(near&&j%3===0){
        // Additional vertical sprays keep the branches volumetric at grazing angles.
        const p=vert(dx*r*.22,h+.026,dz*r*.22,b*.76,.1,1)
        vert(dx*r*.22,h-.045,dz*r*.22,b*.46,.1,0)
        vert(dx*r*.96,h-bend-.049,dz*r*.96,b*.57,1.,0)
        vert(dx*r*.96,h-bend+.029,dz*r*.96,b*1.06,1.,1)
        idx.push(p,p+1,p+2,p,p+2,p+3)
      }
    }
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
    g.setAttribute('tone',new T.Float32BufferAttribute(tone,1))
    g.setAttribute('uv',new T.Float32BufferAttribute(tex,2));g.setIndex(idx)
    return g
  }
  const nearTree=crown(true),farTree=crown(false)
  const key=scene.children.find(o=>o.isDirectionalLight)
  const uniforms={
    leaves:{value:brush},clockH:clock,airH:haze,mistH:mist,
    keyColour:{value:new T.Color()},toSun:{value:new T.Vector3(-.91,.326,.284).normalize()}
  }
  const treeMat=new T.ShaderMaterial({
    uniforms,side:T.DoubleSide,alphaToCoverage:true,
    vertexShader:`
      uniform float clockH,mistH;uniform vec3 toSun,keyColour,airH;
      attribute float tone;varying vec3 foliage;varying vec2 vBrush;
      void main(){
        vec3 treeRoot=instanceMatrix[3].xyz;
        vec3 p=(instanceMatrix*vec4(position,1.)).xyz;
        float phase=dot(treeRoot.xz,vec2(.153,.234));
        float gust=sin(dot(treeRoot.xz,vec2(.031,.014))-clockH*1.16);
        float mixCrown=.92+.18*sin(phase*7.85+2.1*position.y);
        p.xz=treeRoot.xz+(p.xz-treeRoot.xz)*mixCrown;
        p.xz+=vec2(.136,.073)*position.y*position.y*(gust+.19*cos(phase+clockH*.71));
        p.xz+=vec2(.047,.024)*position.y*position.y*(sin(phase+clockH*2.22)+.38*sin(phase*3.2+clockH*4.41));
        vec3 dir=normalize(p-treeRoot+vec3(.0001,.0,.0001));
        dir=normalize(vec3(dir.x,.12,dir.z));
        float light=max(0.,dot(dir,toSun));
        vec3 col=tone<0.?vec3(.042,.034,.027):instanceColor;
        float occl=.40+.6*smoothstep(.12,.94,position.y);
        vec3 sky=vec3(.348,.428,.47)*(.39+.61*airH.g/.279);
        vec3 diff=col*abs(tone)*occl*(sky+keyColour*(.088+.41*light));
        float sight=length(p-cameraPosition);
        float nearFog=exp(-.05556*max(0.,.5*(p.y+cameraPosition.y)+37.));
        float optical=(.000174+.00032*smoothstep(180.,1440.,sight)+.00129*nearFog)*sight*mistH;
        vec3 air=airH+vec3(.067,.057,.032)*pow(max(0.,dot(normalize(p-cameraPosition),toSun)),5.);
        float scatter=pow(max(0.,dot(normalize(p-cameraPosition),toSun)),7.);
        diff+=col*keyColour*scatter*smoothstep(.31,.96,position.y)*.27;
        float vale=clamp(.53+.37*sin(p.x*.026+p.z*.032)+.2*sin(p.x*.091),0.,1.);
        optical+=.16*vale*exp(-.019*abs(p.y+6.))*smoothstep(112.,510.,sight);
        foliage=mix(air,diff,exp(-optical));
        vBrush=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.);
      }`,
    fragmentShader:`
      varying vec3 foliage;varying vec2 vBrush;uniform sampler2D leaves;
      void main(){
        float a=texture2D(leaves,vBrush).r;
        float alpha=vBrush.x<0.?1.:smoothstep(.21,.67,a);
        if(alpha<.015)discard;
        gl_FragColor=vec4(foliage*(vBrush.x<0.?1.:.68+.36*a),alpha);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }`
  })
  const dummy=new T.Object3D(),color=new T.Color()
  let tris=0
  for(const {near,trees} of groves.values()){
    const g=near?nearTree:farTree
    const batch=new T.InstancedMesh(g,treeMat,trees.length)
    tris+=trees.length*g.index.count/3
    batch.name=near?'T03_Spruce':'T03_Treeline'
    trees.forEach(({X,Y,Z,h,width,golden},i)=>{
      dummy.position.set(X,Y-.12,Z)
      dummy.rotation.set(.095*(random()-.5),random()*PI*2,.14*(random()-.5),'YXZ')
      dummy.scale.set(width,h,width*(.79+.32*random()))
      dummy.updateMatrix();batch.setMatrixAt(i,dummy.matrix)
      const cool=random()
      if(golden)color.setRGB(.086,.078,.043)
      else color.setRGB(.028+.016*cool,.054+.013*cool,.039+.016*cool)
      color.multiplyScalar(.66+.68*random())
      batch.setColorAt(i,color)
    })
    batch.computeBoundingSphere();group.add(batch)
  }
  function update(){
    if(key){
      uniforms.keyColour.value.copy(key.color).multiplyScalar(key.intensity)
      uniforms.toSun.value.subVectors(key.position,key.target.position).normalize()
    }
  }
  update()
  console.log('Highlands',faces.length/3,'faces',count,'spruce',tris,'branch triangles',Math.round(performance.now()-start),'ms')
  return update
}

export { buildHighlands }
