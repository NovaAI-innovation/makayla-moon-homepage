"""Story 1.4: published collections load at runtime without hiding failure.

Fixture-driven only: a local server stands in for the planned public read service,
so nothing here depends on a deployed API or on later stories.
"""
import json
import subprocess
import sys
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent.parent
OUT = Path('/tmp/story14-dist')
passed = failed = 0
errors = []


def poll(page, expr, timeout=8.0, interval=0.05):
    """Poll a page expression from Python: the built CSP forbids in-page eval."""
    import time
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if page.evaluate(expr):
                return True
        except Exception:
            pass
        time.sleep(interval)
    return False


def check(name, cond, extra=''):
    global passed, failed
    ok = bool(cond)
    passed += ok
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + (('  <- ' + str(extra)) if not ok and extra else ''))


SERVICES = [
    {'service_id': 3, 'group': 'local', 'name': 'The Ideal Rendezvous', 'duration': '2 hours',
     'price': 90000, 'order': 1},
    {'service_id': 10, 'group': 'stay', 'name': 'Full Night & Day', 'duration': '24 hours',
     'price': 600000, 'order': 2},
    {'service_id': 99, 'group': 'nonsense', 'name': 'Rejected group', 'order': 3},
    {'service_id': 4, 'group': 'local', 'name': '', 'order': 4},
]
LINKS = [
    {'platform': 'Instagram', 'url': 'https://instagram.test/makayla', 'order': 1},
    {'platform': 'TikTok', 'url': 'https://tiktok.test/@makayla', 'order': 2},
    {'platform': 'Shop', 'url': 'javascript:alert(1)', 'order': 3},
    {'platform': 'New & <Platform>', 'url': 'https://new-platform.test/makayla', 'order': 4},
]
GALLERY = [
    {'src': 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7',
     'alt': 'Fixture frame one', 'caption': 'Fixture one', 'focus_x': 40, 'focus_y': 60, 'order': 1},
    {'src': 'data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7',
     'alt': 'Fixture frame two', 'caption': 'Fixture two', 'order': 2},
]

MODE = {'value': 'live', 'requests': [], 'inm': []}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_GET(self):
        if self.path.startswith('/v1/content'):
            MODE['requests'].append(self.path)
            MODE['inm'].append(self.headers.get('If-None-Match'))
            mode = MODE['value']
            if mode == 'error':
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(b'{"error":{"code":"boom","message":"nope"}}')
                return
            if mode == 'empty':
                body = json.dumps({'gallery': [], 'services': [], 'links': []}).encode()
            elif mode == 'partial':
                body = json.dumps({'gallery': GALLERY, 'links': None}).encode()
            else:
                body = json.dumps({'gallery': GALLERY, 'services': SERVICES, 'links': LINKS}).encode()
            etag = '"fixture-1"'
            if mode == 'live' and self.headers.get('If-None-Match') == etag:
                self.send_response(304)
                self.send_header('ETag', etag)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('ETag', etag)
            self.send_header('Cache-Control', 'public, max-age=300')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        rel = self.path.split('?')[0].lstrip('/') or 'index.html'
        target = (OUT / rel).resolve()
        if not str(target).startswith(str(OUT.resolve())) or not target.is_file():
            self.send_error(404)
            return
        data = target.read_bytes()
        ctype = {'.html': 'text/html; charset=utf-8', '.webp': 'image/webp',
                 '.png': 'image/png', '.js': 'text/javascript'}.get(target.suffix, 'application/octet-stream')
        self.send_response(200)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


subprocess.run([sys.executable, str(HERE / 'tools' / 'build.py'), str(OUT), '--api=self'],
               check=True, capture_output=True)

srv = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d' % srv.server_port
VERIFIED = "localStorage.setItem('ageVerified',JSON.stringify({at:Date.now()}))"

try:
    with sync_playwright() as pw:
        browser = pw.chromium.launch()

        # --- age gate precedes collection loading ---
        MODE['value'] = 'live'; MODE['requests'] = []
        ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
        pg = ctx.new_page(); pg.set_default_timeout(6000)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(BASE + '/index.html', wait_until='load')
        check('no collection request before age confirmation', MODE['requests'] == [], MODE['requests'])
        check('age gate is showing', pg.is_visible('#entry'))
        pg.click('#enter')
        pg.wait_for_selector('#site:not([hidden])')
        check("live collection applied within the wait", poll(pg, 'document.querySelectorAll("#gallery .issue").length===1'))
        check('exactly one collection request after confirmation', len(MODE['requests']) == 1, MODE['requests'])
        ctx.close()

        # --- valid response replaces the seed ---
        MODE['value'] = 'live'; MODE['requests'] = []; MODE['inm'] = []
        ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
        ctx.add_init_script(VERIFIED)
        pg = ctx.new_page(); pg.set_default_timeout(6000)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(BASE + '/index.html', wait_until='load')
        pg.wait_for_selector('#site:not([hidden])')
        check("live collection applied within the wait", poll(pg, 'document.querySelectorAll("#gallery .issue").length===1'))
        check('live gallery replaces the seed',
              pg.eval_on_selector_all('#gallery .issue', 'e=>e.length') == 1)
        pg.click('#cover')
        check('live gallery item is the published one',
              'Fixture' in pg.get_attribute('#cover img', 'alt'), pg.get_attribute('#cover img', 'alt'))
        pg.keyboard.press('Escape')

        # Services are a public collection on the shell. Items with an unknown group or a
        # blank name must be dropped; only the two valid IDs may survive.
        local_ids = pg.eval_on_selector_all('#service0 a.rate', 'e=>e.map(x=>x.getAttribute("data-choice"))')
        stay_ids = pg.eval_on_selector_all('#service1 a.rate', 'e=>e.map(x=>x.getAttribute("data-choice"))')
        check('live services replace the seed in the shell', local_ids == ['3'] and stay_ids == ['10'],
              (local_ids, stay_ids))
        all_choices = pg.eval_on_selector_all('#services [data-choice]',
                                              'e=>e.map(x=>x.getAttribute("data-choice"))')
        check('invalid service items are rejected',
              '99' not in all_choices and '03' not in all_choices and
              set(['3', '10']) <= set(all_choices), all_choices)
        # text_content, not inner_text: a closed <details> hides its body from inner_text.
        local_text = pg.text_content('#service0') or ''
        check('minor-unit price renders as dollars', '$900' in local_text, local_text[:160])
        check('live service name is shown', 'The Ideal Rendezvous' in local_text, local_text[:160])

        # Footer social links legitimately repeat a platform, so compare the set.
        hrefs = pg.eval_on_selector_all('#platforms a[target=_blank]',
                                        'e=>e.map(x=>x.getAttribute("href"))')
        check('live links replace the seed',
              set(hrefs) == {'https://instagram.test/makayla', 'https://tiktok.test/@makayla', 'https://new-platform.test/makayla'} and
              'javascript' not in ' '.join(hrefs), hrefs)
        check('new platform label is rendered as text',
              pg.get_by_role('link', name='New & <Platform>, opens in a new tab').count() == 1)
        check('non-http link is not rendered',
              'javascript:' not in pg.content())
        check('no stale empty/unavailable notice on success', pg.is_hidden('#collectionState'))
        check('ETag was returned and no If-None-Match was sent first', MODE['inm'] == [None], MODE['inm'])

        # --- ETag revalidation reuses cached content ---
        pg.reload(wait_until='load')
        pg.wait_for_selector('#site:not([hidden])')
        check("live collection applied within the wait", poll(pg, 'document.querySelectorAll("#gallery .issue").length===1'))
        check('second visit sends If-None-Match', MODE['inm'][-1] == '"fixture-1"', MODE['inm'])
        check('304 still renders published collections',
              {'https://instagram.test/makayla',
               'https://tiktok.test/@makayla', 'https://new-platform.test/makayla'} <= set(
                  pg.eval_on_selector_all('#platforms a[target=_blank]',
                                          'e=>e.map(x=>x.getAttribute("href"))')))
        ctx.close()

        # --- a real empty result is not a failure ---
        MODE['value'] = 'empty'; MODE['requests'] = []
        ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
        ctx.add_init_script(VERIFIED)
        ctx.add_init_script("localStorage.removeItem('makayla.public.content')")
        pg = ctx.new_page(); pg.set_default_timeout(6000)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(BASE + '/index.html', wait_until='load')
        pg.wait_for_selector('#site:not([hidden])')
        poll(pg, '!document.getElementById("collectionState").hidden')
        notice = pg.inner_text('#collectionState')
        check('empty result is stated as empty, not as a failure',
              'no services are published yet' in notice and 'could not' not in notice.lower(), notice)
        check('empty result does not claim a last-known fallback',
              'last published version' not in notice, notice)
        check('empty result leaves other sections intact', pg.is_visible('#platforms'))
        check('empty gallery has no published items or open action', pg.locator('#gallery .issue').count() == 0 and pg.locator('#gallery [data-group]').count() == 0)
        check('empty links do not resurrect seed destinations', pg.locator('#platforms a[target=_blank]').count() == 0)
        check('empty services do not resurrect seed choices', pg.locator('#services a[data-choice]').count() == 0)
        ctx.close()

        # --- an unavailable service falls back and says so ---
        MODE['value'] = 'error'; MODE['requests'] = []
        ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
        ctx.add_init_script(VERIFIED)
        ctx.add_init_script("localStorage.removeItem('makayla.public.content')")
        pg = ctx.new_page(); pg.set_default_timeout(6000)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(BASE + '/index.html', wait_until='load')
        pg.wait_for_selector('#site:not([hidden])')
        poll(pg, '!document.getElementById("collectionState").hidden')
        notice = pg.inner_text('#collectionState')
        check('failure names the last-known fallback', 'showing the last published version' in notice, notice)
        check('failure states the reason', 'answered 500' in notice, notice)
        check('failure keeps the seed gallery on screen',
              pg.eval_on_selector_all('#gallery .issue', 'e=>e.length') >= 1)
        check('failure leaves the booking form usable',
              pg.eval_on_selector_all('#site section', 'e=>e.length') >= 5)
        ctx.close()

        # --- a partial payload does not break other sections ---
        MODE['value'] = 'partial'; MODE['requests'] = []
        ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
        ctx.add_init_script(VERIFIED)
        ctx.add_init_script("localStorage.removeItem('makayla.public.content')")
        pg = ctx.new_page(); pg.set_default_timeout(6000)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.goto(BASE + '/index.html', wait_until='load')
        pg.wait_for_selector('#site:not([hidden])')
        check("live collection applied within the wait", poll(pg, 'document.querySelectorAll("#gallery .issue").length===1'))
        check('partial payload still applies the gallery',
              pg.eval_on_selector_all('#gallery .issue', 'e=>e.length') == 1)
        check('absent collection keeps the seed rather than breaking',
              pg.eval_on_selector_all('#platforms a[target=_blank]', 'e=>e.length') >= 1)
        check('partial payload raises no page error', not errors, errors[:3])
        ctx.close()

        check('no page errors across the run', not errors, errors[:3])
        browser.close()
finally:
    srv.shutdown()

print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
