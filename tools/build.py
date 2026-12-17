"""Build the deployable pages from this repo's sources.

Outputs dist/index.html, dist/studio.html, dist/newsletter.html, dist/booking.html.
Standard library only. Run from anywhere: python tools/build.py [out_dir]
"""
from pathlib import Path
import base64
import json
import sys

HERE = Path(__file__).resolve().parent.parent   # repo root
SRC = HERE / 'src'
LOOK = HERE / 'look'
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / 'dist'
OUT.mkdir(parents=True, exist_ok=True)

NAME, MARK = 'Lyra', 'Moonrise'
TITLES = {'index.html': 'index.html', 'studio.html': 'studio.html', 'newsletter.html': 'newsletter.html'}

def read(f):
    return (SRC / f).read_text(encoding='utf8')

def embed(f):
    mime = {'.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2'}[f.suffix]
    return 'data:' + mime + ';base64,' + base64.b64encode(f.read_bytes()).decode()

def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')

# ---------------------------------------------------------------- shared template
data = json.loads(read('content.json'))
data['sets'] = [s for s in data['sets'] if s['visible']]
refs = set(data['slots'].values()).union(*(s['photos'] for s in data['sets']))
data['photos'] = {k: {**v, 'src': embed(SRC / v['src'])} for k, v in data['photos'].items() if k in refs}

css = '\n'.join([read('site.css'), read('editorial.css'), (LOOK / 'looks.css').read_text(encoding='utf8')])
for f in sorted((SRC / 'media').iterdir()):
    if 'media/' + f.name in css:
        css = css.replace('media/' + f.name, embed(f))

site = read('site.js')
# Preserve the scene, the image, and its responsive positioning.
site = site[:site.index(' <header><nav')] + ' ' + chr(36) + '{masthead()}\n' + site[site.index(' <main>'):]
site = site[:site.index(' <div class="heroText')] + ' ' + chr(36) + '{identity()}</section>\n' + site[site.index(' <section id="platforms"'):]
site = site.replace('<div class="topline">${brand}', '<div class="topline">${homeMark()}')
scripts = '\n'.join([read('shared.js'), site, read('editorial.js'), (LOOK / 'looks.js').read_text(encoding='utf8')])
licenses = '<!--\n' + '\n'.join(line.rstrip() for f in ['OFL-cormorantgaramond.txt', 'OFL-inter.txt'] for line in read(f).splitlines()) + '\n-->'
template = (read('index.html')
            .replace('<link rel="stylesheet" href="site.css">', '<style>' + css + '</style>')
            .replace('<script src="site.js"></script>', '<script>' + scripts + '</script>' + licenses))

logo = embed(LOOK / 'Makayla-Moon-Canonical.png')
favicons = ''.join('<link rel="icon" type="image/png" sizes="%dx%d" href="%s">' % (s, s, embed(LOOK / f'favicon-{s}.png')) for s in (64, 32, 16))
template = (template.replace('<body>', f'<body data-look="{NAME}">')
            .replace('· Selected collections</title>', f'· {MARK}</title>')
            .replace('@@MARK@@', logo)
            .replace('@@SILK_LEFT@@', embed(LOOK / 'silk-left.png'))
            .replace('@@SILK_RIGHT@@', embed(LOOK / 'silk-right.png'))
            .replace('Makayla Moon &nbsp; / &nbsp; 18+', '18+')
            .replace('</title>', '</title>\n' + favicons, 1))
index = template.replace('@@DATA@@', encode(data))
(OUT / 'index.html').write_text(index, encoding='utf8')
print('index.html', (OUT / 'index.html').stat().st_size)

# ---------------------------------------------------------------- Studio
fonts = read('site.css').split(':root')[0]
studio_css = fonts + read('studio.css')

def style_block(text):
    for f in sorted((SRC / 'media').iterdir()):
        if 'media/' + f.name in text:
            text = text.replace('media/' + f.name, embed(f))
    return '<style>\n' + text + '\n</style>'

studio = (read('studio.html').replace('@@STYLE@@', style_block(studio_css))
          .replace('@@MARK@@', logo)
          .replace('</title>', '</title>\n' + favicons, 1))
studio = studio.replace('@@SCRIPT@@', read('shared.js') + '\nconst template=' + encode(template) + '\n' + read('studio.js'))
studio = studio.replace('@@SEED@@', encode(data)) + licenses
(OUT / 'studio.html').write_text(studio, encoding='utf8')
print('studio.html', (OUT / 'studio.html').stat().st_size)

# ---------------------------------------------------------------- newsletter
newsletter = (read('newsletter.html')
              .replace('@@FONTS@@', style_block(fonts))
              .replace('@@MARK@@', logo)
              .replace('</title>', '</title>\n' + favicons, 1))
(OUT / 'newsletter.html').write_text(newsletter + licenses, encoding='utf8')
print('newsletter.html', (OUT / 'newsletter.html').stat().st_size)

# ---------------------------------------------------------------- booking (free-scroll standalone)
booking = read('booking.html').replace('@@STYLE@@', css).replace('@@DATA@@', encode({'copy': data['copy']})).replace('@@SCRIPT@@', read('booking-script.js'))
booking = booking.replace('@@MARK@@', logo)
booking = booking.replace('</title>', '</title>\n' + favicons, 1)
(OUT / 'booking.html').write_text(booking + licenses, encoding='utf8')
print('booking.html', (OUT / 'booking.html').stat().st_size)
