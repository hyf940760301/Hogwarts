// Enamelled diving reliquary. Local origin at equator, y is up.
// Four identical open-backed shells rotate on individual tangent hinge pins.
// No render callback, key hooks or audio: call tick with scene time in seconds.
function gildedEgg({T,wing,clock}){
  const {sin,cos,PI,sqrt}=Math,tau=2*PI,up=new T.Vector3(0,1,0)
  const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),group=(parent,name)=>{
    const g=new T.Group();g.name=name;parent.add(g);return g
  }
  const root=group(wing,'Bath • Gilded vessel')
  const rotor=group(root,'Crown and hinges')
  const wave={value:0},brilliance={value:0},time={value:0}
  const metal=new T.MeshStandardMaterial({
    vertexColors:true,name:'Bath / chased water gold',roughness:.261,metalness:.87,side:T.DoubleSide
  })
  const nacre=new T.MeshStandardMaterial({
    vertexColors:true,name:'Bath / nacre',roughness:.193,metalness:.24,side:T.DoubleSide
  })
  for(const m of [metal,nacre]){
    const gold=m===metal
    m.customProgramCacheKey=()=>gold?'gildedGold-V1':'gildedPearl-V1'
    m.onBeforeCompile=s=>{
      s.uniforms.eggLight=brilliance;s.uniforms.eggTime=time
      s.vertexShader='varying vec3 chased;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nchased=position;')
      s.fragmentShader='varying vec3 chased; uniform float eggLight, eggTime;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
        vec3 E=normalize(vViewPosition);
        float edge=1.-abs(dot(E,normal));
        float ripple=sin(104.*chased.y+7.*sin(chased.z*41.)+.14*sin(chased.y*812.));
        vec3 R=reflect(-E,normal);
        float bar=pow(max(.0,dot(R,normalize(vec3(-.55,.74,.38)))),12.);
        float band=exp(-22.*abs(R.y-.26))+.54*exp(-34.*abs(R.x+.62));
        ${gold?`
          roughnessFactor+=.026*ripple;
          totalEmissiveRadiance+=diffuseColor.rgb*(.218+.75*bar+band+.047*ripple);
          totalEmissiveRadiance+=vec3(.022,.122,.164)*eggLight*(.38+edge*.94);
        `:`
          vec3 sheen=.72+.28*cos(vec3(0.,2.,4.)+edge*5.4+ripple*.313+eggTime*.41);
          totalEmissiveRadiance+=diffuseColor.rgb*sheen*(.48+edge+.46*bar+eggLight*.64);
        `}`)
    }
  }
  const brass=0xd79328,light=0xffd477,copper=0x94501d,shadow=0x502b17,pearl=0xe8f2da,blue=0x299293
  const dot=new T.SphereGeometry(1,12,8)
  const q=new T.Quaternion(),mat=new T.Matrix4(),N=new T.Matrix3(),tmp=V()
  function batch(parent,offset=V()){
    const parts=[metal,nacre].map(m=>({p:[],n:[],rgb:[],id:[],m}))
    function add(g,c,p=V(),scale=V(1,1,1),rot=new T.Quaternion(),shell=false){
      const a=parts[+shell],count=a.p.length/3,pos=g.attributes.position,n=g.attributes.normal
      const color=new T.Color(c)
      mat.compose(p.clone().sub(offset),rot,scale);N.getNormalMatrix(mat)
      for(let i=0;i<pos.count;i++){
        tmp.fromBufferAttribute(pos,i).applyMatrix4(mat);a.p.push(tmp.x,tmp.y,tmp.z)
        tmp.fromBufferAttribute(n,i).applyMatrix3(N).normalize();a.n.push(tmp.x,tmp.y,tmp.z)
        a.rgb.push(color.r,color.g,color.b)
      }
      if(g.index)for(let i=0;i<g.index.count;i++)a.id.push(count+g.index.getX(i))
      else for(let i=0;i<pos.count;i++)a.id.push(count+i)
    }
    function tube(points,r,c=light,shell=false,steps=16){
      const curve=new T.CatmullRomCurve3(points)
      add(new T.TubeGeometry(curve,steps,r,6,false),c,V(),V(1,1,1),new T.Quaternion(),shell)
    }
    function bead(p,r,c=light,shell=false,stretch=1){add(dot,c,p,V(r,r*stretch,r),new T.Quaternion(),shell)}
    function close(){
      for(const a of parts){
        if(!a.id.length)continue
        const b=new T.BufferGeometry()
        for(let [key,data] of [['position',a.p],['normal',a.n],['color',a.rgb]])b.setAttribute(key,new T.Float32BufferAttribute(data,3))
        b.setIndex(a.id)
        const mesh=new T.Mesh(b,a.m)
        mesh.name=a.m.name;mesh.receiveShadow=true;mesh.castShadow=true;parent.add(mesh)
      }
    }
    return {add,tube,bead,close}
  }
  // Dished profiles. Longitude zero is the centreline of a single leaf.
  const h=.329,joint=-.607
  const radius=u=>.228*sqrt(Math.max(0,1-u*u))*(1-.177*u)
  function point(u,a,d=0){
    const r=radius(u)+d
    return V(r*sin(a),h*u,r*cos(a))
  }
  const pin=point(joint,0,.012)
  function sheet(u,v,a,b,taper,n=16,k=18){
    const p=[],ix=[]
    for(let j=0;j<=k;j++){
      const y=j/k
      for(let i=0;i<=n;i++){
        const x=i/n,U=u+(v-u)*y,A=a+(b-a)*x
        let pt=typeof taper==='function'?taper(x,y,U,A):point(U,A,taper)
        p.push(pt.x,pt.y,pt.z)
        if(!i||!j)continue
        let q=j*(n+1)+i
        ix.push(q-n-2,q-n-1,q,q-n-2,q,q-1)
      }
    }
    const g=new T.BufferGeometry()
    g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals()
    return g
  }
  const seq=(n,fn)=>Array.from({length:n+1},(_,i)=>fn(i/n))
  const shell=new T.Group(),work=batch(shell,pin)
  const bound=PI/4-.013
  work.add(sheet(joint,.9998,-bound,bound,0,32,42),brass)
  work.add(sheet(joint,.996,-bound,bound,-.008,20,30),copper)
  for(let sign of [-1,1]){
    work.tube(seq(22,t=>point(joint+1.601*t,sign*bound,.003)),.008,light,false,40)
    work.tube(seq(18,t=>point(joint+.12+1.34*t,sign*.676,.004)),.005,copper,false,33)
    // Embossed feather vanes follow the curved skin near the split.
    for(let j=0;j<11;j++){
      const base=-.468+j*.113
      const line=(t,d=.009)=>point(base+.186*t+.083*t*(1-t),sign*(.045+.537*t),d+.014*sin(t*PI))
      const g=sheet(0,1,0,1,(x,y)=>{
        const t=y,u=base+.186*t+(.083*t*(1-t))+.079*(x-.5)*sin(PI*t)
        return point(u,sign*(.045+.537*t),.005+.014*sin(PI*t)*sin(x*PI))
      },5,13)
      work.add(g,j%3===1?light:0xe7a845)
      work.tube(seq(9,t=>line(t)),.0036,j%2===0?light:brass,false,10)
    }
    for(let j=0;j<14;j++)work.bead(point(-.491+j*.089,.707*sign,.008),.0048,light)
  }
  for(const u of [-.546,-.504,.827])work.tube(seq(14,t=>point(u,(t*2-1)*bound,.008)),.0064,light)
  work.tube(seq(18,t=>point(-.554+1.54*t,0,.015)),.011,light,false,35)
  // Gilt cloisonné around a lozenge of mother-of-pearl.
  function oval(y,dy,a,d,c,ring){
    work.add(sheet(-1,1,-1,1,(x,b,U,A)=>point(y+dy*U,a*A*sqrt(Math.max(0,1-U*U)),d+.006*(1-U*U)*(1-A*A)),9,17),c,V(),V(1,1,1),new T.Quaternion(),true)
    work.tube(seq(32,t=>point(y+dy*cos(t*tau),a*sin(t*tau),d+.003)),.007,ring,false,42)
  }
  oval(.005,.291,.213,.033,blue,copper);oval(.005,.189,.124,.045,pearl,light)
  oval(.645,.149,.195,.027,blue,light)
  // The inside opens like the bowl of a shell, with ribs and lapis beads.
  for(let i=-3;i<=3;i++)work.tube(seq(11,t=>point(joint+.047+t*1.48,i*.192*(.76+.22*sin(PI*t)),-.012)),.005,light,false,24)
  for(let i=-3;i<=3;i++)work.bead(point(.65,i*.182,-.016),.009,blue,true)
  for(let s of [-1,1])work.bead(pin.clone().add(V(s*.053,0,0)),.018,light)
  work.tube([pin.clone().add(V(-.063,0,0)),pin.clone().add(V(.063,0,0))],.016,copper,false,4)
  work.close()
  const pivots=[]
  for(let i=0;i<4;i++){
    const mount=group(rotor,'Leaf '+(i+1))
    mount.rotation.y=i*PI/2
    const petal=shell.clone();petal.name='Hinge';petal.position.copy(pin);mount.add(petal);pivots.push(petal)
  }
  const base=batch(rotor)
  base.add(sheet(-1,joint,0,tau,0,52,24),brass)
  for(let j=0;j<4;j++)base.tube(seq(54,t=>point(joint-.015-.076*j,t*tau,.004)),.009,j===1?copper:light,false,66)
  for(let j=0;j<32;j++){
    let a=tau*j/32
    base.bead(point(-.76,a,.009),.015,j%2?light:blue,j%2===0)
  }
  base.bead(V(0,-.331,0),.051,light,false,.65)
  base.close()
  const sourceMat=new T.MeshStandardMaterial({name:'Bath / captive light',color:0x61afa6,metalness:.14,roughness:.19,emissive:0x4dd6ff,emissiveIntensity:.05})
  const source=new T.Mesh(new T.SphereGeometry(.121,28,19),sourceMat)
  source.name='Bath / blue heart';rotor.add(source)
  const cradle=batch(rotor)
  for(let i=0;i<6;i++){
    const a=tau*i/6
    cradle.tube(seq(14,t=>{
      const phi=a+t*.35,r=.033+.096*sin(t*1.79)
      return V(r*sin(phi),-.228+.186*t,r*cos(phi))
    }),.008,light)
  }
  cradle.close()
  // A real water pass after the solid vessel. Away from the vessel the
  // material stays fully opaque. Blue rings perturb the surface normal
  // and spread through the upper layer as the diving chamber opens.
  const water=wing.getObjectByName('Bath / plunge')?.material
  if(water){
    const before=water.onBeforeCompile,key=water.customProgramCacheKey()
    water.transparent=true;water.depthWrite=true;water.forceSinglePass=true
    water.customProgramCacheKey=()=>key+'-reliquary1'
    water.onBeforeCompile=function(s,r){
      before.call(this,s,r)
      s.uniforms.dive=wave;s.uniforms.lumen=brilliance;s.uniforms.diveTime=time
      s.fragmentShader='uniform float dive,lumen,diveTime;\n'+s.fragmentShader.replace(
        'vec3 nWorld=normalize',
        `vec2 rippleP=uvPool-vec2(.7,-2.4);
         float rippleD=length(rippleP);
         float phase=33.*rippleD-diveTime*8.65+.32*dh;
         float waveRadius=smoothstep(.03,.23,rippleD)*exp(-rippleD*1.42);
         slope+=dive*.087*waveRadius*cos(phase)*rippleP/max(.01,rippleD);
         vec3 nWorld=normalize`
      ).replace('#include <opaque_fragment>',`
          float bathFleck=smoothstep(.61,.99,sin(phase));
          float body=exp(-2.52*rippleD);
          float lightBreak=body*(1.26+.31*dh)+1.13*bathFleck*waveRadius;
          outgoingLight+=lumen*vec3(.035,.61,1.17)*lightBreak;
          diffuseColor.a=1.-dive*.67*(1.-smoothstep(.395,.866,rippleD+.46*dh))*(1.-fresnel*.45);
          #include <opaque_fragment>`)
    }
    water.needsUpdate=true
  }
  const ease=T.MathUtils.smootherstep
  let manual=false,target=false,last=0,at=0,from=0,amount=0
  function setOpen(flag){
    const next=!!flag
    if(!manual||target!==next){at=last;from=amount}
    manual=true;target=next
  }
  function tick(t=clock?.value||0){
    last=t;time.value=t
    const elapsed=manual?(t-at):t-78.51
    amount=manual?T.MathUtils.lerp(from,+target,ease(elapsed,0,1.42)):ease(elapsed,0,1.25)
    const dive=ease(amount,.0,.79)
    const open=ease(amount,.33,.981)
    wave.value=ease(dive,.24,.87)
    brilliance.value=ease(open,.07,.91)*(.92+.075*sin(5.86*t))
    root.position.set(-50.3,.73-.459*dive+.014*sin(3.025*t)*(1.-.5*dive),-2.4)
    rotor.rotation.y=.48+.42*amount+.136*sin(t*1.16)
    rotor.rotation.x=.042*cos(2.74*t);rotor.rotation.z=.047*sin(t*2.34)
    for(let i=0;i<pivots.length;i++)pivots[i].rotation.x=(1.23+sin(i*2.4)*.024)*open
    source.position.y=-.074+.055*open
    sourceMat.emissiveIntensity=.043+brilliance.value*3.68
  }
  // A setOpen before the first frame initializes a closed, interactive prop.
  tick(0)
  return {root,setOpen,toggle(){setOpen(!target)},tick,auto(){manual=false},get isOpen(){return manual?target:amount>.5}}
}
export { gildedEgg }
