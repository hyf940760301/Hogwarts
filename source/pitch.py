"""North moor stadium for the static architectural study.

Regulation grass ellipse and six hooped goals. The tower count, structure,
elevations, sightlines, wind direction and chosen site are interpretive.
Hiding Q08 reveals the exposed timberwork beneath the house drapes.

Reference: https://www.mpcvfx.com/en/filmography/harry-potter-half-blood-prince/
https://www.cgw.com/Publications/CGW/2009/Volume-32-Issue-8-Aug-2009-/Trickery-and-Tweaks.aspx
https://www.harrypotter.com/fact-file/locations/quidditch-pitch
https://www.hp-lexicon.org/place/quidditch-related-places/quidditch-pitch/
"""
from kit import *
from random import Random
from bisect import bisect_left
from math import sin,cos,tau,pi,hypot,atan2,acos

X,Y,Z=0.,255.,5.
A,B=76.2,27.432
N=24
TA,TB=96.,47.
HEIGHT=[32.,25.6,38.4,32.,44.8,32.,38.4,32.,44.8,32.,38.4,25.6,
        32.,25.6,38.4,32.,44.8,32.,38.4,32.,44.8,32.,38.4,25.6]
HOUSE=[('qred','qgold'),('qgreen','qsilver'),('qblue','qsilver'),('qblack','qgold')]

def p(x,y,z):
    return (x+X,y+Y,z+Z)

def oval(a,b,t,h=0):
    return p(a*cos(t),b*sin(t),h)

def strip(rows,mats,loop=False):
    n=len(rows[0]); faces=[]; ms=[]
    for j in range(len(rows)-1):
        for i in range(n if loop else n-1):
            k=j*n+i;l=j*n+(i+1)%n
            faces.append((k,l,l+n,k+n))
            ms.append(mats(i,j) if callable(mats) else mats)
    mesh([q for row in rows for q in row],faces,ms)

def course(a,b,width,h,m,steps=144,x=0,y=0):
    # Outer ring first for +Z normals.
    strip([[p(x+r*cos(t*tau/steps),y+s*sin(t*tau/steps),h)
            for t in range(steps)] for r,s in [(a+width/2,b+width/2),(a-width/2,b-width/2)]],m,True)

def turf():
    group('Q01_Grass__regulation_oval')
    # Cross-rolled swathes terminate at the oval. End segments become fans.
    count=144
    rows=[]
    for i in range(count+1):
        t=(i+.001)/(count+.002)*pi
        x=-82.18*cos(t)
        b=32.35*sin(t)
        rows.append([p(x,b,.008),p(x,-b,.008)])
    strip(rows,lambda i,j:'qgrass' if int((j+.5)/4)%2 else 'qgrass2')
    course(81.86,32.04,.802,.018,'qgrass')
    # Two narrow worn spectator-edge tracks, separated by a verge.
    for z,a,b,d,m in [(-.031,89.,38.,14.1,'qmud'),(-.018,82.85,33.08,1.31,'qmud'),
                       (-.021,95.6,46.5,6.8,'qmud'),(-.019,104.2,55.6,3.71,'qmud')]:
        course(a,b,d,z,m)
    group('Q02_Grounds__chalk')
    course(A,B,.224,.029,'qchalk',208)
    course(7.01,7.01,.176,.028,'qchalk',72)
    course(.3048,.3048,.09,.03,'qchalk',36)
    for s in (-1,1):
        # Goal-area boundary, tangential to the outfield.
        t0=acos(61./A)
        span=sin(t0)*B
        rows=[]
        for offset in (.114,-.114):
            pts=[p((61.+offset-8.3*cos(t*pi/72))*s,span*sin(t*pi/72),.032)
                 for t in range(-36,37)]
            rows.append(pts[::s])
        strip(rows,'qchalk')
        box(p(0,s*17.185,.026),(.187,20.27,.013),'qchalk')
        for i in range(13):
            a=.47+i*.183
            x=A*cos(a); y=s*B*sin(a)
            n=atan2(sin(a)*s/B,cos(a)/A)
            box(p(x-.48*cos(n),y-.48*sin(n),.034),(.81,.132,.009),'qchalk',n)
    # Worn soil surrounds the pole anchors and the team entries.
    for s in (-1,1):
        for j in range(-1,2):
            x=s*(71.3 if not j else 69.9); y=j*8.55
            cyl(p(x,y,.020),1.37,.024,'qmud',20)
            course(1.36,1.36,.10,.039,'qchalk',32,x,y)

def hoops():
    for s in (-1,1):
        group('Q03_West__three_rings' if s<0 else 'Q04_East__three_rings')
        for j in (-1,0,1):
            x=s*(71.3 if j==0 else 69.9)
            y=j*8.55
            h={1:16.12,0:23.86,-1:19.37}[s*j]
            r=2.97
            # Cast metal core, raised joints and bronze ring saddles.
            cyl(p(x,y,.23),.71,.424,'stone2',12)
            cyl(p(x,y,.51),.612,.22,'bronze',12)
            cone(p(x,y,1.11),.516,.301,1.09,'bronze',12)
            cone(p(x,y,(h-r+1.59)/2),.282,.174,h-r-1.59,'bronze',12)
            for z in (1.55,2.01,5.72,10.,h-r-.874,h-r-.237):
                d=.337-.126*z/h
                cyl(p(x,y,z),d,.103,'gold',12)
                cyl(p(x,y,z+.132),d*.965,.138,'iron',12)
            for edge in (-1,1):
                beam(p(x,y,h-r-1.075),p(x,y+.722*edge,h-r+.077),.077,'gold',7)
            rows=[]
            for i in range(57):
                t=i*tau/56
                rows.append([p(x+.14*cos(a*tau/10),y+(r+.157*sin(a*tau/10))*cos(t),
                               h+(r+.157*sin(a*tau/10))*sin(t)) for a in range(10)])
            strip(rows,lambda i,j:'bronze' if i in (5,6,7,8) or j%14==0 else 'gold',True)
            for k in range(8):
                t=k*tau/8
                a=(x,y+r*cos(t),h+r*sin(t))
                beam(p(x,a[1]-.114*sin(t),a[2]+.114*cos(t)),
                     p(x,a[1]+.114*sin(t),a[2]-.114*cos(t)),.194,'bronze',10)

class Frame:
    """Tower local coordinates. Positive y is away from the field."""
    def __init__(self,t):
        self.t=t
        self.x,self.y=TA*cos(t),TB*sin(t)
        self.a=atan2(-cos(t)/TA,sin(t)/TB)
        self.c,self.s=cos(self.a),sin(self.a)
    def at(self,u,v,h):
        return p(self.x+u*self.c-v*self.s,self.y+u*self.s+v*self.c,h)
    def block(self,u,v,h,w,d,b,m):
        box(self.at(u,v,h),(w,d,b),m,self.a)
    def bar(self,a,b,r,m='wood'):
        beam(self.at(*a),self.at(*b),r,m,4)

def angles():
    """Equal arc stations around the oval, with a midpoint tower at each axis."""
    n=4096
    d=[0.]
    for i in range(n):
        t=tau*(i+.5)/n
        d.append(d[-1]+hypot(TA*sin(t),TB*cos(t)))
    return [tau*bisect_left(d,d[-1]*i/N)/n for i in range(N)]

def bleachers():
    """Raked planks and trestles, interrupted by four bank entrances."""
    group('Q05_Bleachers__raked_seating')
    n=96
    def rc(i,d,z):
        return oval(82.42+d,32.71+d,tau*i/n,z)
    gates=(22,26,70,74)
    def panel(i,d,z,d1,z1,m):
        mesh([rc(i,d,z),rc(i+1,d,z),rc(i+1,d1,z1),rc(i,d1,z1)],[(3,2,1,0)],m)
    for i in range(n):
        entrance=i in gates
        for j in range(10):
            d=j*.81
            z=.92+j*.468
            if entrance and j<8:continue
            seat='oak' if (i+j*3)%7 else 'walnut'
            panel(i,d,z-.468 if j else -.17,d,z,'wood')
            panel(i,d,z,d+.414,z,seat)
            panel(i,d+.414,z,d+.795,z-.016,'wood')
            if (i%4==0 and not entrance):
                # A half-step gangway between adjoining banks of benches.
                def pt(f,w,h):return rc(i+f,w,h)
                sx=.92/hypot(82.42*sin(tau*i/n)*tau/n,32.71*cos(tau*i/n)*tau/n)
                mesh([pt(t,u,h) for t in (0,sx) for u,h in
                      ((d-.405,z-.462),(d-.405,z-.225),(d,z-.225),(d,z-.462))],
                     [(0,1,2,3),(7,6,5,4),(4,5,1,0),(1,5,6,2),(3,2,6,7)],'stone2')
        for d,z,t,u,m in [(8.1,-.16,8.1,5.20,'wood'),(8.1,5.20,8.1,6.17,'oak'),
                           (8.1,6.17,8.33,6.17,'lead'),(8.1,5.20,7.96,5.20,'wood')]:
            if entrance and z<0:
                panel(i,d,4.01,t,u,m)
            else:
                panel(i,d,z,t,u,m)
        if entrance:
            panel(i,0,.017,9.6,.017,'qmud')
            for k in (i,i+1):
                beam(rc(k,6.4,4),rc(k,8.3,4),.22,'wood',4)
                beam(rc(k,6.4,-.21),rc(k,6.4,4),.21,'wood',4)
        for d,z in ((8.08,6.44),(1.14,1.37)):
            beam(rc(i,d,-.22),rc(i,d,z),.168,'wood',4)
        beam(rc(i,.25,.27),rc(i,8,4.96),.204,'wood',4)
        if i%4==0:
            beam(rc(i,8.1,5.27),rc(i,8.1,8.12),.082,'wood',5)
        if not entrance:
            beam(rc(i,.116,1.827),rc(i+1,.116,1.827),.067,'oak',4)
            beam(rc(i,.116,.184),rc(i,.116,1.86),.077,'wood',4)

def scaffold(F,h,i):
    """Opposed flights and a separate ladder well under the top deck."""
    W,D=4.54,4.19
    for x in (-W,W):
        for y in (-D,D):
            F.block(x,y,h*.5-.102,.39,.39,h+.615,'wood')
            F.block(x,y,.266,.808,.808,.653,'stone2')
            F.block(x,y,.66,.646,.646,.163,'iron')
    # Upper and lower timber ends visible in both stadium variants.
    for s in (-1,1):
        F.block(0,s*D,h*.5,.252,.322,h,'oak')
        F.block(s*W,0,h*.5,.286,.312,h,'oak')
    count=round(h/6.4)
    for k in range(count):
        a=6.4*k; b=a+6.4
        for s in (-1,1):
            F.block(0,s*D,b-.23,9.78,.337,.407,'wood')
            F.block(s*W,0,b-.24,.324,9.30,.394,'wood')
            for q in (1,-1):
                F.bar((s*W,-q*D,a+.24),(s*W,q*D,b-.42),.155)
                F.bar((-q*W,s*D,a+.24),(q*W,s*D,b-.42),.155)
        # Every landing changes direction. A stepped polygon is shared across
        # the width of each flight, preserving tread silhouettes along the sides.
        for j in range(2):
            sign=(1 if j==0 else -1)
            z=a+j*3.2
            path=[(-2.744,z-.17)]
            for t in range(15):
                path.extend([(-2.744+t*5.488/15,z+3.2*(t+1)/15),
                             (-2.744+(t+1)*5.488/15,z+3.2*(t+1)/15)])
            path.append((2.744,z+3.03))
            n=len(path)
            vs=[F.at(sign*x,sign*y,t) for y in (-1.515,-.135) for x,t in path]
            faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
            faces.extend((l,(l+1)%n,(l+1)%n+n,l+n) for l in range(n))
            mesh(vs,faces,'oak')
            F.block(3.4*sign,0,z+3.086,1.354,3.17,.226,'wood')
            F.bar((-2.744*sign,-1.49*sign,z+.89),(2.744*sign,-1.49*sign,z+4.09),.063,'oak')
            for xx,zz in ((-2.744,z),(2.744,z+3.2)):
                F.block(xx*sign,-1.49*sign,zz+.436,.117,.087,.894,'wood')
    # Four tapering knee braces under each overhanging front gallery.
    for x in (-4.51,-1.49,1.49,4.51):
        F.bar((x,-4.15,h-2.49),(x,-5.62,h-.31),.14,'oak')
    # Rectangular trap opening for the last return flight.
    F.block(0,-3.64,h-.135,10.66,4.127,.27,'oak')
    F.block(0,3.36,h-.135,10.66,3.59,.27,'oak')
    F.block(0,-.773,h-.135,10.66,1.60,.27,'oak')
    F.block(-4.038,.78,h-.135,2.58,1.62,.27,'oak')
    F.block(2.592,.78,h-.135,5.457,1.62,.27,'oak')
    for j in range(4):
        for s in (-1,1):
            F.block(s*3.744,2.13+j*.788,h+.278+j*.43,2.30,.749,.526,'oak')
            F.block(s*3.744,2.13+j*.788,h-.178+j*.43,2.30,.694,.43,'wood')

def gallery(F,h,i):
    """Forward gallery balustrades, open corners and steep weather canopies."""
    cover=i%3==0 or i in (4,8,16,20)
    for s in (-1,1):
        for z in (.17,.94):
            F.block(0,(-5.611 if s<0 else 5.024),h+z,10.74,.16,.19,'oak')
            F.block(s*5.207,-.275,h+z,.16,10.78,.19,'wood')
        for j in range(9):
            u=1.278*(j-4)
            F.block(u,-5.602 if s<0 else 5.049,h+.543,.128,.137,1.137,'wood')
            F.block(s*5.204,u-.264,h+.554,.14,.146,1.146,'wood')
        F.block(0,s*5.321,h-.313,10.927,.427,.416,'wood')
        F.block(s*5.346,-.183,h-.317,.344,10.77,.387,'wood')
        for m in (-1,1):
            high=4.58 if cover else 1.47
            F.block(s*5.038,m*4.88,h+high*.5,.243,.243,high,'oak')
            F.block(s*5.038,m*4.88,h+1.055,.352,.352,.188,'bronze')
    if cover:
        for j in (-1,1):
            F.block(j*5.058,0,h+4.53,.298,10.86,.30,'oak')
            F.block(0,j*4.922,h+4.513,10.62,.293,.315,'oak')
            for s in (-1,1):
                F.bar((s*5.038,j*4.88,h+3.45),(s*3.96,j*4.88,h+4.58),.088)
        # A transverse ridge, tipped eaves, paired copper-capped finials.
        for x in (-3.68,3.68):
            F.block(x,0,h+6.286,.17,.17,4.037,'wood')
        bottom=[F.at(x,y,h+4.58) for x,y in ((-5.85,-5.76),(5.85,-5.76),(5.85,5.76),(-5.85,5.76))]
        top=[F.at(x,0,h+7.31) for x in (-3.68,3.68)]
        mesh(bottom+top,[(0,1,5,4),(1,2,5),(2,3,4,5),(3,0,4),(3,2,1,0)],['slate','slate2','slate','slate2','wood'])
        for j in range(4):
            beam(bottom[j],bottom[(j+1)%4],.146,'oak',4)
            beam(bottom[j],top[int(j in (1,2))],.076,'lead',4)
        beam(top[0],top[1],.089,'lead',4)
    # Flagpoles sit off-centre so neither obscures the centre sightline.
    x=3.68 if cover else 5.04
    y=0 if cover else 3.79
    pole_top=h+(12.58 if cover else 7.92)
    beam(F.at(x,y,h-.43),F.at(x,y,pole_top),.095,'wood',7)
    cone(F.at(x,y,pole_top+.127),.177,.016,.439,'gold',8)
    return F.at(x,y,pole_top-.17)

def drapes(F,h,i,pole):
    """Field-facing and return cloths belong to the match arrangement only."""
    dark,pale=HOUSE[(1,2,3,1,0,3,2,0)[((i+1)//3)%8]]
    phase=i*5.22
    for side in range(4):
        W=(5.153 if side%2==0 else 4.813)
        a=pi*.5*side
        d=(4.785 if side%2==0 else 5.125)
        low=(1.21 if not side else 2.31)+(i%3)*.48
        if side==2:low=4.21
        cells=4 if not side or side==2 else 3
        n=cells*(4 if not side else 3)
        nz=int(h//(2.1*W/cells))
        def point(t,v):
            # Uneven catenary hem and asymmetric folds under highland wind.
            u=2*W*(t-.5)
            wind=(1.-v)**.75
            bend=.18*sin(3*t*tau+i+v*1.9)+.104*sin(6*t*tau-v*4.61+phase)
            belly=wind*(.67+.29*sin(i+2.5*v+1.32*a))*sin(pi*t)
            breadth=u+.226*wind*sin(v*7.4+2.31*a+i)*sin(t*pi)
            dp=d+.028+belly+bend*.823*min(1.,5.*sin(pi*t))
            z=low+(h-.62-low)*v+wind*(.42*cos(t*tau)+.198*sin(3*t*tau+i)+.13*cos(7*t*tau))
            return F.at(breadth*cos(a)+dp*sin(a),breadth*sin(a)-dp*cos(a),z)
        rows=[[point(j/n,k/nz) for j in range(n+1)] for k in range(nz+1)]
        def colors(j,k):
            tile=(j*cells//n+k+side)%2
            # Some narrow bands alternate horizontal and vertical checks.
            return pale if tile==0 else dark
        strip(rows,colors)
        # Selvage follows the same cloth surface, tracing the wind-deflected silhouette.
        for left in (0,n):
            stripe=[]
            for k in range(nz+1):
                edge=rows[k][left]
                def at(offset):
                    return (edge[0]+F.c*cos(a)*offset-F.s*sin(a)*offset+.033*sin(a+F.a),
                            edge[1]+F.s*cos(a)*offset+F.c*sin(a)*offset-.033*cos(a+F.a),edge[2])
                stripe.append([at(-.086),at(.086)])
            strip(stripe,'qcream' if side%2 else dark)
        # Front breastplate draping over the balcony balusters.
        if side==0:
            for j in range(7):
                xx=(j-3)*1.421
                top=h+.946
                coords=[(-.691,0),(-.691,-1.468),(0,-2.06),(.691,-1.468),(.691,0)]
                mesh([F.at(xx+t,-5.733,top+z) for t,z in coords],[(0,1,2,3,4)],dark if j%2==0 else pale)
            # House-coloured escutcheon on a carved timber carrier. No logos.
            shield=[(-1.03,0),(-1.03,-1.31),(-.74,-1.977),(0,-2.44),(.74,-1.977),(1.03,-1.31),(1.03,0)]
            for k,s in enumerate((1.,.90)):
                mesh([F.at(t*s,-5.79-.03*k,h+.958+z*s-(1-s)*1.23) for t,z in shield],
                     [tuple(range(7))],pale if k==0 else dark)
            mesh([F.at(xx,-5.868,h-.143+z) for xx,z in
                  ((-.705,-.17),(-.681,-.503),(0,-.057),(.681,-.503),(.705,-.17),(0,.37))],
                 [(0,1,2,3,4,5)],pale)
    # Long tapering fork pennants. The wind direction is constant in world space.
    x,y,z=pole
    rows=[]
    for k in range(5):
        f=k/4
        row=[]
        for j in range(14):
            t=j/13
            reach=(5.94 if i%3!=2 else 7.27)*t-.994*t**5*(1.-abs(f*2-1))
            row.append((x+reach*.92,y+.42*reach+.47*sin(t*tau*1.5+phase+f*.59)*t**.65,
                        z-2.15*(1.-f)*(1.-.267*t)+.289*sin(t*5.16+phase)*t-.33*t))
        rows.append(row)
    strip(rows,lambda u,v:pale if v in (0,3) else dark)

def verge():
    group('Q09_Moor__verges')
    rng=Random(417)
    # Fine-grained tufts on the warm-up and circulation verges.
    vs=[];fs=[];ms=[]
    for k in range(1340):
        t=rng.random()*tau
        r=rng.choice([rng.uniform(.12,4.1),rng.uniform(17,18.17),rng.uniform(29.,32.09)])
        x=(A+r)*cos(t); y=(B+r)*sin(t)
        if abs(x)<18 and abs(y)>30:continue
        if r<4 and abs(x)>67 and abs(y)<14:continue
        m=rng.choice(['turf3','qgrass2','qgrass','qmud'])
        size=rng.uniform(.046,.247)
        for j in range(3):
            n=len(vs)
            u=x+rng.random()*.22;v=y+rng.random()*.19
            vs.extend([p(u,v,.002 if r<4.5 else -.072),p(u+.063,v+.061,.002 if r<4.5 else -.072),
                       p(u+rng.uniform(.08,.23),v+.038,size)])
            fs.append((n,n+1,n+2));ms.append(m)
    mesh(vs,fs,ms)
    # Wear on the goal line and mud ground, with sparse, uneven silty patches.
    for s in (-1,1):
        for k in range(97):
            x=rng.uniform(61,74);y=rng.uniform(-10,10)
            if (x/A)**2+(y/B)**2>.99:continue
            if abs(x-69.9)<1.7 and abs(abs(y)-8.55)<1.7 or hypot(x-71.3,y)<1.64:continue
            r=rng.uniform(.071,.565)
            pts=[p(s*x+r*cos(j*tau/6)*rng.uniform(.71,1.72),y+r*sin(j*tau/6)*rng.uniform(.31,.92),
                   .016+k*.00006) for j in range(6)]
            mesh(pts,[tuple(range(6))],rng.choice(['qmud','turf3','qgrass']))
    group('Q10_Moor__stadium_approach')
    # Split gravel access to the two southern stand tunnels.
    for s in (-1,1):
        rows=[]
        for j in range(36):
            t=j/35
            y=153.+69*t
            x=5.5*sin((y-183.)*.092)*(1.-t**4)+s*(8.11 if s<0 else 13.55)*min(1.,max(0.,(t-.52)/.355))
            rows.append([(X+x-2.18,Y+y-255.,Z-.025+.0003*s),(X+x+2.18,Y+y-255.,Z-.025+.0003*s)])
        strip(rows,'qmud')
        # A double rail fence around the graded entry.
        for j in range(13):
            idx=6+j*2
            x,y,_=rows[idx][(s+1)//2]
            a=(x+.41*s,y,Z-.022)
            box((a[0],a[1],Z+.42),(.17,.189,1.35),'wood')
            if j:
                for z in (Z+.382,Z+.929):beam((a[0],a[1],z),(prev[0],prev[1],z),.065,'oak',4)
            prev=a
    # A small stand of wind-shaped Scots pines on either shoulder.
    for k in range(122):
        t=rng.random()*tau
        r=rng.random()
        x=(110.+r*3.66)*cos(t)
        y=(61.68+r*5.02)*sin(t)
        if abs(x)<19:continue
        h=rng.uniform(3.55,12.28)
        cyl(p(x,y,h*.33-.43),h*.016,h*.91,'wood',5)
        for i in range(3):
            size=h*(.185-.032*i)
            cone(p(x+.13*i,y,h*(.435+.192*i)),size,.039,h*(.516-i*.073),
                 rng.choice(('pine','pine2','pine3')),7,rng.random())

def apron_trim():
    """Section breaks, entrance framing and gallery bunting."""
    n=96
    def pt(index,offset,h):
        return oval(82.42+offset,32.71+offset,tau*index/n,h)
    gates={22,26,70,74}
    for i in range(n):
        group('Q05_Bleachers__raked_seating')
        # A capped plank fascia, with sloped handrails for the entry steps.
        beam(pt(i,8.06,6.27),pt(i+1,8.06,6.27),.104,'wood',4)
        if i%4==0 and i not in gates:
            for d in (1.37,4.51,7.873):
                beam(pt(i,d,.923+d*.578),pt(i,d,1.916+d*.578),.064,'iron',4)
            beam(pt(i,1.37,2.70),pt(i,7.873,6.47),.066,'iron',4)
        if i in gates:
            for j in (i,i+1):
                # Tunnel side: triangular cheek under each stair flight.
                a,b,c=pt(j,.04,-.069),pt(j,6.46,-.069),pt(j,6.46,4.254)
                mesh([a,b,c],[(0,1,2) if j==i else (2,1,0)],'walnut')
                beam(a,c,.116,'wood',4)
                for d in (5.78,8.03):
                    beam(pt(j,d,-.12),pt(j,d,4.32),.222,'wood',4)
            beam(pt(i,6.31,4.19),pt(i+1,6.31,4.19),.214,'oak',4)
            beam(pt(i,7.93,4.15),pt(i+1,7.93,4.15),.226,'oak',4)
        if i%4==0:
            group('Q08_Match__house_cloths')
            # Suspended cloth around the back rim of the lower stands.
            index=int((i+4)/8)%4
            a,b=HOUSE[index]
            for k in range(4):
                left=i+k
                def vertex(s,w=0):
                    return pt(left+s,7.987-.045*cos(pi*s),8.04-.71*sin((s+k)*pi/4)-w)
                beam(vertex(0),vertex(1),.044,'wood',4)
                for j in range(3):
                    t=(j+.5)/3
                    wing=[vertex(t-.125),vertex(t,.717),vertex(t+.125)]
                    front=[(v[0],v[1],v[2]) for v in wing]
                    mesh(front,[(0,2,1)],a if (k+j)%2 else b)
    for i,t in enumerate(angles()):
        group('Q07_Spectator__galleries')
        F=Frame(t);h=HEIGHT[i]
        # Wood balusters, treads and rain cap framing.
        for j in range(21):
            x=(j-10)*.493
            F.block(x,-3.501,h+.006,.477,4.098,.024,'oak' if j%4 else 'wood')
            if j%2==0:
                F.block(x,-5.606,h+.543,.066,.092,.954,'oak')
        for s in (-1,1):
            F.block(s*4.512,-.15,h-.619,.324,10.74,.38,'oak')
            F.block(0,s*4.228,h-.544,10.641,.319,.381,'oak')
        if i%3==0 or i in (4,8,16,20):
            for s in (-1,1):
                for j in range(-4,5):
                    x=j*1.139
                    F.bar((x,s*5.75,h+4.63),(x*.627,0,h+7.368),.048,'lead')
        else:
            for s in (-1,1):
                F.block(5.21*s,.044,h+1.059,.21,10.39,.078,'oak')

def build():
    turf()
    hoops()
    bleachers()
    for i,t in enumerate(angles()):
        F=Frame(t);h=HEIGHT[i]
        group('Q06_Spectator__timber_trestles')
        scaffold(F,h,i)
        group('Q07_Spectator__galleries')
        pole=gallery(F,h,i)
        group('Q08_Match__house_cloths')
        drapes(F,h,i,pole)
    verge()
    apron_trim()
