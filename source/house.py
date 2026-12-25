"""Residence study. Right-handed, finished floor +5.400 m, door axis X=0.
All furniture and ornament are independently constructed in this local layout.
R03 and R18 contain overhead elements that can be hidden for plan review.
"""
from kit import *
from random import Random
_rng=Random(264)
Z=5.4

def place(x=0,y=0,heading=0):
    global X,Y,A,U,V
    X,Y,A=x,y,heading
    U,V=cos(A),sin(A)
def p(x,y,z): return (X+x*U-y*V,Y+x*V+y*U,z+Z)
def b(x,y,z,w,d,h,m,a=0): box(p(x,y,z),(w,d,h),m,a+A)
def rod(a,q,r,m,n=6):beam(p(*a),p(*q),r,m,n)
def disc(x,y,z,r,h,m,n=12):cyl(p(x,y,z),r,h,m,n)
def lathe(x,y,z,profile,mat,n=8,ring=False):
    v=[p(x+r*cos(t*tau/n),y+r*sin(t*tau/n),z+h) for r,h in profile for t in range(n)]
    f=[(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j) for i in range(0,len(v)-n,n) for j in range(n)]
    if ring:
        t=len(v)-n
        f.extend((t+j,t+(j+1)%n,(j+1)%n,j) for j in range(n))
        mesh(v,f,mat)
    else: mesh(v,[tuple(reversed(range(n))),*f,tuple(range(len(v)-n,len(v)))],mat)
def point(x,y,z,r,h,m,n=8):cone(p(x,y,z+h/2),r,.001,h,m,n)
def face(pts,mat):
    mesh([p(*v) for v in pts],[tuple(range(len(pts)))],mat)
def grid(rows,mat,flip=False):
    n=len(rows[0])
    f=[(i,i+1,i+1+n,i+n)[::-1 if flip else 1] for j in range(len(rows)-1) for i in range(j*n,(j+1)*n-1)]
    mesh([p(*a) for row in rows for a in row],f,mat)
def cushion(x,y,z,w,d,h,m,t=.16,lean=0):
    # Concentric rounded rectangle sections. Chamfered seams hold the silhouette.
    rings=[]
    for ht,scale in [(-.5,.81),(-.32,.969),(0,1),(.33,.966),(.5,.816)]:
        row=[]
        for u in range(16):
            a=tau*u/16
            def curved(v):return copysign(abs(v)**t,v)
            row.append((x+w*.5*scale*curved(cos(a)),y+d*.5*scale*curved(sin(a))+lean*ht,z+ht*h))
        rings.append(row+[row[0]])
    grid(rings,m)
    face(rings[-1][:-1],m);face(rings[0][-2::-1],m)

def candle(x,y,z,h=.21,r=.023):
    disc(x,y,z+h/2,r,h,'candle',7)
    lathe(x,y,z+h,[(r*.36,-.003),(r*.83,.024),(.001,.077)],'flame',6)

def arch(x,y,z,r,h,rib,col,parts=12):
    def pt(j):
        u=j/parts
        return (x-r*cos(pi*u),y,z+h*sin(pi*u)**.88*(1-.174*abs(cos(pi*u))))
    for i in range(parts):rod(pt(i),pt(i+1),rib,col)

def construction():
    place()
    group('R01_OakFloor')
    for lo,hi,width,n in ((8,22,14,72),(22,31.94,9.4,51)):
        b(0,(lo+hi)/2,-.118,width,hi-lo,.205,'wood')
        # Cut the boards to the sill edges. The room-side and dorm-side
        # rebates respect their different board widths at the shared door.
        half=width*(7 if lo==8 else 7.5)/n
        start=.326 if lo==8 else .182
        b(0,lo+start/2,-.017,2*half,start,.034,'oak')
        if hi==22:b(0,hi-.091,-.017,2*half,.182,.034,'walnut')
        for j in range(n):
            x=-width/2+width*(j+.5)/n
            y=lo
            while y<hi-.01:
                end=min(hi,y+_rng.uniform(2.6,5.7))
                if end>hi-.5:end=hi
                left=lo+start if abs(x)<half and y==lo else y
                right=hi-.182 if abs(x)<half and end==hi==22 else end
                b(x,(left+right)/2,-.017,width/n-.003,right-left-.004,.034,_rng.choice(('oak','walnut','walnut','walnut')))
                y=end
    group('R02_WallsAndOpenings')
    # South entrance is flush with the stair landing. Shared partition at Y=22.
    for y in (8.14,22):
        wall_h=5.40 if y<10 else 5.20
        for s in (-1,1):
            b(s*4.15,y,wall_h/2,5.7,.28,wall_h,'stone')
            for i in range(9):
                b(s*1.428,y,.178+i*.351,.249,.476,.344,'ashlar' if i%3 else 'stone')
            for j in range(2):
                b(s*(1.633+j*.102),y,1.61,.102,.447+j*.021,3.22,'stone2' if j else 'trim')
        b(0,y,(wall_h+3.156)/2,2.6,.28,wall_h-3.156,'stone')
        for s in (-1,1):
            for j in range(4):
                b(0,y+s*.206,3.216+j*.091,3.52+j*.128,.156,.086,'ashlar' if j%2 else 'stone2')
            b(0,y+s*.212,3.742,.43,.137,.43,'bronze')
            arch(0,y+s*.211,3.568,1.731,1.286,.082,'trim')
            for k in range(-4,5):
                h=.91-.176*abs(k)
                b(k*.293,y+s*.176,3.614+h/2,.067,.09,h,'stone2')
    for x in (-7.14,7.14):b(x,15,2.60,.28,14,5.2,'stone')
    for x in (-4.84,4.84):b(x,27.04,2.125,.28,9.8,4.25,'stone')
    b(0,32.08,2.125,9.94,.28,4.25,'stone')
    # Wainscot, upper rails and carved skirting boards.
    for x,y,a,width in [
         (7,15,-pi/2,13.8),(-7,15,pi/2,13.8),(4.70,27.04,-pi/2,9.8),(-4.70,27.04,pi/2,9.8),(0,31.94,0,9.35),
         *((s*4.372,yy,aa,5.15) for s in (-1,1) for yy,aa in ((8.28,pi),(21.86,0))),
         *((s*3.285,22.14,pi,2.81) for s in (-1,1))]:
        place(x,y,a)
        # Return each moulding into the corresponding side course. The
        # split horizontal pieces retain their jamb-side datum.
        def course(depth,z,h,mat,cy=None):
            u=0
            length=width
            if abs(sin(a))<.001:
                clear=(4.70 if y>22 else 7.)-depth
                if x==0:length=min(width,2*clear)
                else:
                    cut=max(0,abs(x)+width/2-clear)
                    length-=cut
                    u=-copysign(cut/2,x*cos(a))
            b(u,-depth/2 if cy is None else cy,z,length,depth,h,mat)
        course(.059,.674,1.331,'wood',-.028)
        for z,d,h,m in ((.09,.159,.18,'walnut'),(.231,.141,.068,'oak'),(1.266,.151,.069,'walnut'),(1.34,.17,.083,'oak'),
                        (4.672,.307,.144,'stone2'),(4.8,.412,.13,'ashlar')):
            course(d,z-(.94 if z>4 and y>22 else 0),h,m)
        if abs(sin(a))<.001:
            width=min(width,2*((4.70 if y>22 else 7.)-abs(x)-.144))
        n=round(width/.644)
        for i in range(n):
            u=width*((i+.5)/n-.5)
            b(u,-.073,.742,width/n-.038,.057,.92,'walnut')
            b(u,-.105,.741,width/n-.122,.033,.83,'wood')
            b(u,-.123,.718,width/n-.184,.019,.726,'walnut')
    place()
    group('R03_BeamCeilings')
    for y,L in ((15,14),):
        b(0,y+.14,5.28,14.38,L-.28,.165,'walnut')
        for i in range(-12,13):
            b(.56*i,y,5.112,.092,L,.165,'oak')
        for j in range(6):
            v=y+L*(j-2.5)/6
            b(0,v,4.931,14,.247,.32,'wood')
            for s in (-1,1):
                rod((s*6.96,v,3.89),(s*5.957,v,4.868),.116,'walnut',8)
                b(s*6.87,v,4.273,.235,.272,1.09,'oak')
                b(s*6.861,v,3.706,.302,.298,.157,'walnut')
            for x in (-3.41,0,3.8):b(x,v,4.728,.38,.407,.129,'oak')
        for x in (-3.41,0,3.8):b(x,y,4.598,.198,L,.219,'wood')

    # Bedroom beams and hand-cut braces. Finished underside is at 4.25 m.
    b(0,27.04,4.332,9.75,9.86,.165,'walnut')
    for i in range(-9,10):
        b(i*.481,27.04,4.174,.091,9.84,.165,'oak')
    for y in (22.39,23.92,25.23,27.04,28.85,30.18,31.71):
        b(0,y,4.015,9.40,.187,.216,'wood')
        b(0,y,3.911,9.40,.205,.056,'walnut')
        for s in (-1,1):
            b(s*4.54,y,3.52,.179,.194,.753,'walnut')
            rod((s*4.57,y,3.186),(s*3.91,y,3.934),.069,'oak',7)
            b(s*4.487,y,3.117,.253,.22,.096,'oak')
    for x in (-2.22,0,2.22):
        b(x,27.04,3.829,.187,9.806,.17,'wood')

def window(x,y,a,w):
    place(x,y,a)
    b(0,-.101,2.932,w,.166,2.995,'dark')
    panels=2 if w<1.3 else 3 if w<3.6 else 4
    step=(w-.28)/panels
    for j in range(panels):
        q=step*(j-(panels-1)/2)
        b(q,-.195,2.65,step-.077,.047,2.17,'stained')
        # Leaded lancets with cusps, coloured lozenges and cut upper panes.
        for i in range(2):
            dx=step*(i-.5)*.5
            b(q+dx,-.222,2.625,.035,.026,2.089,'lead')
        for k in range(7):
            b(q,-.243,1.835+k*.293,step-.08,.026,.022,'lead')
        for k in (0,1,2,3):
            z=1.92+.464*k
            face([(q-.104,-.262,z),(q,-.262,z-.158),(q+.104,-.262,z),(q,-.262,z+.158)],('azure','amber','ruby')[(k+j)%3])
        r=step*.5-.051
        for i in range(10):
            def pt(k):
                t=k*pi/10
                return (q-r*cos(t),-.206,3.718+.63*sin(t)**.88*(1-.174*abs(cos(t))))
            face([(q,-.206,3.709),pt(i+1),pt(i)],'stained')
        arch(q,-.249,3.717,r,.63,.046,'ashlar')
        for s in (-1,1):b(q+s*step*.5,-.234,2.606,.081,.159,2.241,'ashlar')
    for s in (-1,1):
        for j in range(7):
            b(s*(w*.5+.019),-.163,1.612+.46*j,.284,.32,.445,'ashlar' if j%2 else 'stone')
        rod((s*(w*.5-.078),-.357,1.409),(s*(w*.5-.078),-.357,4.508),.07,'trim',8)
    for z,ht,d in ((1.401,.141,.44),(1.516,.077,.39),(4.472,.16,.39),(4.543,.083,.49),(2.879,.087,.338)):
        b(0,-d*.5,z,w+.34,d,ht,'ashlar' if ht>.1 else 'trim')

def tapestry(cx,cy,a,width,height,base,col):
    place(cx,cy,a)
    rod((-width*.58,-.149,base+height),(width*.58,-.149,base+height),.041,'bronze')
    n=28; r=36
    vs=[];fs=[];ms=[]
    for j in range(r+1):
        v=j/r
        for i in range(n+1):
            t=i/n-.5
            vs.append(p(width*t,-.173-.041*cos(t*10*pi+v*1.7)-.021*cos(t*24*pi-v),base+height*(1-v)+.199*v**5*abs(2*t)))
    for j in range(r):
        for i in range(n):
            k=j*(n+1)+i
            fs.append((k,k+n+1,k+n+2,k+1))
            u=abs(i+.5-n*.5);v=abs(j+.5-r*.494)
            edge=min(i,n-1-i,j,r-1-j)
            pattern=abs(u+v-10)<.81 or abs(u-v)<.72 and u+v<9
            m='bronze' if edge==1 or pattern else 'qgold' if (edge==3 and (i+j)%2) or (u+v)%6==0 else col
            ms.append(m)
    mesh(vs,fs,ms)

def details():
    group('R04_LancetWindows')
    for pt in ((-7,10.65,pi/2,2.82),(-7,19.35,pi/2,2.82),(7,15,-pi/2,3.34)):
        window(*pt)
    import kit
    # Keep the sill above the wainscot and lower the tracery to fit the room.
    v=kit.parts["R04_LancetWindows"][0]
    k=len(v)
    for u in (-1.361,1.361):window(u,31.94,0,.981)
    for i in range(k,len(v)):
        x,y,z=v[i]
        v[i]=(x,y,Z+1.33+(z-Z-1.33)*.731)
    group('R05_Tapestries')
    for s in (-1,1):
        tapestry(s*4.346,21.86,0,3.42,2.98,1.56,'wine' if s>0 else 'green')
        tapestry(s*4.346,8.28,pi,3.42,2.98,1.56,'wine')
        tapestry(s*.384,31.94,0,.618,1.15,2.591,'wine')
    group('R06_WovenRugs')
    for x,y,w,h,col in ((-3.66,15,4.847,7.49,'wine'),(3.76,15,4.77,6.68,'green')):
        place(x,y)
        b(0,0,.008,w,h,.016,col)
        for j in range(4):
            inside=.069+j*.097
            for s in (-1,1):
                for k in (0,1):
                    m=['cloth','qgold','walnut','cloth'][j]
                    if k:b(0,s*(h*.5-inside),.018,w-inside*2,.035,.003,m)
                    else:b(s*(w*.5-inside),0,.018,.035,h-2*inside,.003,m)
        for s in (-1,1):
            for k in range(16):
                t=(k-7.5)*(h-.97)/16
                b(s*(w*.5-.257),t,.021,.11,.11,.003,'qgold',pi/4)
            for k in range(58):
                b(w*(k-28.5)/58,s*(h/2+.027),.011,.026,.067,.009,'cloth')
        for rr in (1.05,.918,.66,.56,.187):
            for i in range(16):
                a=i*tau/16
                b(rr*cos(a),rr*sin(a)*1.38,.022,.053,.425*rr,.004,'qgold' if rr==.918 else 'cloth',atan2(sin(a),1.38*cos(a)))

    bed_rug()

def bed_rug():
    # Antique circular flat-weave carpet. Interleaved colour bands follow
    # the outer perimeter. Yarn knots terminate on the board surface.
    place(.008,27.034,.004)
    rng=Random(810)
    disc(0,0,.0047,1.34,.0094,'rug',128)
    def radial(t,r,z):
        return (cos(t)*r,sin(t)*r,z)
    for d,m,width in ((.092,'rugtrim',.015),(.194,'wine',.034),(.324,'rugtrim',.012),
                    (.893,'cloth',.026),(.954,'rugtrim',.018),(1.001,'wine',.061),
                    (1.058,'rugtrim',.009),(1.232,'rugtrim',.019),(1.284,'cloth',.012),(1.312,'rugtrim',.011)):
        rows=[[radial(tau*i/128,r,.00972) for i in range(129)] for r in (d+width/2,d-width/2)]
        grid(rows,m)
    def motif(t,r,w,l,z,m,cut=.57):
        pts=[]
        for i in range(8):
            a=tau*i/8
            d=cut if i%2 else 1
            pts.append((cos(t)*(r+w*d*cos(a))-sin(t)*l*d*sin(a),sin(t)*(r+w*d*cos(a))+cos(t)*l*d*sin(a),z))
        face(pts,m)
    for j in range(60):
        t=tau*j/60
        motif(t,1.145,.069,.051,.00978,'rugtrim' if j%4 else 'cloth',.804)
        motif(t,1.145,.039,.028,.01012,'wine',.842)
        motif(t,.951,.043,.027,.01018,'rugtrim')
    for n,r,d in [(8,.183,.082),(12,.472,.151),(24,.724,.127)]:
        for i in range(n):
            t=tau*(i+.5)/n
            motif(t,r,d*1.021,d*.715,.00978,'wine',.706)
            motif(t,r,d*.889,d*.604,.01004,'rugtrim' if i%3 else 'cloth',.706)
            motif(t,r,d*.799,d*.513,.01034,'rug',.706)
            motif(t,r,d*.579,d*.447,.01067,'rugtrim',.393)
            motif(t,r,d*.241,d*.317,.01099,'wine',.676)
    for j in range(360):
        t=tau*j/360
        u=t+rng.uniform(-.009,.009)
        r=rng.uniform(1.383,1.416)
        face([radial(t-.0054,1.335,.009),radial(u-.004,r,.0012),
              radial(u+.004,r,.0012),radial(t+.0054,1.335,.009)],'cloth' if rng.random()<.77 else 'rugtrim')
    for i in range(220):
        x=rng.uniform(-1.26,1.26);y=rng.uniform(-1.27,1.27)
        if hypot(x,y)<1.265:
            face([(x-.023,y,.01135),(x+.024,y-.002,.01135),(x+.031,y+.004,.01135),(x,y+.007,.01135)],'rug')


def hearth():
    group('R07_Hearth')
    place(-7,15,pi/2)
    b(0,-.204,1.159,3.26,.247,2.174,'dark')
    b(0,-.845,.071,4.04,1.663,.142,'stone2')
    for j in range(7):
        b((j-3)*.56,-1.39,.163,.548,.555,.066,'ashlar')
    for s in (-1,1):
        for i in range(7):
            b(1.546*s,-.675,.305+i*.279,.66,1.33,.267,'ashlar' if i%3 else 'stone')
        for w,z,ht in ((.83,.24,.241),(.804,.443,.119),(.81,1.994,.126),(.901,2.134,.174)):
            b(s*1.552,-.808,z,w,1.241,ht,'trim')
        for d in (-.166,.127):
            rod((1.562*s+d,-1.387,.449),(1.562*s+d,-1.387,2.013),.084,'ashlar',8)
    for j in range(7):
        for i in range(4):b((i-1.5)*.78,-.496,2.518+.323*j,.769,.946,.312,'stone' if (i+j)%3 else 'stone2')
    for z,w,d,ht,m in ((2.158,3.62,1.264,.266,'stone2'),(2.291,4.02,1.391,.169,'ashlar'),(2.414,4.18,1.493,.111,'walnut')):
        b(0,-d/2,z,w,d,ht,m)
    for s in (-1,1):
        for j in range(3):
            x=s*(1.07+.312*j)
            lathe(x,-1.19,2.47,[(.109,0),(.115,.065),(.036,.107),(.026,.259),(.066,.312)],'bronze')
            candle(x,-1.19,2.781,.158+.079*(j%2),.043)
    # Bronze dial, hands and twelve applied hour studs.
    for d,r,m in ((-1,.777,'wood'),(-1.092,.734,'bronze'),(-1.146,.667,'walnut')):
        rod((0,d,3.53),(0,d-.061,3.53),r,m,32)
    for i in range(12):
        a=i*tau/12;x=.565*sin(a);z=3.53+.565*cos(a)
        rod((x,-1.19,z),(x,-1.239,z),.04,'gold',7)
    for a,r in ((1.043,.372),(-.886,.475)):
        rod((0,-1.23,3.53),(r*sin(a),-1.23,3.53+r*cos(a)),.018,'gold')
    for i in range(8):
        rod((-.86,-.526-i*.091,.282),(.829,-.806-i*.061,.221+.052*(i%3)),.076,'wood')
    for i in range(12):
        x=-.94+i*.171
        rod((x,-1.267,.189),(x,-1.403,.551),.018,'iron')
    rod((-.98,-1.358,.447),(.98,-1.358,.447),.027,'iron')
    group('R08_Fire')
    # Retain the original random sequence for adjacent shelves and books.
    for _ in range(31*5):_rng.random()
    coals=Random(611)
    # Low cinder bed with brighter exposed fissures between the coals.
    for i in range(147):
        x=coals.uniform(-.89,.89);y=coals.uniform(-1.29,-.586)
        z=.215+coals.random()*.116
        r=coals.uniform(.025,.086)
        lathe(x,y,z,[(r*.81,-.034),(r*1.11,.018),(r*.62,r*.94),(r*.14,r)],'coal' if i%4 else 'ember',6)
    for j in range(4):
        yy=-.694-j*.151
        rod((-.823,yy-.031,.292),(.827,yy+.025,.331),.073,'coal',10)
        for i in range(8):
            x=.206*i-.819
            rod((x,yy-.068,.331),(x+coals.uniform(.068,.174),yy-.069,.342),.012,'ember')
    for i in range(27):
        x=coals.uniform(-.806,.806);y=coals.uniform(-1.23,-.712)
        h=coals.uniform(.269,.874)*(1-.551*abs(x));w=coals.uniform(.044,.119)
        off=coals.uniform(-.12,.139);stage=coals.uniform(0,6.28)
        for k in range(2):
            rows=[]
            for j in range(15):
                t=j/14
                r=w*(.52+.68*sin(t*4.21))*(1-t)**.64+.001
                z=t*(.555 if k else 1)
                rows.append([(x+off*z+sin(7*z+stage)*.073*z+cos(a*tau/9)*r*(.741 if k else 1),
                    y+.017*sin(z*9+stage)+sin(a*tau/9)*r*(.59 if k else .693)-.048*k,
                    .318+h*z+.035*sin(a*tau/9+stage)*(1-z)) for a in range(10)])
            grid(rows,'tongue' if k else 'ember')

def book(x,y,z,w=.26,d=.176,a=0):
    m=_rng.choice(('wine','green','blue','walnut','oak','patina'))
    b(x,y,z+.025,w,d,.033,'paper',a)
    for h in (.005,.045):b(x,y,z+h,w+.021,d+.015,.01,m,a)
    b(x+sin(a)*d*.5,y-cos(a)*d*.5,z+.025,w,.016,.044,m,a)

def shelf(x,y,a,w,levels):
    place(x,y,a)
    H=.508*levels+.32
    b(0,0,H/2,w,.337,H,'wood')
    for s in (-1,1):
        b(s*(w/2-.049),-.305,H*.49,.116,.347,H*.98,'walnut')
        b(s*(w/2-.049),-.519,H*.49,.061,.067,H*.98,'oak')
    b(0,-.194,H-.018,w+.136,.714,.107,'oak')
    b(0,-.194,.125,w+.108,.689,.215,'walnut')
    for k in range(levels):
        z=.281+.508*k
        b(0,-.339,z-.024,w-.136,.36,.048,'oak')
        left=.104-w*.5
        while left<w*.5-.195:
            d=_rng.uniform(.061,.106)
            h=_rng.uniform(.239,.43)
            col=_rng.choice(('wine','green','walnut','walnut','wood','oak','blue','cloth','red'))
            cx=left+d*.5;depth=_rng.uniform(.174,.267)
            b(cx,-.187-depth/2,z+h/2,d,depth,h,col)
            if _rng.random()<.641:
                b(cx,-.196-depth,z+h*.77,d*.82,.019,.037,'bronze' if k%2 else 'cloth')
            if _rng.random()<.11:left+=.112
            left+=d+.007
    for z in (.198,H-.23,H-.114):b(0,-.473,z,w,.082,.039,'bronze')

def armchair(x,y,a,col):
    place(x,y,a)
    # Superelliptic stitching and compression, with all back tufts formed
    # in the upholstery surface itself. No detached studs.
    def uphol(cx,cy,cz,w,d,h,power=.47,lean=0,kind='plain',n=32,r=16):
        v=[];f=[]
        def curve(t,e):return copysign(abs(t)**e,t)
        def sample(u,l):
            g=cos(l)
            zz=curve(sin(l),power)
            xx=curve(cos(u),power)*g**power
            yy=curve(sin(u),power)*g**power
            X,Y,H=w*.5*xx,d*.5*yy,h*.5*zz
            wr=.0026*sin(u*13+3*zz)*cos(8*zz+2*u)+.0019*sin(23*u-zz*9)
            if kind=='seat':
                H-=.027*max(0,zz)*exp(-4*(xx*xx+yy*yy))
                H+=.005*max(0,zz)*sin(23*xx+yy)*exp(-10*(1-abs(yy)))
            if kind=='tuft':
                q=max(0,-yy)**3
                for i in (-1,0,1):
                    for j in (-1,0,1):
                        dx=X-.219*i;dy=H-.169*j
                        ds=dx*dx+dy*dy
                        Y+=q*(.044*exp(-ds/.00193)+.011*exp(-ds/.0084)*cos(46*dx)*cos(46*dy))
                Y+=.008*q*sin(47*X+5*H)*exp(-9*(1-abs(zz)))
            if kind=='wing':
                X+=copysign(.026,cx)*zz
                H-=.046*abs(yy)*max(0,zz)
            if kind=='roll':
                H+=.016*exp(-7*(yy+.74)**2)
            return cx+X+wr*xx,cy+Y+lean*zz*.5+wr*yy,cz+H+wr*zz
        for j in range(r+1):
            t=j/r*2-1;l=asin(copysign(abs(t)**(1/power),t))*.99998
            for i in range(n):
                u=tau*i/n
                if kind=='tuft' and sin(u)<0:
                    a1=(i-n/2)/(n/2)*2-1
                    u=2*pi-acos(curve(a1,1/power))
                v.append(p(*sample(u,l)))
                if j:
                    a0=(j-1)*n+i;a1=(j-1)*n+(i+1)%n
                    f.append((a0,a1,a1+n,a0+n))
        f.extend((tuple(range(n-1,-1,-1)),tuple(range(n*r,n*(r+1)))))
        mesh(v,f,col)
        if kind in ('seat','roll'):
            for z in (-.46,.48):
                line=[sample(tau*i/n,z) for i in range(n+1)]
                for l0,l1 in zip(line,line[1:]):rod(l0,l1,.0056,col,5)
    for s in (-1,1):
        for t in (-1,1):
            lathe(.42*s,.389*t,.014,[(.043,0),(.057,.024),(.056,.05),(.034,.084),
                  (.063,.123),(.067,.163),(.055,.198)],'walnut',10)
    b(0,0,.186,1.035,.933,.119,'wood')
    uphol(0,0,.246,1.095,.997,.137,.38)
    uphol(0,-.052,.403,.824,.88,.214,.47,kind='seat',n=48,r=22)
    uphol(0,.392,.798,1.134,.337,1.166,.45,.156,n=40,r=20)
    uphol(0,.245,.91,.854,.325,.864,.54,.151,'tuft',n=88,r=36)
    for s in (-1,1):
        uphol(.459*s,-.019,.489,.237,.94,.503,.41)
        uphol(.459*s,-.049,.708,.288,.995,.222,.62,.016,'roll',n=40)
        uphol(.455*s,.231,.979,.219,.386,.668,.55,.123,'wing')

def chess():
    group('R09_Wingbacks')
    # Front of each chair points along local -Y.
    for x,y,a,c in ((-3.94,16.54,-.26,'wine'),(-2.01,16.19,-.878,'red'),
                    (-3.89,13.527,pi+.25,'wine'),(-2.01,13.81,pi+.91,'green')):
        armchair(x,y,a,c)
    group('R10_Chessboard')
    place(-3.54,15,.085)
    for s in (-1,1):
        for u in (-1,1):
            lathe(s*.474,u*.388,.016,[(.046,0),(.06,.046),(.046,.148),(.081,.202),(.044,.287),(.061,.424),(.074,.459)],'walnut',8)
    b(0,0,.488,1.17,.979,.088,'oak')
    b(0,0,.539,1.222,1.024,.032,'walnut')
    b(.082,0,.57,.883,.883,.028,'bronze')
    for i in range(8):
        for j in range(8):
            x=.082+(i-3.5)*.103;y=(j-3.5)*.103
            b(x,y,.589,.102,.102,.011,'paper' if (i+j)%2 else 'wood')
    for s,m in ((-1,'dark'),(1,'silver')):
        for i in range(8):
            for row in range(2):
                x=.082+(i-3.5)*.103
                j=(3.5-row-2*(row==1 and i in ((2,4) if s==1 else (3,4))))*s
                y=j*.103
                h=.081 if row else [.088,.109,.123,.162,.154,.123,.109,.088][i]
                z=.596
                lathe(x,y,z,[(.033,0),(.035,.012),(.022,.019),(.011,h*.57),(.024,h*.681),(.012,.765*h),(.021,h*.893),(.012,h)],m,8)
                if not row and i in (3,4):
                    rod((x,y,z+h),(x,y,z+h+.038),.006,m)
                    rod((x-.014,y,z+h+.019),(x+.014,y,z+h+.019),.006,m)
        candle(-.457,.354*s,.559,.209,.026)

def reading():
    group('R11_Library')
    for y in (10.973,19.063):shelf(6.788,y,-pi/2,3.443,6)
    for x in (-4.34,4.34):shelf(x,8.519,pi,2.896,2)
    group('R12_WritingTable')
    place(3.79,15)
    b(0,0,.704,1.243,3.483,.128,'wood')
    for s in (-1,1):
        for t in (-1,1):
            lathe(s*.542,t*1.604,.015,[(.062,0),(.081,.038),(.066,.187),(.047,.407),(.091,.498),(.067,.551),(.078,.664)],'walnut',8)
    for j in range(5):b((j-2)*.278,0,.777,.276,3.681,.04,'oak')
    for i in range(6):
        for j in range(_rng.randint(1,5)):
            book((i%2-.5)*.675,(i//2-1)*1.385,.798+.05*j,.302,.224,.51*_rng.random())
    for s in (-1,1):
        b(s*.317,.67*s,.802,.431,.334,.01,'paper',.063*s)
        for i in range(12):
            b(s*.317,.67*s+.019*i-.11,.809,.274+.042*sin(4*i),.002,.002,'wood',.063*s)
        lathe(0,.7*s,.801,[(.062,0),(.071,.054),(.031,.085),(.037,.107)],'glass')
        rod((0,.7*s,.879),(.085,.774*s,1.275),.004,'paper')
        for j in range(13):
            x=.028+j*.004;z=1.013+.017*j
            rod((x,.733*s,z),(x+.041,.773*s,z+.065),.005,'qcream',4)
        candle(0,1.484*s,.799,.318,.034)
    lathe(0,0,.799,[(.164,0),(.144,.035),(.044,.067),(.021,.278),(.049,.363)],'bronze')
    disc(0,0,1.302,.125,.297,'lit',12)
    point(0,0,1.462,.176,.161,'bronze')
    for j in range(6):
        a=j*tau/6
        rod((.123*cos(a),.123*sin(a),1.138),(.123*cos(a),.123*sin(a),1.462),.007,'iron')
    for s in (-1,1):
        for y in (14.169,15.831):
            place(3.79+s*1.168,y,s*(-pi/2))
            for u in (-1,1):
                for v in (-1,1):b(u*.231,v*.221,.243,.056,.057,.46,'walnut')
                b(u*.226,.23,.768,.047,.045,.817,'oak')
                point(u*.226,.23,1.172,.062,.124,'walnut')
            b(0,0,.462,.534,.529,.071,'walnut')
            cushion(0,0,.53,.467,.459,.078,'wine')
            for j in range(5):b((j-2)*.082,.231,.796,.041,.043,.657,'oak')
            b(0,.23,1.126,.589,.077,.113,'walnut')

def _stitch(path,r,m='tassel',n=5):
    # Small continuous rolled seam following the deformed textile surface.
    def sub(q,r):return tuple(a-b for a,b in zip(q,r))
    def unit(a):
        d=sqrt(sum(x*x for x in a)) or 1.
        return tuple(x/d for x in a)
    def cross(a,b):return a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
    rows=[]
    u=(0,0,1)
    for j,q in enumerate(path):
        t=unit(sub(path[min(j+1,len(path)-1)],path[max(j-1,0)]))
        v=cross(t,u)
        if sum(x*x for x in v)<.001:v=cross(t,(1,0,0))
        v=unit(v);u=cross(v,t)
        rows.append([tuple(q[l]+r*(cos(i*tau/n)*u[l]+sin(i*tau/n)*v[l]) for l in range(3)) for i in range(n+1)])
    grid(rows,m,True)

def _faced(rows,material,flip=False):
    # Keep the hem in the same mesh so there is no normal discontinuity at the woven stripe.
    n=len(rows[0]); faces=[]; mats=[]
    for j in range(len(rows)-1):
        for i in range(n-1):
            h=n*j+i
            face=(h,h+1,h+1+n,h+n)
            faces.append(face[::-1] if flip else face)
            mats.append(material(i,j))
    mesh([p(*v) for row in rows for v in row],faces,mats)

def valance(x0,y0,length,h,across=False):
    phase=.91*x0+1.37*y0+.143*Y+.31*X
    n=44 if across else 66
    periods=3 if across else 4
    rows=[]
    for v in (0,.135,.31,.52,.681,.73,.794,.853,.916,.944,1):
        row=[]
        for i in range(n+1):
            t=i/n
            a=tau*periods*t
            # Weight of each swag pulls the hem down between suspension points.
            sag=(.055-.015*cos(a))*(1-cos(a))*.54
            u=t+.0042*v*sin(2*a+.3)
            ripple=.020*sin(2*a+.34*v+phase)+.011*cos(3*a-.72*v)+.006*sin(5*a+1.21*v+phase)
            bulge=.017*sin(pi*v)+ripple*(.67+.69*v)
            q=length*(u-.5)
            zz=h-v*(.162+sag+.011*cos(a*2.86+phase)+.009*sin(2*pi*t))
            if across:row.append((x0+copysign(1,x0)*bulge,q+y0,zz))
            else:row.append((q+x0,y0+copysign(1,y0)*bulge,zz))
        rows.append(row)
    _faced(rows,lambda i,j:'tassel' if j in (5,8) else 'velvet',flip=x0>0 if across else y0<0)
    _stitch(rows[-1],.004,'tassel',4)

def curtains(y,sign):
    # Pleat trajectories follow the cloth all the way through a narrow tied waist.
    side=copysign(1.,y)
    seed=round((X+8)*157+(Y-18)*353+sign*819+side*83)
    rr=Random(seed)
    phase=rr.uniform(-pi,pi)
    tie=rr.uniform(.566,.647)
    upper=rr.uniform(.602,.881) if sign<0 else rr.uniform(.814,1.006)
    lower=rr.uniform(.295,.484)
    length=rr.uniform(2.193,2.299)
    stretch=rr.uniform(.041,.078)
    c0=rr.uniform(.106,.151)
    def cloth(u,t):
        fall=max(0,(t-tie)/(1-tie))
        lift=max(0,(tie-t)/tie)
        # The near-flat derivative through the knot avoids the pitched tent profile.
        top=lift**1.54*(1+.24*sin(pi*lift))
        bottom=sin(pi*.59*fall)**1.68
        width=.129+(upper-.129)*top+(lower-.129)*bottom
        x=sign*(1.034-u*width-c0*(1-top)*(1-.53*bottom)+.027*bottom*sin(pi*u+.42))
        u1=u+.022*sin(7*u+t*4.31+phase)+.013*sin(11*u+.27*t)
        a=tau*(4.79*u1+.056*sin(6*t+phase)+.142*fall*fall)+phase
        folds=.84*sin(a)+.245*sin(2*a+1.03)+.127*cos(3.15*a+.41*t)
        d=.016+stretch*(.84*top+.63*bottom)+.0056*sin(17*u+phase)
        swell=.044*sin(pi*lift)+.018*sin(pi*fall)+.009*sin(8*t+5*u+phase)
        # The pelmet remains outside the gathered header across its full width.
        header=exp(-(t/.153)**4)
        yy=y+side*(swell*(1-.89*header)+d*folds*(1-.77*header)+.014*sin(2*pi*u+.13)*bottom-.067*header+.085*sin(pi*fall)**1.4)
        z=2.335-length*t+.044*sin(pi*lift)*u+.031*u*bottom+.018*fall*cos(2*pi*u+phase)
        z+=.006*sin(1.87*a+t)*t+.008*sin(tau*t*3+phase+u)*sin(pi*t)
        return x,yy,z
    n=42
    ts=sorted([j/27 for j in range(27)]+[.969,.978,.985,1.])
    rows=[[cloth(i/n,t) for i in range(n+1)] for t in ts]
    _faced(rows,lambda i,j:'tassel' if j==len(ts)-3 else 'velvet',flip=side*sign>0)
    _stitch([row[-1] for row in rows],.0045,'velvet')
    # A real loop around the fabric and two drop cords ending in silk tassels.
    xx=sign*(1.034-c0-.065)
    hz=2.335-length*tie
    def loop(a,h):
        return xx+.091*cos(a),y+.048*sin(a),hz+h+.023*sign*cos(a)+.007*sin(2*a+phase)
    rows=[[loop(j*tau/24,v) for j in range(25)] for v in (-.034,-.025,-.013,.012,.025,.034)]
    _faced(rows,lambda i,j:'velvet' if j==2 else 'tassel')
    for h in (-.034,.034):_stitch([loop(j*tau/24,h) for j in range(25)],.004,'tassel',4)
    for k in range(2):
        tx=xx+sign*(.016-.057*k); ty=y+.084*side
        tz=hz-.093-.064*k+.031*sin(phase)
        _stitch([loop(side*pi/2,0),(xx,ty-.002*side,hz-.043),(tx,ty,tz)],.006)
        lathe(tx,ty,tz,[(.021,-.141),(.023,-.133),(.012,-.061),(.01,-.047),
                         (.018,-.032),(.018,-.015),(.007,0)],'tassel',8)
        disc(tx,ty,tz-.051,.014,.008,'bronze',8)

def _mattress():
    # Close the bed tick with a rolled-over welt on each shoulder.
    rows=[]
    for z,d in ((.398,.068),(.402,.026),(.417,.008),(.444,0),(.513,-.005),
                (.584,0),(.609,.012),(.626,.037),(.633,.081),(.644,.211)):
        row=[]
        for j in range(4):
            a=j*pi/2
            for i in range(8):
                theta=a+i*pi/14
                xx=copysign(.89-d,cos(a+pi/4))+.078*cos(theta)
                yy=copysign(.483-d,sin(a+pi/4))+.078*sin(theta)
                row.append((xx,yy,z))
        rows.append(row+[row[0]])
    grid(rows,'linen')
    face(rows[0][-2::-1],'linen');face(rows[-1][:-1],'linen')
    for j in (2,6):_stitch(rows[j],.0052,'linen',5)

def _pillow(x,y,z,a,w,d,th,phase):
    # Two baffles meet at a soft, slightly wandering perimeter seam. The centre
    # has a shallow hollow, corners retain a pinch and cloth puckers at the edge.
    n=22; m=18
    def pt(u,v,sign):
        q=.53*(u+.13)**2+(v-.17)**2
        h=max(0.,(1-u*u)*(1-v*v))
        outer=h**.365
        shr=.0049*(sin(22*v+3*u+phase)+.47*cos(43*v-5*u))*u**6
        shr+=.0054*(cos(25*u+v+phase)+.4*sin(42*u+6*v))*v**6
        dx=u*w*.5*(1-.044*v**6)+.005*sin(3*v+phase)
        dy=v*d*.5*(1-.057*u**6)+.009*cos(u*2+phase)
        zz=z+.047*u+.012*v+.017*u*u*v*v+shr
        zz+=sign*th*outer*(1.-.31*exp(-q*6.2) if sign>0 else .978)
        return x+dx*cos(a)-dy*sin(a),y+dy*cos(a)+dx*sin(a),zz
    for sign in (-1,1):
        rows=[[pt(i*2/n-1,j*2/m-1,sign) for i in range(n+1)] for j in range(m+1)]
        grid(rows,'linen',sign<0)
    edge=rows[0]+[r[-1] for r in rows[1:]]+rows[-1][-2::-1]+[r[0] for r in rows[-2::-1]]
    _stitch(edge,.0045,'linen',4)

def _bedding(rr):
    phase=rr.uniform(0,tau)
    # The duvet is tucked over the mattress at the sides. Extra longitudinal
    # folds originate at the turned top edge, each with a slightly different bias.
    untidy=rr.uniform(.21,1.)
    end=rr.uniform(.276,.489)
    pull=rr.uniform(-.188,.188)
    bias=rr.uniform(-.048,.048)
    creases=[(rr.uniform(-.71,.57),rr.uniform(-.579,.579),rr.uniform(-pi,pi),
              rr.uniform(.024,.068),rr.uniform(.115,.341),rr.uniform(-.037,.064)) for _ in range(14)]
    def duvet(u,v):
        # v runs beyond the two rolled sides, u follows the head fold.
        v0=max(-1,min(1,v))
        t=max(0,min(1,(abs(v)-.82)/.48))
        top=end+v0*pull+untidy*(.062*sin(v*5.2+phase)+.03*sin(9*v-.9*phase))
        x=-.937+(top+.937)*u+.018*u*sin(7*v+phase)
        y=.603*v if not t else copysign(.49446+.127*sin(t*pi*.58),v)
        y+=bias*t+.016*t*sin(9*x+phase)+.008*t*sin(22*x-7*v)
        z=.756-.275*t**1.91+.022*sin(2.1*x+phase)*v+.036*cos(5*v+phase)*u
        z-=.042*exp(-((x+.06)**2/.21+(y-.066)**2/.078))
        z+=.016*sin(13*x+7*y+phase)*cos(11*y+2.5*x)+.006*sin(28*x-13*y+phase)
        z+=.018*cos(24*x+9*v+phase)*t+.0085*sin(x*31+v*21+.41*phase)*u
        z+=.034*exp(-((u-.935)/.068)**2)
        for px,py,a,r,l,h in creases:
            dx=x-px;dy=y-py
            d=(dx*cos(a)+dy*sin(a))/r
            if abs(d)<3:
                z+=untidy*h*exp(-(d*d+((dy*cos(a)-dx*sin(a))/l)**2))
        return x,y,max(.429,z)
    Usteps=43;Vsteps=48
    rows=[[duvet(i/Usteps,1.3*(j*2/Vsteps-1)) for i in range(Usteps+1)] for j in range(Vsteps+1)]
    grid(rows,'oxblood')
    outline=rows[0]+[r[-1] for r in rows[1:]]+rows[-1][-2::-1]+[r[0] for r in rows[-2::-1]]
    def hem(x,y,z,s,h):
        side=max(0,min(1,(abs(y)-.539)*14))
        return x*(1-s),y*(1-s-.067*side*h),z-h*(.091-.041*side)
    grid([[hem(*pt,s,h) for pt in outline] for s,h in [(0,0),(-.004,.21),(.002,.61),(.015,.87),(.037,1)]],'oxblood',True)
    # Underlying sheet folded over the upper edge.
    sheets=[]
    for j in range(Vsteps+1):
        v=1.27*(j*2/Vsteps-1)
        row=[]
        for i in range(13):
            q=i/12
            u=.814+q*.186+.013*(1-q)*sin(v*8+phase)
            x,y,z=duvet(u,v)
            edge=max(0.,min(1.,(abs(v)-.77)*2.))
            row.append((x+.021*q,y+copysign(.029*edge,v),z+.014+.014*sin(q*pi)+.004*cos(13*v+phase)))
        x,y,z=row[-1];row.extend([(x+.013,y,z-.02),(x+.012,y,z-.062),(x-.005,y,z-.101)])
        sheets.append(row)
    _faced(sheets,lambda i,j:'tassel' if i==1 else 'linen')
    # Return the leading welt into the quilt to avoid a floating cut edge.
    edge=[row[0] for row in sheets]
    grid([edge,[(x-.003,y,z-.008) for x,y,z in edge],[(x+.006,y,z-.021) for x,y,z in edge]],'linen')
    # Folded wool at the foot. Some beds have the blanket pulled off centre.
    width=rr.uniform(.234,.352); offset=rr.uniform(-.059,.059)
    stripe=[]
    for j in range(47):
        v=(j/23-1)*1.295
        row=[]
        for i in range(18):
            u=.056+width*i/17+.024*untidy*cos(4*v+phase)
            x,y,z=duvet(u,v)
            row.append((x,y+offset*(1-.81*abs(v/1.295)**4)+copysign(.035*abs(v/1.295)**4,v),z+.031+.029*sin(i/17*pi)**.49+.006*cos(9*v+phase)))
        stripe.append(row)
    _faced(stripe,lambda i,j:'tassel' if i in (2,14) else 'wool')
    for i in (0,-1):
        e=[row[i] for row in stripe]
        grid([e,[(x,y,z-.032) for x,y,z in e]],'wool',i==0)
    for j in (0,-1):
        edge=stripe[j];s=1 if j else -1
        grid([edge,[(x,y+.018*s,z-.042) for x,y,z in edge]],'wool',j!=0)
        for x,y,z in edge:
            rod((x,y+.017*s,z-.037),(x+.011*sin(x*67),y+.019*s,z-.069-.014*cos(x*55)),.0036,'wool',4)

def bed(x,y,a):
    place(x,y,a)
    rr=Random(round(491*x+811*y+331*a))
    b(0,0,.331,2.053,1.193,.168,'wood')
    for side in (-1,1):
        for u in (-1,1):
            xx=.992*u;yy=.571*side
            lathe(xx,yy,0,[(.066,0),(.073,.031),(.069,.083),(.051,.151),(.051,.198),
                  (.079,.268),(.071,.339),(.058,.427),(.052,.625),(.049,.775),(.069,.814),
                  (.063,.875),(.041,.946),(.037,1.04),(.035,2.114),(.04,2.183),(.063,2.227),
                  (.069,2.299),(.058,2.369),(.037,2.393),(.059,2.424),(.062,2.457),
                  (.046,2.487),(.012,2.514)],'walnut',12)
            for height,r in ((.246,.076),(.796,.067),(.882,.063),(2.219,.063),(2.37,.067),(2.403,.051)):
                disc(xx,yy,height,r,.019,'bronze',12)
        b(0,side*.572,.337,2.042,.082,.145,'oak')
        b(0,side*.572,2.32,2.105,.081,.087,'wood')
        b(.992*side,0,2.32,.079,1.199,.087,'oak')
        valance(0,side*.669,2.09,2.357)
        valance(1.045*side,0,1.307,2.357,True)
        for d in (-1,1):curtains(.652*side,d)
    # Cloth tester bows down between the top rails.
    rows=[]
    for j in range(13):
        v=j/6-1
        rows.append([(u,.617*v,2.347-.046*(1-u*u)*(1-v*v)+.006*sin(21*u+v)) for u in (i/11-1 for i in range(23))])
    grid(rows,'velvet')
    for sign in (-1,1):
        h=1.092 if sign>0 else .678
        b(sign*.989,0,(h+.288)/2,.073,1.156,h-.288,'wood')
        for i in range(-2,3):
            b(sign*1.027,.217*i,(h+.369)/2,.024,.194,h-.37,'oak')
            b(sign*1.045,.217*i,(h+.369)/2,.017,.15,h-.413,'wood')
        b(sign*.997,0,h,.111,1.184,.049,'oak')
        rod((sign*.997,-.582,h+.021),(sign*.997,.582,h+.021),.024,'walnut',10)
    _mattress()
    _bedding(rr)
    for d in (-1,1):
        _pillow(rr.uniform(.623,.685),.254*d,rr.uniform(.727,.745),rr.uniform(-.149,.168),
                rr.uniform(.425,.474),rr.uniform(.491,.547),rr.uniform(.125,.168),rr.uniform(-pi,pi))

def trunk(x,y,a,col,n):
    place(x,y,a)
    b(0,0,.184,.876,.435,.365,col)
    b(0,0,.398,.882,.439,.091,col)
    for h in (.025,.303,.346,.435):b(0,0,h,.907,.456,.024,'iron' if h<.2 else 'bronze')
    for s in (-1,1):
        for d in (.269,.428):
            b(s*d,0,.222,.032,.466,.441,'wood' if d<.3 else 'bronze')
        b(.269*s,-.234,.341,.067,.032,.086,'bronze')
        for j in range(4):rod((s*.43,-.233,.081+j*.094),(s*.43,-.247,.081+j*.094),.01,'gold')
    b(0,-.24,.318,.109,.018,.111,'bronze')
    rod((-.104,-.293,.211),(.104,-.293,.211),.014,'walnut')
    for t in (-1,1):rod((.102*t,-.231,.219),(.102*t,-.293,.211),.011,'bronze')
    if n%2==0:
        for i in range(1+n//2):book(.115,-.015,.446+i*.05,.239,.168,.16-.26*i)
    else:
        cushion(-.081,.001,.489,.478,.341,.091,'cloth',.22)
        cushion(-.092,.021,.562,.443,.297,.069,'wine',.23)
        for u in (-.119,-.094):b(u,-.021,.597,.011,.184,.002,'rugtrim')

def night_lamp():
    for x in (-.211,.211):
        for y in (-.17,.17):
            lathe(x,y,0,[(.035,0),(.043,.021),(.031,.059),(.033,.106)],'oak')
    b(0,0,.354,.512,.439,.542,'wood')
    b(0,0,.648,.571,.483,.046,'oak')
    b(0,0,.091,.532,.448,.058,'walnut')
    for j in range(3):
        b(0,-.224,.207+.159*j,.454,.046,.141,'walnut')
        b(0,-.248,.207+.159*j,.386,.021,.103,'oak')
        rod((0,-.253,.207+.159*j),(0,-.293,.207+.159*j),.022,'bronze',8)
    lathe(0,0,.671,[(.091,0),(.109,.024),(.088,.059),(.053,.083),(.061,.132),
        (.041,.156),(.025,.249),(.039,.301),(.062,.319),(.047,.362)],'bronze',14)
    lathe(0,0,.997,[(.159,0),(.149,.062),(.094,.213)],'lit',24)
    for z,r in ((.998,.161),(1.207,.098)):disc(0,0,z,r,.012,'gold',24)
    for i in range(12):
        a=tau*i/12
        rod((.157*cos(a),.157*sin(a),.997),(.097*cos(a),.097*sin(a),1.207),.003,'bronze',4)
    disc(0,0,1.218,.018,.057,'bronze',8)
    for s in (-1,1):rod((0,0,1.213),(s*.097,0,1.209),.004,'bronze')

def locker():
    for s in (-1,1):
        for d in (-1,1):b(.398*s,.224*d,.076,.113,.107,.152,'oak')
    b(0,0,.998,.92,.549,1.814,'wood')
    for z,r,m in [(.125,.109,'oak'),(1.914,.108,'walnut'),(1.995,.065,'oak')]:
        b(0,0,z,1.009,.617,r,m)
    for t in (-1,1):
        x=.217*t
        b(x,-.281,1.019,.413,.061,1.674,'walnut')
        for z in (.618,1.413):
            b(x,-.317,z,.331,.02,.679,'oak')
            b(x,-.327,z,.289,.022,.615,'wood')
        rod((t*.063,-.315,1.02),(t*.063,-.374,1.02),.022,'bronze')
        for z in (.344,1.54):
            b(t*.391,-.325,z,.081,.03,.074,'bronze')
    for i in range(3):book(.138,-.012,2.028+.05*i,.307,.194,-.23+i*.174)

def dorm():
    # Four splayed alcoves and a north-facing bedhead, each addressed radially.
    for side in (-1,1):
        group('R13_WestCanopies' if side<0 else 'R14_EastCanopies')
        for sign in (-1,1):
            bed(side*2.595,27.04+sign*2.34,atan2(sign,side))
    bed(0,30.46,pi/2)
    group('R15_TravellingTrunks')
    for s in (-1,1):
        for d in (-1,1):
            a=atan2(d,s)
            trunk(s*1.512,27.04+d*1.285,a-pi/2+.061*d,('wine','green','walnut','wood')[(s+1)+(1+d)//2],s+1+(d+1)//2)
    trunk(.047,28.942,.027,'walnut',4)
    group('R16_BedsideTables')
    for s in (-1,1):
        for d in (-1,1):
            place(s*3.94,27.04+d*2.02,atan2(d,s)-pi/2)
            night_lamp()
    for x in (-1.274,1.274):
        place(x,30.853)
        if x<0:night_lamp()
        else:
            for j in range(4):book(0,0,.05*j,.31,.192,-.287+j*.172)
            lathe(.01,0,.201,[(.041,0),(.049,.018),(.046,.096),(.054,.1)],'patina',12)
            for j in range(5):
                rod((.01,0,.251),(-.046+j*.03,.017*cos(j),.435+.034*sin(j)),.005,'walnut')
    group('R17_Wardrobes')
    for s in (-1,1):
        place(4.183*s,27.04,-s*pi/2)
        locker()
        # Individual school shoes beside each wardrobe.
        place(3.476*s,27.07,-s*pi/2+.152)
        for d in (-1,1):
            cushion(.105*d,.015*d,.034,.112,.279,.046,'dark',.57)
            cushion(.105*d,.015*d,.076,.109,.269,.071,'walnut',.63)
            lathe(.105*d,.064+.015*d,.076,[(.052,0),(.058,.066),(.055,.109),(.048,.111),(.048,.057)],'wood',10)
            for j in range(4):
                rod((.105*d-.029,-.042+j*.014,.107),(.105*d+.029,-.034+j*.014,.113),.003,'oak',5)
    place()
    group('R19_AlcovePanelling')
    for s in (-1,1):
        # A low work stool with packed notebooks and a cup.
        place(s*4.018,27.04+s*1.081,-s*pi/2+.116)
        for a in range(4):
            u,v=cos(tau*(a+.5)/4),sin(tau*(a+.5)/4)
            rod((.199*u,.199*v,.007),(.164*u,.164*v,.418),.024,'oak')
        disc(0,0,.433,.226,.056,'walnut',18)
        disc(0,0,.459,.212,.011,'oak',18)
        if s>0:
            book(.012,0,.465,.226,.162,-.373)
            book(-.01,.004,.515,.198,.148,.172)
        else:
            lathe(.046,.017,.464,[(.044,0),(.051,.019),(.049,.097),(.054,.102),(.043,.103),(.041,.034)],'patina',14)
            for i in range(8):
                def handle(t):return (.094+.031*sin(t*pi/8),.017,.522+.03*cos(t*pi/8))
                rod(handle(i),handle(i+1),.006,'patina',5)
        for d in (-1,1):
            # Cut four corners 2.75 m back from the original rectangular outline.
            place(3.325*s,27.04+3.525*d,atan2(-s,d))
            b(0,.142,2.125,3.95,.284,4.25,'stone')
            b(0,-.045,.807,3.911,.089,1.614,'walnut')
            for i in range(-3,4):
                b(i*.54,-.097,.81,.499,.026,1.357,'oak')
                b(i*.54,-.117,.81,.443,.029,1.296,'wood')
            for z,r,h,m in ((.105,.142,.209,'oak'),(1.554,.154,.089,'oak'),
                    (1.643,.122,.043,'bronze'),(3.779,.167,.096,'wood'),(3.91,.199,.126,'oak')):
                b(0,-r*.5,z,3.932,r,h,m)
            for u in (-1.836,1.836):
                b(u,-.096,1.991,.139,.159,3.911,'walnut')
                b(u,-.174,2.654,.082,.052,2.202,'oak')
                b(u,-.113,3.684,.196,.216,.164,'bronze')
            for i in (-1,0,1):
                x=i*.441
                rod((x,-.028,3.169),(x,-.085,3.169),.219,'walnut',8)
                rod((x,-.086,3.169),(x,-.105,3.169),.173,'bronze',8)
                rod((x,-.101,3.169),(x,-.128,3.169),.142,'wood',8)
                for j in range(5):
                    u=j*tau/5
                    rod((x,-.132,3.169),(x+.117*sin(u),-.131,3.169+.117*cos(u)),.015,'bronze',5)
    place()

def chandeliers():
    group('R18_PendantLighting')
    for x,y,r in ((-3.41,15,.819),(3.8,15,.819),(0,27.04,.579)):
        place(x,y)
        import kit
        vertices=kit.parts['R18_PendantLighting'][0]
        k=len(vertices)
        top=3.042+(3.80-2.586)/.625 if y>22 else 4.813
        rod((0,0,3.211),(0,0,top),.026,'iron',16)
        if y>22:
            lathe(0,0,top-.178,[(.035,0),(.04,.036),(.079,.059),(.079,.113),(.027,.139)],'bronze',24)
        lathe(0,0,3.124,[(r,0),(r+.041,.029),(r+.032,.123),(r,.149),(r-.053,.149),(r-.059,0)],'iron',80,ring=True)
        for j in range(10):
            a=j*tau/10;u,v=r*cos(a),r*sin(a)
            if not j%2:rod((u,v,3.231),(0,0,4.183),.017,'bronze',12)
            disc(u,v,3.281,.061,.039,'gold',18)
            candle(u,v,3.303,.162+.048*cos(a*7),.033)
            point(u,v,3.043,.029,.158,'bronze')
        lathe(0,0,3.042,[(.019,0),(.114,.151),(.066,.259),(.097,.618),(.028,.86)],'bronze')

        if y>22:
            for i in range(k,len(vertices)):
                x,yy,z=vertices[i]
                vertices[i]=(x,yy,Z+2.586+.625*(z-Z-3.042))

def build():
    _rng.seed(264)
    construction()
    details()
    hearth()
    chess()
    reading()
    dorm()
    chandeliers()
    place()
