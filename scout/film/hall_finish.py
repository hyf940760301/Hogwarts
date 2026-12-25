"""Raise the Great Hall and initialise its animated four-dimensional weather mask.

From a fresh Blender process
  blender --background HBP_Study.blend --python-exit-code 1 -P hall_finish.py -- Hall-Preview.blend

The standalone command also installs the closed oak soffit over the hall. The same
apply_hall_finish(scene) function works on a merged Flight-Layout scene.
Coordinates are metric, after the original surfaces.HSET dimensional fit.
"""
import math
import sys
from pathlib import Path
import bpy
import numpy as np

UPPER={'C01','C02','C03','C28','C29','C30','C31','H03','H04','H06','H16','H17'}
REVISION='hall_vault_118'
DATUM=6.0
RISE=1.18

def coords(g):
    p=np.empty(len(g.vertices)*3,np.float32)
    g.vertices.foreach_get('co',p)
    return p.reshape(-1,3)

def repack_uv(g,code):
    """Preserve masonry course and grain sizes in metres after moving the ridge."""
    if not g.uv_layers.get('Masonry_m'):return
    metres={'stone':1.88,'ashlar':1.55,'stone2':2.32,'trim':2.07,'floor':2.8,'tile':3.9,
            'slate':2.82,'slate2':2.12,'oak':1.52,'wood':2.66,'walnut':1.83,
            'rock':8,'rock2':8,'rock3':8,'iron':.76,'bronze':.92,'gold':.64,'patina':.67,'silver':.49}
    names=[m.name.removeprefix('HBP / ').split('.')[0] for m in g.materials]
    indexes=np.empty(len(g.loops),'i')
    g.loops.foreach_get('vertex_index',indexes)
    materials=np.empty(len(g.polygons),'i');sizes=np.empty_like(materials)
    normals=np.empty(len(g.polygons)*3,'f')
    g.polygons.foreach_get('material_index',materials);g.polygons.foreach_get('loop_total',sizes)
    g.polygons.foreach_get('normal',normals)
    direction=np.repeat(np.abs(normals.reshape(-1,3)).argmax(1),sizes)
    slot=np.repeat(materials,sizes)
    x,y,z=coords(g)[indexes].T
    u=np.where(direction==0,y,x);v=np.where(direction==2,y,z)
    length=np.array([metres.get(n,2) for n in names])[slot]
    swap=np.array([n in ('oak','walnut','slate','slate2') for n in names])[slot]
    if code in ('H03','H04','H16'):swap&=(direction==2)
    uv=np.column_stack([np.where(swap,v,u)/length,np.where(swap,-u,v)/length])
    g.uv_layers['Masonry_m'].data.foreach_set('uv',uv.astype('f').ravel())

def colour_ramp(node,stops):
    r=node.color_ramp;r.interpolation='EASE'
    r.elements.remove(r.elements[1])
    for idx,(position,colour) in enumerate(stops):
        e=r.elements.new(position) if idx else r.elements[0]
        e.position=position;e.color=(*colour,1)

def wind_channel(socket,start,end):
    socket.default_value=start;socket.keyframe_insert('default_value',frame=1)
    socket.default_value=end;socket.keyframe_insert('default_value',frame=7200)

def storm(material):
    """Project cloud decks by sight line, across both halves of the pitched roof."""
    material.diffuse_color=(.094,.229,.387,1)
    tree=material.node_tree
    n=tree.nodes;n.clear();link=tree.links.new
    def add(kind,x,y,text):
        a=n.new('ShaderNode'+kind);a.location=(x,y);a.label=text
        return a
    def socket(a,b):
        if hasattr(a,'is_output'):link(a,b)
        else:b.default_value=a
    def scalar(op,x,y,a,b,text=''):
        p=add('Math',x,y,text);p.operation=op
        socket(a,p.inputs[0]);socket(b,p.inputs[1]);return p.outputs[0]
    def vector(op,x,y,a,b,text=''):
        p=add('VectorMath',x,y,text);p.operation=op
        socket(a,p.inputs[0]);socket(b,p.inputs['Scale'] if op=='SCALE' else p.inputs[1])
        return p.outputs[0]
    world=add('NewGeometry',-2590,585,'Vault intersection')
    camera=add('VectorTransform',-2600,229,'Eye, world metres')
    camera.vector_type='POINT';camera.convert_from='CAMERA';camera.convert_to='WORLD'
    camera.inputs['Vector'].default_value=(0,0,0)
    ray=vector('SUBTRACT',-2350,517,world.outputs['Position'],camera.outputs[0],'View ray')
    split=add('SeparateXYZ',-2187,297,'Ray height');link(ray,split.inputs[0])
    eye=add('SeparateXYZ',-2340,23,'Eye level');link(camera.outputs[0],eye.inputs[0])
    dz=scalar('MAXIMUM',-1988,272,split.outputs[2],.3)
    alt=scalar('SUBTRACT',-1988,39,52.,eye.outputs[2],'Weather deck at 52 m')
    fac=scalar('DIVIDE',-1794,241,alt,dz)
    dir=vector('SCALE',-1606,503,ray,fac)
    uv=vector('ADD',-1393,456,dir,camera.outputs[0],'Continuous horizontal coordinates')
    # Two independent wind velocities prevent the billows moving in lockstep.
    def layer(loc,y,scale,octaves,velocity,w0,rate,label):
        mapping=add('Mapping',-1155,y,label+' / advection')
        mapping.vector_type='POINT';link(uv,mapping.inputs['Vector'])
        mapping.inputs['Scale'].default_value=(.76,1.08,1)
        wind_channel(mapping.inputs['Location'],loc,tuple(v+d*120 for v,d in zip(loc,velocity)))
        weather=add('TexNoise',-917,y,label+' / 4D')
        weather.noise_dimensions='4D'
        link(mapping.outputs[0],weather.inputs['Vector'])
        weather.inputs['Scale'].default_value=scale
        weather.inputs['Detail'].default_value=octaves
        weather.inputs['Roughness'].default_value=.585
        weather.inputs['Distortion'].default_value=.39
        wind_channel(weather.inputs['W'],w0,w0+rate*120)
        return weather.outputs['Fac']
    base=layer((7.,0.,0.),721,.0475,6.,(-1.32,-.61,0.),.76,.017,'Heavy rain bank')
    thin=layer((-4.,-13.,4.),150,.119,5.,(-2.07,-.69,0.),1.53,.029,'Scud')
    upper=scalar('MULTIPLY',-685,649,base,.77)
    lower=scalar('MULTIPLY',-685,271,thin,.23)
    bank=scalar('ADD',-489,570,upper,lower,'Combined density')
    colours=add('ValToRGB',-285,582,'Blue slate, steel and silver-grey')
    colours.width=292
    colour_ramp(colours,[
        (.27,(.006,.014,.040)),(.393,(.013,.038,.081)),(.452,(.037,.090,.163)),
        (.487,(.092,.184,.274)),(.544,(.237,.393,.51)),(.61,(.57,.725,.794)),(.754,(.896,.925,.919))])
    link(bank,colours.inputs[0])
    # Keep the ceiling legible from the aisle without treating it as a giant softbox.
    rays=add('LightPath',-451,5,'Camera visibility')
    energy=scalar('MULTIPLY',-220,-2,rays.outputs['Is Camera Ray'],1.06)
    visible=scalar('ADD',-34,34,energy,.246,'Independent sky fill')
    em=add('Emission',151,494,'Transmitted storm light')
    link(colours.outputs[0],em.inputs[0]);link(visible,em.inputs[1])
    out=add('OutputMaterial',404,485,'Vault');link(em.outputs[0],out.inputs['Surface'])
    data=tree.animation_data
    if data and data.action:
        for curve in data.action.layers[0].strips[0].channelbag(data.action_slot).fcurves:
            for pt in curve.keyframe_points:pt.interpolation='LINEAR'

def candles(obj):
    # H14 was authored as contiguous 28-vertex wax bodies and 24-vertex flames.
    # Every vertex on one candle receives the same vertical translation.
    g=obj.data
    p=coords(g)
    if len(p)!=374*52:raise RuntimeError('Unexpected H14 topology')
    bodies=p.reshape(374,52,3)
    original=bodies[:,:,2].copy()
    floor=original.min(1)
    bodies[:,:,2]+=(2.12+.32*(floor-5.4))[:,None]
    assert np.max(np.abs(np.ptp(original,axis=1)-np.ptp(bodies[:,:,2],axis=1)))<.00001
    g.vertices.foreach_set('co',p.ravel())
    g.update()
    height=np.zeros_like(original)
    flame=bodies[:,28:,2]
    height[:,28:]=(flame-flame.min(1)[:,None])/np.ptp(flame,axis=1)[:,None]
    attr=g.attributes.new('Wick','FLOAT','POINT')
    attr.data.foreach_set('value',height.ravel())
    for i,mat in enumerate(g.materials):
        if mat.name.removeprefix('HBP / ')!='flame':continue
        local=mat.copy();local.name='Great Hall • floating candlelight';g.materials[i]=local
        tree=local.node_tree;n=tree.nodes;n.clear();link=tree.links.new
        wick=n.new('ShaderNodeAttribute');wick.attribute_name='Wick';wick.location=(-579,297)
        colours=n.new('ShaderNodeValToRGB');colours.location=(-331,334)
        colour_ramp(colours,[(0.,(.145,.067,.033)),(.24,(.94,.28,.034)),
             (.47,(1.,.62,.226)),(.74,(1.,.43,.078)),(1.,(.54,.148,.025))])
        link(wick.outputs['Fac'],colours.inputs[0])
        em=n.new('ShaderNodeEmission');em.location=(41,278)
        link(colours.outputs[0],em.inputs[0]);em.inputs['Strength'].default_value=12.
        out=n.new('ShaderNodeOutputMaterial');out.location=(286,292)
        link(em.outputs[0],out.inputs['Surface'])
    print('H14 • 374 candles, wax to flame tip',p[:,2].min(),p[:,2].max(),flush=True)

def apply_hall_finish(scene):
    if scene.get(REVISION):return
    meshes={ob.name[:3]:ob for ob in scene.objects if ob.type=='MESH' and ob.name[:3] in UPPER|{'H14'}}
    if set(meshes)!=UPPER|{'H14'}:
        raise ValueError('Open HBP_Study or its combined layout before raising the hall')
    for code in sorted(UPPER):
        ob=meshes[code];g=ob.data
        if not ob.matrix_world.is_identity:raise ValueError('Expected world-space mesh '+ob.name)
        p=coords(g)
        z=p[:,2]
        z[z>DATUM]=DATUM+(z[z>DATUM]-DATUM)*RISE
        g.vertices.foreach_set('co',p.ravel());g.update()
        repack_uv(g,code)
        print(code,'maximum z',round(float(z.max()),4),flush=True)
    candles(meshes['H14'])
    vault=next(m for m in meshes['H17'].data.materials if m.name.removeprefix('HBP / ')=='skyvault')
    storm(vault)
    for lamp in scene.objects:
        if lamp.type!='LIGHT':continue
        if lamp.name.startswith(('Hall • leadlight','Great window')):
            lamp.location.z=DATUM+(lamp.location.z-DATUM)*RISE
        if lamp.name.startswith('Hall • candle bank'):
            # Retain a broad bounced fill at table level.
            lamp.location.z+=.54
            lamp.data.shadow_soft_size=1.97
            lamp.data.energy*=1.16
    scene[REVISION]=True
    scene['Great Hall / ridge']=25.4346
    scene['Great Hall / sky']='4D animated weather • use Rendered view or Cycles'
    scene.frame_set(scene.frame_current)

if __name__=='__main__':
    if '--' not in sys.argv or not bpy.app.background:
        raise ValueError('Run with Blender in background and a new .blend path after --')
    dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    if dest.suffix.lower()!='.blend' or dest.exists() or not bpy.data.filepath:
        raise ValueError('Select a fresh .blend file path for the raised copy')
    bpy.context.preferences.filepaths.save_version=0
    import runpy
    apply_hall_finish(bpy.context.scene)
    runpy.run_path(str(Path(__file__).resolve().with_name('hall_canopy.py')))['apply_canopy'](bpy.context.scene)
    bpy.context.scene.render.fps=60
    bpy.context.scene.render.fps_base=1
    bpy.context.scene.frame_end=7200
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True)
