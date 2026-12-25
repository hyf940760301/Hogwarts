// Support the new T-shaped wing from the rock. Lead caps and dressed reveals
// are full sections: the camera can see both sides on the way into each bay.
function makeRanges({model,wing,T}){
 const parts={},mat={},mmap={}
 model.traverse(o=>{if(o.isMesh)mmap[o.material.name]=o.material})
 const batch=new T.Group();batch.name='North • study and practice bays';model.add(batch)
 function add(g,x,y,z,m,r=0,rz=0,ry=0){
   g.rotateX(r);g.rotateZ(rz);g.rotateY(ry);g.translate(x,z,-y)
   const b=parts[m]||={p:[],n:[],uv:[],i:[]},k=b.p.length/3
   const p=g.attributes.position,n=g.attributes.normal
   for(let j=0;j<p.count;j++){
     let a=p.getX(j),h=p.getY(j),d=p.getZ(j)
     b.p.push(a,h,d);b.n.push(n.getX(j),n.getY(j),n.getZ(j))
     b.uv.push((Math.abs(n.getX(j))>.5?d:a)*.349,(Math.abs(n.getY(j))>.65?d:h)*.349)
   }
   for(let j of g.index.array)b.i.push(j+k)
 }
 const box=(x,y,z,w,d,h,m='stone',r=0,rz=0,ry=0)=>add(new T.BoxGeometry(w,h,d),x,y,z,m,r,rz,ry)
 const cylinder=(x,y,z,a,b,h,m,n=24)=>add(new T.CylinderGeometry(b,a,h,n),x,y,z,m)
 function shaft(x,y,h,r){
   cylinder(x,y,h/2-1.1,r*1.06,r,h+2.2,'stone2')
   for(let q of [1,h*.47,h*.78,h-1.8,h-.62,h-.33,h])cylinder(x,y,q,r+.12,r+.15,.19,'trim')
   cylinder(x,y,h+r*1.54,r+.25,.035,r*3.08,'slate',28)
   cylinder(x,y,h+r*3.12,.11,.012,1.34,'bronze',12)
   for(let k=0;k<10;k++){
    let a=k*Math.PI/5
    box(x+r*Math.sin(a),y+r*Math.cos(a),h-3.09,.31,.072,1.49,k%6?'dark':'glass',0,0,-a)
   }
 }
 // Two masonry bases plus recessed intermediate levels
 box(48,61,9,14.72,19.32,30.72,'stone2')
 box(48,71,9,10.03,8.65,30.73,'stone2')
 box(-3,43,6.38,16.12,15.87,25.02,'stone2')
 box(13.44,43,6.38,17.14,16.15,25.02,'stone')
 for(let [x,y,w,d,top] of [[48,62.14,14.62,13.02,29.74],[48,70.04,9.98,10.32,28.66],[14.04,43,18.43,16.36,25.41],[-3,43,16.15,15.86,28.24]]){
    for(let a of [1.31,6.02,12.71,18.64,top-.16,top])box(x,y,a,w+.39,d+.42,.186,'ashlar')
    const angle=Math.atan2(6,w*.5)
    for(let j of [-1,1]){
      box(x+j*w*.25,y,top+2.98,Math.hypot(w*.5,6)+.29,d+.6,.27,'slate',0,-j*angle)
      for(let i=0;i<8;i++)box(x+j*w*i/16,y,top+6-.75*i,.084,d+.719,.099,'lead',0,-j*angle)
      for(let i=0;i<44;i++){
        let width=w*(1-i/44),height=.144
        box(x,y+j*(d/2-.064),top+i*.136,width,.25,height,'stone')
      }
    }
    box(x,y,top+6,.18,d+.72,.209,'lead')
    for(let j of [-1,1])for(let i of [-1,1]){
      const X=x+i*(w/2-.21),Y=y+j*(d/2-.31)
      shaft(X,Y,top+.7,1.24)
    }
    for(let j of [-1,1]){
     for(let u=-2;u<=2;u++){
       const yy=y+d*u/5.88,xx=x+j*(w*.5+.11)
       for(let h of [3.48,9.23,15.45,21.42,26.53]){
        if(h>top-1.4||y<50&&h>18&&u===0||j<0&&Math.abs(u)<1.6&&(y>70&&h>24||y<50&&h>18))continue
        box(xx,yy,h,.28,1.22,2.48,'ashlar')
        for(let q of [-1,1])box(xx+j*.15,yy+q*.224,h,.08,.382,2.18,(u+h)%3<.65?'lit':'glass')
        box(xx,yy,h-1.23,.49,1.47,.115,'trim')
        for(let q of [-1,1])box(xx,yy+q*.282,h+1.46,.29,.80,.142,'trim',q*.74)
       }
     }
    }
 }
 // Carved portals in the new openings.
 function jamb(x,y,z,w,h,d=.4){
   for(let side of [-1,1]){
     for(let k=0;k<8;k++)box(x,y+side*(w+.118),z+h*(k+.5)/8,d,.229,h/8-.009,k%3?'ashlar':'stone2')
     for(let s of [-1,1]){
       cylinder(x+s*d*.48,y+side*(w+.164),z+h/2,.082,.082,h,'trim',10)
       for(let dz of [.12,h-.12])cylinder(x+s*d*.48,y+side*(w+.164),z+dz,.145,.145,.211,'stone2')
     }
   }
   for(let k=0;k<20;k++){
     let a=(k+.5)*Math.PI/20
     box(x,y+(w+.121)*Math.cos(a),z+h+.72*w*Math.sin(a),d,.241,.151*w+.024,k%4?'ashlar':'trim',Math.atan2(.72*Math.sin(a),Math.cos(a)))
   }
   for(let k of [-1,1])if(k<0||x>0)box(x,y,z+(k>0?h:0),d+.29,2*w+.82,.112,'stone2')
 }
 jamb(43.09,70.04,25.36,1,2.58,.56);jamb(23.12,43,19.01,1.26,3.93,.48);jamb(5.12,43,19.01,1.26,3.93,.62)
 jamb(-11.09,43,19.02,2.32,6.55,.59)
 for(let y of [18.02,21.92])box(-82.12,y,32.13,7.27,.255,1.79,'ashlar')
 box(-82.12,19.97,31.34,7.36,4.17,.161,'stone2')
 // Brass bulkhead lamps light the tight return stair in the observatory.
 for(const [x,y,z] of [[47.25,27.29,64.48],[50.16,20.76,67.84],[47.18,21.41,64.72]]){
    cylinder(x,y,z,.116,.134,.363,'amber',8)
    cylinder(x,y,z,.063,.066,.284,'flame',8)
    for(let j of [-1,1]){
       cylinder(x,y,z+j*.19,.17,.17,.038,'bronze',12)
       cylinder(x,y,z+j*.252,j>0?.171:.054,j>0?.054:.171,.098,'iron',12)
       cylinder(x,y,z+j*.309,.023,.028,.061,'gold',8)
    }
    for(let j=0;j<6;j++)cylinder(x+.13*Math.cos(Math.PI*j/3),y+.13*Math.sin(Math.PI*j/3),z,.012,.012,.37,'iron',6)
    if(y>27)box(x,y+.12,z-.24,.055,.4,.043,'iron')
    else box(x+.124,y,z-.24,.42,.047,.062,'iron')
 }
 for(let [m,b] of Object.entries(parts)){
   const g=new T.BufferGeometry()
   for(let [name,ar,l] of [['position',b.p,3],['normal',b.n,3],['uv',b.uv,2]])g.setAttribute(name,new T.Float32BufferAttribute(ar,l))
   g.setIndex(b.i)
   const mesh=new T.Mesh(g,mmap[m]||mmap.stone)
   mesh.name='Range_'+m;mesh.castShadow=mesh.receiveShadow=true;batch.add(mesh)
 }
 return batch
}
