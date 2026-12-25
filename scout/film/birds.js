// Distant, small, asymmetrical silhouette. Pairs of elbow and wrist joints
// alternate between flapping and gliding. Coordinates are metres.
function corvids(){
 const flock=new T.Group(), members=[],soft=new T.MeshBasicMaterial({color:0x3d4142,side:T.DoubleSide})
 function strip(ps){
    const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(ps.flat(),3))
    const tris=[];for(let j=0;j<ps.length-2;j++)tris.push(j,j+1,j+2)
    g.setIndex(tris);return new T.Mesh(g,soft)
 }
 for(let i=0;i<11;i++){
   const body=new T.Group(),bones=[]
   const torso=new T.Mesh(new T.SphereGeometry(.09,9,6),soft)
   torso.scale.set(2.2,1.,.85)
   const beak=torso.clone();beak.position.set(.166,.05,0);beak.scale.set(1.41,.58,.56)
   body.add(torso,beak,strip([[-.115,.03,-.04],[-.113,.03,.04],[-.34,.039,-.096],[-.34,.039,.096]]))
   for(const sign of [-1,1]){
     let wing=strip([[.08,.015,0],[-.112,.07,0],[.144,.04,sign*.28],[-.116,.07,sign*.28]])
     let hand=strip([[.144,0,0],[-.116,.03,0],[.074,.025,.162*sign],[-.151,.033,sign*.161],[-.06,-.02,sign*.303],[-.174,-.01,sign*.249]])
     wing.add(hand);hand.position.set(0,.04,sign*.28);body.add(wing);bones.push({wing,hand,sign})
   }
   body.scale.setScalar(.97+.23*Math.sin(i*11.5));members.push({body,bones,i});flock.add(body)
 }
 scene.add(flock)
 return f=>{
   const blue=f.id==='blue'
   flock.visible=f.id==='loch'||blue
   if(!flock.visible)return
   if(f.through){
     const fade=T.MathUtils.smootherstep
     soft.transparent=true
     soft.opacity=blue?fade(f.i/60,113,115.6):1-fade(f.i/60,5.9,8.25)
     soft.depthWrite=false
     if(soft.opacity<=.002){flock.visible=false;return}
   }
   soft.color.set(blue?0x26333c:0x444447)
   const t=blue?(f.i/60-115.6):f.i/60
   for(let {body,bones,i} of members){
     const p=i*2.35,beat=t*(16.59+Math.sin(2*p))+p,force=T.MathUtils.smoothstep(Math.sin(p+.984*t),-.9,.46)
     const x=t*(blue?-9.5:10.6)-i*(blue?-3.26:3.69)
     body.position.set((blue?-57:-139)+x,37+4.2*Math.cos(p*.31)+Math.sin(p+t*1.16)*1.15+.95*t-.07*Math.sin(beat)*force,111+5*Math.sin(p*.51)+8*Math.sin(p*.3+t*.53))
     body.rotation.set(.37*Math.cos(.53*t+p*.3),blue?Math.PI+.36*Math.cos(p*.3+t*.53):-.36*Math.cos(p*.3+t*.53),.06)
     for(let {wing,hand,sign} of bones){
       wing.rotation.x=-sign*(.167+.78*force*Math.sin(beat))
       hand.rotation.x=-sign*(-.226+.54*force*Math.sin(beat-1.15))
     }
   }
 }
}
