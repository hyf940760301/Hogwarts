// Integrate overlapping cubefaces at 2x linear sample rate. Inputs share
// center, time of day, focal scale and exposure. Output heading matches
// panorama.js: center pixel faces forward, positive longitude turns right.
const path=require('node:path'),fs=require('node:fs'),cp=require('node:child_process')
const dir=path.resolve(process.argv[2]||'spheres')
const {size:N,half,entries}=JSON.parse(fs.readFileSync(path.join(dir,'views.json')))
function run(args,input){
 const r=cp.spawnSync('ffmpeg',['-v','error','-y',...args],{input,maxBuffer:180000000})
 if(r.status!==0)throw Error(String(r.stderr))
 return r.stdout
}
function load(i){
 const f=path.join(dir,String(i).padStart(5,'0')+'.jpg')
 return run(['-i',f,'-f','rawvideo','-pix_fmt','rgb24','-'])
}
const W=8192,H=4096,L=N/(2*half),b=N*.5-.5
const C=new Float64Array(W),S=new Float64Array(W)
for(let i=0;i<W;i++){
 const a=((i+.5)/W-.5)*Math.PI*2
 C[i]=Math.cos(a);S[i]=Math.sin(a)
}
const smooth=t=>t<=0?0:t>=1?1:t*t*(3-2*t)
for(let k=0;k<entries.length;k++){
 const data=Buffer.alloc(W*H*3)
 const faces=Array.from({length:6},(_,j)=>load(j+6*k))
 let off=0,r,g,u,w,z,peak=0,errors=0,count=0
 function add(face,x,y,d){
   if(d<z*.907)return
   const m=smooth((d/z-.907)*10.77)
   const h=x/d*L+b,v=b-y/d*L,X=h|0,Y=v|0,U=h-X,V=v-Y
   const f=faces[face],i=(X+N*Y)*3,j=i+3*N
   const p=(1-U)*(1-V),q=U*(1-V),s=(1-U)*V,t=U*V
   const R=p*f[i]+q*f[i+3]+s*f[j]+t*f[j+3]
   const G=p*f[i+1]+q*f[i+4]+s*f[j+1]+t*f[j+4]
   const B=p*f[i+2]+q*f[i+5]+s*f[j+2]+t*f[j+5]
   if(w>.5&&m>.8){
    const delta=Math.abs(g/w-G)
    peak=Math.max(peak,delta);errors+=delta;count++
   }
   r+=m*R;g+=m*G;u+=m*B;w+=m
 }
 for(let j=0;j<H;j++){
    const lambda=(.5-(j+.5)/H)*Math.PI,up=Math.sin(lambda),side=Math.cos(lambda)
    for(let i=0;i<W;i++){
      const right=side*S[i],front=side*C[i]
      z=Math.max(Math.abs(up),Math.abs(right),Math.abs(front));r=g=u=w=0
      if(front>0)add(0,right,up,front);else add(2,-right,up,-front)
      if(right>0)add(1,-front,up,right);else add(3,front,up,-right)
      if(up>0)add(4,right,-front,up);else add(5,right,front,-up)
      data[off++]=r/w+.5;data[off++]=g/w+.5;data[off++]=u/w+.5
    }
 }
 const name=entries[k].file
 const grade="scale=4096:2048:flags=lanczos+accurate_rnd,format=gbrp,curves=r='0/0.012 0.11/0.079 0.31/0.291 0.63/0.636 1/1':g='0/0.016 0.11/0.092 0.31/0.309 0.63/0.648 1/0.998':b='0/0.021 0.11/0.096 0.31/0.308 0.63/0.614 1/0.951'"
 run(['-f','rawvideo','-s',W+'x'+H,'-pix_fmt','rgb24','-i','-','-frames:v','1','-vf',grade,'-pix_fmt','yuvj444p','-q:v','1',path.join(dir,name+'.jpg')],data)
 console.log(name,'overlap samples',count,'mean error',errors/count,'peak',peak)
}
