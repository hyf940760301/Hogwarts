from pathlib import Path
import base64,json,gzip,shutil,re,subprocess,hashlib,os,tempfile
W=Path(__file__).resolve().parent
A=W.parent
SITE=A/'docs'
S=A/'scout'
tmp=tempfile.TemporaryDirectory(dir=W)
B=Path(tmp.name)
os.environ['NODE_PATH']=os.pathsep.join(filter(None,[str(S/'node_modules'),os.environ.get('NODE_PATH')]))
esbuild=Path(subprocess.check_output(['node','-p',"require.resolve('esbuild/bin/esbuild')"],cwd=S,text=True).strip())
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 if isinstance(b,str):b=b.encode()
 path.write_bytes(b)
def write(p,b):put(SITE/p,b)
def text(p):return (S/p).read_text()
def pack(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
def clean_jpg(x):
 assert x.startswith(b'\xff\xd8')
 parts=[x[:2]];i=2
 while i<len(x):
  if x[i]!=255:raise ValueError('jpeg header')
  n=x[i+1]
  if n==218 or n==217:parts.append(x[i:]);break
  j=i+2+int.from_bytes(x[i+2:i+4],'big')
  if n not in (254,225,237):parts.append(x[i:j])
  i=j
 return b''.join(parts)
def copyjpg(source,relative):
 b=clean_jpg(source.read_bytes());write(relative,b);return relative
def imgblob(u):return clean_jpg(base64.b64decode(u.split(',',1)[1]))
def sub(s,a,b):
 assert s.count(a)==1,(a,s.count(a))
 return s.replace(a,b)
def span(s,start,end,body):
 i=s.index(start);j=s.index(end,i);return s[:i]+body+s[j:]
for n in ('THREE-LICENSE.txt','BVH-LICENSE.txt'):write('licenses/'+n,(S/n).read_bytes())
copyjpg(A/'studies/Perimeter.jpg','studies/Perimeter.jpg')
for n in ('scale-school','scale-campus','sources','validation','gallery'):
 q='reference/'+n+'.md';write(q,(A/q).read_bytes())
write('textures/gallery/collection.json',(A/'textures/gallery/collection.json').read_bytes())
write('.nojekyll',b'')
survey=json.loads((A/'assets/survey.json').read_text())
cache={}
for c in survey['cameras']:
 path='review/'+c['id']+'.jpg'; c['img']=copyjpg(A/path,path)
 cache[hashlib.sha256((SITE/path).read_bytes()).hexdigest()]=path
for name in ['HBP','School']:
 dest=SITE/('assets/'+name+'.bin')
 source=(A/('assets/'+name+'.glb')).read_bytes()
 if source[:4]!=b'glTF':raise RuntimeError('Run git lfs pull before building')
 if not dest.exists() or gzip.decompress(dest.read_bytes())!=source:
  put(dest,gzip.compress(source,compresslevel=6,mtime=0))
write('assets/sky.hdr',(A/'textures/wasteland_clouds_puresky_2k.hdr').read_bytes())
for name in ['wing.json']:put(B/'assets'/name,(A/'assets'/name).read_bytes())
for path in list(S.glob('*.js'))+list((S/'film').glob('*.js'))+[S/'paths.json']:
 dest=B/'scout'/path.relative_to(S);put(dest,path.read_bytes())
def art(m):
 b=imgblob(m[0]);p='assets/gallery/'+hashlib.sha256(b).hexdigest()[:12]+'.jpg';write(p,b);return p
put(B/'scout/film/paintings.js',re.sub(r'data:image/jpeg;base64,[A-Za-z0-9+/=]+',art,text('film/paintings.js')))
code=text('scout.js')
code=sub(code,'function makeRenderer(){','function makeRenderer(skyData){')
code=span(code,'  // The HDRI','  sky=new T.DataTexture','  const raw=new HDRLoader().parse(skyData)\n')
code=span(code,"    const raw=atob($('asset')","    $('loader').firstChild.textContent='读取网格",'''    if(!window.WebGL2RenderingContext || !window.DecompressionStream)throw Error('WebGL 2 and gzip support required')
    const [glb,skyData]=await Promise.all([getMesh('HBP','校园'),fetch('assets/sky.hdr').then(r=>{if(!r.ok)throw Error('sky HTTP '+r.status);return r.arrayBuffer()})])
''')
code=sub(code,'model=result.scene;makeRenderer();','model=result.scene;makeRenderer(skyData);')
code=span(code,"        let raw=atob($('wing')","        const wing=(await","        const glb=await getMesh('School','教学楼与宿舍')\n")
code=code.replace("        $('wing').remove()","")
code=sub(code,'async function main(){',"""async function getMesh(id, label) {
  const res=await fetch('assets/'+id+'.bin')
  if(!res.ok)throw Error(id+' HTTP '+res.status)
  const total=Number(res.headers.get('content-length'))
  let loaded=0, shown=-1
  const progress=new TransformStream({transform(part,c){
    loaded+=part.byteLength
    const n=total?Math.floor(loaded/total*100):Math.floor(loaded/1e6)
    if(n!==shown){
      $('loader').firstChild.textContent='载入'+label+' · '+n+(total?'%':' MB')
      shown=n
    }
    c.enqueue(part)
  }})
  return new Response(res.body.pipeThrough(progress).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
async function main(){""")
code=code.replace('此浏览器未能加载 WebGL 2，已切换至 Cycles 静帧。','三维场景未能加载，已切换至 Cycles 静帧。请检查网络及 WebGL 2 支持后重试。')
put(B/'scout/scout.js',code)
put(B/'scout/walk.js',text('walk.js').replace('loading??=ctx.library()', 'loading??=ctx.library().catch(err=>{loading=null;throw err})'))
for js in ('scout','panorama'):
 subprocess.run([str(esbuild),'scout/'+js+'.js','--bundle','--format=iife','--target=es2021','--minify','--legal-comments=inline','--outfile='+str(SITE/('app/'+js+'.js'))],cwd=B,check=True)
scale=(A/'Scale.html').read_text()
shots=json.JSONDecoder().raw_decode(scale.split('const shots=',1)[1])[0]
for row in shots:
 path=row['path'];copyjpg(A/path,path)
 if row.get('old'):
  path=path.replace('.jpg','-before.jpg');copyjpg(A/path,path)
scale=scale.replace('<nav><a href="reference/', '<nav><a href="Panorama.html">全景</a><a href="reference/').replace('href="reference/scale-', 'href="https://github.com/hyf940760301/Hogwarts/blob/main/reference/scale-')
scale=scale.replace('</style>','@media(max-width:420px){header{padding:0 8px}.brand svg{display:none}nav{gap:7px}}\n</style>')
write('Scale.html',scale)
cmp=(A/'Compare.html').read_text()
p='<script id="plates" type="application/json">'
j=cmp.split(p)[1].split('</script>')[0]
plates=json.loads(j)
for q in plates:
 for mode in ['old','new','gate']:
  v=q.get(mode)
  if not v:continue
  b=imgblob(v['src']);key=hashlib.sha256(b).hexdigest()
  if key not in cache:
   cache[key]='review/'+q['id']+'-'+mode+'.jpg'
   write(cache[key],b)
  v['src']=cache[key]
cmp=sub(cmp,j,pack(plates))
cmp=cmp.replace('<div class="controls">','<div class="controls"><a href="Panorama.html" class="goHome" title="返回全景">全景</a>',1).replace('</style>','.goHome{font-size:12px;color:var(--gold);text-decoration:none;padding:0 6px;white-space:nowrap}@media(max-width:400px){.controls{gap:0}.controls button{min-width:25px;padding:0 3px}#press{padding:0 4px;margin:0}}\n</style>')
write('Compare.html',cmp)
views=json.loads(text('panorama.views.json'))
maps=[]
for v in views:
 path='panorama/'+v['file']+'.jpg';maps.append(copyjpg(A/path,path))
home=text('panorama.template.html').replace('__DATA__',pack(dict(views=views,maps=maps))).replace('<script>__CODE__</script>','<script src="app/panorama.js"></script>')
scout=text('index.template.html').replace('__WALKCSS__',text('walk.css')).replace('__SURVEY__',pack(survey))
scout=span(scout,'<script id="asset"','</body>','<script src="app/scout.js"></script>')
scout=sub(scout,'<div id="actions">','<div id="actions"><a class="panoLink" href="Panorama.html" aria-label="切换至 360° 定点全景" title="切换至 360° 定点全景">360°<span> 全景</span></a>')
for name,page in [('Scout.html',scout),('index.html',scout),('Panorama.html',home)]:
 if name=='Panorama.html':
  page=sub(page,'</h1></div></div>','''</h1></div><div class="entryTools">
    <a class="explore" href="./" title="打开三维勘景室，首次加载约 65 MB">自由探索 <span>↗</span></a>
    <details id="extra"><summary aria-label="更多页面" title="更多页面">•••</summary><div>
    <a href="Compare.html">版本审片</a><a href="Scale.html">镜头尺度</a>
    <a href="https://github.com/hyf940760301/Hogwarts">工程仓库 ↗</a></div></details>
    </div></div>''')
  page=page.replace('</body>',"""<script>const extras=document.getElementById('extra')
document.addEventListener('click',e=>{if(!extras.contains(e.target))extras.open=false})
document.addEventListener('keydown',e=>{if(e.key==='Escape')extras.open=false})</script></body>""")

 page=page.replace('</head>','<link rel="stylesheet" href="app/site.css?v=04-scout"><meta name="description" content="霍格沃茨建筑与场景研究。切换八处 360° 全景，以第一人称或俯视视角探索校园。"></head>')
 assert '<video' not in page and '.mp4' not in page
 write(name,page)
write('app/site.css',(W/'site.css').read_text())
emblem=re.search(r'<svg viewBox="0 0 40 44">.*?</svg>',scout).group()
emblem=emblem.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" stroke="#e4c793" stroke-linejoin="round" stroke-width="2" fill="none" ').replace('<path ','<rect width="40" height="44" fill="#111619" stroke="none" rx="6"/><path ')
icon='data:image/svg+xml;base64,'+base64.b64encode(emblem.encode()).decode()
for name in ['Scout.html','index.html','Panorama.html','Compare.html','Scale.html']:
 page=(SITE/name).read_text().replace('<title>','<link rel="icon" href="'+icon+'">\n<title>',1)
 write(name,page)
assert (SITE/'index.html').read_bytes()==(SITE/'Scout.html').read_bytes()

print('survey',len(survey['cameras']),'plates',len(plates),'shots',len(shots),'pano',len(views))
