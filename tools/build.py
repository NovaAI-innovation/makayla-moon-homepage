"""Build the deployable pages from this repo's sources.

Outputs dist/index.html, dist/studio.html, dist/newsletter.html, dist/booking.html.
Standard library only. Run from anywhere: python tools/build.py [out_dir] [--visitors]
"""
from pathlib import Path
import base64
import json
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent.parent   # repo root
SRC = HERE / 'src'
LOOK = HERE / 'look'
visitors = '--visitors' in sys.argv
paths = [arg for arg in sys.argv[1:] if arg != '--visitors']
default_output = HERE / 'dist'
if visitors:
    default_output /= 'visitors'
OUT = Path(paths[0]).resolve() if paths else default_output
if OUT in (HERE, SRC):
    sys.exit('The repository root and src/ cannot be used as build output. Use dist/.')
OUT.mkdir(parents=True, exist_ok=True)

def read(f):
    return (SRC / f).read_text(encoding='utf8')

def embed(f):
    mime = {'.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2'}[f.suffix]
    return 'data:' + mime + ';base64,' + base64.b64encode(f.read_bytes()).decode()

def encode(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')


def fill(text, **values):
    """Catch stale template hooks before publishing a partial page."""
    tokens = re.findall(r'@@([A-Z_]+)@@', text)
    if sorted(tokens) != sorted(values):
        sys.exit(f'Expected template fields {sorted(values)}, found {tokens}')
    return re.sub(r'@@([A-Z_]+)@@', lambda m: values[m[1]], text)

def write_page(name, text):
    path = OUT / name
    path.write_text(text + licenses, encoding='utf8')
    print(name, path.stat().st_size)

# Resolve the public library and the six chapter images used by pageId().
data = json.loads(read('content.json'))
data['sets'] = sets = [s for s in data['sets'] if s['visible']]
if not sets or any(not s['photos'] for s in sets):
    sys.exit('Each public collection needs photos and at least one must be visible.')
if set(data['slots']) != {'home', 'platforms', 'services', 'etiquette'}:
    sys.exit('Expected image slots for home, platforms, services and etiquette.')
letters = sets[min(1, len(sets) - 1)]['photos']
tiles = set(data['slots'].values()) | {sets[0]['photos'][0], letters[min(1, len(letters) - 1)]}
refs = tiles.union(*(s['photos'] for s in sets))
missing = refs.difference(data['photos'])
if missing:
    sys.exit(f'Unknown public photo IDs: {sorted(missing)}')
photos = {k: v for k, v in data['photos'].items() if k in refs}

# Only referenced assets travel with the three visitor pages.
assets = set()
def asset(f):
    if not re.fullmatch(r'media/(?:tiles/)?[^/\\:]+[.](?:webp|png)', f):
        sys.exit(f'Invalid visitor media path: {f}')
    assets.add(f)
    return 'src/' + f

fern = 'media/fern.png'
hosted = {**data, 'photos': {}}
for key, photo in photos.items():
    filename = Path(photo['src']).name
    item = {**photo, 'src': asset(photo['src']), 'thumb': embed(SRC / 'media/thumbs' / filename)}
    if key in tiles:
        item['tile'] = asset('media/tiles/' + filename)
    hosted['photos'][key] = item

site_css = re.sub(r'url\((media/[^)]+\.woff2)\)', lambda m: 'url(' + embed(SRC / m[1]) + ')', read('site.css'))
fonts = '<style>' + site_css.split(':root', 1)[0] + '</style>'
look_css = (LOOK / 'looks.css').read_text(encoding='utf8')
css = '\n'.join([site_css, read('editorial.css'), look_css])
identity = fill((LOOK / 'looks.js').read_text(encoding='utf8'),
                SILK_LEFT=embed(LOOK / 'silk-left.png'), SILK_RIGHT=embed(LOOK / 'silk-right.png'))
scripts = '\n'.join([read('shared.js'), read('services.js'), identity, read('editorial.js'), read('site.js')])
licenses = '<!--\n' + '\n'.join(line.rstrip() for f in ['OFL-cormorantgaramond.txt', 'OFL-inter.txt'] for line in read(f).splitlines()) + '\n-->'
logo = embed(LOOK / 'Makayla-Moon-Canonical.png')
favicons = ''.join('<link rel="icon" type="image/png" sizes="%dx%d" href="%s">' % (s, s, embed(LOOK / f'favicon-{s}.png')) for s in (64, 32, 16))

def page(name, **fields):
    source = read(name).replace('</title>', '</title>\n' + favicons, 1)
    return fill(source, MARK=logo, **fields)

index = page('index.html', STYLE=css.replace(fern, asset(fern)), SCRIPT=scripts, DATA=encode(hosted))
newsletter = page('newsletter.html', FONTS=fonts)
booking = page('booking.html', STYLE=site_css + '\n' + look_css, DATA=encode({'copy': data['copy']}),
               SCRIPT="'use strict'\n" + read('services.js') + '\n' + read('booking-script.js'))

if visitors:
    expected = {'index.html', 'booking.html', 'newsletter.html'} | {'src/' + f for f in assets}
    extra = {p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file()} - expected
    if extra:
        sys.exit(f'Use a fresh visitor directory. Unexpected files: {sorted(extra)}')
else:
    # Studio embeds this same homepage, with portable media and a slot for its draft.
    template = page('index.html', STYLE=css.replace(fern, embed(SRC / fern)),
                    SCRIPT=scripts, DATA='@@DATA@@') + licenses
    data['photos'] = {k: {**v, 'src': embed(SRC / v['src'])} for k, v in photos.items()}
    studio = page('studio.html', STYLE=fonts + '<style>' + read('studio.css') + '</style>',
                  SCRIPT=read('shared.js') + '\nconst template=' + encode(template) + '\n' + read('studio.js'),
                  SEED=encode(data))
    write_page('studio.html', studio)

for f in sorted(assets):
    dest = OUT / 'src' / f
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / f, dest)
write_page('index.html', index)
write_page('newsletter.html', newsletter)
write_page('booking.html', booking)
