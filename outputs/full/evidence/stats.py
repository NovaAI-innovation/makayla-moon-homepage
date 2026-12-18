from pathlib import Path
import json,base64,re,hashlib,gzip,zipfile,collections,io
from PIL import Image
d=Path('outputs/full/evidence')
src={hashlib.md5(f.read_bytes()).digest():f.name for p in ['src/media','look'] for f in Path(p).glob('*') if f.is_file()}
for page in ['index','booking','newsletter','studio']:
 b=Path(page+'.html').read_bytes();s=b.decode()
 print(page,len(b),'gzip6',len(gzip.compress(b,6)),re.findall('<title>.*?</title>|<meta [^>]+>|<html [^>]+>',s)[:10],'canonical',s.count('rel="canonical"'),'schema',s.count('ld+json'))
 a=collections.Counter()
 for m in re.finditer(r'data:([^;,]+);base64,([a-zA-Z0-9+/=]+)',s):
  raw=base64.b64decode(m[2]);key=src.get(hashlib.md5(raw).digest(),m[1])
  size=Image.open(io.BytesIO(raw)).size if 'image' in m[1] else ''
  a[len(m[2]),key,size]+=1
 if page!='studio':
  for k,v in sorted(a.items(),reverse=True):print(*k,'x',v)
for f in sorted(d.glob('*-?.json')):
 a=json.loads(f.read_text());print(f.stem,'load',round(a['nav']['loadEventEnd']),'LCP',a['largest-contentful-paint'][-1][:4],'shift',[(v[0],round(v[4],4)) for v in a['layout-shift'] if not v[5]],'long',[(v[0],v[1]) for v in a['longtask']],'maxEvent',max([e[1] for e in a['event']]+[0]))
for f in d.glob('*.gz'):
 a=json.loads(gzip.decompress(f.read_bytes()))['traceEvents']
 for e in a:
  if e['name']=='LayoutShift' and not e['args']['data'].get('had_recent_input'):print(f.name,str(e['args']['data'])[:480])
 print(f.name,'top tasks',sorted([(round(e['dur']/1000,2),e['name']) for e in a if e.get('dur',0)>10000 and e['name'] in ['EvaluateScript','ParseHTML','FunctionCall','EventDispatch','Layout','UpdateLayoutTree','Decode Image','Paint','RunTask']],reverse=True)[:14])
p=Path('C:/Users/casey/Documents/Codex/2026-12-16/wha/outputs')
def pack(file):
 with zipfile.ZipFile(file) as z:return {n.split('/')[-1]:z.read(n) for n in z.namelist() if '/audits/' in n}
kit=pack(p/'Web-Audit-Kit.zip');allparts={}
for f in sorted(p.glob('Web-Audit-0*.zip')):
 parts=pack(f);print(f.name,len(parts));allparts.update(parts)
print('kit',len(kit),'identical modules',allparts==kit)
