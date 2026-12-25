import * as T from 'three'
// Pick real visible triangles, reporting Euclidean length as well as horizontal and vertical components.
export function meter({$,scene,camera,canvas,invalidate,toast,renderer},objects){
 const group=new T.Group(),ray=new T.Raycaster(),start=new T.Vector3()
 scene.add(group)
 let enabled=false,one=false,down
 const gold=new T.MeshBasicMaterial({color:0xffcc63,toneMapped:false}),ivory=new T.MeshBasicMaterial({color:0xfff7df,toneMapped:false})
 const rod=new T.CylinderGeometry(.035,.035,.1,10)
 const ruler=new T.Group()
 for(let i=0;i<17;i++){
   let stripe=new T.Mesh(rod,i%2?ivory:gold)
   stripe.position.y=i*.1+.05;ruler.add(stripe)
 }
 const base=new T.Mesh(new T.CylinderGeometry(.095,.109,.014,24),gold);base.position.y=.007;ruler.add(base)
 group.add(ruler)
 const line=new T.Line(new T.BufferGeometry(),new T.LineBasicMaterial({color:0xffda80,toneMapped:false,depthTest:false,transparent:true}))
 line.renderOrder=20;group.add(line)
 function cancel(){
    enabled=one=group.visible=false;down=null
    $('ruler').classList.remove('on');$('reading').hidden=true
 }
 function begin(){
    if(enabled){cancel();invalidate();return}
    enabled=true
    $('ruler').classList.add('on')
    $('reading').hidden=false
    $('reading').textContent='单击第一点放置 1.70 m 参照杆 · 每格 10 cm'
 }
 $('ruler').onclick=begin
 cancel()
 canvas.addEventListener('pointerdown',e=>{if(enabled)down=[e.clientX,e.clientY]})
 canvas.addEventListener('pointerup',e=>{
    if(!enabled||!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return
    const rect=canvas.getBoundingClientRect()
    ray.setFromCamera(new T.Vector2(2*(e.clientX-rect.left)/rect.width-1,1-2*(e.clientY-rect.top)/rect.height),camera)
    const hit=ray.intersectObjects(objects().filter(o=>o.visible&&o.layers.test(camera.layers)),false).find(h=>!renderer.clippingPlanes.some(p=>p.distanceToPoint(h.point)<0))
    if(!hit){toast('请点在可见的实体表面');return}
    if(!one){
       group.visible=true;ruler.position.copy(hit.point);start.copy(hit.point)
       line.visible=false;one=true
       $('reading').textContent='标杆 1.70 m · 起点标高 '+hit.point.y.toFixed(3)+' m · 单击终点'
    }else{
       const d=hit.point.clone().sub(start)
       line.geometry.dispose()
       line.geometry=new T.BufferGeometry().setFromPoints([start,hit.point])
       line.visible=true;one=false
       $('reading').textContent='直线 '+d.length().toFixed(3)+' m　水平 '+Math.hypot(d.x,d.z).toFixed(3)+' m　高差 '+d.y.toFixed(3)+' m'
    }
    invalidate()
 })
 return {cancel,begin}
}
