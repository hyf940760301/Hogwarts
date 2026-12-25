"""Great Hall interior study. HBP architectural study, calibrated in metres.

Local coordinates share the castle's X and Z. Y=0 is the long axis of the nave.
Warner Bros. Studio Tour London's published near-120 x 40 foot hall, seating
400 children, is the dimensional anchor. Tables and circulation are inferences.
https://www.wbstudiotour.co.uk/the-experience/explore-the-tour/sets/the-great-hall/
H01-H06 and H15-H16 require the same final fit as the castle.py hall shell.
H07-H14 are already in physical dimensions for a 36.576 x 12.192 m interior.
"""
from kit import *
from random import Random

Y0 = -37.0
BAYS = [-78.5+5.5*i for i in range(7)]
HOUSES = ('red','green','blue','amber')
def block(x,y,z,a,b,c,m,rot=0):
    box((x,Y0+y,z),(a,b,c),m,rot)

def bar(a,b,r,m,n=6):
    beam((a[0],Y0+a[1],a[2]),(b[0],Y0+b[1],b[2]),r,m,n)

def turn(x,y,z,profile,mat,n=8,caps=True):
    # Radius and height pairs. The profile can curl back into the bowl.
    vs=[(x+r*cos(t*tau/n),Y0+y+r*sin(t*tau/n),z+h) for r,h in profile for t in range(n)]
    fs=[(k+j,k+(j+1)%n,k+n+(j+1)%n,k+n+j) for k in range(0,len(vs)-n,n) for j in range(n)]
    if caps: fs.extend((list(reversed(range(n))),list(range(len(vs)-n,len(vs)))))
    mesh(vs,fs,mat)

def prism(x,y,z,curve,depth,m,along_x=True):
    # Closed polygonal section, extruded along the nave or transversely.
    k=len(curve)
    area=sum(ax*by-ay*bx for (ax,ay),(bx,by) in zip(curve,curve[1:]+curve[:1]))
    if (area<0)==along_x: curve=curve[::-1]
    pts=[(x+a,Y0+y+b,z+h) if along_x else (x+b,Y0+y+a,z+h)
         for a in (-depth*.5,depth*.5) for b,h in curve]
    faces=[list(reversed(range(k))),list(range(k,2*k))]
    faces.extend((i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k))
    mesh(pts,faces,m)

def member(x,y0,z0,y1,z1,w,d,m):
    s=d*.5/hypot(y1-y0,z1-z0)
    by,bz=s*(z1-z0),s*(y0-y1)
    prism(x,0,0,[(y0+by,z0+bz),(y1+by,z1+bz),(y1-by,z1-bz),(y0-by,z0-bz)],w,m)

def flagstones():
    group('H01_YorkStone')
    rng=Random(121)
    # Mortar, long stone courses with staggered joints, and a pair of border inlays.
    block(-62,0,.009,42.39,16.39,.018,'stone2')
    for j in range(21):
        y=(j-10)*.78
        a=-83.18
        while a < -40.85:
            b=min(a+rng.uniform(.86,1.43),-40.82)
            if -40.82-b < .38: b=-40.82
            m=rng.choice(['floor']*15+['tile','stone2'])
            block((a+b)/2,y,.024,b-a-.012,.768,.012,m)
            a=b
    for s in (-1,1):
        for y,w,m in ((1.17,.085,'stone2'),(1.104,.024,'trim'),(1.23,.01,'bronze')):
            block(-58.64,s*y,.032,35.58,w,.004,m)
        for i in range(31):
            block(-41.24-1.13*i,s*1.17,.036,.104,.104,.006,'bronze',pi/4)

def walls():
    group('H02_Panelling')
    for s in (-1,1):
        # Continuous carved oak panelling at shoulder height, stone sill course above.
        for y,z,b,c,m in [(8.146,1.08,.108,2.10,'wood'),(8.036,.18,.26,.30,'oak'),
                          (8.02,.41,.29,.115,'oak'),(8.006,2.07,.32,.13,'oak'),
                          (7.99,2.185,.34,.095,'wood'),(8.10,3.69,.20,.26,'stone2'),
                          (8.035,3.84,.33,.10,'ashlar')]:
            block(-62,s*y,z,42.34,b,c,m)
        for j in range(8):
            xc=-81.25+j*5.5
            for k in range(-3,4):
                x=xc+k*.635
                if x<-82.77 or x>-41.23: continue
                block(x,s*8.08,1.22,.57,.095,1.48,'oak')
                profile=[(-.23,.57),(.23,.57),(.23,1.63),(.13,1.78),(0,1.875),(-.13,1.78),(-.23,1.63)]
                prism(x,s*8.03,0,profile,.035,'wood',False)
                block(x,s*8.003,1.15,.058,.036,1.20,'oak')
                for u in (-.105,.105):
                    block(x+u,s*8.00,1.59,.095,.025,.095,'bronze',pi/4)
            # Small rectangular blocks, offset only a few centimetres, read in grazing light.
            for j2 in range(4):
                for u in range(5):
                    x=xc+(u-2)*.89
                    if -82.7<x<-41.3:
                        block(x,s*8.18,2.4+.357*j2,.875,.056,.349,'stone' if (u+j2)%5 else 'ashlar')
    group('H03_ClusteredPiers')
    for x in BAYS:
        for s in (-1,1):
            block(x,s*7.97,5.69,.94,.52,11.32,'stone')
            for a,b,r in [(-.384,7.769,.12),(.384,7.769,.12),(-.213,7.59,.102),(.213,7.59,.102),(0,7.58,.178)]:
                turn(x+a,s*b,0,[(r*1.25,.66),(r*1.25,.83),(r,.95),(r,9.19),(r*1.3,9.32),(r*1.3,9.47)],'ashlar',8)
            for z,w,d,h,mat in [(.21,1.27,.92,.36,'stone2'),(.49,1.17,.84,.20,'stone'),
                                (.64,1.21,.88,.10,'trim'),(3.84,1.13,.85,.12,'stone'),
                                (9.51,1.15,.98,.19,'trim'),(9.68,1.05,.92,.15,'stone2'),
                                (9.78,1.23,1.02,.15,'ashlar')]:
                block(x,s*(8.2-d/2),z,w,d,h,mat)

def timbers():
    group('H04_HammerbeamRoof')
    for s in (-1,1):
        for y,z,d,h in [(7.96,13.42,.45,.29),(7.92,13.86,.53,.42),(7.90,14.26,.58,.15)]:
            block(-62,s*y,z,42.35,d,h,'wood')
        for y in (.37,2.54,4.86,6.94):
            block(-62,s*y,28.57-1.5*(y+.8),42.37,.41,.45,'oak')
        # Narrow common rafters in each bay
        for j in range(8):
            for offset in (-1.38,0,1.38):
                x=-81.25+j*5.5+offset
                member(x,0,27.39,s*8.17,15.135,.17,.19,'wood')
    block(-62,0,27.23,42.31,.42,.53,'wood')
    for x in BAYS+[-82.82,-41.18]:
        for s in (-1,1):
            # Hammer post, stub beam and broad rising arch from corbel to upper collar.
            block(x,7.67*s,12.86,.51,.52,6.00,'oak')
            block(x,6.12*s,13.41,.63,3.8,.49,'wood')
            block(x,4.65*s,16.76,.43,.47,7.33,'oak')
            member(x,0,26.97,s*8.12,14.79,.56,.52,'oak')
            member(x,2.21*s,18.92,.22*s,22.14,.28,.32,'wood')
            member(x,4.66*s,16.17,6.69*s,13.62,.24,.25,'oak')
            for i in range(5):
                y=(5.11+i*.515)
                ht=26.83-y*1.5-13.6
                block(x,s*y,13.6+ht/2,.21,.145,ht,'wood')
            for i in range(5):
                y=.36+.88*i
                ht=26.90-y*1.5-19.53
                block(x,s*y,19.53+ht/2,.23,.15,ht,'wood')
            for cy,cz,dy,dz in ((7.54,10.15,3.09,3.18),(4.63,13.73,4.65,5.75)):
                pts=[(s*(cy-dy*(1-cos(a*pi/14))),cz+dz*sin(a*pi/14)) for a in range(8)]
                for p,q in zip(pts,pts[1:]):
                    member(x,*p,*q,.39,.37,'oak')
                    for b in (-.2,.2):bar((x+b,*p),(x+b,*q),.039,'wood',5)
            for y,z in [(4.66,13.21),(7.67,12.87)]:
                turn(x,s*y,z,[(.028,-.56),(.18,-.32),(.16,-.23),(.25,-.16),(.21,-.08),(.29,0)],'oak')
        block(x,0,19.49,.48,9.52,.37,'wood')
        block(x,0,23.22,.36,.44,7.93,'oak')
        turn(x,0,19.33,[(.045,-.67),(.23,-.28),(.18,-.13),(.31,-.05),(.29,.02)],'oak')

def kettle(x,y,z,r=.32):
    turn(x,y,z,[(.18*r,-1.37*r),(.28*r,-1.15*r),(.25*r,-1.09*r),(.26*r,-.78*r),(.58*r,-.62*r),(.82*r,-.51*r),(.98*r,-.22*r),(1.04*r,-.18*r),(1.02*r,-.11*r),(1.1*r,0),(.956*r,.02*r),(.77*r,-.31*r)],'iron',16)
    for R,Z in [(1.04,-.168),(.916,-.358),(.422,-.719)]:
        turn(x,y,z,[(R*r,(Z-.043)*r),((R+.021)*r,(Z+.047)*r)],'bronze',16,False)
    for t in range(10):
        a=t*tau/10
        bar((x+cos(a)*.535*r,y+sin(a)*.535*r,z-.651*r),(x+cos(a)*1.102*r,y+sin(a)*1.102*r,z+.074*r),.016,'bronze')
    turn(x,y,z,[(.84*r,-.172*r),(.819*r,.01*r),(.66*r,.152*r),(.20*r,.302*r)],'lit',11)
    rng=Random(round((x+y)*981))
    for t in range(9):
        a=t*tau/9
        h=rng.uniform(.41,1.27)*r
        offset=rng.uniform(.014,.68)*r
        x0=x+offset*cos(a); y0=y+offset*sin(a)+Y0
        lean=rng.uniform(-.123,.143)
        verts=[(x0+r*width*cos(i*tau/5)+lean*height*height,
                y0+r*width*sin(i*tau/5)+.052*sin(height*5.1+a),z+height*h)
                for width,height in ((.155,-.03),(.23,.143),(.184,.361),(.12,.596),(.078,.79),(.007,1)) for i in range(5)]
        faces=[(k+i,k+(i+1)%5,k+5+(i+1)%5,k+5+i) for k in range(0,25,5) for i in range(5)]
        mesh(verts,faces,'flame' if t%3 else 'lit')

def brackets():
    group('H05_Flambeaux')
    for s in (-1,1):
        for x in BAYS:
            # Openwork bracket, folded iron scrolls and crocket bosses.
            bar((x,s*7.53,2.14),(x,s*6.98,2.81),.054,'iron')
            bar((x,s*7.49,2.71),(x,s*7.01,2.75),.041,'bronze')
            for side in (-1,1):
                for k in range(11):
                    def scroll(i):
                        t=-.29+i*pi*.172
                        r=.181-i*.008
                        return (x+side*(.201-cos(t)*r),s*(7.10+.013*i),2.433+sin(t)*r)
                    bar(scroll(k),scroll(k+1),.022,'bronze')
                bar((x,s*7.119,2.174),(x+.409*side,s*7.117,2.51),.028,'bronze')
            turn(x,s*7.45,0,[(.044,1.20),(.101,1.342),(.091,1.421),(.043,1.45),(.045,2.863),(.061,2.886),(.061,2.917),(.004,3.145)],'iron',8)
            kettle(x,6.97*s,3.05,.278)
    for y in (-6.49,6.49):
        turn(-42.65,y,.03,[(.317,0),(.31,.16),(.26,.26),(.19,.27),(.14,.39),(.105,1.68),(.29,1.79),(.22,1.92)],'iron')
        kettle(-42.65,y,2.19,.37)

def cloth(x,y,z,w,h,col,side):
    # Embroidered stripes, folds and edging share the same surface.
    bar((x,y-w*.61,z+.04),(x,y+w*.61,z+.04),.038,'bronze')
    for s in (-1,1):
        turn(x,y+s*w*.604,z,[ (.014,-.39),(.047,-.29),(.029,-.15),(.085,.01),(.016,.132)],'bronze')
    def point(u,v):
        wav=(.062*sin(u*5.3*pi +.34*sin(4*v))+.018*cos(u*10.6*pi)+.057*sin(u*2.1*pi+1.7*v))
        return (x+side*(.018+wav*(.71+.56*v)),Y0+y+w*u*.5+.036*sin(5*v)*v,
                z-h*(v-.092*abs(u)*v**5)-.049*cos(u*5.3*pi)*(1-v))
    cols,rows=52,72
    verts=[point(2*i/cols-1,j/rows) for j in range(rows+1) for i in range(cols+1)]
    faces=[]; mats=[]
    for j in range(rows):
        for i in range(cols):
            a=j*(cols+1)+i
            face=(a,a+cols+1,a+cols+2,a+1)
            faces.append(face if side>0 else face[::-1])
            edge=min(i,cols-1-i)
            u,v=abs(i+.5-cols*.5),abs(j+.5-rows*.324)*2.55
            d=hypot(u,v)
            
            # Woven borders and worn gilt thread.
            if edge in (1,4) or j in (2,5,65,68):m='bronze'
            elif edge in (2,3) and j%2 or j in (3,4,66,67) and i%2:m='gold'
            elif edge==0 or j in (0,71):m='wood'
            elif d<15.8:m='wine' if col=='red' else 'wood'
            elif j%9==2 and i%10==4:m='bronze'
            else:m=col
            mats.append(m)
    mesh(verts,faces,mats)
    # A band follows the actual piecewise-linear folds, including undercuts.
    # Arc and leaf coordinates are metric before projection to the cloth.
    def stitched(u,v):
        col_i=max(0,min(cols-1,floor((1+u)*cols*.5)))
        row_i=max(0,min(rows-1,floor(v*rows)))
        cu=(1+u)*cols*.5-col_i
        cv=v*rows-row_i
        k=col_i+(cols+1)*row_i
        p,q,r,t=verts[k],verts[k+1],verts[k+cols+1],verts[k+cols+2]
        return tuple((1-cv)*((1-cu)*p[i]+cu*q[i])+cv*((1-cu)*r[i]+cu*t[i])+(.018*side if i==0 else 0) for i in range(3))
    def stitch(fn,n,mat):
        points=[stitched(a*2/w,.317+b/h) for i in range(n+1) for a,b in (fn(tau*i/n,1),fn(tau*i/n,-1))]
        fs=[(k,k+2,k+3,k+1) for k in range(0,n*2,2)]
        mesh(points,[f[::side] for f in fs],mat)
    for rr,b,mat in [(.738,.018,'gold'),(.689,.009,'gold'),(.147,.025,'bronze'),(.092,.013,'gold')]:
        stitch(lambda a,c: ((rr+b*c)*cos(a),(rr+b*c)*sin(a)),86,mat)
    for j in range(8):
        a=j*pi/4
        def petal(t,c):
            rr=.391+(.269+.012*c)*cos(t)
            width=(.103+.013*c)*sin(t)*(1-.32*cos(t))
            return rr*cos(a)-width*sin(a),rr*sin(a)+width*cos(a)
        stitch(petal,36,'gold')
        a+=pi/8
        rr=.625
        stitch(lambda t,c:(rr*cos(a)+(.073+.0075*c)*cos(t),rr*sin(a)+(.073+.0075*c)*sin(t)),20,'bronze')
    for s in (-1,1):
        for i in range(6):
            def scroll(t,c):
                t=t*.981
                r=.008+.109*(t/tau)+.007*c
                return s*(.306+r*cos(t)),1.186+2.93*i/5+r*sin(t)
            stitch(scroll,24,'bronze')
    for i in range(cols+1):
        u=2*i/cols-1
        a,b,c=point(u,1.)
        beam((a,b,c),(a,b,c-.078-.013*sin(10*u)),.013,'bronze',4)

def banners():
    group('H06_CeremonialTextiles')
    for s in (-1,1):
        cloth(-82.89,s*5.95,13.6,2.34,9.91,'red' if s<0 else 'blue',1)
        cloth(-41.08,s*5.95,13.6,2.34,9.91,'green' if s<0 else 'wine',-1)
        for y in (4.7,7.24):
            for x in (-82.86,-41.11):
                block(x,s*y,7.52,.49,.51,15,'stone')
                for r,h in ((.385,.185),(.478,2.44),(.382,3.85),(.454,13.847)):
                    block(x,s*y,h,r*1.49,r*1.49,.134,'ashlar')

# These sections are already in the coordinate system of the new 120' by 40'
# space. The shell and its fitted panelling have a separate calibration.
DECK=.0246
TOP=DECK+.751
def candle(x,y,z,h,r):
    turn(x,y,z,[(r*.93,0),(r,h*.87),(r*.94,h),(r*.49,h-.008)],'candle',7)
    lean=.24*r*sin(x*387+y*33)
    rings=[(.29,.035,0),(.635,1.4,.28),(.369,2.08,.63),(.029,3.47,1)]
    vs=[(x+lean*shift+r*a*cos(i*tau/6),Y0+y+r*a*sin(i*tau/6),z+h+r*b) for a,b,shift in rings for i in range(6)]
    mesh(vs,[(i+j,i+(j+1)%6,i+6+(j+1)%6,i+6+j) for i in (0,6,12) for j in range(6)],'flame')

def vessels(x,y,z,mat='bronze'):
    turn(x,y,z,[(.076,0),(.094,.006),(.127,.018),(.128,.022),(.101,.017),(.084,.009)],mat,14)

def cup(x,y,z):
    turn(x,y,z,[(.044,0),(.046,.006),(.023,.013),(.011,.027),(.009,.071),(.018,.081),(.032,.089),(.046,.113),(.05,.175),(.052,.179),(.046,.179),(.038,.114),(.021,.096)],'gold',10)

def local_supper(x,y,z,kind):
    if kind==0:
        turn(x,y,z,[(.059,0),(.079,.017),(.074,.031),(.055,.036),(.028,.061),(.025,.107),(.036,.136),(.015,.165),(.015,.262),(.041,.288),(.059,.30),(.061,.308),(.039,.327)],'bronze',10)
        candle(x,y,z+.327,.161+.065*sin(y*9+x*21),.0245)
    elif kind==1:
        turn(x,y,z,[(.062,0),(.069,.016),(.067,.03),(.095,.12),(.081,.18),(.041,.209),(.042,.254),(.054,.275),(.047,.275),(.038,.26),(.035,.20)],'bronze',12)
        for j in range(7):
            def arc(i):return x+.048+.083*sin(i*pi/7),y,z+.17+.074*cos(i*pi/7)
            bar(arc(j),arc(j+1),.009,'bronze',5)
        turn(x,y,z,[(.082,.156),(.087,.164),(.085,.167)],'gold',12,False)
    elif kind==2:
        turn(x,y,z,[(.064,0),(.066,.01),(.109,.073),(.108,.082),(.098,.079),(.049,.013)],'bronze',12)
        for j in range(4):
            a=j*tau/4
            turn(x+.053*cos(a),y+.053*sin(a),z,[(.022,.052),(.034,.081),(.031,.099),(.016,.112)],'wine' if j<3 else 'oak',7)
    elif kind==3:
        # Small pewter serving pot and open spout.
        turn(x,y,z,[(.045,0),(.055,.02),(.072,.069),(.055,.117),(.041,.125),(.039,.167),(.046,.192),(.041,.192),(.033,.131)],'silver',11)
        bar((x+.063,y,z+.082),(x+.111,y,z+.174),.016,'silver')
        for j in range(6):
            def arc(i):return x-.048-.051*sin(i*pi/6),y,z+.108+.048*cos(i*pi/6)
            bar(arc(j),arc(j+1),.007,'silver',5)
    else:
        # Unbleached folded linen.
        prism(x,y,z,[(-.105,.002),(.101,.002),(.105,.013),(.04,.024),(-.041,.021),(-.105,.014)],.147,'cloth')
        block(x+.016,y,z+.023,.023,.202,.003,'bronze')

def plank(x,y,z,l,w,h,m):
    # Softened exposed arrises, flat bearing faces.
    k=.006; w*=.5
    prism(x,y,z,[(-w,-h),(w,-h),(w,-k),(w-k,0),(-w+k,0),(-w,-k)],l,m)

def tables():
    rng=Random(4267)
    for h,y in enumerate((-4.05,-1.68,1.68,4.05)):
        group('H%02d_Refectory_%d'%(7+h,h+1))
        x=-60.50
        # Ten seats on each side of each leaf. Seat plane .449, writing surface .751.
        for j in range(5):
            a=x+(j-2)*5.24
            for i in range(-2,3):
                plank(a,y+.174*i,TOP,5.234,.172,.073,rng.choice(('oak','oak','oak','walnut')))
            for s in (-1,1):
                block(a,y+s*.36,TOP-.124,5.224,.068,.107,'wood')
                off=s*(.664+rng.uniform(-.021,.021))
                plank(a,y+off,DECK+.449,5.219,.283,.057,'walnut')
                for u in (-1,1):
                    b=a+u*1.888
                    prism(b,y+off,DECK,[(-.121,0),(.121,0),(.117,.069),(.076,.235),(.081,.3),(.119,.392),(-.119,.392),(-.081,.3),(-.076,.235),(-.117,.069)],.083,'wood')
                    for d in (-1,1):
                        block(b+.063*d,y+off,DECK+.446,.016,.248,.008,'iron')
                    block(b,y+off,DECK+.366,.289,.207,.061,'oak')
                block(a,y+off,DECK+.179,4.134,.038,.054,'wood')
            for u in (-1,1):
                b=a+u*1.79
                prism(b,y,DECK,[(-.388,0),(.388,0),(.388,.1),(.225,.131),(.141,.308),(.186,.472),(.29,.571),(.389,.679),(-.389,.679),(-.29,.571),(-.186,.472),(-.141,.308),(-.225,.131),(-.388,.1)],.132,'wood')
                block(b,y,.144,.175,.744,.069,'oak')
            block(a,y,.305,3.95,.121,.123,'oak')
            for p in range(7):
                kind=rng.choice([1,1,2,2,3,4]) if p%3 else 0
                local_supper(a+(p-3)*.734+rng.uniform(-.105,.105),y+rng.uniform(-.014,.014),TOP,kind)
            # Historic nicks and clusters of cuts around the exposed seat and table edges.
            for q in range(21):
                xx=a+rng.uniform(-2.4,2.4)
                yy=y+rng.choice((-1,1))*rng.uniform(.373,.421)
                for t in range(rng.choice((1,2,3))):
                    block(xx+t*.006,yy,TOP+.0004,.0015,rng.uniform(.016,.049),.0009,'wood',rng.uniform(-.64,.52))
        for j in range(50):
            a=x+(j-24.5)*.524
            for s in (-1,1):
                b=a+rng.uniform(-.018,.018)
                vessels(b,y+s*rng.uniform(.254,.281),TOP,rng.choice(('gold','bronze','bronze')))
                cup(b-.187*s,y+s*rng.uniform(.146,.196),TOP)
                # Tapered silverware
                t=b+s*.163;v=y+s*.306
                block(t,v,TOP+.005,.012,.165,.007,'silver',rng.uniform(-.06,.06))
                block(t,v+.062*s,TOP+.007,.022,.065,.009,'silver',rng.uniform(-.06,.06))
                t=b-.158*s
                block(t,v+.018*s,TOP+.005,.012,.148,.007,'silver',rng.uniform(-.06,.06))
                block(t,v-.042*s,TOP+.008,.022,.039,.008,'silver')

def leaf(x,y,z,w,h,mat,depth=.024):
    # Recessed ogival panel.
    prism(x,y,z,[(-w,0),(w,0),(w,h*.67),(.89*w,h*.793),(.54*w,h*.902),(0,h),(-.54*w,h*.902),(-.89*w,h*.793),(-w,h*.67)],depth,mat)

def plume(x,y,z,dy,dz,w,m):
    # Raised central vane and chased border, on the front of the lectern.
    l=hypot(dy,dz); ny,nz=-dz/l,dy/l
    vv=[]
    for t,span in ((0,.212),(.33,.7),(.65,1.),(.87,.822),(.96,.524),(1,.036)):
        bow=.044*sin(t*pi)
        for offset,relief in ((-1,0),(-.9,.006),(0,.018),(.90,.006),(1,0),(0,-.012)):
            d=w*offset*span
            vv.append((x+bow+relief, Y0+y+t*dy+ny*d, z+t*dz+nz*d))
    faces=[(k+i,k+(i+1)%6,k+6+(i+1)%6,k+6+i) for k in range(0,30,6) for i in range(6)]
    # Local tangent cross long axis points along +X after reversing.
    mesh(vv,[p[::-1] for p in faces],m)

def chased_brass(x):
    # Hand-finished fluting, layered plumage and cast bird's head.
    for s in (-1,1):
        for row in range(3):
            for i in range(19):
                u=i/18
                angle=(u-.857)*pi*.435
                length=.788-row*.162+.047*sin(pi*u)
                cy=.074+.073*row; h=1.588-row*.018
                plume(x+.041*row-.004*i,cy*s,h,s*length*cos(angle),length*sin(angle),
                      .043-.007*row,'bronze' if i%5 or row!=1 else 'gold')
        for j in range(4):
            plume(x+.118+.007*j,s*.032,1.39,s*(.076+.038*j),-.599+.025*j,.026,'bronze')
        for j in range(9):
            a=j*pi/10
            y=s*(.12+.303*j/9)
            bar((x-.014,y,1.66),(x-.014,y+s*.034,1.669+.023*sin(a)),.013,'gold',5)
        candle(x-.013,.294*s,1.716,.247,.021)
    turn(x+.106,0,1.34,[(.031,0),(.088,.023),(.117,.081),(.124,.151),(.099,.224),(.082,.277),(.056,.307)],'bronze',14)
    turn(x+.169,0,1.55,[(.058,0),(.083,.041),(.09,.08),(.078,.114),(.04,.134)],'bronze',14)
    for side in (-1,1):
        bar((x+.201,.049*side,1.632),(x+.229,.063*side,1.632),.011,'dark',9)
        for i in range(4):
            plume(x+.214,.014*side,1.554-i*.032,side*.056,-.057,.028,'gold' if i==1 else 'bronze')
    prism(x+.239,0,1.601,[(-.014,.053),(.042,.029),(.071,.012),(.081,-.009),(.079,-.035),(.061,-.006),(-.018,.007)],.034,'gold',False)
    block(x-.083,0,1.676,.418,.747,.073,'bronze')
    for i in (-1,1):
        block(x-.074,i*.139,1.739,.329,.268,.049,'paper',.013*i)
        for j in range(16):
            block(x-.034+.009*j,i*.145,1.764,.0014,.171+.034*sin(j*17),.00045,'walnut')

def dais():
    group('H11_SteppedDais')
    for i in range(3):
        a=-74.33-i*.36
        block((a-80.27)/2,0,DECK+.082+i*.164,a+80.27,10.79-.16*i,.164,'floor' if i==2 else 'stone2')
        block(a,0,DECK+.139+i*.164,.059,10.794-.16*i,.047,'ashlar')
    x=-75.743
    # Sculpted brass lectern, with the open leaves under a canted bookrest.
    turn(x,0,.5166,[(.381,0),(.392,.047),(.354,.074),(.308,.095),(.293,.13),(.238,.149),(.175,.194),(.121,.207),(.098,.315),(.091,.757),(.185,.857),(.193,.936),(.164,1.038),(.102,1.102)],'bronze',18)
    for j in range(12):
        a=j*tau/12;u=cos(a);v=sin(a)
        bar((x+u*.116,v*.116,.766),(x+u*.103,v*.103,1.304),.016,'gold',5)
    chased_brass(x)
    group('H12_HighTable')
    block(-77.53,0,1.243,.966,9.79,.093,'oak')
    block(-77.12,0,.883,.124,9.56,.639,'wood')
    for z in (.601,1.117,1.168):
        block(-77.031,0,z,.092,9.58,.043,'walnut')
    for i in range(-14,15):
        y=i*.326
        leaf(-77.033,y,.649,.153,.448,'walnut')
        leaf(-77.006,y,.67,.119,.389,'wood')
        leaf(-76.985,y,.695,.097,.341,'walnut')
        for s in (-1,1):
            block(-76.97,y+.071*s,.823,.016,.013,.254,'bronze')
    for i in range(-5,6):
        y=i*.876
        block(-77.53,y,.88,.636,.113,.699,'wood')
        vessels(-77.74,y,1.29)
        cup(-77.611,y+.195,1.29)
        local_supper(-77.28,y,1.29,0 if not i%2 else 3)
        x=-78.513
        a=1.489 if i else 2.061
        for s in (-1,1):
            block(x+.204,y+.255*s,.842,.071,.067,.652,'wood')
            turn(x-.213,y+.253*s,.5166,[(.054,0),(.05,a*.842),(.082,a*.917),(.052,a*.94),(.067,a),(.035,a+.086),(.069,a+.144),(.008,a+.268)],'walnut',9)
            block(x,y+s*.251,1.168,.559,.057,.057,'oak')
        block(x,y,.935,.562,.561,.083,'wood')
        block(x+.019,y,.991,.49,.467,.031,'wine')
        for u,off,mat in [(.262,-.249,'wood'),(.235,-.212,'oak'),(.203,-.187,'walnut'),(.173,-.155,'wine')]:
            leaf(x+off,y,.933,u,a-.412+u*.719,mat,.047)
        for s in (-1,1):
            for k in range(3):
                leaf(x-.126,y+.092*s,.998+.352*k,.069,.312,'walnut',.019)
    group('H13_HourglassCounter')
    block(-80.037,0,2.09,.326,7.396,3.23,'wood')
    for z in (1.149,3.386,3.816):
        block(-79.81,0,z,.679,7.407,.167,'walnut')
        block(-79.442,0,z,.052,7.407,.019,'bronze')
    for j,m in enumerate(('wine','green','blue','bronze')):
        y=(j-1.5)*1.694
        x=-79.712
        for s in (-1,1):
            turn(x,y+.73*s,.5166,[(.174,0),(.155,.359),(.091,.469),(.088,2.82),(.131,2.938),(.123,3.19)],'walnut',8)
        turn(x,y,1.236,[(.341,0),(.378,.109),(.366,.528),(.114,.879),(.06,.992),(.058,1.144),(.37,1.678),(.371,1.958),(.357,2.073)],m,16)
        for z,r in [(1.38,.41),(2.28,.112),(3.183,.412)]:
            turn(x,y,z,[(r,-.026),(r,.026)],'gold',16)
        for k in range(12):
            a=tau*k/12
            xx=x+.39*cos(a)
            yy=y+.39*sin(a)
            bar((xx,yy,1.285),(xx,yy,3.317),.012,'bronze')
            bar((xx,yy,1.38),(x+.104*cos(a),y+.104*sin(a),2.28),.008,'gold',4)
            bar((xx,yy,3.18),(x+.104*cos(a),y+.104*sin(a),2.28),.008,'gold',4)

def canopy():
    group('H14_SuspendedCandles')
    rng=Random(7075)
    # Densest near the longitudinal spine. Stagger candle altitude and burn length.
    for j in range(34):
        for k in range(11):
            x=-77.31+.945*j+rng.uniform(-.364,.364)
            y=(k-5)*.825+rng.uniform(-.352,.352)
            h=rng.uniform(.113,.325)
            z=rng.triangular(3.31,8.66,5.24)+.16*(4.4-abs(y))
            candle(x,y,z,h,rng.uniform(.023,.034))

def build():
    flagstones()
    walls()
    timbers()
    brackets()
    banners()
    tables()
    dais()
    canopy()
    entrance()

def entrance():
    group('H15_OpenOakDoors')
    # The two leaves swing back towards the pilasters. Keep the axial passage clear.
    for s in (-1,1):
        for i in range(11):
            t=i/11
            j=(i+1)/11
            def head(q):
                return 3.52+sqrt(max(0,2.932**2-(2.932-2*q)**2))
            prism(-41.18,0,0,[(s*(2.04+1.93*t),.055),(s*(2.035+1.93*j),.055),
                             (s*(2.035+1.93*j),head(j)),(s*(2.04+1.93*t),head(t))],.198,'wood' if i%3==1 else 'oak')
        for z in (.46,1.48,3.032):
            block(-41.30,s*2.91,z,.077,1.835,.115,'iron')
            for j in range(6):
                y=s*(2.20+j*.28)
                bar((-41.33,y,z),(-41.37,y,z),.032,'bronze')
            for sign in (-1,1):
                for i in range(9):
                    def cp(k):
                        return (-41.34,s*(3.19+.34*sin(k*pi/6)),z+sign*(.26-.26*cos(k*pi/6)))
                    bar(cp(i),cp(i+1),.033,'iron')
            bar((-41.26,1.967*s,z-.216),(-41.26,1.967*s,z+.216),.115,'bronze',9)
        for j in range(12):
            for i in range(5):
                y=s*(2.23+.365*i)
                z=.25+.272*j
                if min(abs(z-k) for k in (.46,1.48,3.032))<.079: continue
                bar((-41.277,y,z),(-41.312,y,z),.027,'bronze')
        for j in range(12):
            def pt(k):return (-41.51,s*(3.461+.174*cos(k*pi/6)),1.125+.174*sin(k*pi/6))
            bar(pt(j),pt(j+1),.031,'bronze')
        bar((-41.29,s*3.461,1.30),(-41.58,s*3.461,1.30),.077,'iron')
        for j,(x,r,col) in enumerate(((-41.059,.115,'ashlar'),(-40.932,.16,'stone2'),(-41.071,.087,'trim'))):
            a=2.02+j*.217
            rise=2.78+j*.218
            R=(rise*rise+a*a)/(2*a)
            def arc(k):
                t=atan2(rise,R-a)*k/14
                return (x,s*(a+R*cos(t)-R),3.52+R*sin(t))
            for k in range(14):bar(arc(k),arc(k+1),r,col,8)
        for crest in (-1,1):
            turn(-41.38,s*(4.21+.125*crest),0,[(.13,.03),(.13,.53),(.089,.75),(.087,7.01),(.17,7.14),(.163,7.26)],'ashlar',8)
    # Screen, small gallery and blind lancets below the gable.
    group('H16_ScreenAndGallery')
    for z,w,b,h,col in [(7.24,1.04,8.78,.17,'wood'),(7.38,1.2,8.88,.122,'oak'),
                        (7.49,1.246,8.94,.074,'bronze'),(7.62,1.25,8.93,.19,'wood')]:
        block(-40.82-w/2,0,z,w,b,h,col)
    for k in range(-10,11):
        y=k*.422
        turn(-41.90,y,7.7,[(.062,0),(.078,.131),(.043,.241),(.047,.769),(.081,.88),(.067,.98)],'oak',6)
        if k%5==0:
            turn(-41.9,y,8.656,[(.131,0),(.116,.227),(.158,.338),(.017,.655)],'wood',6)
    block(-41.9,0,8.663,.266,8.604,.113,'oak')
    block(-41.9,0,8.577,.177,8.52,.061,'bronze')
    for s in (-1,1):
        block(-41.38,s*4.212,8.65,1.13,.205,.132,'wood')
        block(-41.38,s*4.212,8.18,1.11,.101,.90,'oak')
        for j in range(3):
            y=(2.44+.831*j)*s
            bar((-41.817,y,7.21),(-40.872,y,6.096),.128,'oak')
            bar((-41.81,y,7.21),(-40.872,y,7.21),.136,'wood')
            turn(-41.796,y,7.207,[(.021,-.376),(.107,-.205),(.085,-.13),(.139,.014)],'bronze',7)
    for i in range(-4,5):
        y=i*.913
        top=17.58-abs(i)*1.124
        for k,(r,c) in enumerate([(.449,'stone2'),(.401,'ashlar'),(.354,'wood'),(.261,'oak')]):
            prism(-40.88-.05*k,y,0,[(-r,7.82),(r,7.82),(r,top-.786),(r*.812,top-.461),(0,top-.065*k),(-r*.812,top-.461),(-r,top-.786)],.097,c)
        block(-41.096,y,(top+6.68)/2,.11,.058,top-9.25,'wood')
        prism(-41.133,y,top-.791,[(0,.32),(-.156,0),(0,-.32),(.156,0)],.047,'bronze')
    for i in range(-2,3):
        block(-41.095,i*.902,6.963,.237,.933-.014,.36,'ashlar')
        prism(-41.239,i*.902,6.964,[(0,.183),(-.252,0),(0,-.183),(.252,0)],.033,'bronze')
