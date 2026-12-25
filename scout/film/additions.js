// Pane spill, overhead amber sconces and cold window bounce, in wing-local metres.
function westLights(){
 const cyan=[.43,.83,1],warm=[1,.60,.29],gold=[1,.50,.16]
 const fixtures=[[[-51,5.75,3.2],780,cyan],[[-51,-5.75,3.3],570,cyan],[[-47,0,4.1],420,warm],[[-55,0,4.1],420,warm]]
 for(const x of [-46,-56])for(const y of [-4.8,4.8]) fixtures.push([[x,y,2.6],200,gold])
 fixtures.push([[-58,0,3.6],230,cyan])
 return fixtures
}
// Mineral bloom on joints, burnished highlights on hardwood, worn bands on fittings.
// Filter the fibres once they become smaller than a pixel in the flight.
function innerFinish({T,wing}){
 const treated=new Set()
 wing.traverse(o=>{
   if(!o.isMesh||!o.material?.isMeshStandardMaterial||treated.has(o.material))return
   const m=o.material,k=m.name
   treated.add(m)
   const brass=/^(bronze|patina|iron|gold|silver|lead)$/.test(k)
   const oak=/^(walnut|oak|wood|parquet|woodfloor|darkwood)$/.test(k)
   const stone=/^(stone2?|ashlar|tile|floor|trim|plaster|brick)$/.test(k)
   if(!brass&&!oak&&!stone)return
   const prev=m.onBeforeCompile,cache=m.customProgramCacheKey()
   m.customProgramCacheKey=()=>cache+'-recess-'+k
   m.onBeforeCompile=function(s,r){
     prev.call(this,s,r)
     s.vertexShader='varying vec3 matPoint;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n matPoint=position;')
     s.fragmentShader=`varying vec3 matPoint;
       float agedHash(vec2 p){
         vec3 p3=fract(p.xyx*.1031);p3+=dot(p3,p3.yzx+33.33);
         return fract((p3.x+p3.y)*p3.z);
       }
       float aged(vec2 v){
         vec2 p=floor(v),t=fract(v);t=t*t*(3.-2.*t);
         return mix(mix(agedHash(p),agedHash(p+vec2(1,0)),t.x),mix(agedHash(p+vec2(0,1)),agedHash(p+1.),t.x),t.y);
       }\n`+s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
       vec3 wp=matPoint;
       vec2 uvp=vec2(wp.x+wp.z*.795,wp.y+.134*wp.x-.054*wp.z);
       float knot=aged(uvp*1.61),cloud=aged(uvp*.493);
       float poreScale=max(.0001,length(fwidth(uvp)));
       float pit=mix(aged(uvp*73.),.5,smoothstep(.006,.016,poreScale));
       float patches=aged(uvp*vec2(7.,9.)+knot*1.55);
       ${oak?`
       float fibres=516.*uvp.y+7.2*patches+29.*knot+3.*sin(27.*uvp.y+4.*knot);
       float ring=sin(fibres)*(1.-smoothstep(.71,3.14,fwidth(fibres)));
       float shine=smoothstep(.31,.93,knot*.51+cloud*.49);
       diffuseColor.rgb*=(.772+.34*patches+.084*ring+.135*pit)*vec3(.952,1.,1.009);
       roughnessFactor=clamp(.69+.167*(pit-.5)-.223*shine,.405,.882);
       normal=normalize(normal+.048*ring*vec3(.67,.31,.16));
       `:brass?`
       float patina=smoothstep(.28,.79,.39*patches+.4*knot+.21*pit);
       diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.023,.048,.043),.415*patina);
       roughnessFactor=clamp(.36+.387*patina+.27*(pit-.5),.29,.929);
       metalnessFactor*=1.-.27*patina;
       `:`
       float line=min(abs(wp.y-5.4),abs(wp.y));
       float tide=(1.-smoothstep(.09,.67+.31*patches,line))*(.81-.38*pit);
       diffuseColor.rgb*=(.89+.183*patches+.112*(pit-.5))*(1.-.41*tide);
       roughnessFactor=clamp(roughnessFactor+.11*(pit-.5)-.12*tide,.4,.969);
       `}
       `)
   }
   m.needsUpdate=true
 })
}
export { westLights, innerFinish }
