"""Scene construction primitives. Right-handed metric system, Z up. No Blender dependency."""
import math
from math import *
parts = {}
_current=None

def group(name):
    global _current
    _current = parts.setdefault(name, ([],[],[]))
    return name

def mesh(verts, faces, mat):
    v,f,m=_current
    off=len(v)
    v.extend(verts)
    start=len(f)
    f.extend([tuple(k+off for k in p) for p in faces])
    if isinstance(mat,str): m.extend([mat]*(len(f)-start))
    else:
        m.extend(mat)
        if len(m)!=len(f): raise ValueError('material count mismatch')

def box(p,size,mat,rot=0):
    x,y,z=p
    a,b,c=(v*.5 for v in size)
    u,v=cos(rot),sin(rot)
    mesh([(x+i*u-j*v,y+i*v+j*u,z+k) for k in (-c,c) for i,j in [(-a,-b),(a,-b),(a,b),(-a,b)]],
         [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)

def _frustum(p,q,r,s,mat,n,rot):
    dx,dy,dz=(b-a for a,b in zip(p,q))
    h=hypot(dx,dy)
    d=hypot(h,dz)
    if d<1e-8 or max(r,s)<1e-8: return
    if h<1e-8:
        u=(1.,0.,0.)
        v=(0.,1. if dz>0 else -1.,0.)
    else:
        u=(-dy/h,dx/h,0.)
        v=(-dz*dx/(h*d),-dz*dy/(h*d),h/d)
    circle=[]
    for i in range(n):
        a=i*tau/n+rot; c,t=cos(a),sin(a)
        circle.append((c*u[0]+t*v[0],c*u[1]+t*v[1],c*u[2]+t*v[2]))
    def ring(o,rad):
        x,y,z=o
        return [(x+rad*i,y+rad*j,z+rad*k) for i,j,k in circle] if rad>0 else [o]
    vv=ring(p,r)+ring(q,s)
    ff=[]
    if r>0: ff.append(tuple(reversed(range(n))))
    if s>0: ff.append(tuple(range(len(vv)-n,len(vv))))
    for i in range(n):
        j=(i+1)%n
        ff.append((i,j,n+j,n+i) if min(r,s)>0 else (i,j,n) if r>0 else (0,j+1,i+1))
    mesh(vv,ff,mat)

def cone(p,r1,r2,h,mat,n=16,rot=0):
    x,y,z=p
    _frustum((x,y,z-h*.5),(x,y,z+h*.5),r1,r2,mat,n,rot)

def cyl(p,r,h,mat,n=16,rot=0):
    cone(p,r,r,h,mat,n,rot)

def beam(p,q,r,mat,n=8):
    _frustum(p,q,r,r,mat,n,0.)

def stats():
    return {key:(len(v),len(f),sum(len(x)-2 for x in f)) for key,(v,f,m) in parts.items()}
