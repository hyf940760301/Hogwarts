"""Install the solid oak soffit of the raised Great Hall and its animated weather inlay.

Apply after the raised structure in hall_finish.py. Animation stays in the
existing shader. No camera cuts or additional keyframe tracks are introduced.
"""
from pathlib import Path
from math import pi, sqrt, cos, sin
import bpy, sys

RIDGE=25.4346
PITCH=(25.4346-13.8302)/5.91
ROLL=sqrt(1+PITCH*PITCH)
REVISION='hall_closed_oak_soffit_04'

def colour(s,rgb):
    s.default_value=(*rgb,1.)

def wood_finish(m):
    """Continuous, opaque oak. The weather affects the painted surface only."""
    tr=m.node_tree
    nodes=tr.nodes
    link=tr.links.new
    def add(kind,pos,name):
        n=nodes.new('ShaderNode'+kind)
        n.location=pos;n.label=name
        return n
    def wire(a,b):
        if hasattr(a,'is_output'):link(a,b)
        else:b.default_value=a
    def scalar(op,x,y,a,b=0,label=''):
        t=add('Math',(x,y),label);t.operation=op
        wire(a,t.inputs[0]);wire(b,t.inputs[1]);return t.outputs[0]
    def vmath(op,x,y,a,b,label=''):
        t=add('VectorMath',(x,y),label);t.operation=op
        wire(a,t.inputs[0]);wire(b,t.inputs[1]);return t.outputs[0]
    def mixed(x,y,a,b,f,label):
        t=add('MixRGB',(x,y),label)
        wire(a,t.inputs[1]);wire(b,t.inputs[2]);wire(f,t.inputs[0]);return t.outputs[0]
    def ramp(x,y,fac,stops,label):
        t=add('ValToRGB',(x,y),label)
        t.width=250;r=t.color_ramp;r.interpolation='EASE'
        r.elements.remove(r.elements[1])
        for i,(u,rgb) in enumerate(stops):
            e=(r.elements.new(u) if i else r.elements[0])
            e.position=u;e.color=(*rgb,1)
        link(fac,t.inputs[0]);return t.outputs[0]
    def noise(x,y,p,freq,octaves,distortion,label):
        t=add('TexNoise',(x,y),label);t.noise_dimensions='3D'
        link(p,t.inputs['Vector'])
        t.inputs['Scale'].default_value=freq
        t.inputs['Detail'].default_value=octaves
        t.inputs['Distortion'].default_value=distortion
        t.inputs['Roughness'].default_value=.59
        return t.outputs['Fac']
    # The field is anchored to the timber in metres, including when the camera moves.
    p=next(n for n in nodes if n.type=='NEW_GEOMETRY').outputs['Position']
    offset=vmath('ADD',-2320,-505,p,(62,37,0),'Axis of the nave')
    flat=vmath('MULTIPLY',-2100,-505,offset,(1.,1.,0.),'Continuous across the ridge')
    axes=add('SeparateXYZ',(-1880,-830),'Offsets from centre')
    link(flat,axes.inputs[0])
    ell=vmath('MULTIPLY',-1840,-527,flat,(1/11.6,.5,0.),'23.2 by 4.0 m bounding box')
    rad=add('VectorMath',(-1600,-523),'Feathered weather');rad.operation='LENGTH'
    link(ell,rad.inputs[0])
    mask=add('MapRange',(-1370,-535),'Entirely oak past the ellipse')
    mask.interpolation_type='SMOOTHERSTEP';mask.clamp=True
    for v,k in zip([.36,1.,1.,0.],['From Min','From Max','To Min','To Max']):mask.inputs[k].default_value=v
    link(rad.outputs['Value'],mask.inputs['Value'])
    # The plank joints account for the pitch when measuring board width.
    run=scalar('ABSOLUTE',-1660,-840,axes.outputs[1])
    row=scalar('MULTIPLY',-1444,-845,run,ROLL/.235,'235 mm sawn planks')
    frac=scalar('FRACT',-1234,-855,row)
    mid=scalar('SUBTRACT',-1018,-844,frac,.5)
    dist=scalar('ABSOLUTE',-800,-842,mid)
    eased=add('MapRange',(-575,-818),'Recessed edge')
    eased.interpolation_type='SMOOTHERSTEP'
    for v,k in zip([.45,.5,1.,.05],['From Min','From Max','To Min','To Max']):eased.inputs[k].default_value=v
    link(dist,eased.inputs[0])
    idx=scalar('FLOOR',-1175,-1160,row)
    group=add('CombineXYZ',(-970,-1162),'Board variation')
    link(idx,group.inputs['Z'])
    grain=vmath('MULTIPLY',-1230,-1460,flat,(.36,11.3,.0),'Grain parallel to ridge')
    grain=vmath('ADD',-759,-1390,group.outputs[0],grain)
    coarse=noise(-480,-1210,grain,1.15,5.,1.26,'Fumed oak')
    fine=noise(-480,-1550,grain,8.24,3.,.19,'Open pores')
    grainval=mixed(-241,-1208,coarse,fine,.29,'Growth rings')
    board=ramp(8,-1230,grainval,[
        (.18,(.033,.014,.009)),(.402,(.078,.033,.015)),(.47,(.131,.061,.026)),
        (.532,(.178,.092,.046)),(.591,(.109,.051,.026)),(.729,(.245,.141,.073))],'Smoked oak and old wax')
    surface=vmath('MULTIPLY',324,-1143,board,eased.outputs[0],'Joint shadow')
    profile=scalar('MULTIPLY',263,-1572,grainval,eased.outputs[0])
    bump=add('Bump',(554,-1516),'Raised grain')
    bump.inputs['Strength'].default_value=.37
    bump.inputs['Distance'].default_value=.007
    link(profile,bump.inputs['Height'])
    # Keep the animated 4D wind and remap it to a calm painted weather effect.
    weather=next(n for n in nodes if n.label=='Combined density').outputs[0]
    for n in nodes:
        if n.type=='MAPPING':
            link(flat,n.inputs['Vector'])
            n.inputs['Scale'].default_value=(5.4,9.8,1.)
    ink=ramp(221,-53,weather,[
        (.30,(.005,.008,.012)),(.423,(.012,.020,.027)),(.484,(.021,.036,.047)),
        (.512,(.061,.095,.108)),(.551,(.136,.168,.181)),(.642,(.225,.245,.235)),(.751,(.289,.297,.27))],
        'Weather in slate, lead white and blue-grey')
    # The glow is softly modulated by wood grain, leaving real joints visible.
    tint=mixed(497,-278,surface,(.029,.04,.06,1.),mask.outputs[0],'Stained panels')
    velatura=scalar('MULTIPLY',211,-498,grainval,.48)
    velatura=scalar('ADD',442,-569,velatura,.83)
    velatura=scalar('MULTIPLY',641,-556,velatura,eased.outputs[0])
    ink=vmath('MULTIPLY',855,-443,ink,velatura,'Luminous pigment')
    patina=vmath('MULTIPLY',794,-751,surface,(.091,.118,.164),'Soft ambient bounce')
    sheen=mixed(1093,-377,patina,ink,mask.outputs[0],'Paint fused into the lining')
    bsdf=add('BsdfPrincipled',(1355,-302),'Opaque carved timber')
    link(tint,bsdf.inputs['Base Color']);link(sheen,bsdf.inputs['Emission Color'])
    bsdf.inputs['Roughness'].default_value=.68
    bsdf.inputs['Emission Strength'].default_value=1.
    link(bump.outputs[0],bsdf.inputs['Normal'])
    out=next(n for n in nodes if n.type=='OUTPUT_MATERIAL')
    out.location=(1670,-260);link(bsdf.outputs[0],out.inputs['Surface'])
    m.diffuse_color=(.12,.06,.03,1.)
    # Drop the superseded sky ray chain without touching animation on the wind.
    alive=set()
    def visit(n):
        if n in alive:return
        alive.add(n)
        for s in n.inputs:
            for l in s.links:visit(l.from_node)
    visit(out)
    for n in list(nodes):
        if n not in alive:nodes.remove(n)

def make_material(name,rgb,metalness,roughness,fill):
    mat=bpy.data.materials.new(name)
    if bpy.app.version<(5,0,0):mat.use_nodes=True
    a=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    colour(a.inputs['Base Color'],rgb);colour(a.inputs['Emission Color'],rgb)
    a.inputs['Emission Strength'].default_value=fill;a.inputs['Metallic'].default_value=metalness
    a.inputs['Roughness'].default_value=roughness
    mat.diffuse_color=(*rgb,1)
    return mat

def coffer(parent):
    # Coordinates in the sloping plane. Depth points down and toward the nave.
    verts=[];polys=[];slots=[]
    def pt(x,u,d):
        return (x,-37+sign*(u-PITCH*d)/ROLL,RIDGE-(PITCH*u+d)/ROLL)
    def face(vv,idx):
        polys.append(tuple(vv) if sign<0 else tuple(reversed(vv)));slots.append(idx)
    def mould(x0,x1,u0,u1,profile,slot):
        start=len(verts)
        for a,b,c in profile:
            verts.extend([pt(x0+a,u0+b,c),pt(x1-a,u0+b,c),pt(x1-a,u1-b,c),pt(x0+a,u1-b,c)])
        face([start+3,start+2,start+1,start],slot)
        for z in range(len(profile)-1):
            k=start+4*z
            for j in range(4):face((k+j,k+(j+1)%4,k+(j+1)%4+4,k+j+4),slot)
        k=start+4*(len(profile)-1);face((k,k+1,k+2,k+3),slot)
    def star(x,u,r,d,idx=1):
        k=len(verts)
        verts.append(pt(x,u,d+.049))
        for i in range(16):
            a=i*pi/8
            rr=r*(1. if i%4==0 else .67 if i%2==0 else .31)
            verts.append(pt(x+rr*cos(a),u+rr*sin(a),d))
        for i in range(16):face((k,k+1+i,k+1+(i+1)%16),idx)
    # Raised, bead-edged ribs share the centres of the main purlins.
    xp=[-62+n*1.186 for n in range(-15,16)]
    eaves=[.275,1.888,3.613,5.160,5.84]
    for sign in (-1,1):
        for a in eaves:
            u=a*ROLL
            for j in (-1,1):
                v=u+j*.192
                mould(-80.23,-43.77,v-.032,v+.032,[(0,0,.001),(0,.004,.060),(0,.015,.075)],0)
                mould(-80.20,-43.8,v-.007,v+.007,[(0,0,.075),(0,.002,.079)],1)
        for x in xp:
            if abs((x+62)/1.186%4)<.05:continue
            mould(x-.081,x+.081,.09,13.02,[(0,0,.007),(.012,0,.096),(.03,0,.119)],0)
            mould(x-.016,x+.016,.11,13.,[(0,0,.115),(.006,0,.132)],2)
        for j,(a,b) in enumerate(zip(xp[:-1],xp[1:])):
            for k,(u0,u1) in enumerate(zip(eaves[:-1],eaves[1:])):
                x=(a+b)*.5
                u=(u0+u1)*.5*ROLL
                if k==0 or (j%3==1 and k<3):
                    star(x,u,.158 if k==0 else .115,.014)
                if k==0:
                    for delta in (-.49,.49):star(x,u+delta,.045,.009)
        for x in xp[1:-1]:
            for a in eaves[1:4]:
                u=a*ROLL
                mould(x-.111,x+.111,u-.117,u+.117,
                   [(0,0,.158),(.008,.008,.232),(.029,.029,.266)],2)
                star(x,u,.083,.266)
    mesh=bpy.data.meshes.new('Oak mouldings and cast rosettes')
    mesh.from_pydata(verts,[],polys)
    mesh.update()
    trim=make_material('Canopy • burnished oak',(.098,.047,.021),.02,.55,.073)
    gilt=make_material('Canopy • worn gilt',(.558,.316,.098),.68,.43,.143)
    brass=make_material('Canopy • oxidised bronze',(.21,.092,.03),.53,.49,.089)
    for m in (trim,gilt,brass):mesh.materials.append(m)
    for f,s in zip(mesh.polygons,slots):f.material_index=s
    obj=bpy.data.objects.new('H18_Oak_Coffers_and_Bosses',mesh)
    parent.users_collection[0].objects.link(obj)
    return gilt

def apply_canopy(scene):
    if scene.get(REVISION):return
    if not scene.get('hall_vault_118'):raise ValueError('Raise the hall before installing the lining')
    roof=next(o for o in scene.objects if o.name.startswith('H17'))
    sky=next(m for m in roof.data.materials if m.name.startswith('HBP / skyvault'))
    wood_finish(sky)
    gilt=coffer(roof)
    for i,m in enumerate(roof.data.materials):
        if m.name.startswith('HBP / starlight'):roof.data.materials[i]=gilt
    # Fill the join at each verge and wall plate. The surface itself remains opaque.
    sky_ix=next(i for i,m in enumerate(roof.data.materials) if m==sky)
    for vi in sorted({v for f in roof.data.polygons if f.material_index==sky_ix for v in f.vertices}):
        v=roof.data.vertices[vi]
        v.co.x+=(-.21 if v.co.x<-62 else .21)
        if abs(v.co.y+37)>5.80:
            v.co.y+=(-.23 if v.co.y<-37 else .23)
            v.co.z-=.23*PITCH
    roof.data.update()
    for o in scene.objects:
        if o.type=='LIGHT' and o.name.startswith(('Great window','Hall • leadlight')):
            o.data.energy*=.90
            o.data.color=(.514,.660,.726)
        if o.name.startswith('C01_GreatHall'):
            for i,m in enumerate(o.data.materials):
                if m.name.removeprefix('HBP / ') not in ('amber','azure','ruby','stained','glass'):continue
                m=m.copy();o.data.materials[i]=m;m.name='Great Hall • leadlight '+m.name.removeprefix('HBP / ')
                for n in m.node_tree.nodes:
                    if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Strength'].default_value*=.57
                    if n.type=='EMISSION':n.inputs['Strength'].default_value*=.75
    # A broad, low-energy bounce lifts only the carved faces above the clerestory.
    for x in (-72.,-62.,-52.):
        lamp=bpy.data.lights.new('Clerestory • candle bounce','AREA')
        lamp.shape='RECTANGLE';lamp.size=7.;lamp.size_y=3.2
        lamp.energy=130.;lamp.color=(.945,.698,.436)
        unit=bpy.data.objects.new('Hall • reflected warmth',lamp)
        unit.location=(x,-37.,11.1);unit.rotation_euler.x=pi
        roof.users_collection[0].objects.link(unit)
    scene[REVISION]=True
    scene['Great Hall / sky']='Oak soffit • painted 4D wind, elliptical falloff, 23.2 by 4 m'
    scene.view_settings.exposure=-.135
    scene.frame_set(scene.frame_current)

if __name__=='__main__':
    path=Path(sys.argv[sys.argv.index('--')+1]).resolve()
    if path.exists() or path.suffix!='.blend':raise ValueError('Pass an unused .blend path')
    apply_canopy(bpy.context.scene)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,copy=True)
