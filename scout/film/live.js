function buildLive(){
 const updateBirds=corvids()
 const rootRotation=scene.backgroundRotation.y
 // Spatially decorrelate flames. Match the width of the wick to the base.
 for(const m of new Set(all.map(o=>o.material))){
   if(!['flame','starlight'].includes(m.name))continue
   const old=m.onBeforeCompile,key=m.customProgramCacheKey()
   m.customProgramCacheKey=()=>key+'-pulse-'+m.name
   m.onBeforeCompile=function(s,r){
      old.call(this,s,r)
      s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
        float phase=dot(floor(vLand*1.4),vec3(.73,1.73,2.1));
        totalEmissiveRadiance*=.985+.053*sin(phase+uClock*5.)+.045*cos(phase*.73+uClock*12.5);`)
   }
 }
 return function update(f,main){
   const t=f.i/60,bank=T.MathUtils.degToRad(f.roll)
   if(!main){updateBirds(f.id==='continuous'?{...f,id:t<22?'loch':t>108?'blue':'none',through:true}:f)

      scene.backgroundRotation.y=rootRotation+t*.00091
      if(t<31)for(let j=0;j<5;j++)lights[j].intensity=33*(1+.051*Math.sin(5.59*t+2.3*j)+.018*Math.cos(14.8*t+.82*j))
      return
   }
 }
}
