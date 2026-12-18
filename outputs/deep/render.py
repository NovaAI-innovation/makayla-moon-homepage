from pathlib import Path
import markdown,re,base64,html,zipfile
from playwright.sync_api import sync_playwright
d=Path('outputs/deep')
doc=(d/'Deep-Audit.md').read_text(encoding='utf-8-sig')
def pics(m):
 figures=[]
 for el in m[0].split('@@')[1:]:
  key,caption=el.split('|')
  data=base64.b64encode((d/'evidence'/(key+'.jpg')).read_bytes()).decode()
  caption=html.escape(caption)
  figures.append(f'<figure><img alt="{caption}" src="data:image/jpeg;base64,{data}"><figcaption>{caption}</figcaption></figure>')
 return '<div class="photos n'+str(len(figures))+'">'+''.join(figures)+'</div>'
def mdpic(m):
 return '\n\n'.join('!['+el.split('|')[1]+'](evidence/'+el.split('|')[0]+'.jpg)' for el in m[0].split('@@')[1:])
(d/'Report.md').write_text(re.sub('^@@.*',mdpic,doc,flags=re.M),encoding='utf8')
doc=re.sub('^@@.*',pics,doc,flags=re.M)
doc=markdown.markdown(doc,extensions=['tables','sane_lists'])
doc=re.sub(r'<h2>(\d\d) +(.*?)</h2>',r'<h2 id="s\1"><span>\1</span>\2</h2>',doc)
doc=doc.replace('<h1>Makayla Moon</h1>','')
doc=doc.replace('<table>','<div class="table"><table>').replace('</table>','</table></div>')
style="""
*{box-sizing:border-box}html{scroll-padding:24px}body{margin:0;background:#f9f7f1;color:#20362f;font:17px/1.62 'Segoe UI',Arial,sans-serif;overflow-wrap:anywhere}
header{background:#102f29;color:#fff9e8;padding:50px 0 39px;border-top:6px solid #b98c48}main,.wrap{width:min(1040px,90%);margin:auto}
.k{color:#efd498;letter-spacing:.17em;text-transform:uppercase;font-size:12px;font-weight:650}h1,h2,h3{font-family:Georgia,serif;font-weight:400;line-height:1.1;text-wrap:balance}
h1{font-size:clamp(48px,7.5vw,87px);margin:.24em 0;letter-spacing:-.05em}em{color:#efd498}nav{display:flex;flex-wrap:wrap;gap:6px 20px;margin:26px 0 0}a{color:inherit;text-decoration-color:#ba924d;text-underline-offset:5px;font-size:15px}a:hover{color:#efd498}
main{padding:12px 0 64px}main>p,li{max-width:80ch}main>p:first-child{font:clamp(23px,2.55vw,32px)/1.42 Georgia;max-width:65ch;color:#103c30}main>p:first-child strong{display:block;margin-bottom:12px}
h2{font-size:clamp(32px,4.3vw,49px);border-top:1px solid #afa993;padding-top:28px;margin:62px 0 24px;letter-spacing:-.035em;color:#103c30}h2 span{display:block;font:600 14px 'Segoe UI',sans-serif;letter-spacing:.12em;color:#88541b;margin-bottom:12px}h3{font-size:29px;margin-top:34px}strong{color:#133a31}li{margin:.6em 0}code{font-size:90%;background:#e9e7dd;padding:2px 4px}
.photos{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));align-items:start;gap:18px;margin:34px 0}.n1{grid-template-columns:1fr}.n2{grid-template-columns:1fr 1fr}.n2:has(img[alt^="Evergreen"]){max-width:740px;margin-inline:auto}figure{margin:0}img{width:100%;display:block;border-radius:3px}figcaption{color:#435950;font-size:14px;line-height:1.42;padding-top:10px}
.table{margin:26px 0}table{width:100%;border-collapse:collapse;font-size:15.5px;line-height:1.45}th,td{padding:15px 16px;vertical-align:top;text-align:left}th{background:#184337;color:white;font-weight:600}td{border-bottom:1px solid #d3d6c9}tr:nth-child(even){background:#f0efe7}td:first-child{min-width:140px;color:#183d34}footer{background:#102f29;color:#fff9e8;padding:28px 0}
@media(max-width:720px){header{padding:28px 0}body{font-size:16px}.photos,.n2{grid-template-columns:1fr;gap:26px}.photos figure{max-width:390px;margin:auto}h2{margin-top:44px}table,tbody,tr,td{display:block}thead{position:absolute;clip-path:inset(100%);height:1px;width:1px;overflow:hidden}tr{border-top:2px solid #427463;padding:11px 0}td{border:0;padding:5px 12px}td:before{content:attr(data-name);display:block;color:#77501d;font-size:13px;font-weight:bold}td:first-child{font-weight:600}ol,ul{padding-left:22px}}
@media print{body{background:white;font-size:10pt}main,.wrap{width:100%}header,th,footer,.k,em{background:white;color:#18372d}header{padding:0}nav,footer{display:none}table{font-size:9pt}th,td{padding:7px}h2{margin-top:24px;font-size:24pt}h2,h3{break-after:avoid}figure,tr,.photos{break-inside:avoid}figcaption{font-size:9pt}}
"""
def responsive(m):
 cols=re.findall('<th[^>]*>(.*?)</th>',m[0].replace('<thead>',''))
 nums=iter(range(10000))
 return re.sub('<td',lambda _:'<td data-name="'+html.escape(cols[next(nums)%len(cols)])+'"',m[0])
doc=re.sub('<table>.*?</table>',responsive,doc,flags=re.S)
links=['Priorities','Entry','Design','Gallery','Booking','Terms','Signup','Studio','Speed','Retest']
nav=''.join(f'<a href="#s{i:02}">{x}</a>' for i,x in enumerate(links,1))
page=f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Makayla Moon · Deep website audit</title><style>{style}</style>
<header id="top"><div class="wrap"><div class="k">Deep website audit &nbsp; / &nbsp; 17 December 2026</div><h1>Makayla <em>Moon</em></h1>Private preview &nbsp; · &nbsp; Local build c691702 &nbsp; · &nbsp; 18+ imagery<nav>{nav}</nav></div></header><main>{doc}</main><footer><div class="wrap"><a href="#top">Back to the findings ↑</a></div></footer></html>'''
out=d/'Deep-Audit.html';out.write_text(page,encoding='utf8')
with sync_playwright() as p:
 b=p.chromium.launch()
 t=b.new_page()
 t.goto(out.resolve().as_uri())
 for w in [320,390,720,768,1440]:
  t.set_viewport_size(dict(width=w,height=860))
  checks=t.evaluate("""()=>[document.documentElement.scrollWidth,document.querySelectorAll('h2').length,[...document.querySelectorAll('a')].every(x=>document.querySelector(x.hash)),[...document.images].every(x=>x.naturalWidth>0),document.images.length,document.querySelector('td').dataset.name]""")
  print(w,checks)
  assert checks==[w,10,True,True,20,'Order']
  if w in [390,1440]:t.screenshot(path='outputs/deep-preview-'+str(w)+'.png')
 b.close()
archive=Path('outputs/Moon-Deep-Audit.zip')
with zipfile.ZipFile('outputs/Moon-All-Audits.zip') as old,zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for i in old.namelist():z.writestr(i,old.read(i))
 z.write(out,'Deep-Audit.html')
 for f in d.rglob('*'):
  if f.is_file() and f.name not in ['Deep-Audit.html','Deep-Audit.md','render.py']:z.write(f,f.relative_to('outputs').as_posix())
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 assert z.read('Deep-Audit.html')==out.read_bytes()
 print('verified',len(z.namelist()),archive.stat().st_size)

