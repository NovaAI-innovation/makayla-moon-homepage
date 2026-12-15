"""Render the three logo concepts plus the current Lyra for comparison."""
import base64
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent.parent.parent   # repo root
CONCEPTS = HERE / 'look' / 'concepts'
OUT = CONCEPTS / 'rendered'
OUT.mkdir(exist_ok=True)
SIZE = 1050
TITLES = ['Lyra-mono', 'Lyra-lunar', 'Lyra-signature']

with sync_playwright() as p:
    b = p.chromium.launch()
    page = b.new_page(viewport={'width': 1720, 'height': 558})
    page.set_content('<style>body{background:#091410;display:grid;grid-template-columns:repeat(4,1fr);margin:12px}div{display:grid;place-items:center;gap:20px}img{filter:drop-shadow(0 6px 6px #0009)}</style>')
    page.add_script_tag(path=str(HERE / 'look' / 'gold.js'))
    # current Lyra first for comparison
    for title, svg_path in [('Lyra-current', HERE / 'look' / 'Lyra.svg')] + [(t, CONCEPTS / (t + '.svg')) for t in TITLES]:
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
        }""", [svg_path.read_text(encoding='utf8'), SIZE])
        (OUT / (title + '.png')).write_bytes(base64.b64decode(data))
        print(title, SIZE, len(data))
    page.evaluate('Promise.all(Array.from(document.images,x=>x.decode()))')
    page.screenshot(path=str(OUT / 'logo-proof.png'))
    b.close()
print('proof:', OUT / 'logo-proof.png')
