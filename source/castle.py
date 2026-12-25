"""Castle massing and Great Hall shell for the architectural study.

All dimensions are design estimates in metres. Z=0 is shared with the
courtyards. The x axis of a Wall runs right when seen from outside,
and positive local y points into the wall.
"""
from kit import *
from math import sin, cos, pi, tau, hypot, atan2, sqrt, ceil, asin
from random import Random

rng = Random(512)
STONE, LIGHT, BASE = 'stone', 'ashlar', 'stone2'

class Wall:
    def __init__(self, x,y, angle=0):
        self.x,self.y,self.a=x,y,angle
        self.c,self.s=cos(angle),sin(angle)

    def p(self,u,d,z):
        return self.x+self.c*u-self.s*d, self.y+self.s*u+self.c*d,z

    def block(self,u,d,z,w,t,h,m=STONE):
        box(self.p(u,d,z), (w,t,h), m, self.a)

    def rect(self,x0,x1,d0,d1,z0,z1,m=STONE):
        if x1>x0 and d1>d0 and z1>z0:
            self.block((x0+x1)/2,(d0+d1)/2,(z0+z1)/2,x1-x0,d1-d0,z1-z0,m)

    def slab(self, coords, front,back,mat):
        """Extrude a counter-clockwise profile across the depth of the wall."""
        n=len(coords)
        pts=[self.p(u,d,z) for d in (front,back) for u,z in coords]
        faces=[tuple(range(n)),tuple(reversed(range(n,2*n)))]
        faces.extend((i,i+n, (i+1)%n+n,(i+1)%n) for i in range(n))
        mesh(pts,faces,mat)

    def bands(self, inn, out, front, back,m):
        """Profile sweep between two ascending curves (eg arch mouldings)."""
        vs=[self.p(x,y,z) for a,b in zip(inn,out) for y in (front,back) for x,z in (a,b)]
        fs=[(0,1,3,2)]
        for i in range(0,len(vs)-4,4):
            fs.extend([(i,i+4,i+5,i+1),(i+2,i+3,i+7,i+6),
                       (i,i+2,i+6,i+4),(i+1,i+5,i+7,i+3)])
        i=len(vs)-4
        fs.append((i,i+2,i+3,i+1))
        mesh(vs,fs,m)

    def arch(self,u,z,a,h,jamb,thick,y0,y1,m='ashlar',n=8):
        p=arch_curve(u,z,a,h,n)
        q=arch_curve(u,z,a+thick,h+thick,n)
        if jamb < z:
            p=[(u-a,jamb)]+p+[(u+a,jamb)]
            q=[(u-a-thick,jamb)]+q+[(u+a+thick,jamb)]
        self.bands(p,q,y0,y1,m)

    def oculus(self,u,z,r,t,front,back,mat,n=16):
        p=[(u+r*sin(i*tau/n),z+r*cos(i*tau/n)) for i in range(n+1)]
        q=[(u+(r+t)*sin(i*tau/n),z+(r+t)*cos(i*tau/n)) for i in range(n+1)]
        self.bands(p,q,front,back,mat)

    def aperture(self,u,bay,base,sill,a,z,rise,eave,d0,d1,m=STONE):
        """Full thickness wall with a true pointed hole."""
        self.rect(u-bay/2,u-a,d0,d1,base,eave,m)
        self.rect(u+a,u+bay/2,d0,d1,base,eave,m)
        self.rect(u-a,u+a,d0,d1,base,sill,m)
        if z+rise>=eave:
            raise ValueError('arch pierces wall head')
        ridge=arch_curve(u,z,a,rise,12)
        self.bands(ridge,[(x,eave) for x,y in ridge],d0,d1,m)

    def lancet(self,u,sill,w,h,offset=0,rich=False,m=None):
        """Splayed masonry reveals, recessed metal frames and projecting sills."""
        a=.5*w
        z=sill+h-1.32*a
        m=m or ('lit' if rng.random()<.077 else 'glass')
        t=min(w*.15,.247)
        def ring(t1):
            return [(u-a-t1,sill-t1)]+arch_curve(u,z,a+t1,1.32*a+t1,4 if rich else 3)+[(u+a+t1,sill-t1)]
        verts=[]; faces=[]; colors=[]
        # Visible outer face and two reveals. The back meets the masonry.
        contours=[(-.23*t,-.059),(.034*t,-.154),(.84*t,-.207),(1.08*t,.094)]
        if rich:
            contours=[(-.14*t,-.065),(.18*t,-.247),(.67*t,-.299),
                      (.99*t,-.254),(1.18*t,-.249),(1.21*t,.076)]
        for k,(radius,depth) in enumerate(contours):
            path=ring(radius)
            n=len(path)
            verts.extend(self.p(x,offset+depth,y) for x,y in path)
            if k==0:
                faces.append(tuple(reversed(range(n))))
                colors.append(m)
            else:
                for i in range(n):
                    b=(k-1)*n;v=b+i; j=b+(i+1)%n
                    faces.append((v,j,j+n,v+n))
                    colors.append(BASE if k==1 else (LIGHT if rich and k in (2,4) else STONE))
        mesh(verts,faces,colors)
        if rich:
            self.block(u,offset-.121,sill+h*.435,.097,.164,h*.87,'trim')
            self.block(u,offset-.092,sill+h*.52,w,.133,.094,LIGHT)
            if w>1.4:
                for side in (-1,1):
                    self.block(u+side*a*.48,offset-.105,sill+h*.377,.049,.14,h*.744,'lead')
        elif w>1.0:
            self.block(u,offset-.084,sill+h*.452,.064,.116,h*.904,'lead')
        self.block(u,offset-.134,sill-.17,w+t*2.92,.432,.204,BASE if not rich else LIGHT)

def arch_curve(u,z,a,rise,n):
    radius=(rise*rise+a*a)/(2*a)
    angle=atan2(rise,radius-a)
    half=[(u-a+radius*(1-cos(angle*i/n)),z+radius*sin(angle*i/n)) for i in range(n+1)]
    return half+[(2*u-x,y) for x,y in half[-2::-1]]

def finial(x,y,z,r,h,metal=False):
    if metal:
        cyl((x,y,z+h*.31),r*.28,h*.65,'bronze',8)
        cone((x,y,z+h*.62),r,.20*r,h*.20,'gold',8)
        cone((x,y,z+h*.83),.50*r,0,h*.34,'bronze',8)
    else:
        cyl((x,y,z+h*.14),r,h*.28,LIGHT,8)
        cyl((x,y,z+h*.26),r*1.17,h*.06,'trim',8)
        cone((x,y,z+h*.645),r*.96,0,h*.71,LIGHT,8)

def hall_window(w,u,a,sill,tip,bay,top,west=False):
    """Glazed tracery with nested lights, quatrefoils and leaded panes."""
    rise=a*1.38
    z=tip-rise
    w.aperture(u,bay,-.35,sill,a,z,rise,top,0,.8)
    w.arch(u,z,a,rise,sill,.35,-.13,.13,BASE,10)
    w.arch(u,z,a+.04,rise+.04,sill,.21,-.24,.10,LIGHT,10)
    w.arch(u,z,a,rise,sill,.20,.72,.97,LIGHT,10)
    w.arch(u,z,a-.062,rise-.062,sill,.067,.10,.72,'trim',10)
    w.block(u,.39,sill-.164,2*a+.65,1.28,.31,LIGHT)
    w.block(u,.39,sill-.355,2*a+.32,1.09,.115,BASE)
    # Central stone mullions continue through the branching head.
    lights=6 if west else 3
    pitch=2*a/lights
    crown=z+.26*a
    spring=crown-.78*pitch
    for i in range(lights):
        x=u-a+pitch*(i+.5)
        w.arch(x,spring,pitch*.5-.065,.78*pitch,sill,.066,.208,.603,LIGHT,5)
        if i:
            w.block(x-pitch*.5,.404,(sill+spring)/2,.145,.46,spring-sill,LIGHT)
    # Thin strips of coloured glazing; no doubled central glass plane.
    panels=6 if west else 4
    dz=(z-sill)/panels
    for j in range(panels):
        for i in range(lights):
            x=u-a+pitch*(i+.5)
            c='stained'
            if i in (0,lights-1) and j in (0,panels-1):
                c='amber' if j else 'azure'
            if i not in (0,lights-1) and j==panels-1: c='ruby'
            w.block(x,.399,sill+(j+.5)*dz,pitch,.025,dz,c)
            w.block(x,.407,sill+(j+.5)*dz,.029,.08,dz,'lead')
        if j:
            w.block(u,.402,sill+j*dz,2*a,.18,.076 if j%2 else .134,'lead' if j%2 else LIGHT)
    w.slab(arch_curve(u,z,a,rise,12)[::-1],.39,.415,'stained')
    r=a*.278
    cy=z+a*.748
    w.oculus(u,cy,r,.081,.187,.626,LIGHT,20)
    for j in range(4):
        t=j*pi/2
        w.oculus(u+sin(t)*r*.49,cy+cos(t)*r*.49,r*.38,.049,.22,.59,'trim',10)
    if west:
        for side in (-1,1):
            w.arch(u+side*a*.5,z-.75,a*.5-.068,a*.70,sill,.068,.19,.62,LIGHT,9)
            w.oculus(u+side*a*.50,z+a*.364,.53,.11,.21,.612,LIGHT,14)
            for j in range(3):
                t=j*tau/3
                w.oculus(u+side*a*.5+sin(t)*.246,z+a*.364+cos(t)*.246,.205,.045,.207,.613,LIGHT,10)

def buttress(w,u,z,h,width,deep,spire=False):
    for level,(lo,hi) in enumerate([(0,.14),(.14,.54),(.54,.80),(.8,.98)]):
        t=deep*(1-level*.19)
        b=width*(1-level*.11)
        a=z+lo*h
        peak=z+hi*h
        w.rect(u-b/2,u+b/2,-t,.06,a,peak,BASE if level==0 else STONE)
        w.block(u,-t/2,peak-.10,b+.15,t+.18,.20,LIGHT)
        if level<3: w.block(u,-t/2,peak+.07,b+.04,t+.06,.14,BASE)
    if spire:
        x,y,p=w.p(u,-deep*.23,z+h*.98)
        finial(x,y,p,width*.4,h*.18)

def hall():
    group('C01_GreatHall__ashlar')
    # Finished level at z=0. The hall furnishings are in a separate collection.
    box((-62,-37,-.42),(44.85,18.86,.84),'floor')
    for k in (0,1):
        w=Wall(-62,-46+18*k,k*pi)
        for i in range(8):
            hall_window(w,-19.25+i*5.5,1.625,4,13,5.5,15.5)
        for i in range(9): buttress(w,-22+i*5.5,0,15.5,1.15,1.8,True)
        for z,d,h,m in [(.32,.29,.64,BASE),(.88,.22,.18,LIGHT),(3.4,.14,.23,LIGHT),
                         (14.6,.10,.23,BASE),(14.9,.15,.20,LIGHT),(15.28,.25,.41,BASE)]:
            w.block(0,-d*.5,z,44.3,d+.07,h,m)
        for i in range(64):
            w.block(-21.65625+.6875*i,-.12,14.29,.25,.36,.39,LIGHT)
    east,west=Wall(-40,-37,pi/2),Wall(-84,-37,-pi/2)
    hall_window(west,0,4.1,5,20,11.0,20.26,True)
    for sign in (-1,1):
        west.rect(min(sign*5.5,sign*8.2),max(sign*5.5,sign*8.2),0,.8,0,15.5)
        west.slab([(sign*8.2,15.5),(sign*5.5,15.5),(sign*5.5,20.26)][:: -sign],0,.8,STONE)
    west.slab([(-5.50,20.26),(5.50,20.26),(0,28.75)],0,.8,STONE)
    east.aperture(0,16.4,0,0,2,3.52,2.78,15.5,0,.8)
    for i in range(4):
        east.arch(0,3.52,2+i*.176,2.78+i*.176,0,.176,-.55+i*.115,.12,LIGHT if i%2==0 else BASE)
    east.slab([(-8.2,15.5),(8.2,15.5),(0,28.75)],0,.8,STONE)
    for i in range(-2,3):
        east.lancet(i*1.72,8.35,1.23,10.6-1.25*abs(i),rich=True,m='glass')
    for w in (east,west):
        for side in (-1,1):
            for u in (5.25,8.65):
                buttress(w,side*u,0,16 if u>6 else 20.6,1.22,1.55,True)
            beam(w.p(side*9.65,-.22,14.94),w.p(0,-.22,29.47),.274,LIGHT,8)
            beam(w.p(side*9.65,-.23,15.23),w.p(0,-.23,29.80),.159,'trim',8)
        finial(*w.p(0,-.11,29.51),.24,2.69,True)
    group('C02_GreatHall__slating')
    # Outer pitch 1.5, inner pitch defined at inside edge of side walls.
    east.slab([(-9.53,14.71),(-8.22,14.71),(-8.20,15.25),(0,28.75),
               (8.2,15.25),(8.22,14.71),(9.53,14.71),(0,29.49)],-.20,44.20,'slate')
    for x in (-40,-84):
        # small closures at the two verge returns
        for si in (-1,1):
            outer=Wall(x,-37,pi/2)
            # Narrow edge fillets below the verge.
            beam(outer.p(si*8.2,0,15.4),outer.p(0,0,28.75),.20,BASE,8)
    for i in range(17):
        for s in (-1,1):
            beam((-84+i*2.75,-37+s*9.5,14.79),(-84+i*2.75,-37,29.52),.047,'lead',5)
    box((-62,-37,29.50),(44.6,.34,.39),'lead')
    for s in (-1,1):
        box((-62,-37+s*9.48,14.83),(44.8,.33,.28),'lead')
        for j in range(7):
            x=-78.5+j*5.5
            wy=-37+s*6.74
            w=Wall(x,wy,pi if s==1 else 0)
            w.rect(-.81,.81,0,2.55,18.76,20.94,STONE)
            w.lancet(0,19.02,.82,1.79,rich=True)
            w.slab([(-1.04,20.94),(1.04,20.94),(0,22.80)],-.23,3.22,'slate2')
            w.slab([(-.81,20.94),(.81,20.94),(0,22.32)],-.25,-.20,BASE)
    group('C03_GreatHall__ridge_lantern')
    x,y=-56.5,-37
    cyl((x,y,29.35),1.58,3.35,BASE,8,pi/8)
    cyl((x,y,31.02),1.98,.42,LIGHT,8,pi/8)
    cyl((x,y,32.04),1.51,1.95,'dark',8,pi/8)
    for i in range(8):
        a=(i+.5)*pi/4
        cyl((x+1.49*cos(a),y+1.49*sin(a),32.18),.16,2.28,LIGHT,8)
    for h in (31.53,32.01,32.49,32.94): cyl((x,y,h),1.68,.16,'lead',8,pi/8)
    cone((x,y,33.83),2.17,1.29,1.34,'slate',8,pi/8)
    cone((x,y,38.17),1.29,.095,7.37,'slate2',8,pi/8)
    finial(x,y,41.82,.19,1.97,True)

def viaduct():
    group('C04_Viaduct__arches')
    x,y=-27,-29
    dx,dy=57,13
    a=atan2(dy,dx)
    L=hypot(dx,dy)
    w=Wall(x,y,a)
    n=7
    bay=L/n
    deck=3.22
    inner=bay*.393
    z=-6.67
    for j in range(n):
        u=(j+.5)*bay
        w.aperture(u,bay,-39,-39,inner,z,4.30,-.63,-deck,deck,BASE)
        for side in (-1,1):
            d=side*deck
            w.arch(u,z,inner,4.3,z,.32,d-.16,d+.16,STONE,10)
            w.arch(u,z,inner+.32,4.62,z,.13,d-.22,d+.22,LIGHT,10)
            w.block(u,d,-1.87,.39,.52,.87,LIGHT)
            # Small blind spandrel openings.
            for jx in (-1,1):
                xx=u+jx*bay*.323
                w.block(xx,d,-2.3,.29,.146,1.01,'dark')
    for j in range(n+1):
        u=j*bay
        w.block(u,0,-26.88,2.21,7.19,24.55,BASE)
        w.block(u,0,-10.26,2.08,6.91,7.83,BASE)
        w.block(u,0,-6.60,2.41,7.29,.54,STONE)
        for side in (-1,1):
            p=lambda zz:w.p(u,side*3.08,zz)
            cyl(p(-22.94),1.34,31.78,BASE,8,pi/8+a)
            cyl(p(-6.99),1.42,.46,STONE,8,pi/8+a)
            cyl(p(-6.63),1.48,.23,LIGHT,8,pi/8+a)
            cone(p(-6.03),1.33,.79,1.02,STONE,8,pi/8+a)
            cyl(p(-3.01),.78,5.03,STONE,8,pi/8+a)
            cyl(p(-.46),.91,.39,LIGHT,8,pi/8+a)
            cyl(p(.58),.64,1.71,STONE,8,pi/8+a)
            cyl(p(1.43),.76,.22,LIGHT,8,pi/8+a)
            cone(p(1.78),.68,.18,.50,BASE,8,pi/8+a)
            finial(*p(1.98),.19,1.62)
    group('C05_Viaduct__parapets')
    w.rect(-1.4,L+1.4,-3.36,3.36,-.8,-.13,LIGHT)
    w.rect(-1.45,L+1.45,-3.45,3.45,-.38,-.16,BASE)
    w.rect(-.4,L+.4,-3.24,3.24,-.16,.065,'floor')
    for side in (-1,1):
        w.block(L*.5,3.065*side,.245,L,.423,.38,STONE)
        w.block(L*.5,3.065*side,1.20,L,.41,.21,LIGHT)
        for i in range(7*13):
            u=(i+.5)*L/91
            if i%13 not in (0,12): w.block(u,3.065*side,.742,.216,.34,.72,STONE)
        for j in range(7):
            u=(j+.5)*bay
            for t in (-1,1):
                w.block(u+t*.41,3.23*side,-.64,.25,.47,.96,LIGHT)

def turret(x,y,bottom,eave,r,top,corbel=False,spire=True,high=False):
    """Flanking round bartizan or turret."""
    n=16 if r>1.8 else 12
    h=eave-bottom
    cyl((x,y,bottom+h*.5),r,h,STONE,n)
    if corbel:
        cone((x,y,bottom-r*.95),r*.167,r,r*1.92,BASE,n)
        for i in range(3): cyl((x,y,bottom-i*.25*r),r*(1.12-.10*i),.13*r,LIGHT,n)
    else:
        cyl((x,y,bottom+.40),r*1.13,1.14,BASE,n)
        cyl((x,y,bottom+1.05),r*1.16,.24,LIGHT,n)
    sill=eave-min(4.8,h*.72)
    levels=[sill]
    if high: levels.extend([sill-5.25*k for k in range(1,ceil((sill-bottom-1.2)/5.25))])
    for z in levels:
        for i in range(4 if r<2.2 else 6):
            a=i*tau/(4 if r<2.2 else 6)
            w=Wall(x+r*sin(a),y-r*cos(a),a)
            w.lancet(0,z,min(.85,r*.49),min(2.79,h*.5))
        if r>2: cyl((x,y,z-.33),r+.092,.18,LIGHT,n)
    cyl((x,y,eave-.94),r+.12,.26,LIGHT,n)
    cone((x,y,eave-.43),r,r+.28,.54,BASE,n)
    cyl((x,y,eave-.08),r+.29,.263,LIGHT,n)
    if spire:
        if r>1.72: tower_trim(x,y,r,eave,top,bottom,corbel)
        ht=top-eave
        cone((x,y,eave+.064*ht),r*1.16,r*.87,ht*.128,'slate2',n)
        cone((x,y,eave+.564*ht),r*.87,.04,ht*.872,'slate',n)
        finial(x,y,top-.20,min(.17,r*.092),max(.89,r*.88),True)
    else:
        for i in range(n//2):
            a=i*tau/(n//2)
            box((x+r*cos(a),y+r*sin(a),eave+.49),(.54,r*.41,.96),STONE,a)

def keep():
    group('C06_GrandStaircase__drum')
    x,y=-53,-10
    n=56
    # Tapered lower storeys with a projecting machicolated wall head.
    for z,z2,r1,r2,m in [(-.85,2.61,14.83,14.25,BASE),(2.61,4.0,14.22,13.55,STONE),
                          (4,24.5,13.55,13.13,STONE),(24.5,46.4,13.12,13.12,STONE),
                          (46.4,47.52,13.12,13.85,BASE),(47.52,53.54,13.85,13.85,LIGHT)]:
        cone((x,y,(z+z2)/2),r1,r2,z2-z,m,n)
    for z,r,h,m in [(3.97,13.82,.35,LIGHT),(8.83,13.66,.22,LIGHT),(24.45,13.45,.41,BASE),
                    (24.8,13.38,.23,LIGHT),(44.17,13.40,.26,LIGHT),(46.2,13.34,.26,LIGHT),
                    (47.45,14.10,.51,LIGHT),(52.12,14.02,.16,BASE),
                    (52.58,14.31,.38,STONE),(53.27,14.46,.77,BASE),(53.77,14.56,.29,LIGHT)]:
        cyl((x,y,z),r,h,m,n)
    # The window columns follow the drum. The pattern is discontinuous at the
    # two roof junctions, where the staircase would meet adjoining ranges.
    for i in range(28):
        a=tau*i/28
        for j,z in enumerate((5.5,11.5,17.8,21.13,27.4,33.2,38.9,48.3)):
            if (i+j*5)%7==1 and j not in (4,7): continue
            if (11<=i<=22 or i in (3,4)) and z<18: continue
            r=13.55-.42*min(1,(z-4)/20.5) if z<46 else 13.85
            w=Wall(x+r*sin(a),y-r*cos(a),a)
            if j==7:
                for u in (-.47,.47):
                    w.lancet(u,z,.63,2.83)
                w.block(0,-.15,z-.25,1.99,.53,.19,'trim')
            elif i%3 or j<4:
                w.lancet(0,z,.73 if j<4 else .86,2.31 if j!=3 else 1.93)
            else:
                w.lancet(0,z,1.35,3.42,rich=True)
        for k in (0,1):
            t=a+k*tau/56
            w=Wall(x+13.1*sin(t),y-13.1*cos(t),t)
            w.block(0,-.23,45.92,.51,.72,1.03,LIGHT)
            w.block(0,-.46,46.79,.72,.97,.78,LIGHT)
            w.block(0,-.89,52.5,.48,.61,.67,STONE)
    group('C07_GrandStaircase__spire')
    # Swept eaves and the steep main conical roof.
    for z,z2,r1,r2,m in [(53.9,54.63,15.06,14.53,'lead'),(54.63,56.61,14.53,12.99,'slate2'),
                          (56.61,58.92,12.99,11.84,'slate'),(58.92,88.81,11.84,.34,'slate')]:
        cone((x,y,(z+z2)/2),r1,r2,z2-z,m,72)
    for i in range(36):
        a=i*tau/36
        def at(r,z):return (x+r*cos(a),y+r*sin(a),z)
        beam(at(11.84,58.91),at(.341,88.82),.041,'lead',4)
        beam(at(11.84,58.91),at(13.01,56.57),.048,'lead',4)
        if i%3==0:
            tx,ty,z=at(13.26,56.05)
            w=Wall(tx,ty,a+pi/2)
            w.rect(-.76,.76,0,2.50,54.87,57.79,BASE)
            w.lancet(0,55.63,.74,1.85)
            w.slab([(-1,57.8),(1,57.8),(0,60.37)],-.17,2.85,'slate2')
    finial(x,y,88.64,.30,3.46,True)
    keep_detail(x,y)
    group('C08_Headmasters__nested_bartizans')
    # Three cantilevered, steeply pitched circular oriels.
    for a,r,b,e,h in [(-1.14,3.61,32,52.12,67.71),(-.742,2.28,32.73,49.33,60.54),
                      (-1.54,2.11,32.81,49.78,60.99)]:
        rad=13.40
        tx,ty=x+rad*sin(a),y-rad*cos(a)
        turret(tx,ty,b,e,r,h,True,high=True)
        for j in (-1,0,1):
            t=a+j*.65
            w=Wall(tx+(r+.01)*sin(t),ty-(r+.01)*cos(t),t)
            w.block(0,-.076,(b+e)/2,.18,.24,e-b,LIGHT)
    # Scale the whole profile about the drum centre, keeping the bartizans
    # and every window registered with the taper.
    for name,(v,f,m) in parts.items():
        if name.startswith(('C06_','C07_','C08_')):
            v[:]=[(x+(px-x)*.956, y+(py-y)*.956, pz*.912) for px,py,pz in v]
    group('C09_GrandStaircase__side_towers')
    for tx,ty,r,h,peak in [(-39.02,-12.36,4.24,34,52),(-44.33,1.81,3.78,29.92,49.62)]:
        turret(tx,ty,-.26,h,r,peak,False,high=True)

def range_house(x,y,length,width,eave,ridge,angle=0,bays=7,stories=3,
                rich=False,dormers=True,chimneys=False,body=STONE):
    """Closed massing for secondary ranges. Local +X follows the roof ridge."""
    fw=Wall(x,y,angle)
    box((x,y,eave*.5-.29),(length,width,eave+.58),body,angle)
    for z,h,t,m in [(.49,1,.43,BASE),(1.23,.23,.5,LIGHT),
                    (eave-.95,.36,.28,BASE),(eave-.42,.28,.46,LIGHT)]:
        box((x,y,z),(length+t,width+t,h),m,angle)
    for i in range(1,stories):
        box((x,y,eave*i/stories+.05),(length+.22,width+.22,.29),LIGHT,angle)
    roof_crest(fw,length,width,eave,ridge-eave,bays)
    end=Wall(*fw.p(length*.5,0,0)[:2],angle+pi/2)
    end.slab([(-width*.5,eave-.16),(width*.5,eave-.16),(0,ridge-.41)],0,length,body)
    end.slab([(-width*.5-.54,eave-.35),(-width*.5-.28,eave-.68),(0,ridge-.19),
              (width*.5+.28,eave-.68),(width*.5+.54,eave-.35),(0,ridge+.27)],-.41,length+.41,'slate')
    fw.block(0,0,ridge+.14,length+.85,.36,.31,'lead')
    for side in (-1,1):
        ew=Wall(*fw.p(side*length*.5,0,0)[:2],angle+side*pi/2)
        for i in (1,-1):
            beam(ew.p(i*(width*.5+.56),-.40,eave-.26),ew.p(0,-.40,ridge+.42),.16,LIGHT,6)
        ew.lancet(0,eave+1.12,1.4,min(ridge-eave-1.55,3.25),rich=True)
        for j in range(stories):
            for k in (-1,1): ew.lancet(k*.235*width,j*eave/stories+1.62,1.08,min(3.62,eave/stories*.56))
        sw=Wall(*fw.p(0,side*width*.5,0)[:2],angle+(pi if side==1 else 0))
        pitch=length/bays
        for i in range(bays):
            u=(i+.5)*pitch-length*.5
            for j in range(stories):
                h=min(3.78,eave/stories*.54)
                z=j*eave/stories+1.55
                ornate=rich and j==stories-1
                if ornate:
                    sw.lancet(u,z,min(1.94,pitch*.64),h,rich=True)
                elif pitch>4 and j==0:
                    for t in (-.154,.154):sw.lancet(u+pitch*t,z,pitch*.17,h)
                else: sw.lancet(u,z,min(1.21,pitch*.37),h)
            if i>0:
                end_u=u-.5*pitch
                if rich and i%2==0:
                    buttress(sw,end_u,0,eave,.76,1.02,rich and i%4==0)
                else:
                    sw.block(end_u,-.16,eave*.47,.52,.38,eave*.94,body)
                    sw.block(end_u,-.2,eave*.86,.69,.55,.18,LIGHT)
            if dormers and (i%2==0 or pitch>5):
                rise=min(3.45,.45*(ridge-eave))
                d=rise*.42*(width+1)/(ridge-eave)
                sw.rect(u-.75,u+.75,d,2*d+1,eave+rise*.35,eave+rise*1.41,body)
                sw.block(u,d,eave+rise*1.07,.68,.126,rise*.51,'glass')
                sw.slab([(u-.95,eave+rise*1.38),(u+.95,eave+rise*1.38),
                         (u,eave+2*rise)],d-.26,2*d+1.61,'slate2')
        if chimneys:
            for delta in (-.52,.52):
                zz=ridge+.82
                u=side*length*.324+delta
                fw.block(u,side*width*.064,zz-1,.684,.92,4.4,BASE)
                fw.block(u,side*width*.064,zz+1.1,.88,1.085,.19,LIGHT)

def arcade(x,y,length,a,bays,h=7.6,width=2.75,plinth=-.14):
    """Open cloister using front and rear arcades with a stone flagged walk."""
    w=Wall(x,y,a)
    w.block(0,0,plinth-.14,length+.11,width+.1,.44,'floor')
    pitch=length/bays
    half=pitch*.414
    rise=half*1.27
    spring=h-.94-rise
    for side in (1,-1):
        sidewall=Wall(*w.p(0,side*width*.5,0)[:2],a+(pi if side==1 else 0))
        for i in range(bays):
            u=(i+.5)*pitch-length*.5
            sidewall.aperture(u,pitch,plinth,plinth,half,spring,rise,h,0,.438)
            sidewall.arch(u,spring,half,rise,plinth,.14,-.121,.17,LIGHT,6)
            if i%2==0 or h>=7: gothic_spandrels(sidewall,u,spring,half,rise)
            if i:
                sidewall.block(u-pitch*.5,.171,spring-.08,pitch*.26,.81,.198,LIGHT)
                sidewall.block(u-pitch*.5,.171,.32,pitch*.26,.81,.57,BASE)
        sidewall.block(0,.08,h-.39,length,.65,.208,LIGHT)
    w.block(0,0,h-.021,length,width+.67,.265,'slate')
    w.block(0,0,h+.22,length-.13,width+.32,.31,BASE)
    for side in (-1,1):
        w.block(0,side*(width*.5-.09),h+.62,length,.39,.63,STONE)
        w.block(0,side*(width*.5-.09),h+.97,length,.47,.13,LIGHT)
        for i in range(bays*2+1):
            w.block(i*pitch*.5-length*.5,side*(width*.5-.09),h+1.27,.82,.41,.54,LIGHT)

def dial(w,z,r):
    """Counterweighted gilded dial on the face of the clock tower."""
    w.oculus(0,z,r*.85,.21,-.29,-.03,'bronze',36)
    w.oculus(0,z,r,.35,-.41,-.03,'trim',36)
    w.oculus(0,z,r+.35,.14,-.23,.03,BASE,36)
    w.slab([(r*cos(i*tau/36),z+r*sin(i*tau/36)) for i in range(36)],-.11,.17,'dark')
    for i in range(24):
        t=i*tau/24
        def tick(d): return w.p(r*sin(t)*d,-.30,z+r*cos(t)*d)
        beam(tick(.95),tick(.72 if i%2==0 else .835),.076 if i%2==0 else .044,'gold',5)
    w.oculus(0,z,r*.54,.056,-.29,-.15,'bronze',28)
    for angle,reach in ((1.19,.71),(-1.11,.91)):
        beam(w.p(-.21*r*sin(angle),-.381,z-.21*r*cos(angle)),
             w.p(reach*r*sin(angle),-.381,z+reach*r*cos(angle)),.127,'gold',7)

def square_tower(x,y,side,h,roof,clock=False,round_cap=False,angle=0):
    """Tall square gatehouse with pinnacles at the corners."""
    crown_keep(x,y,side,h,roof,angle,round_cap)
    half=side/2
    box((x,y,h*.5-.66),(side,side,h+1.32),STONE,angle)
    for z,t,d,m in [(1.24,2.6,1.2,BASE),(2.71,.19,1.33,LIGHT),(h*.42,.41,.57,LIGHT),
                    (h*.64,.33,.64,LIGHT),(h-9.7,.77,.8,BASE),(h-9.1,.29,1.06,LIGHT),
                    (h-1.24,.45,.58,BASE),(h-.79,.42,1.11,LIGHT),(h-.29,.41,1.44,BASE)]:
        box((x,y,z),(side+d,side+d,t),m,angle)
    for k in range(4):
        a=angle+k*pi/2
        w=Wall(x+half*sin(a),y-half*cos(a),a)
        if clock and k in (0,2):
            dial(w,h-5.18,min(3.13,side*.26))
        else:
            for i in (-1,0,1):
                w.lancet(i*side*.203,h-8.24,side*.159,6.07,rich=True)
        for j in range(max(2,int((h-12)/5.35))):
            z=3.48+j*5.35
            if z+3.11>h-9.9: continue
            if z<h*.42<z+3.2 or z<h*.64<z+3.2: z-=1.32
            for i in (-1,1): w.lancet(side*i*.19,z,1.19,3.11,rich=False)
        for i in (-1,1):
            u=i*half
            w.block(u,0,h*.46,1.38,1.48,h*.95,BASE)
            tx,ty,_=w.p(u,.025,0)
            if i==1:
                turret(tx,ty,h-10.59,h+.26,side*.097,h+roof*.58,True)
    if round_cap:
        cyl((x,y,h+1.41),side*.53,2.86,LIGHT,8,angle+pi/8)
        cone((x,y,h+2.84+roof*.37),side*.58,.18,roof*.74,'slate',8,angle+pi/8)
        finial(x,y,h+2.84+roof*.74,.19,2.45,True)
    else:
        cone((x,y,h+roof*.105),side*.76,side*.52,roof*.21,'slate2',4,angle+pi/4)
        cone((x,y,h+roof*.605),side*.52,.161,roof*.79,'slate',4,angle+pi/4)
        finial(x,y,h+roof-.15,.214,2.68,True)

def court(x,y,w,l,level=-.01):
    box((x,y,level-.29),(w,l,.58),'floor')
    for sign in (-1,1):
        box((x+sign*(w*.5-.87),y,level+.008),(.31,l-.42,.043),LIGHT)
        box((x,y+sign*(l*.5-.87),level+.008),(w-.42,.31,.042),LIGHT)
    for f in (-1,1):
        for s in (-1,1):
            box((x+s*w*.25,y+f*l*.25,level+.012),(w*.443,l*.43,.038),'tile')
    box((x,y,level+.028),(2.94,2.94,.066),BASE,pi/4)
    box((x,y,level+.053),(2.12,2.12,.048),STONE,pi/4)

def western():
    group('C10_Entrance__cloister')
    court(-28.9,-32.20,22.5,23.13,.038)
    arcade(-30.43,-43.57,20.84,0,5,6.71)
    arcade(-19.74,-38.04,9.31,pi/2,2,6.71)
    arcade(-29.76,-20.49,19.59,0,4,7.54)
    turret(-19.64,-43.62,-.84,10.64,2.15,18.24)
    turret(-19.55,-33.20,-.64,10.90,2.10,19.10)
    turret(-19.78,-20.43,-.65,13.56,2.17,23.21)
    turret(-40.44,-44.11,-.35,20.40,2.05,31.22,False,high=True)
    turret(-40.33,-29.71,-.59,22.79,2.18,34.06,False,high=True)
    group('C11_WestCourt__west_range')
    range_house(-94,-1,46,12,23.1,32,pi/2,9,4,True,True,True)
    turret(-94,-23.49,-.25,25.5,4.2,41.77,False,high=True)
    turret(-100.45,-8.10,-.64,18.22,3.4,31.31,False,high=True)
    group('C12_WestCourt__south_range')
    range_house(-77.5,-18.73,29.22,10,24.19,32.41,0,6,4,True,True,False)
    group('C13_WestCourt__north_range')
    range_house(-68.59,19.5,47,13.22,25.74,35.32,0,10,4,True,True,True)
    turret(-74.61,26.37,-.29,33.37,4.09,52.42,False,high=True)
    turret(-46.12,20.29,-.79,31.49,4.92,54.63,False,high=True)
    group('C14_WestCourt__east_range')
    range_house(-56.0,8.0,16.11,12.41,24.23,32.1,pi/2,4,4,False,True,True)
    court(-75.21,-.36,26.67,26.86,.039)
    arcade(-86.42,-.34,26.58,pi/2,6,6.06)
    arcade(-75.6,11.47,20.2,0,5,6.04)
    group('C15_ClockTower')
    square_tower(-93.1,19.97,14.25,38.95,17.95,True)
    group('C16_NorthernCourt')
    court(-72.55,37.08,35.8,22.7,.061)
    arcade(-72.81,47.62,33.80,0,7,6.35)
    arcade(-89.09,36.79,21.39,pi/2,5,6.45)
    range_house(-54.35,35.23,23.38,9.1,16.76,23.93,pi/2,5,3,False,True,False)
    turret(-55.92,47.69,-.56,16.55,2.51,29.50,False,high=True)
    group('C17_LowerWest__battlements')
    arcade(-34.4,-9.14,15.0,pi/2,3,8.35)
    range_house(-31.77,6.3,28.8,10.2,16.24,25.4,0,6,3,True,True,False)
    turret(-16.77,6.38,-.79,23.10,3.63,39.36,False,high=True)
    turret(-31.62,12.52,-.55,26.39,3.85,45.77,False,high=True)

def eastern():
    group('C18_MiddleCourt__arcades')
    court(47,-7,38,27,.03)
    arcade(47,5.13,37.50,0,8,7.9)
    arcade(47,-18.78,34.52,0,8,6.91)
    # A pass-through arch aligned with the viaduct.
    arcade(30.51,-6.49,23.69,pi/2,5,7.84)
    arcade(63.49,-6.49,23.69,pi/2,5,7.84)
    turret(33.65,-19.67,-.59,12.11,2.21,23.06)
    turret(64.97,-19.49,-.58,13.75,2.50,24.51)
    group('C19_MiddleCourt__west_range')
    range_house(23.02,11.58,41.77,11.57,22.40,31.59,pi/2,9,4,True,True,True)
    square_tower(22.17,-7.29,10.34,26.90,14.62,False,False)
    turret(17.26,17.17,-.79,32.54,3.63,50.32,False,high=True)
    group('C20_MiddleCourt__east_range')
    range_house(70.48,7.21,49.14,11.21,25.43,34.29,pi/2,11,4,True,True,True)
    turret(70.64,-17.66,-.69,28.16,5.51,48.37,False,high=True)
    turret(76.08,3.54,-.35,31.12,3.18,47.40,False,high=True)
    turret(64.91,14.96,-.61,31.51,2.79,45.58,False,high=True)
    group('C21_MiddleCourt__north_range')
    for ax in (33.16,60.84):
        range_house(ax,26.69,15.78,11.2,21.27,28.32,0,4,3,True,False,False)
    # Lower galleries occupy the tower return. An uncovered route behind the
    # shaft connects to the rear portal.
    court(47,12.82,33.1,15.02,.035)
    for ax in (34.44,59.56):
        arcade(ax,13.07,15.04,pi/2,4,8.6,2.38)
    court(47,32.27,25.35,7.71,.055)
    group('C22_NorthWing__long_gallery')
    range_house(49.46,42.36,57.54,13.6,27.24,36.62,0,12,4,True,True,True)
    range_house(48.97,52.67,35.43,8.94,18.33,26.38,0,7,3,False,True,False)
    group('C23_NorthWing__bell_towers')
    for ax in (22.09,76.45):
        square_tower(ax,41.36,13.24,39.52,19.66,False,True)
    turret(48.98,56.88,-.77,31.78,5.07,57.71,False,high=True)
    group('C24_TrainingGrounds__curtain_walls')
    arcade(48.03,66.68,46.98,0,10,5.93)
    for ax in (24.7,71.5):
        turret(ax,66.69,-.33,9.37,2.51,15.92,False,False)
        arcade(ax,56.80,19.56,pi/2,4,5.92)
    group('C25_Glasshouses')
    for j in range(3):
        gx=81.77+j*6.79
        gy=13.11+j*3.71
        w=Wall(gx,gy,pi/2)
        w.block(0,0,1.04,24.22,5.85,2.32,BASE)
        w.block(0,0,3.19,24.17,5.66,2.04,'glass')
        end=Wall(gx,gy-12.05)
        end.slab([(-2.85,4.19),(2.85,4.19),(.92,6.68),(-.92,6.68)],0,24.1,'glass')
        for z,d,h in ((2.21,6,.23),(4.16,6,.22),(6.69,1.94,.14)):
            w.block(0,0,z,24.57,d,h,'lead')
        for side in (-1,1):
            for bi in range(15):
                u=bi*24.16/14-12.08
                w.block(u,side*2.844,3.21,.132,.143,2.34,'lead')
                beam(w.p(u,side*2.91,4.18),w.p(u,side*.91,6.73),.086,'lead',6)
            w.block(0,side*1.89,5.478,24.34,.14,.13,'lead')
        end.rect(-.82,.82,-.22,.063,0,3.37,'oak')
        end.block(0,-.129,3.37,2.1,.54,.23,LIGHT)

def covered_walk():
    """Interpretive walkway over the short northern ravine."""
    group('C26_Ravine__timber_walk')
    x,y=-20,19
    dx,dy=34,13
    L=hypot(dx,dy)
    phi=atan2(dy,dx)
    w=Wall(x,y,phi)
    pitch=L/12
    for k in range(2):
        u=k*L
        w.block(u,0,-2.18,4.6,4.85,4.55,BASE)
        w.block(u,0,.035,5.17,5.38,.21,STONE)
        for s in (-1,1):
            tx,ty,_=w.p(u,2.13*s,0)
            turret(tx,ty,-.42,4.5,1.05,8.23)
    for i in range(125):
        w.block((i+.5)*L/125,0,.09,L/125-.007,3.51,.14,'oak')
    for side in (-1,1):
        w.block(L/2,side*1.46,-.285,L,.31,.64,'wood')
        w.block(L/2,side*1.51,1.25,L,.18,.19,'wood')
        w.block(L/2,side*1.51,.43,L,.18,.19,'wood')
        w.block(L/2,side*1.51,3.28,L,.27,.29,'wood')
        for i in range(13):
            u=i*pitch
            w.block(u,side*1.51,1.75,.25,.24,3.53,'wood')
            beam(w.p(u,side*1.93,3.24),w.p(u,0,4.66),.129,'oak',6)
            for k in (-1,1):
                if i==0 and k<0 or i==12 and k>0: continue
                beam(w.p(u,side*1.51,2.13),w.p(u+k*.89,side*1.51,3.29),.12,'oak',5)
            if i<12:
                for j in range(1,8):w.block(u+j*pitch/8,side*1.51,.84,.11,.13,.83,'wood')
            if 1<i<11 and i%2==0:
                w.block(u,side*1.41,-19,.48,.51,38.4,'wood')
                for j in (-1,1):
                    beam(w.p(u,side*1.41,-3.92),w.p(u+j*pitch*.94,side*1.46,-.18),.185,'wood',5)
                for h in (-4.1,-7.4,-12.61,-17.82):
                    w.block(u,0,h,.70,3.65,.34,'oak')
                for h in (-4,-8,-12,-16,-20,-24,-28):
                    beam(w.p(u,1.41*side,h),w.p(u,-1.41*side,h-4),.132,'wood',5)
    end=Wall(x,y,phi-pi/2)
    end.slab([(-2.03,3.23),(0,4.65),(2.03,3.23),(2.03,3.46),(0,4.86),(-2.03,3.46)],0,L,'slate')
    w.block(L/2,0,4.88,L,.23,.21,'lead')
    for i in range(13):w.block(i*pitch,0,3.28,.22,3.49,.21,'oak')
    group('C27_West__terrace')
    court(-28.2,23.05,24.52,16.84,.031)
    arcade(-29.1,30.92,20.88,0,5,5.73,2.09)
    arcade(-39.16,22.9,16.12,pi/2,4,5.69,2.27)
    turret(-18.39,30.92,-.84,12.6,2.86,22.73)
    turret(-39.16,30.92,-.74,13.97,2.26,23.49)

def entry_details():
    group('C28_GreatHall__entry_portal')
    w=Wall(-40,-37,pi/2)
    for s in (-1,1):
        # Splayed stone entrance and paired exterior lanterns.
        u=s*3.41
        x,y,_=w.p(u,-.61,0)
        w.block(u,-.09,2.63,.52,.21,1.48,'iron')
        beam(w.p(u,-.1,2.05),w.p(u,-.66,2.79),.066,'bronze')
        beam(w.p(u,-.1,2.72),w.p(u,-.7,2.75),.069,'bronze')
        cyl((x,y,3.06),.225,.61,'lit',8)
        cone((x,y,3.57),.35,.04,.41,'iron',8)
        cone((x,y,2.69),.11,.29,.21,'iron',8)
        for i in range(8):
            t=tau*i/8
            cyl((x+.226*cos(t),y+.226*sin(t),3.06),.022,.69,'iron',6)
        for h in (2.75,2.93,3.31,3.39):
            cyl((x,y,h),.262,.041,'bronze',8)
        for i in range(3):
            h=1.03+i*1.16
            for j in range(3):w.block(s*(2.11+.17*j),-.23+.105*j,h,.214,.761,.063,'trim')
        w.block(u,-.081,5.96,.91,.183,2.07,BASE)
        w.arch(u,6.32,.42,.66,4.8,.126,-.263,.089,LIGHT,8)
        w.slab([(u-.31,5.22),(u,4.99),(u+.31,5.22),(u+.31,6.17),(u-.31,6.17)],-.215,-.137,'bronze')
        w.block(s*3.88,-.09,1.01,2.13,.19,.21,LIGHT)
        w.block(s*3.88,-.1,.32,2.17,.26,.59,BASE)
    w.block(0,-.18,7.62,10.79,.429,.19,LIGHT)
    w.block(0,-.061,7.83,10.59,.19,.28,BASE)
    for i in range(-10,11):
        w.block(.474*i,-.118,7.418,.212,.323,.238,LIGHT)

def glass_grille(w,u,a,sill,tip,west):
    """Leaded diagonals cut to the rectilinear portion of each light.
    Each lattice strap is visible from the nave and from the shore."""
    z=tip-1.38*a
    count=6 if west else 3
    cell=(2*a/count)/3
    height=z-sill
    width=2*a
    vs=[]; fs=[]
    for direction in (1,-1):
        for k in range(-int(height/cell*1.25)-2,int(width/cell)+1):
            x0=k*cell
            y0=max(0.,-x0*1.47)
            y1=min(height,(width-x0)*1.47)
            if y1-y0<.05: continue
            b=x0+y0/1.47; c=x0+y1/1.47
            for d in (.373+direction*.002,.426+direction*.002):
                i=len(vs)
                for x,y in [(b-.018,y0),(b+.018,y0),(c+.018,y1),(c-.018,y1)]:
                    vs.append(w.p(u+direction*(x-a),d,y+sill))
                fs.append((i,i+1,i+2,i+3)[::1 if (d<.4)==(direction==1) else -1])
    mesh(vs,fs,'lead')
    for s in (1,-1):
        # Lead fillets outline coloured perimeter lights.
        for f in (.39,.70):
            x=u+s*(a-.17)
            w.block(x,f,(sill+z)*.5,.056,.067,height,'lead')
    for i in range(count):
        x=u-a+2*a/count*(i+.5)
        wz=z+.26*a-1.56*a/count
        b=a/count-.076
        # Interior stone cusps soften the meeting of the lancets.
        for side in (-1,1):
            px=x+side*b*.554
            arc=[(px+side*b*.442*cos(k*pi/10),wz-.11+b*.482*sin(k*pi/10)) for k in range(10)]
            left=[(px+side*b*.442*.845*cos(k*pi/10),wz-.11+b*.482*.845*sin(k*pi/10)) for k in range(10)]
            w.bands(left[:: -side],arc[:: -side],.262,.574, LIGHT)
        for z2 in (sill+.09,wz-.29):
            for side in (-1,1):
                w.block(x+side*(b+.03),.411,z2,.20,.573,.119,'trim')

def pinnacle(x,y,z,r,h,mat=STONE):
    """Stepped gablets, finial and four ribbed outer arrises."""
    cyl((x,y,z+h*.132),r,h*.264,mat,8,pi/8)
    cyl((x,y,z+h*.255),r*1.13,h*.035,LIGHT,8,pi/8)
    cone((x,y,z+h*.322),r*1.13,r*.789,h*.10,BASE,8,pi/8)
    cone((x,y,z+h*.638),r*.788,r*.084,h*.532,mat,8,pi/8)
    finial(x,y,z+h*.891,.22*r,h*.16)
    for s in range(4):
        a=s*pi/2
        for k in range(3):
            t=k*.166+.399
            rr=(.834-.219*k)*r
            cone((x+cos(a)*rr,y+sin(a)*rr,z+h*t),.157*r,.084*r,.062*h,LIGHT,4,pi/4)

def abbey():
    group('C29_GreatHall__flying_buttresses')
    # Arch over the footpath. Offset from the aisle to reveal each window bay.
    for side in (0,1):
        w=Wall(-62,-46+18*side,pi*side)
        for i in range(9):
            u=-22+5.5*i
            outer=5.65 if not side else 4.55
            if i==0 or i==8:outer-=.24
            if side and i in (0,1,7,8):continue
            apron=outer+1.02
            for bottom,top,back,breadth,m in [
                (-.8,1.13,.61,1.96,BASE),(1.13,3.78,.46,1.72,STONE),
                (3.78,7.74,.29,1.42,STONE),(7.74,10.14,.14,1.20,STONE)]:
                w.rect(u-breadth*.5,u+breadth*.5,-outer-back-.48,-outer+.75,bottom,top,m)
                depth=back+1.44
                w.block(u,-outer+.128-back*.5,top-.104,breadth+.21,depth,.222,LIGHT)
                w.block(u,-outer+.122-back*.5,top-.337,breadth+.074,depth-.064,.151,BASE)
            # Separate portions of the flying arch carry the sloping weathering.
            x,y,_=w.p(u,-outer,0)
            q=Wall(x,y,w.a+pi/2)
            inn=[(.44+(outer-.66)*(1-cos(t*pi/22)),6.98+5.18*sin(t*pi/22)) for t in range(12)]
            out=[(v,10.1+(v-.44)*4.32/(outer-.66)) for v,h in inn]
            # Raking coping over the pitched upper surface.
            q.bands(inn,[(v,max(z+.54,h)) for (v,z),(_,h) in zip(inn,out)],-.444,.444,STONE)
            q.bands(inn,[(v-.022,z+.205) for v,z in inn],-.565,.565,LIGHT)
            q.bands(out,[(v,z+.229) for v,z in out],-.582,.582,BASE)
            for t in range(5):
                q.block(-.648,0,5.18+t*.49,.235,1.29,.117,BASE)
            # Small trefoil polychrome niches on the blind faces.
            w.arch(u,6.27,.343,.618,4.57,.081,-outer-.944,-outer-.73,BASE,5)
            w.slab([(u-.325,4.56),(u+.325,4.56)]+arch_curve(u,6.27,.325,.60,4)[::-1],
                   -outer-.79,-outer-.73,'glass')
            pinnacle(x,y,10.15,.682,5.71 if i%2==0 else 4.68)
            for s in (-1,1):
                w.block(u+s*.382,-outer-.625,8.91,.206,.245,1.94,LIGHT)
                w.block(u+s*.33,-.77,11.11,.215,.245,5.77,LIGHT)
        for j in range(8):
            u=-19.25+j*5.50
            glass_grille(w,u,1.625,4.,13.,False)
            # Subdivided architrave with projecting alternating voussoirs.
            inner=arch_curve(u,10.7575,1.857,2.4745,10)
            outer=arch_curve(u,10.7575,2.013,2.6305,10)
            for i in range(20):
                w.bands(inner[i:i+2],outer[i:i+2],-.244-.024*(i%2),-.116,LIGHT if i%5 else STONE)
            for sign in (-1,1):
                w.block(u+sign*1.984,-.121,7.38,.162,.311,6.78,BASE)
            for k in range(2):
                w.lancet(u+(-.823 if k else .823),1.34,.414,1.456,m='dark')
            # Blind upper frieze and projecting lead gargoyle.
            for k in range(5):
                w.block(u+(k-2)*.798,-.16,14.062,.414,.134,.35,BASE)
    group('C30_GreatHall__rose_and_verges')
    for j,w in enumerate([Wall(-40,-37,pi/2),Wall(-84,-37,-pi/2)]):
        if j: glass_grille(w,0,4.1,5.,20.,True)
        z=22.57
        w.slab([(2.364*cos(i*tau/40),z+2.364*sin(i*tau/40)) for i in range(40)],-.086,.14,'glass')
        for r,t,d,m in [(2.44,.19,-.246,BASE),(2.289,.123,-.311,LIGHT),
                        (1.983,.15,-.228,STONE),(.88,.097,-.24,LIGHT),(.399,.09,-.297,BASE)]:
            w.oculus(0,z,r,t,d,.018,m,36)
        for i in range(12):
            a=i*tau/12
            w.oculus(1.484*cos(a),z+1.484*sin(a),.291,.089,-.211,.062,LIGHT,12)
            b=a+pi/12
            beam(w.p(.382*cos(b),-.177,z+.382*sin(b)),w.p(2.13*cos(b),-.177,z+2.13*sin(b)),.069,STONE,5)
        for s in (-1,1):
            for i in range(10):
                w.block(s*(.635+i*.845),-.29,28.935-i*1.28,.367,.39,.76,LIGHT)
    # Ridge capping, slate courses, service chimneys.
    for s in (1,-1):
        for i in range(21):
            y=i*.443+.172
            z=29.49-y*14.78/9.53
            box((-62,-37+s*y,z), (44.31,.058,.113),'slate')
        for i in range(15):
            x=-82+i*2.86
            y=-37+s*9.41
            box((x,y,14.683),(.22,.45,.43),BASE)
    for i in range(59):
        x=-83.53+i*.737
        box((x,-37,29.76),(.511,.205,.481),'lead')
        cone((x,-37,30.165),.187,.028,.43,'bronze',4,pi/4)
    group('C31_GreatHall__apron')
    for sign in (-1,1):
        box((-62,-37+sign*9.02,-.323),(49.81,4.76,.712),'floor')
        box((-62+sign*21.85,-37,-.323),(5.97,13.26,.712),'floor')
    box((-62,-37,-.43),(50.18,23.15,.79),BASE)
    # New landing outside the hall follows its reduced survey footprint.
    for j in range(5):
        x=-42.759+j*.94
        for k in range(-2,3):
            box((x,-37+.973*k,.029),(.929,.954,.098),'stone2' if not k else 'stone')
    for s in (1,-1):
        box((-40.93,-37+s*2.614,.077),(5.05,.346,.148),BASE)
        x=-42.067
        for j in range(3):
            box((x+j*.636,-37+s*5.41,6.623),(.765,1.928,13.45-j*.184),STONE)
            box((x+j*.636,-37+s*5.41,13.43-j*.092),(.93,2.11,.285),LIGHT)

def shore_curtain(route,h):
    """Battered footing rooted in the cut below the court level.
    The visible base projects a different distance along each bay."""
    random=Random(809)
    for j,((x,y),(x1,y1)) in enumerate(zip(route,route[1:])):
        d=hypot(x1-x,y1-y)
        w=Wall(x,y,atan2(y1-y,x1-x))
        n=round(d/3.9)
        pitch=d/n
        walltop=h[j]
        edge=-1.20-.27*(j%2)
        # Wall back against the existing parapet, stepped outward below the water table.
        w.rect(-.33,d+.33,edge,1.04,-9.29,walltop-.67,BASE)
        w.rect(-.33,d+.33,edge-.25,1.04,-21.16,-9.29,BASE)
        for z,t,b,m in [(-9.34,.41,.38,STONE),(-3.98,.19,.09,STONE),
                        (-1.54,.29,.19,STONE),(-.14,.48,.34,BASE),
                        (.16,.147,.47,LIGHT),(walltop-.65,.34,.28,STONE)]:
            w.rect(-.29,d+.29,edge-b,.942,z-t/2,z+t/2,m)
        for i in range(n):
            u=(i+.5)*pitch
            # Occasional stair and drain recesses, partially lost into the hillside.
            if (i+j)%4!=2:
                w.lancet(u,-5.21,.53,2.64,edge,m='dark')
            for v in (-.22,.22):
                b=u+v*pitch
                w.block(b,edge+.36,walltop-.282,1.021,1.64,.94,STONE)
                w.block(b,edge+.36,walltop+.212,1.17,1.76,.16,LIGHT)
                if (i+j)%3==0:
                    w.block(b,edge-.478,walltop-.294,.121,.14,.48,'dark')
            for f in (-.28,0,.28):
                top=walltop-.823
                w.block(u+f*pitch,edge-.05,top-.267,.25,.486,.777,STONE)
        for i in range(n+1):
            u=i*pitch
            extent=random.uniform(1.8,2.74)
            b=random.uniform(.56,.79)
            for a,z in enumerate((-17.4,-9.86,-5.61,-1.05)):
                top=(-9.86,-5.61,-1.05,.13)[a]
                leg=extent*(1-.21*a)
                w.rect(u-b,u+b,edge-leg,edge+.39,z,top,BASE if i%3 else STONE)
                w.block(u,edge-.5*leg,top-.24,b*2+.22,leg+.305,.44,STONE)
                # The weathering inclines toward the wall, breaking the cliff skyline.
                tx,ty,_=w.p(u,edge-leg,0)
                q=Wall(tx,ty,w.a+pi/2)
                q.slab([(-.04,top-.14),(.65,top-.14),(.65,top+.39),(0,top+.04)],-b-.022,b+.022,BASE)
                b*=.915

def shore_watch(x,y,r,h,spire=False):
    """Semi-engaged towers on the curtain wall with deep, corbelled stairs."""
    cone((x,y,-19.41),r*1.52,r,38.82,BASE,16)
    for z in (-33,-29,-18,-12):
        rr=r*(1.-.52*z/38.82)
        cone((x,y,z),rr+.25,rr,.37,STONE,16)
        cyl((x,y,z-.28),rr+.21,.28,BASE,16)
    cyl((x,y,h*.47),r,h*.961,STONE,16)
    for z,rad,t,m in [(-7,r*1.16,.41,BASE),(-.25,r+.27,.54,BASE),(.08,r+.195,.18,LIGHT),
                      (h-2.31,r+.16,.205,BASE),(h-.94,r+.49,.55,BASE),(h-.49,r+.56,.28,LIGHT)]:
        cyl((x,y,z),rad,t,m,16)
    for i in range(16):
        a=i*tau/16
        w=Wall(x+r*sin(a),y-r*cos(a),a)
        w.block(0,-.207,h-1.469,.32,.616,.75,STONE)
        w.block(0,-.051,h-1.88,.231,.433,.515,BASE)
        if i%2==0: w.lancet(0,.82,.328,h-3.54,m='dark')
    if spire:
        cone((x,y,h+.574),r+.71,r*.83,1.8,'slate',16)
        cone((x,y,h+5.0),r*.83,.084,7.12,'slate',16)
        finial(x,y,h+8.48,.19,2.48,True)
    else:
        cyl((x,y,h-.234),r+.49,.27,'floor',16)
        for i in range(8):
            a=i*tau/8
            w=Wall(x+(r+.14)*sin(a),y-(r+.14)*cos(a),a)
            w.block(0,0,h+.361,r*.496,.701,1.073,STONE)
            w.block(0,0,h+.941,r*.515,.818,.146,LIGHT)

def curtain():
    group('C32_West__fortifications')
    shore_curtain([(-111,-18),(-108,-28),(-101,-39),(-93,-48),(-82,-53.74),(-73,-56.49)],
                   [3.32,3.7,3.4,2.83,1.76])
    shore_curtain([(-66.67,-56.61),(-46,-53.74),(-31,-51),(-15.5,-48.25),(-15.5,-39.75)],
                   [1.55,2.21,2.84,3.28])
    shore_watch(-94,-48,3.37,8.33)
    shore_watch(-108.2,-28.42,2.95,10.58,True)
    shore_watch(-16.29,-47.51,2.79,6.14)
    group('C33_East__fortifications')
    shore_curtain([(30,-29),(42,-35),(55,-37),(68,-35),(78,-29),(87,-20)],
                  [4.69,4.21,3.48,4.78,5.14])
    shore_watch(30.62,-28.56,3.37,9.24)
    shore_watch(67.69,-34.19,3.11,9.09,True)
    shore_watch(85.47,-21.86,3.17,8.69)
    group('C34_Viaduct__cutwaters')
    x,y=-27,-29
    L=hypot(57,13)
    w=Wall(x,y,atan2(13,57))
    for i in range(1,7):
        u=i*L/7
        for s in (-1,1):
            px,py,_=w.p(u,3.08*s,0)
            cone((px,py,-27.0),1.994,1.341,21.55,BASE,8,pi/8+w.a)
            for h,r in [(-29,1.867),(-22,1.647),(-16.2,1.48),(-11.6,1.44)]:
                cyl((px,py,h),r,.718,STONE,8,pi/8+w.a)
                cyl((px,py,h+.38),r+.104,.172,BASE,8,pi/8+w.a)
            for d in (-1,1):
                w.block(u+.47*d,s*3.604,-3.21,.207,.34,4.17,LIGHT)
    deck=3.22
    inner=(L/7)*.393
    for j in range(7):
        u=(j+.5)*L/7
        c=arch_curve(u,-6.67,inner+.077,4.377,14)
        d=arch_curve(u,-6.67,inner+.353,4.653,14)
        for i in range(28):
            t=.215+(i%3)*.026
            for s in (-1,1):
                w.bands(c[i:i+2],d[i:i+2],s*deck-t,s*deck+t,BASE if i%4==0 else STONE)
        for s in (-1,1):
            for i in range(5):
                b=u+(i-2)*1.28
                w.block(b,3.324*s,-.662,.273,.52,.712,STONE)
                w.block(b,3.28*s,-.992,.187,.368,.319,BASE)
            for i in range(11):
                w.block(u+(i-5)*L/91,3.065*s,1.05,.332,.40,.146,LIGHT)
    for i in range(68):
        for j in (-1,1):
            w.block((i+.5)*L/68,2.405*j,.063,L/68-.019,.54,.063,STONE if i%2 else BASE)


def tower_trim(x,y,r,eave,top,bottom,corbel):
    """Corbelled wall head, leaded ribs and sympathetic roof repairs."""
    h=top-eave
    divisions=12 if r<3.7 else 18
    # A short tiled bell-cast gives more projection than a simple conical roof.
    for a,b,d,e in [(1.208,1.104,-.102,.027),(1.113,1.017,.027,.053)]:
        zz0=eave+d*h if d>0 else eave+d
        zz1=eave+e*h
        cone((x,y,(zz0+zz1)/2),r*a,r*b,zz1-zz0,'lead' if d<0 else 'slate2',24)
    cyl((x,y,eave-1.37),r+.051,.168,BASE,24)
    for i in range(divisions):
        a=tau*i/divisions
        wall=Wall(x+r*sin(a),y-r*cos(a),a)
        wall.block(0,-.094,eave-.626,.237,.39,.869,STONE)
        if r>3.7:
            wall.block(0,-.032,eave-1.025,.158,.254,.582,LIGHT)
        if i%2==1:
            def rib(rad,z): return x+rad*sin(a),y-rad*cos(a),z
            beam(rib(r*.871,eave+h*.128),rib(.051,top),.043,'lead',4)
    # Thin corner shafts, reserved for major turrets.
    if r<3.3:return
    for i in range(6):
        a=tau*(i+.5)/6
        tx=x+r*sin(a); ty=y-r*cos(a)
        w=Wall(tx,ty,a)
        base=bottom+.66
        w.block(0,.016,(base+eave-1.3)/2,.45,.46,eave-1.3-base,STONE)
        for j in range(int((eave-base-3)/5.25)+1):
            w.block(0,-.03,eave-1.8-j*5.25,.539,.52,.231,LIGHT)
        if r>=4.2:
            cyl((tx,ty,eave-.19),.399,4.047,LIGHT,8)
            cone((tx,ty,eave+3.335),.56,.01,3.074,'slate2',8)
            w.block(0,-.076,eave+.217,.741,.862,.27,LIGHT)

def keep_detail(x,y):
    # Long engaged shafts between principal window bays.
    for i in range(14):
        a=(2*i+.5)*tau/28
        w=Wall(x+13.085*sin(a),y-13.085*cos(a),a)
        for h,b,t in [(12.81,21.71,1.17),(34.78,20.14,.81),(45.69,1.09,1.28)]:
            w.block(0,-.183,h,t,.684,b,STONE)
            w.block(0,-.51,h,.24,.237,b,LIGHT)
        for z in (12.5,17.68,24.57,33.3,39.54,43.87):
            w.block(0,-.238,z,1.104,.93,.294,BASE)
        # Pinched triangular gablets transition into the upper apron.
        w.slab([(-.7,43.87),(.7,43.87),(0,45.60)],-.83,.01,LIGHT)
        for side in (-1,1):
            w.block(side*.355,-.63,44.044,.143,.337,.47,BASE)
    for i in range(28):
        a=i*tau/28
        w=Wall(x+13.857*sin(a),y-13.857*cos(a),a)
        w.arch(0,49.774,1.008,1.744,48.054,.124,-.267,.024,LIGHT,5)
        w.block(1.53,-.098,49.86,.389,.461,4.26,STONE)
        for k in range(-2,3):
            w.block(.59*k,-.361,52.82,.22,.67,.389,STONE)
    for j in range(22):
        zz=59.55+j*1.26
        rr=11.84-(zz-58.92)/(88.81-58.92)*11.5
        cone((x,y,zz),rr+.046,rr+.012,.121,'slate2' if j in (0,3,8,18) else 'slate',72)
    for i in range(8):
        a=(i+.34)*pi/4
        wx=x+9.027*sin(a);wy=y-9.027*cos(a)
        w=Wall(wx,wy,a)
        w.rect(-.49,.49,0,2.13,65.54,67.98,BASE)
        w.block(0,-.055,67.211,.417,.18,1.01,'dark')
        w.slab([(-.677,67.93),(.677,67.93),(0,69.914)],-.14,2.03,'slate2')

def gothic_spandrels(w,u,spring,a,rise):
    """Cusped tracery below the cloister arch."""
    # Corner lobes have rounded inner edges.
    for s in (1,-1):
        outer=[]; inner=[]
        for k in range(7):
            ang=pi*.79*k/6
            outer.append((u+s*a*(.762+.281*cos(ang)),spring+a*.214*sin(ang)))
            inner.append((u+s*a*(.762+.223*cos(ang)),spring+a*.170*sin(ang)))
        w.bands(inner[::-s],outer[::-s],-.091,.147,LIGHT)
        w.block(u+s*(a+.09),-.055,spring*.52,.121,.254,spring*.936,LIGHT)
        w.block(u+s*(a+.085),-.051,spring-.23,.204,.372,.092,BASE)
        w.block(u+s*(a+.092),-.103,.74,.17,.26,.14,LIGHT)

def roof_crest(w,L,W,z,h,bays):
    """Standing seams, profile caps and paired corbel stacks."""
    for k in range(bays*2):
        u=(k+.5)*L/(bays*2)-.5*L
        for s in (-1,1):
            beam(w.p(u,s*(W*.5+.52),z-.3),w.p(u,0,z+h+.295),.047,'lead',4)
    # Slate breaks catch the grazing light. Keep their value near the main roof.
    for s in (-1,1):
        for j in range(9):
            d=(j+.5)/9
            w.block(0,s*(1-d)*(W*.5+.54),z-.351+d*(h+.62),L+.75,.08,.147,'slate')
    for i in range(bays):
        for sign in (-1,1):
            u=(i+.5)*L/bays-L/2+sign*.26*(L/bays)
            if i%4==1 or i%5==0:
                w.block(u,0,z+h+.406,.449,.435,.825,'lead')

def crown_keep(x,y,side,h,roof,angle,round_cap):
    for k in range(4):
        a=angle+k*pi/2
        w=Wall(x+side*.5*sin(a),y-side*.5*cos(a),a)
        for s in (-1,1):
            u=side*.336*s
            w.block(u,-.172,h*.489,.552,.504,h*.978,STONE)
            w.block(u,-.461,h*.42,.233,.275,h*.83,LIGHT)
            for z in (.11*h,.26*h,.42*h,.64*h,h-9.53,h-2.23):
                w.block(u,-.227,z,.719,.819,.271,LIGHT)
        for j in range(9):
            u=(j-4)*.095*side
            w.block(u,-.295,h-.155,.641,.833,1.215,LIGHT)
            w.block(u,-.296,h+.48,.735,.978,.173,BASE)
            w.block(u,-.245,h-1.418,.354,.691,.822,STONE)
        for j in range(15):
            u=(j-7)*.059*side
            w.block(u,-.23,h-9.98,.287,.693,.753,STONE)
        # Offset pilasters with canopied blind niches under the belfry.
        w.block(0,-.115,(h-10.41)/2,.711,.407,h-10.41,BASE)
        for i in range(int(h/5)-2):
            w.block(0,-.327,2.74+i*5.18,.836,.589,.227,STONE)
        if round_cap:
            # Stepped out quadrants of the belfry roof, pinned at upper corners.
            w.block(0,.072,h+1.41,side*.32,.81,2.98,BASE)
            for j in range(4):
                w.block((j-1.5)*side*.057,-.352,h+1.44,.39,.251,1.978,'dark')
            w.block(0,-.397,h+2.525,side*.348,.476,.241,LIGHT)
            w.slab([(-side*.183,h+2.71),(side*.183,h+2.71),(0,h+6.236)],-.654,3.44,'slate2')

def extra_ranges():
    """Inset volumes break the isolated outline of the two wards."""
    group('C35_East__stair_cores')
    # A steep, narrow stair tower at the eastern gate and a secondary hanging
    # shaft rising out of its return elevation.
    turret(13.96,-3.94,-.48,36.43,3.721,51.81,False,True,True)
    turret(13.071,-7.23,12.58,31.04,1.746,39.48,True,True,True)
    turret(16.99,2.97,10.27,35.33,2.031,44.69,True,True,True)
    # Offset narrow eastern cloister outbuildings. Low walls distinguish the
    # entrance block from the full-height east range.
    x,y=74.03,-7.13
    w=Wall(x,y,pi/2)
    w.rect(-6.54,6.54,-4.22,.23,-1.03,14.71,STONE)
    for i in range(-2,3):
        for z in (1.32,6.114,10.22):
            w.lancet(i*2.49,z,.865,2.849,-4.22,rich=True)
    for s in (-1,1):
        x,y,_=w.p(6.44*s,-4.04,0)
        turret(x,y,-.67,16.43 if s>0 else 21.13,2.016,29.4 if s>0 else 33.8,False,True,True)
    end=Wall(74.03,-13.68)
    end.slab([(-.13,14.59),(4.74,14.59),(-.13,20.94)],-.367,13.56,'slate')
    group('C36_West__lodgings')
    # Stair pinnacles near the southwest entrance cone.
    turret(-88.22,-23.37,-.61,28.15,3.037,46.49,False,True,True)
    turret(-89.18,-25.88,11.24,23.44,1.481,35.172,True,True,True)
    turret(-74.49,-23.524,8.55,26.39,2.459,35.954,True,True,True)
    turret(-37.46,-14.49,12.464,27.46,2.093,37.208,True,True,True)
    # Overlook above the viaduct. This low-brow embattled range is a
    # secondary massing block, without an accessible interior.
    w=Wall(-25.194,-13.7)
    w.rect(-8.67,8.67,-1.75,14.97,-.31,13.35,STONE)
    for k in (1,2,3):
        wf=Wall(-25.194,-15.45) if k==1 else Wall(-16.52,-7.090,pi/2) if k==2 else Wall(-33.86,-7.090,-pi/2)
        for j in range(-3,4):
            for z in (1.72,7.301): wf.lancet(j*2.29,z,1.142,3.761,rich=True)
            for s in (-1,1):
                wf.block(j*2.31+s*.562,-.095,13.829,.68,.492,1.07,STONE)
                wf.block(j*2.31+s*.562,-.072,12.71,.273,.51,.63,BASE)
        for z in (5.91,11.92,13.15):
            wf.block(0,-.05,z,16.65,.771,.245,LIGHT)
    w.block(0,6.551,13.518,17.36,16.71,.293,'slate')
    turret(-16.512,-15.342,-.46,19.121,2.45,31.520,False,True,True)
    turret(-16.54,-.08,-.43,16.222,1.92,27.43,False,True,True)

def upper_wards():
    """Coping, sentry turrets and a weathered walk on the rear escarpment."""
    group('C37_Rear__perimeter_walk')
    for route in [
        [(-18.22,31.44),(-27,41),(-44,52),(-65,56),(-82,52),(-98,39),
         (-108,21),(-111.25,2),(-111,-18)],
        [(87,-20),(96,-9),(101,13),(101.2,24),(96,46),(81,63),(68,72),
         (54,76),(36,72),(25,65.91)]]:
        for j,((x,y),(xx,yy)) in enumerate(zip(route,route[1:])):
            d=hypot(xx-x,yy-y)
            w=Wall(x,y,atan2(yy-y,xx-x))
            h=[2.11,2.38,1.79,1.66,1.925][j%5]
            w.block(d/2,.63,-1.74,d+.47,2.436,4.04,BASE)
            w.block(d/2,.31,h*.462,d+.23,1.16,h,STONE)
            w.block(d/2,.31,h-.10,d+.386,1.344,.255,LIGHT)
            for k in range(round(d/2.35)):
                w.block((k+.5)*d/round(d/2.35),.31,h+.253,.965,1.03,.638,BASE)
            for k in range(1,round(d/4.7)):
                u=k*d/round(d/4.7)
                w.block(u,-.283,-.675,.712,.971,h+2.47,BASE)
                w.block(u,-.325,(h+1.12)*.5,.794,1.10,.174,LIGHT)
            if j in (2,5,7):
                turret(x,y,-2.21,6.39+.33*j,1.964,14.11 if j!=2 else 19.365,
                       False,spire=j!=5,high=False)
            elif j:
                cyl((x,y,.131),1.193,4.83,BASE,8)
                cyl((x,y,2.63),1.271,.196,LIGHT,8)
    group('C38_Gates__stone_courses')
    # Broad joints and staggered flags on the main crossing.
    L=hypot(57,13)
    w=Wall(-27,-29,atan2(13,57))
    random=Random(974)
    for j in range(-2,3):
        u=0.
        while u+.03<L:
            n=min(random.uniform(.831,1.53),L-u)
            if L-u-n<.462:n=L-u
            w.block(u+n/2,j*.832,.058,n-.018,.815,.049,random.choice(['floor']*10+[BASE,'tile']))
            u+=n
    for j in range(1,7):
        for s in (-1,1):
            u=j*L/7
            # Tapered masonry below each handrail terminal.
            for h,t in ((.238,.794),(.954,.68),(1.357,.732)):
                cyl(w.p(u,s*3.08,h),t,.112,LIGHT,8,w.a+pi/8)
            for k in range(7):
                a=(k+.5)*tau/7
                w.block(u+.614*cos(a),s*3.08+.614*sin(a),.661,.067,.079,.699,BASE)
    # Smaller flagstones at the base of each pair of principal arcades.
    for w,L,h in [(Wall(47,-18.78),34.52,.106),(Wall(-30.43,-43.57),20.84,.119)]:
        for j in range(-1,2):
            for k in range(round(L/.906)):
                pitch=L/round(L/.906)
                w.block(-L/2+pitch*(k+.5),j*.694,h-.041,pitch-.018,.676,.081,
                        random.choice(['floor','floor',BASE]))
    group('C39_Gatehouse__lancet_frieze')
    w=Wall(22.17,-12.46)
    for s in (-1,1):
        for i in range(3):
            x=s*(1.271+.886*i)
            w.lancet(x,12.523,.593,3.08,m='glass')
            w.block(x,-.114,12.019,.717,.344,.274,BASE)
    w.block(0,-.206,15.99,8.962,.579,.206,LIGHT)
    for j in (-1,1):
        w.block(3.49*j,-.33,7.96,.816,1.26,15.97,BASE)
        for z in (1.97,7.71,11.55,15.87):w.block(3.49*j,-.31,z,1.19,1.53,.341,LIGHT)
    # A freestanding gate frame introduces the eastern approach without
    # closing off the first bay of the cloister.
    w=Wall(30.51,-15.96,pi/2)
    for z,depth,mat in [(0,.198,BASE),(.169,.327,LIGHT),(.267,.386,STONE)]:
        w.arch(0,4.51,1.991+z,2.478+z,.11,.136,-1.402-depth,-1.,mat,8)
    for s in (-1,1):
        w.block(2.22*s,-1.379,2.13,.485,.922,4.223,STONE)
        w.block(2.22*s,-1.417,4.251,.688,1.107,.247,LIGHT)
        w.block(2.22*s,-1.417,.441,.746,1.117,.655,BASE)
        w.block(2.22*s,-1.474,6.19,.409,.683,3.699,STONE)
        finial(*w.p(2.22*s,-1.475,7.969),.331,2.43)
    w.block(0,-1.396,7.411,5.073,.672,.483,STONE)
    w.block(0,-1.417,7.72,5.277,.884,.17,LIGHT)

def build():
    rng.seed(512)
    hall()
    viaduct()
    keep()
    western()
    eastern()
    covered_walk()
    entry_details()
    abbey()
    curtain()
    extra_ranges()
    upper_wards()
