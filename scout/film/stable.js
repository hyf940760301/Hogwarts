// This scene uses conventional perspective depth. A pane is set 59–65 mm
// forward of the wall and some mullions sit only 20 mm forward of the pane.
// Keep resolution at 350 m close to 4 mm for the long lake approach.
// All positions below are in Three.js world coordinates (y is height).
function stableNear(camera,T,base=.069){
  const {x,y,z}=camera.position
  const ease=T.MathUtils.smootherstep
  const waterLimit=Math.max(base,.73*(y+36.8))
  const south=2.65*ease(z,83,282)
  const airborne=1.66*ease(y,77,119)
  const distant=1.9*ease(Math.hypot(x*.84,z),148,312)
  const pitchClearance=ease(Math.hypot(x+284,z+255),108,156)
  return Math.max(base,Math.min(waterLimit,Math.max(south,airborne,distant*pitchClearance)))
}
// Dampen unresolved glass texture in the far field. Keep the full colour and
// relief of stained panels at normal viewing distances. No time-dependent gain.
function stabilizeWindows({model,T}){
  const handled=new Set()
  model.traverse(o=>{
    const m=o.material
    if(!o.isMesh||!m||handled.has(m)||!['lit','stained','ruby','azure','amber','glass'].includes(m.name))return
    handled.add(m)
    const old=m.onBeforeCompile,key=m.customProgramCacheKey()
    m.customProgramCacheKey=()=>key+'-facade-'+m.name
    m.onBeforeCompile=function(s,r){
      old.call(this,s,r)
      s.fragmentShader=s.fragmentShader.replace(
        'totalEmissiveRadiance*=.38+.48*grain(vLand*.67)+.39*grain(vLand*4.);',
        `float glassPixel=max(length(dFdx(vLand)),length(dFdy(vLand)));
         float smallGrain=mix(grain(vLand*4.),.5,smoothstep(.068,.235,glassPixel));
         float broadGrain=mix(grain(vLand*.67),.5,smoothstep(.37,.95,glassPixel));
         totalEmissiveRadiance*=.38+.48*broadGrain+.39*smallGrain;`)
    }
    m.needsUpdate=true
  })
}
export { stableNear, stabilizeWindows }
