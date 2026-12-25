// The match ground shares its world coordinates and dimensions with pitch.py.
// All geometry is static in metres. Existing pennants continue to use the loom clock.
function buildPitch({model,scene,T,renderer,clock,haze,mist}) {
  const tau=Math.PI*2,cos=Math.cos,sin=Math.sin,pi=Math.PI
  const xyz=(x,y,z)=>new T.Vector3(x-284,z+5,-255-y)
  let seed=928131
  function rnd(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  const tables=[0],sub=tau/4096
  for(let i=0;i<4096;i++){
    const t=(i+.5)*sub
    tables.push(tables[i]+Math.hypot(96*sin(t),47*cos(t)))
  }
  const towers=Array.from({length:24},(_,i)=>{
    const t=tables.findIndex(u=>u>=tables[4096]*i/24)*sub
    const a=Math.atan2(-cos(t)/96,sin(t)/47)
    const h=[32,25.6,38.4,32,44.8,32,38.4,32,44.8,32,38.4,25.6][i%12]
    const c=cos(a),s=sin(a),x=96*cos(t),y=47*sin(t)
    const at=(u,v,z)=>xyz(x+c*u-s*v,y+s*u+c*v,z)
    const house=[1,2,3,1,0,3,2,0][Math.floor((i+1)/3)%8]
    return {at,i,h,c,s,x,y,house,roof:i%3===0||[4,8,16,20].includes(i)}
  })

  // A repeatable anisotropic field for crushed grass, lime, fabric and oxidised brass.
  const n=512,texels=new Uint8Array(n*n*4)
  for(let i=0;i<texels.length;i++)texels[i]=rnd()*256
  for(let i=0;i<n*n;i++){
    let x=(rnd()*n)|0,y=(rnd()*n)|0,c=rnd()*255,b=(rnd()-.5)*.8
    for(let j=0;j<6;j++){
      let k=4*(((x+Math.round(b*j))&511)+((y+j)&511)*n)
      texels[k]=.16*texels[k]+.84*c
    }
  }
  const grit=new T.DataTexture(texels,n,n,T.RGBAFormat,T.UnsignedByteType)
  grit.name='Mown blades, lime and weave'
  grit.magFilter=T.LinearFilter;grit.minFilter=T.LinearMipmapLinearFilter
  grit.wrapS=grit.wrapT=T.RepeatWrapping;grit.generateMipmaps=true
  grit.anisotropy=Math.min(6,renderer.capabilities.getMaxAnisotropy());grit.needsUpdate=true
  function variant(base,key,modify){
    const m=base.clone(),fn=base.onBeforeCompile
    const id=base.customProgramCacheKey()+'/field5/'+key
    m.customProgramCacheKey=()=>id
    m.onBeforeCompile=function(s,r){
      fn.call(this,s,r)
      s.uniforms.pitchGrain={value:grit}
      s.fragmentShader='uniform sampler2D pitchGrain;\n'+s.fragmentShader
      const add=(where,code)=>{const tag='#include <'+where+'>';s.fragmentShader=s.fragmentShader.replace(tag,tag+'\n'+code+'\n')}
      modify(s,add)
    }
    return m
  }
  function configure(o){
    if(!o.isMesh)return
    const g=(o.parent.name.match(/^Q\d\d/)||o.name.match(/^Q\d\d/)||[])[0]
    if(!g)return
    const m=o.material,name=m.name
    if(g==='Q01'||(g==='Q02'&&name==='qchalk')){
      o.material=variant(m,name==='qchalk'?'chalk':name==='qmud'?'soil':'grass',(s,add)=>{
        add('normal_fragment_maps',`
          vec2 st=vLand.xz+vec2(284.,255.);
          vec4 soil=texture2D(pitchGrain,st*vec2(.00091,.0006));
          vec4 moss=texture2D(pitchGrain,st*vec2(.0054,.0079));
          vec4 root=texture2D(pitchGrain,st*vec2(.022,.041));
          vec4 blade=texture2D(pitchGrain,st*vec2(.213,.174));
          vec4 fur=texture2D(pitchGrain,st*vec2(.421,.563));
          float silver=.88+.19*soil.g+.2*(moss.b-.5)+.37*(root.g-.5)+.63*(blade.r-.5)+.42*(fur.a-.5);
          diffuseColor.rgb*=silver;
          normal=normalize(normal+mat3(viewMatrix)*(vec3(blade.r,blade.b,fur.g)-.5)*.37);
          roughnessFactor=clamp(.73+.28*(fur.a-.5)+.19*(soil.a-.5),.5,.94);
        `)
        if(name==='qchalk')add('lights_fragment_end',`
          reflectedLight.directDiffuse*=.92+.3*(blade.r-.5);
          reflectedLight.indirectDiffuse*=.92+.3*(blade.r-.5);
        `)
        else if(name!=='qmud')add('normal_fragment_maps',`
          vec2 ft=vLand.xz+vec2(284.,255.);
          vec4 bank=texture2D(pitchGrain,ft*vec2(.00117,.00107));
          vec4 cleat=texture2D(pitchGrain,ft*vec2(.019,.012));
          float wear=smoothstep(.57,.84,bank.g*.54+cleat.r*.46);
          float edge=smoothstep(.79,1.10,length(ft/vec2(76.2,27.432)));
          float halo=exp(-.008*dot(ft,ft));
          float stripe=sin((ft.y+.46*bank.r)*.755);
          diffuseColor.rgb*=vec3(.79,1.05,.83)*(1.+.052*stripe-.139*edge);
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.174,.113,.053),wear*(.25+.34*edge+.26*halo));
        `)
      })
    }
    if(g==='Q08'&&name!=='wood'){
      // Reconstruct cloth panels in the unbent tower basis; the two fibres share
      // the original animated mesh so seams stay put when the pennants flutter.
      const a=o.geometry.attributes.position,uv=new Float32Array(a.count*3)
      for(let i=0;i<a.count;i++){
        const x=a.getX(i)+284,y=-a.getZ(i)-255,z=a.getY(i)-5
        let best=Infinity,frame
        for(const q of towers){const d=(q.x-x)**2+(q.y-y)**2;if(d<best){frame=q;best=d}}
        const {x:tx,y:ty,c,s,h,i:id}=frame
        const u=c*(x-tx)+s*(y-ty),v=-s*(x-tx)+c*(y-ty)
        const end=Math.abs(v)>.94*Math.abs(u)
        const w=end?5.153:4.813
        const low=end?(v<0?1.21+id%3*.48:4.21):2.31+id%3*.48
        uv[3*i]=((end?u:v)/w*.5+.5)*(end?4:3)
        uv[3*i+1]=(z-low)/(h-.62-low)*Math.floor(h/(2.1*w/(end?4:3)))
        uv[3*i+2]=Math.max(0,Math.min(1,(h-z-.8)*1.4))
      }
      o.geometry.setAttribute('selvage',new T.BufferAttribute(uv,3))
      o.material=variant(m,'tartan',(s,add)=>{
        s.vertexShader='attribute vec3 selvage; varying vec3 qPanel;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nqPanel=selvage;')
        s.fragmentShader='varying vec3 qPanel;\n'+s.fragmentShader
        add('normal_fragment_maps',`
          vec2 cr=abs(fract(qPanel.xy+.5)-.5);
          vec2 fw=clamp(fwidth(qPanel.xy),vec2(.0001),vec2(.12));
          vec2 rl=1.-smoothstep(vec2(.006)-fw,vec2(.013)+fw,cr);
          vec2 inset=1.-smoothstep(vec2(.006)-fw,vec2(.010)+fw,abs(cr-.052));
          float cord=max(rl.x,rl.y),sew=max(inset.x,inset.y);
          float edge=max(0.,abs(qPanel.x-2.)-1.65);
          float fold=sin(36.5*qPanel.x+.52*sin(qPanel.y*2.19)+.18*qPanel.y);
          float selvedge=smoothstep(.17,.31,edge)*qPanel.z;
          diffuseColor.rgb*=.925+qPanel.z*(.11*fold-.56*cord-.29*sew-.22*selvedge);
          diffuseColor.rgb+=vec3(.115,.065,.013)*qPanel.z*(.88*sew+.27*cord);
          float runoff=texture2D(pitchGrain,vLand.xz*.011+vLand.y*.00035).r;
          diffuseColor.rgb*=.74+.39*runoff;
          normal=normalize(normal+mat3(viewMatrix)*vec3(.23,-.055,.17)*fold*qPanel.z);
        `)
      })
    }
  }
  model.traverse(configure)
  const group=new T.Group()
  group.name='Q11 • Match-day galleries and finish carpentry'
  model.add(group)
  // Instanced mouldings and carpentry keep the entire stadium under 20 new draws.
  const unit=new T.Vector3(0,1,0),rot=new T.Quaternion(),mid=new T.Vector3(),sz=new T.Vector3()
  const colors={wood:0x55352a,oak:0x88563c,walnut:0x342522,gilt:0xe1ad58,brass:0xac6c36,
    dark:0x49372a,iron:0x292624,linen:0xbaa371,metal:0x805638}
  const pallets=[[0x792818,0xe2b45b],[0x1b4b3d,0xc1c6b6],[0x263f64,0xbcbcad],[0x2a2425,0xd09b39]]
  const turn=new T.Quaternion().setFromAxisAngle(unit,pi/2)
  const parts=new Map()
  function addPart(type,g,kind='wood'){parts.set(type,{g,kind,c:[],m:[]})}
  addPart('frame',new T.BoxGeometry())
  addPart('rail',new T.CylinderGeometry(1,1,1,8),'metal')
  addPart('buckle',new T.SphereGeometry(1,8,5),'metal')
  addPart('ring',new T.TorusGeometry(2.97,.1635,24,192),'metal')
  addPart('chase',new T.TorusGeometry(2.97,.018,8,168),'metal')
  addPart('cap',new T.CylinderGeometry(1,1,1,20),'metal')
  function put(type,pos,q,x,y,z,color){
    const p=parts.get(type)
    p.c.push(new T.Color(colors[color]||color))
    p.m.push(new T.Matrix4().compose(pos,q,sz.set(x,y,z)))
  }
  function pole(a,b,w,color='wood',kind='frame',depth=w){
    const d=b.clone().sub(a),len=d.length()
    if(len<.001)return
    rot.setFromUnitVectors(unit,d.normalize())
    // Horizontal timber lintels use a level top face.
    if(kind==='frame'&&Math.abs(d.y)<.00001){
      rot.setFromRotationMatrix(new T.Matrix4().makeBasis(new T.Vector3(-d.z,0,d.x),d,unit))
    }
    put(kind,mid.addVectors(a,b).multiplyScalar(.5),rot,w,len,depth,color)
  }
  const inter=(a,b,t,raise=0)=>a.clone().lerp(b,t).addScaledVector(unit,raise)
  function stud(pos,r,col='gilt'){put('buckle',pos,rot.identity(),r,r,r,col)}

  // Rolled sheet over the cast bronze, double bead, recessed enamel and bolted joints.
  for(const side of [-1,1])for(const k of [-1,0,1]){
    const x=side*(k===0?71.3:69.9),y=k*8.55,h=k===0?23.86:k*side===1?16.12:19.37
    const at=(a,r=2.97,dx=0)=>xyz(x+dx,y+cos(a)*r,h+sin(a)*r)
    put('ring',xyz(x,y,h),turn,1,1,1,0xc4934b)
    for(const dx of [-1,1])for(const off of [-.094,0,.094]){
      const scale=(2.97+off)/2.97
      put('chase',xyz(x+dx*(off?.133:.152),y,h),turn,scale,scale,1,off?'gilt':'dark')
    }
    const joints=k===0?16:8
    for(let n=0;n<joints;n++){
      const t=n*tau/joints
      const tangent=at(t+.04).sub(at(t-.04)).normalize()
      const cuff=rot.setFromUnitVectors(unit,tangent)
      put('cap',at(t),cuff,.204,.198,.204,'dark')
      for(let s of [-1,1]){
        put('cap',at(t+s*.031),cuff,.212,.037,.212,'gilt')
        stud(at(t,2.97,.19*s),.054)
      }
    }
    for(let s of [-1,1]){
      // Scroll gussets below the saddle.
      let prev=xyz(x,y,h-4.66)
      for(let j=1;j<=9;j++){
        const u=j/9
        const a=xyz(x,y+s*(.28*u+1.08*u*u),h-4.66+2.02*u)
        pole(prev,a,.055,'brass','rail');prev=a
      }
      pole(xyz(x,y,h-4.26),xyz(x,y+.89*s,h-2.87),.04,'gilt','rail')
    }
    for(let j=0;j<4;j++){
      const z=2+(h-5.55)*j/3,d=.29-.094*z/(h-3)
      put('cap',xyz(x,y,z),rot.identity(),d+.081,.265,d+.081,'dark')
      for(const v of [-1,1])put('cap',xyz(x,y,z+.134*v),rot.identity(),d+.097,.048,d+.097,'gilt')
    }
  }
  const clothPos=[],clothCol=[]
  function facet(a,b,c,col){
    const rgb=new T.Color(col)
    for(const p of [a,b,c]){clothPos.push(p.x,p.y,p.z);clothCol.push(rgb.r,rgb.g,rgb.b)}
  }
  function quad(a,b,c,d,col){facet(a,b,c,col);facet(c,d,a,col)}
  function scallop(a,b,palette,depth,folds=20){
    function drape(i,v){
      const f=i/folds
      const pt=inter(a,b,f,-depth*(.26+.74*sin(pi*f))*v)
      const bias=(.1*cos(tau*3*f)+.15*sin(f*pi))*v
      const delta=b.clone().sub(a).normalize()
      pt.x-=delta.z*bias;pt.z+=delta.x*bias
      return pt
    }
    for(let i=0;i<folds;i++){
      for(const [top,btm,tone] of [[0,.79,0],[.79,.91,1],[.91,1,0]])
        quad(drape(i,top),drape(i+1,top),drape(i+1,btm),drape(i,btm),palette[tone])
    }
  }
  for(const q of towers){
    const {at,h,i,house,roof}=q
    const palette=pallets[house]
    // Oak corner pillars frame the existing hanging woven panels.
    for(let s of [-1,1]){
      pole(at(5.08*s,-4.93,.07),at(5.08*s,-4.93,h-.12),.315,'walnut')
      for(let j=0;j<Math.floor(h/3.2);j++){
        const z=3.2*(j+1)-.79
        put('cap',at(5.08*s,-4.93,z),rot.identity(),.246,.122,.246,'brass')
        stud(at(5.08*s,-5.148,z),.078)
      }
      const cap=roof?h+4.47:h+.945
      pole(at(5.04*s,-4.88,cap-.12),at(5.04*s,-4.88,cap+.41),.148,'brass','rail')
      stud(at(5.04*s,-4.88,cap+.46),.211)
      if(roof){
        const a=at(s*5.79,-5.74,h+4.52),b=at(s*3.67,0,h+7.325)
        pole(a,b,.086,'brass','rail')
        pole(at(s*5.03,-4.88,h+2.55),at(s*3.03,-4.88,h+4.5),.105,'wood')
      }
    }
    if(roof){
      pole(at(-5.87,-5.73,h+4.47),at(5.87,-5.73,h+4.47),.106,'gilt','rail')
      for(let j=-2;j<2;j++)scallop(at(j*2.53,-5.704,h+4.47),at((j+1)*2.53,-5.704,h+4.47),palette,.71,12)
    }
    pole(at(-5.34,-5.82,h+1.028),at(5.34,-5.82,h+1.028),.073,'brass','rail')
    for(let j=-3;j<=3;j++){
      const x=j*1.421
      stud(at(x,-5.82,h+1.02),.092)
      if(!j)continue
      const z=h+.27
      quad(at(x-.165,-5.754,z),at(x,-5.754,z-.33),at(x+.165,-5.754,z),at(x,-5.754,z+.33),palette[(j+1)&1])
    }
    // A covered timber passage between adjacent spectator boxes.
    const near=towers[(i+1)%24],H=(i%3===0?2:3)*6.4
    const A=(d,z)=>at(-4.53,d,H+z),B=(d,z)=>near.at(4.53,d,H+z)
    for(let j=0;j<8;j++){
      const d=-3.84+j*.37
      pole(A(d,-.113),B(d,-.113),.379,j%3?'oak':'wood','frame',.235)
    }
    for(let d of [-4.06,-1.05]){
      pole(A(d,-.345),B(d,-.345),.398,'walnut','frame',.489)
      pole(A(d,1.31),B(d,1.31),.227,'oak')
      pole(A(d,.17),B(d,.17),.137,'wood')
      const left=A(d,0),right=B(d,0)
      for(let j=0;j<=6;j++){
        const u=j/6
        pole(inter(left,right,u,-.41),inter(left,right,u,1.47),.164,'wood')
        if(d<-2)stud(inter(left,right,u,1.52),.133,'brass')
        if(j!==6)pole(inter(left,right,u,.17),inter(left,right,(j+1)/6,1.21),.114,'wood')
      }
      for(const j of [0,1]){
        const base=inter(left,right,j,-5.57),mid=inter(left,right,.5,-.4)
        pole(base,mid,.366,'wood')
        pole(inter(left,right,j,-2.62),inter(left,right,j?.65:.35,-.4),.192,'oak')
      }
    }
    const l=A(-4.33,1.23),r=B(-4.33,1.23)
    for(let j=0;j<3;j++)scallop(inter(l,r,j/3),inter(l,r,(j+1)/3),palette,1.62,16)
  }
  // Break up the long banks with projecting noses, iron railings and timber braces.
  const rc=(i,d,z)=>xyz((82.42+d)*cos(i*tau/96),(32.71+d)*sin(i*tau/96),z)
  for(let i=0;i<96;i++){
    if([22,26,70,74].includes(i))continue
    for(let j=0;j<10;j++){
      const d=j*.81,z=.92+j*.468
      pole(rc(i,d,z-.042),rc(i+1,d,z-.042),.082,j%2?'oak':'walnut')
    }
    pole(rc(i,-.09,1.83),rc(i+1,-.09,1.83),.067,'brass','rail')
    pole(rc(i,-.09,.86),rc(i+1,-.09,.86),.18,'wood')
    for(let j=0;j<3;j++)pole(rc(i+j/3,-.09,.13),rc(i+j/3,-.09,1.83),.083,'wood')
    if(i%4===0){
      const a=rc(i,-.28,.83),b=rc(i+1,-.28,.83)
      scallop(a,b,pallets[(i/4)%4],.65,12)
    }
  }
  function finish(geo,m,label,shadow=true){
    const mesh=new T.Mesh(geo,m);mesh.name=label;mesh.castShadow=shadow;mesh.receiveShadow=true
    group.add(mesh);return mesh
  }
  const cloth=new T.BufferGeometry()
  cloth.setAttribute('position',new T.Float32BufferAttribute(clothPos,3))
  cloth.setAttribute('color',new T.Float32BufferAttribute(clothCol,3))
  cloth.computeVertexNormals()
  finish(cloth,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.86}),'Dyed wool swags')
  const styles={}
  for(const [name,{g,kind,m,c}] of parts){
    const metal=kind==='metal'
    if(!styles[kind]){
      const base=new T.MeshStandardMaterial({roughness:metal?.35:.84,metalness:metal?.77:0})
      styles[kind]=variant(base,'detail-'+kind,(s,add)=>{
        s.uniforms.qAir=haze;s.uniforms.qMist=mist
        s.vertexShader='varying vec3 qPosition;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nqPosition=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;')
        s.fragmentShader='varying vec3 qPosition;uniform vec3 qAir;uniform float qMist;\n'+s.fragmentShader
        add('metalnessmap_fragment',`
          vec2 ob=qPosition.xz+qPosition.y*vec2(.67,.4);
          vec4 weather=texture2D(pitchGrain,ob*.009);
          vec4 nick=texture2D(pitchGrain,ob*.096);
          vec4 fibre=texture2D(pitchGrain,ob*.449);
          diffuseColor.rgb*=.61+.48*weather.a+.23*nick.r+.14*(fibre.b-.5);
          roughnessFactor=clamp(roughnessFactor+.19*(fibre.g-.5)+.25*(nick.r-.5),.2,.98);
        `+(metal?`
          float pit=smoothstep(.59,.85,.52*nick.g+.48*weather.b);
          diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.032,.062,.051),pit*.81);
          metalnessFactor*=1.-pit*.65;
        `:''))
        add('normal_fragment_maps','normal=normalize(normal+mat3(viewMatrix)*(fibre.rgb-.5)*.108);')
        add('lights_fragment_end','reflectedLight.indirectDiffuse+=qAir*min(.16,.00029*qMist*length(qPosition-cameraPosition));')
      })
    }
    const mesh=new T.InstancedMesh(g,styles[kind],m.length);mesh.name='Pitch '+name
    for(let j=0;j<m.length;j++){mesh.setMatrixAt(j,m[j]);mesh.setColorAt(j,c[j])}
    mesh.castShadow=true;mesh.receiveShadow=true;group.add(mesh)
  }
  // Individual tufts in the low-flight corridor. Sparse straw tips catch the sun.
  const grass=[],dyed=[],norm=[],nblade=124000
  for(let i=0;i<nblade;i++){
    const x=rnd()*96-48,y=(rnd()-.5)*44-4*sin(x*.07)
    if(rnd()>Math.min((48-Math.abs(x))*.06,(22-Math.abs(y+4*sin(x*.07)))*.17))continue
    const u=rnd(),step=.008+.009*rnd(),h=.016+.043*rnd()
    if(Math.abs(Math.hypot(x,y)-7)<.109||Math.abs(x)<.11)continue
    const blade=xyz(x,y,.008)
    const tint=.53+.72*u,light=(.94+.16*rnd())*tint
    grass.push(blade.x-step,blade.y,blade.z,blade.x+step,blade.y,blade.z+step,blade.x+.045*rnd(),blade.y+h,blade.z+.046*(rnd()-.5))
    for(let j=0;j<3;j++){
      const k=j===2?light*1.67:light*.83
      dyed.push(.138*k,.198*k,.058*k)
      norm.push(.06,.964,.21)
    }
  }
  const fg=new T.BufferGeometry()
  fg.setAttribute('position',new T.Float32BufferAttribute(grass,3))
  fg.setAttribute('color',new T.Float32BufferAttribute(dyed,3))
  fg.setAttribute('normal',new T.Float32BufferAttribute(norm,3))
  const needles=finish(fg,new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:.81,emissive:0x191e0f}),'Windrow blades',false)
  needles.material.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal*=faceDirection;')}
  return ()=>{}
}

export { buildPitch }
