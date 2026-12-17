"""Build the deployable pages from this repo's sources.

Outputs dist/index.html, dist/studio.html, dist/newsletter.html, dist/booking.html.
Standard library only. Run from anywhere: python tools/build.py [out_dir] [--visitors]
"""
from pathlib import Path
import base64
import json
import shutil
import sys

HERE = Path(__file__).resolve().parent.parent   # repo root
SRC = HERE / 'src'
LOOK = HERE / 'look'
visitors = '--visitors' in sys.argv
paths = [arg for arg in sys.argv[1:] if arg != '--visitors']
OUT = Path(paths[0]).resolve() if paths else HERE / ('visitors' if visitors else 'dist')
if visitors and (OUT / 'studio.html').exists():
    sys.exit('Choose a separate visitor output folder without studio.html.')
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
photos = {k: v for k, v in data['photos'].items() if k in refs}
data['photos'] = {k: {**v, 'src': embed(SRC / v['src'])} for k, v in photos.items()}

# Keep the Studio seed and exported template portable. The hosted page uses
# the same relative paths in dist and at the repository root.
def asset(f):
    dest = OUT / 'src' / f
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest != SRC / f:
        shutil.copyfile(SRC / f, dest)
    return 'src/' + f

hosted = {**data, 'photos': {}}
for key, photo in photos.items():
    filename = Path(photo['src']).name
    hosted['photos'][key] = {**photo, 'src': asset(photo['src']),
                             'tile': asset('media/tiles/' + filename),
                             'thumb': embed(SRC / 'media/thumbs' / filename)}

css = '\n'.join([read('site.css'), read('editorial.css'), (LOOK / 'looks.css').read_text(encoding='utf8')])
fern = 'media/fern.png'
for f in sorted((SRC / 'media').iterdir()):
    if f.is_file() and 'media/' + f.name in css and f.name != 'fern.png':
        css = css.replace('media/' + f.name, embed(f))

site = read('site.js')
# Preserve the scene, the image, and its responsive positioning.
site = site[:site.index(' <header><nav')] + ' ' + chr(36) + '{masthead()}\n' + site[site.index(' <main>'):]
site = site[:site.index(' <div class="heroText')] + ' ' + chr(36) + '{identity()}</section>\n' + site[site.index(' <section id="platforms"'):]
site = site.replace('<div class="topline">${brand}', '<div class="topline">${homeMark()}')
scripts = '\n'.join([read('shared.js'), read('services.js'), site, read('editorial.js'), (LOOK / 'looks.js').read_text(encoding='utf8')])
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
index = template.replace(fern, asset(fern)).replace('@@DATA@@', encode(hosted))
template = template.replace(fern, embed(SRC / fern))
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
if not visitors:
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
booking_css = css.replace('url(' + fern + ')', 'none')
booking_js = "'use strict'\n" + read('services.js') + '\n' + read('booking-script.js')
booking = (read('booking.html').replace('@@STYLE@@', booking_css)
           .replace('@@DATA@@', encode({'copy': data['copy']})).replace('@@SCRIPT@@', booking_js))
booking = booking.replace('@@MARK@@', logo)
booking = booking.replace('</title>', '</title>\n' + favicons, 1)
(OUT / 'booking.html').write_text(booking + licenses, encoding='utf8')
print('booking.html', (OUT / 'booking.html').stat().st_size)
