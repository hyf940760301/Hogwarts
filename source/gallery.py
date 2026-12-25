"""Rebated picture mouldings and separate oil canvases. Coordinates in metres."""
from pathlib import Path
from kit import mesh,box
from collections import Counter

BASE=Path(__file__).resolve().parent.parent/'textures'/'gallery'
SEEN=Counter()
def choices(kind):
    files=sorted((BASE/kind).glob('*.jpg'))
    # Reserve the winter castle for the gallery overlook and separate pendants.
    if kind=='landscape':
        files=[p.with_name({'437549':'438373','438373':'437549'}.get(p.stem,p.stem)+'.jpg') for p in files]
    return files
def frame(x,y,z,w,h,s,seed):
    # Local loop order always starts at image lower left, seen from the room.
    def rect(inset,depth):
        a=w/2-inset;b=h/2-inset
        return [(x+s*dx,y+s*depth,z+dz) for dx,dz in ((a,-b),(-a,-b),(-a,b),(a,b))]
    # Outer shoulder, gilt ogee, concave cove and fillet, dark sight edge.
    # Mitered corners share vertices. Even the shallowest frame is fully backed.
    k=min(1.08,min(w,h)/1.32)
    wood='walnut' if seed%3 else 'oak'
    leaf='gold' if seed%4 else 'bronze'
    profile=[(-.012,-.023,wood),(-.012,.074,wood),(-.009,.086,'bronze'),
             (-.004,.091,leaf),(.002,.094,leaf),(.009,.091,'bronze'),
             (.014,.085,wood),(.021,.084,'bronze'),(.028,.105,'bronze'),
             (.036,.111,leaf),(.046,.113,leaf),(.054,.110,leaf),
             (.063,.099,'bronze'),(.064,.091,wood),(.072,.088,wood),
             (.084,.079,wood),(.097,.071,wood),(.108,.068,'bronze'),
             (.112,.073,leaf),(.116,.076,leaf),(.12,.076,leaf),
             (.124,.071,'bronze'),(.126,.065,'walnut'),(.129,.058,'walnut')]
    vv=[];ff=[];mm=[]
    for inset,depth,mat in profile:
        j=len(vv)
        vv.extend(rect(inset*k,depth))
        if j:
            for a in range(4):
                b=(a+1)%4
                ff.append((j+a-4,j+b-4,j+b,j+a));mm.append(mat)
    mesh(vv,ff,mm)
    box((x,y+s*.018,z),(w-.03,.076,h-.03),'wood')
    # Small repeating carved lozenges sit on the crest instead of flat brass bolts.
    for side in [-1,1]:
        for horizontal in [True,False]:
            span,axis=(w,h) if horizontal else (h,w)
            n=max(5,int((span-.10)/.061))
            for j in range(n):
                centre=(j-(n-1)*.5)*(span-.106*k)/n
                border=side*(axis*.5-.042*k)
                def pos(a,b,d):
                    u,v=centre+a,border+b
                    if not horizontal:u,v=v,u
                    return (x+u,y+s*d,z+v)
                ring=[pos(.023,0,.111),pos(0,.009*k,.111),pos(-.023,0,.111),pos(0,-.009*k,.111)]
                if (s>0)==horizontal:ring.reverse()
                mesh(ring+[pos(0,0,.117)],[(i,(i+1)%4,4) for i in range(4)],'gold' if j%5 else 'bronze')
    kind='landscape' if w>=h*.98 else 'portrait'
    files=choices(kind)
    if not files:raise ValueError(f'Missing {BASE/kind} originals')
    pic=files[SEEN[kind]%len(files)]
    SEEN[kind]+=1
    # The stretched canvas overlaps the rebate by 1 mm. No architecture UVs.
    mesh(rect(.128*k,.058),[(0,1,2,3)],'oil_'+pic.stem)

def paint(name):
    import bpy
    src=next(BASE.glob('*/'+name[4:]+'.jpg'))
    image=bpy.data.images.load(str(src),check_existing=True)
    if not image.size[0]:raise ValueError(src)
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    bs=nodes.get('Principled BSDF')
    tex=nodes.new('ShaderNodeTexImage');tex.location=(-540,330)
    tex.image=image;tex.extension='EXTEND'
    bs.inputs['Roughness'].default_value=.81
    bs.inputs['Specular IOR Level'].default_value=.19
    m.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    m['image_aspect']=image.size[0]/image.size[1]
    return m

def map_canvases(g,slots):
    if not any(m.startswith('oil_') for m in slots):return
    uv=g.uv_layers.active.data
    for f in g.polygons:
        i=f.material_index
        if not slots[i].startswith('oil_'):continue
        assert len(f.vertices)==4
        a,b,c,d=(g.vertices[j].co for j in f.vertices)
        ratio=(b-a).length/(c-b).length/g.materials[i]['image_aspect']
        # Preserve the work's aspect ratio and keep headroom in portrait crops.
        du,dv=min(1.,ratio),min(1.,1./ratio)
        x=(1-du)/2
        y=(1-dv)*(.76 if (b-a).length<(c-b).length else .5)
        for li,xy in zip(f.loop_indices,[(x,y),(x+du,y),(x+du,y+dv),(x,y+dv)]):
            uv[li].uv=xy
    g.update()
