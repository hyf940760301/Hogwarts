"""Two original walkable interiors adjoining the landing. Blender metres, finish Z=0.
U01–09 Potions, U10–19 the repository. The 2 m axial strip is free of props.
Architecture, circulation, apparatus and dressing are an interpretation for this study.
"""
from kit import *
from random import Random

R=Random(7711)
def b(x,y,z,w,d,h,m,a=0):
    box((x,y,z),(w,d,h),m,a)

def profile(x,y,z,sections,material,n=10,cap=True):
    vs=[(x+r*cos(tau*j/n),y+r*sin(tau*j/n),z+h) for r,h in sections for j in range(n)]
    fs=[(l+i,l+(i+1)%n,l+(i+1)%n+n,l+i+n) for l in range(0,len(vs)-n,n) for i in range(n)]
    if cap:fs.extend([list(reversed(range(n))),list(range(len(vs)-n,len(vs)))])
    mesh(vs,fs,material)

def arc(path,r,m,n=5):
    for a,c in zip(path,path[1:]):beam(a,c,r,m,n)

def slab(x,th,outline,m):
    # Profiles in YZ, extruded symmetrically about X.
    n=len(outline)
    if sum(outline[i-1][0]*v-outline[i-1][1]*u for i,(u,v) in enumerate(outline))<0:
        outline=outline[::-1]
    vs=[(x+d,y,z) for d in (-th/2,th/2) for y,z in outline]
    fs=[list(reversed(range(n))),list(range(n,2*n))]
    fs+=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh(vs,fs,m)

def disc(x,y,z,r,m,n=24):
    mesh([(x,y+r*cos(i*tau/n),z+r*sin(i*tau/n)) for i in range(n)],[tuple(range(n))],m)

def arch(x,y,spring,span,rise,w,dep,m,n=18):
    def pt(i,r):
        t=pi*i/n
        return y+(span+r)*cos(t),spring+(rise+r)*sin(t)
    for j in range(n):
        u=j+.015;v=j+.985
        slab(x,dep,[pt(u,0),pt(u,w),pt(v,w),pt(v,0)],m if j%5 else 'trim')
    for d in (-1,1):
        arc([(x+d*dep*.49,*pt(j,w*.16)) for j in range(n+1)],min(.046,w*.24),'ashlar',5)

def portal(s):
    x=7.135*s
    for d in (-1,1):
        b(x,d*4.65,5.4,.27,6.7,10.8,'stone')
        for j in range(8):
            b(x,d*1.478,.2+.4*j,.484,.355,.397,'ashlar' if j%2 else 'stone')
        for z,h,w in ((.15,.30,.687),(.385,.096,.619),(3.095,.21,.621)):
            b(x,d*1.532,z,w,.446,h,'trim')
    for j in range(20):
        l=pi*j/20;u=pi*(j+1)/20
        edge=[(1.3*cos(a),3.2+1.06*sin(a)) for a in (l,u)]
        slab(x,.27,[edge[0],edge[1],(edge[1][0],4.64),(edge[0][0],4.64)],'stone')
    b(x,0,7.72,.27,2.6,6.16,'stone')
    arch(x,0,3.2,1.30,1.06,.337,.505,'ashlar',20)
    for f in (-1,1):
        xx=x+.249*f
        for d in (-1,1):
            cyl((xx,d*1.419,1.707),.081,2.68,'stone',10)
        b(xx,0,4.741,.153,3.68,.167,'trim')
        for j in range(3):
            b(xx+.03*f,0,5.293,.142,.796-.21*j,.811-.21*j,['ashlar','bronze','walnut'][j])
            xx+=.014*f
        # Two emblems for orientation from the landing.
        if s>0:
            arc([(xx+.072*f,u,v+5.293) for u,v in [(-.066,.18),(-.066,.06),(-.184,-.137),(-.151,-.176),
                (.151,-.176),(.184,-.137),(.066,.06),(.066,.18)]],.018,'gold')
            b(xx+.072*f,0,5.486,.034,.22,.043,'gold')
        else:
            for j in (-1,0,1):b(xx+.072*f,j*.112,5.28,.035,.068,.34+.058*j,'gold')
    for z in (6.45,9.95):
        b(x,0,z,.48,15.96,.184,'ashlar')

def shell(s):
    # Full-height stair enclosure must survive upper-storey plan cuts.
    group('S13_EastWall' if s==1 else 'S14_WestWall')
    portal(s)
    group('U01_Dungeon' if s==1 else 'U10_Store')
    b(s*16,0,-.108,18,16,.163,'stone2')
    # A single dressed threshold is let into the first run of flagstones.
    b(s*7.162,0,-.016,.324,2.6,.032,'ashlar')
    for j in range(16):
        a=7.
        while a<24.998:
            c=min(a+R.uniform(1.06,1.64),25.)
            if 25-c<.48:c=25.
            mat=R.choice(['floor']*7+['tile'])
            edge=7.324 if a==7 and 6<=j<=9 else a
            if a==7 and j in (6,9):
                b(s*7.162,copysign(1.648,j-7.5),-.016,.324,.696,.032,mat)
            b(s*(edge+c)*.5,j-7.5,-.016,c-edge-.009,.989,.032,mat)
            a=c
    for d in (-1,1):
        b(s*16,d*7.881,3.182,18,.238,6.365,'stone2')
        for z,h in ((.164,.328),(2.845,.173),(5.59,.135)):
            b(s*16,d*7.734,z,17.72,.283,h,'ashlar')
        for y,w,m in ((1.14,.104,'stone2'),(1.066,.019,'bronze')):
            b(s*16.11,d*y,.001,17.52,w,.002,m)
    b(s*24.873,0,3.16,.254,15.95,6.32,'stone')
    b(s*16,0,6.256,18,16,.148,'stone2' if s>0 else 'walnut')
    group('U02_Crypt_ribs' if s==1 else 'U11_Storage_arcades')
    for j in range(5):
        x=s*(7.5+4.25*j)
        for d in (-1,1):
            y=d*4.77
            profile(x,y,0,[(.4,0),(.4,.22),(.326,.31),(.301,.36),(.24,.458),(.24,3.52),
                          (.305,3.63),(.315,3.731),(.388,3.762),(.388,3.9)],'stone',12)
            for k in range(4):
                cyl((x+.214*cos(k*pi/2),y+.214*sin(k*pi/2),2.025),.086,3.21,'ashlar',8)
            for z,r in ((.36,.37),(3.619,.38),(3.892,.405)):
                cyl((x,y,z),r,.091,'trim',12)
            b(x,d*7.627,2.2,.47,.38,4.4,'ashlar')
            arch(x,6.25*d,3.87,1.456,1.321,.239,.32,'stone',10)
        arch(x,0,3.783,4.69,2.16,.276,.465,'ashlar')
        if j<4:
            for side in (-1,1):
                # Quadripartite ridge lines meet above the central aisle.
                for end in (0,1):
                    arc([(x+s*(end*4.25+(2.125-end*4.25)*t),4.77*side*(1-t),
                          3.845+2.275*sin(t*pi/2)) for t in (i/12 for i in range(13))],.091,'stone',6)
                arc([(x+s*4.25*t,4.77*side,3.87+1.39*sin(pi*t)) for t in (i/12 for i in range(13))],.138,'ashlar',7)
            profile(x+s*2.125,0,5.882,[(.093,0),(.235,.137),(.261,.26)],'bronze',10)
    # True vaulted intrados spanning successive ribs.
    for y,r,z,rise in [(0,4.77,3.92,2.239),(-6.25,1.5,3.94,1.45),(6.25,1.5,3.94,1.45)]:
        for j in range(26):
            def pt(x,i):return (s*x,y+r*cos(i*pi/26),z+rise*sin(i*pi/26))
            mesh([pt(x,i) for x,i in [(7.27,j),(24.76,j),(24.76,j+1),(7.27,j+1)]],
                 [(0,1,2,3) if s>0 else (3,2,1,0)],'stone2' if s>0 else 'wood')
    for side in (-1,1):
        b(s*16,4.77*side,5.628,17.4,.17,.867,'stone2')
        for j in range(4):
            x=s*(9.627+4.25*j);y=7.731*side
            for dx in (-.341,.341):
                xx=x+dx
                outline=[(-.307,2.953),(.307,2.953),(.307,4.472),(.20,4.72),(0,4.94),(-.20,4.72),(-.307,4.472)]
                mesh([(xx+u,y,z) for u,z in outline],[tuple(range(7))],'stained' if s>0 else 'azure')
                arc([(xx+u,y-side*.033,z) for u,z in outline+[outline[0]]],.052,'ashlar',6)
                b(xx,y-side*.031,3.881,.025,.029,1.885,'lead')
                for h in [3.27,3.59,3.91,4.23,4.48]:
                    b(xx,y-side*.022,h,.609,.038,.025,'iron')
            b(x,y-side*.069,2.943,1.672,.246,.106,'trim')

def lights(s):
    group('U03_Pendant_lamps' if s==1 else 'U12_Swing_lanterns')
    for x in (10.2*s,16*s,21.8*s):
        beam((x,0,4.812),(x,0,6.207),.03,'iron')
        for k in range(3):
            a=k*tau/3
            beam((x,0,4.966),(x+.562*cos(a),.562*sin(a),4.065),.02,'bronze')
        profile(x,0,3.981,[(.596,0),(.596,.113),(.543,.113),(.543,0),(.596,0)],'iron',20,False)
        for j in range(8):
            a=tau*j/8;u=x+.574*cos(a);v=.574*sin(a)
            cyl((u,v,4.095),.081,.03,'bronze',8)
            cyl((u,v,4.214),.04,.231,'candle',8)
            cone((u,v,4.381),.041,.003,.12,'flame',7)
        profile(x,0,3.789,[(.04,0),(.251,.265),(.251,.506),(.146,.633)],'lit',10)
        for k in range(6):
            a=tau*k/6
            beam((x+.257*cos(a),.257*sin(a),4.05),(x+.257*cos(a),.257*sin(a),4.31),.019,'bronze')
        profile(x,0,4.284,[(.304,0),(.302,.038),(.078,.221),(.047,.58)],'patina',12)

def bottle(x,y,z,h=.26,r=.064,n=7,label=True):
    color=R.choice(['green','glass','wine','patina','blue','iron','amber'])
    profile(x,y,z,[(r,0),(r,h*.65),(.39*r,h*.759),(.39*r,h*.91),(.53*r,h*.924),(.52*r,h*.956)],color,n)
    cyl((x,y,z+.97*h),.315*r,h*.106,'oak',6)
    if label:
        profile(x,y,z,[(r+.002,h*.173),(r+.002,h*.497)],'paper',n,False)

def book(x,y,z,w,d,h,angle=0):
    b(x,y,z+h*.5,w*.95,d*.962,h*.806,'paper',angle)
    m=R.choice(['wine','green','blue','wood','red','walnut'])
    for dh in (.061,.939):b(x,y,z+h*dh,w,d,h*.122,m,angle)
    b(x-w*.48*cos(angle),y-w*.48*sin(angle),z+h*.5,w*.061,d,h,m,angle)

def folio(x,y,z):
    for side in (-1,1):
        b(x+side*.153,y,z+.009,.31,.383,.018,'wine')
        for k in range(3):
            mesh([(x+side*u,y+v,z+.03+.007*k+.038*sin(u*pi/.29)*(1-.18*k))
                  for j in range(9) for u in [j*.036] for v in (-.177,.177)],
                 [(j,j+2,j+3,j+1) for j in range(0,16,2)],'paper')
        for j in range(13):
            v=y-.138+j*.022
            t=R.randrange(4,7)
            mesh([(x+side*u,v+q,z+.047+.0244*sin(u*pi/.29))
                  for k in range(t) for u in [.038+k*.04] for q in (-.002,.002)],
                 [(i,i+2,i+3,i+1) for i in range(0,2*t-2,2)],'walnut')
    b(x+.034,y-.179,z+.058,.022,.147,.004,'red')

def pot(x,y,z,S=1):
    def shape(xr,zr):return (xr*S,zr*S)
    profile(x,y,z,[shape(*a) for a in ((.119,0),(.199,.049),(.257,.157),(.251,.241),(.212,.334),
          (.222,.373),(.242,.392),(.242,.41),(.198,.41),(.188,.341),(.221,.2),(.09,.028))],'iron',20)
    cyl((x,y,z+.336*S),.186*S,.016*S,'green',20)
    for j in range(12):
        a=j*tau/12
        beam((x+.246*S*cos(a),y+.246*S*sin(a),z+.233*S),(x+.259*S*cos(a),y+.259*S*sin(a),z+.233*S),.012*S,'bronze',6)
    for d in (-1,1):
        arc([(x+d*.243*S,y+S*.076*cos(j*tau/12),z+S*(.224+.076*sin(j*tau/12))) for j in range(13)],.013*S,'bronze')
    arc([(x+.234*S*cos(j*pi/18),y+.064*S*sin(j*pi/18),z+(.282+.278*sin(j*pi/18))*S) for j in range(19)],.011*S,'bronze')
    beam((x-.062*S,y,z+.272*S),(x-.151*S,y-.168*S,z+.613*S),.017*S,'oak')

def table(x,y,w,d):
    b(x,y,.865,w,d,.108,'oak')
    b(x,y,.746,w-.108,d-.19,.148,'walnut')
    for a in (-1,1):
        for b0 in (-1,1):
            profile(x+a*(w/2-.176),y+b0*(d/2-.16),0,
                    [(.096,0),(.083,.117),(.053,.172),(.051,.41),(.076,.503),(.063,.554),(.093,.712)],'wood',8)
        b(x+a*(w/2-.176),y,.209,.074,d-.287,.069,'walnut')
    b(x,y,.193,w-.338,.087,.083,'oak')

def apothecary():
    group('U04_Apothecary')
    for side in (-1,1):
        for x in (9.626,13.875,18.125,22.375):
            y=7.37*side
            b(x,y,.416,3.54,.627,.832,'wood')
            b(x,y+side*.267,1.76,3.526,.059,1.895,'walnut')
            for k in range(5):
                b(x+(k-2)*.844,y,1.804,.061,.57,1.788,'oak')
            for j in range(6):
                xx=x+(j-2.5)*.553
                b(xx,y-side*.344,.404,.504,.079,.646,'oak')
                beam((xx,y-side*.38,.58),(xx,y-side*.442,.58),.033,'bronze',6)
            for k in range(4):
                z=.873+.598*k
                b(x,y,z,3.524,.688,.069,'oak')
                if k==3:continue
                for j in range(4):
                    xx=x+(j-1.5)*.844
                    for l in (-1,0,1):
                        h=R.uniform(.178,.469)
                        bottle(xx+l*.219,y+R.uniform(-.085,.085),z+.0345,h,min(h*.335,.096),6,(k+j+l)%2==0)
    group('U05_Workbenches')
    # Seated student stations. Tops .835, seats .535, mixing point .395 from the front.
    for i,x in enumerate((10.69,14.8,18.91,22.4)):
        for d in (-1,1):
            if i==3 and d<0:continue
            y=d*1.715
            start=len(parts['U05_Workbenches'][0])
            table(x,y,2.08,.98)
            v=parts['U05_Workbenches'][0]
            v[start:]=[(u,j,h*.835/.919) for u,j,h in v[start:]]
            for k in (-1,1):
                xx=x+.426*k
                yy=y+d*(.812+.038*sin(x*k))
                profile(xx,yy,0,[(.176,.476),(.192,.485),(.192,.524),(.179,.535)],'oak',18)
                for j in range(3):
                    a=j*tau/3
                    beam((xx+.18*cos(a),yy+.18*sin(a),0),(xx+.126*cos(a),yy+.126*sin(a),.498),.027,'wood')
                profile(xx,yy,0,[(.174,.167),(.174,.191),(.152,.191),(.152,.167),(.174,.167)],'bronze',14,False)
            for u in [-.855,.855]:
                for j in range(2+(i%2)):
                    bottle(x+u,y+d*(.028+j*.134),.835,R.uniform(.116,.24),R.uniform(.034,.053))
            yy=y+.095*d
            profile(x,yy,.835,[(.199,0),(.208,.013),(.154,.039),(.141,.064)],'bronze',14)
            cyl((x,yy,.918),.134,.038,'amber',16)
            pot(x,yy,.937,.78)
            folio(x-.515,y+d*.088,.838)
            for j in range(1+(i+int(d>0))%3):book(x+.53,y+d*.076,.835+.041*j,.279,.335,.041,R.uniform(-.21,.21))
            for j in range(2):
                xx=x+R.uniform(-.19,.19)+.45*j;cy=y-d*.357
                h=R.uniform(.112,.208)
                cyl((xx,cy,.835+h/2),.015,h,'candle',9)
                cone((xx,cy,.835+h+.027),.014,0,.054,'flame',7)

def lesson():
    group('U06_Blackboard')
    b(24.656,0,2.248,.147,5.814,2.849,'dark')
    for d in (-1,1):
        b(24.56,2.88*d,2.25,.151,.118,2.96,'oak')
        b(24.56,0,2.25+1.417*d,.151,5.83,.123,'oak')
    b(24.49,0,.859,.325,5.629,.061,'wood')
    for k in range(7):
        b(24.42,R.uniform(-2.5,2.5),.906,.032,.156,.032,'qchalk',R.uniform(-.46,.46))
    def stroke(pts,w=.007,m='qchalk',x=24.578):
        for (u,v),(a,d) in zip(pts,pts[1:]):
            length=hypot(a-u,d-v)
            if length<.00001:continue
            du=(v-d)*w/length;dv=(a-u)*w/length
            mesh([(x,-y-t*du,z+t*dv) for y,z,t in ((u,v,-1),(u,v,1),(a,d,1),(a,d,-1))],[(3,2,1,0)],m)
    # Hand-drawn single-line capitals. Digits encode local points on a 3 × 5 drafting grid.
    atlas={'A':'0db2 68','B':'0cbe850 68','C':'ec02','D':'0cba52 20','E':'ec02 67','F':'0ce 68',
           'G':'ec0287','H':'0c 2e 68','I':'ce d1 02','J':'ce d402','K':'0c 6e 62','L':'c02',
           'M':'0c7e2','N':'0c2e','O':'0ce20','P':'0ce86','Q':'0ce20 42','R':'0ce86 62',
           'S':'ec6820','T':'ce d1','U':'c02e','V':'c1e','W':'c042e','X':'c2 e0','Y':'c7e 71',
           'Z':'ce02','1':'9d1 02','2':'ce8602','3':'ce20 78','4':'c68 e2','5':'ec6820','6':'ec0286','7':'ce0'}
    atlas.update({'A':'06d82 68','B':'0cdba76 67510','D':'0cdb510','J':'ce e10','W':'c072e'})
    def text(word,y,z,size):
        for i,ch in enumerate(word):
            for path in atlas.get(ch,'').split():
                pts=[]
                for v in path:
                    q=int(v,16);u=q%3;h=q//3
                    pts.append((y+size*(i*3.38+u+.117*h),z+size*h+R.uniform(-.004,.004)))
                stroke(pts,.095*size)
    text('MIST DEW   /   PRACTICE',-2.392,3.092,.066)
    stroke([(-2.585,2.987),(-.07,2.964),(2.56,2.993)],.008)
    for k,(word,n) in enumerate([('MOON DEW',1),('STAR SAND',2),('STIR',3),('DECANT',4)]):
        text(str(n)+'  '+word,-2.531,2.581-k*.367,.042)
    text('READ  FOLIO',.71,1.186,.037)
    for i in range(3):
        y=.062+.821*i
        stroke([(y+u,2.53+v) for u,v in [(-.133,0),(.133,0),(.133,-.086),(.092,-.086),(.092,-.41),
              (.262,-.71),(.262,-.805),(-.262,-.805),(-.262,-.71),(-.092,-.41),(-.092,-.086),(-.133,-.086),(-.133,0)]])
        for j in range(3+i*2):
            w=.223-.017*j
            stroke([(y-w,1.79+j*.042),(y+w,1.79+j*.042)],.004)
    for k in range(3):
        r=.263-.052*k
        stroke([(2.33+r*cos(j*tau/32),2.249+r*sin(j*tau/32)) for j in range(33)],.005)
    stroke([(2.33,2.442),(2.471,2.143),(2.19,2.143),(2.33,2.442)])
    board=parts['U06_Blackboard'][0]
    board[:]=[(x,y*.74,.82+(z-.82)*.65) for x,y,z in board]
    group('U07_Distillery')
    # Soapstone trough on a freestanding base. Drain, taps and shutoff wheels.
    for x in (21.21,23.38):
        b(x,-5.771,.36,.206,1.03,.72,'stone')
        b(x,-5.771,.104,.308,1.172,.208,'trim')
    b(22.30,-5.77,.69,2.879,1.213,.145,'stone2')
    for d in (-1,1):
        b(22.3+d*1.369,-5.77,.856,.137,1.212,.311,'ashlar')
        b(22.30,-5.77+d*.548,.856,2.632,.114,.311,'ashlar')
    b(22.30,-5.77,.803,2.604,.977,.031,'glass')
    cyl((22.3,-5.77,.831),.127,.022,'iron',12)
    for x in (21.57,23.03):
        arc([(x,-6.247,0),(x,-6.247,1.34),(x,-6.19,1.418),(x,-5.939,1.418),(x,-5.889,1.361),(x,-5.889,1.272)],.037,'bronze',10)
        for z in (.952,1.082,1.279):cyl((x,-6.247,z),.056,.056,'patina',10)
        beam((x,-6.247,1.168),(x,-6.118,1.168),.023,'bronze')
        arc([(x+.088*cos(tau*j/12),-6.106,1.168+.088*sin(tau*j/12)) for j in range(13)],.013,'iron')
        beam((x,-6.106,1.08),(x,-6.106,1.256),.012,'iron')
    for side in (-1,1):
        y=side*5.865
        for j in range(2):
            x=10.81+6.92*j
            table(x,y,3.324,1.04)
            for k in range(6):
                bottle(x+(k-2.5)*.406,y+.227*side,.919,.487,.143,8)
            for k in (-1,0,1):
                xx=x+k*1.07
                profile(xx,y-.179*side,.919,[(.131,0),(.177,.044),(.181,.208),(.062,.293),(.054,.611),(.042,.667)],'patina',10)
                arc([(xx,y-.179*side,1.56),(xx,y-.179*side,1.76),(xx+.094,y-.179*side,1.819),
                     (xx+.318,y-.179*side,1.619),(xx+.318,y-.179*side,1.32)],.022,'bronze')
                bottle(xx+.318,y-.179*side,.919,.328,.102,8)
    group('U08_Stillroom')
    for side in (-1,1):
        x=24.21
        for j in range(2):
            y=side*(4.129+j*1.99)
            for k in range(4):
                b(x-.187,y+(k-1.5)*.354,1.076,.179,.311,2.152,'walnut')
                for h in (.267,1.85):b(x-.283,y+(k-1.5)*.354,h,.032,.244,.138,'bronze')
            for z in (.229,2.134):b(x,y,z,.798,1.817,.131,'oak')
            b(x+.214,y,1.11,.551,1.81,2.17,'wood')
            for i in (-1,0,1):
                profile(x,y+i*.49,2.207,[(.181,0),(.194,.12),(.22,.447),(.194,.65),(.148,.736)],'bronze',12)
                cyl((x,y+i*.49,2.948),.177,.049,'iron',10)
                cyl((x,y+i*.49,2.99),.065,.078,'gold',8)
    group('U09_Dried_herbs')
    for d in (-1,1):
        beam((8.14,d*6.69,3.18),(23.891,d*6.69,3.18),.026,'iron')
        for x in (8.14,12.26,16.375,20.36,23.891):
            beam((x,d*6.69,3.18),(x,d*6.69,5.388),.012,'bronze')
        for k in range(20):
            x=R.uniform(8.47,23.66);y=d*6.69
            beam((x,y,3.17),(x,y,2.967),.009,'oak')
            for j in range(11):
                a=j*tau/11
                w=R.uniform(.065,.17);z=R.uniform(2.53,2.84)
                u=w*cos(a);v=w*sin(a)
                mesh([(x,y,3.03),(x+u-.047*sin(a),y+v+.047*cos(a),z+.151),
                    (x+1.24*u,y+1.24*v,z),(x+u+.047*sin(a),y+v-.047*cos(a),z+.151),
                    (x+u*.56,y+v*.56,z+.169)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],R.choice(['green','turf','pine2','oak']))

def chest(x,y,z,w,d,h,col='walnut',fine=True):
    b(x,y,z+.5*h,w,d,h,col)
    b(x,y,z+.853*h,w+.026,d+.022,h*.202,'oak')
    for sign in (-1,1):
        b(x+.339*w*sign,y,z+h*.5,w*.086,d+.031,h+.023,'iron')
        b(x,y+sign*(d*.5+.016),z+h*.69,.124,.026,.147,'bronze')
        if fine:
            xx=x+sign*(w*.5+.016)
            b(xx,y,z+h*.636,.043,.236,.098,'bronze')
            arc([(xx,y+.112*cos(j*pi/5),z+h*.599-.094*sin(j*pi/5)) for j in range(6)],.014,'iron')

def stacks():
    group('U13_Stacked_folios')
    for d in (-1,1):
        for j in range(4):
            x=-9.624-4.25*j;y=d*7.393
            h=R.uniform(2.4,3.021)
            b(x,y+d*.304,h*.5,3.36,.055,h,'wood')
            for i in range(3):
                b(x+(i-1)*1.618,y,h*.5,.113,.623,h,'walnut')
            for k in range(6):
                z=.053+k*h*.19
                b(x,y,z,3.442,.664,.087,'oak')
                if k==5:continue
                for m in (-1,1):
                    xx=x+m*.807
                    if (j+k+m)%4==0:
                        chest(xx,y,z+.053,1.317,.529,.346,'walnut',False)
                    else:
                        for t in range(9):
                            height=R.uniform(.236,h*.19-.097)
                            wx=xx+(t-4)*.157
                            b(wx,y,z+.043+height*.5,.149,.423,height,R.choice(['red','wine','wood','green','walnut','blue']))
                            if t%2==0:
                                b(wx,y-d*.214,z+.109,.135,.017,.018,'bronze')
    group('U14_Lost_luggage')
    for x in (-10.42,-15.95,-20.865):
        for d in (-1,1):
            for k in range(2):
                yy=d*(2.377+3.28*k)
                for j in (-1,1):
                    xx=x+.633*j
                    z=0
                    for level in range(R.randint(2,5)):
                        h=R.uniform(.427,.691)
                        chest(xx,yy,z,1.198-level*.086,1.29-level*.088,h,R.choice(['wood','walnut','wine','green']),level<2)
                        z+=h+.023
                        xx+=R.uniform(-.047,.044)
                    for f in range(R.randint(2,5)):
                        book(xx,yy,z,.453,.589,.079,R.uniform(-.41,.41));z+=.079
            # Layered high backs, leaving open passages between irregular islands.
            yy=d*2.884
            b(x,yy,2.1,2.605,.612,4.20,'wood')
            for a in range(6):
                xx=x+(a-2.5)*.409
                b(xx,yy-d*.327,2.91,.38,.053,2.363,'oak' if a%2 else 'walnut')
                b(xx,yy-d*.369,2.917,.295,.051,1.951,'wood')
                for z in [2.35,3.55]:
                    b(xx,yy-d*.402,z,.136,.037,.128,'bronze')
            b(x,yy,4.217,2.722,.742,.164,'oak')
            b(x,yy,4.33,2.852,.783,.088,'walnut')
            for a in range(3):
                chest(x+(a-1)*.869,yy,4.395,.817,.59,R.uniform(.31,.64),'wood',False)
    group('U15_Collectables')
    for d in (-1,1):
        for j in range(3):
            x=-10.37-j*5.164
            y=d*1.524
            for f in range(5):
                xx=x+(f-2)*.549
                z=0
                for k in range(18 if j==1 and f==2 and d==1 else R.randint(5,13)):
                    book(xx+R.uniform(-.024,.024),y,z,.407,.384,.085,R.uniform(-.39,.39))
                    z+=.085
                profile(xx,y,z,[(.069,0),(.115,.023),(.043,.097),(.037,.173),(.136,.252),
                        (.149,.371),(.116,.442),(.105,.452),(.127,.336),(.057,.241)],R.choice(['bronze','patina','silver']),8)

def wardrobe():
    group('U16_Vanishing_cabinet')
    y=-2.46
    # A narrow folded polygonal crown, split carved doors and recessed bronze lock.
    for z,w,h,m in ((.113,2.012,.226,'walnut'),(.257,1.96,.082,'bronze'),(.372,1.883,.158,'oak'),
                    (3.149,1.935,.105,'walnut'),(3.244,1.998,.092,'bronze')):
        b(-24.094,y,z,1.129,w,h,m)
    b(-24.104,y,1.752,1.034,1.767,2.822,'wood')
    slab(-24.09,1.078,[(y-1,3.287),(y,4.412),(y+1,3.287)],'walnut')
    for k in range(3):
        w=1.061-.174*k
        for d in (-1,1):
            beam((-23.501,y+d*w,3.286),(-23.501,y,3.292+1.172*w),.062 if k==0 else .023,
                 'oak' if k!=1 else 'bronze',6)
    for d in (-1,1):
        yy=y+d*.396
        b(-23.544,yy,1.762,.084,.771,2.664,'walnut')
        for j in range(2):
            cy=yy+(j-.5)*.322
            slab(-23.488,.042,[(cy-.138,.585),(cy+.138,.585),(cy+.138,2.61),(cy,2.92),(cy-.138,2.61)],'wood')
            arc([(-23.452,cy+u,z) for u,z in [(-.135,.61),(-.135,2.61),(0,2.93),(.135,2.61),(.135,.61)]],.019,'oak')
        for z in (.59,1.09,2.539,3.011):
            b(-23.411,yy,z,.041,.731,.049,'bronze')
            for j in (-1,0,1):beam((-23.394,yy+.24*j,z),(-23.362,yy+.24*j,z),.021,'gold',6)
        for k in range(3):
            cyl((-23.508,y+d*(.776+k*.066),1.698),.052,2.89,'walnut',8)
            for z in (.474,2.915,3.073):cyl((-23.508,y+d*(.776+k*.066),z),.065,.083,'bronze',8)
        for j in range(7):
            arc([(-23.383,y+d*u,z-.052*j) for u,z in [(.05,1.77),(.164,1.837),(.348,2.033),(.589-.018*j,2.09-.019*j)]],.014,'bronze',5)
    for z,r in ((1.572,.158),(3.594,.23)):
        disc(-23.392,y,z,r,'patina')
        for j in (0,1):
            a=r-j*.04
            arc([(-23.372,y+a*cos(i*tau/24),z+a*sin(i*tau/24)) for i in range(25)],.016,'bronze')
        b(-23.345,y,z,.031,.033,.123,'dark')
    group('U17_Forgotten_clocks')
    for x0,y0 in [(-10.2,-4.18),(-21.94,4.19),(-16.44,4.079)]:
        b(x0,y0,1.205,.445,.802,2.41,'walnut')
        for z in (.08,.39,1.958,2.59):b(x0,y0,z,.602,.96,.145,'oak')
        b(x0+.23,y0,1.178,.06,.624,1.348,'dark')
        b(x0+.28,y0,1.293,.034,.027,1.024,'bronze')
        disc(x0+.31,y0,.782,.173,'gold')
        disc(x0+.31,y0,2.284,.354,'paper')
        for j in range(12):
            a=j*pi/6
            beam((x0+.32,y0+.318*cos(a),2.284+.318*sin(a)),(x0+.32,y0+.267*cos(a),2.284+.267*sin(a)),.012,'wood',5)
        arc([(x0+.341,y0-.151,2.45),(x0+.341,y0,2.284),(x0+.341,y0+.264,2.312)],.017,'iron')
        for z in (2.302,):
            arc([(x0+.278,y0+.415*cos(j*pi/20),z+.501*sin(j*pi/20)) for j in range(21)],.058,'bronze',6)
    group('U18_Salvage')
    for j in (-1,1):
        for i in range(3):
            x=-10.42-i*5.19
            y=j*5.61
            for k in range(3):
                xx=x+1.447
                z=.517*k
                profile(xx,y,z,[(.327,0),(.388,.12),(.388,.382),(.364,.515)],'patina' if k==2 else 'oak',12)
                for h in (.096,.437):cyl((xx,y,z+h),.397,.044,'iron',12)
            for k in range(3):
                x1=x+.402*k
                y1=y-j*.982
                z=R.uniform(.973,1.87)
                profile(x1,y1,0,[(.25,0),(.251,.115),(.081,.176),(.059,z-.324),(.151,z-.089),(.206,z)],'bronze',10)
                cyl((x1,y1,z+.112),.076,.224,'candle',8)
    group('U19_Rose_and_Mirror')
    disc(-24.683,0,2.628,1.227,'glass',36)
    for r,m in ((1.224,'bronze'),(1.156,'oak'),(.332,'gold')):
        arc([(-24.613,r*cos(j*tau/36),2.628+r*sin(j*tau/36)) for j in range(37)],.045,m,6)
    for k in range(12):
        a=tau*k/12
        pts=[]
        for j in range(19):
            t=tau*j/18
            r=.742+.397*cos(t);q=.174*sin(t)
            pts.append((-24.592,r*cos(a)-q*sin(a),2.628+r*sin(a)+q*cos(a)))
        arc(pts,.024,'bronze',5)
    for y in (2.74,4.33,5.906):
        x=-24.171
        for level in range(R.randint(4,6)):
            chest(x,y,.664*level,.928,1.413,.641,'walnut',level<3)

def build():
    R.seed(7711)
    shell(1);lights(1);apothecary();lesson()
    shell(-1);lights(-1);stacks();wardrobe()
