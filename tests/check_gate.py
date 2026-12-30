"""Story 1.2: age gate operability, persistence, expiry and storage failure."""
import sys, json, time
from pathlib import Path
from threading import Thread
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'dist'
passed = failed = 0
errors = []

def check(name, cond, extra=''):
    global passed, failed
    ok = bool(cond)
    passed += ok
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + (('  <- ' + str(extra)) if not ok and extra else ''))

class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

srv = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
Thread(target=srv.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d' % srv.server_port

def fresh(browser, seed=None, block_set=False, viewport=None):
    """Open a page with a controlled storage state before any page script runs."""
    ctx = browser.new_context(viewport=viewport or dict(width=1440, height=900))
    pg = ctx.new_page()
    pg.set_default_timeout(4000)
    pg.on('pageerror', lambda e: errors.append('pageerror: %s' % e))
    if block_set:
        # Keep reads working; only writes fail, mimicking quota/privacy storage failure.
        pg.add_init_script("Storage.prototype.setItem=function(){throw new Error('storage blocked')}")
    elif seed is not None:
        pg.add_init_script("localStorage.setItem('ageVerified', %s)" % json.dumps(seed))
    return ctx, pg

try:
    with sync_playwright() as p:
        b = p.chromium.launch()

        # --- AC1: keyboard operable, confirmation continues to the intended section ---
        ctx, pg = fresh(b)
        reqs = []
        pg.on('request', lambda r: reqs.append(r.url))
        pg.goto(BASE + '/index.html#gallery', wait_until='domcontentloaded')
        check('gate shown on first visit', pg.is_visible('#enter'))
        check('site not yet revealed', pg.is_hidden('#site'))
        # AC: no public collection request before confirmation.
        offsite = [u for u in reqs if not (u.startswith(BASE) or u.startswith('data:') or u.startswith('blob:'))]
        check('no off-origin request before confirmation', not offsite, offsite[:3])
        # AC: keyboard operation.
        pg.keyboard.press('Tab')
        check('Tab reaches the Enter control', pg.evaluate('document.activeElement.id') == 'enter',
              pg.evaluate('document.activeElement.id'))
        pg.keyboard.press('Enter')
        pg.wait_for_selector('#site:not([hidden])')
        check('Enter confirms with the keyboard', pg.is_visible('#home'))
        # AC: confirmation continues to the intended section from a shared link.
        check('continued to the linked section', pg.evaluate('location.hash') == '#gallery', pg.evaluate('location.hash'))
        check('linked chapter takes focus', pg.evaluate('document.activeElement && document.activeElement.id') == 'gallery',
              pg.evaluate('document.activeElement && document.activeElement.id'))
        ctx.close()

        # --- AC1: exiting does not grant entry ---
        ctx, pg = fresh(b)
        pg.goto(BASE + '/index.html#services', wait_until='domcontentloaded')
        pg.click('#exit')
        check('Exit keeps the site hidden', pg.is_hidden('#site'))
        check('Exit offers a way back to the gate', pg.is_visible('#return'))
        check('Exit stores no confirmation', pg.evaluate("localStorage.getItem('ageVerified')") is None)
        pg.click('#return')
        check('Return restores the gate controls', pg.is_visible('#enter'))
        pg.goto(BASE + '/index.html', wait_until='domcontentloaded')
        check('after Exit a reload still prompts', pg.is_visible('#enter'))
        ctx.close()

        # --- AC2: valid confirmation bypasses the prompt ---
        ctx, pg = fresh(b, seed=json.dumps({'at': int(time.time() * 1000) - 60_000}))
        pg.goto(BASE + '/index.html', wait_until='domcontentloaded')
        check('valid confirmation bypasses the gate', pg.is_visible('#home') and pg.is_hidden('#enter'))
        ctx.close()

        # --- AC2: invalid or expired confirmation does not bypass ---
        for label, seed in [
            ('expired', json.dumps({'at': int(time.time() * 1000) - 31 * 86400000})),
            ('at the 30-day boundary', json.dumps({'at': int(time.time() * 1000) - 30 * 86400000 - 60_000})),
            ('not JSON', '"garbage"'),
            ('missing timestamp', json.dumps({'ok': True})),
            ('string timestamp', json.dumps({'at': '2020-01-01'})),
            ('future timestamp', json.dumps({'at': int(time.time() * 1000) + 86400000}))]:
            ctx, pg = fresh(b, seed=seed)
            pg.goto(BASE + '/index.html', wait_until='domcontentloaded')
            check('%s confirmation re-prompts' % label, pg.is_visible('#enter') and pg.is_hidden('#site'))
            ctx.close()

        # --- AC2: session survives a storage failure without repeated prompts ---
        ctx, pg = fresh(b, block_set=True)
        pg.goto(BASE + '/index.html#platforms', wait_until='domcontentloaded')
        check('storage-blocked visit still prompts once', pg.is_visible('#enter'))
        pg.click('#enter')
        pg.wait_for_selector('#site:not([hidden])')
        check('confirmation works when storage writes fail', pg.is_visible('#home'))
        check('session fallback keeps the visitor confirmed', pg.evaluate('ageConfirmed()') is True)
        # Navigate within the page; the visitor must not be asked again.
        pg.evaluate("navigate('services')")
        check('in-page navigation does not re-prompt', pg.is_visible('#site') and pg.is_visible('#services'))
        check('no confirmation was persisted', pg.evaluate("localStorage.getItem('ageVerified')") is None)
        ctx.close()

        check('no page errors', not errors, errors[:3])
        b.close()
finally:
    srv.shutdown()

print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
