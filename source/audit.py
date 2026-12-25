"""Read-only, metre-space survey of either Blender master. Blender 5.3.

blender -b HBP_Study.blend --python-exit-code 1 -P source/audit.py -- reference/scale-campus.md
blender -b School.blend --python-exit-code 1 -P source/audit.py -- reference/scale-school.md
"""
import sys
import math
import json
from collections import defaultdict
from pathlib import Path
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

def arr(seq, key, n=1, dtype=np.float32):
    a = np.empty(len(seq)*n, dtype)
    seq.foreach_get(key, a)
    return a.reshape(-1,n) if n>1 else a

def vec(x):
    return ' / '.join(f'{v if abs(v) > .00049 else 0:.3f}' for v in x)

def nbad(x):
    return x.size - np.count_nonzero(np.isfinite(x))

def issue(o, label):
    issues.append((o.name, label))

def matrix(o):
    m = np.asarray(o.matrix_world, np.float64)
    if nbad(m):
        issue(o, '世界矩阵含非有限值')
        return None
    basis = m[:3,:3]
    scale = np.linalg.norm(basis, axis=0)
    det = np.linalg.det(basis)
    if abs(det) < 1.e-9 or min(scale) < 1.e-7:
        issue(o, '奇异矩阵')
        return None
    if det < 0:
        issue(o, '负行列式，检查镜像与法向')
    if not np.allclose(m[3], (0,0,0,1), atol=1.e-6):
        issue(o, '非仿射矩阵')
    if np.max(abs(scale-1)) > .0001:
        issue(o, '物体变换含缩放 ' + vec(scale))
    if np.max(abs((basis/scale).T @ (basis/scale)-np.eye(3))) > .0001:
        issue(o, '世界矩阵含剪切')
    return m

def optics(o):
    c=o.data
    m=world[o.name]
    if m is None: return
    direction=-m[:3,2]/np.linalg.norm(m[:3,2])
    pos=m[:3,3]*unit
    tag=str(o.get('station',o.name))
    optics=np.array([c.lens, c.sensor_width, c.sensor_height, c.clip_start, c.clip_end])
    if nbad(optics) or min(optics)<=0 or c.clip_end<=c.clip_start:
        issue(o,'相机焦距、传感器或裁切范围无效')
        return
    if c.type!='PERSP':
        issue(o,'非透视机位，跳过视角计算')
        return
    frame=np.asarray(c.view_frame(scene=scene))
    angle=np.degrees(np.arctan2(frame[:,:2], -frame[:,2,None]))
    h,v=np.ptp(angle,axis=0)
    target=o.get('scout_target')
    if target is not None:
        ray=np.asarray(target)*unit-pos
        if nbad(ray) or np.linalg.norm(ray)<1.e-7:
            issue(o,'勘景目标坐标异常')
        elif np.dot(ray / np.linalg.norm(ray),direction)<math.cos(math.radians(.01)):
            issue(o,'光轴偏离保存的目标点超过 0.01°')
    cams[tag]=dict(name=o.name, pos=pos, direction=direction, lens=c.lens,
                   width=c.sensor_width, h=h,v=v,
                   near=c.clip_start*unit,far=c.clip_end*unit,
                   pitch=math.degrees(math.asin(np.clip(direction[2],-1,1))),
                   down=None,front=None,clear=None)

def visible(code,tag):
    if code.startswith('D'): return tag=='Practice'
    if code in {f'U{i:02}' for i in range(13,20)}:return tag!='Practice'
    return True

def update_hits(tree,code):
    for tag,cam in cams.items():
        if not visible(code,tag):continue
        p=cam['pos'].tolist()
        for kind,axis in [('down',(0,0,-1)),('front',cam['direction'].tolist()),('clear',None)]:
            cap=cam[kind][0]+.002 if cam[kind] else 30000
            hit=tree.find_nearest(p,cap) if axis is None else tree.ray_cast(p,axis,cap)
            if hit is None or hit[0] is None:continue
            d=hit[3]
            if cam[kind] is None or d<cam[kind][0]:
                cam[kind]=(d,code)

def measure(o):
    g=o.data
    name=o.name
    k=name.split('_')[0]
    v=arr(g.vertices,'co',3)
    n=arr(g.polygons,'normal',3)
    normals=arr(g.vertices,'normal',3)
    uvbad=sum(nbad(arr(layer.data,'uv',2)) for layer in g.uv_layers)
    bad=nbad(v)+nbad(n)+nbad(normals)+uvbad
    if bad:issue(o,f'坐标、法线或 UV 含 {bad} 个非有限分量')
    mat=arr(g.polygons,'material_index',dtype=np.int32)
    slots=[s.material.name.removeprefix('HBP / ') if s.material else '空槽' for s in o.material_slots]
    used=[slots[i] if 0<=i<len(slots) else '索引越界' for i in np.unique(mat)]
    if '空槽' in used or '索引越界' in used:issue(o,'缺少有效材质绑定')
    if o.modifiers:issue(o,'含修改器，表中仅量取基础网格')
    tri=len(g.loop_triangles)
    rows[name]=dict(code=k, v=len(v), faces=len(g.polygons), tri=tri, mats=used,
                     lo=None,hi=None,span=None,bad=bad)
    if not len(v) or not tri:
        issue(o,'空网格或无三角形')
        return
    if world[name] is None or nbad(v):return
    m=world[name]
    v=(v @ m[:3,:3].T + m[:3,3])*unit
    if nbad(v):issue(o,'变换后坐标非有限');return
    lo=v.min(axis=0);hi=v.max(axis=0)
    rows[name].update(lo=lo,hi=hi,span=hi-lo)
    bounds[k]=(lo,hi,hi-lo)
    indices=arr(g.loop_triangles,'vertices',3,np.int32)
    if indices.min()<0 or indices.max()>=len(v):
        issue(o,'三角形顶点索引越界')
        return
    tree=BVHTree.FromPolygons(v.tolist(),indices.tolist(),all_triangles=True)
    update_hits(tree,k)
    if k in probes:
        for key,p,axis in probes[k]:
            res=tree.ray_cast(p,axis,200)
            if res[0] is not None:
                hits[key]=np.array(res[0])
    if k=='C05':
        # Measure in the local cross section of the viaduct, not the world AABB.
        axis=np.array((57.,13.,0.));axis/=np.linalg.norm(axis)
        normal=np.array([-axis[1],axis[0],0.])
        deck=v[np.isclose(v[:,2],.065,atol=.002)]
        if len(deck):
            hits['bridge']=np.array([np.ptp(deck@axis),np.ptp(deck@normal)])
    if k=='A07':
        planks=[i for i,s in enumerate(slots) if s in ('oak','walnut','wood')]
        keep=np.isin(mat,planks)
        vi=arr(g.loops,'vertex_index',dtype=np.int32)
        a=v[vi[np.repeat(keep,arr(g.polygons,'loop_total',dtype=np.int32))]]
        a=a[np.isclose(a[:,2],66.,rtol=0,atol=.0001)]
        r=np.linalg.norm(a[:,:2]-np.array([42.75,17.75]),axis=1)
        if len(r):hits['deck']=r.max()*2
    if k=='Q02':
        stripe=v[np.isclose(v[:,2],5.029,atol=.0002)]
        if len(stripe):
            axes=[]
            for i in (0,1):
                coords=np.unique(np.round(stripe[np.isclose(stripe[:,1-i],(-284.,255.)[1-i],atol=.001),i],4))
                if len(coords)==4:axes.append(coords[2:].mean()-coords[:2].mean())
            if len(axes)==2:hits['pitch']=axes
    if k=='R13':
        a=v[v[:,1]<27.04]
        if len(a):
            axes=np.array([[-1,1,0],[-1,-1,0],[0,0,math.sqrt(2)]])/math.sqrt(2)
            hits['bed_extent']=np.ptp(a@axes,axis=0)
    if k=='A02':
        f=v[(v[:,1]>28.11)&(abs(v[:,0]-47)<.48)&(v[:,2]<56)]
        if len(f):
            z=np.unique(np.round(f[:,2],3))
            bases=z[np.r_[True,np.diff(z)>.7]]
            hits['lancet_rows']=bases

def probe(code,key,origin,axis):
    probes[code].append((key,origin,axis))

def set_probes():
    for k,key,x,y,z in [('H01','floor',-60.24,-37,1.5),('H08','desk',-60.14,-38.52,.82),
                        ('H08','bench',-60.28,-38.01,.601),('A07','low',41.6,16.86,63),
                        ('A07','upper',41.6,16.86,67),('T12','pier',-71.5,-99.49,-32),('T12','boarding',-78.48,-110.22,-33),
                        ('U05','work',14.48,1.46,1.03),('U05','stool',14.374,2.527,.73),
                        ('C05','paving',1.5,-22.5,2),('R01','oak',.091,16.037,7),
                        ('S01','ground',.13,-5,2),('S04','landing',0,6.6,6.2),
                        ('R12','reading',3.61,15.3,6.28),('R13','bed',-2.595,24.70,7.4),
                        ('R09','chair',-3.94,16.32,6),('U01','u1',16,.11,1),
                        ('U10','u2',-16,.11,1)]:
        probe(k,key,(x,y,z),(0,0,-1))
    for k,y in [('R02',8.14),('R02',22.)]:
        for i,v in enumerate([(-1,0,0),(1,0,0),(0,0,1)]):probe(k,f'door{y}_{i}',(0,y,6.5),v)
    for i,v in enumerate([(0,-1,0),(0,1,0),(0,0,1)]):probe('C01',f'hall{i}',(-43.43,-37,1.31),v)
    for i,v in enumerate([(-1,0,0),(1,0,0),(0,0,1)]):probe('T10',f'boat{i}',(-75,-101.5,-36),v)

def val(key):
    return hits[key][2] if key in hits else math.nan

def width(a,b):
    return np.linalg.norm(hits[a]-hits[b]) if a in hits and b in hits else math.nan

def fmt(n):
    return f'{n:.3f}' if np.isfinite(n) else '未命中'

def campus_notes():
    def z(k):return bounds[k][1][2]
    def span(k,i):return bounds[k][2][i]
    fig=[]
    def add(label,values,note):fig.append((label,values,note))
    if all(k in bounds for k in ['C06','C07','C12','A02']):
        add('西侧立面与窄窗',f'C06 主楼梯圆塔组宽 {span("C06",0):.2f}，C07 尖顶 Z {z("C07"):.2f}。C12 南楼组长 {span("C12",0):.2f}。',
            '对照 castle.py 与 tower.py，C12 主檐 24.19，四层节奏约 6.05，底层成对窗单宽约 0.83、高约 3.27。A02 北面窄窗约 0.49 × 1.35、层距 2.94。两组是外立面的分格，不能据此反推室内净高或通行。')
    if 'bridge' in hits and 'C05' in bounds:
        l,w=hits['bridge']
        add('高架桥',f'C05 沿桥面 {l:.2f} × {w:.2f}，铺面 Z {fmt(val("paving"))}。栏顶高出铺面 {fmt(z("C05")-val("paving"))}。',
            '七跨轴线长约 58.46，中心距约 8.35。边沿有凸出的柱墩和栏杆，铺面宽度大于行人净宽。不要把斜桥的世界包围盒宽度当作桥面宽度。')
    if 'pitch' in hits and 'Q03' in bounds:
        a,b=hits['pitch']
        add('球场',f'Q02 外场线中轴 {a:.3f} × {b:.3f}，含线宽的外框 {span("Q02",0):.3f} × {span("Q02",1):.3f}。西端门顶 Z {z("Q03"):.3f}。',
            '按场线内外缘平均，椭圆长短轴之比约 2.78。外围跑道、看台和进场道不计入比赛区域。18 号为离地空中机位。')
    if all(k in bounds for k in ['A06','A09','A10']):
        add('天文塔',f'A06 塔尖 Z {z("A06"):.2f}。A07 上层和下层取样 Z {fmt(val("upper"))} / {fmt(val("low"))}，上层铺板外径约 {fmt(hits.get("deck",math.nan))}。',
            f'A09、A10 仪器组横跨 {span("A09",0):.2f} / {span("A10",0):.2f}。台阶的设计层差 3.65，21 升、20 踏，单升约 0.174、进深约 0.273。仪器、梁柱和中洞占用净空间。')
    if all(k in bounds for k in ['H01','H08','H09','H14']):
        gap=bounds['H09'][0][1]-bounds['H08'][1][1]
        add('大礼堂',f'H01 铺石 {span("H01",0):.3f} × {span("H01",1):.3f}。两排内侧桌凳组包围盒间距 {gap:.3f}，桌高 {fmt(val("desk")-val("floor"))}，凳高 {fmt(val("bench")-val("floor"))}。',
            '与名义内墙尺寸 36.576 × 12.192 相差约一厘米，铺石留缝可解释该差值。桌凳差高约 0.30，中心通道允许并行构图。H14 为悬烛，不能用其最低点判断屋架净高。')
        add('礼堂开口',f'C01 东门砌体取样宽 {fmt(width("hall0","hall1"))}，拱顶高出铺石 {fmt(val("hall2")-val("floor"))}。',
            '按建模脚本换算，长边窗洞约 2.80 × 7.38，底高 3.28，尖高 10.66。西窗约 6.10 × 12.30。数值含石质分隔，玻璃单片更窄。')
    if all(k in bounds for k in ['T01','T10','T11','T12']):
        lake=z('T01')
        add('船屋',f'T10 南洞宽 {fmt(width("boat0","boat1"))}，洞顶距水面 {fmt(val("boat2")-lake)}。上栈板高出湖面 {fmt(val("pier")-lake)}，下平台高出湖面 {fmt(val("boarding")-lake)}，顶饰高出水面 {z("T11")-lake:.2f}。',
            '开口宽度按两侧砌体之间计算。横向栈道和系缆桩侵入两侧，不能用门洞宽度作航道净宽。西栈道增设六级下行木阶和低位登船台。水位为布景固定值。')
        if all(k in bounds for k in ['T02','T04','T05']):
            add('湖面与远山',f'T01 湖面 Z {lake:.2f}，两处崖顶 Z {z("T04"):.2f} / {z("T05"):.2f}，T02 最高点 Z {z("T02"):.2f}。',
                '水面面片宽 9.6 千米，是远景的覆盖范围。峰值含背景山体。校园临水处高差约 37 米，不能按全景世界框自动设置近景移动速度或镜头距离。')
    return fig

def wing_notes():
    items=[]
    if 'R01' in bounds and 'S04' in bounds:
        items.append(('楼梯衔接',f'下层 Z {fmt(val("ground"))}，上层平台 Z {fmt(val("landing"))}，公共室地坪 Z {fmt(val("oak"))}。',
                      '高差取完成面。厚毯和门槛另算。活动梯按工程文件内保存的姿态测量。'))
    for y in (8.14,22.):
        key='door'+str(y)+'_'
        if key+'0' in hits:
            items.append((f'R02 门洞 Y={y:g}',f'取样宽 {fmt(width(key+"0",key+"1"))}，中轴净高 {fmt(val(key+"2")-val("oak"))}。',
                          '沿门洞中轴测量，宽度取 Z=6.50 两侧首个交点。'))
    if 'R12' in bounds and 'R13' in bounds:
        items.append(('家具',f'书桌 {fmt(val("reading")-val("oak"))}，扶手椅座面 {fmt(val("chair")-val("oak"))}，床面 {fmt(val("bed")-val("oak"))}。',
                      '相对木地板，从单点向下取样。软包、床品与书本会影响读数。未命中表示该处几何已移动或无遮挡。'))
    if 'bed_extent' in hits:
        items.append(('四柱床',f'西南床含帷幔长、宽、高 {vec(hits["bed_extent"])}。', '沿床身局部轴向测量，包括外翻帘边、球饰与床柱。house.py 中床架主体长 2.053、宽 1.193。R13 和 R14 各自包含多床，不应用整组尺度判断单床大小。'))
    if 'U01' in bounds and 'U10' in bounds:
        items.append(('学生操作台', f'台面 {fmt(val("work"))}，凳面 {fmt(val("stool"))}。','操作侧桌沿至坩埚轴线 0.395，中央通道宽 2.450，数值来自 classes.py 的几何布置。'))
        items.append(('教室',f'东室 Z {fmt(val("u1"))}，西室 Z {fmt(val("u2"))}。',
                      '两种西室布置共用基础地面，几何汇总同时计入两种状态。机位射线分开计算。'))
    return items

def report():
    p=[]
    def paragraph(line=''):
        p.extend([line,''])
    def table(titles,rows):
        def cells(row):
            return '| ' + ' | '.join(str(x).replace('|','\\|') for x in row) + ' |'
        p.extend([cells(titles),cells(['---']*len(titles))])
        p.extend(cells(row) for row in rows)
        p.append('')
    base=Path(bpy.data.filepath)
    wing='R01' in bounds
    label='教学与生活区' if wing else '校园主场景'
    fn='scale-school.md' if wing else 'scale-campus.md'
    meta=base.parent/'assets'/'survey.json'
    titles={}
    if not wing and meta.exists():
        titles={i['id']:i['title'] for i in json.loads(meta.read_text())['cameras']}
    names={'C':'建筑','T':'地形与船屋','H':'礼堂内装','A':'天文塔','Q':'球场',
           'U':'教室与仓储','R':'公共室和宿舍','D':'练习布置','S':'楼梯大厅'}
    totals=defaultdict(lambda:np.zeros(4,dtype=np.int64))
    mats=set()
    for row in rows.values():
        totals[row['code'][0]] += (1,row['v'],row['faces'],row['tri'])
        mats.update(row['mats'])
    summary=sum(totals.values(),start=np.zeros(4,dtype=np.int64))
    paragraph('# '+label+' · 米制与镜头核查')
    paragraph(f'`{base.name}` 共 **{len(rows)} 个网格、{len(cams)} 个透视机位、{summary[3]:,} 个三角形**，使用 {len(mats)} 种材质。Blender {bpy.app.version_string}，单位制 {scene.unit_settings.system}，每单位 {unit:g} 米，世界 Z 轴向上。')
    paragraph(f'核对 {len(world)} 个场景对象的世界矩阵。网格坐标、顶点与面法线、UV 中共有 **{sum(r["bad"] for r in rows.values()):,} 个非有限分量**。几何、矩阵与相机参数触发 {len(issues)} 项复核。')
    if issues:table(('对象','复核项'),issues)
    paragraph('## 比例取样')
    paragraph('表中距离、标高与尺寸均以米计。用实际顶点、截面和射线测量，注释中的设计值来自同版建模脚本。[形态与比例依据](sources.md) 解释哪些有公开资料可参照。数值精度只表示模型读数，无法据此推断片场测量精度。')
    table(('部位','工程实测','判读与局限'),wing_notes() if wing else campus_notes())
    paragraph('## 镜头与尺度感')
    r=scene.render
    paragraph(f'按 {r.resolution_x} × {r.resolution_y} 的渲染框计算水平与垂直视角。焦距和传感器宽为毫米，角度为度。俯仰正值朝上。以同一眼点和机身比较取景，焦距越短，纳入的边缘范围越大。贴近家具或墙面会放大前后景的相对大小。')
    wide=[k for k,c in cams.items() if c['h']>=90]
    if wide:paragraph('**水平视角达到 90° 的机位**有 '+ '、'.join(wide)+'。建议保留这些机位作空间交代，评估体量时再用同一高度的 28–35 mm 镜头后退取景。狭窄处可分两张判断，避免单靠画面边缘估计家具宽度。')
    if not wing and all(k in cams and cams[k]['down'] for k in ('10','11')):
        paragraph(f'10 号塔顶回望和 11 号双环细部距下方表面分别为 {cams["10"]["down"][0]:.2f} 与 {cams["11"]["down"][0]:.2f} 米，是抬高的摄影点。切换到步行模式时应重新采样脚底并叠加眼高。06、07、12 号适合参考礼堂常规视线。')
    def shot(k):return k+' '+titles[k] if k in titles else k
    def hit(t):
        return f'{t[1]} · {t[0]:.3f}' if t else '—'
    table(('机位','眼点 X / Y / Z','焦距 / 片宽','水平 / 垂直','俯仰','近裁 / 远裁'),
          [(shot(k),vec(c['pos']),f'{c["lens"]:g} / {c["width"]:g}',f'{c["h"]:.1f} / {c["v"]:.1f}',f'{c["pitch"]:+.1f}',f'{c["near"]:.3f} / {c["far"]:g}') for k,c in cams.items()])
    paragraph('### 眼点附近的实体')
    paragraph('从相机光心向下、沿光轴以及向四周找最近三角面，表内记录分组和距离。下方可能是台阶、栏杆、湖面或陈设。空中机位的向下距离不能视为人眼高度。最近距离小于 0.20 米时提示复核，狭窄室内应额外检查镜头转动后的裁切。')
    def concern(c):
        if c['front'] and c['front'][0]<c['near']:return '近裁内有遮挡'
        if c['clear'] and c['clear'][0]<.2:return '近物'
        if c['front'] and c['front'][0]>c['far']:return '命中在远裁外'
        if c['front'] and c['front'][0]<.5:return '光轴近物'
        return '—'
    table(('机位','向下首面 · 米','光轴首面 · 米','最近表面 · 米','复核'),
          [(shot(k),hit(c['down']),hit(c['front']),hit(c['clear']),concern(c)) for k,c in cams.items()])
    paragraph('## 分组汇总')
    table(('组','网格','顶点','多边形','三角形'),[(k+' '+names.get(k,''),*(f'{v:,}' for v in totals[k])) for k in sorted(totals)]+[('合计',*(f'{v:,}' for v in summary))])
    paragraph('## 网格明细')
    paragraph('列出世界空间轴对齐包围盒的尺寸和最小角坐标。最大角等于最小角加尺寸。组内分散零件、屋尖和地下基座均包含在内。材质按实际面引用统计，统一省略 HBP 前缀。')
    for k in sorted(totals):
        paragraph('### '+k+' · '+names.get(k,''))
        table(('网格','尺寸 X / Y / Z','最小角 X / Y / Z','顶点','多边形','三角形','面材质'),
             [(name,vec(r['span']) if r['span'] is not None else '—',vec(r['lo']) if r['lo'] is not None else '—',f"{r['v']:,}",f"{r['faces']:,}",f"{r['tri']:,}",'、'.join(r['mats'])) for name,r in rows.items() if name[0]==k])
    paragraph('## 复核方法')
    paragraph('在工程目录运行以下命令。脚本只读当前场景原始网格，包含隐藏集合，报告单独写为 Markdown。重新生成会更新指定的报告文件。')
    paragraph(f'```sh\nblender -b {base.name} --python-exit-code 1 -P source/audit.py -- reference/{fn}\n```')
    paragraph('世界矩阵检查覆盖非有限值、非仿射项、奇异、镜像、剪切和偏离 1 超过 0.0001 的轴缩放。单机位抽样只核对射线，未验证整段路径、网格自交、门扇开启、完整画面遮挡或影视镜头匹配。表中几何计数以 Blender 母版为准，导出时的局部细分和 UV 拆点会改变网页模型计数。')
    return '\n'.join(p)

if __name__=='__main__':
    scene=bpy.context.scene
    unit=float(scene.unit_settings.scale_length)
    rows={};bounds={};cams={};issues=[];hits={};probes=defaultdict(list)
    objs=sorted(scene.objects,key=lambda o:o.name)
    world={o.name:matrix(o) for o in objs}
    set_probes()
    for o in objs:
        if o.type=='CAMERA':optics(o)
    for o in objs:
        if o.type=='MESH':measure(o)
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    text=report()
    if not args:print(text)
    else:
        path=Path(args[0])
        if path.suffix.lower()!='.md' or path.is_symlink():
            raise ValueError('Select a Markdown report path')
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(text,encoding='utf-8')
        print(path,len(rows),'meshes',len(cams),'stations',len(issues),'flags')
