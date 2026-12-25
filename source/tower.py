"""HBP astronomy study. Approximate D section, eccentric open turret and paired instruments."""
from kit import *
import random
X,Y=47,22
A,B=X-4.25,Y-4.25
floor=66.
lo=62.35
e=pi/8
rp=4.16
def pol(x,y,r,t,z):
    return (x+r*cos(t),y+r*sin(t),z)
def prism(poly,b,t,m):
    n=len(poly)
    ar=sum(poly[i-1][0]*poly[i][1]-poly[i][0]*poly[i-1][1] for i in range(n))
    if ar<0: poly=poly[::-1]
    mesh([(x,y,h) for h in (b,t) for x,y in poly],[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def segment(x,y,r,R,a,b,z,h,m,n=1):
    for i in range(n):
        l=a+(b-a)*i/n; u=a+(b-a)*(i+1)/n
        prism([(x+d*cos(t),y+d*sin(t)) for t,d in ((l,r),(l,R),(u,R),(u,r))],z,z+h,m)
def edge(path,d,m,n=8):
    for a,b in zip(path,path[1:]): beam(a,b,d,m,n)
def profile(x,y,pts,m,n=40):
    for (r,z),(s,w) in zip(pts,pts[1:]):cone((x,y,(z+w)/2),r,s,w-z,m,n)
def ring(x,y,z,r,d,m,n=40):
    segment(x,y,r-d/2,r+d/2,0,tau,z-d/2,d,m,n)
def gable(R,z):
    return [(X-R,Y+R,z)]+[pol(X,Y,R,pi+i*pi/32,z) for i in range(33)]+[(X+R,Y+R,z)]
def loft(rows,m,caps=False):
    n=len(rows[0]); vs=sum(rows,[]); fs=[]
    for k in range(len(rows)-1):
        for i in range(n):
            j=(i+1)%n
            fs.append((k*n+i,k*n+j,k*n+j+n,k*n+i+n))
    if caps:fs+=[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))]
    mesh(vs,fs,m)
def lancet(p,az,w,h,m,frame='trim',th=.036):
    x,y,z=p
    u,v=cos(az),sin(az)
    def f(i,j,d=.0):return (x+i*u-d*v,y+i*v+d*u,z+j)
    shape=[(-w/2,0),(w/2,0),(w/2,h-w*.72),(.4*w,h-.38*w),(0,h),(-.4*w,h-.38*w),(-w/2,h-.72*w)]
    mesh([f(i,j) for i,j in shape],[tuple(range(7))],m)
    edge([f(i,j,-.025) for i,j in shape+[shape[0]]],th,frame,5)
    beam(f(0,0,-.027),f(0,h,-.027),th*.55,frame,5)
    box(f(0,0,-.03),(w+th*5,.18,th*2),frame,az)
def spike(x,y,z,r,h):
    profile(x,y,[(r*1.06,z),(r,z+.22),(.56*r,z+h*.33),(.09*r,z+h*.89),(0,z+h)],'slate',24)
    for f,s in ((.04,1.),(.32,.61),(.83,.17)):cyl((x,y,z+h*f),r*s,.1,'lead',24)
    beam((x,y,z+h*.82),(x,y,z+h+1.4),.043,'bronze')
    cone((x,y,z+h),.14,0,.6,'gold',8)
def shaft():
    group('A01_D_section')
    loft([gable(7.83,-.3),gable(6.1,19.25),gable(6.1,61.98)],'stone',True)
    for z,r,t in [(0,7.87,.32),(.6,7.82,.16),(18.9,6.22,.22),(19.26,6.17,.09),(56.3,6.22,.15),(57.45,6.62,.43),(58.06,6.68,.12),(59.42,6.37,.16),(60.33,6.43,.33)]:
        loft([gable(r,z),gable(r,z+t)],'ashlar',True)
    loft([gable(6.10,56.48),gable(6.48,57.48)],'stone2')
    group('A02_Lancets')
    rng=random.Random(99)
    for i in range(13):
        z=19.53+2.94*i
        for j in range(-2,3):
            lancet((X+2.18*j,Y+6.14,z),pi,.49,1.35,'lit' if rng.random()<.14 else 'glass','stone2')
        if i%2==1:lancet((X+6.12,Y+1.4,z),pi/2,.51,1.55,'glass')
        for a in ([-pi/2] if i<12 else [-pi/2,-pi/2+.35,-pi/2+.70,-pi/2+1.05]):
            lancet(pol(X,Y,6.12,a,z),a+pi/2,.44,1.30,'lit' if i in [2,10] else 'dark')
    for t in range(22):
        a=-pi+t*pi/21
        x,y,z=pol(X,Y,6.24,a,57)
        box((x,y,z),(.65,.45,1.1),'ashlar',a)
        box((x,y,58.8),(.7,.61,1.1),'ashlar',a)
    for i in range(1,7):
        for d in (-1,1):
            for z,h in [(57,1.1),(58.8,1.1)]:
                box((X+d*6.26,Y+i,z),(.66,.48,h),'ashlar')
    # Tall courtyard observatory & opposite hanging spire.
    group('A03_Corbels')
    profile(A,B,[(.1,41.45),(3.47,45),(3.47,62.14),(4.08,62.35)],'ashlar',40)
    for z,r,h in [(44.3,2.95,.16),(44.95,3.57,.18),(45.36,3.52,.09),(61.45,3.61,.15),(61.8,3.69,.16),(62.06,4.01,.18)]:
        cyl((A,B,z),r,h,'trim',40)
    for i in range(20):
        a=tau*i/20
        box(pol(A,B,3.72,a,61.92),(.66,.33,.78),'ashlar',a)
    x,y=X+6.05,Y+6.05
    profile(x,y,[(.06,48),(1.84,50.4),(1.84,70.8)],'ashlar',24)
    for z in (50.4,69.87,70.58):cyl((x,y,z),2,.22,'trim',24)
    for z in [54,60,62.85,65.85,68.35]:
        for a in [0,pi/2]:lancet(pol(x,y,1.86,a,z),a+pi/2,.43,1.22,'dark')
    spike(x,y,70.8,2.17,9.7)
    group('A04_Ravine_portal')
    lancet((X,Y+7.87,.05),pi,4.6,6.25,'oak','ashlar',.18)
    for d in (-1,1):
        box((X+2.62*d,Y+7.9,3.6),(.55,1.07,7.2),'ashlar')
        spike(X+2.62*d,Y+7.9,7.2,.38,1.4)
        beam((X+2.8*d,Y+8.1,5.3),(X,Y+8.1,8.7),.23,'trim')
    box((X,Y+8,.12),(6.2,1.2,.24),'stone2')
def roof():
    group('A05_Gabled_roof')
    # Semi-conical front and gabled rear with a clear aperture into the observatory.
    # notch around intersecting roof: solve the two-circle intersection for each height
    for i in range(0,32):
        a=-pi+i*pi/32
        def p(b):
            u=(A-X)*cos(b)+(B-Y)*sin(b)
            f=4.24**2-2*(X-A)**2+u*u
            rad=min(6.62,u-sqrt(max(0,f))) if f>=0 and u>0 else 6.62
            return pol(X,Y,rad,b,80-19*rad/6.62)
        mesh([p(a),p(a+pi/32),(X,Y,80)],[(0,1,2)],'slate')
    for d in (-1,1):
        x=X+6.62*d
        mesh([(x,Y,61),(x,Y+6.55,61),(X,Y+6.55,80),(X,Y,80)],[(0,1,2,3) if d>0 else (3,2,1,0)],'slate')
        beam((x,Y+6.57,61),(X,Y+6.57,80),.26,'trim')
        beam((x,Y,61),(x,Y+6.55,61),.16,'trim')
        box((X+d*6.25,Y+3.28,60.79),(.65,6.55,.51),'stone')
    # back gable with a true round opening
    box((X,Y+6.10,63.35),(12.19,.58,3.06),'stone')
    zc=67.25; yo=Y+6.32; radius=2.39
    # intersect rays with enclosing triangle
    angles=sorted([tau*i/64 for i in range(64)]+[atan2(64.86-zc,k)%tau for k in [-5.24,5.24]])
    for i,a in enumerate(angles):
        b=angles[(i+1)%len(angles)]
        def rad(t):
            k=abs(cos(t))*2.87+sin(t)
            return min((79.92-zc)/k if k>0 else 1e4, (64.86-zc)/sin(t) if sin(t)<0 else 1e4)
        def wp(t,r,d):return X+r*cos(t),yo+d,zc+r*sin(t)
        vs=[wp(t,r,d) for d in [-.52,.06] for t,r in ((a,radius),(a,rad(a)),(b,rad(b)),(b,radius))]
        mesh(vs,[(0,1,2,3),(7,6,5,4),(0,3,7,4)],'stone')
    for r,d,m in [(2.44,.15,'ashlar'),(2.64,.065,'trim'),(2.73,.1,'stone2')]:
        edge([(X+r*cos(i*tau/56),yo+.15,zc+r*sin(i*tau/56)) for i in range(57)],d,m)
    for i in range(8):
        a=i*tau/8
        beam((X,yo,zc),(X+2.42*cos(a),yo,zc+2.42*sin(a)),.044,'lead')
    for z in (71.3,74.1):lancet((X,yo+.08,z),pi,.46,1.45,'dark')
    for i in range(4):
        for d in (-1,1):
            z=62.2+i*3.35
            r=6.62*(80-z)/19.
            for j in range(3 if i<2 else 2):
                y=Y+.85+2.18*j; x=X+r*d
                box((x-.43*d,y,z+.94),(1.15,1.23,1.9),'stone')
                lancet((x+.16*d,y,z+.23),d*pi/2,.62,1.43,'glass')
                cone((x-.45*d,y,z+2.88),1.02,0,2.12,'slate2',4,pi/4)
    beam((X,Y,80),(X,Y+6.66,80),.19,'lead')
    cyl((X,Y+4.62,80),.85,3.8,'stone',8)
    spike(X,Y+4.62,81.6,.98,5)
    # Full height crown and side flèche
    group('A06_Spire')
    profile(A,B,[(4.43,72.72),(4.43,73.14),(4.64,73.28),(3.39,78.4),(1.23,88.5),(.19,95.25),(0.,96.45)],'slate',40)
    for r,z in [(4.51,72.75),(4.59,73.16),(4.53,73.63),(3.49,78.42),(1.27,88.43),(.48,94.2),(.27,95.43)]:ring(A,B,z,r,.102,'lead')
    for i in range(16):
        a=i*tau/16
        edge([pol(A,B,r,a,z) for r,z in [(4.63,73.28),(3.39,78.4),(1.23,88.5),(.19,95.25)]],.026,'lead',5)
    beam((A,B,95),(A,B,99.7),.052,'bronze')
    cone((A,B,96.72),.18,0,.87,'gold')
    x,y=A-2.6,B-2.54
    profile(x,y,[(.05,49),(1.59,51.24),(1.59,66.39)],'ashlar',32)
    cyl((x,y,(69.132+79.9)/2),1.59,79.9-69.132,'ashlar',32)
    band(x,y,1.298,1.59,pi/8*3,tau+pi/8,66.39,69.132-66.39,'ashlar',28)
    for z in (51.1,78.9,79.54):cyl((x,y,z),1.73,.15,'trim',24)
    for a in [-pi/2,-pi*.75,-pi]:
        for z in [64,68.3,73.87]:
            lancet(pol(x,y,1.61,a,z),a+pi/2,.47,2.66,'glass')
    spike(x,y,79.78,2.01,8.57)
def turn(x,y,path,m,n=24):
    """Lathed joinery. One set of shared rings per profile."""
    loft([[pol(x,y,r,i*tau/n,z) for i in range(n)] for r,z in path],m,True)

def mould(x,y,z,r,m,facets=20):
    turn(x,y,[(r*.8,z-.093),(r*.8,z-.061),(r*.96,z-.052),(r,z-.022),
              (r,z+.017),(r*.89,z+.05),(r*.78,z+.058),(r*.78,z+.09)],m,facets)

def band(x,y,inner,outer,a,b,z,h,m,n=48):
    """Solid annular strip with continuous sides and no internal faces."""
    rows=[[pol(x,y,r,a+(b-a)*i/n,v) for r,v in
           [(inner,z),(inner,z+h),(outer,z+h),(outer,z)]] for i in range(n+1)]
    loft(rows,m,True)

def timber(a,b,w,h,m):
    """Rectangular stringer cut with plumb ends."""
    az=atan2(b[1]-a[1],b[0]-a[0])
    q,s=-sin(az)*w*.5,cos(az)*w*.5
    loft([[(x+q*t,y+s*t,z+u*h*.5) for t,u in [(-1,-1),(1,-1),(1,1),(-1,1)]]
           for x,y,z in [a,b]],m,True)

def baluster(x,y,z,h):
    cyl((x,y,z+h*.5),.021,h,'iron',8)
    for zz in (z+.05,z+h-.047):
        turn(x,y,[(.053,zz-.049),(.053,zz-.029),(.036,zz-.01),(.033,zz+.037),(.023,zz+.049)],'bronze',8)

def decks():
    group('A07_Observation_decks')
    rng=random.Random(2026)
    # 96 individual fan-shaped oak boards, rolled shoulders over a recessed dark backing.
    N=96
    for j in range(N):
        a,b=tau*j/N,tau*(j+1)/N
        def board(z,d):
            return [pol(A,B,r,t,z) for r,t in [(1.13,a+d/1.13),(4.48,a+d/4.48),
                                                (4.48,b-d/4.48),(1.13,b-d/1.13)]]
        loft([board(65.837,.004),board(65.992,.004),board(66,.011)],
             rng.choice(['oak','oak','oak','wood','walnut']),True)
        for r in (1.36,3.72):
            cyl(pol(A,B,r,(a+b)*.5,66),.013,.009,'bronze',8)
    band(A,B,1.13,4.45,0,tau,65.74,.095,'wood',96)
    # Closed rim and stepped bronze recess inside the aperture.
    for r,R,z,h,m in [(1.12,1.32,65.39,.344,'walnut'),(1.098,1.146,65.38,.633,'bronze'),
                      (1.078,1.13,65.39,.048,'gold'),(1.08,1.168,65.99,.029,'bronze'),
                      (1.13,1.202,66.003,.011,'gold'),(.825,1.005,65.961,.051,'bronze'),
                      (.82,.841,66.01,.012,'gold'),(.99,1.02,66.01,.012,'gold')]:
        band(A,B,r,R,0,tau,z,h,m,96)
    for j in range(24):
        t=tau*j/24
        box(pol(A,B,1.07,t,65.932),(.262,.069,.062),'iron',t)
        cyl(pol(A,B,.95,t,66.015),.016,.012,'gold',8)
    for i in range(32):
        a=tau*i/32
        box(pol(A,B,2.715,a,65.586),(2.89,.156,.313),'oak',a)
        box(pol(A,B,2.715,a,65.439),(2.93,.185,.046),'walnut',a)
        for r in (1.393,3.728):
            box(pol(A,B,r,a,65.57),(.09,.184,.336),'iron',a)
            cyl(pol(A,B,r,a,65.394),.038,.045,'bronze',6)
    for r,R,z,h,m in [(3.88,4.42,65.17,.24,'stone'),(3.78,4.52,65.37,.09,'trim'),
                      (3.84,4.52,65.46,.29,'ashlar'),(4.38,4.56,65.76,.21,'stone2'),
                      (3.83,4.49,62.02,.18,'trim')]:
        band(A,B,r,R,0,tau,z,h,m,96)
    cyl((A,B,lo-.126),4.49,.249,'floor',96)
    for k in range(3):
        r=.975+k*1.155
        for j in range(16+k*8):
            a=j*tau/(16+k*8)
            segment(A,B,r+.005,r+1.15,a+.001,a+tau/(16+k*8)-.001,lo-.001,.008,
                    'stone2' if (k+j)%5==0 else 'floor',3)
    # Octagonal stone bases, dressed clustered shafts and separate archivolts.
    for i in range(8):
        a=-e+i*2*e; b=a+2*e; mid=(a+b)/2
        x,y,_=pol(A,B,rp,a,0)
        cyl((x,y,67.52),.389,10.34,'stone',16)
        for z,top,r in [(lo,64.81,.395),(floor,70.13,.436)]:
            turn(x,y,[(r+.16,z),(r+.16,z+.25),(r+.10,z+.31),(r+.10,z+.41),
                      (r+.06,z+.47),(r+.03,z+.50)],'ashlar',8)
            turn(x,y,[(r,z+.49),(r,top-.22),(r+.085,top-.12),(r+.10,top+.02),
                      (r+.148,top+.06),(r+.148,top+.16)],'stone',12)
            for j in range(8):
                xx,yy,_=pol(x,y,r*.946,a+pi*j/4,0)
                w=.104 if j%2==0 else .067
                cyl((xx,yy,(z+.42+top)/2),w,top-z-.42,'ashlar',12)
                for level in (z+.535,top-.18):mould(xx,yy,level,w*1.29,'trim',10)
            for level,r0 in [(z+.402,r+.11),(top+.082,r+.138)]:
                cyl((x,y,level),r0,.056,'trim',12)
        for upper in [False,True]:
            base=70.16 if upper else 64.78
            height=2.15 if upper else .43
            ceiling=73.12 if upper else 65.417
            # Two-centre pointed profile on the upper storey, shallow relieving arches below.
            def pt(v,r,z):
                angle=mid+e*(1 if v>=0 else -1)*(2*cos((1-abs(v))*pi/3)-1)
                return pol(A,B,r,angle,z)
            def h(v):
                return base+height*sin((1-abs(v))*pi/3)/sin(pi/3)
            L=14 if upper else 8
            for j in range(-L,L):
                v0=j/L; v1=(j+1)/L
                inner,outer=3.817,4.476
                rows=[[pt(v,inner,h(v)),pt(v,inner,ceiling),pt(v,outer,ceiling),pt(v,outer,h(v))]
                      for v in (v0,v1)]
                loft(rows,'stone' if j%3 else 'ashlar',True)
                for side in [-1,1]:
                    r=inner if side<0 else outer
                    rise=.25 if upper else .105
                    rows=[[pt(v,r-.068,h(v)-.055),pt(v,r-.068,h(v)+rise),
                           pt(v,r+.068,h(v)+rise),pt(v,r+.068,h(v)-.055)] for v in (v0+.0008,v1-.0008)]
                    loft(rows,'ashlar' if j%4 else 'stone',True)
            for r,step,width,mat in [(3.74,.006,.069,'trim'),(3.85,-.084,.077,'stone'),
                    (3.716,.244,.031,'trim'),(4.54,.026,.068,'ashlar'),(4.37,-.056,.074,'trim')]:
                if not upper and step>.13:continue
                edge([pt(v/L,r,h(v/L)+step) for v in range(-L,L+1)],width,mat,8)
        # Two closed bays where the D-roof and octagon intersect. Recessed oak
        # panelling behind the piers keeps the roof cut line outside the gallery.
        if i in (0,2):
            band(A,B,3.91,4.376,a,b,62.05,10.72,'stone',16)
            for z,top in [(lo,65.22),(floor,70.52)]:
                for j in range(14):
                    t=mid-.315+j*.045
                    band(A,B,3.863,3.934,t+.0006,t+.0444,z,top-z,'oak' if j%4 else 'wood',1)
                for h,width in ((.055,.11),(.224,.044),(.91,.09),(1.02,.04),(top-z-.16,.12)):
                    band(A,B,3.78,3.878,mid-.35,mid+.35,z+h,width,'walnut',15)
                for j in range(-3,4):
                    t=mid+j*.0895
                    box(pol(A,B,3.831,t,(z+top)*.5),(.104,.065,top-z),'walnut',t)
                    for h in (.319,1.03,top-z-.29):
                        box(pol(A,B,3.818,t,z+h),(.134,.123,.054),'bronze',t)
            # lower wall segments below the wooden gallery
            for zz in (65.78,69.89):
                band(A,B,3.89,4.3,a,b,zz,.2,'ashlar',14)
        if i>=3 and i!=5:
            for z in [lo,floor]:
                for j in range(7):
                    t=a+(b-a)*(j+.5)/7
                    x,y,_=pol(A,B,4.073,t,z)
                    baluster(x,y,z,1.028)
                for h,w,m in [(.215,.014,'iron'),(.975,.018,'iron'),(1.028,.036,'bronze')]:
                    edge([pol(A,B,4.073,a+(b-a)*j/14,z+h) for j in range(15)],w,m,8)
        # Eight king-post braces converge on a stepped suspension collar.
        timber(pol(A,B,3.96,a,72.52),pol(A,B,.12,a,72.79),.2,.26,'walnut')
        timber(pol(A,B,3.79,a,71.04),pol(A,B,2.4,a,72.64),.14,.18,'oak')
    cyl((A,B,72.985),4.42,.23,'walnut',64)
    for r in (.6,1.1,2.38,3.55):
        band(A,B,r-.08,r+.08,0,tau,72.605,.28,'oak',64)
        band(A,B,r-.082,r+.082,0,tau,72.59,.02,'bronze',64)
    landings()
    side_steps()

def side_steps():
    # Two timber seats attached to the curved masonry of the stair turret, with a raised sill.
    group('A11_Turret_threshold')
    x,y=A-2.6,B-2.54; axis=pi/4
    a=axis-.82;b=axis+.82
    for j in range(11):
        t=a+.04+j*(b-a-.08)/10
        for k in range(2):
            r=2.208-k*.255
            box(pol(x,y,r,t,66.056+k*.077),(.242,.077,.112+k*.154),'walnut',t)
            box(pol(x,y,r,t,66.027),(.245,.11,.044),'iron',t)
            cyl(pol(x,y,r+.022,t,66.159+k*.154),.013,.008,'bronze',8)
    for k in range(2):
        r=2.342-k*.255; z=66.106+k*.154
        for i in range(5):
            t=a+i*(b-a)/5; u=t+(b-a)/5
            band(x,y,r-.25,r,t+.001,u-.001,z,.051,['oak','wood','oak','oak','wood'][i],8)
        edge([pol(x,y,r,t,z+.014) for t in [a+i*(b-a)/40 for i in range(41)]],.013,'bronze',8)
    for j in range(9):
        t=a+j*(b-a)/9
        band(x,y,1.42,1.827,t+.001,t+(b-a)/9-.001,66,.462,'stone' if j%3 else 'ashlar',5)
    band(x,y,1.49,1.844,a,b,66.421,.042,'trim',36)
    # Recessed oak door fitted in the chord cut out of the masonry drum.
    def door(i,z,d=0):
        return (x+(1.472+d)*cos(axis)-i*sin(axis),y+(1.472+d)*sin(axis)+i*cos(axis),z)
    for i in range(10):
        w=.121
        box(door((i-4.5)*w,67.73,-.046),(w-.005,.102,2.865),'walnut' if i%4 else 'oak',axis+pi/2)
    for i in (-1,1):
        for h in (66.78,68.14):
            box(door(.348*i,h,.025),(.57,.043,.078),'iron',axis+pi/2)
            for u in (.13,.3,.53):beam(door(i*u,h,.046),door(i*u,h,.063),.019,'bronze',8)
            for k in (-1,1):
                edge([door(i*u,h+k*v,.042) for u,v in [(.16,0),(.252,.044),(.26,.105),(.218,.155),(.165,.144)]],.012,'iron')
        for h in (67.48,67.614):
            beam(door(.108*i,h,.016),door(.108*i,h,.09),.023,'bronze')
        beam(door(.108*i,67.475,.09),door(.108*i,67.62,.09),.019,'gold')
        for w,r,d in [(.611,.113,.034),(.764,.068,.004),(.846,.037,-.046)]:
            o=door(w*i,67.4,d)
            cyl(o,r,2.1,'ashlar',12)
            for h in (66.487,68.34):mould(o[0],o[1],h,r*1.31,'trim',12)
            edge([door(i*w*(2*cos(t*pi/3/14)-1),68.36+(w+.17)*sin(t*pi/3/14),d)
                  for t in range(15)],r,'trim' if r<.1 else 'ashlar',10)
    for k in (-1,1):
        t=axis+k*.79
        for dr in (-.115,.115):
            xx,yy,_=pol(x,y,1.613,t+dr,0)
            cyl((xx,yy,68.21),.109,4.42,'ashlar',12)
            for h in (66.52,68.64,70.17):mould(xx,yy,h,.15,'trim',12)
    for z in (lo+.18,65.02,69.62,70.28,72.184):
        mould(x,y,z,1.684,'stone',32)

def landings():
    group('A08_Landings')
    # Scribe both floors against the board ends. The upper stair opening follows the strings.
    left,right=-3.65,3.55
    top,bottom=-1.38,4.08
    start=1.48
    north=5.8
    def tile(aa,bb,cc,dd,z,m='floor'):
        box((X+.5*(aa+bb),Y+.5*(cc+dd),z-.153),(bb-aa,dd-cc,.306),m)
    def rpoint(t):
        return A+4.464*cos(t),B+4.464*sin(t)
    for z in (lo,floor):
        # x-monotone infill from circle to the gallery. All slices share exact endpoints.
        y0=rpoint(asin((left+4.25)/4.464))[0]-X
        tile(left,start,y0,north,z)
        if z==floor:
            tile(start,right,bottom,north,z)
        else:
            tile(start,right,top,north,z)
        t1=asin((left+4.25)/4.464)
        t2=acos((left+4.25)/4.464)
        for i in range(20):
            p,q=[rpoint(t1+(t2-t1)*j/20) for j in (i,i+1)]
            if i==19:
                prism([p,q,(p[0],Y+y0)],z-.306,z,'floor')
            else:
                prism([p,q,(q[0],Y+y0),(p[0],Y+y0)],z-.306,z,'floor')
        tile(y0,start,left,y0,z)
        tile(start,right,left,top,z)
        # Filleted support posts below the landing, and a retaining wall inside the roof.
        box((X+right+.11,Y+1.38,z+1.34),(.235,8.86,3.85),'stone2')
        box((X+left-.11,Y+3.03,z+1.36),(.235,5.57,3.85),'stone2')
        box((X+.84,Y+left-.107,z+1.38),(1.55,.232,3.86),'stone2')
        box((X+2.58,Y-3.37,z+1.36),(2.21,.26,3.86),'stone2',.295)
        for t in (-.31,1.86):
            xx,yy,_=pol(A,B,4.19,t,0)
            box((xx,yy,z+1.53),(.48,.68,3.25),'stone',t)
    # Timber infill to the eaves around the stair turn. Nominal clear circulation 1.9 m.
    for x,y,az,w in [(3.535,1.55,pi/2,8.9),(-3.538,3.015,pi/2,5.586)]:
        for h,H in [(lo,3.355),(floor,2.20)]:
            for j in range(ceil(w/.24)):
                p=y-.5*w+(j+.5)*w/ceil(w/.24)
                box((X+x,Y+p,h+.5*H),(.081,w/ceil(w/.24)-.006,H),'oak' if j%4 else 'wood')
            for dh in (.11,.95,1.05,H-.088):
                box((X+x,Y+y,h+dh),(.153,w,.101),'walnut')
    for j in range(14):
        x=1.2+.16*j
        y=-sqrt(3.89**2-x*x)
        theta=atan2(y,x)
        box((X+x,Y+y,66.12),(.125,.19/abs(sin(theta)),4.034),'wood' if j%2 else 'walnut',theta)
    # Parallel strings are continuous down to the lower floor. Twenty full treads, 21 rises.
    N=21; rise=(floor-lo)/N; run=(bottom-top)/(N-1)
    def stair(x,i,dz=0):return X+x,Y+top+i*run,floor-i*rise+dz
    for j in range(N):
        z=floor-j*rise
        box(stair((start+right)*.5,j,-rise*.55-.022),(right-start,.058,rise+.032),'walnut')
        if j==N-1:continue
        box(stair((start+right)*.5,j+.5,-rise*.5-.035),(right-start,run+.002,.068),'oak')
        box(stair((start+right)*.5,j,.0),(right-start,.047,.043),'wood')
        beam(stair(start+.003,j,-.01),stair(right-.003,j,-.01),.014,'bronze',8)
    for x in (start+.082,(start+right)/2,right-.082):
        timber(stair(x,0,-.33),stair(x,N-1,-.33),.137,.283,'walnut')
    for x in (start+.09,right-.108):
        for j in range(N):
            xx,yy,zz=stair(x,j)
            baluster(xx,yy,zz-.14,1.146)
        for h,d,m in [(1.01,.04,'bronze'),(.167,.016,'iron')]:
            beam(stair(x,0,h),stair(x,N-1,h),d,m,10)
    for j in range(17):
        y=top+(bottom-top)*j/16
        baluster(X+start-.076,Y+y,floor,1.025)
    for h,d,m in [(1.027,.042,'bronze'),(.206,.016,'iron')]:
        beam((X+start-.076,Y+top,floor+h),(X+start-.076,Y+bottom,floor+h),d,m,10)
        beam((X+start-.076,Y+bottom,floor+h),(X+right,Y+bottom,floor+h),d,m,10)
    for j in range(7):
        baluster(X+start+(right-start)*j/7,Y+bottom,floor,1.025)
    box((X,Y+5.8,64.1),(8.58,.52,3.56),'ashlar')
    for y in (Y+.54,Y+2.92,Y+5.36):
        for d in [-1,1]:
            box((X+d*3.5,y,64.6),(.19,.21,5.02),'oak')
            timber((X+d*3.51,y,67.07),(X,y,78.56),.234,.433,'oak')
            timber((X+d*3.415,y,67.02),(X+d*1.72,y,69.08),.153,.24,'walnut')
        box((X,y,69.16),(6.2,.23,.29),'oak')
        box((X,y,73.82),(.16,.18,9.51),'oak')
    # Lower instrument guard and brass socket plates.
    for z in (lo+.18,lo+.88,lo+1.01):band(A,B,.976,1.024,0,tau,z,.039,'bronze',64)
    for i in range(20):
        x,y,_=pol(A,B,1,tau*i/20,0)
        baluster(x,y,lo,1.035)
    # Backlit, leaded radial rose seen from the upper attic.
    for j in range(16):
        a=j*tau/16
        p=lambda t,r:(X+r*cos(t),Y+6.14,67.25+r*sin(t))
        edge([p(a+.16*sin(k*tau/18),1.35-.925*cos(k*tau/18)) for k in range(19)],.026,'bronze',6)
    for r in (.41,2.29,2.394):
        edge([(X+r*cos(j*tau/64),Y+6.14,67.25+r*sin(j*tau/64)) for j in range(65)],.042,'lead',8)

def globe(x,y,z,R):
    def sp(a,b,r=1.):return (x+R*r*cos(b)*cos(a),y+R*r*cos(b)*sin(a),z+R*r*sin(b))
    # Die-cut stars and fine inlaid constellation strokes conform to the curved sphere.
    def star(a,b,size,point=4):
        pts=[sp(a,b,1.019)]
        for j in range(point*2):
            phi=pi*j/point
            w=size*(.305 if j%2 else 1.)
            pts.append(sp(a+w*cos(phi)/cos(b),b+w*sin(phi),1.0043))
        mesh(pts,[(0,j+1,(j+1)%(point*2)+1) for j in range(point*2)],'gold')
    def stroke(path,width,m='bronze',dr=1.003):
        for (a,b),(c,d) in zip(path,path[1:]):
            count=max(1,ceil(hypot(a-c,b-d)/.063))
            l=hypot(a-c,b-d) or 1
            u,v=width*(b-d)/l,width*(c-a)/l
            mesh([sp(a+(c-a)*i/count+t*u,b+(d-b)*i/count+t*v,dr)
                  for i in range(count+1) for t in [-1,1]],
                 [(i,i+2,i+3,i+1) for i in range(0,count*2,2)],m)
    loft([[sp(j*tau/96,-pi*.4998+pi*.9996*k/48) for j in range(96)] for k in range(49)],'patina',True)
    for j in range(18):stroke([(j*tau/18,-1.56),(j*tau/18,1.56)],.003,'bronze')
    for j in range(-5,6):stroke([(0,j*.26),(tau,j*.26)],.0028,'gold' if j==0 else 'bronze')
    # Traced decorative figures, not a surveyed celestial catalogue.
    figures=[
        [[(-.41,.12),(-.3,.27),(-.2,.3),(-.04,.17),(.17,.22),(.32,.17),(.36,.06),(.44,.04),(.34,-.05),(.22,-.05),(.2,-.19),(.27,-.23),(.16,-.23),(.06,-.08),(-.14,-.06),(-.22,-.19),(-.14,-.26),(-.26,-.23),(-.31,-.04),(-.34,.14),(-.44,.11)],
         [(-.33,.16),(-.16,.09),(-.09,.14),(.14,.07),(.24,-.02)],[(.09,-.06),(-.12,.01),(-.17,.11)]],
        [[(-.45,-.08),(-.31,.07),(-.17,.1),(-.31,.25),(-.02,.2),(.07,.08),(.25,.08),(.31,.16),(.47,.135),(.35,.09),(.31,.00),(.14,-.05),(.03,-.16),(-.22,-.24),(-.14,-.12),(-.38,-.16),(-.2,-.06),(-.45,-.08)],
         [(-.28,.21),(-.07,.15),(.08,.023),(-.04,-.09),(-.25,-.15)],[(-.22,.18),(-.05,.1),(.01,.034),(-.11,-.064)]],
        [[(-.36,.24),(-.46,.14),(-.38,-.02),(-.26,-.04),(-.18,.17),(-.03,.21),(.14,-.04),(.25,-.04),(.32,.06),(.31,.18),(.23,.26),(.34,.24),(.41,.11),(.36,-.085),(.23,-.15),(.034,-.09),(-.07,.093),(-.14,.065),(-.19,-.12),(-.32,-.19),(-.47,-.115)]]]
    # Midpoint corner cutting smooths contours before projection on the globe.
    def smooth(path):
        for _ in range(2):
            path=path[:1]+[(a*(1-u)+c*u,b*(1-u)+d*u) for (a,b),(c,d) in zip(path,path[1:]) for u in (.21,.79)]+path[-1:]
        return path
    for i in range(6):
        for j in range(-1,2):
            a0=tau*i/6+.03+j*.31; b0=j*.58
            form=figures[(i+j)%3]
            for f,path in enumerate(form):
                pts=[(a0+u*(.96 if (i+j)%2 else -.96),b0+v+.036*sin(9*u+i)) for u,v in path]
                stroke(smooth(pts),.0048 if f==0 else .003,'gold' if f==0 else 'bronze',1.005)
                if not f:
                    anchors=pts[1::5]
                    for a,b in anchors:star(a,b,.033,5)
                    stroke(anchors,.0023,'silver',1.006)
                    # Chased line hatching on belly, feathers and scales.
                    for index,(u,v) in enumerate(path[:-1]):
                        c,d=pts[index]; u1,v1=pts[index+1]
                        if hypot(c-u1,d-v1)<.058:continue
                        for w in (.4,.7):
                            aa,bb=c+(u1-c)*w,d+(v1-d)*w
                            stroke([(aa,bb),(.87*aa+.13*a0,.87*bb+.13*b0)],.0028,'bronze',1.005)
    rng=random.Random(9502)
    for i in range(220):
        star(rng.uniform(-pi,pi),rng.uniform(-1.297,1.297),rng.uniform(.008,.038))

def instrument(x,y,z,S,major):
    def local(i,j,k):return x+S*i,y+S*j,z+S*k
    def point(r,a,tilt,yaw,w=0):
        u=r*cos(a);v=r*sin(a)*cos(tilt)-w*sin(tilt); k=r*sin(a)*sin(tilt)+w*cos(tilt)
        return local(u*cos(yaw)-v*sin(yaw),u*sin(yaw)+v*cos(yaw),k)
    # Paired meridians and a single wide zodiac belt with beaded lips and index plates.
    rings=[(2.38,pi/2,-.44,.103,.083),(2.251,pi/2,pi/2-.44,.097,.063),
           (2.095,-.827,1.23,.524,.1),(1.961,0,.13,.137,.064)]
    if not major:rings=rings[:3]+[(1.94,0,1.32,.109,.069),(1.62,-.16,.16,.052,.04)]
    for i,(r,t,yaw,w,h) in enumerate(rings):
        def f(a,u,v):return point(r+u,a,t,yaw,v)
        N=160 if major else 96
        def rim(section,m):
            n=len(section)
            vs=[f(tau*j/N,u,v) for j in range(N) for u,v in section]
            fs=[(n*j+k,n*((j+1)%N)+k,n*((j+1)%N)+(k+1)%n,n*j+(k+1)%n) for j in range(N) for k in range(n)]
            mesh(vs,fs,m)
        l=w*.5;c=.009
        rim([(0,-l+c),(c,-l),(h-c,-l),(h,-l+c),(h,l-c),(h-c,l),(c,l),(0,l-c)],'bronze')
        if i==2:
            for d in (-1,1):
                rim([(-.013,l*d-.016),(h+.012,l*d-.016),(h+.012,l*d+.016),(-.013,l*d+.016)],'gold')
            for j in range(24):
                a=tau*j/24
                beam(f(a,-.003,-l),f(a,-.003,l),S*.012,'bronze',6)
                for side in (-1,1):
                    beam(f(a,h-.012,l*.78*side),f(a,h+.018,l*.78*side),S*.032,'gold',8)
                    beam(f(a,-.012,l*.78*side),f(a,.012,l*.78*side),S*.032,'gold',8)
        if major and i in (0,1,2,3):
            # A blackened chase bounded by narrow gold beads. These sit on the two
            # edges of each orrery band. Relief has physical depth at grazing angles.
            for sign in (-1,1):
                v0=(l-.014)*sign
                rim([(h-.004,v0-.006),(h+.007,v0-.006),(h+.007,v0+.006),(h-.004,v0+.006)],'gold')
                if i==2:
                    vl=(l-.052)*sign
                    rim([(h-.001,vl-.01),(h+.003,vl-.01),(h+.003,vl+.01),(h-.001,vl+.01)],'iron')
                    rim([(-.005,vl-.004),(.001,vl-.004),(.001,vl+.004),(-.005,vl+.004)],'gold')
        if major and i==2:
            # Hour numerals and engraved sunbursts alternate on the eccentric gilded ring.
            romans=['I','II','III','IIII','V','VI','VII','VIII','IX','X','XI','XII']
            def glyph(a,pts,ww,material,inner=False):
                for (u1,v1),(u2,v2) in zip(pts,pts[1:]):
                    dd=hypot(u2-u1,v2-v1)
                    du=ww*(v2-v1)/dd;dv=ww*(u1-u2)/dd
                    pts3=[f(a+(u+t*du)/r,(-.005 if inner else h+.004),v+t*dv)
                          for u,v,t in ((u1,v1,-1),(u1,v1,1),(u2,v2,1),(u2,v2,-1))]
                    mesh(pts3,[(3,2,1,0) if inner else (0,1,2,3)],material)
            for k in range(12):
                a=tau*(2*k+.5)/24
                for inner in [True,False]:
                    for j,letter in enumerate(romans[k]):
                        x0=(j-(len(romans[k])-1)/2)*.075*(-1 if inner else 1)
                        lines={'I':[[[0,1],[0,-1]]],'X':[[[-1,1],[1,-1]],[[1,1],[-1,-1]]],
                               'V':[[[-1,1],[0,-1],[1,1]]]}[letter]
                        for line in lines:
                            glyph(a,[(x0+u*.029,v*.088) for u,v in line],.008,'gold',inner)
                        for side in (-1,1):
                            glyph(a,[(x0-.029,side*.089),(x0+.029,side*.089)],.005,'gold',inner)
                    a1=a+tau/24
                    for j in range(16):
                        q=tau*j/16
                        glyph(a1,[(s*cos(q),s*sin(q)) for s in (.032,.133 if j%2 else .077)],.007,'gold',inner)
                    glyph(a1,[(.086*cos(j*pi/12),.086*sin(j*pi/12)) for j in range(25)],.004,'gold',inner)
        if i in (0,2,3):
            count=360 if major else 144
            for j in range(count):
                a=tau*j/count
                wid=.0026 if j%10==0 else .0014
                u0=-l*.91
                u1=l*(-.67 if j%5==0 else -.81) if i==2 else l*(.84 if j%30==0 else (.21 if j%10==0 else -.5))
                mesh([f(a+da,h+.002,u) for da,u in [(-wid,u0),(wid,u0),(wid,u1),(-wid,u1)]],[(0,1,2,3)],'gold')
    if major:globe(x,y,z,.845)
    else:
        for j in range(4):
            a=tau*j/4-.44
            beam(local(0,0,0),local(1.962*cos(a),1.962*sin(a),0),S*.023,'iron')
        cyl((x,y,z),.053,.129,'bronze',16)
    beam(local(0,0,-2.616),local(0,0,2.69),S*.043,'bronze',16)
    for sign in (-1,1):
        for u,w in [(2.36,.146),(2.56,.094),(1.015,.168)] if major else [(2.36,.145),(2.53,.1)]:
            turn(x,y,[(S*r,z+S*(u*sign+v)) for r,v in [(.42*w,-.153),(w,-.073),(w,.061),(.42*w,.15)]],'bronze',20)
            cyl((x,y,z+S*u*sign),S*(w+.007),S*.028,'gold',24)
        # Cross shafts end inside the outer ring. Hubs tie the tilted frame to its bearings.
        for a in (-.44,-.44+pi/2):
            def pin(r):return local(sign*r*cos(a),sign*r*sin(a),0)
            beam(pin(1.88),pin(2.405 if a<0 else 2.281),S*.031,'iron',10)
            beam(pin(1.958),pin(2.137),S*.061,'bronze',14)
            for r in (2.012,2.126,2.24):
                beam(pin(r-.011),pin(r+.011),S*.075,'gold',16)
            rr=2.468 if a<0 else 2.319
            beam(pin(rr-.047),pin(rr+.014),S*.081,'bronze',16)
            beam(pin(rr+.011),pin(rr+.042),S*.052,'gold',6)
        def pivot(r):return local(sign*r*cos(1.23),sign*r*sin(1.23),0)
        beam(pivot(1.946),pivot(2.204),S*.049,'gold',14)

def build():
    shaft();roof();decks()
    group('A09_Armillary_major')
    instrument(A,B,69.355,.782,True)
    turn(A,B,[(.075,71.317),(.144,71.49),(.097,71.58),(.065,72.28),(.16,72.34),
              (.214,72.54),(.34,72.68),(.358,72.84)],'bronze',32)
    for z,r in [(71.48,.159),(71.62,.101),(72.26,.122),(72.53,.225),(72.667,.352)]:
        cyl((A,B,z),r,.036,'gold',32)
    group('A10_Armillary_minor')
    instrument(A,B,65.898,.316,False)
    turn(A,B,[(.642,lo),(.642,lo+.102),(.571,lo+.159),(.526,62.705),(.397,62.788),
                (.28,62.937),(.223,63.062),(.192,64.435),(.26,64.597),(.35,64.679),
                (.34,64.783),(.182,64.902),(.104,65.097)],'bronze',40)
    for z,r in [(62.56,.62),(62.81,.402),(63.067,.253),(64.429,.236),(64.72,.364),(64.866,.24)]:
        mould(A,B,z,r,'gold',32)
    for i in range(16):
        a=tau*i/16
        beam(pol(A,B,.218,a,63.09),pol(A,B,.187,a,64.39),.024,'bronze',8)
        cyl(pol(A,B,.593,a,62.468),.027,.039,'iron',6)
    # Free-standing lower model linked by a slim common spindle.
    cyl((A,B,67),.024,1.264,'bronze',16)
    for z in (66.761,67.197):mould(A,B,z,.071,'gold',16)
