"""Render the crest SVG(s) to gold-relief PNGs with the shared shader.

Usage: python tools/carve.py [out_dir] [size]
Defaults to look/Lyra.png at 1050px. Add titles to carve more:
python tools/carve.py look 1050 Lyra
"""
import base64
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent.parent
LOOK = HERE / 'look'
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else LOOK
SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 1050
TITLES = sys.argv[3:] or ['Lyra']
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={'width': 1720, 'height': 558})
    page.set_content('<style>body{background:#091410;display:grid;grid-template-columns:repeat(4,1fr);margin:12px}div{display:grid;place-items:center;gap:20px}img{filter:drop-shadow(0 6px 6px #0009)}</style>')
    page.add_script_tag(path=str(HERE / 'look' / 'gold.js'))
    for title in TITLES:
        svg = (LOOK / (title + '.svg')).read_text(encoding='utf8')
        data = page.evaluate("""([vector,size])=>{
           const art=carve(vector,size),box=document.createElement('div')
           const url=art.toDataURL()
           for(const x of [386,78,42]){
             const img=new Image(x,x)
             img.src=url
             box.append(img)
           }
           document.body.append(box)
           return url.split(',')[1]
        }""", [svg, SIZE])
        (OUT / (title + '.png')).write_bytes(base64.b64decode(data))
        print(title, SIZE, len(data))
    page.evaluate('Promise.all(Array.from(document.images,x=>x.decode()))')
    page.screenshot(path=str(OUT / ('carve-proof-%s.png' % '-'.join(TITLES))))
    b.close()
print('done ->', OUT)
