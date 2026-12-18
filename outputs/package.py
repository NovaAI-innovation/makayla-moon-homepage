from pathlib import Path
import markdown,re,zipfile
from PIL import Image
d=Path('outputs/design')
m=d/'Audit.md'
s=m.read_text(encoding='utf8').split('### Captures')[0]+'\n### Captures\n\n'
files=sorted((d/'evidence').glob('*.png'))
for n in sorted({f.stem.rstrip('0123456789') for f in files}):
 s+='- **'+n+'**  '+' · '.join(f'[{w}](evidence/{n}{w}.png)' for w in [320,360,390,1440] if (d/f'evidence/{n}{w}.png').exists())+'\n'
for f in files:
 with Image.open(f) as im:im.verify()
m.write_text(s,encoding='utf8')
html=markdown.markdown(s,extensions=['tables'])
for href in re.findall('href="(.*?)"',html):
 if not href.startswith('https'):assert (d/href).is_file(),href
html=html.replace('<h2>Revision queue</h2>','<h2>Revision queue</h2><div class="pair"><a href="evidence/settled390.png"><img alt="Contact on mobile" src="evidence/settled390.png"></a><a href="evidence/settled1440.png"><img alt="Desktop comparison" src="evidence/settled1440.png"></a></div>')
(d/'Audit.html').write_text('''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lyra · Design audit</title><style>body{max-width:970px;margin:5% auto;padding:0 4%;color:#18362c;background:#faf9f4;font:16px/1.55 Segoe UI,sans-serif}h1,h2{font:normal 2.2rem Georgia;margin:1.25em 0 .45em}h1{font-size:3rem}h3{border-top:1px solid #bcac8d;padding-top:20px}a{color:#76501a}table{display:block;overflow:auto;border-collapse:collapse;font-size:15px}td,th{padding:10px;text-align:left;border-bottom:1px solid #d9dacf}th{background:#123529;color:white}.pair{display:grid;grid-template-columns:22.4% 76%;gap:1.6%}img{width:100%}code{overflow-wrap:anywhere}tr,h3{break-inside:avoid}h3{break-after:avoid}</style>'''+html,encoding='utf8')
with zipfile.ZipFile('outputs/Lyra-Design-Audit.zip','w',8) as z:
 for f in d.rglob('*'):
  if f.is_file():z.write(f,f.relative_to(d))
with zipfile.ZipFile('outputs/Lyra-Design-Audit.zip') as z:assert z.testzip() is None
print(len(files),'verified')
