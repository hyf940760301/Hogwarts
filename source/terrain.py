"""Campus landscape study / local metres, Z up.
Geology, shore, contour lines and boathouse are interpretive, not survey data.
Only needs Blender's bundled NumPy and the shared kit.
"""
from kit import *
import numpy as np
import random
from math import pi, sin, cos, atan2, hypot, sqrt, floor, exp

WATER = -37.
WEST = (-61., 0., 55., 60.)
EAST = (54., 21., 52., 60.)
TAU = 2*pi

def _field(seed):
    """Gradient noise, periodic over 256 lattice cells, no external images."""
    a = np.random.default_rng(seed).uniform(0.,TAU,(256,256))
    gx, gy = np.cos(a), np.sin(a)
    def noise(x,y):
        i,j = np.floor(x).astype(int), np.floor(y).astype(int)
        u,v = x-i, y-j
        su,sv = u*u*u*(10+u*(6*u-15)), v*v*v*(10+v*(6*v-15))
        def dot(di,dj):
            t=((i+di)%256,(j+dj)%256)
            return gx[t]*(u-di)+gy[t]*(v-dj)
        return ((1-sv)*((1-su)*dot(0,0)+su*dot(1,0))+
                sv*((1-su)*dot(0,1)+su*dot(1,1)))*1.53
    return noise

def _triangles(rows, n, seed=0):
    r0=np.arange((rows-1)*n)
    r1=r0+1 - n*((r0%n)==n-1)
    alt=np.random.default_rng(seed).random(len(r0))>.5
    # angle increases along rows, bound strips have their upper side facing out.
    v=np.where(alt[:,None],np.stack([r0,r0+n,r1+n,r1+n,r1,r0],axis=1),
               np.stack([r0,r0+n,r1,r1,r0+n,r1+n],axis=1))
    return v.reshape(-1,3)

def _highlands():
    """Radially adaptive, glacial hills with three distinct bands of relief."""
    group('T02_Hills_Glen')
    n,rows=716,112
    noise=_field(219)
    rng=np.random.default_rng(413)
    a=np.arange(n)*TAU/n
    north=np.sin(a)
    # Loch broadens toward the south. The rear shoreline rises into the forest.
    shore=(158-81*north+255*np.maximum(-north,0.)**1.8
           +20*np.sin(4*a+.3)+10*np.cos(8*a-1)+9*np.sin(15*a)
           +10*noise(6*np.cos(a),6*np.sin(a)))
    shore=np.maximum(58.,shore)
    # The west bank is close to the western spur. Leave space for the cliffs.
    shore=np.maximum(shore,142-150*np.maximum(north,0.)**4)
    r=(np.arange(rows)[:,None]+rng.uniform(-.24,.24,(rows,n)))/(rows-1)
    theta=a+rng.uniform(-.29,.29,(rows,n))*TAU/n
    d=shore-14+((np.exp(r*3.25)-1)/np.expm1(3.25))*3910
    x=d*np.cos(theta)
    y=d*np.sin(theta)
    # Domain warping folds the main ridge into broken subsidiary spurs.
    w=x+96*noise(x/595,y/584)+33*noise(x/175,y/245)
    u=y+100*noise(y/720,x/582)+29*noise(y/302,x/167)
    relief=(.45*noise(w/520,u/410)+.20*noise(w/196,u/275)+
            .135*noise(w/115,u/103)+.062*noise(x/49,y/64)+.03*noise(x/22,y/26))
    ruffle=1-np.abs(noise((w+u*.6)/340,(u-w*.61)/640))
    folded=np.abs(noise((x*.88-y*.3)/97,(y+x*.3)/210))
    dist=d-shore
    base=(.265+.35*noise((x+120)/436,(y-30)/518)+.12*noise(x/174,y/136)+.083*noise(x/65,y/89))
    foothill=142*(1-np.exp(-np.maximum(dist,0.)/208))*base+10*noise(x/56,y/72)
    foothill+=18*np.exp(-((dist-105)/102)**2)
    # Keep very near shore soft. The broken valleys immediately behind it are dark.
    crest1=550+184*noise(np.cos(a)*3.7,np.sin(a)*3.7)
    crest2=1410+376*noise(np.cos(a)*3.1,np.sin(a)*3.1)
    crest3=2800+385*noise(np.cos(a)*2.9,np.sin(a)*2.9)
    g1=np.exp(-((dist-crest1)/330.)**2)
    g2=np.exp(-((dist-crest2)/427.)**2)
    g3=np.exp(-((dist-crest3)/650.)**2)
    pattern=np.clip(.45+.28*ruffle+relief-.09*folded,.18,1.23)
    layer1=(105+58*np.cos(3*theta+.15)+22*np.sin(7*theta+.1))*g1
    layer2=(365+121*np.cos(5*theta-.78)+68*np.sin(7*theta+1.6))*g2
    layer3=(705+163*np.sin(3*theta-.25)+96*np.cos(7*theta-1.4))*g3
    relief=foothill+(.69*layer1+.64*layer2+.61*layer3)*pattern
    z=WATER+np.where(dist<0,dist*.89,np.minimum(dist/46.,1.)*relief+np.minimum(dist*.17,13.))
    z+=np.minimum(4,np.maximum(0,220-d)*.03)*noise(x/24.,y/12.)
    # The pitch lies in a hollow on the northern moor. A level pad under
    # the stadium blends back into the same hillside, without a second plane.
    bowl=np.hypot((x+284)/118.,(y-255.)/73.)
    r=np.clip((bowl-1.)/.84,0.,1.)
    weight=r*r*(3.-2.*r)
    z=4.94+(z-4.94)*weight
    # Keep a clear, gently graded approach to the southern side.
    midline=-284+5.5*np.sin((y-183.)*.092)
    strip=np.clip((14.-np.abs(x-midline))/8.,0.,1.)*np.clip((y-125.)/24.,0.,1.)*np.clip((236.-y)/24.,0.,1.)
    z+=strip*(4.94-z)
    # Shore vertices stay below water, no backface sliver at low viewing angles.
    z[0,:]=WATER-14.
    pts=np.stack((x,y,z),axis=-1).reshape(-1,3)
    f=_triangles(rows,n,43)
    t=pts[f]
    center=t.mean(axis=1)
    d2=np.hypot(center[:,0],center[:,1])
    colors=np.where(d2<790,'hill',np.where(d2<2010,'hill2','hill3'))
    woods=np.logical_and(d2<540,center[:,2]<63)
    colors=colors.astype(object)
    colors[woods&(d2<365)]='turf3'
    mesh(pts.tolist(),f.tolist(),colors.tolist())
    return t[woods]

def _forest(t):
    """Barycentric tree placement on the *tessellated* surface, no floating trees."""
    group('T03_Forest_Canopy')
    rng=np.random.default_rng(521)
    pick=rng.integers(0,len(t),size=54200)
    coeff=rng.exponential(1.,size=(len(pick),3))
    coeff/=coeff.sum(axis=1)[:,None]
    pts=(t[pick]*coeff[:,:,None]).sum(axis=1)
    x,y,z=pts.T
    density=_field(65)(x/69,y/60)+.5*_field(92)(x/34,y/25)
    valid=(z>WATER+.6)&(y>22)&((y>87)|(abs(x)>134))&(density>-.22)
    valid &= np.hypot((x+284)/113.,(y-255.)/64.)>1.
    valid &= ~((np.abs(x+284-5.5*np.sin((y-183.)*.092))<7.5)&(y>=132.)&(y<212.))
    pts=pts[valid]
    rnd=random.Random(454)
    verts=[];faces=[];mats=[]
    occ=set()
    for x,y,z in pts:
        cell=(int(x//3),int(y//3))
        if cell in occ: continue
        occ.add(cell)
        d=hypot(x,y)
        near=d<242
        h=rnd.uniform(4.35,9.2)*rnd.choice([1.,1.,.82,1.21])
        radius=h*rnd.uniform(.156,.261)
        n=7 if near else 5
        phase=rnd.random()*TAU
        layers=[(-.043,.65,1.),(.30,.83,.80),(.54,1.,.54)] if near else [(-.047,.71,1.),(.284,1.,.675)]
        mat=rnd.choice(['pine','pine2','pine3','pine','pine2'])
        for f,b,s in layers:
            start=len(verts)
            for i in range(n):
                a=phase+TAU*i/n
                r=radius*s*rnd.uniform(.53,1.22)
                verts.append((x+r*cos(a),y+r*sin(a),z+f*h+rnd.uniform(-.14,.09)*h))
            verts.append((x,y,z+b*h))
            for i in range(n):
                faces.append((start+i,start+(i+1)%n,start+n));mats.append(mat)
            faces.append(tuple(range(start+n-1,start-1,-1)));mats.append(mat)
            phase+=.38
        # Break the contour with irregular whorls of descending branches.
        if near or hypot(x+284,y-255)<167:
            spr=random.Random(int(1000*x+177*y))
            for j in range(22):
                u=.12+j/28
                a=phase+j*2.39996
                C,S=cos(a),sin(a)
                dx=radius*(1.-u)**.78*spr.uniform(.96,1.46)
                zt=z+h*u
                w=dx*spr.uniform(.21,.44)
                k=len(verts)
                verts.extend([(x,y,zt+.18*h),(x+C*dx*.42-S*w,y+S*dx*.42+C*w,zt),(x+C*dx,y+S*dx,zt-h*spr.uniform(.009,.08)),(x+C*dx*.42+S*w,y+S*dx*.42-C*w,zt)])
                faces.extend([(k,k+2,k+1),(k,k+3,k+2)])
                mats.extend((mat,'pine2' if j%4 else 'pine3'))
        if near:
            k=len(verts)
            for f in (-.19,.46):
                for i in range(3):
                    a=phase+TAU*i/3
                    verts.append((x+.012*h*cos(a),y+.012*h*sin(a),z+f*h))
            for i in range(3):
                faces.append((k+i,k+(i+1)%3,k+(i+1)%3+3,k+i+3));mats.append('wood')
        if len(occ)>=5350: break
    mesh(verts,faces,mats)

def _stair_cut(x,y,z,west):
    """Reserve a notch in the cliff for the terraced descent."""
    if west and -86<x<-40 and y<-33 and z>-38:
        cut=-58.12+z*.272 +(.38*sin(1.98*x)+.46*cos(.63*x+z*.28)+1.0*sin(.31*x+z*.22))*min(1,-z*.37)
        k=min(1.,(x+86)/7,(-40-x)/5)
        return max(y,cut*k+y*(1.-k))
    return y

def _geo(a,t,land,west):
    x0,y0,rx,ry=land
    phase=2.21 if west else -.52
    th=a+phase
    shoulder=3.18+.85*sin(6*th)+.72*cos(11*th)+.39*sin(17*a)+.55*sin(4*a)
    # Preserve the channel under the viaduct.
    inside=(max(0,cos(a)) if west else max(0,-cos(a)))**4
    flare=(1-.96*inside)
    ridges=(2.2*sin(9*th+1.3*t)+1.6*cos(14*th-.8*t)+1.5*sin(22*th+.3*t)+1.2*cos(40*th-2*t)+.4*cos(64*th+t))
    terrace=(t*.35+.65*t**2.4)*(22.+5*sin(7*a)+5*sin(3*a))
    offset=shoulder-1.35*inside+flare*(terrace+(ridges+4*sin(4*th)+3*cos(2*th))*min(1.,t*6))
    if west:
        # Stable spur below the SE cloister; a smooth retreat on both flanks.
        angle=atan2(sin(a+.75),cos(a+.75))
        offset+=11.85*exp(-(angle/.272)**2)*max(0.,1-.62*t)
    x=x0+cos(a)*(rx+offset)
    y=y0+sin(a)*(ry+offset)
    # Widen the channel below both bridge spans. The east approach projects
    # further south than the square gatehouse; keep its buttresses on rock.
    side=-1 if west else 1
    if x*side<30:
        weight=min(1.,max(0.,(30.-side*x)/10.))
        y+=weight*(y0+sin(a)*(ry+shoulder)-y)*.63
        if west:
            edge=(10.35+6.66*min(1.,max(0.,(-y-10.)/11.))*
                 min(1.,max(0.,(y+44.)/8.)) +3.72*min(1.,max(0.,(y-11.)/11.)))
        else:
            edge=(10.71+11.45*min(1.,max(0.,(-y-11.93)/4.87))+
                  1.57*min(1.,max(0.,(y-22.)/12.)))
        edge+=min(1.,8*t)*(1.03*sin(y*.78+t)+.6*sin(y*1.13-t*3)-t*1.38)
        x=side*max(side*x,edge)
    return x,y

def _cliffs(land,west):
    group('T04_West_Crag' if west else 'T05_East_Crag')
    seed=132 if west else 681
    rnd=random.Random(seed)
    n=350; rows=47
    v=[]
    for i in range(rows):
        for j in range(n):
            t=i/(rows-1)
            if i!=0:t+=rnd.uniform(-.36,.36)/(rows-1)
            a=(j+rnd.uniform(-.22,.22))*TAU/n
            x,y=_geo(a,t,land,west)
            jag=0 if i==0 else min(1,t*6)*rnd.uniform(-.44,.44)
            x+=jag*cos(a);y+=jag*sin(a)
            z=-39*t
            y=_stair_cut(x,y,z,west)
            v.append((x,y,z))
    f=_triangles(rows,n,seed).tolist()
    m=[]
    for i,tri in enumerate(f):
        t=(i//2)//n
        a=((i//2)%n)/n*TAU
        strata=sin(t*1.14+sin(3*a+.75)*2.2)+sin(a*17.+t*.07)+cos(6*a)+rnd.uniform(-.35,.35)
        m.append('turf3' if t==0 or (t<3 and strata>1.) else 'rock3' if t>40 or strata<-.86 else 'rock2' if strata>1.68 else 'rock')
    # A level, continuous stone plinth. No bottom cap below the water.
    v.append((land[0],land[1],-.025))
    for j in range(n):
        f.append((len(v)-1,j,(j+1)%n));m.append('turf')
    mesh(v,f,m)

def _outcrops(land,west):
    group('T06_West_Outcrops' if west else 'T07_East_Outcrops')
    rnd=random.Random(530 if west else 421)
    verts=[];faces=[];colors=[]
    def spall(a,t,r,h,shore):
        x,y=_geo(a,t,land,west)
        z=-39*t
        if (west and x>-20. and y<1) or (not west and x<24 and y<0):return
        if west and -89<x<-34 and y<-39:
            if z>-6 and x< -82 or z<-35.5: return
            y=max(y,-55.9+.19*z)
            r=min(1.7,r)
            h=min(6.,h)
        # Long, tilted, cracked slabs. Their back side enters the main rock face.
        twist=rnd.uniform(-.49,.49)+a
        c,s=cos(twist),sin(twist)
        dx=r*rnd.uniform(.33,.878)
        dy=r*rnd.uniform(.54,1.51)
        n=7 if h>4 else 5
        phi=rnd.random()*TAU
        outline=[]
        for j in range(n):
            p=phi+TAU*j/n
            outline.append((dx*cos(p)*rnd.uniform(.74,1.22),dy*sin(p)*rnd.uniform(.83,1.23)))
        mat=rnd.choice(['rock','rock','rock2','rock3']) if not shore else rnd.choice(['rock','rock3','rock3'])
        start=len(verts)
        cap=max(z+1.4,min(-.28,z+h*.3)) if not shore else z+.27*h
        bottom=max(-38.,z-.55*h)
        if bottom>cap-.8: return
        hjitter=(cap-bottom)*.093
        skew=rnd.uniform(-.65,.55)
        # Pinch fractured masses back into their supporting ledge.
        hh=cap-bottom
        levels=[(bottom,.66,-.89),(bottom+.19*hh,1.18,.07),(cap-.29*hh,.89,.15),
               (cap,.40,-.55)] if n==7 else [(bottom,.85,-.55),(bottom+hh*.42,1.17,.06),(cap,.43,-.32)]
        for level,scale,lean in levels:
            for xx,yy in outline:
                px=xx*scale*rnd.uniform(.81,1.22)+dx*lean
                py=yy*scale*rnd.uniform(.81,1.22)+dx*lean*skew
                pz=level+rnd.uniform(-hjitter,hjitter)+.21*yy*skew-.065*xx
                xx1=x+px*c-py*s;yy1=y+px*s+py*c
                verts.append((xx1,yy1,min(-.19,pz)))
        for k in range(len(levels)-1):
            for j in range(n):
                ix=start+k*n+j;nx=start+k*n+(j+1)%n
                faces.append((ix,nx,nx+n,ix+n));colors.append(mat)
        top=start+(len(levels)-1)*n
        faces.append(tuple(range(top,top+n)))
        colors.append('turf3' if t<.25 and rnd.random()<.36 else mat)
    for j in range(415):
        a=TAU*(j+rnd.random())/415
        t=rnd.uniform(.06,.93)
        inside=max(0,cos(a) if west else -cos(a))**6
        if inside>.62:continue
        w=rnd.uniform(.82,4.6)*(1-.62*inside)
        spall(a,t,w,w*rnd.uniform(1.6,4.1),False)
    for j in range(196):
        a=rnd.random()*TAU
        if (cos(a) if west else -cos(a))>.79:continue
        w=rnd.uniform(.4,4.)
        spall(a,.937+rnd.uniform(-.051,.035),w,w*rnd.uniform(.86,1.58),True)
    mesh(verts,faces,colors)

def _scree():
    # Secondary shoreline in the stair recess. The lower flight rests on talus.
    rnd=random.Random(948)
    group('T07b_Shore_Scree')
    for i in range(306):
        x=rnd.uniform(-87.,-34.)
        y=rnd.uniform(-80.,-59.)
        if abs(x+75.)<4.2 and y< -73.5: continue
        z=min(-36.1+(y+80.)*.73, -36.+abs(x+74)*.54)
        z-=rnd.uniform(0,3.5)+max(0,(-y-71.)*.22)
        if z<-37.7: continue
        w=1.1+(y+80)*.083+rnd.random()*1.05
        xyz=[];faces=[]
        for k,(r,level) in enumerate(((1.12,-38.3),(.89,z-.92),(.38,z))):
            for j in range(6):
                a=TAU*j/6+x*.3
                xyz.append((x+r*w*cos(a)*rnd.uniform(.67,1.3),y+r*w*sin(a)*rnd.uniform(.63,1.3),
                            max(-38.3,level+rnd.uniform(-.31,.56))))
        for k in (0,6):
            for j in range(6):
                b=k+(j+1)%6
                faces.append((k+j,b,b+6,k+j+6))
        faces.append(tuple(range(12,18)))
        mesh(xyz,faces,rnd.choice(['rock','rock3','rock','rock2']))


# Stone landing, opened boat entrance, raised walkways and stair return.
def _slab(profile,y0,y1,mat):
    # profile = positive winding in the x-z plane
    n=len(profile)
    sides=[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    mesh([(x,y,z) for y in (y0,y1) for x,z in profile],
         [tuple(range(n)),tuple(reversed(range(n,2*n)))]+sides,mat)

def _rake(p,q,w,h,mat):
    x,y,z=p; a,b,c=q
    d=hypot(a-x,b-y)
    u,v=(y-b)*w/(2*d),(a-x)*w/(2*d)
    mesh([(i+u*s,j+v*s,k+t) for t in (-h/2,h/2)
          for i,j,k,s in ((x,y,z,-1),(a,b,c,-1),(a,b,c,1),(x,y,z,1))],
         [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

def _lantern(x,y,z):
    cyl((x,y,z+.29),.041,.62,'iron',6)
    cone((x,y,z+.65),.09,.21,.11,'iron',6)
    cyl((x,y,z+.875),.185,.34,'lit',6)
    cone((x,y,z+1.16),.265,.037,.24,'lead',6)
    for j in range(4):
        a=j*pi/2
        cyl((x+.178*cos(a),y+.178*sin(a),z+.86),.018,.42,'iron',4)

def _stairs():
    group('T08_Cliff_Stair')
    # Level landings at every turn, open on the stair's approach/departure sides.
    path=[(-70,-57.3,.072),(-70,-65,-2.81),(-47,-65,-14.75),
          (-47,-74,-18.38),(-75,-74,-33.26),(-75,-80.8,-35.45)]
    half=1.35
    for j,(x,y,z) in enumerate(path):
        box((x,y,(z-37.55)/2),(half*2,half*2,z+37.55),'stone2')
        box((x,y,z-.31),(2.91,2.91,.56),'stone')
        box((x,y,z-.09),(2.97,2.97,.18),'ashlar')
        if j==0 or j==len(path)-1:continue
        for ux,uy in [(-1,0),(1,0),(0,-1),(0,1)]:
            if any((path[i][0]-x)*ux+(path[i][1]-y)*uy>0.1 for i in (j-1,j+1)):continue
            for h,w,d,m in ((.405,.81,.26,'stone'),(.83,.14,.34,'trim')):
                box((x+ux*1.205,y+uy*1.205,z+h),
                    (d if ux else 2.71,d if uy else 2.71,w),m)
        for xx in (-1.205,1.205):
            for yy in (-1.205,1.205):
                box((x+xx,y+yy,z+.52),(.37,.37,1.04),'stone')
                box((x+xx,y+yy,z+1.03),(.47,.47,.14),'ashlar')
        _lantern(x+1.205,y-1.205,z+1.125)
    for i,(p,q) in enumerate(zip(path,path[1:])):
        x0,y0,z0=p; x1,y1,z1=q
        length=hypot(x1-x0,y1-y0)
        a=atan2(y1-y0,x1-x0)
        ux,uy=cos(a),sin(a)
        d=length-2*half
        count=round((z0-z1)/.174)
        height=(z0-z1)/count
        def pos(t,f=0.,h=0.):
            return (x0+ux*(half+d*t)-uy*f,y0+uy*(half+d*t)+ux*f,z0+t*(z1-z0)+h)
        _rake(pos(0,0,-.5),pos(1,0,-.5),2.64,.85,'stone2')
        _rake(pos(0,0,-.88),pos(1,0,-.88),2.76,.17,'stone')
        for s in range(count):
            box(pos((s+.5)/count,0,-height*.5-.115),(d/count+.005,2.27,.23),'floor' if s%5 else 'ashlar',a)
        # Narrow galleries visible through the pier gaps, with stone coping.
        n=max(1,round(d/4.5))
        for k in range(1,n):
            tx,ty,tz=pos(k/n)
            box((tx,ty,(tz-37.55)/2-.25),(1.46,2.36,tz+37.05),'stone2',a)
            box((tx,ty,tz-1.39),(1.82,2.51,.24),'stone',a)
            for zh in range(-36,int(tz-2),5):
                box((tx,ty,zh),(1.79,2.65,.28),'stone',a)
                box((tx,ty,zh-.24),(1.67,2.52,.23),'stone2',a)
            for side in (-1,1):
                box((tx-.91*ux*side,ty-.91*uy*side,-37.25+(tz+37)*.26),
                    (.48,1.98,max(.24,(tz+37)*.52)),'stone2',a)
                box((tx-.91*ux*side,ty-.91*uy*side,-37.24+(tz+37)*.52),
                    (.54,2.24,.21),'stone',a)
            for s in (-1,1):
                _rake(pos(k/n,0,-2.46),pos(k/n+s/n*.445,0,-1.01),2.01,.64,'stone2')
        for side in (-1,1):
            f=1.2*side
            _rake(pos(0,f,.30),pos(1,f,.30),.28,.95,'stone')
            _rake(pos(0,f,.848),pos(1,f,.848),.36,.158,'ashlar')
            for k in range(1,n):
                box(pos(k/n,f,.456),(.39,.41,1.16),'stone2',a)
                box(pos(k/n,f,1.052),(.5,.48,.12),'ashlar',a)
    group('T09_Crag_RetainingWall')
    for j,(xa,xb,y) in enumerate(((-82,-71.48,-56.95),(-68.53,-46,-56.95))):
        # Follow the crest, turning in from the perimeter near the Hall.
        p=(xa,y+(3.2 if j==0 else 0),.04)
        q=(xb,y+(0 if j==0 else 3.2),.04)
        def point(t,h):
            return tuple(a+(b-a)*t for a,b in zip(p,q))[:2]+(h,)
        n=round((xb-xa)/4.2)
        _rake(point(0,-.15),point(1,-.15),.58,1.81,'stone2')
        _rake(point(0,.814),point(1,.814),.69,.18,'ashlar')
        for k in range(n+1):
            box(point(k/n,.27),(.84,.91,1.62),'stone')
            box(point(k/n,1.054),(.96,1.04,.19),'ashlar')
        _lantern(*point(0 if j else 1,1.163))

def _walls():
    group('T09b_South_Parapets')
    for route in [
        [(-82,-53.74),(-93,-48),(-101,-39),(-108,-28),(-111,-18)],
        [(-46,-53.74),(-31,-51),(-15.5,-48.25),(-15.5,-39.75)],
        [(30,-29),(42,-35),(55,-37),(68,-35),(78,-29),(87,-20)]
    ]:
        for j,((x,y),(a,b)) in enumerate(zip(route,route[1:])):
            d=hypot(a-x,b-y)
            angle=atan2(b-y,a-x)
            for z,w,h,m in [(-.61,.84,1.72,'stone2'),(.44,.52,.78,'stone'),(.94,.71,.22,'ashlar')]:
                box(((x+a)/2,(y+b)/2,z),(d+.17,w,h),m,angle)
            n=round(d/3.9)
            for k in range(n+(j==len(route)-2)):
                xx,yy=x+(a-x)*k/n,y+(b-y)*k/n
                box((xx,yy,-.46),(.98,.95,3.62),'stone2',angle)
                box((xx,yy,1.26),(1.12,1.12,.19),'stone',angle)
                box((xx,yy,1.43),(.91,.91,.21),'ashlar',angle)
                if k==0 and j%2==1: _lantern(xx,yy,1.55)

def _boathouse():
    group('T10_Boathouse_Stone')
    x,y=-75.,-92.4
    for sign in (-1,1):
        X=x+5.11*sign
        box((X,y,-35.48),(1.51,19.,4.18),'rock3')
        box((X,y,-33.75),(1.65,19.24,.52),'ashlar')
        box((X,y,-27.565),(.91,19.12,.44),'stone')
        box((X,y,-27.26),(1.29,19.55,.21),'ashlar')
        for j in range(6):
            Y=y-9.1+j*3.64
            box((X,Y,-30.58),(1.05,.91,5.97),'stone')
            for depth,h,b,w in ((6.05,-34.18,1.47,1.86),(3.19,-30.7,1.15,1.46),(1.87,-28.24,.91,1.14)):
                box((X+(.56+(.29 if h<-32 else .12))*sign,Y,h),(w,b,depth),'stone2' if h<-32 else 'stone')
                box((X+(.76 if h<-32 else .64)*sign,Y,h+depth*.5),(w+.15,b+.15,.19),'ashlar')
        for j in range(5):
            Y=y-7.28+j*3.64
            box((X,Y,-29.77),(.28,2.78,4.21),'dark')
            box((X,Y,-32.68),(.82,2.78,1.93),'stone')
            for i in range(4):
                box((X+.2*sign,Y-1.04+.695*i,-29.73),(.125,.55,3.48),'glass')
                box((X+.273*sign,Y-1.04+.695*i,-29.77),(.098,.079,3.74),'lead')
            for z in (-31.63,-29.72,-27.82):
                box((X,Y,z),(.94,2.8,.145),'ashlar')
            for i in (-1,1):
                beam((X+.261*sign,Y+i*1.36,-29.25),(X+.261*sign,Y,-27.77),.076,'stone',5)
    # Closed rear gable with access for the cliff stair, open south portal.
    back=y+9.1; front=y-9.1
    for sign in (-1,1):
        box((x+3.12*sign,back,-31.1),(3.21,.91,8.39),'stone')
        box((x+1.51*sign,back,-33.47),(.37,1.10,4.55),'ashlar')
        box((x+4.665*sign,front,-32.46),(1.53,.9,9.91),'stone')
    box((x,back,-29.17),(3.1,.91,4.47),'stone')
    box((x,back,-31.33),(3.46,1.08,.31),'ashlar')
    for Y in (front,back):
        _slab([(x-5.22,-27.31),(x+5.22,-27.31),(x,-18.57)],Y-.46,Y+.46,'stone')
    for j in range(18):
        a=j*pi/18;b=(j+1)*pi/18
        def P(t,r):return x+r*cos(t),-32.38+r*1.19*sin(t)
        _slab([P(a,3.90),P(a,4.48),P(b,4.48),P(b,3.90)],front-.63,front+.54,'ashlar' if j%3 else 'stone')
        aa,bb=P(a,3.99),P(b,3.99)
        _slab([aa,(aa[0],-27.17),(bb[0],-27.17),bb],front-.46,front+.46,'stone')
    box((x,front,-27.19),(11.1,1.15,.32),'ashlar')
    for X in (x-3.96,x+3.96):
        box((X,front,-34.77),(.51,1.17,4.79),'stone2')
        box((X,front,-32.37),(.79,1.44,.31),'ashlar')
    for i in (-1,0,1):
        X=x+i*1.26
        top=-22.27-abs(i)*1.34
        pts=[(X-.457,-26.26),(X+.457,-26.26),(X+.457,top),(X,top+.98),(X-.457,top)]
        _slab(pts,front-.53,front-.445,'dark')
        for a,b in zip(pts[1:],pts[2:]+[pts[0]]):
            beam((a[0],front-.55,a[1]),(b[0],front-.55,b[1]),.105,'ashlar',5)
        box((X,front-.563,(top-26.25)/2),(.065,.073,top+26.25),'lead')
    box((x,front-.6,-26.23),(4.20,.29,.2),'ashlar')
    group('T11_Boathouse_Roof')
    for sign in (-1,1):
        X=x+6.08*sign
        p=[(X,-27.86),(x,-18.18),(x,-17.62),(X,-27.26)]
        _slab(p if sign<0 else p[::-1],front-.97,back+.97,'slate')
        box((X,y,-27.52),(.236,20.46,.26),'lead')
        for j in range(12):
            Y=front-.96+20.12*j/11
            beam((X,Y,-27.25),(x,Y,-17.6),.071 if j not in (0,11) else .198,'lead',6)
        for j in range(4):
            Y=y-6.82+4.58*j
            X1=x+4.53*sign
            box((X1,Y,-24.3),(1.22,1.31,2.33),'stone2')
            box((X1+.61*sign,Y,-24.24),(.09,.82,1.34),'glass')
            box((X1+.69*sign,Y,-24.24),(.073,.065,1.34),'ashlar')
            cone((X1,Y,-22.13),1.29,0.,2.22,'slate2',4,pi/4)
    box((x,y,-17.57),(.36,20.48,.29),'lead')
    for Y in (front-.68,back+.68):
        cone((x,Y,-16.76),.25,.07,2.45,'lead',8)
        cyl((x,Y,-15.92),.165,.24,'bronze',8)
    group('T12_Boathouse_Piers')
    for sign in (-1,1):
        X=x+3.48*sign
        box((X,y-1.72,-35.68),(1.81,21.44,.37),'wood')
        for j in range(49):
            box((X,y-12.31+.435*j,-35.46),(1.89,.419,.098),'oak' if j%3 else 'wood')
        for j in range(9):
            Y=y-12.17+j*2.55
            cyl((X-.8*sign,Y,-36.05),.169,3.27,'wood',9)
            cyl((X-.8*sign,Y,-34.74),.19,.186,'iron',9)
        for j in range(3):
            cyl((X+.67*sign,y-12.18+1.52*j,-36.2),.17,3.66,'wood',9)
        _lantern(X+.67*sign,y-12.18,-34.36)
    for j in range(14):
        box((x,y+6.22+j*.286,-35.48),(5.13,.275,.23),'oak')
    box((x,-81.81,-35.62),(4.23,5.66,.34),'stone2')
    for i in (-1,1):
        box((x+1.65*i,-82.66,-36.7),(.8,4.79,4.92),'stone')
        box((x+1.65*i,-82.66,-34.29),(.97,4.81,.24),'ashlar')

    # West launch landing. Keep the arch clear and lower the boarding edge to +509 mm.
    xx=-78.48
    for j in range(6):
        y=-104.92-(j+.5)*.34
        h=-35.411-.18*(j+1)
        box((xx,y,h-.083),(1.764,.338,.166),'oak')
        box((xx,y+.152,h-.118),(1.694,.025,.233),'wood')
        for side in [-1,1]:
            cyl((xx+side*.654,y,h+.001),.019,.004,'iron',9)
            if j in (0,3,5):
                cyl((xx+side*.81,y,h+.446),.062,1.27,'walnut',12)
                cyl((xx+side*.81,y,h+1.02),.075,.057,'bronze',12)
    for side in [-1,1]:
        a=xx+side*.81
        for z,w in [(.99,.05),(.53,.035),(-.23,.113)]:
            beam((a,-105.09,-35.591+z),(a,-106.79,-36.491+z),w,'wood',10)
    for j in range(21):
        y=-106.96-(j+.5)*.26
        box((xx,y,-36.55),(2.42,.255,.118),'oak' if j%5 else 'wood')
        for side in [-1,1]:cyl((xx+.882*side,y,-36.489),.015,.005,'iron',7)
    for side in [-1,1]:
        a=xx+.952*side
        box((a,-109.69,-36.733),(.281,5.53,.264),'wood')
        for y in (-107.25,-109.64,-112.09):
            cyl((a,y,-37.684),.13,3.072,'wood',12)
            cyl((a,y,-36.216),.14,.062,'iron',12)
            beam((a,y-.218,-36.197),(a,y+.218,-36.197),.049,'iron')
    for y in [-107.25,-109.64,-112.09]:
        box((xx,y,-36.965),(2.31,.307,.255),'wood')

def build():
    group('T01_Lake')
    mesh([(-4800,-4800,WATER),(4800,-4800,WATER),(4800,4800,WATER),(-4800,4800,WATER)],[(0,1,2,3)],'lake')
    _forest(_highlands())
    for land,west in ((WEST,True),(EAST,False)):
        _cliffs(land,west)
        _outcrops(land,west)
    _scree()
    _stairs()
    _walls()
    _boathouse()
