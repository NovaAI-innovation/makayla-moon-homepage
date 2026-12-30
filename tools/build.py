"""Build the deployable pages from this repo's sources.

Outputs dist/index.html, dist/studio.html, dist/booking.html.
Standard library only. Run from anywhere: python tools/build.py [out_dir] [--visitors]
"""
from pathlib import Path
from urllib.parse import urlsplit
import base64
import json
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent.parent   # repo root
SRC = HERE / 'src'
PAGES = SRC / 'pages'
LOOK = HERE / 'look'
visitors = False
api = ''
same_origin = False
paths = []
email_config = None
no_email = False
for _arg in sys.argv[1:]:
    if _arg == '--visitors':
        visitors = True
    elif _arg == '--no-email':
        no_email = True
    elif _arg.startswith('--emailjs-public='):
        values = _arg.split('=', 1)[1].split(',')
        if len(values) != 3 or not all(re.fullmatch(r'[A-Za-z0-9_-]+', v) for v in values):
            sys.exit('Expected --emailjs-public=SERVICE_ID,TEMPLATE_ID,PUBLIC_KEY (approved public identifiers only)')
        email_config = {'service_id': values[0], 'template_id': values[1], 'public_key': values[2]}
    elif _arg.startswith('--api='):
        _value = _arg.split('=', 1)[1].strip()
        if _value == 'self':
            same_origin = True
        else:
            api = _value
    else:
        paths.append(_arg)
if no_email:
    email_config = None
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

# Resolve the public library and the five chapter images used by pageId().
data = json.loads(read('content.json'))
data['sets'] = sets = [s for s in data['sets'] if s['visible']]
if not sets or any(not s['photos'] for s in sets):
    sys.exit('Each public collection needs photos and at least one must be visible.')
if set(data['slots']) != {'home', 'platforms', 'services', 'etiquette'}:
    sys.exit('Expected image slots for home, platforms, services and etiquette.')
# Owner decision D14: only retained chapter images need menu tiles; gallery photos remain public.
tiles = set(data['slots'].values()) | {sets[0]['photos'][0]}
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

# base.css + home.css keep the original single-stylesheet byte stream and cascade order.
site_css = re.sub(r'url\((media/[^)]+\.woff2)\)', lambda m: 'url(' + embed(SRC / m[1]) + ')',
                  read('styles/base.css') + '\n' + read('styles/home.css'))
fonts = '<style>' + site_css.split(':root', 1)[0] + '</style>'
look_css = (LOOK / 'looks.css').read_text(encoding='utf8')
css = '\n'.join([site_css, read('styles/editorial.css'), look_css])
identity = fill((LOOK / 'looks.js').read_text(encoding='utf8'))
# Chapter/footer markup lives in src/partials/home/; this single registry fixes their order.
# It stays a LITERAL template so ${...} interpolates at call time, as it did inline.
markup = ''.join(read('partials/home/' + n + '.html') for n in
                 ('home', 'platforms', 'gallery', 'services', 'etiquette', 'footer'))
# Order matters: content.js defines esc/content used by everything after it.
scripts = '\n'.join(['const PAGE_MARKUP=()=>`' + markup + '`',
                    read('scripts/shared/content.js'), read('scripts/shared/services.js'), identity,
                    read('scripts/home/gallery.js'), read('scripts/home/chapters.js'),
                    read('scripts/home/layout.js'), read('scripts/home/navigation.js'),
                    read('scripts/home/panels.js'), read('scripts/home/collections.js'),
                    read('scripts/home/entry.js')])
licenses = '<!--\n' + '\n'.join(line.rstrip() for f in ['OFL-cormorantgaramond.txt', 'OFL-inter.txt'] for line in read(f).splitlines()) + '\n-->'
logo = embed(LOOK / 'Makayla-Moon-Canonical.png')
favicons = ''.join('<link rel="icon" type="image/png" sizes="%dx%d" href="%s">' % (s, s, embed(LOOK / f'favicon-{s}.png')) for s in (64, 32, 16))

def origin_of(url):
    parts = urlsplit(url)
    return parts.scheme + '://' + parts.netloc


def with_runtime(text, config, head_only=False):
    """Public read-service configuration. No credentials ever enter the artifact.

    head_only widens only the page's own policy. Studio embeds the homepage
    template, whose closed policy must stay closed; without this the
    first-match replacement widens the template and leaves Studio unreachable.
    """
    if config.get('api') or config.get('sameOrigin'):
        connect = ["'self'"]
        if config.get('api'):
            connect.append(origin_of(config['api']))
        connect = list(dict.fromkeys(connect))
        scope, sep, rest = text.partition('</head>') if head_only else (text, '', '')
        # Index starts with connect-src 'none'.
        if "connect-src 'none'" in scope:
            scope = scope.replace("connect-src 'none'", 'connect-src ' + ' '.join(connect), 1)
        elif "connect-src 'self'" in scope:
            scope = scope.replace("connect-src 'self'", 'connect-src ' + ' '.join(connect), 1)
        if config.get('api'):
            media = origin_of(config['api'])
            scope = scope.replace("default-src 'self' data:;",
                                "default-src 'self' data:; img-src 'self' data: blob: " + media + ';', 1)
        text = scope + sep + rest
    script = '<script type="application/json" id="runtime">' + encode(config) + '</script>\n'
    return text.replace('<script type="application/json" id="content">',
                        script + '<script type="application/json" id="content">', 1)


RUNTIME_EMPTY = {'api': '', 'sameOrigin': False, 'timeout': 1200}
runtime = {'api': api, 'sameOrigin': same_origin, 'timeout': 1200}
# Canonical public origin for absolute metadata and the sitemap (D2/G15). It is never
# invented here: the owner supplies it with --base-url. Relative tags work without it.
base_url = next((a.split('=', 1)[1].rstrip('/') for a in sys.argv[1:] if a.startswith('--base-url=')), '')

def social_meta():
    desc = ('Edmonton-based adult companion, digital artist and content creator. '
            'Service menu, curated gallery, etiquette and booking requests.')
    tags = ['<meta name="robots" content="index,follow">',
            '<meta name="description" content="%s">' % desc,
            '<meta property="og:type" content="website">',
            '<meta property="og:site_name" content="Makayla Moon">',
            '<meta property="og:title" content="Makayla Moon · Moonrise">',
            '<meta property="og:description" content="%s">' % desc,
            '<meta name="twitter:card" content="summary_large_image">',
            '<meta name="twitter:title" content="Makayla Moon · Moonrise">',
            '<meta name="twitter:description" content="%s">' % desc]
    if base_url:
        tags += ['<link rel="canonical" href="%s/index.html">' % base_url,
                 '<meta property="og:url" content="%s/index.html">' % base_url,
                 '<meta property="og:image" content="%s/src/media/og.png">' % base_url,
                 '<meta property="og:image:alt" content="Makayla Moon crescent-profile crest">',
                 '<meta name="twitter:image" content="%s/src/media/og.png">' % base_url]
    return '\n'.join(tags)

# Only emitted when a canonical origin is known: a sitemap of relative URLs is invalid.
extra_outputs = set()
if base_url:
    extra_outputs = {'sitemap.xml', 'src/media/og.png'}



def page(name, **fields):
    source = (PAGES / name).read_text(encoding='utf8').replace('</title>', '</title>\n' + favicons, 1)
    return fill(source, MARK=logo, **fields)

index = with_runtime(page('index.html', META=social_meta(), STYLE=css.replace(fern, asset(fern)), SCRIPT=scripts, DATA=encode(hosted)), runtime)
# Booking reads only the published projection; its email request never goes to the CMS.
booking_api = api.rstrip('/') + '/v1/content' if api else '/v1/content' if same_origin else ''
if api and not re.fullmatch(r"https?://[A-Za-z0-9.\-\[\]:]+(?:/[A-Za-z0-9._~/-]*)?", api):
    sys.exit('Expected an HTTP(S) API base without credentials, query or fragment.')
booking_connect = ['https://api.emailjs.com'] if email_config else []
if booking_api:
    booking_connect.append("'self'" if same_origin else booking_api)
booking = page('booking.html', STYLE=site_css + '\n' + look_css, PAGESTYLE=read('styles/booking.css'),
               DATA=encode({'copy': data['copy']}), EMAIL_CONFIG=encode(email_config),
               EMAIL_CONNECT=' '.join(booking_connect) or "'self'",
               BOOKING_API=encode(booking_api),
               SCRIPT="'use strict'\n" + read('scripts/shared/services.js') + '\n' + read('scripts/booking/request.js'))

if visitors:
    expected = {'index.html', 'booking.html', 'studio.html'} | extra_outputs | {'src/' + f for f in assets}
    extra = {p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file()} - expected
    if extra:
        sys.exit(f'Use a fresh visitor directory. Unexpected files: {sorted(extra)}')

# Studio starts with the public collections and photos. Drafts stay in the browser.
template = with_runtime(page('index.html', META=social_meta(), STYLE=css.replace(fern, embed(SRC / fern)),
                             SCRIPT=scripts, DATA='@@DATA@@'), RUNTIME_EMPTY) + licenses
data['photos'] = {k: {**v, 'src': embed(SRC / v['src'])} for k, v in photos.items()}
studio = page('studio.html', STYLE=fonts + '<style>' + read('styles/studio.css') + '</style>',
              SCRIPT=read('scripts/shared/content.js') + '\nconst template=' + encode(template) + '\n' + read('scripts/studio/editor.js'),
              SEED=encode(data))
# Studio reaches the API only when an origin is configured; the artifact never carries credentials.
write_page('studio.html', with_runtime(studio, runtime, head_only=True))

for f in sorted(assets):
    dest = OUT / 'src' / f
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / f, dest)
write_page('index.html', index)
if base_url:
    import datetime
    (OUT / 'src' / 'media').mkdir(parents=True, exist_ok=True)
    shutil.copyfile(LOOK / 'Makayla-Moon-Canonical.png', OUT / 'src' / 'media' / 'og.png')
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
               '  <url><loc>%s/index.html</loc><lastmod>%s</lastmod></url>\n'
               '</urlset>\n' % (base_url, datetime.date.today().isoformat()))
    (OUT / 'sitemap.xml').write_text(sitemap, encoding='utf8')
    print('sitemap.xml', len(sitemap))

write_page('booking.html', booking)
