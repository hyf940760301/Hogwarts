"""02 • Material scale, object-independent course mapping, glTF material pack."""
import bpy, numpy as np, math, json, struct
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent/'textures'
S='medieval_blocks_03'
F='patterned_slate_tiles'
R='rock_face_03'
O='wood_table_001'
M='rusty_iron_02'
# atlas, metres per repeat, normal scale, sRGB grade (for the web), nominal roughness
TABLE={
 'stone':(S,1.88,.76,'e0e2d4',.78),'ashlar':(S,1.55,.65,'e9eade',.69),'stone2':(S,2.32,.92,'a4a99f',.84),
 'trim':(S,2.07,.42,'f8edd9',.69),'floor':(R,2.8,.38,'bcbdbb',.46),'tile':(R,3.9,.31,'c1c3b4',.54),
 'slate':('roof_3',2.82,.83,'626c76',.58),'slate2':('roof_3',2.12,.79,'69777f',.66),
 'oak':(O,1.52,.4,'f7dcc7',.42),'wood':('dark_planks',2.66,.34,'97826a',.55),'walnut':(O,1.83,.30,'bcb5ae',.44),
 'rock':(R,8,.94,'798285',.86),'rock2':(R,8,.93,'818784',.88),'rock3':(R,8,.98,'626967',.87),
 'iron':(M,.76,.31,'929eaf',.59),'bronze':(M,.92,.16,'e4b37c',.42),'gold':(M,.64,.096,'ffdb85',.33),
 'patina':(M,.67,.31,'739e91',.59),'silver':(M,.49,.145,'ddd8ca',.34)}
# Scale the shell once. Chairs, tableware, candles and dais were authored directly in metres.
HSET=('C01','C02','C03','C28','C29','C30','H01','H02','H03','H04','H05','H06','H15','H16')
def transform(k,v):
    if k[:3] in HSET:
        return [(-62+(x+62)*36.576/42.4,-37+(y+37)*12.192/16.4,z*.82) for x,y,z in v]
    return v
def apply(g,key,slots):
    def arr(seq,attr,n=1,t=np.float32):
        a=np.empty(len(seq)*n,dtype=t);seq.foreach_get(attr,a)
        return a.reshape(-1,n) if n>1 else a
    if not any(m in TABLE for m in slots):return
    ids=arr(g.loops,'vertex_index',t=np.int32)
    xyz=arr(g.vertices,'co',3)[ids]
    count=arr(g.polygons,'loop_total',t=np.int32)
    idx=np.repeat(arr(g.polygons,'material_index',t=np.int32),count)
    norm=arr(g.polygons,'normal',3)
    face=np.repeat(np.argmax(abs(norm),axis=1),count)
    x,y,z=xyz.T
    # Dominant-axis box mapping. Horizontal courses have a shared vertical datum.
    u=np.where(face==0,y,x)
    v=np.where(face==2,y,z)
    # Use cylindrical coordinates for the drum, gnomon globe, and round turrets.
    if key.startswith(('A01','A03','A06','C06','C07','A09','A10','A07','A11')):
        cx,cy,rad=(47.,22.,6.1) if key.startswith('A01') else ((-53.,-10.,13.2) if key[0]=='C' else (42.75,17.75,3.94))
        angle=np.arctan2(y-cy,x-cx)
        start=np.repeat(angle[np.cumsum(count)-count],count)
        angle+=np.where(angle-start>np.pi,-np.pi*2,np.where(angle-start< -np.pi,np.pi*2,0))
        dist=np.hypot(x-cx,y-cy)
        if key.startswith(('A09','A10')):
            z0=69.355 if key.startswith('A09') else 65.898
            sel=np.array([m=='patina' for m in slots])[idx]
            u=np.where(sel,angle*.78,u)
            v=np.where(sel,np.arctan2(z-z0,dist)*.78,v)
        elif key.startswith(('A07','A11')):
            sel=(face==2)&np.array([m in ('wood','oak','walnut') for m in slots])[idx]
            u=np.where(sel,dist,u);v=np.where(sel,angle*3.66,v)
        else:
            mask=(face!=2)&(abs(dist-rad)<1.7)
            if key.startswith('A01'):mask&=y<cy
            u=np.where(mask,angle*rad,u)
    size=np.array([TABLE[m][1] if m in TABLE else 2 for m in slots])[idx]
    if key.startswith(('H07','H08','H09','H10','H12')):
        size=np.where(np.array([m in ('wood','oak','walnut') for m in slots])[idx],1.7,size)
    swap=np.array([m in ('oak','walnut','slate','slate2') for m in slots])[idx]
    if key.startswith(('H03','H04','H15','H16')):swap=swap&(face==2)
    coords=np.stack([np.where(swap,v,u)/size,np.where(swap,-u,v)/size],axis=-1).astype('f')
    uv=g.uv_layers.new(name='Masonry_m')
    uv.data.foreach_set('uv',coords.ravel())
    if key.startswith(('H07','H08','H09','H10','H12','A09','A10')):
        m=arr(g.polygons,'material_index',t=np.int32)
        smooth=np.array([a in ('bronze','gold','silver','patina') for a in slots])[m]&(count==4)&(abs(norm[:,2])<.93)
        if key.startswith(('A09','A10')):smooth=np.array([a=='patina' for a in slots])[m]&(count==4)
        g.polygons.foreach_set('use_smooth',smooth)
def atlas(name,kind):
    return BASE/(name+'_'+{'albedo':'diff_2k','normal':'nor_gl_1k','rough':'rough_1k'}[kind]+'.jpg')
def pack_glb(path,material_names=None):
    """Append the project atlases without renumbering Blender's own textures.

    material_names constrains the post-pass to HBP proxies on an edited export.
    Keep any pre-existing per-channel map, its factors and its UV selection.
    """
    path=Path(path)
    raw=path.read_bytes()
    magic,version,size,n,label=struct.unpack_from('<4sIII4s',raw)
    if (magic,version,size,label)!=(b'glTF',2,len(raw),b'JSON'):
        raise ValueError('Not a glTF 2.0 binary')
    doc=json.loads(raw[20:n+20])
    nbin,marker=struct.unpack_from('<I4s',raw,20+n)
    if marker!=b'BIN\0' or nbin+n+28!=len(raw) or len(doc['buffers'])!=1:
        raise ValueError('Expected a single GLB binary payload')
    data=bytearray(memoryview(raw)[n+28:]);del raw
    if 'uri' in doc['buffers'][0] or any('uri' in im for im in doc.get('images',[])):
        raise ValueError('Only embedded GLB buffers and images can be published')
    tex={}
    sampler=len(doc.get('samplers',[]))
    def add(a,k):
        if (a,k) not in tex:
            if not tex:
                doc.setdefault('samplers',[]).append(dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987))
            fg=atlas(a,k);x=fg.read_bytes()
            if not x.startswith(b'\xff\xd8') or not x.endswith(b'\xff\xd9'):
                raise ValueError(f'Invalid JPEG: {fg}')
            data.extend(b'\0'*(-len(data)%4))
            doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(x)))
            data.extend(x)
            images=doc.setdefault('images',[])
            textures=doc.setdefault('textures',[])
            source=len(images)
            tex[a,k]=len(textures)
            images.append(dict(name=fg.stem,mimeType='image/jpeg',bufferView=len(doc['bufferViews'])-1))
            textures.append(dict(sampler=sampler,source=source))
        return dict(index=tex[a,k])
    for mat in doc.get('materials',[]):
        k=mat.get('name')
        if k not in TABLE or (material_names is not None and k not in material_names):continue
        a,scale,normal,c,r=TABLE[k]
        p=mat.setdefault('pbrMetallicRoughness',{})
        if a!=M and 'baseColorTexture' not in p:
            p['baseColorTexture']=add(a,'albedo')
            p['baseColorFactor']=[((int(c[j:j+2],16)/255+.055)/1.055)**2.4 for j in (0,2,4)]+[1.]
        if k not in ('oak','walnut') and 'metallicRoughnessTexture' not in p:
            p['metallicRoughnessTexture']=add(a,'rough')
            p['metallicFactor']=1. if a==M else 0.
            p['roughnessFactor']=min(1.,r*(1.24 if a==M else 1.34))
        if 'normalTexture' not in mat:
            mat['normalTexture']={**add(a,'normal'),'scale':normal}
    data.extend(b'\0'*(-len(data)%4))
    doc['buffers'][0]['byteLength']=len(data)
    h=json.dumps(doc,separators=(',',':')).encode();h+=b' '*(-len(h)%4)
    with path.open('wb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,28+len(data)+len(h),len(h),0x4e4f534a));f.write(h)
        f.write(struct.pack('<II',len(data),0x004e4942));f.write(data)
