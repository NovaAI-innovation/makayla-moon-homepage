"""Story 7.2: inspect the public Pages artifact for private data and credentials.

The scanner checks output files, public configuration, and CMS seed data for leaked
credentials/private fields. Negative controls prove both pattern and file-boundary checks work.
"""
import json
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


# High-confidence credential shapes only: a loose keyword scan flags image bytes.
SECRETS = {
    'private key block': re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----'),
    'aws access key': re.compile(r'\bAKIA[0-9A-Z]{16}\b'),
    'jwt / supabase key': re.compile(r'\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}'),
    'stripe live key': re.compile(r'\bsk_live_[0-9A-Za-z]{16,}'),
    'twilio account sid': re.compile(r'\bAC[0-9a-f]{32}\b'),
    'assigned secret value': re.compile(r'(?i)\b(api[_-]?key|secret|password|auth[_-]?token|service_role)\b\s*[:=]\s*["\'][^"\'\s]{8,}'),
}

# Private first-release fields. Booking request submission is email-only; CMS drafts and
# visitor contact/request details remain private. Booking lifecycle and product metrics are
# deliberately excluded from this release's acceptance contract.
PRIVATE_KEYS = ['drafts', 'full_name', 'email', 'phone', 'additional_info', 'private_data']
PUBLIC_PAGES = {'index.html', 'booking.html', 'studio.html'}
TEXT_SUFFIXES = {'.html', '.xml', '.json', '.js', '.css', '.txt', '.svg'}


def unexpected_files(files):
    """Return files outside the explicit Pages surface and public media tree."""
    return [f for f in files if not (
        f in PUBLIC_PAGES or f == 'sitemap.xml' or
        (f.startswith('src/media/') and f.lower().endswith(('.webp', '.png')))
    )]


def build(out):
    proc = subprocess.run([sys.executable, '-I', str(ROOT / 'tools' / 'build.py'), str(out),
                           '--visitors', '--base-url=https://example.invalid'],
                          capture_output=True, text=True, cwd=ROOT)
    assert proc.returncode == 0, proc.stderr or proc.stdout


def text_files(root):
    for p in sorted(root.rglob('*')):
        if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES:
            yield p, p.read_text(encoding='utf8', errors='replace')


def scan(root):
    found = []
    for p, text in text_files(root):
        for label, rx in SECRETS.items():
            m = rx.search(text)
            if m:
                found.append('%s in %s' % (label, p.relative_to(root).as_posix()))
        for key in PRIVATE_KEYS:
            if re.search(r'"%s"\s*:' % re.escape(key), text):
                found.append('private key %s in %s' % (key, p.relative_to(root).as_posix()))
    return found


tmp = Path(tempfile.mkdtemp(prefix='mmart-'))
try:
    out = tmp / 'visitors'
    build(out)

    files = sorted(p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file())
    pages = {f for f in files if f.endswith('.html')}
    media = {f for f in files if f.startswith('src/media/')}

    check('exactly three public pages', pages == PUBLIC_PAGES, pages)
    unexpected = unexpected_files(files)
    check('every emitted file is an allowlisted public page or image asset', not unexpected, unexpected)
    check('no source file is published', not any(f.endswith(('content.json', 'src/studio.html')) and not f.startswith('src/media/') for f in files), files)
    check('no build or tool script published', not any(f.startswith(('tools/', 'tests/')) for f in files), files)
    check('media are images only', all(f.lower().endswith(('.webp', '.png')) for f in media), media)

    findings = scan(out)
    check('no credential or private-data value in the artifact', not findings, findings)

    # The artifact must not be able to reach an API at all until one is configured.
    index = (out / 'index.html').read_text(encoding='utf8')
    booking = (out / 'booking.html').read_text(encoding='utf8')
    studio = (out / 'studio.html').read_text(encoding='utf8')
    # Booking must not be able to reach any third-party origin. 'self' is allowed for its
    # own asset loads; anything else would leak a request off-site.
    booking_connect = re.search(r"connect-src ([^;]+);", booking).group(1).split()
    check('booking page reaches no third-party origin',
          set(booking_connect) <= {"'self'"}, booking_connect)
    check('studio page forbids connections', "default-src 'none'" in studio)
    check('public runtime config carries no api origin',
          json.loads(re.search(r'<script type="application/json" id="runtime">(.*?)</script>', index).group(1))['api'] == '')

    # Seed data must be public content only: no drafts, no metric readings.
    seed = json.loads(re.search(r'<script type="application/json" id="content">(.*?)</script>', studio, re.S).group(1))
    check('studio seed holds no draft or metrics store',
          not ({'drafts', 'readings', 'metrics'} & set(seed)), sorted(seed))
    check('studio seed is the public content document',
          {'links', 'copy', 'photos', 'sets'} <= set(seed), sorted(seed))

    # Negative control: the same scan must catch planted data in a copy of the artifact.
    planted = tmp / 'planted'
    shutil.copytree(out, planted)
    (planted / 'leak.txt').write_text(
        'TWILIO=AC' + '0' * 32 + '\nkey="sk_live_' + 'a' * 20 + '"\n{"full_name": "Private Example"}\n',
        encoding='utf8')
    caught = scan(planted)
    check('negative control: planted credential is detected', any('twilio' in c or 'stripe' in c for c in caught), caught)
    check('negative control: planted private field is detected', any('full_name' in c for c in caught), caught)
    check('negative control: unexpected private file is rejected',
          unexpected_files(files + ['private/legacy-record.json']) == ['private/legacy-record.json'],
          unexpected_files(files + ['private/legacy-record.json']))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
