// Film materials. Geometry in both exports is baked in glTF metres (X, Z, -Y).
// No frame callback: all motion, including shutter substeps, uses the film clock.
function enhanceSurfaces({model,wing,clock,T,renderer}){
  // A periodic, linear RGBA field. The two grain channels use independent
  // random values. Hardware mip filtering keeps the grain stable in flight.
  const n=256, data=new Uint8Array(n*n*4)
  let state=4711
  const rnd=()=>((state=(Math.imul(state,1664525)+1013904223)>>>0)>>>24)
  for(let i=0;i<data.length;i++)data[i]=rnd()
  const field=new T.DataTexture(data,n,n,T.RGBAFormat,T.UnsignedByteType)
  field.name='Stone and fibre detail'
  field.wrapS=field.wrapT=T.RepeatWrapping
  field.magFilter=T.LinearFilter
  field.minFilter=T.LinearMipmapLinearFilter
  field.generateMipmaps=true
  field.anisotropy=Math.min(2,renderer.capabilities.getMaxAnisotropy())
  field.needsUpdate=true

  // Reconstruct the same equal-arc stations as pitch.py. Classify the flags
  // before shading: colour boundaries split the GLB into separate primitives.
  function stations(){
    const len=[0],delta=2*Math.PI/4096
    for(let i=0;i<4096;i++){
      let a=(i+.5)*delta
      len.push(len[i]+Math.hypot(96*Math.sin(a),47*Math.cos(a))*delta)
    }
    return Array.from({length:24},(_,i)=>{
      let a=len.findIndex(v=>v>=len[4096]*i/24)*delta
      let b=Math.atan2(-Math.cos(a)/96,Math.sin(a)/47)
      let c=Math.cos(b),s=Math.sin(b),x=96*Math.cos(a)-284,y=47*Math.sin(a)+255
      let h=5+[32,25.6,38.4,32,44.8,32,38.4,32,44.8,32,38.4,25.6][i%12]
      const roof=i%3===0||[4,8,16,20].includes(i)
      const u=roof?3.68:5.04,v=roof?0:3.79
      return {x,y,c,s,h,px:x+u*c-v*s,py:y+u*s+v*c,pz:h+(roof?12.41:7.75)}
    })
  }
  const stadium=stations()
  const smooth=(v,a,b)=>T.MathUtils.smoothstep(v,a,b)
  function matchCloth(o){
    const pos=o.geometry.attributes.position
    const mask=new Float32Array(2*pos.count)
    for(let i=0;i<pos.count;i++){
      const x=pos.getX(i),y=-pos.getZ(i),z=pos.getY(i)
      let q,best=Infinity,flag=false
      for(const t of stadium){
        const r=(x-t.px)/.92
        if(r>=-.001&&r<7.3&&Math.abs(y-t.py-.42*r)<.51&&z>t.pz-2.65&&z<t.pz+.35){
          mask[i*2]=Math.min(1,Math.max(0,r)/5.9)
          flag=true;break
        }
        const d=(x-t.x)**2+(y-t.y)**2
        if(d<best){best=d;q=t}
      }
      if(flag)continue
      // Keep the pole, gallery shields, decorative trims and top seams fixed.
      const a=Math.abs((x-q.x)*q.c+(y-q.y)*q.s)
      const b=Math.abs((y-q.y)*q.c-(x-q.x)*q.s)
      mask[i*2+1]=smooth(q.h-z,2.45,14)*(1-smooth(Math.min(a,b),3.2,4.69))
    }
    o.geometry.setAttribute('loomWeight',new T.BufferAttribute(mask,2))
  }

  const motion={
    match:`
      float loomPhase=position.x*1.19-position.z*.6+position.y*1.53-loomTime*4.15;
      float loomWave=sin(loomPhase)+.29*sin(loomPhase*1.81-loomTime*1.3);
      float loomBreeze=sin(position.y*.61+position.x*.42-position.z*.37-loomTime*1.81);
      transformed+=loomWeight.x*vec3(.111*loomWave,.094*cos(loomPhase*.91),.254*loomWave);
      transformed+=loomWeight.y*vec3(.12*loomBreeze,.017*loomBreeze,-.067*loomBreeze);
    `,
    hall:`
      float loomFree=1.-smoothstep(3.25,10.65,position.y);
      float loomPhase=position.z*3.4+position.y*1.51-loomTime*1.42;
      transformed.x+=loomFree*(.027*sin(loomPhase)+.016*sin(loomPhase*.61+loomTime*1.86));
    `,
    wall:`
      float loomFree=1.-smoothstep(7.,9.71,position.y);
      transformed.z+=loomFree*.008*sin(position.x*5.4+position.y*2.5-loomTime*.93);
    `,
    canopy:`
      float loomH=position.y-5.4;
      float loomFree=(1.-smoothstep(.15,.41,loomH))+
          smoothstep(1.12,1.67,loomH)*(1.-smoothstep(1.73,2.19,loomH))*.57;
      float loomP=position.x*3.75+position.z*2.82+loomH*3.2;
      transformed.xz+=vec2(.009,.005)*loomFree*(sin(loomP-loomTime*1.27)+.26*sin(loomP*2.1+loomTime*1.8));
    `
  }
  // First-order inverse-transpose of the pennant deformation. Keep these
  // derivatives in object coordinates, before Three's double-sided correction.
  const pennantNormal=`
    vec3 lmWaveAxis=vec3(1.19,1.53,-.6);
    float lmWaveArg=dot(position,lmWaveAxis)-loomTime*4.15;
    float lmWaveDelta=cos(lmWaveArg)+.5249*cos(1.81*lmWaveArg-loomTime*1.3);
    vec3 lmSlope=vec3(.111*lmWaveDelta,-.08554*sin(.91*lmWaveArg),.254*lmWaveDelta);
    vec3 lmWindAxis=vec3(.42,.61,-.37);
    float lmWindArg=dot(position,lmWindAxis)-loomTime*1.81;
    objectNormal=normalize(objectNormal
      -loomWeight.x*lmWaveAxis*dot(objectNormal,lmSlope)
      -loomWeight.y*lmWindAxis*cos(lmWindArg)*dot(objectNormal,vec3(.12,.017,-.067)));
  `
  // Stable rest coordinates under wind. A pair of skewed projections avoids
  // flat colours on any axis-aligned elevation without extra texture sets.
  const stone=`
    vec3 lmP=loomRest;
    vec2 lmA=vec2(dot(lmP,vec3(.85,.07,.56)),dot(lmP,vec3(.04,1.,-.15)));
    vec2 lmB=vec2(dot(lmP,vec3(-.62,.28,.81)),dot(lmP,vec3(.61,.53,.36)));
    vec4 lmWash=texture2D(loomTex,lmA*vec2(.0061,.00086));
    vec4 lmLime=texture2D(loomTex,lmB*.022+lmWash.xy*.004);
    vec4 lmGrit=texture2D(loomTex,lmA*.339+lmB*.198);
    vec4 lmSand=texture2D(loomTex,lmB*1.96-lmA*.81);
    float lmVein=lmLime.z*.49+lmWash.r*.37+lmGrit.r*.14;
    float lmRun=smoothstep(.54,.82,lmVein);
    float lmBloom=smoothstep(.54,.87,lmWash.g*.4+lmLime.a*.37+lmGrit.b*.23);
    float lmFace=1.-smoothstep(9.,75.,length(vViewPosition));
    vec3 lmTinge=mix(vec3(.926,.986,1.039),vec3(1.096,1.021,.949),lmLime.g);
    lmTinge*=1.+.17*(lmWash.b-.5)+.24*(lmGrit.r-.5)+.27*(lmSand.a-.5);
    lmTinge*=mix(vec3(1.),vec3(.67,.737,.66),lmRun);
    lmTinge+=vec3(.159,.141,.104)*lmBloom;
    diffuseColor.rgb*=mix(vec3(1.),lmTinge,.46+.54*lmFace);
    roughnessFactor=clamp(roughnessFactor+.083*lmBloom-.089*lmRun+.12*(lmGrit.g-.5),.32,.98);
    vec3 lmGrad=(lmGrit.gba-.5)*.144+(lmSand.rgb-.5)*.23;
    normal=normalize(normal+mat3(viewMatrix)*lmGrad*lmFace);
  `

  // Filter each warp and weft separately in screen space. A shaded tangent
  // ripple and a view-dependent pile lobe share the original diffuse light.
  const weave=`
    vec2 lmUV=vec2(loomRest.x+.631*loomRest.z,loomRest.y+.347*loomRest.z-.227*loomRest.x);
    vec4 lmSlub=texture2D(loomTex,lmUV*.16);
    vec4 lmFuzz=texture2D(loomTex,lmUV*1.76);
    vec2 lmCycle=lmUV*vec2(476.,357.)+.25*lmSlub.xy;
    vec2 lmFilter=1.-smoothstep(vec2(.18),vec2(.6),fwidth(lmCycle));
    vec2 lmThread=sin(6.2831853*fract(lmCycle))*lmFilter;
    float lmNap=.64*(lmSlub.r-.5)+.36*(lmFuzz.a-.5);
    diffuseColor.rgb*=.998+.163*lmNap+.078*lmThread.x+.065*lmThread.y;
    vec3 lmTuft=vec3(lmThread,lmThread.x*.63+lmThread.y*.35)*.032+(lmFuzz.rgb-.5)*.091;
    normal=normalize(normal+mat3(viewMatrix)*lmTuft);
    roughnessFactor=clamp(roughnessFactor*.92+.07*lmNap,.57,.942);
    metalnessFactor=0.;
  `
  const sheen=`
    float lmFresnel=1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.);
    float lmRim=lmFresnel*lmFresnel*(.58+.42*lmFresnel);
    vec3 lmIllum=reflectedLight.directDiffuse+reflectedLight.indirectDiffuse;
    vec3 lmDye=sqrt(max(diffuseColor.rgb,vec3(.003)));
    vec3 lmSource=min(lmIllum/max(diffuseColor.rgb,vec3(.027)),vec3(1.8));
    reflectedLight.indirectSpecular+=lmSource*(lmDye+.082)*lmRim*loomPile*(.96+.19*lmNap);
  `
  const variants=new Map()
  function treat(o){
    if(!o.isMesh||!o.material?.isMeshStandardMaterial)return
    const from=o.material,k=from.name
    const id=(o.parent?.name.match(/^[A-Z]\d\d/)||o.name.match(/^[A-Z]\d\d/)||[])[0]
    const rock=/^(stone2?|trim|ashlar|rock[23]?|tile|floor)$/.test(k)
    let move='',silk=false,pile=.108
    if(!rock){
      if(id==='Q08'&&/^q(red|green|blue|black|cream|gold|silver)$/.test(k)){
        silk=true;move='match';matchCloth(o)
      }else if(id==='H06'&&/^(bronze|gold|wood|red|green|blue|wine)$/.test(k)){
        silk=!/^(bronze|gold|wood)$/.test(k);move='hall'
      }else if(id==='R05'){
        move='wall';silk=k!=='bronze'
      }else if(/^R1[34]$/.test(id)&&/^(velvet|tassel|linen|oxblood|wool)$/.test(k)){
        silk=true
        if(k==='velvet'||k==='tassel')move='canopy'
      }else if(id==='R09'&&/^(moss|oxblood|velvet)$/.test(k))silk=true
      else if(id==='R06'&&/^(cloth|green|wine|rug|rugtrim|qgold)$/.test(k))silk=true
      else return
      if(/^(velvet|moss|tassel)$/.test(k))pile=.176
      if(/^(rug|rugtrim|linen|wool)$/.test(k))pile=.063
    }
    // Never animate a shared "wine", "wood" or "red" elsewhere in the scene.
    const tag=[move,rock?'rock':silk?'silk':'trim'].join('/')
    const cache=from.uuid+'|'+tag
    let mat=variants.get(cache)
    if(!mat){
      const prev=from.onBeforeCompile,prevKey=from.customProgramCacheKey()
      mat=from.clone()
      mat.customProgramCacheKey=()=>prevKey+'|loom3/'+tag
      mat.onBeforeCompile=function(s,r){
        prev.call(this,s,r)
        if(silk||rock){
          s.uniforms.loomTex={value:field}
          s.uniforms.loomPile={value:pile}
          s.fragmentShader='uniform sampler2D loomTex; uniform float loomPile; varying vec3 loomRest;\n'+s.fragmentShader
          // Supersede the unfiltered preview thread term only; retain all other hooks.
          if(silk&&prevKey==='weave'){
            s.fragmentShader=s.fragmentShader.replace(/float thread=\.92[^;]+;/,'float thread=.98;')
              .replace('diffuseColor.rgb+=vec3(.055,.031,.018)','diffuseColor.rgb+=vec3(.012,.007,.004)')
              .replace('pow(1.-nap,4.)','pow(max(0.,1.-nap),4.)')
          }
          if(move==='match')s.fragmentShader=s.fragmentShader.replace('grain(vLand*1.28)','grain(loomRest*1.28)').replace('grain(vLand*14.)','grain(loomRest*14.)')
          const after=(slot,extra)=>{
            const line='#include <'+slot+'>'
            s.fragmentShader=s.fragmentShader.replace(line,line+'\n'+extra+'\n')
          }
          after('normal_fragment_maps',rock?stone:weave)
          if(silk)after('lights_fragment_end',sheen)
        }
        if(move)s.uniforms.loomTime=clock
        if(move==='match')s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n'+pennantNormal+'\n')
        s.vertexShader=(move?'uniform float loomTime;\n':'')+(move==='match'?'attribute vec2 loomWeight;\n':'')+
          (silk||rock?'varying vec3 loomRest;\n':'')+
          s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+
          (silk||rock?'loomRest=position;\n':'')+(motion[move]||'')+'\n')
      }
      variants.set(cache,mat)
    }
    o.material=mat
    if(o.orig===from)o.orig=mat
  }
  model.traverse(treat)
  if(wing)wing.traverse(treat)
}
