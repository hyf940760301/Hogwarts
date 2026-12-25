"""HBP 02. Meter-space weathering, interior and exterior light rigs for Blender 5.3."""
import math,random,bpy,kit
from mathutils import Vector
from surfaces import BASE,TABLE,atlas,M
TINT=dict(patina='577064',gold='c5a063',bronze='886141',iron='444448',silver='a59884',glass='263537',stained='a4b7b4',azure='5a737b',amber='bb9560',ruby='814d3b',lake='172b2d',hill='323e3e',hill2='354043',hill3='404543',pine='172222',pine2='1e302a',pine3='27382f',turf='535841',turf2='65613a',turf3='3f4936',skyvault='294056',starlight='cde5fc',qgrass='59623b',qgrass2='647149',qchalk='dddbbf',qmud='776146',qred='743027',qgold='bc9243',qblue='32495e',qsilver='b2b5ab',qgreen='34584a',qblack='292828',qcream='e2cc9b')
GLOW=dict(flame=29,lit=1.72,stained=1.47,ruby=.45,azure=.9,amber=.48,skyvault=1,starlight=4.5)
METAL=dict(iron=.73,bronze=.8,gold=.88,lead=.55,silver=.83,patina=.55)
def rgb(c):return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
def node(N,t,x,y):
    n=N.new('ShaderNode'+t);n.location=x,y;return n
def put(L,t,s):
    if isinstance(s,bpy.types.NodeSocket):L(s,t)
    else:t.default_value=s
def material(k,pal,base=False):
    m=bpy.data.materials.new(k if base else 'HBP / '+k)
    m.use_nodes=True
    N=m.node_tree.nodes;L=m.node_tree.links.new
    b=N.get('Principled BSDF');b.location=(1040,340)
    out=N.get('Material Output');out.location=(1640,335)
    col=rgb(pal[k]);m.diffuse_color=col
    rough=TABLE[k][4] if k in TABLE else (.148 if k in ('lake','glass') else .82)
    def param(n,a):put(L,b.inputs[n],a)
    param('Base Color',col);param('Roughness',rough);param('Metallic',METAL.get(k,0.))
    if k in GLOW:
        param('Emission Color',col);param('Emission Strength',GLOW[k])
        if k in ('flame','starlight'):return m
    if base:return m
    if k not in METAL:param('Specular IOR Level',.172 if k in ('wood','oak','walnut','slate','slate2') else .29)
    geo=node(N,'NewGeometry',-2120,470)
    pos=geo.outputs['Position']
    def op(x,y,code,*args):
        a=node(N,'Math',x,y);a.operation=code
        for i,s in enumerate(args):put(L,a.inputs[i],s)
        return a.outputs[0]
    def mix(x,y,u,v,fac=1,mode='MULTIPLY'):
        a=node(N,'MixRGB',x,y);a.blend_type=mode
        for i,s in enumerate((fac,u,v)):put(L,a.inputs[i],s)
        return a.outputs[0]
    def noise(x,y,sc,stretch=None,depth=5):
        v=pos
        if stretch:
            d=node(N,'VectorMath',x-200,y);d.operation='MULTIPLY';d.inputs[1].default_value=stretch;L(pos,d.inputs[0]);v=d.outputs[0]
        t=node(N,'TexNoise',x,y);L(v,t.inputs[0]);t.inputs['Scale'].default_value=sc
        t.inputs['Detail'].default_value=depth;t.inputs['Roughness'].default_value=.66
        return t.outputs[0]
    def ramp(x,y,s,*pts):
        t=node(N,'ValToRGB',x,y);e=t.color_ramp.elements
        for i,(p,c) in enumerate(pts):
            a=e[i] if i<2 else e.new(p)
            a.position=p;a.color=rgb(c) if isinstance(c,str) else (c,c,c,1)
        L(s,t.inputs[0]);return t.outputs[0]
    def img(slot,y):
        n=node(N,'TexImage',-1210,y);n.image=bpy.data.images.load(str(atlas(name,slot)),check_existing=True)
        if slot!='albedo':n.image.colorspace_settings.name='Non-Color'
        return n.outputs[0]
    def bump(h,d,s,normal=None):
        a=node(N,'Bump',731,-278);L(h,a.inputs['Height']);a.inputs['Distance'].default_value=d;a.inputs['Strength'].default_value=s
        if normal:L(normal,a.inputs['Normal'])
        param('Normal',a.outputs[0])
    def stain(c,scale=.57,small=False):
        g=noise(-1650,1110,scale,(1.2,1.2,.195))
        gr=ramp(-1130,1130,g,(.25,.27),(.5,.88),(.72,1.26))
        c=mix(125,800,c,gr)
        if k in ('stone','ashlar','trim','stone2'):
            wear=noise(-1560,1490,.091,(2.6,2.6,.31))
            grade=ramp(-973,1470,wear,(.283,.44),(.46,.82),(.524,1.23),(.704,1.63))
            c=mix(-376,1091,c,grade)
        if not small:
            ao=node(N,'AmbientOcclusion',245,1170);ao.inputs['Distance'].default_value=.39;ao.samples=3
            c=mix(500,745,c,ao.outputs['Color'],.62)
        return c
    if k in TABLE:
        name,size,norm,c,r=TABLE[k]
        nm=node(N,'NormalMap',-628,-528);nm.inputs[0].default_value=norm;L(img('normal',-485),nm.inputs['Color'])
        param('Normal',nm.outputs[0]);rr=img('rough',-166)
        if name==M:
            # Flakes of exposed brass sit between oxidised recesses and fine handling wear.
            c0,c1,c2,c3,c4={
              'bronze':('1b2925','363831','785536','b78952','e4c88b'),
              'gold':('28332e','5e4a32','b18b50','dfbd79','ffe0a1'),
              'silver':('252726','605b4f','958c7a','c2bba9','ede5d1'),
              'iron':('100f0e','202425','3e4242','766951','99948a'),
              'patina':('25271d','25362e','365b51','62786a','aa8a57')}[k]
            coarse=noise(-1660,1020,4.3,(1,1,.65))
            pock=noise(-1660,515,39,depth=3)
            layer=op(-1332,730,'MULTIPLY_ADD',coarse,.71,op(-1430,423,'MULTIPLY',pock,.29))
            flake=op(-903,669,'MULTIPLY_ADD',rr,-.12,layer)
            c=ramp(-558,756,flake,(.24,c0),(.354,c1),(.413,c2),(.523,c3),(.64,c4))
            param('Base Color',c)
            val=ramp(-566,419,flake,(.23,min(.91,r+.28)),(.405,r+.046),(.535,r-.107),(.72,max(.16,r-.2)))
            param('Roughness',mix(170,100,val,rr,.24))
            param('Metallic',ramp(-551,82,flake,(.27,.13),(.44,METAL[k]),(.63,.94)))
            scratches=noise(-260,-459,244,(1,1,.125),2)
            bump(scratches,.00057,.21,nm.outputs[0])
        else:
            diff=img('albedo',205)
            sat=node(N,'HueSaturation',-900,245);sat.inputs['Saturation'].default_value=.08 if k.startswith('slate') else .68
            L(diff,sat.inputs['Color'])
            c=mix(-486,316,sat.outputs[0],rgb(c))
            w=k in ('wood','walnut','oak')
            param('Base Color',stain(c,1.1 if w else .61,small=k.startswith(('slate','rock'))))
            param('Roughness',op(106,22,'MULTIPLY_ADD',rr,.47,r-(.174 if w else .29)))
            micro=noise(-505,-871,78 if w else 191,(.12,2,1) if w else None,3)
            bump(micro,.00094 if w else .003,.22 if w else .37,nm.outputs[0])
    elif k in ('velvet','oxblood','linen','wool','tassel','moss','rug','rugtrim'):
        velvet=k in ('velvet','oxblood')
        pile=k in ('rug','rugtrim')
        dye=noise(-1520,1240,2.85,(1.65,1.65,.46) if velvet else (1,1,1),4)
        c=mix(-641,1121,col,ramp(-1075,1275,dye,(.18,.48),(.51,.96),(.78,1.31)))
        nap=noise(-1561,834,55 if pile else 112,(1.2,1.23,.38) if velvet else (1.5,.44,1),3)
        c=mix(-437,806,c,ramp(-1064,815,nap,(.26,.57),(.72,1.29)))
        ao=node(N,'AmbientOcclusion',80,956);ao.samples=3;ao.inputs['Distance'].default_value=.16
        param('Base Color',mix(385,779,c,ao.outputs['Color'],.54))
        param('Sheen Weight',.26 if velvet else .13)
        param('Sheen Roughness',.67 if velvet else .86)
        param('Sheen Tint',rgb('c79785' if velvet else 'e3d5bc'))
        param('Roughness',ramp(-392,297,nap,(.25,.69),(.74,.98)))
        param('Specular IOR Level',.095)
        wa=noise(-1421,-288,394 if velvet else 194,(.52,2.3,1),2)
        we=noise(-1421,-635,363 if velvet else 171,(2.3,.56,1.6),2)
        bump(op(212,-282,'ADD',wa,we),.00083 if velvet else .00155,.36)
    elif k in GLOW:
        t=noise(-1450,608,.23 if k=='skyvault' else 1.22)
        if k=='skyvault':c=ramp(-478,438,t,(.25,'070d17'),(.45,'182335'),(.59,'3d586c'),(.74,'778993'))
        else:
            c=mix(0,215,col,ramp(-740,635,t,(.28,.32),(.52,.74),(.7,1.3)))
            bump(noise(-504,-188,14),.018,.24)
        param('Emission Color',c);param('Base Color',c)
    elif k=='lake':
        param('IOR',1.333);param('Roughness',.112)
        n=noise(-874,-281,.29,(.52,3.1,1),4)
        bump(n,.243,.53)
        param('Roughness',ramp(-413,43,n,(.33,.046),(.68,.19)))
    else:
        land=k.startswith(('pine','hill','turf','qgrass','qmud'))
        fabric=k.startswith('q') or k in ('cloth','red','blue','green')
        a=noise(-1485,613,.097 if land else .95,(1.,1.,.38))
        c=mix(-196,492,col,ramp(-966,620,a,(.32,.24),(.49,.79),(.69,1.41)))
        param('Base Color',c)
        if fabric and not land:param('Sheen Weight',.18)
        if k!='dark':
            grain=noise(-924,-73,4.62 if land else 95,depth=3)
            bump(grain,.065 if land else .0016,.51 if land else .35)
    # Atmospheric perspective plus damp lowland haze. Physical surfaces remain clean in the foreground.
    camera=node(N,'CameraData',-219,-1272)
    d=camera.outputs['View Distance']
    def fit(x,y,v,lo,hi,a,b):
        t=node(N,'MapRange',x,y);L(v,t.inputs[0])
        for i,e in enumerate((lo,hi,a,b)):t.inputs[i+1].default_value=e
        return t.outputs[0]
    # Approximate integrated extinction along the camera-to-hit ray.
    # Sample the same three heights on ALL surfaces. No masks by object or material.
    # With an e-folding height of 18 m the effect falls off rapidly above the shore.
    h=node(N,'SeparateXYZ',-1400,-1610);L(pos,h.inputs[0])
    point=node(N,'VectorTransform',-1760,-1900);point.vector_type='POINT'
    point.convert_from='CAMERA';point.convert_to='WORLD';point.inputs['Vector'].default_value=(0,0,0)
    eye=node(N,'SeparateXYZ',-1435,-1910);L(point.outputs[0],eye.inputs[0])
    z0=eye.outputs['Z'];z1=h.outputs['Z']
    # Three-point Gauss quadrature. Clamp below lake level to avoid overflow.
    density=[]
    for j,t in enumerate((.112702,.5,.887298)):
        yy=-2040-j*345
        t1=op(-1161,yy,'MULTIPLY',z1,t)
        zt=op(-966,yy,'MULTIPLY_ADD',z0,1-t,t1)
        e=op(-752,yy,'MULTIPLY_ADD',zt,-.05556,-2.05572)
        rho=op(-545,yy,'EXPONENT',e)
        density.append(op(-344,yy,'MULTIPLY',rho,(.277778,.444444,.277778)[j]))
    low=op(-71,-2181,'ADD',density[0],op(-112,-2602,'ADD',*density[1:]))
    # Shallow near-field base haze, then deeper aerial perspective at long range.
    coeff=fit(-445,-1261,d,180,1650,.000129,.00063)
    rate=op(145,-1585,'MULTIPLY_ADD',low,.00119,coeff)
    depth=op(334,-1490,'MULTIPLY',rate,d)
    trans=op(696,-1421,'EXPONENT',op(515,-1478,'MULTIPLY',depth,-1))
    fog=op(949,-1297,'SUBTRACT',1.,trans)
    path=node(N,'LightPath',706,-1890)
    fog=op(1169,-1327,'MULTIPLY',fog,path.outputs['Is Camera Ray'])
    em=node(N,'Emission' ,1030,-641);em.inputs[0].default_value=(.228,.295,.307,1)
    sh=node(N,'MixShader',1375,264);L(fog,sh.inputs[0]);L(b.outputs[0],sh.inputs[1]);L(em.outputs[0],sh.inputs[2])
    L(sh.outputs[0],out.inputs[0]);return m

def light_rig(s,col):
    w=bpy.data.worlds.new('Loch • evening break');s.world=w;w.use_nodes=True
    N=w.node_tree.nodes;L=w.node_tree.links.new
    tex=node(N,'TexCoord',-1400,0);mapping=node(N,'Mapping',-1170,0)
    mapping.inputs['Rotation'].default_value=(-.132,.018,-2.286);L(tex.outputs['Generated'],mapping.inputs[0])
    sky=node(N,'TexEnvironment',-908,0);sky.image=bpy.data.images.load(str(BASE/'wasteland_clouds_puresky_2k.hdr'))
    L(mapping.outputs[0],sky.inputs[0])
    sat=node(N,'HueSaturation',-580,10);sat.inputs['Saturation'].default_value=.65;L(sky.outputs[0],sat.inputs['Color'])
    tint=node(N,'MixRGB',-348,70);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1.
    tint.inputs[2].default_value=(.67,.89,.963,1);L(sat.outputs[0],tint.inputs[1])
    bg=N.get('Background');bg.location=(0,50);L(tint.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.267
    N.get('World Output').location=(303,60)
    def light(name,p,power,color,size,aim=None,kind='POINT'):
        g=bpy.data.lights.new(name,kind)
        o=bpy.data.objects.new(name,g);col.objects.link(o);o.location=p;g.energy=power;g.color=color
        if aim:o.rotation_euler=(Vector(aim)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        if kind=='SUN':g.angle=math.radians(size)
        elif kind=='AREA':g.shape='DISK';g.size=size
        else:g.shadow_soft_size=size
    light('Highlands • last light',(-143,-45,53),3.61,(1.,.724,.45),4,(0,0,0),'SUN')
    light('Cloud fill',(112,-144,68),1.075,(.66,.855,.975),37,(0,0,0),'SUN')
    light('Loch • reflected overcast',(5,-151,52),63860,(.74,.82,.91),113,(-10,6,4),'AREA')
    light('Tower • panel',(46.41,20.72,69.95),149,(.62,.77,.91),3.2,(42,16,67.6),'AREA')
    light('Tower • gallery',(45.61,20.88,64.23),99,(.64,.77,.91),2.7,(42,17,63.4),'AREA')
    light('Tower • sidelight',(38.61,15.29,68.78),266,(1.,.781,.45),2.,(44,19,68.1),'AREA')
    light('Threshold • sky',(-42.74,-37,3.47),127,(.56,.71,.88),2.62,(-47,-37,1.6),'AREA')
    for i,x in enumerate((-48,-55,-62,-69,-76)):
        light('Hall • candle bank',(x,-37,4.25),[130,256,152,212,161][i],(1.,.49,.17),1.64)
        for sign in (-1,1):
            light('Hall • fire',(x,-37+sign*4.85,2.56),73,(1.,.335,.094),.35)
            if sign>0:
                light('Hall • leadlight',(x,-37+sign*5.32,7.2),328,(.48,.71,.87),3.8,(x-3,-39,.8),'AREA')
    light('Great window',(-79.47,-37,7),614,(.54,.75,.88),4,(-72,-37,2),'AREA')
    light('Lectern',(-75.32,-36,3.89),101,(1.,.61,.28),.8)
    light('Armillary • narrow sky',(42,14.19,70.98),184,(.76,.91,1.),1.86,(42.8,18,68),'AREA')
    light('Armillary • bounce',(45.45,17.12,68.42),79,(1.,.71,.43),2.4,(42.75,17.75,69.1),'AREA')
    light('Lower deck',(43.2,16.3,64.7),73,(1.,.59,.26),.75)
    light('Threshold',(49.02,23.9,64.45),68,(.91,.87,.78),1.3)
    light('Courtyard • bounce',(48,-6,10),1892,(.66,.78,1.),12,(48,14,6),'AREA')
    light('Pitch • open sky',(-284,257,67),62975,(.78,.83,.91),89,(-284,253,2),'AREA')
def vault():
    kit.group('H17_Enchanted_roof')
    rnd=random.Random(308)
    for side in (-1,1):
        v=[(x,-37+side*t,22.47-1.664*t) for x,t in [(-80.15,0),(-43.85,0),(-43.85,5.91),(-80.15,5.91)]]
        kit.mesh(v,[(0,3,2,1) if side==1 else (0,1,2,3)],'skyvault')
        for _ in range(281):
            u=rnd.uniform(.16,5.68);r=.007+.021*rnd.random()**4
            kit.cone((rnd.uniform(-80,-44),-37+u*side,22.355-1.664*u),r,.003,r*1.91,'starlight',4)
def finish(s):
    tree=bpy.data.node_groups.new('Print • soft rolloff','CompositorNodeTree');s.compositing_node_group=tree
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    N=tree.nodes;L=tree.links.new
    def n(t,x,y):
        a=N.new('CompositorNode'+t);a.location=(x,y);return a
    src=n('RLayers',-1050,230)
    glow=n('Glare',-773,230);L(src.outputs['Image'],glow.inputs['Image'])
    for key,v in dict(Type='Fog Glow',Quality='High',Threshold=.79,Strength=.68,Size=.62).items():glow.inputs[key].default_value=v
    hs=n('HueSat',-503,230);hs.inputs['Saturation'].default_value=.82;L(glow.outputs['Image'],hs.inputs[0])
    mask=n('EllipseMask',-818,-410);mask.inputs['Size'].default_value=(.92,.54)
    blur=n('Blur',-558,-380);blur.inputs['Size'].default_value=(305,247);L(mask.outputs[0],blur.inputs[0])
    m=node(N,'Math',-318,-351);m.operation='MULTIPLY_ADD';m.inputs[1].default_value=.41;m.inputs[2].default_value=.604;L(blur.outputs[0],m.inputs[0])
    mix=node(N,'Mix',34,223);mix.data_type='RGBA';mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
    L(hs.outputs[0],mix.inputs[6]);L(m.outputs[0],mix.inputs[7])
    out=N.new('NodeGroupOutput');out.location=(337,195);L(mix.outputs[2],out.inputs[0])
