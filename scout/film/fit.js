// Cut the actual indexed GLTF triangles against a convex opening. New vertices
// carry UVs, baked AO, tangents and normals interpolated on each clipped edge.
function carve(T,g,box){
 const [x,X,y,Y,z,Z]=box,b=[x,X,z,Z,-Y,-y]
 if(!g.boundingBox)g.computeBoundingBox()
 const bb=g.boundingBox
 if(!bb.intersectsBox(new T.Box3(new T.Vector3(x,z,-Y),new T.Vector3(X,Z,-y))))return g
 const attrs=Object.values(g.attributes),pos=g.attributes.position.array,I=g.index.array
 let keep=[],added=[],count=g.attributes.position.count
 const axes=[0,0,1,1,2,2]
 for(let j=0;j<I.length;j+=3){
   const a=I[j],d=I[j+1],c=I[j+2]
   let skip=false,inside=true
   for(let k=0;k<3;k++){
     const u=pos[a*3+k],v=pos[d*3+k],w=pos[c*3+k],mn=Math.min(u,v,w),mx=Math.max(u,v,w)
     if(mx<b[2*k]||mn>b[2*k+1]){skip=true;break}
     if(mn<b[2*k]||mx>b[2*k+1])inside=false
   }
   if(skip){keep.push(a,d,c);continue}
   if(inside)continue
   let poly=[a,d,c].map(n=>[pos[n*3],pos[n*3+1],pos[n*3+2],+(n===a),+(n===d),+(n===c)])
   for(let k=0;k<6&&poly.length>=3;k++){
      const test=p=>(p[axes[k]]-b[k])*(k%2?-1:1)
      const remainder=[],off=[]
      let A=poly.at(-1),s=test(A)
      for(let B of poly){
        let t=test(B)
        if((s<0)!=(t<0)){
          let cut=A.map((v,r)=>v+(B[r]-v)*s/(s-t))
          remainder.push(cut);off.push(cut)
        }
        ;(t<0?off:remainder).push(B);A=B;s=t
      }
      if(off.length>=3){
        const base=count+added.length
        for(let p of off)added.push([a,d,c,...p.slice(3)])
        for(let m=1;m<off.length-1;m++)keep.push(base,base+m,base+m+1)
      }
      poly=remainder
   }
 }
 if(!added.length&&keep.length===I.length)return g
 const h=new T.BufferGeometry()
 for(let [key,attr] of Object.entries(g.attributes)){
   const n=attr.itemSize,ar=attr.array,arr=new ar.constructor((count+added.length)*n)
   arr.set(ar);let i=ar.length
   for(let [a,d,c,u,v,w] of added)for(let k=0;k<n;k++)arr[i++]=u*ar[a*n+k]+v*ar[d*n+k]+w*ar[c*n+k]
   h.setAttribute(key,new T.BufferAttribute(arr,n,attr.normalized))
 }
 h.setIndex(keep);h.computeBoundingBox();h.computeBoundingSphere();return h
}
function fitPart(T,g,code,annex=false){
 if(code.startsWith('C')){
   if(['C22','C23','C37','C21','C35'].includes(code)){
     for(let cut of [[5.05,72.94,35.12,50.88,18.92,25.22],[41.02,54.98,35.08,51.10,18.92,29.74],[41.03,54.97,50.8,65,24.3,29.75],[43.32,52.68,64.9,74.9,24.31,28.58],[-.5,6,41.65,44.35,19.1,23.04]])g=carve(T,g,cut)
   }
   if(['C15','C11','C13','C16','C37'].includes(code)){
      g=carve(T,g,[-100.8,-85.4,12,27.94,30,37.35])
      g=carve(T,g,[-85.48,-78.35,17.96,21.98,31.29,37])
   }
 }else if(code.startsWith('U1')){
   g=carve(T,g,[-25.5,-24.44,-1.27,1.27,.001,3.97])
 }else if(code==='R17')g=carve(T,g,[-9,-1,23,31,4,12])
 else if(code==='R02'||code==='R19')g=carve(T,g,[-6,-3.98,26.04,28.04,6.36,8.94])
 else if(code==='R08')g=carve(T,g,[-9,0,11,19,5.799,10])
 return g
}
function joinSchool(T,model,wing){
 const code=o=>(o.parent.name.match(/^[A-Z]\d\d/)||o.name.match(/^[A-Z]\d\d/)||[''])[0]
 model.traverse(o=>{if(o.isMesh&&code(o).startsWith('C'))o.geometry=fitPart(T,o.geometry,code(o))})
 if(!wing)return
 const addition=[]
 wing.traverse(o=>{
  if(!o.isMesh)return
  const key=code(o)
  o.geometry=fitPart(T,o.geometry,key)
  if(/^U1[012]$/.test(key)){const copy=o.clone();copy.position.x-=18;copy.name='Practice_'+key;addition.push(copy)}
  if(/^D0/.test(key))o.position.x-=18
 })
 wing.add(...addition);wing.position.set(48,19,-43);wing.updateMatrixWorld(true)
}

export { carve,fitPart,joinSchool }
