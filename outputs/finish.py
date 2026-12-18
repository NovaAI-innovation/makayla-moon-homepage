from pathlib import Path
import csv,json,gzip,zipfile,re,markdown,hashlib,os
from PIL import Image
from html.parser import HTMLParser
os.chdir('outputs')
d=Path('full')
def write(n,s): (d/n).write_text(s,encoding='utf8')
def read(f):return f.read_text(encoding='utf-8-sig')
rows=[[x.strip() for x in l.strip('|').split('|')] for l in read(d/'Audit.md').splitlines() if re.match(r'^\| \d+ \| [A-Z]+-',l)]
assert len(rows)==len(set(r[1] for r in rows))==24
pages={'Audit':'Overview','Content':'Content','Technical':'Technical','Methods':'Methods','Evidence':'Evidence'}
targets={'VIS':'../design/Audit.html','UX':'../ux/Audit.html','MKT':'../conversion/Audit.html','TECH':'Technical.html','CNT':'Content.html'}
with (d/'Queue.csv').open('w',newline='',encoding='utf-8-sig') as f:
 c=csv.writer(f);c.writerow(['Rank','ID','Action','Acceptance','Report','Retest result'])
 for r in rows:c.writerow(r+[targets[r[1].split('-')[0]],''])
s='# Evidence index\n\nDecember 17 additions. The first three reports include their own captures. For the repeat scripts, use the audited checkout with Python, Playwright, its Chromium, Firefox and WebKit engines, and Pillow. Run from the project root with the full directory under outputs. Run lab before repeat and stats. Stats also reads the six source packs and the combined kit from the original local folder. Use a separate copy to preserve original measurements.\n\n'
for name,ext in [('Test logs','txt'),('Browser views','png'),('Navigation and performance observations','json'),('Compressed Chromium traces','gz'),('Reproduction scripts','py')]:
 s+='## '+name+'\n\n'
 for f in sorted((d/'evidence').glob('*.'+ext)):
  s+=f'- [{f.name}]({f.relative_to(d).as_posix()})\n'
 s+='\n'
write('Evidence.md',s)
css="""*{box-sizing:border-box}body{margin:auto;max-width:1080px;padding:0 4% 7%;background:#fcfaf5;color:#183831;font:16px/1.57 Segoe UI,sans-serif}nav{display:flex;flex-wrap:wrap;gap:8px 20px;padding:22px 0;border-bottom:1px solid #9d9276;font-weight:600}nav a[aria-current]{color:#163b31;text-decoration-thickness:3px}a{color:#77501c;text-underline-offset:3px}h1,h2{font:normal clamp(2.2rem,5vw,3.7rem)/1.12 Georgia;margin:1em 0 .45em;letter-spacing:-.028em}h2{font-size:2rem;margin-top:1.45em}h3{border-top:1px solid #c1bca9;margin-top:2em;padding-top:18px}table{border-collapse:collapse;font-size:15px;width:100%}td,th{padding:12px 10px;border-bottom:1px solid #d6d8ce;text-align:left;vertical-align:top}th{background:#153b32;color:white}tr:nth-child(even){background:#f1f2ea}td:first-child{font-weight:600}td img{filter:blur(1.6px)}.scroll{overflow-x:auto}p,li{overflow-wrap:anywhere}figure{margin:0}figure img{width:100%;display:block}figcaption{font-size:14px;margin-top:8px}.comparison{display:grid;grid-template-columns:22.4% 76%;gap:1.6%}h2,h3{break-after:avoid}tr,figure{break-inside:avoid}@media(max-width:700px){table{min-width:610px}.comparison{display:block}figure:first-child{width:65%;margin:0 auto 15px}}@media print{nav{display:none}.scroll{overflow:visible}table{font-size:10pt}body{padding:0}}"""
for k,title in pages.items():
 m=read(d/(k+'.md'))
 if k=='Methods':m=m.replace('Chromium. Inspect','Chromium. A 1.6 px CSS blur suppresses residual letters in this report. Inspect');write(k+'.md',m)
 html=markdown.markdown(m,extensions=['tables']).replace('<table>','<div class="scroll"><table>').replace('</table>','</table></div>')
 if k=='Audit':
  for r in rows:html=html.replace('<td>'+r[1]+'</td>','<td><a style="white-space:nowrap" href="'+targets[r[1].split('-')[0]]+'">'+r[1]+'</a></td>')
 nav=''.join('<a href="'+x+'.html"'+(' aria-current="page"' if x==k else '')+'>'+y+'</a>' for x,y in pages.items())
 write(k+'.html','<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Makayla Moon | '+title+'</title><style>'+css+'</style><nav>'+nav+'</nav><main>'+html+'</main></html>')
files=[f for dir in ['design','ux','conversion','full'] for f in Path(dir).rglob('*') if f.is_file()]
names=set(f.resolve() for f in files)
class Links(HTMLParser):
 def handle_starttag(self,tag,attrs):
  for a,v in attrs:
   if a in ['href','src'] and not v.startswith(('http:','https:','#','data:')):
    assert (f.parent/v).resolve() in names,(f,v)
for f in files:
 if f.suffix=='.html':Links().feed(read(f))
 if f.suffix=='.png':
  with Image.open(f) as im:im.verify()
 if f.suffix=='.gz':assert len(json.loads(gzip.decompress(f.read_bytes()))['traceEvents'])>0
 if f.suffix=='.json':json.loads(read(f))
ids=[m for f in files if f.suffix=='.md' for m in re.findall(r'^\| ((?:VIS|UX|MKT|CNT|TECH|ADV)-\d\d) ',read(f),re.M)]
print(len(ids),len(set(ids)),len(files),flush=True)
assert len(set(ids))==52
out='Makayla-Moon-Complete-Audit.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=2) as z:
 z.writestr('Start.html','<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=full/Audit.html"><a href="full/Audit.html">Open the complete audit</a>')
 for f in files:z.write(f)
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print('OK',Path(out).stat().st_size)
