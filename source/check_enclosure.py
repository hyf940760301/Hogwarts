"""Read-only validation of School.blend. Blender 5.3, world coordinates in metres.
blender -b School.blend --python-exit-code 1 -P source/check_enclosure.py -- reference/enclosure.md --strict
"""
from pathlib import Path
from collections import defaultdict
import math, sys
import numpy as np
from mathutils.bvhtree import BVHTree
import bpy

# Exclude all movable furniture and both dressing states. A wardrobe or curtain
# cannot count as a wall. Include stair structure and the walls shared by rooms.
SHELL=set('R01 R02 R03 R04 R19 S01 S02 S03 S04 S05 S06 S07 S09 S12 S13 S14 S20 U01 U02 U10 U11'.split())
# (label, x, y, finished height, rotation). The test covers an opening's
# central 2.4 m across a band extending 0.4 m on each side of its centreline.
DOORS=[('东教室',7,0,0,1),('西教室',-7,0,0,1),('公共室',0,8,5.4,0),
       ('宿舍',0,22,5.4,0)]
ROUTES={
 '首层东西轴': [(-22,0,0),(22,0,0)],
 '西梯与平台': [(0,-7.16,0),(0,0,0),(-5.72,0,0),(-5.72,1.29,0),(-5.72,5.94,3.06),
             (-5.72,6.89,3.06),(-4.72,6.89,3.06),(-1.17,6.89,5.4),(0,6.89,5.4)],
 '公共室和宿舍': [(0,6.89,5.4),(0,8,5.4),(0,15,5.4),(0,22,5.4),(0,27.04,5.4),(0,28.33,5.4)],
 '高廊': [(5.70,1.42,7.92),(5.70,-6.78,7.92),(-5.70,-6.78,7.92),(-5.70,1.42,7.92)],
 '局部视点':[(16,0,0),(-16,0,0),(0,0,0),(0,15,5.4),(0,27.04,5.4),
            (1.83,15,5.4),(-2.42,15,5.4),(.12,22.79,5.4),(-.42,26.52,5.4),
            (11.81,3.5,0),(19.69,-3.72,0),(-8.3,0,0),(0,-6.57,0)]}
N=8192
RANGE=100.
EPS=.00005

def arr(rows,name,kind):
    data=np.empty((len(rows),3),dtype=kind)
    rows.foreach_get(name,data.ravel())
    return data

def geometry():
    groups=[]
    for ob in bpy.context.scene.objects:
        code=ob.name[:3]
        if ob.type!='MESH' or code not in SHELL:continue
        m=np.asarray(ob.matrix_world,dtype=np.float64)
        v=arr(ob.data.vertices,'co','f') @ m[:3,:3].T+m[:3,3]
        v*=bpy.context.scene.unit_settings.scale_length
        faces=arr(ob.data.loop_triangles,'vertices',np.int32)
        groups.append((code,v,faces))
    required={'R01','S01','U01','U10','S20'}
    missing=required-{k for k,_,_ in groups}
    if missing:raise ValueError('Missing School groups: '+str(missing))
    return groups

def build(groups,west=False):
    vs=[];fs=[]
    for k,v,f in groups:
        if west and k=='S20':
            v=v.copy();v[:,0]*=-1;v[:,1]=2.84-v[:,1]
        fs.extend((f+len(vs)).tolist())
        vs.extend(v.tolist())
    return BVHTree.FromPolygons(vs,fs,all_triangles=True)

def sample(path,step=1.45):
    points=[path[0]]
    for a,b in zip(path,path[1:]):
        n=math.ceil(math.dist(a,b)/step)
        for j in range(1,n+1):
            points.append(tuple((v-u)*j/n+u for u,v in zip(a,b)))
    return points

def directions():
    # Equal-area spherical sampling plus exact up, down and cardinal probes.
    for i in range(N):
        z=2*(i+.5)/N-1
        r=math.sqrt(1-z*z);theta=i*math.pi*(3-math.sqrt(5))
        yield (r*math.cos(theta),r*math.sin(theta),z)
    for s in (-1,1):
        yield (s,0,0);yield (0,s,0);yield (0,0,s)

def scan(tree,points,rays):
    misses=0;examples=[]
    for x,y,z in points:
        eye=(x,y,z+1.63)
        count=0;first=None
        for ray in rays:
            if tree.ray_cast(eye,ray,RANGE)[0] is None:
                count+=1
                if first is None:first=ray
        if count:
            misses+=count
            examples.append((eye,first,count))
    return misses,examples

def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def clip(subject,mask):
    # Convex polygon intersection, CCW. Area is computed from projected
    # upward-facing triangles, including pairs within the same Blender mesh.
    for a,b in zip(mask[-1:]+mask[:-1],mask):
        if not subject:return []
        out=[];p=subject[-1];h=cross(a,b,p)
        for q in subject:
            t=cross(a,b,q)
            if (h<0)!=(t<0):
                k=h/(h-t)
                out.append((p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k))
            if t>=0:out.append(q)
            p=q;h=t
        subject=out
    return subject

def area(poly):
    return abs(sum(cross(poly[0],poly[i-1],poly[i]) for i in range(2,len(poly))))*.5

def overlap(groups,door):
    name,x,y,z,rot=door
    dx,dy=(.4,1.2) if rot else (1.2,.4)
    mask=[(x-dx,y-dy),(x+dx,y-dy),(x+dx,y+dy),(x-dx,y+dy)]
    candidates=[]
    for code,v,f in groups:
        keep=(abs(v[:,2]-z)<EPS)&(abs(v[:,0]-x)<15)&(abs(v[:,1]-y)<20)
        tris=v[f[keep[f].all(axis=1)]]
        for tri in tris:
            p=tri[:,:2].tolist()
            if cross(*p)<=0:continue
            q=clip(p,mask)
            if area(q)>1.e-10:candidates.append((code,q,tri[:,2].mean()))
    sums=defaultdict(float)
    for i,(a,u,h) in enumerate(candidates):
        for b,v,k in candidates[:i]:
            if abs(h-k)>EPS:continue
            common=area(clip(u,v))
            if common>1.e-9:sums[' × '.join(sorted((a,b)))]+=common
    return sums

def threshold(tree,door):
    name,x,y,z,rot=door
    void=0;blocked=0;flank=0;low=high=0.
    for a in np.linspace(-1.13,1.13,31):
        for b in np.linspace(-.395,.395,53):
            u,v=(b,a) if rot else (a,b)
            origin=(float(x+u),float(y+v),z+1.63)
            floor=tree.ray_cast(origin,(0,0,-1),2.)
            obstacle=tree.ray_cast(origin,(0,0,1),.47)[0] is not None
            if floor[0] is None:void+=1
            else:
                delta=floor[0][2]-z
                if delta<=.04:low=min(low,delta);high=max(high,delta)
                if delta<-.04:void+=1
                if delta>.04:obstacle=True
            if obstacle:
                if abs(a)<=.75:blocked+=1
                else:flank+=1
    extents=[]
    for s in (-1,1):
        direction=(0,s,0) if rot else (s,0,0)
        distances=[]
        for b in np.linspace(-.395,.395,53):
            u,v=(b,0) if rot else (0,b)
            for h in (.08,.30,.56,.94,1.04,1.26,1.63,2.08):
                d=tree.ray_cast((float(x+u),float(y+v),z+h),direction,4.)[3]
                if d is not None:distances.append(d)
        extents.append(f'{min(distances):.4f}' if distances else '>4')
    return void,blocked,low,high,flank,' / '.join(extents)

def xyz(p):return ' / '.join(f'{v:.5f}' for v in p)

def run():
    groups=geometry();rays=list(directions())
    records=[];issues=[];doors=[];total=bad=0
    for west in (False,True):
        tree=build(groups,west)
        mode='西' if west else '东'
        routes=dict(ROUTES)
        s=-1 if west else 1
        routes['活动梯']=[(0,6.89,5.4),(0,1.42,5.4),(s*1.06,1.42,5.4),(s*4.71,1.42,7.92),(s*5.7,1.42,7.92)]
        for key,path in routes.items():
            points=path if key=='局部视点' else sample(path)
            n,examples=scan(tree,points,rays)
            total+=len(points)*len(rays);bad+=n
            records.append(f'| {mode} | {key} | {len(points)} | {len(points)*len(rays):,} | {n:,} |')
            for p,d,count in examples[:3]:
                issues.append(f'| {mode} | {key} | {xyz(p)} | {xyz(d)} | {count:,} |')
        if not west:
            for door in DOORS:
                sums=overlap(groups,door)
                void,blocked,low,high,flank,extents=threshold(tree,door)
                parts='、'.join(f'{pair} {a:.6f}' for pair,a in sorted(sums.items()) if a>=1.e-6)
                bad+=void+blocked+bool(parts)
                doors.append(f'| {door[0]} | {xyz(door[1:4])} | {low*1000:+.1f} ～ {high*1000:+.1f} | {extents} | {void} | {blocked} | {flank} | {parts or "—"} |')
        del tree
    lines=['# 教学与生活区 · 围护和门槛回归检查','',
           f'**{"需要复核" if bad else "通过抽样检查"}**　`{Path(bpy.data.filepath).name}`，Blender {bpy.app.version_string}。共发射 {total:,} 条全向射线。','',
           '## 门槛与完成面','',
           '单位为米，Z 轴向上。每扇门在中心线前后 0.40 米、横向各 1.20 米范围内裁切向上三角面。标高与名义完成面偏差不超过 0.05 毫米的面两两求交，列出重叠面积达到 1 平方毫米的组对。三面重叠按三对分别计量。','',
           '在开口横向各 1.13 米、纵向各 0.395 米范围取 31 × 53 个点，从标高上方 1.63 米向下查空缺，低于完成面超过 40 毫米计为落差异常。向上检查至 2.10 米，高出完成面超过 40 毫米或净高不足计为受阻。中间 1.50 米为通行检查区，外侧栏杆与端柱另列，外侧遮挡不影响判定。相对地坪只统计地面读数。两侧距离从中线向横轴负向和正向量取，在 53 个截面的 8 个不同高度各取最小值。','',
           '| 门口 | 中心 X / Y / Z | 相对地坪 mm | 中线至两侧 m | 缺面或落差 | 中间受阻 | 两侧受阻 | 共面组对和面积 m² |','|---|---|---:|---:|---:|---:|---:|---|',*doors,'',
           '## 围护检查','',
           f'房间中心、门前和步行路线设眼点，沿线间距不超过 1.45 米，眼高 1.63 米。每点发射 {N:,} 条等面积球面方向和 6 条轴向射线，100 米内未遇建筑面记为穿空。活动梯分别朝东和朝西。','',
           '| 梯向 | 路段 | 眼点 | 射线 | 穿空 |','|---|---|---:|---:|---:|',*records,'']
    if issues:lines+=['每个路段最多给出三个复现眼点和首条未命中方向。','',
                      '| 梯向 | 路段 | 光心 X / Y / Z | 方向 X / Y / Z | 该点穿空数 |','|---|---|---|---|---:|',*issues,'']
    lines+=['计入建筑分组 '+ '、'.join(sorted({k for k,_,_ in groups}))+'。排除家具、两套可切换陈设和灯具，防止遮挡掩盖缺口。玻璃按双面实体处理。','',
            '这项检查无法排除所有细小裂隙、背面剔除、透明材质或运行时裁切造成的漏空。门槛只测指定标高附近的朝上面，其他墙角与饰面未逐面检查。','',
            '从工程目录复测。严格模式检测到穿空、门口障碍或共面重叠时返回失败。','',
            '```sh','blender -b School.blend --python-exit-code 1 -P source/check_enclosure.py -- reference/enclosure.md --strict','```','']
    return '\n'.join(lines),bad

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    report,bad=run()
    paths=[a for a in args if a!='--strict']
    if paths:
        p=Path(paths[0])
        if p.suffix.lower()!='.md' or p.is_symlink():raise ValueError('Choose a Markdown report path')
        p.write_text(report,encoding='utf-8')
        print(p, 'FAIL' if bad else 'PASS')
    else:print(report)
    if bad and '--strict' in args:raise RuntimeError('Check enclosure report')
