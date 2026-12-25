"""Read-only. Run from the project root with Blender in background on School.blend."""
import sys,json
from pathlib import Path
from collections import Counter
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent.parent
catalogue=json.loads((root/'textures/gallery/collection.json').read_text())
vs=[];faces=[];mats=[];art=[]
for ob in bpy.context.scene.objects:
    if ob.type!='MESH' or ob.name[0] not in 'SRU':continue
    g=ob.data
    coords=[ob.matrix_world@v.co for v in g.vertices]
    for f in g.polygons:
        mat=g.materials[f.material_index]
        if mat.name.startswith('oil_'):
            nodes=[n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE']
            assert len(nodes)==1 and nodes[0].image.packed_file and nodes[0].image.size[0]>0
            img=nodes[0].image
            assert Path(img.filepath).stem==mat.name[4:]
            uvs=[g.uv_layers.active.data[j].uv.copy() for j in f.loop_indices]
            corners=[coords[j] for j in f.vertices]
            a,b,c,d=corners
            u,v,w,t=uvs
            assert 0<=u.x<v.x<=1 and 0<=u.y<t.y<=1 and b.z==a.z and c.z>b.z
            aspect=(v.x-u.x)/(t.y-u.y)*img.size[0]/img.size[1]
            assert abs(aspect-(b-a).length/(c-b).length)<.0001
            art.append((corners,mat.name,len(faces)))
        faces.append([i+len(vs) for i in f.vertices])
        mats.append((ob.name,mat.name))
    vs.extend(coords)
tree=BVHTree.FromPolygons(vs,faces)
occurrences=Counter()
conflicts=Counter()
for (a,b,c,d),name,idx in art:
    n=(b-a).cross(d-a).normalized()
    center=(a+c)*.5
    assert (Vector((0,0,4))-center).dot(n)>0
    occurrences[name[4:]]+=1
    for i in range(25):
        for j in range(25):
            pt=a+(b-a)*(i+.5)/25+(d-a)*(j+.5)/25
            hit,_,face,dist=tree.ray_cast(pt+n*.1,-n,.12)
            if hit is None or face!=idx:
                conflicts[(name,mats[face] if hit else 'hole')]+=1
print('Paintings',len(art),'originals',len(occurrences),'rays',len(art)*625,'intersections',conflicts)
assert len(art)==67 and not conflicts
assert set(occurrences)=={row['id'] for row in catalogue}
assert all(row['isPublicDomain'] for row in catalogue)
if '--' in sys.argv:
    file=Path(sys.argv[sys.argv.index('--')+1])
    intro=f"""# 楼梯厅藏画与画框检查

在 `School.blend` 中找到 {len(art)} 幅独立画布，使用 {len(occurrences)} 件公版油画。所有画作均来自 [The Metropolitan Museum of Art](https://www.metmuseum.org/about-the-met/policies-and-documents/open-access)。使用馆藏网页尺寸原图，经 UV 取景保持比例。部分肖像在不同墙面复用。选画用于本次空间设计，不能据此推断电影原布景。

逐面确认法线朝向、纹理打包、画幅宽高比和取景方向。对每幅画取 25 × 25 个面内样点，在画面前方 10 厘米朝画布发射射线。合计 {len(art)*625:,} 个样点均先命中对应画布。检查包含墙、灯架、栏杆、斜撑及画框，未覆盖取样间隙、画框外缘和所有远视角。画作尺寸及来源另见[源数据](../textures/gallery/collection.json)。

|作品与馆藏链接|画家|原图宽 × 高|使用次数|
|---|---|---:|---:|
"""
    file.write_text(intro+''.join(f"|[{row['title']}]({row['url']})|{row['artist']}|{row['width']} × {row['height']}|{occurrences[row['id']]}|\n" for row in catalogue))
