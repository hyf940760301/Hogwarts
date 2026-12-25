"""The Watcher | an independent, unrigged static cloth study for Cycles.

Run in a factory-startup background process to generate studies/Watcher.blend
and studies/Watcher.jpg. No scene objects or materials are read from the castle.
Import this module and call add_watchers(scene) to introduce linked instances,
two local area lights and a new active still camera in a separate collection.
The previous camera object is kept. Save such a layout to a separate project.
All dimensions are authorial choices in metres. No film mesh, texture or plate.
"""
import sys
import random
from math import sin, cos, pi, tau, sqrt, atan2, radians, floor, exp, tanh
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
V = Vector
UP = V((0,0,1))
EYE, AIM, LENS = (-50,-209,47),(-6,-3,31),34
def clamp(x):
    return max(0., min(1., x))

def curve(knots, t):
    """Catmull–Rom through irregular sections."""
    a=clamp(t)*(len(knots)-1)
    i=min(len(knots)-2,int(a)); u=a-i
    m,n=knots[i:i+2]
    l=knots[max(0,i-1)]; r=knots[min(i+2,len(knots)-1)]
    return tuple(y+.5*u*((z-x)+u*(2*x-5*y+4*z-w+u*(3*(y-z)+w-x))) for x,y,z,w in zip(l,m,n,r))

def material(name, dark, pale, cloth=False, veil=False, rough=.7):
    m=bpy.data.materials.new('W / '+name)
    m.use_nodes=True
    m.diffuse_color=(*pale,1)
    nodes=m.node_tree.nodes
    link=m.node_tree.links.new
    bs=nodes.get('Principled BSDF')
    bs.location=(500,240)
    nodes.get('Material Output').location=(850,240)
    def n(kind,x,y):
        item=nodes.new('ShaderNode'+kind)
        item.location=(x,y)
        return item
    def noise(vec,sc,detail,x,y):
        a=n('TexNoise',x,y);link(vec,a.inputs[0])
        a.inputs['Scale'].default_value=sc
        a.inputs['Detail'].default_value=detail
        a.inputs['Roughness'].default_value=.67
        return a.outputs[0]
    def op(code,a,b,x,y):
        o=n('Math',x,y);o.operation=code
        for i,f in enumerate((a,b)):
            if isinstance(f,(int,float)):o.inputs[i].default_value=f
            else:link(f,o.inputs[i])
        return o.outputs[0]
    tex=n('TexCoord',-1540,270)
    patch=noise(tex.outputs['Object'],7,5,-1270,300)
    fine=noise(tex.outputs['Object'],118 if cloth else 155,2.5,-1260,-65)
    dye=n('ValToRGB',-566,306)
    dye.color_ramp.elements[0].position=.27
    dye.color_ramp.elements[0].color=(*dark,1)
    dye.color_ramp.elements[1].position=.72
    dye.color_ramp.elements[1].color=(*pale,1)
    link(patch,dye.inputs[0]);link(dye.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=rough
    if cloth:
        # Patchy raised nap at shoulders and worn sides, keyed to the coarse object-space dye field.
        relief=n('ValToRGB',-25,220)
        relief.color_ramp.elements[0].position=.32
        relief.color_ramp.elements[0].color=(.52,.52,.52,1)
        relief.color_ramp.elements[1].position=.63
        relief.color_ramp.elements[1].color=(.93,.93,.93,1)
        link(patch,relief.inputs[0]);link(relief.outputs[0],bs.inputs['Roughness'])
    bs.inputs['Specular IOR Level'].default_value=.101 if cloth else .30
    if cloth:
        bs.inputs['Sheen Weight'].default_value=.064 if not veil else .043
        bs.inputs['Sheen Roughness'].default_value=.52
        bs.inputs['Sheen Tint'].default_value=(.12,.13,.145,1.)
        grain=n('SeparateXYZ',-1290,-491);link(tex.outputs['UV'],grain.inputs[0])
        threads=[]
        for k in (0,1):
            # UV units track metres. Independent warp and weft leave a coarse gauze.
            wave=op('MULTIPLY',grain.outputs[k],tau*(456 if k else 331),-1020,-372-k*209)
            wave=op('ADD',wave,op('MULTIPLY',fine,5,-1017,-139),-825,-387-k*192)
            threads.append(op('SINE',wave,0,-610,-371-k*196))
        weave=op('MAXIMUM',*threads,-428,-390)
        grain=op('ADD',weave,op('MULTIPLY',fine,2,-403,-161),-205,-347)
        if veil:
            coverage=n('ValToRGB',75,-560)
            lo=coverage.color_ramp.elements[0];hi=coverage.color_ramp.elements[1]
            lo.position=.045; hi.position=.62
            lo.color=(.40,.40,.40,1);hi.color=(.975,.975,.975,1)
            link(weave,coverage.inputs[0]);link(coverage.outputs[0],bs.inputs['Alpha'])
    else:
        grain=fine
    bump=n('Bump',148,-142)
    bump.inputs['Strength'].default_value=.38 if cloth else .48
    bump.inputs['Distance'].default_value=.00071 if cloth else .0029
    link(grain,bump.inputs['Height']);link(bump.outputs['Normal'],bs.inputs['Normal'])
    return m

def collection(name, parent=None):
    c=bpy.data.collections.new(name)
    if parent is not None:parent.children.link(c)
    return c

def object_in(c,name,data):
    o=bpy.data.objects.new(name,data);c.objects.link(o)
    return o

def batch(c,name,material):
    return Surface(c,name,material)

class Surface:
    """A set of independent panels with continuous warp UVs and clipped torn edges."""
    def __init__(self,c,name,m):
        self.c=c; self.name=name;self.m=m
        self.v=[];self.f=[];self.st=[]
    def vertex(self,v,uv):
        k=len(self.v);self.v.append(tuple(v));self.st.append(tuple(uv))
        return k
    def patch(self,fun,n,l,sx,sy,mask=None,flip=False):
        rows=[]; signs=[]
        for j in range(l+1):
            t=j/l; row=[]
            for i in range(n+1):
                u=i/n
                row.append(self.vertex(fun(u,t),(u*sx,t*sy)))
                if mask is not None:signs.append(mask(u,t))
            rows.append(row)
        start=rows[0][0]
        border={}
        def snip(x,y):
            pair=(min(x,y),max(x,y))
            if pair not in border:
                u=signs[x-start];v=signs[y-start];t=max(.002,min(.998,u/(u-v)))
                p=V(self.v[x]).lerp(V(self.v[y]),t)
                uv=V(self.st[x]).lerp(V(self.st[y]),t)
                border[pair]=self.vertex(p,uv)
            return border[pair]
        for r,q in zip(rows,rows[1:]):
            for i in range(n):
                face=(r[i],r[i+1],q[i+1],q[i])
                if flip:face=face[::-1]
                if mask is not None:
                    flags=[signs[k-start]>=0 for k in face]
                    if not any(flags):continue
                    if not all(flags):
                        p=[]
                        for k,v in enumerate(face):
                            if flags[k]!=flags[k-1]:p.append(snip(face[k-1],v))
                            if flags[k]:p.append(v)
                        face=p
                self.f.append(face)
    def tube(self,path,radii,n=8,flat=1.0,axis=(0,1,0),end=True):
        path=[V(v) for v in path]
        prev=None;rows=[];dist=0.
        for j,p in enumerate(path):
            d=(path[min(len(path)-1,j+1)]-path[max(0,j-1)]).normalized()
            q=prev if prev is not None else V(axis)
            u=q-d.dot(q)*d
            if u.length<.001:u=d.orthogonal()
            u.normalize();prev=u
            v=d.cross(u)
            r=radii if isinstance(radii,(int,float)) else radii[j]
            if j:dist+=(p-path[j-1]).length
            row=[self.vertex(p+r*(u*flat*cos(tau*i/n)+v*sin(tau*i/n)),(r*tau*i/n,dist)) for i in range(n)]
            if j:
                old=rows[-1]
                self.f.extend((old[i-1],old[i],row[i],row[i-1]) for i in range(n))
            rows.append(row)
        if end:self.f.extend([rows[0][::-1],rows[-1]])
    def finish(self):
        if not self.v:return
        # Strip orphan vertices in cutouts before assigning UVs.
        active=sorted({v for f in self.f for v in f})
        remap={v:i for i,v in enumerate(active)}
        g=bpy.data.meshes.new(self.name)
        g.from_pydata([self.v[k] for k in active],[],[tuple(remap[v] for v in f) for f in self.f])
        if g.validate(): print('Checked mesh',self.name)
        uv=g.uv_layers.new(name='Warp × weft')
        uv.data.foreach_set('uv',[a for loop in g.loops for a in self.st[active[loop.vertex_index]]])
        g.polygons.foreach_set('use_smooth',[True]*len(g.polygons))
        g.materials.append(self.m);g.update()
        return object_in(self.c,self.name,g)

def damage(seed,number,depth,limit,slit=.024):
    """Wet longitudinal splits and small burn-throughs. Positive values retain material."""
    r=random.Random(seed); flaws=[]
    for i in range(number):
        u=r.random();t=r.uniform(limit,.985)
        w=r.uniform(.22,1.)*slit
        h=r.uniform(.013,.061)+r.random()**4*.14
        flaws.append((u,t,w,h))
    bins=[[] for _ in range(48)]
    for u,t,w,h in flaws:
        for i in range(max(0,int((t-1.37*h)*48)),min(48,int((t+1.37*h)*48)+1)):
            bins[i].append((u,t,w,h))
    def mask(u,t):
        x=tau*u
        noise=.4*sin(x*39+17*t+seed)+.26*sin(x*50-68*t)+.23*cos(x*79+107*t)+.17*sin(x*107+82*t)
        hem=1.-depth*(.54+.177*cos(x*5-seed)+.184*sin(x*15+.4*seed)+.158*sin(x*29+seed)+.24*noise)
        val=(hem-t)*29
        if t>limit-.2:
            v=u+.0032*sin(24*t+x*5)+.0027*sin(x*23+53*t)
            for a,b,w,h in bins[min(47,int(t*48))]:
                d=(v-a)/w
                if abs(d)<1.36:
                    val=min(val,d*d+((t-b)/h)**2-1.+.625*noise)
        return val
    return mask

def skirt(c,mats,rnd,fray):
    # Off-axis bent torso, swept train and shoulder mantle. Front faces local -Y.
    sections=[
        (.07,-.168,.655,.165,.156),(.057,-.082,.571,.325,.221),
        (.027,.005,.43,.47,.248),(.009,.045,.233,.428,.226),
        (.021,.054,.041,.36,.203),(.004,.083,-.181,.32,.211),
        (-.067,.13,-.428,.346,.224),(-.133,.215,-.724,.373,.24),
        (-.257,.277,-1.062,.413,.286),(-.439,.467,-1.493,.48,.301),
        (-.679,.608,-1.869,.529,.318),(-.932,.817,-2.28,.541,.341)]
    layers=[('01 | Underrobe',0,9.88,'coal',104,87,23,.165),
            ('02 | Torn habit',.013,11.,'linen',182,159,168,.203),
            ('03 | Outer cowl',.042,7.36,'veil',172,107,88,.29),
            ('04 | Shoulder shroud',.061,4.75,'coal',144,81,32,.306)]
    for k,(name,extra,extent,material,n,l,count,tear) in enumerate(layers):
        geo=batch(c,name,mats[material])
        def cloth(u,t):
            a=tau*u
            f=t*extent
            x,y,z,rx,ry=curve(sections,f/11)
            a+=.19*sin(f*.69+a*2)+.11*sin(f*1.21+2*k)+.068*sin(f*.73+a*5)*t
            dr=(sin(13*a+.91*f+k)*.022 + .014*cos(24*a-.36*f+1.6*k)+.006*sin(46*a+.7*f)
                +.004*cos(55*a-.61*f+sin(2*f)) + .022*sin(a*5-.8*f+k))
            dr*=.55+.53*clamp(f*.52)
            ripple=extra*(.25+clamp(f*.51))+.046*max(0,f-5)*sin(a*2+.45*f)*.33
            if k in (2,3):
                z+=t*(.124*sin(a+.59*k)+.106*cos(2*a+1.61*k)+.052*sin(a*4+t*1.51))
                ripple+=.041*t*t
            z+=.037*sin(3*a+.56*f)+.014*cos(13*a+f*.18)+.012*sin(f*4+8*a)
            return V((x+(rx+ripple+dr)*sin(a),y-(ry+ripple+dr)*cos(a),z))
        geo.patch(cloth,n,l,2.42,extent*.259,damage(k+501,count,tear,.22,.016 if k<2 else .011),flip=True)
        geo.finish()
        for j in range(65 if k==1 else 23):
            u=rnd.random();v=rnd.uniform(.68,.86)
            p=cloth(u,v)
            length=rnd.uniform(.043,.36)
            path=[p+V((-.39*q+.14*sin(15*q+j),.24*q+.09*sin(25*q),-q))*length+V((-.14*sin(j)*length,0,0))
                  for q in [m/13 for m in range(14)]]
            fray.tube(path,[.0018*(1-m/14) for m in range(14)],4)
    # Strips of gauze caught under the outer mantle.
    fly=batch(c,'05 | Streamers',mats['veil'])
    for j in range(41):
        a=tau*(j+rnd.uniform(-.36,.36))/41
        t0=rnd.uniform(2.04,5.11)
        start=curve(sections,t0/11)
        x,y,z,rx,ry=start
        width=rnd.uniform(.013,.136)
        length=rnd.uniform(.91,3.12)
        drift=rnd.uniform(.19,.83)
        flutter=rnd.uniform(.081,.205)
        if j%7==0:length*=.86
        def tail(u,t):
            v=(u-.5)*width*(1.-.67*t)
            w=a+.48*sin(7*t+j*.42)+4.04*t
            wobble=flutter*sin(6*t+j*.23)+.053*sin(15*t-j)
            push=(.217+drift*.25)*sin(t*2.65)
            return V((x+(rx+push)*sin(a)-length*(.06*t+.28*t*t+.102*t**3)+t*wobble+v*cos(w),
                      y-(ry+push)*cos(a)+drift*t+t*.17*cos(5*t+j)+v*sin(w),
                      z-length*t*.774+t*.109*sin(a*2+8*t)+.15*v*cos(12*t)))
        fly.patch(tail,6,57,width,length,damage(719+j,8,.114,.24,.062))
        for k in range(5):
            u=rnd.choice([.015,.989]);vv=rnd.uniform(.35,.85)
            ys=[]
            for h in range(24):
                t=h/23
                ys.append(tail(u,vv+t*.26)+V((t*.033*sin(7*t+k),t*.017*cos(14*t),-.05*t*t)))
            fray.tube(ys,[.0013*(1-h/24) for h in range(24)],4)
    fly.finish()

def hood(c,mats,rnd,fray):
    # Vary section height, width, backset and forward tilt through the cowl.
    # The brim turns back into a deep socket. The darkest surface is behind the veil.
    sections=[
        (.018,.111,.677,.006,.012,.0),(.012,.063,.693,.163,.187,.03),
        (.023,-.051,.729,.242,.274,.013),(.067,-.24,.75,.244,.312,.011),
        (.08,-.392,.751,.232,.296,.031),(.104,-.523,.724,.217,.283,.054),
        (.112,-.57,.705,.206,.277,.076),(.112,-.575,.703,.197,.261,.077),
        (.112,-.535,.712,.186,.244,.073),(.09,-.377,.704,.151,.215,.021),
        (.088,-.302,.712,.091,.132,.027),(.088,-.275,.71,.003,.004,0.)]
    for k in range(2):
        obj=batch(c,'06 | Cowl lining' if not k else '07 | Abraded gauze',mats['coal' if not k else 'veil'])
        def head(u,t):
            a=tau*u; ct=cos(a); st=sin(a)
            at=t*(11 if not k else 7.75)
            x,y,z,rx,rz,p=curve(sections,at/11)
            q=clamp(at*1.45)*clamp(11-at)
            ripple=q*(.0043*sin(a*15+1.77*at)+.0026*cos(41*a+2*at)+.0072*sin(13*a+t*11)+.004*sin(22*a+sin(10*t)+1.41)
                      +.0022*cos(41*a+3*t)+.009*sin(7*a-.26*t)+.011*k)
            sag=.06*abs(st)**4*clamp((at-2)/5)
            x+=(rx+ripple)*st*(1-.122*ct)+.045*ct*q
            z+=(rz+ripple+.017*ct**5)*ct+.016*sin(a*4+t*4)-sag-.024*st
            y+=-p*ct+clamp((at-1)/5)*(.023*sin(3*a+1.7)+.019*sin(a*7-.5))
            return V((x,y,z))
        obj.patch(head,132,76,1.58,1.17,damage(81,51,.172,.21,.009) if k else None,flip=True)
        if not k:
            for v,r in ((.565,.0051),(.581,.0031),(.588,.0028)):
                obj.tube([head(i/153,v) for i in range(154)],r,6)
            for i in range(130):
                u=rnd.random();v=rnd.uniform(.504,.607)
                length=rnd.uniform(.023,.184)
                off=rnd.uniform(-.042,.042)
                path=[]
                for j in range(10):
                    t=j*.111
                    p=head(u,v)+V((off*t+sin(12*t+i)*t*.007,-.007*t*sin(t*6),-t*length))
                    path.append(p)
                fray.tube(path,[.00081*(1-j*.093) for j in range(10)],4)
        obj.finish()
        if k:
            # Narrow shreds lie along the bias and taper below the two cheeks.
            tat=batch(c,'07 | Frayed hood binding',mats['linen'])
            local_rng=random.Random(51)
            for sign in [-1,1]:
                for strip in range(16):
                    start=.721+local_rng.random()*.195
                    width=local_rng.uniform(.0015,.012)
                    angle=sign*local_rng.uniform(.116,.41)
                    sag=local_rng.uniform(.077,.341)
                    def bias(u,t):
                        a=angle+sign*(.086*t+width*(u-.5)*(1-.86*t))
                        p=head(a,start+.073*t)
                        return p+V((.008*sign*t,-.011*t-.018*sin(t*9+angle)*t,-sag*t*t))
                    tat.patch(bias,3,24,.012,sag)
            tat.finish()
    # Sheer inner shroud across the face, two shadow planes behind it.
    for layer in range(2):
        face=batch(c,'08 | Face veil' if layer else '08 | Recess',mats['shroud' if not layer else 'net'])
        def veil(u,t):
            a=u*2-1;v=2*t-1
            w=.145*sqrt(1.-.92*v*v)
            x=.105+a*w-.033*v
            y=-.429+.113*a*a+.068*v*v-.014*layer+.0047*sin(47*u+8*v)
            y+=.0035*cos(12*t+3*a)-.022*exp(-((a+.02)**2+.45*v*v)*11)
            return V((x,y,.705-v*.196-a*.015))
        face.patch(veil,76,50,.481,.495,damage(711,22,.045,.21,.019) if layer else None)
        face.finish()
    # Bias-cut layered neck ruff. Irregular strands cross under the cowl.
    for k in range(4):
        geo=batch(c,'09 | Bias mantle %d'%(k+1),mats['linen' if k==1 else 'coal'])
        def collar(u,t):
            a=tau*u
            r=.013*sin(17*a+2*t)+.018*cos(a*7+t*4)+.0077*sin(43*a+9*t)+.016*sin(4*pi*t+2*a)+.0077*cos(68*a+t)
            zz=.637-.026*k-(.17+.076*k)*t+.138*sin(a-1.77*k)*t-.092*cos(a)*t+.035*sin(4*a+t+k)-.033*t
            return V((.023+(.28+.171*t+k*.025+r)*sin(a),
                      -.112+.084*t-(.268+.032*t+k*.037+r)*cos(a),zz))
        geo.patch(collar,138,30,2.11,.414,damage(710+k,22,.187,.39,.016),flip=True)
        geo.finish()

def arm(c,mats,rnd,fray,sign):
    # Shoulder, elbow, cuff and metacarpal head. Resting hands have a slight radial turn.
    if sign<0:
        pose=[(-.22,-.015,.428,.181),(-.38,-.042,.298,.172),(-.483,-.014,.071,.141),
              (-.537,-.102,-.128,.129),(-.56,-.264,-.341,.092),(-.51,-.45,-.509,.053),
              (-.483,-.49,-.602,.036)]
    else:
        pose=[(.29,-.04,.418,.165),(.444,-.037,.296,.169),(.546,-.073,.064,.141),
              (.646,-.196,-.14,.116),(.734,-.281,-.315,.099),(.768,-.328,-.539,.066),
              (.782,-.384,-.692,.042)]
    side='L' if sign<0 else 'R'
    for k in range(2):
        obj=batch(c,'10 | Gathered sleeve '+side+str(k+1),mats['veil' if k else 'linen'])
        def sleeve(u,t):
            a=tau*u
            x,y,z,r=curve(pose,t*(.94 if k else .86))
            d=.013*sin(12*a+t*6)+.009*cos(17*a-t*4)+.003*sin(26*a+t)+.008*sin(t*36+2.4*cos(a*3-2*t))
            flare=(.087+.036*k)*t**2
            r+=d+flare+.023*k
            droop=t**4*(.31*(.5+.5*cos(a))+.059*sin(7*a+t))
            return V((x+r*sin(a),y+r*cos(a),z-droop+sin(8*t+a*3)*.018))
        obj.patch(sleeve,74,61,1.09,1.12,damage(44+sign+k*13,32,.22,.37,.023))
        obj.finish()
    obj=batch(c,'11 | Sleeve tails '+side,mats['linen'])
    for i in range(10):
        a=tau*i/10
        length=rnd.uniform(.16,.8)
        width=rnd.uniform(.007,.052)
        base=sleeve(i/10,.781)
        if cos(a)<-.44:length*=.53
        def panel(u,t):
            v=(u-.5)*width*(1-.91*t); theta=a+sin(9*t+5*i)
            return base+V((-.179*t+.056*sin(11*t+i)*t+v*cos(theta),
                           .24*t+.14*t*cos(4*t+i)+v*sin(theta),-length*t))
        obj.patch(panel,4,23,width,length)
        fray.tube([panel(.87,t/17) for t in range(18)],.0016,4)
    obj.finish()
    hand=batch(c,'12 | Hand '+side,mats['skin'])
    keratin=batch(c,'13 | Nail beds '+side,mats['nail'])
    tendon=batch(c,'14 | Tendons '+side,mats['vein'])
    wrist=V(pose[-1][:3])
    axis=V((-.13*sign,-.315 if sign<0 else -.24,-.967)).normalized()
    across=V((.876*sign,.47,.0))
    across=(across-axis*across.dot(axis)).normalized()
    out=axis.cross(across)*sign
    def hp(h,x=0,y=0):
        return wrist+h*axis+x*across+y*out
    hand.tube([V(v[:3]) for v in pose[2:]]+[hp(.035),hp(.101),hp(.153)],
              [.076,.081,.059,.041,.034,.038,.061,.066],16,.61,out)
    for j in range(4):
        x=(j-1.54)*.038
        knuckle=.163-(.022 if j==3 else .008 if j==0 else 0)
        scale=[1.04,1.12,1.,.817][j]
        fan=(j-1.5)*.159
        points=[hp(.121,x*.89,-.001),hp(knuckle,x,.005),hp(knuckle+.019,x,.003)]
        r=[.022,.019,.016]
        for n,(h,v,rad) in enumerate([(.055,-.006,.012),(.085,-.013,.015),(.099,-.018,.0135),
                 (.123,-.034,.0104),(.143,-.046,.012),(.152,-.057,.0092),(.175,-.079,.009),(.18,-.09,.0042)]):
            points.append(hp(knuckle+h*scale,x+fan*h,v*scale-.014*j*tanh(h*8)))
            r.append(rad*scale)
        hand.tube(points,r,12,.97,out)
        tipdir=(points[-1]-points[-3]).normalized()
        nailstart=points[-3]+.008*out+.004*axis
        keratin.tube([nailstart,nailstart+.012*tipdir,nailstart+.033*tipdir,nailstart+.048*tipdir-.006*out],
                     [.008,.0085,.0044,.0005],9,.21,out)
        tendon.tube([hp(-.126,x*.36,.026),hp(-.037,x*.5,.022),hp(.044,x*.7,.026),
                    hp(.1,x*.84,.035),hp(knuckle,x,.017),points[3]+out*.009],
                   [.0021,.0038,.005,.0047,.004,.0013],8,1.21)
        for center in (1,4,7):
            p=points[center]
            hand.tube([p+axis*q for q in (-.012,0,.011)],[r[center]*.83,r[center]*1.09,r[center]*.91],10)
    thumb=[hp(h,x,y) for h,x,y in [(.031,-.026,0),(.071,-.049,-.01),(.119,-.094,-.025),
             (.144,-.111,-.049),(.174,-.111,-.074),(.202,-.102,-.102),(.222,-.099,-.105)]]
    hand.tube(thumb,[.025,.026,.022,.016,.018,.013,.005],12)
    keratin.tube([thumb[-2]-.009*across,thumb[-1]-.008*across,thumb[-1]+.018*axis],[.009,.005,.0009],9,.36,across)
    hand.finish();keratin.finish();tendon.finish()

def model():
    c=collection('WATCHER • Single figure')
    c['purpose']='Static garment and silhouette design | v02'
    c['units']='metres'
    mats={
      'coal':material('Carbon serge',(.0026,.0034,.0042),(.014,.016,.018),True,False,.8),
      'linen':material('Frayed cotton',(.003,.004,.005),(.027,.031,.035),True,False,.76),
      'veil':material('Black gauze',(.0023,.0034,.0045),(.02,.024,.027),True,True,.87),
      'net':material('Soot veil',(.00013,.00014,.00015),(.001,.0011,.0013),True,True,.95),
      'shroud':material('Deep recess',(.00002,.00002,.00002),(.00017,.00018,.0002),False,False,.96),
      'skin':material('Ash',(.018,.013,.011),(.165,.154,.128),False,False,.65),
      'vein':material('Sinew',(.012,.012,.011),(.097,.097,.088),False,False,.55),
      'nail':material('Horn',(.003,.004,.005),(.038,.028,.018),False,False,.38)}
    for k in ('net','shroud'):
        b=mats[k].node_tree.nodes.get('Principled BSDF')
        b.inputs['Specular IOR Level'].default_value=.018
        b.inputs['Sheen Weight'].default_value=0
    rnd=random.Random(393)
    fray=batch(c,'15 | Unspun fibres',mats['linen'])
    skirt(c,mats,rnd,fray);hood(c,mats,rnd,fray)
    for sign in (-1,1):arm(c,mats,rnd,fray,sign)
    fray.finish()
    tris=sum(sum(p.loop_total-2 for p in o.data.polygons) for o in c.objects)
    print('Static outfit',len(c.objects),'objects.',tris,'triangles.',flush=True)
    return c

def aim(ob,p,target):
    ob.location=p
    ob.rotation_euler=(V(target)-V(p)).to_track_quat('-Z','Y').to_euler()
    return ob

def lens(c,name,p,target,focal):
    g=bpy.data.cameras.new(name)
    g.lens=focal;g.sensor_width=36;g.sensor_fit='HORIZONTAL'
    g.clip_start=.025;g.clip_end=8000.
    ob=aim(object_in(c,name,g),p,target)
    ob['scout_target']=tuple(target)
    return ob

def area(c,name,p,target,watts,size,colour):
    lamp=bpy.data.lights.new(name,'AREA')
    lamp.shape='RECTANGLE'
    lamp.size,lamp.size_y=size
    lamp.energy=watts;lamp.color=colour
    return aim(object_in(c,name,lamp),p,target)

def add_watchers(scene):
    """Attach a reversible, independent static layout. Set a 16:9 gate for this composition."""
    stage=collection('08   Watchers • Static study',scene.collection)
    assembly=model()
    camera=lens(stage,'W • Across the water',EYE,AIM,LENS)
    scene.camera=camera
    f=(V(AIM)-V(EYE)).normalized()
    right=f.cross(UP).normalized()
    up=right.cross(f).normalized()
    # Offsets from the image centre in fractions of width and height (positive Y up).
    def station(depth,u,v):
        return V(EYE)+depth*(f+36/LENS*(u*right+v*9/16*up))
    lineup=[(9.74,.297,-.055,1.12,-.82,-.059,.032),(24.1,-.342,-.093,1.12,.53,-.183,-.092),
            (41.8,-.195,.208,1.08,-.59,.081,.047),(51.8,.103,.17,.98,.88,.038,.139),
            (66.2,-.061,.095,1.01,-.44,.046,-.078),(105.,.193,.272,1.08,.12,-.138,.108),
            (96.4,-.365,.207,1.13,-1.83,.041,.077)]
    for i,(dist,x,y,scale,yaw,pitch,roll) in enumerate(lineup):
        ob=object_in(stage,'W%02d • Silhouette'%(i+1),None)
        ob.instance_type='COLLECTION';ob.instance_collection=assembly
        ob.location=station(dist,x,y)+UP*(.405*scale)
        ob.rotation_euler=(pitch,roll,yaw)
        ob.scale=(scale,)*3;ob.empty_display_size=.16
        if i==0:
            tgt=ob.location+UP*.3
            area(stage,'W • Pale horizon',tgt+right*1.42+f*2.05+UP*.95,tgt,765,(.67,2.42),(.46,.69,1))
            area(stage,'W • Sodium edge',tgt-right*2.12+f*1.19+UP*1.56,tgt,458,(1.15,2.72),(1,.68,.42))
    return stage

def studio(s):
    s.name='WATCHER • Static silhouette study'
    s.unit_settings.system='METRIC'
    s.world=bpy.data.worlds.new('Velvet stage')
    s.world.use_nodes=True
    bg=s.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.0022,.00345,.0056,1.)
    bg.inputs[1].default_value=.88
    s.render.engine='CYCLES';s.cycles.samples=11;s.cycles.use_denoising=True
    s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=5;s.cycles.adaptive_threshold=.046
    s.render.resolution_x=1600;s.render.resolution_y=2048
    s.render.resolution_percentage=100;s.render.film_transparent=False
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.view_settings.exposure=.21
    figure=model();s.collection.children.link(figure)
    # Portrait-only smoothing across digit sockets. Preserve the source topology
    # for editing and use the light unmodified hands in the distant layout.
    for part in figure.objects:
        if part.name.startswith('12 | Hand'):
            join=part.modifiers.new('Palm • blend finger sockets','REMESH')
            join.mode='VOXEL';join.voxel_size=.0031;join.use_smooth_shade=True
            soften=part.modifiers.new('Palm • soften','SMOOTH')
            soften.factor=.63;soften.iterations=5
    
    stage=collection('STUDIO • Removable',s.collection)
    s.camera=lens(stage,'W • Full silhouette',(2.48,-6.28,.297),(-.201,-.083,-.402),74)
    lens(stage,'W • Veil detail',(1.514,-2.53,.651),(.055,-.202,.535),85)
    area(stage,'Hairlight • east',(-1.52,1.76,.91),(.02,-.09,.123),672,(.48,2.98),(.47,.73,1))
    area(stage,'Hairlight • west',(1.05,3.17,1.35),(.125,-.11,.214),606,(.38,1.98),(.68,.84,1))
    area(stage,'Veil • raking',(1.96,-.984,2.68),(.151,-.21,.48),54,(1.05,.49),(.82,.87,.91))
    area(stage,'Wrap • left',(-2.24,-1.75,1.392),(-.074,-.11,.21),204,(2.3,1.),(.97,.73,.55))
    area(stage,'Train • low',(-2.38,.4,-2.38),(-.22,.12,-.87),268,(.62,2.37),(.37,.59,.82))
    area(stage,'Wrap • below',(.37,-2.93,-1.22),(-.015,-.11,-.5),75,(1.61,1.5),(.54,.68,.87))
    # A separate sparse group of lint catches the rim light in the portrait.
    lint=batch(stage,'Studio • airborne lint',bpy.data.materials.get('W / Ash'))
    rng=random.Random(49)
    for k in range(280):
        z=rng.uniform(-1.86,1.18);a=tau*rng.random()
        r=rng.uniform(.37,1.49)
        x=.224*z+r*cos(a)
        y=r*sin(a)+rng.uniform(-.31,.99)
        size=rng.uniform(.00035,.0025)
        lint.tube([(x,y,z),(x+size*1.56,y+.61*size,z+size*rng.uniform(1.2,4.1))],[size,.31*size],4)
    lint.finish()
    # Calibration text stored inside the working blend only.
    text=bpy.data.texts.new('README • 造型与使用')
    text.write("""摄魂怪｜静态造型研究 · 02

从本文件追加 WATCHER • Single figure 集合，或为该集合创建实例。
单体采用米制，局部正面为 −Y。STUDIO 集合含展示光位及两台相机。
棉纱、披肩、裂口、散丝、袖口及手部为独立网格。材质由程序节点生成。
本稿是根据题材制作的非官方静态设计研究。未使用影片原始模型及帧画面。
身体比例、纱片造型及悬置点均为本次设计选择，未按电影镜头测量。
本场景未设置骨骼、动作、布料模拟或碰撞。角色与相关标识的权利归各自权利人。
""")
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type=='VIEW_3D':
                sp=a.spaces.active;sp.overlay.show_overlays=False
                sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
                sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=10

def main():
    if '--background' not in sys.argv or '--factory-startup' not in sys.argv:
        raise SystemExit('For a new project, run with --background --factory-startup. For layout, import add_watchers(scene).')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;studio(s)
    out=ROOT/'studies';out.mkdir(parents=True,exist_ok=True)
    s.render.filepath='//Watcher.jpg'
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'Watcher.blend'),compress=True)
    bpy.ops.render.render(write_still=True)

if __name__=='__main__':main()
