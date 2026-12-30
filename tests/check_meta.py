"""Story 7.1 / FR39 / D2-G15: public metadata, indexing exclusions and the sitemap.

Builds twice in temporary directories so the assertions run against real output:
  1. no canonical origin -> relative-safe tags only, no sitemap, no og image
  2. --base-url set     -> absolute canonical, og:url, og:image plus sitemap.xml and og.png
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
passed = failed = 0


def check(name, cond, detail=''):
    global passed, failed
    ok = bool(cond)
    passed += ok
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ' :: ' + str(detail)))


def build(out, *args):
    proc = subprocess.run([sys.executable, '-I', str(ROOT / 'tools' / 'build.py'), str(out), *args],
                          capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode == 0, proc.stderr or proc.stdout
    return out


def robots(html):
    found = re.findall(r'<meta name="robots" content="([^"]*)">', html)
    assert len(found) == 1, 'expected exactly one robots directive, got %r' % (found,)
    return found[0]


BASE = 'https://example.invalid'
tmp = Path(tempfile.mkdtemp(prefix='mmmeta-'))
try:
    plain = build(tmp / 'plain', '--visitors')
    index = (plain / 'index.html').read_text(encoding='utf8')

    check('index is indexable', robots(index) == 'index,follow', robots(index))
    check('booking stays excluded', robots((plain / 'booking.html').read_text(encoding='utf8')).startswith('noindex'))
    check('studio stays excluded', robots((plain / 'studio.html').read_text(encoding='utf8')).startswith('noindex'))
    check('no unresolved template tokens', '@@' not in index)
    check('description present', '<meta name="description" content="' in index)
    check('open graph title present', '<meta property="og:title" content="Makayla Moon' in index)
    check('twitter card present', '<meta name="twitter:card" content="summary_large_image">' in index)
    check('no invented canonical without a base', 'rel="canonical"' not in index and 'og:url' not in index)
    check('no sitemap without a base', not (plain / 'sitemap.xml').exists())

    based = build(tmp / 'based', '--visitors', '--base-url=' + BASE)
    bindex = (based / 'index.html').read_text(encoding='utf8')

    check('canonical is absolute', '<link rel="canonical" href="%s/index.html">' % BASE in bindex)
    check('og:url is absolute', '<meta property="og:url" content="%s/index.html">' % BASE in bindex)
    check('og:image is absolute', '<meta property="og:image" content="%s/src/media/og.png">' % BASE in bindex)
    check('og image ships with the artifact', (based / 'src' / 'media' / 'og.png').is_file())

    sitemap = (based / 'sitemap.xml').read_text(encoding='utf8')
    check('sitemap is well formed', sitemap.startswith('<?xml') and '</urlset>' in sitemap)
    locs = re.findall(r'<loc>([^<]+)</loc>', sitemap)
    check('sitemap lists only the public page', locs == [BASE + '/index.html'], locs)
    check('sitemap omits studio and booking', not any(p in sitemap for p in ('studio', 'booking')))

    # FR39 second half: exclusion is a directive, never the access control.
    studio = (based / 'studio.html').read_text(encoding='utf8')
    check('studio exclusion restated with the artifact', robots(studio).startswith('noindex'))
    check('no credentials in public metadata',
          not re.search(r'(api[_-]?key|secret|password|token)\s*[=:]', bindex, re.I))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
