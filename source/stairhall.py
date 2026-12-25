"""The Hall of Hours. Static, exchangeable staircase with two upper berths.
Coordinates in metres, Z upwards. S20 may be turned half a revolution about PIVOT.
The through routes and both flights of the west stair are independent of S20.
"""
from kit import *
import random
from gallery import frame

PIVOT=(0.,1.42,5.4)
WEST=[(0,-7.2,0),(0,0,0),(-5.72,0,0),(-5.72,1.4,0),(-5.72,5.94,3.06),
      (-5.72,6.89,3.06),(-4.62,6.89,3.06),(-1.17,6.89,5.4),(0,6.89,5.4),(0,8,5.4)]
TURN=[(0,6.89,5.4),(0,1.42,5.4),(1.06,1.42,5.4),(4.71,1.42,7.92),(5.7,1.42,7.92)]

def slab(x1,x2,y1,y2,z,d=.32,m='stone2'):
    # All three courses end at the surveyed contact planes. The lower
    # fascia used to project through adjoining decks and the upper sill.
    for lo,hi,stone in ((0,.104,'ashlar'),(.104,d-.069,m),(d-.069,d,'stone')):
        box(((x1+x2)/2,(y1+y2)/2,z-(lo+hi)/2),(x2-x1,y2-y1,hi-lo),stone)

def lathe(p,sections,n=8):
    x,y,z=p
    v=[];f=[];m=[]
    for j,(h,r,k) in enumerate(sections):
        for i in range(n):
            t=tau*(i+.5)/n
            v.append((x+r*cos(t),y+r*sin(t),z+h))
            if j:
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                f.append((a,b,b+n,a+n));m.append(k)
    f.extend([tuple(reversed(range(n))),tuple(range(len(v)-n,len(v)))])
    mesh(v,f,m+[sections[0][-1],sections[-1][-1]])

def post(x,y,z,crown=True):
    for h,d,w,m in [(.12,.24,.286,'stone2'),(.56,.70,.213,'stone'),(.255,.07,.248,'trim'),
                    (.86,.091,.241,'ashlar'),(.957,.126,.287,'stone2'),(1.042,.058,.311,'trim')]:
        box((x,y,z+h),(w,w,d),m)
    if crown:
        lathe((x,y,z),[(1.07,.104,'stone'),(1.13,.104,'stone'),(1.2,.142,'ashlar'),
                       (1.31,.068,'ashlar'),(1.334,.064,'bronze'),(1.416,.005,'gold')],8)

def rail(a,b,cap=True):
    dx,dy,dz=[v-u for u,v in zip(a,b)]
    run=hypot(dx,dy);r=atan2(dy,dx)
    if run<.08:return
    def pt(t,h=0,w=0):
        return (a[0]+dx*t-w*sin(r),a[1]+dy*t+w*cos(r),a[2]+dz*t+h)
    def ribbon(h0,h1,w,m):
        mesh([pt(t,h,s*w) for t in (0,1) for h,s in [(h0,-1),(h0,1),(h1,1),(h1,-1)]],
             [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    ribbon(-.12,.153,.098,'stone2');ribbon(.11,.176,.106,'ashlar')
    ribbon(.864,.939,.095,'stone');ribbon(.937,.985,.121,'trim')
    ribbon(.986,1.027,.106,'walnut')
    count=max(2,round(run/.305))
    for j in range(1,count):
        t=j/count
        x,y,z=pt(t)
        if j%7==0 and j<count-1:
            post(x,y,z,False);continue
        # Open stone arcade with narrow trefoiled heads.
        lathe((x,y,z),[(.112,.103,'stone'),(.229,.089,'stone'),(.266,.068,'trim'),
              (.3,.048,'ashlar'),(.624,.048,'stone'),(.685,.077,'ashlar'),(.73,.079,'trim'),
              (.753,.059,'stone'),(.924,.081,'stone')],6)
        for s in (-1,1):
            p=pt(t,.71);q=pt(t+s*.27/count,.82);u=pt(t+s*.52/count,.895)
            beam(p,q,.032,'ashlar',5);beam(q,u,.032,'ashlar',5)
    if cap and cap!='end':post(*a)
    if cap and cap!='start':post(*b)

def flight(a,b,n,w=1.97):
    x,y,z=a;dx,dy,dz=[v-u for u,v in zip(a,b)]
    length=hypot(dx,dy);ang=atan2(dy,dx)
    def pt(d,v,h):
        return (x+d*cos(ang)-v*sin(ang),y+d*sin(ang)+v*cos(ang),z+h)
    def block(d,v,h,A,B,H,m):
        box(pt(d,v,h),(A,B,H),m,ang)
    def stringer(v,width,lo,hi,k):
        mesh([pt(d,v+s*width/2,h+d/length*dz) for d in (0,length)
              for h,s in [(lo,-1),(lo,1),(hi,1),(hi,-1)]],
             [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],k)
    stringer(0,w-.018,-.313,-.037,'stone2')
    for j in range(n):
        d=(j+.5)*length/n;h=dz*(j+1)/n
        block(d,0,h-.122,length/n,w,.24,'stone')
        block(d-.013,0,h-.026,length/n+.026,w+.024,.052,'tile' if j%4 else 'ashlar')
        block(d-length/n/2-.012,0,h-.065,.029,w+.005,.026,'trim')
        # Bronze nosing is set into the riser, clear of the walking surface.
        block(d-length/n/2-.027,0,h-.062,.003,w-.17,.009,'bronze')
    for s in (-1,1):
        stringer(s*(w*.5-.04),.133,-.356,-.254,'ashlar')
        stringer(s*(w*.5-.04),.164,-.313,-.284,'trim')
        # Each base bears on a tread. The far end is in the upper landing datum.
        rail(pt(.06,s*(w*.5-.105),dz/n),pt(length-.06,s*(w*.5-.105),dz))
    for j in range(n//3):
        t=(3*j+1)/n
        block(t*length,0,t*dz-.32,.079,w-.04,.128,'stone')

def pavement():
    group('S01_Pavement')
    slab(-7,7,-8,8,-.016)
    rng=random.Random(3902)
    for i in range(20):
        for j in range(23):
            x=(i-9.5)*.7;y=(j-11)*.69565
            box((x,y,-.027),(.692,.688,.054),rng.choice(['stone','floor','tile']) if (i+j)%2 else 'stone2')
    for s in (-1,1):
        for o,w,m in [(1.174,.067,'bronze'),(1.27,.095,'slate'),(1.354,.034,'trim')]:
            for t in (-1,1):
                box((s*o,t*5.05,.002),(w,5.89,.005),m)
                box((t*4.55,s*o,.002),(4.89,w,.005),m)
    for j in range(48):
        def r(t,d):return (cos(t*tau/48)*d,sin(t*tau/48)*d,.006)
        for a,b,m in [(1.86,1.902,'bronze'),(1.61,1.848,'stone2' if j%2 else 'ashlar'),
                      (1.553,1.607,'trim'),(.351,.429,'bronze'),(.156,.35,'slate2')]:
            mesh([r(j,a),r(j,b),r(j+1,b),r(j+1,a)],[(0,1,2,3)],m)
    for j in range(0,48,3):
        mesh([r(j-1.5,.45),r(j,.436),r(j+1.5,.45),r(j,1.53 if j%2==0 else 1.032)],
             [(1,0,3),(1,3,2)],['slate','bronze'])
    cyl((0,0,.005),.16,.01,'patina',24)

def decks():
    group('S02_WestLower')
    flight(WEST[3],WEST[4],17,2.08)
    group('S03_WestReturn')
    slab(-7,-4.62,5.94,8,3.06)
    flight((-4.62,6.965,3.06),(-1.17,6.965,5.4),13,2.046)
    rail((-6.71,6.03,3.06),(-6.71,7.72,3.06))
    group('S04_HeadLanding')
    slab(-1.17,1.31,5.94,8,5.4)
    slab(-1.06,1.06,.36,5.94,5.4)
    rail((.957,2.38,5.4),(.957,7.79,5.4))
    rail((-.957,2.38,5.4),(-.957,5.84,5.4))
    rail((-.937,.474,5.4),(.937,.474,5.4))
    # Round bearing and counterweight tucked below the turntable.
    lathe((0,1.42,0),[(4.04,.056,'gold'),(4.26,.177,'bronze'),(4.31,.135,'gold'),
          (4.49,.297,'iron'),(4.68,.641,'bronze'),(4.812,.73,'iron'),(4.86,.784,'gold'),
          (4.987,.79,'bronze'),(5.02,.978,'iron'),(5.1,.983,'bronze')],32)
    for j in range(32):
        a=tau*j/32
        box((.798*cos(a),1.42+.798*sin(a),4.927),(.112,.084,.116),'bronze',a)
    for x in (-.78,.78):
        beam((x,7.83,3.07),(x,4.46,5.13),.18,'stone',8)
        beam((x,7.85,4.1),(x,1.42,5.13),.152,'stone2',8)
    group('S05_UpperGallery')
    slab(-7,7,-7.995,-5.91,7.92)
    rail((-4.824,-6.05,7.92),(4.824,-6.05,7.92))
    for s in (-1,1):
        slab(*sorted([s*4.71,s*7.0]),-5.91,3.75,7.92)
        rail((s*4.824,-5.926,7.92),(s*4.824,.446,7.92),'end')
        rail((s*4.824,2.391,7.92),(s*4.824,3.626,7.92))
        rail((s*4.948,3.626,7.92),(s*6.72,3.626,7.92),'end')
        for y in (-5.61,-3.15,-.69,1.77,3.43):
            beam((s*6.87,y,6.13),(s*4.953,y,7.594),.19,'stone2',8)
            beam((s*6.87,y,6.642),(s*4.919,y,7.613),.16,'ashlar',8)
            box((s*6.75,y,6.221),(.386,.545,.487),'stone')
            box((s*6.735,y,6.477),(.423,.641,.128),'ashlar')
    group('S20_PivotFlight')
    flight(TURN[2],TURN[3],14,1.83)
    for s in (-1,1):
        beam((.38,s*.62+1.42,4.86),(3.179,s*.62+1.42,6.598),.117,'bronze')
        beam((.42,s*.62+1.42,4.84),(1.16,s*.62+1.42,5.178),.161,'iron')

def south():
    group('S06_SouthGate')
    box((0,-8.16,5.4),(14,.33,10.8),'stone2')
    for s in (-1,1):
        for z,h,d,m in [(.17,.34,.41,'stone2'),(.384,.105,.34,'trim'),(.48,.083,.32,'stone'),
                       (4.949,.184,.25,'stone2'),(5.094,.117,.29,'ashlar'),(5.19,.089,.19,'trim'),
                       (7.391,.34,.4,'stone2'),(7.576,.098,.54,'ashlar')]:
            box((s*4.362,-7.989,z),(5.26,d,h),m)
        for x in (s*1.674,s*6.371):
            box((x,-7.883,3.75),(.542,.317,7.5),'stone')
            for z,w,d,h,m in [(.283,.766,.613,.566,'stone2'),(.634,.671,.55,.133,'ashlar'),
                            (3.161,.698,.544,.196,'ashlar'),(3.03,.642,.433,.094,'stone2'),
                            (6.386,.681,.47,.29,'stone2'),(6.603,.75,.61,.179,'trim')]:
                box((x,-7.809,z),(w,d,h),m)
            for offs in (-.138,0,.138):
                cyl((x+offs,-7.671,3.518),.094,5.794,'ashlar',10)
            beam((x,-7.757,6.49),(x,-6.152,7.604),.186,'stone2')
        # Each leaf has three fielded panels, strapwork and a bronze drop ring.
        x=s*.65
        box((x,-7.918,1.606),(1.286,.173,3.212),'wood')
        for j in range(8):
            box(((j+.5)*.1615*s,-7.814,1.602),(.155,.066,3.204),'oak' if j%2 else 'walnut')
        for v in (-.514,.514):
            box((x+v,-7.744,1.643),(.118,.108,3.286),'wood')
        for h in (.147,.844,1.972,3.046):
            box((x,-7.704,h),(1.23,.108,.114),'wood')
            box((x,-7.636,h),(1.162,.045,.061),'iron')
            for i in range(6):
                u=x+(i-2.5)*.193
                beam((u,-7.624,h),(u,-7.59,h),.021,'bronze',8)
            for sign in (-1,1):
                beam((s*1.21,-7.62,h),(s*.844,-7.62,h+sign*.165),.017,'iron')
                beam((s*.844,-7.62,h+sign*.165),(s*.767,-7.62,h+sign*.141),.022,'bronze')
        for j in range(3):
            u=x+(j-1)*.287
            box((u,-7.752,2.485),(.048,.065,.779),'oak')
            beam((u-.114,-7.707,2.754),(u,-7.707,2.927),.024,'bronze')
            beam((u+.114,-7.707,2.754),(u,-7.707,2.927),.024,'bronze')
        beam((s*.227,-7.776,1.312),(s*.227,-7.634,1.312),.142,'iron',8)
        beam((s*.227,-7.634,1.312),(s*.227,-7.569,1.312),.064,'gold',8)
        def kn(t):return (s*.227+.098*cos(t),-7.588,1.224+.098*sin(t))
        for j in range(16):beam(kn(tau*j/16),kn(tau*(j+1)/16),.016,'bronze',6)
        # Pointed transom springing above the doors.
        def arch(t,r,y):return (s*(-.65+r*cos(t*acos(1/3))),y,3.17+r*sin(t*acos(1/3)))
        for i in range(18):
            a=i/18;b=(i+1)/18
            u,y,h=arch(a,1.95,-7.835)
            v,y,h2=arch(b,1.95,-7.835)
            vv=[(u,y,3.144),(v,y,3.144),(v,y,h2),(u,y,h)]
            mesh(vv,[tuple(range(4)) if s==1 else (3,2,1,0)],'stained' if i%4 else 'amber')
            if i%3==1:beam((u,y+.06,3.141),(u,y+.06,h),.031,'iron')
            for r,y,th,m in [(1.99,-7.787,.104,'stone2'),(2.104,-7.716,.073,'trim'),(2.273,-7.779,.141,'ashlar')]:
                beam(arch(a,r,y),arch(b,r,y),th,m,7)
        for j in range(2):
            for k in range(2):
                frame(s*(2.915+j*1.949),-7.982,1.555+k*2.17,1.385 if j else 1.619,1.831,1,116+4*j+2*k+s)
        # Hang between the projecting corbels of the southern gallery.
        for j,(u,w,h) in enumerate(((2.623,1.066,1.536),(4.125,.844,1.32),(5.113,.844,1.32))):
            frame(s*u,-7.983,6.292,w,h,1,120+3*j+s)
        for j in range(4):
            frame(s*(.819+j*1.632),-7.983,9.213,1.275,1.775,1,222+3*j+s)
    box((0,-7.747,3.136),(2.749,.249,.17),'stone')
    box((0,-7.746,3.228),(2.697,.25,.041),'trim')
    for i in range(32):
        a=tau*i/32;b=tau*(i+1)/32
        beam((.38*cos(a),-7.639,3.866+.38*sin(a)),(.38*cos(b),-7.639,3.866+.38*sin(b)),.038,'bronze')
        if i%4==0:beam((0,-7.642,3.866),(.367*cos(a),-7.642,3.866+.367*sin(a)),.017,'iron')
    frame(0,-7.984,6.265,1.841,1.493,1,73)

def north():
    group('S07_NorthDado')
    # The floor structure of R01 bears on this wall at +5.1795 m.
    # Keep its entire top face below the boards, including the open door.
    bearing=5.4-.118-.205/2
    box((0,8.168,bearing/2),(14,.336,bearing),'stone')
    for z,w,h,m in [(.237,.331,.474,'stone2'),(.51,.4,.12,'ashlar'),(2.591,.236,.173,'stone2'),
                   (2.704,.283,.083,'trim'),(4.948,.194,.241,'stone2'),(5.106,.315,.114,'ashlar')]:
        box((0,8.049,z),(14,w,h),m)
    for i in range(7):
        x=-5.946+1.982*i
        frame(x,7.984,1.561,1.496,1.655,-1,347+i)
        if i>=4:frame(x,7.984,3.854,1.546,1.806,-1,417+i)

def lights():
    group('S08_Gasoliers')
    # Gilded quatrefoil cage lanterns, each with an optically warm glass sleeve.
    for x,y,z in [(a,b,2.165) for a in (-3.911,3.911) for b in (-7.315,)]+[(0,7.309,2.932)]:
        s=1 if y>0 else -1
        beam((x,y+s*.741,z-.393),(x,y,z-.273),.044,'iron')
        beam((x,y+s*.732,z+.086),(x,y,z-.31),.029,'bronze')
        lathe((x,y,z),[(-.501,.01,'gold'),(-.393,.071,'bronze'),(-.287,.089,'iron'),(-.201,.165,'bronze'),
            (-.167,.156,'gold'),(.211,.197,'lit'),(.242,.22,'bronze'),(.272,.223,'gold'),(.452,.046,'iron'),
            (.533,.044,'bronze'),(.612,.001,'gold')],8)
        for i in range(8):
            a=(i+.5)*tau/8
            beam((x+.156*cos(a),y+.156*sin(a),z-.194),(x+.201*cos(a),y+.201*sin(a),z+.224),.013,'iron',5)

def ceiling():
    group('S09_CofferedLantern')
    slab(-7,7,-8,8,11.08,.28,'wood')
    for i in range(8):
        for j in range(9):
            x=(i-3.5)*1.742;y=(j-4)*1.765
            box((x,y,10.751),(1.704,1.729,.106),'walnut')
            for s in (-1,1):
                box((x+s*.737,y,10.617),(.054,1.546,.186),'oak')
                box((x,y+s*.754,10.617),(1.42,.051,.186),'oak')
            if 2<=i<=5 and 2<=j<=6:
                box((x,y,10.649),(1.377,1.407,.083),'stained')
                for s in (-1,1):
                    beam((x-.698,y+s*.701,10.581),(x+.698,y-s*.701,10.581),.042,'bronze')
                    for u in (.22,.475):
                        box((x+s*u,y,10.569),(.024,1.412,.05),'iron')
                        box((x,y+s*u,10.554),(1.412,.024,.05),'iron')
            else:
                box((x,y,10.673),(1.036,1.036,.114),'wood',pi/4)
                for s in (-1,1):
                    beam((x-.667,y+s*.665,10.552),(x+.669,y-s*.672,10.552),.046,'walnut')
            lathe((x,y,10.408),[(0,.042,'bronze'),(.087,.135,'bronze'),(.145,.161,'gold'),(.233,.22,'wood')])
    for i in range(9):
        x=(i-4)*1.742
        box((x,0,10.565),(.132,16,.426),'wood')
        box((x,0,10.348),(.08,16,.04),'oak')
    for j in range(10):
        y=(j-4.5)*1.765
        box((0,y,10.516),(14,.132,.431),'wood')
        box((0,y,10.31),(14,.184,.081),'oak')
    # A suspended clock dial is visible from below the galleries.
    group('S10_CelestialDial')
    # Continuous shared normals around the rolled bands. No radial end caps.
    for r,h,d,m in [(2.091,8.102,.069,'iron'),(2.091,8.388,.066,'bronze'),
                    (1.747,8.216,.03,'bronze'),(1.356,8.151,.046,'gold')]:
        verts=[];faces=[]
        for i in range(96):
            phi=i*tau/96
            for j in range(10):
                theta=j*tau/10;rho=r+d*cos(theta)
                verts.append((rho*cos(phi),-2.611+rho*sin(phi),h+d*sin(theta)))
                a=i*10;b=(i+1)%96*10;k=(j+1)%10
                faces.append((a+j,b+j,b+k,a+k))
        mesh(verts,faces,m)
    for i in range(64):
        def pt(r,t,h):return (r*cos(t*tau/64),-2.611+r*sin(t*tau/64),h)
        beam(pt(2.091,i,8.102),pt(2.091,i,8.388),.028,'bronze',6)
        if i%4==0:
            beam(pt(1.356,i,8.151),pt(2.091,i,8.31),.033,'bronze',6)
            lathe(pt(2.091,i,8.39),[(0,.062,'bronze'),(.051,.091,'bronze'),(.09,.106,'gold'),(.119,.113,'bronze'),
                   (.132,.096,'gold'),(.289,.078,'lit'),(.329,.062,'lit'),(.345,.048,'bronze'),(.391,.016,'gold')],16)
            if i%16==0:beam(pt(2.091,i,8.381),pt(1.092,i,10.563),.023,'iron')
            if i%8==0:beam(pt(.172,i,8.19),pt(1.35,i,8.15),.022,'bronze',6)
    lathe((0,-2.611,7.533),[(0,.023,'gold'),(.218,.091,'bronze'),(.307,.126,'gold'),
          (.57,.279,'bronze'),(.693,.241,'iron'),(.871,.126,'gold'),(.924,.044,'bronze'),(3.13,.038,'iron')],16)

def build():
    pavement()
    decks()
    south()
    north()
    lights()
    ceiling()
    gallery()

    
def gallery():
    # Inward-facing paintings are mounted on the shared partitions.
    # Local mounting plane y=0 is rotated into the east or west wall.
    import kit
    group('S11_Gallery')
    v=kit.parts['S11_Gallery'][0]
    for side in (-1,1):
        for j in range(4):
            frame(side*(2.894+2.418*(j%2)),7.992,6.619+2.28*(j//2),1.91,1.938,-1,832+j+8*side)
        a=len(v)
        for n in range(2):
            for sign in (-1,1):
                y=sign*(3.352+n*2.525)
                for z,h,w in [(1.711,2.145,1.922),(4.536,2.509,1.974),(8.939,1.512,1.711)]:
                    mount=2.39 if n==0 and sign>0 and z>8 else y
                    if n and sign>0 and side<0:
                        if z<2:z,h,w=1.563,1.966,1.761
                        elif z<6:z,h,w=5.362,1.612,1.37
                    frame(side*mount,0,z,w,h,1,339+17*n+int(z)*5+sign*12+4*side)
        frame(0,0,8.906,2.52,1.617,1,647+side)
        for i in range(a,len(v)):
            u,d,z=v[i]
            v[i]=(side*(6.996-d),side*u,z)
    # A blind arcade carries the upper gallery above the southern gate.
    group('S12_Spandrils')
    for i in range(5):
        x=(i-2)*2.313
        for s in (-1,1):
            def arc(t,y,r):
                return x+s*(1.15-r*(1-cos(t*pi/2))),y,6.429+1.101*sin(t*pi/2)
            for j in range(9):
                for r,y,w,k in [(1.15,-6.092,.106,'stone'),(1.15,-5.973,.041,'trim')]:
                    beam(arc(j/9,y,r),arc((j+1)/9,y,r),w,k,7)
    for i in range(6):
        x=(i-2.5)*2.313
        beam((x,-7.85,5.671),(x,-6.093,6.385),.116,'stone')
        beam((x,-7.85,6.679),(x,-6.093,6.385),.128,'stone2')
        lathe((x,-6.093,6.076),[(0,.026,'bronze'),(.163,.131,'ashlar'),(.248,.165,'stone2'),
          (.297,.206,'trim'),(.365,.198,'stone'),(.592,.092,'ashlar'),(1.548,.095,'stone')],8)
