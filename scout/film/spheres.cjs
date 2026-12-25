// Render the four physical survey positions at one fixed instant per room.
// node spheres.cjs DEST [STUDIO_ROOT] then node sphere-map.cjs DEST
// The flight renderer and its GLTF/material pipeline remain unchanged on disk.
const fs=require('node:fs'),path=require('node:path')
const dest=path.resolve(process.argv[2]||'spheres')
const root=path.resolve(process.argv[3]||path.join(__dirname,'../..'))
const dir=path.join(root,'scout/film')
const entries=[
 {file:'05_Hoard',title:'有求必应屋',label:'ROOM OF REQUIREMENT',
  eye:[28.14,43.18,20.65],forward:[-3.84,-2.64,0],pitch:8,fov:78,
  looks:[['消失柜',[24.3,40.54,21.35],59],['浑天仪',[29.832,45.382,21.58],54],['藏物高架',[31.7,41.02,23.9],68]]},
 {file:'06_Bath',title:'级长盥洗室',label:"PREFECTS’ BATHROOM",
  eye:[3.20,41.41,20.65],forward:[-1,.30,0],pitch:2,fov:76,
  looks:[['海船彩窗',[-3,50.18,21.9],46],['金蛋',[-2.3,45.4,19.28],34],['拱顶',[-3,43,27.8],86]]},
 {file:'07_Study',title:'校长室',label:'HEADMASTER’S OFFICE',
  eye:[-104.8,20.25,33.48],forward:[-1,-.06,0],pitch:9,fov:77,
  looks:[['主桌与高拱',[-112.36,20.25,35.34],62],['冥想盆',[-107.68,19.55,33.06],42],['记忆瓶柜',[-109.52,17.98,33.64],56],['上层书廊',[-118.07,19.97,36.298],44]]},
 {file:'08_Loch',title:'黑湖水下',label:'BENEATH THE LOCH',
  eye:[-126.37,-252.14,-51.94],forward:[.18,1,0],pitch:5,fov:79,
  looks:[['岩床',[-125.49,-249.94,-55.24],72],['水草',[-121.8,-248.52,-51.28],65],['水面',[-121.03,-247.8,-37],78]]}
]
const size=2304, half=1.125
const minus=v=>v.map(x=>-x)
const frame=[]
for(let j=0;j<entries.length;j++){
 const v=entries[j],d=Math.hypot(...v.forward),F=v.forward.map(x=>x/d),R=[F[1],-F[0],0],U=[0,0,1]
 const sides=[[F,R,U],[R,minus(F),U],[minus(F),minus(R),U],[minus(R),F,U],[U,R,minus(F)],[minus(U),R,F]]
 for(let [D,X,Y] of sides){
    frame.push({id:'continuous',i:frame.length,tick:[74.4,79.76,91.63,1.46][j],p:v.eye,at:v.eye.map((n,k)=>n+6*D[k]),basis:[D,X,Y],up:Y,lens:18/half,roll:0,wing:j<2,room:0,tower:0,school:j<2?1:0,dial:0,light:0})
 }
}
fs.mkdirSync(dest,{recursive:true})
fs.writeFileSync(path.join(dest,'entries.json'),JSON.stringify(entries,null,2))
fs.writeFileSync(path.join(dest,'views.json'),JSON.stringify({entries,frame,size,half},null,2))
let src=fs.readFileSync(path.join(dir,'render.cjs'),'utf8')
function rewrite(before,after){
 if(!src.includes(before))throw Error('Flight renderer changed: '+before)
 src=src.replace(before,()=>after)
}
rewrite("const root=path.resolve(__dirname,'../..')","const root="+JSON.stringify(root))
rewrite("const target=process.argv[2]","const target="+JSON.stringify(dest))
src=src.replace(/^const w=.+$/m,'const w='+size+',h='+size)
src=src.slice(0,src.indexOf('let queue=track'))+'let warm=-1,queue='+JSON.stringify(frame)+'\n'+src.slice(src.indexOf('const server=http'))
if(!src.includes("'cabinet.js'"))rewrite("'hoard.js',","'hoard.js','cabinet.js',")
const film=fs.readFileSync(path.join(dir,'single.js'),'utf8')
const cab=film.includes('cabinetPair(')?'':';const portals=cabinetPair({T,wing,clock});portals.tick(74.4)'
rewrite("const js=require('esbuild')",`const planar=chunk
 .replace('const trove=buildHoard({T,wing,clock})','const trove=buildHoard({T,wing,clock})${cab}')
 .replace('f,t=i/60','f,t=f.tick')
 .replace('camera.lookAt(scenePoint(at))','camera.up.copy(scenePoint(f.up));camera.lookAt(scenePoint(at))')
 .replace('updateLive(f,false)','updateLive({...f,i:60*t},false)')
 .replace('updateLive(f,true)','updateLive({...f,i:60*t},true)')
 .replace(';updateHearth(f)',';updateHearth({...f,i:60*t})')
 .replace('optics(f,seen)','optics({...f,i:60*t},-10)')
 .replace(/u\\.blur\\.value=[^\\n]+/,'u.blur.value=0')
 .replace(/c\\*=1\\.013-[^;]+;/,'c*=.975;')
 .replace("canvas.toBlob(res,'image/jpeg',.981)","canvas.toBlob(res,'image/jpeg',1)")
if(!planar.includes('camera.up.copy(scenePoint(f.up))')||!planar.includes('f,t=f.tick'))throw Error('Unsupported flight script')
const js=require('esbuild')`)
rewrite('contents:chunk','contents:planar')
const req=require('node:module').createRequire(path.join(dir,'render.cjs'))
new Function('require','__dirname',src)(req,dir)
