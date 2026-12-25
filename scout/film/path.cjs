// Station time, Blender world, azimuth, elevation, bank, lens for a 36mm gate.
const T=require('three'),fs=require('fs')
const vec=a=>new T.Vector3(...a),rad=Math.PI/180
const keys=[
[0,-152,-368,-34.25,63,7,-6,24],[2,-133,-302,-35.22,73,8,5,22],[4.8,-115,-201,-34.8,60,9,-7,20],[6.6,-64,-135,-27,72,21,9,18],[8.2,-41,-101,-1,88,12,12,18],[9.6,-29,-75,9,99,-9,5,18],[10.95,-29,-52,4.04,102,-5,2,18],
[11.82,-30.43,-43.57,3.15,117,-4,11,17],[12.49,-32.4,-39.5,2.78,149,-3,13,17],[13.32,-37,-37,2.5,175,0,3,18],[14.12,-42,-37,2.22,180,6,0,19],
[15.9,-54,-37.13,1.65,179,11,-1,21],[17.6,-64,-36.85,1.74,173,15,-3,19],[18.93,-70,-36,2.17,163,5,-2,18],[19.94,-73,-34.3,2.4,185,7,8,17.5],[20.88,-75,-34.4,2.8,229,14,14,17.5],[21.97,-75.5,-37,3.24,290,11,13,17.5],[23,-74,-39.4,3.04,343,7,8,17.5],[23.8,-70,-39.8,2.64,362,11,1,18],
[25,-60,-39,2.41,369,16,-3,18],[26,-50,-37.3,2,363,3,-2,18],[26.59,-44,-37,2.4,360,0,0,18],[27.42,-36,-37,2.65,14,1,7,18],[28,-31,-34.8,2.65,38,1,16,18],[28.5,-29,-31.4,2.21,37,1,-5,18],[28.97,-26,-28.7,2.13,21,-1,-10,18],
[29.97,-12,-25.58,1.97,13,1,-1,18],[30.85,6,-21.2,1.83,13,2,1,18],[32,30,-16,2.4,13,6,3,18],[32.4,37,-14.4,3,21,13,5,18],[33.06,45,-10,5,32,37,9,17.5],[33.75,50,-8,12,68,62,13,17.5],[34.58,53,-6,27,94,66,14,17.5],[35.4,54,-2,45,116,54,10,17.5],[36.27,53,2,57,124,27,4,17.5],[37.22,49,10,62.93,129,9,0,17.5],
[38.04,45.6,14.85,64.08,126,2,-3,16.5],[38.91,44.93,17.63,63.84,101,5,-8,16.5],[39.94,45.91,20.91,63.83,55,8,-6,16.5],[40.96,46.90,25.37,63.93,1,9,-8,16.5],[41.84,48.41,26.79,63.9,-56,11,-9,16.5],[42.69,49.48,26.36,63.78,-84,25,-5,16.5],
[43.69,49.47,23.41,65.17,-91,32,0,17],[44.6,49.45,20.42,67.34,-154,13,-9,17],[45.62,47.96,19.95,67.45,-191,13,-5,17],[46.57,45.88,20.82,67.51,191,21,2,17],[47.42,44.01,19.34,67.32,220,37,4,16.5],[48.44,41.46,19.84,67.6,206,27,-7,17],[49,39.84,20.54,68.31,173,9,-8,17],
[49.85,36,24.5,68.69,136,-7,-2,18],[51.35,25,44,56,85,-30,-10,19],[52.65,29,63,36,27,-35,-14,18],[53.59,35,69.25,28.01,10,-17,-7,17.5],[54.3,40.6,70.04,26.78,0,-5,0,17],[54.88,43.28,70.04,26.55,0,-5,0,16.5],
// The north school wing is walkable at elevations +19 and +24.40.
...[
[55.58,-2.1,27.04,7.32,4,-3,-3,16.5],[56.44,.03,26.8,7.15,-29,1,-9,16.5],[57.46,.57,24.85,6.97,-96,4,-7,16.5],[58.35,.02,22,7,-104,3,-3,17],
[59.36,-.64,18.24,7.23,-136,-4,-4,18.5],[60.38,-1.04,15.34,7.19,-169,-7,-2,21],[61.16,-.82,13.23,7.18,-169,-7,3,21],[62.15,-.27,10.67,7.12,-98,1,6,17],[62.9,0,8.15,7.09,-88,7,4,16.5],
[63.8,0,4.16,7.23,-75,10,4,17],[64.65,.14,1.22,7.5,-56,-6,10,17],[65.65,1.63,-1.46,6.12,-38,-43,9,17],[66.53,2.75,-1.92,3.48,13,-30,8,17],[67.65,5.04,-.32,1.84,13,-1,-5,17],[68.23,7.18,0,1.78,3,2,-3,17.5],
[69.71,14.46,.32,1.73,-4,5,-2,19.5],[70.73,18.17,.56,1.97,-27,1,-6,20],[71.63,19.83,.38,2.41,-68,-13,-10,18],[72.62,19.94,-.77,2.61,-127,-14,-10,17.5],[73.67,18.13,-1.06,2.51,-180,1,-5,18],[75.37,7.18,0,1.98,-180,4,1,19],[76.88,-3,0,1.71,180,5,0,20],[77.51,-7.14,0,1.69,180,7,1,18.7],
[78.1,-10.86,.09,1.76,171,14,-3,17.8],[78.94,-14.66,.31,1.98,164,21,-1.5,17.1],
[79.7,-18.36,.18,2.21,183,19,4,17.5],[80.14,-20.67,-.04,2.27,194,12,2,17.8],
[80.91,-25,0,1.97,178,3,-3,17],[81.97,-30,.35,1.84,166,-5,-3,17],[83.04,-35,.51,2.45,171,-9,4,18],[83.86,-40,.12,2.78,181,-5,2,18],[84.47,-43,0,2.64,169,-3,-3,17.5],
[84.88,-45.82,-.21,2.75,145,-9,-6,17.25],
[85.27,-48.38,-.31,2.86,120,-14,-5,17.5],
[85.66,-50.84,-.05,3.04,116,-11,1,17.25],
[86.11,-53.73,.19,3.27,145,1,7,17],
[86.47,-56.44,.08,3.47,171,8,6,17.25],
[86.78,-59,0,3.78,181,15,4,17.55]
].map(([t,x,y,z,...a])=>[t,x+48,y+43,z+19,...a]),
[87.09,-14.6,42.65,24.3,192,19,6,19],[87.83,-34,34,42,201,3,4,20],[88.54,-61,24,46,189,-23,-8,19],[89.11,-75,20.4,39.63,183,-27,-5,18],[89.53,-81,19.97,35.13,180,-12,1,17.5],[90.31,-86,19.97,33.77,193,-2,5,17.5],[91.48,-90.4,19.97,33.76,239,1,6,18.5],[92.5,-93.15,19.97,33.65,268,3,0,19],[93.36,-95.44,19.97,33.76,249,2,-4,18.5],[94.6,-98.44,19.97,33.83,193,2,-10,17.5],[95.24,-100.55,19.97,33.77,178,3,-4,18],
[96.21,-110,21,35,148,19,-10,19],[97.93,-139,62,63,130,0,-4,20],[100.46,-224,140,93,126,-19,-5,20],[102.26,-295,183,103,98,-39,-16,19],[103.98,-341,197,94,63,-38,-20,18],[105.22,-370,218,77,40,-39,-23,17.5],[106.02,-376,240,63,26,-45,-16,17.5],[106.92,-369.5,251,46,15,-45,-12,17.5],[107.77,-361,255,30.8,5,-27,-4,17.5],[108.06,-355.3,255,28.86,6,-18,-3,17.5],[108.61,-345,255,27.5,9,-21,-6,17.5],
[110.37,-309,261.5,10.3,-5,-11,-13,18],[111.35,-285,259,6.64,-19,2,3,18],[112.11,-268,250,7.44,-10,13,14,18],[113.58,-240,248,18.8,10,23,8,18],[114.61,-222,254.5,28.6,4,13,-3,18],[115.01,-214.1,255,28.86,-6,8,-9,19],[115.55,-205,254,30.5,-14,11,-15,19],[116.33,-198,245,41,-51,25,-17,18.5],[117.42,-191,229,53,-56,5,4,20],
[119.41,-175,188,74,-48,-10,8,22],[121.68,-133,128,104,-47,-21,5,22],[123.68,-72,80,124,-65,-36,-9,20],[126.08,-7,45,135,-100,-58,-15,20],[128.02,43,24,121,-148,-53,-17,20],[130.1,64,-16,89,-185,-28,-13,21],[132.45,51,-71,53,-222,-8,-10,22],[134.83,16,-118,38,-248,-3,-5,24],[137.39,-37,-161,29,-277,-1,-4,26],[140.48,-89,-199,25,-291,-1,-2,28],[144.2,-122,-222,26,-296,-2,0,31]]
// Non-linear shot budget. Keep time for the spatial turns and close fly-throughs.
const timing=[[0,0],[10.95,9.8],[14.12,12.95],[26.59,23.85],[33.06,28.70],[38.04,32.97],[49,43.57],[54.88,48.48],[62.9,56.70],[68.23,61.53],[75.37,68.24],[77.51,70.08],[80.91,75.45],[84.47,78.26],[86.78,82.71],[90.31,86.14],[95.24,91],[102.26,95.94],[108.06,100.32],[115.01,105.72],[117.42,107.77],[126.08,113.08],[137.39,118.02],[144.2,120]]
function map(t){let j=timing.findIndex(k=>k[0]>=t);if(j===0)return 0;let a=timing[j-1],b=timing[j];return a[1]+(t-a[0])*(b[1]-a[1])/(b[0]-a[0])}
let prev=keys[0][4]
for(let k of keys){
 k[0]=map(k[0]);while(k[4]-prev>180)k[4]-=360;while(k[4]-prev< -180)k[4]+=360;prev=k[4]
}
const path=new T.CatmullRomCurve3(keys.map(k=>vec(k.slice(1))),false,'centripetal')
const step=256
path.arcLengthDivisions=(keys.length-1)*step
const lens=path.getLengths(),distance=keys.map(([t],i)=>[t,lens[i*step]])
function get(q,t,k=1){
 if(t<=q[0][0])return q[0][k]
 if(t>=q.at(-1)[0])return q.at(-1)[k]
 const j=q.findIndex(a=>a[0]>=t),i=j-1
 const slope=n=>(q[n+1][k]-q[n][k])/(q[n+1][0]-q[n][0])
 const deriv=n=>{
   if(n===0)return slope(0)
   if(n===q.length-1)return slope(n-1)
   let a=slope(n-1),b=slope(n)
   return a*b<=0?0:2*a*b/(a+b)
 }
 const L=q[j][0]-q[i][0],u=(t-q[i][0])/L
 return q[i][k]*(1+2*u)*(1-u)**2+q[j][k]*u*u*(3-2*u)+L*u*(1-u)*((1-u)*deriv(i)-u*deriv(j))
}
// Flight time and distance are independent. Spreading a corner over the
// capture interval damps angular acceleration without cutting the corner.
const fps=60,n=fps*120,rate=120,lo=-4,hi=124,count=(hi-lo)*rate+1
const {smootherstep:smooth,lerp,clamp}=T.MathUtils
const samples=fn=>Array.from({length:count},(_,i)=>fn(lo+i/rate,i))
const band=(s,a,b,c,d)=>smooth(s,a,b)*(1-smooth(s,c,d))
const kerns=new Map()
function blur(arr,sigma){
 const key=Math.round(sigma*rate)
 if(!kerns.has(key)){
    let k=Math.ceil(key*4.8),w=Array.from({length:k+1},(_,j)=>Math.exp(-.5*(j/key)**2))
    const sum=w.reduce((a,b)=>a+b,0)*2-1
    kerns.set(key,w.map(x=>x/sum))
 }
 const w=kerns.get(key)
 return samples((_,i)=>{
   let z=w[0]*arr[i]
   for(let j=1;j<w.length;j++)z+=w[j]*(arr[Math.max(0,i-j)]+arr[Math.min(count-1,i+j)])
   return z
 })
}
const sample=(arr,t)=>{
 let u=clamp((t-lo)*rate,2,count-3),i=Math.floor(u),s=u-i
 const a=arr[i-1],b=arr[i],c=arr[i+1],d=arr[i+2]
 return b+.5*s*((c-a)+s*((2*a-5*b+4*c-d)+s*(3*(b-c)+d-a)))
}
const angles=keys.map(([t,x,y,z,...a])=>[t,...a])
const az=blur(samples(t=>get(angles,t,1)),.454)
const pitch=blur(samples(t=>get(angles,t,2)+44.7*band(t,12.59,15.70,16.00,18.56)+13.5*band(t,19.52,21.72,21.86,23.77)),.335)
const roll=blur(samples(t=>get(angles,t,3)),.529)
const lensmm=blur(samples(t=>lerp(get(angles,t,4),16.6,Math.max(band(t,12.59,15.78,15.89,18.56),band(t,19.52,21.72,21.86,23.77))*.80)),.59)
// Ease the gate speed, especially where an interior opens into the valley.
const total=lens.at(-1)
const arc=samples(t=>t<0?t*33:t>120?total+(t-120)*27:get(distance,t))
const fast=blur(arc,.255),wide=blur(arc,.515)
const travel=samples((t,i)=>lerp(fast[i],wide[i],Math.max(1-smooth(t,7,11),band(t,82.15,83.46,84.15,85.58),smooth(t,89.7,91.6))))
const trajectory=samples((t,i)=>{
 const a=travel[i]
 if(a<0)return path.getPointAt(0).addScaledVector(path.getTangentAt(0),a)
 if(a>total)return path.getPointAt(1).addScaledVector(path.getTangentAt(1),a-total)
 return path.getPointAt(a/total)
})
const xyz=['x','y','z'].map(c=>{
 const position=trajectory.map(p=>p[c])
 const close=blur(position,.15),free=blur(position,.234)
 return samples((t,i)=>lerp(close[i],free[i],Math.max(1-smooth(t,8,10),band(t,26,29,32,34),band(t,44.3,45.35,46.3,47.3),band(t,82.95,83.45,84.3,85.5),smooth(t,91.6,93.6))))
})
// Slow slightly when a pan and a rise coincide, then return the time on
// straighter runs. Use a broad residual to keep the audio landmarks aligned.
const derivative=a=>samples((t,i)=>(a[Math.min(count-1,i+1)]-a[Math.max(0,i-1)])*rate*.5)
const da=derivative(az),db=derivative(pitch)
const load=blur(samples((t,i)=>Math.hypot(da[i]*Math.cos(pitch[i]*rad),db[i])),.40)
const floor=blur(load,1.84)
const dilation=blur(samples((t,i)=>clamp(1+.0083*(load[i]-floor[i]),.87,1.24)),.31)
let sum=0
const times=samples((t,i)=>{
 if(t<=0)return 0
 if(t<=120)sum+=(dilation[i-1]+dilation[i])/(rate*2)
 return sum
})
const source=samples(t=>{
 const u=sum*t/120
 if(t<=0||t>=120)return t
 let a=0,b=count-1
 while(b-a>1){const m=(a+b)>>1;if(times[m]<u)a=m;else b=m}
 return lo+(a+(u-times[a])/(times[b]-times[a]))/rate
})
// Pre-bank into coordinated turns. Keep a level horizon during orbits
// and inside the doorways apart from optically modest planned leans.
const [vx,vy]=xyz.slice(0,2).map(a=>blur(derivative(a),.305))
const ax=derivative(vx),ay=derivative(vy)
const bank=blur(samples((t,i)=>{
 const lateral=(vx[i]*ay[i]-vy[i]*ax[i])/Math.max(3,Math.hypot(vx[i],vy[i]))
 return 14*Math.tanh(lateral/9)
}),.46)
const frames=[]
for(let i=0;i<n;i++){
 const actual=(i+.5)/fps
 const u=clamp((actual-1.43)/4.43,0,1)
 const slack=.743*(Math.max(0,1.43-actual)+4.43*(.5-u+u**3-.5*u**4))
 // Ease down through the western library; return the time over the field and orbit.
 const easeIntegral=(s,a,b)=>{const v=clamp((s-a)/(b-a),0,1);return Math.max(0,s-b)+(b-a)*(v**4*(2.5-3*v+v*v))}
 const drift=.604*(easeIntegral(actual,89.91,91.03)-easeIntegral(actual,93.05,94.24)-3.175*smooth(actual,94.24,119.5))
 const t=sample(source,actual+slack-drift),p=vec(xyz.map(q=>sample(q,t)))
 const dive=1-smooth(actual,1.45,5.88)
 p.z-=16.2*dive
 // Look down toward the cabinet lock as the iron doors part on the south side.
 // A compact, twice-continuously-differentiable envelope affects only the gaze.
 const gate=(a,b,u)=>{u=clamp((u-a)/(b-a),0,1);return u*u*u*(u*(u*6-15)+10)}
 const gaze=gate(71.93,74.43,actual)*(1-gate(74.29,76.36,actual))
 const yaw=(sample(az,t)+28.4*gaze)*rad,a=(sample(pitch,t)+6.1*band(actual,89.3,90.9,91.15,92.48)-20.5*band(actual,90.27,92.15,92.4,93.86)-16.2*gaze-7.9*band(actual,78.33,79.54,79.78,81.1)-10.2*(1.-smooth(actual,.07,2.3))+10.8*band(actual,1.2,3.6,3.88,5.78))*rad
 const world=new T.Vector3(Math.cos(yaw)*Math.cos(a),Math.sin(yaw)*Math.cos(a),Math.sin(a))
 const free=Math.max(1-smooth(t,10,12),band(t,24,25,33,35),band(t,42.35,44.35,46.35,48.35),band(t,82,82.9,84.3,86.4),band(t,90.8,91.6,107.6,112.6))
 const r=.74*sample(roll,t)+.18*clamp(sample(da,t+.22)*.265,-17,17)+(.10+.24*free)*sample(bank,t+.28),l=sample(lensmm,t)
 const room=band(t,12.03,13.81,23.15,24.6),tower=band(t,31.65,33.37,43.32,44.13),school=band(t,48.05,48.9,82.20,83.13),dial=band(t,86.01,86.97,91.72,92.25)
 const vecout=v=>v.toArray().map(n=>+n.toFixed(9))
 frames.push({i,id:'continuous',p:vecout(p),at:vecout(world.multiplyScalar(6).add(p)),lens:+l.toFixed(7),roll:+(r*(1-.91*band(actual,89.25,90.91,92.98,94.69))).toFixed(7),wing:school>.001,school,dial,room:+room.toFixed(6),tower:+tower.toFixed(6),light:0})
}
const data={width:3840,height:2160,fps,sensorWidth:36,space:'Blender world XYZ, Z up, metres',shots:[{id:'continuous',first:0,last:n-1}],frames}
fs.writeFileSync(process.argv[2]||'Flight-OneTake-Cameras.json',JSON.stringify(data))
console.log('Source length',path.getLength(),'pace',sum,'timing offset',Math.max(...source.map((v,i)=>Math.abs(v-i/rate-lo))))
