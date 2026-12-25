const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),{chromium}=require('playwright-core')
const root=path.resolve(__dirname,'../..')
const dir=__dirname,args=process.argv.slice(2)
const w=+process.env.W||3840,h=+process.env.H||2160
const target=process.argv[2]
if(!target){console.error("Usage: node render.cjs OUTPUT_DIR");process.exit(2)}
const sub=path.resolve(target)
const read=x=>fs.readFileSync(path.join(root,'scout',x),'utf8')
const src=read('scout.js'),walk=read('walk.js')
const take=(s,start,end)=>s.slice(s.indexOf(start),s.indexOf(end,s.indexOf(start)))
const init=take(src,'function makeRenderer()','const clay=').replace("const hdr=atob($('env').textContent.trim());$('env').remove()","const hdr=''").replace("new HDRLoader().parse(buf.buffer)","new HDRLoader().parse(hdrData)").replace('controls.addEventListener(\'change\',invalidate)','').replace('renderer.setPixelRatio(Math.min(devicePixelRatio,budgetGPU?1:1.65))','renderer.setPixelRatio(1)')
const setup=take(src,'function setupMesh(){','function applyCut(){').replace('s.uniforms.uMist=mist;', 's.uniforms.uClock=clock;s.uniforms.uMist=mist;').replace('uniform float uMist;', 'uniform float uClock;uniform float uMist;').replace('grain(vLand*vec3(.21,.1,1.2))','grain(vLand*vec3(.21,.1,1.2)+vec3(0.,0.,uClock*.41))').replace('grain(vLand*vec3(.43,.11,2.03))','grain(vLand*vec3(.43,.11,2.03)+vec3(uClock*.22,0.,-uClock*.55))')
const chunk=[take(src,"import {HDRLoader}","const $=id"),read('interior.js').replace("import * as T from 'three'",''),take(src,"let renderer,camera","const width=36"),init.replace('antialias:true','antialias:false').replace('1536:3072','1536:4096'),setup.replace('256.*projectionMatrix','450.*projectionMatrix').replace('3.,80.','3.,176.').replace('g*.61','g*.42').replace('float extinction=mix(.000129,.00063','float extinction=mix(.000215,.00091').replace('outgoingLight=mix(uAir,outgoingLight,exp(-extinction*sightLine*uMist));',`
        vec3 vPath=vLand-cameraPosition;
        vec3 midway=mix(cameraPosition,vLand,.74);
        float banks=grain(midway*vec3(.022,.059,.017)+vec3(.072*uClock,0.,-.04*uClock));
        float layer=exp(-.059*abs(midway.y+32.))*smoothstep(4.,155.,sightLine);
        float beam=pow(max(0.,dot(normalize(vPath),normalize(vec3(-.90,.34,.26)))),5.);
        vec3 airColor=uAir+vec3(.063,.041,.025)*beam;
        float optical=extinction*sightLine*uMist+layer*(.016+.119*banks*banks);
        outgoingLight=mix(airColor,outgoingLight,exp(-optical));`),
 ...['paintings.js','deep.js','seventh.js','office.js','stable.js','additions.js','bath.js','hoard.js','egg.js','cabinet.js','birds.js','optics.js','river.js','fabric.js','vault.js','fit.js','north.js','field.js','hills.js','hearth.js','horology.js','live.js'].map(n=>fs.readFileSync(path.join(dir,n),'utf8').replace(/^export \{ .+$/gm,'')),fs.readFileSync(path.join(dir,'single.js'),'utf8').replace('/*wing*/',take(walk,'const materials=new Set()','schoolData=indexMeshes(wing)'))].join('\n')
const js=require('esbuild').buildSync({nodePaths:require.resolve.paths('three'),stdin:{contents:chunk,resolveDir:dir},bundle:true,format:'iife',write:false}).outputFiles[0].text
let t=0,n=0
const track=JSON.parse(fs.readFileSync(path.join(root,'reference/Flight-OneTake-Cameras.json'))).frames
const name=i=>path.join(sub,String(i).padStart(5,'0')+'.jpg')
fs.mkdirSync(sub,{recursive:true})
let queue=track
if(process.env.COUNT)queue=queue.slice(0,Number(process.env.COUNT))
if(process.env.PICK)queue=queue.filter(f=>process.env.PICK.split(',').map(Number).includes(f.i))
if(process.env.STEP)queue=queue.filter((f,i)=>i%+process.env.STEP===0||queue[i-1]?.id!==f.id||queue[i+1]?.id!==f.id)
let warm=-1
if(process.env.SKIP){
 const missing=queue.findIndex(x=>!fs.existsSync(name(x.i)))
 if(missing>0)warm=queue[missing-1].i
 queue=missing<0?[]:queue.slice(Math.max(0,missing-1),missing+(900))
}
if(!queue.length)process.exit()
const server=http.createServer((req,res)=>{
 const u=req.url.slice(1)
 if(u==='favicon.ico'){res.writeHead(204);res.end();return}
 if(!u)return res.end('<!doctype html><canvas id="c"></canvas><script src="script.js"></script>')
 if(u==='script.js'){res.setHeader('Content-Type','text/javascript');return res.end(js)}
 if(u==='queue')return res.end(JSON.stringify({w,h,queue,track,simple:!!process.env.BASIC}))
 if(/^frame-\d+$/.test(u)&&req.method==='POST'){
    const i=+u.slice(6);if(i===warm){n++;t=Date.now();req.resume();res.end('warm');return}const stream=fs.createWriteStream(name(i)+'.part')
    req.pipe(stream).once('finish',()=>{fs.renameSync(name(i)+'.part',name(i));res.end('1')
      if(n++===0)t=Date.now()
      if(n<=3||n%48===0||n===queue.length)console.log('frame',i,'total',n,queue.length,'ms/frame',((Date.now()-t)/Math.max(1,n-1)).toFixed(1))
    });return
 }
 if(['assets/School.glb','assets/HBP.glb','assets/wing.json','textures/wasteland_clouds_puresky_2k.hdr'].includes(u))return fs.createReadStream(path.resolve(root,u)).pipe(res)
 res.writeHead(404);res.end()
})
server.listen(0,'127.0.0.1',async()=>{
 let b
 try{
 b=await chromium.launch({channel:'chrome',headless:true,args:['--ignore-gpu-blocklist','--enable-gpu','--use-gl=angle','--use-angle=metal','--disable-background-timer-throttling','--disable-renderer-backgrounding','--enable-unsafe-swiftshader']})
 const p=await b.newPage({viewport:{width:w,height:h}})
 let bad=''
 const cdp=await p.context().newCDPSession(p)
 await p.exposeFunction('shed',()=>cdp.send('HeapProfiler.collectGarbage'))
 p.on('pageerror',e=>console.error(e.stack));p.on('console',m=>{if(m.text().includes('Shader Error'))bad=m.text();if(!m.text().includes('favicon'))console.log(m.text().slice(0,2600))})
 await p.goto('http://127.0.0.1:'+server.address().port)
 await p.waitForFunction(()=>window.done||window.problem,null,{timeout:3600000})
 const e=await p.evaluate(()=>window.problem);if(e)throw Error(e)
 if(bad)throw Error(bad)
 if(n!==queue.length)throw Error('Missing frames '+n)
 }catch(e){console.error(e);process.exitCode=1}finally{
  const bailout=setTimeout(()=>process.exit(process.exitCode||0),6500)
  if(b)await b.close()
  server.closeAllConnections()
  server.close()
  clearTimeout(bailout);process.exit(process.exitCode||0)
 }
})
