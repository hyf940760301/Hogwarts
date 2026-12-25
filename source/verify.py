"""Read-only HBP study check. Python 3.8+. Prints Markdown to stdout."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def check(test, message):
    if not test:
        raise ValueError(message)


def parse(blob, flat=True):
    magic, version, length, size, label = struct.unpack_from("<4sIII4s", blob)
    check((magic, version, length, label) == (b"glTF", 2, len(blob), b"JSON"), "GLB header")
    doc = json.loads(blob[20:20+size])
    nbytes, label = struct.unpack_from("<I4s", blob, 20+size)
    check(label == b"BIN\0" and nbytes + 28 + size == length, "BIN header")
    size0 = doc["buffers"][0]["byteLength"]
    check(len(doc["buffers"]) == 1 and 0 <= nbytes-size0 <= 3, "BIN length")
    if flat:
        check(sorted(doc["scenes"][doc["scene"]]["nodes"]) == list(range(len(doc["nodes"])))
          and not any(n.get("children") for n in doc["nodes"]), "Expected project flat root nodes")
    return doc, memoryview(blob)[28+size:28+size+size0]


def values(doc, binary, index, vectors):
    a = item(doc["accessors"],index,"accessor")
    v = item(doc["bufferViews"],a["bufferView"],"bufferView")
    layout = "<fff" if vectors else {5121:"<B", 5123:"<H", 5125:"<I"}[a["componentType"]]
    check((a["type"] == "VEC3" and a["componentType"] == 5126) if vectors else
          a["type"] == "SCALAR", f"Accessor {index} type")
    step = struct.calcsize(layout)
    base = v.get("byteOffset", 0)
    ofs = base + a.get("byteOffset", 0)
    end = ofs + a["count"]*step
    check("sparse" not in a and not a.get("normalized") and v.get("byteStride",step) == step
          and v["buffer"] == 0 and 0 <= base <= ofs < end <= base+v["byteLength"] <= len(binary),
          f"Accessor {index} layout")
    return struct.iter_unpack(layout, binary[ofs:end])


def item(seq, offset, label):
    check(type(offset) == int and 0 <= offset < len(seq), f'{label} index {offset!r}')
    return seq[offset]


def uv_values(doc, binary, index, count):
    a = item(doc['accessors'], index, 'UV accessor')
    view = item(doc['bufferViews'], a['bufferView'], 'UV bufferView')
    check(a['type'] == 'VEC2' and a['count'] == count and 'sparse' not in a,
          f'UV accessor {index} must be a dense VEC2 for each position')
    check(a['componentType'] in (5121,5123,5126), 'Unexpected UV type')
    layout = {5121:'<BB', 5123:'<HH', 5126:'<ff'}[a['componentType']]
    check(bool(a.get('normalized')) == (a['componentType'] != 5126), 'UV normalization')
    size = struct.calcsize(layout)
    step = view.get('byteStride',size)
    start = view.get('byteOffset',0)
    offset = start + a.get('byteOffset',0)
    end = offset + (count - 1) * step + size
    check(view['buffer'] == 0 and step >= size and count>0 and
          0 <= start <= offset < end <= start+view['byteLength'] <= len(binary),
          f'UV bounds {index}')
    if step == size:
        return struct.iter_unpack(layout,binary[offset:end])
    return (struct.unpack_from(layout,binary,i) for i in range(offset,end,step))


def texslots(mat):
    """TextureInfo objects from core PBR slots and glTF material extensions."""
    def visit(block):
        for key,value in block.items():
            if key == 'extras' or not isinstance(value,dict):
                continue
            if key.endswith('Texture'):
                check('index' in value, f'Missing texture index for {key}')
                yield key, value
            else:
                yield from visit(value)
    yield from visit(mat)


def textures(doc,binary,strict=True):
    """Check embedded image boundaries and each material → texture → image chain."""
    images, tex = doc.get('images',[]), doc.get('textures',[])
    check(not any('uri' in b for b in doc['buffers']), 'Unexpected external buffer')
    views=doc['bufferViews']
    seen_images,seen_textures,seen_uv=set(),set(),set()
    required={}
    for j,image in enumerate(images):
        check('uri' not in image, f'Expected embedded image {j}')
        view=item(views,image['bufferView'],'image bufferView')
        i=view.get('byteOffset',0)
        stop=i+view['byteLength']
        check(view['buffer']==0 and 0<=i<stop<=len(binary),f'Image {j} bounds')
        data=binary[i:stop]
        mime=image.get('mimeType')
        good=(mime=='image/jpeg' and data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9') or (
              mime=='image/png' and data[:8]==b'\x89PNG\r\n\x1a\n' and data[-8:-4]==b'IEND') or (
              mime=='image/webp' and data[:4]==b'RIFF' and data[8:12]==b'WEBP')
        check(good,f'Image {j} is missing a valid JPEG, PNG or WebP signature')
    for tx in tex:
        if 'sampler' in tx:
            item(doc.get('samplers',[]),tx['sampler'],'sampler')
        sources = ([tx['source']] if 'source' in tx else []) + [
            ext['source'] for ext in tx.get('extensions',{}).values() if 'source' in ext]
        check(sources,'Texture has no image')
        for source in sources:
            item(images,source,'texture source')
            seen_images.add(source)
    slot_counts={}
    for j,mat in enumerate(doc.get('materials',[])):
        required[j]=set()
        for label,t in texslots(mat):
            item(tex,t['index'],label)
            seen_textures.add(t['index'])
            c=t.get('extensions',{}).get('KHR_texture_transform',{}).get('texCoord',t.get('texCoord',0))
            check(type(c) == int and c>=0,'Invalid UV slot')
            required[j].add('TEXCOORD_'+str(c))
            slot_counts[label]=slot_counts.get(label,0)+1
            if label=='normalTexture':
                check(math.isfinite(t.get('scale',1)), 'Non-finite normal intensity')
    bound = uv_count = 0
    for obj in doc.get('meshes',[]):
        for p in obj['primitives']:
            attrs=p['attributes']
            vcount=item(doc['accessors'],attrs['POSITION'],'position')['count']
            if 'material' in p:
                item(doc.get('materials',[]),p['material'],'material')
                refs=required[p['material']]
                check(refs.issubset(attrs),f"{obj.get('name','Mesh')} needs {sorted(refs)}")
                if refs:bound+=1
            for key,idx in attrs.items():
                if key.startswith('TEXCOORD_') and (idx,vcount) not in seen_uv:
                    check(all(math.isfinite(u) and math.isfinite(v) for u,v in uv_values(doc,binary,idx,vcount)),
                          f'UV accessor {idx} contains non-finite values')
                    seen_uv.add((idx,vcount))
                    uv_count+=vcount
    if strict:
        check(all(slot_counts.get(slot,0)>0 for slot in
                  ('baseColorTexture','metallicRoughnessTexture','normalTexture')),
              'The study requires base, roughness and normal maps')
        check(len(seen_images)==len(images) and len(seen_textures)==len(tex),'Unused image or texture')
        check(bound>0 and uv_count>0,'Missing UV-mapped primitives')
    return dict(images=len(images), textures=len(tex), mapped=bound, uv=uv_count, slots=slot_counts)


def geometry(doc, binary, survey, edited=False):
    mats = doc["materials"]
    names = {m["name"] for m in mats}
    if not edited:
        check(len(names) == len(mats) and names <= set(survey["palette"]), "Material names")
    for m in mats:
        pbr = m.get("pbrMetallicRoughness",{})
        rgba = pbr.get("baseColorFactor", [1]*4)
        check(len(rgba) == 4 and all(0 <= x <= 1 for x in
              [*rgba,pbr.get("metallicFactor",1),pbr.get("roughnessFactor",1)]), m["name"])
    counts, used = {}, set()
    vertices = primitives = 0
    for n in doc["nodes"]:
        if "mesh" not in n:
            continue
        name = n["name"]
        check(name not in counts, name)
        tri = 0
        for p in item(doc["meshes"],n["mesh"],"mesh")["primitives"]:
            check(p.get("mode",4) == 4,name)
            if "material" in p:
                item(mats,p["material"],"material")
                used.add(p["material"])
            elif not edited:
                raise ValueError(f"{name}: missing material")
            att = p["attributes"]
            count = doc["accessors"][att["POSITION"]]["count"]
            for key in ("POSITION","NORMAL"):
                index = att[key]
                check(doc["accessors"][index]["count"] == count, name)
                check(all(math.isfinite(x) and math.isfinite(y) and math.isfinite(z)
                          for x,y,z in values(doc,binary,index,True)), name)
            ni = doc["accessors"][p["indices"]]["count"]
            check(ni % 3 == 0 and all(i < count for i, in values(doc,binary,p["indices"],False)),name)
            tri += ni // 3
            vertices += count
            primitives += 1
        counts[name] = tri
    if not edited:
        check(counts == {k:v[2] for k,v in survey["geometry"].items()}, "Triangle counts by object")
        check(all(any(k.startswith(g) for k in counts) for g in "CAHTQ"), "Missing model group")
    check(len(used) == len(mats), "Unused GLB material")
    return counts, vertices, primitives, sorted(set(survey["palette"])-names)


def rotate(q, axis):
    norm = math.hypot(*q)
    check(abs(norm-1) < 1e-5, "Camera quaternion")
    x,y,z,w = (value/norm for value in q)
    a,b,c = axis
    u,v,r = 2*(y*c-z*b), 2*(z*a-x*c), 2*(x*b-y*a)
    return a+w*u+y*r-z*v, b+w*v+z*u-x*r, c+w*r+x*v-y*u


def yup(p):
    return p[0], p[2], -p[1]


def cameras(doc, survey):
    shots = {c["id"]:c for c in survey["cameras"]}
    nodes = [n for n in doc["nodes"] if "camera" in n]
    check(len(nodes) == len(shots) == len(doc["cameras"]) == len(survey["cameras"]) == 20
          and {n["extras"]["station"] for n in nodes} == set(shots) == {f"{i:02d}" for i in range(1,21)}
          and {n["camera"] for n in nodes} == set(range(20)), "Camera IDs")
    results = []
    for n in nodes:
        sid = n["extras"]["station"]
        c = shots[sid]
        camera = doc["cameras"][n["camera"]]
        check("matrix" not in n and "scale" not in n and camera["type"] == "perspective", sid)
        p = camera["perspective"]
        check(abs(p["aspectRatio"]-16/9) < 1e-6 and 0 < p["yfov"] < math.pi
              and 0 < p["znear"] < p["zfar"], sid)
        focal = 18 / (p["aspectRatio"] * math.tan(p["yfov"]/2))
        eye, target = yup(c["eye"]), yup(c["at"])
        length = math.dist(eye,target)
        d = [(t-e)/length for e,t in zip(eye,target)]
        fwd = rotate(n["rotation"],(0,0,-1))
        angle = math.degrees(2 * math.asin(math.dist(d,fwd)/2))
        error = (1000*math.dist(n["translation"],eye),
                 1000*math.dist(n["extras"]["scout_target"],c["at"]),
                 angle, abs(c["lens"]-focal))
        results.append((sid,c["title"],c["lens"],error))
    return sorted(results)


def main():
    parser=argparse.ArgumentParser(description="Read-only validation of HBP 02 GLBs")
    parser.add_argument("--edited",type=Path,metavar="FILE.glb",
                        help="Check a modified HBP scene without enforcing baseline geometry counts or material names")
    args=parser.parse_args()
    edited = args.edited is not None
    path = args.edited if edited else ASSETS/"HBP.glb"
    raw = path.read_bytes()
    index = (ASSETS/"survey.json").read_bytes()
    survey = json.loads(index)
    doc, binary = parse(raw,flat=not edited)
    maps = textures(doc,binary,strict=not edited)
    counts, verts, primitives, spare = geometry(doc,binary,survey,edited)
    shots = cameras(doc,survey)
    maxima = tuple(map(max,zip(*(r[3] for r in shots))))
    ok = all(e <= lim for e,lim in zip(maxima,(0.1,0.1,0.001,0.001)))
    print("# HBP 研究模型 02｜导出一致性检查\n")
    print("**{}**。核对模型文件与 survey.json 中的机位。误差表示两份工程数据的差异，未与电影画面或布景实测数据比对。\n".format("通过" if ok else "机位误差超限"))
    scope = "自定义模型未核对基准面数和材质名称。" if edited else "每个对象的三角形数均与清单相符。"
    print("## 几何与材质\n")
    print(f"{len(counts)} 个网格节点，{primitives} 个图元批次，{verts:,} 条顶点记录，合计 **{sum(counts.values()):,} 个三角形**。{scope}顶点按图元累计，包含接缝重复记录。\n")
    print("|分组|节点数|三角形|\n|---|---:|---:|")
    for group,label in zip("CAHTQ",["城堡外部","天文塔","大礼堂内部","地形与船屋","魁地奇球场"]):
        vals = [v for k,v in counts.items() if k.startswith(group)]
        print(f"|{label}（{group}）|{len(vals)}|{sum(vals):,}|")
    extra=[v for k,v in counts.items() if not k.startswith(tuple("CAHTQ"))]
    if extra:print(f"|其他节点|{len(extra)}|{sum(extra):,}|")
    print("\n逐项核对二进制数据边界、位置与法线分量的有限性、索引范围及三角形分组。")
    print(f"GLB 中 {len(doc['materials'])} 个材质全部有引用，基础色、金属度和粗糙度系数均在 0 到 1 之间。{'未使用的调色板条目有'+'、'.join(spare)+'。' if spare else '调色板的所有条目均已导出。'}\n")
    print("## 贴图与 UV\n")
    print(f"{maps['images']} 张内嵌图像，{maps['textures']} 条纹理记录，{maps['mapped']} 个带贴图的图元，{maps['uv']:,} 组 UV 坐标。共享的 UV 访问器只统计一次。\n")
    print("|材质通道|引用数|\n|---|---:|")
    for slot,label in (("baseColorTexture","基础色"),("metallicRoughnessTexture","金属度与粗糙度"),("normalTexture","法线")):
        print(f"|{label}|{maps['slots'].get(slot,0)}|")
    print("\n检查内嵌图像的文件签名、数据范围、材质到纹理和图像的索引，以及图元所用 UV 通道、数量和数值。此项未逐张解码图像。\n")
    print("## 透视机位\n")
    print("按 station 编号配对。将 Blender 坐标 (x, y, z) 转为 glTF 坐标 (x, z, −y)，对比根节点平移和旋转后的局部 −Z 光轴。目标点另与 extras 中保留的 Blender 坐标比较。以 36 mm 水平画幅、16∶9 宽高比从垂直视场角反算焦距。\n")
    print("本次导出检查容差为眼点和目标点各 0.1 mm、光轴夹角 0.001°、焦距 0.001 mm。表中误差均取绝对值。\n")
    print("|机位|焦距 mm|眼点差 mm|目标差 mm|光轴差 °|焦距差 mm|\n|---|---:|---:|---:|---:|---:|")
    for sid,title,focal,err in shots:
        print(f"|{sid} {title}|{focal:g}|"+"|".join(f"{x:.3g}" for x in err)+"|")
    print("|**最大值**|—|"+"|".join(f"{x:.3g}" for x in maxima)+"|")
    print("\n未检查镜头滚转、画面构图、材质观感、网格自交、退化三角形、可通行性或实时性能。\n")
    print("## 复核方法\n\n在 HBP_Studio_02 目录执行 `python3 source/verify.py`。对修改后的模型可执行 `python3 source/verify.py --edited review/new.glb`。脚本只使用 Python 3.8 及以上版本的标准库，读取两个文件并向终端输出报告。适用于本工程的根节点机位和未压缩网格。\n")
    print("输入文件 SHA-256\n")
    for name,data in ((path.name,raw),("survey.json",index)):
        print(f"- {name}  `{hashlib.sha256(data).hexdigest()}`")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
