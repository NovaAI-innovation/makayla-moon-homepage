"""Story 1.3: services comparable in place, choice carried into booking by stable ID."""
import sys
from pathlib import Path
from threading import Thread
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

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

# The six groups recorded for the deployed site, in order.
ESTABLISHED = ['In person', 'Extended stays', 'Travel', 'Remote', 'Deposits & cancellations', 'Details & options']
# The five travel arrangements the deployed site presents separately.
TRAVEL = ['Drive me to you', 'Sponsored tours', 'Fly me to you', 'Travel together', 'A special FMTY offering']

try:
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport=dict(width=1440, height=900))
        pg = ctx.new_page()
        pg.set_default_timeout(5000)
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.add_init_script("localStorage.setItem('ageVerified',JSON.stringify({at:Date.now()}))")
        pg.goto(BASE + '/index.html#services', wait_until='domcontentloaded')
        pg.wait_for_selector('#site:not([hidden])')

        # --- AC1: the retained Services section is readable in place ---
        titles = [t.split('\n')[-1].strip() for t in pg.eval_on_selector_all('#services details > summary', 'e=>e.map(x=>x.textContent.trim())')]
        check('services section is the visitor-facing one', pg.is_visible('#services'))
        for group in ESTABLISHED:
            check('group present: %s' % group,
                  any(group.lower() in t.lower() for t in titles), titles)

        # open every group so all copy is rendered and readable
        for i in range(len(titles)):
            pg.click('#service%d summary' % i)
        pg.click('#service0 summary')

        travel = pg.inner_text('#service2')
        check('five travel arrangements presented separately',
              all(name.lower() in travel.lower() for name in TRAVEL), TRAVEL)
        check('travel headings are exactly five',
              pg.eval_on_selector_all('#service2 h4', 'e=>e.length') == 5)
        check('travel terms: four-hour radius', 'four hours' in travel.lower())
        check('travel terms: international $1,500', '$1,500' in travel)
        check('travel terms: FMTY split-day four-day booking', 'four-day' in travel.lower())

        details = pg.inner_text('#service5')
        check('In-date extension at $400/hr documented', 'In-date extension' in details and '$400/hr' in details)
        check('Incall detail documented with day/night deposit', 'Incall' in details and '$89' in details and '$180' in details)

        # --- AC2: stable service ID, not list position, reaches booking ---
        pg.goto(BASE + '/booking.html?service=13', wait_until='domcontentloaded')
        check('valid ID 13 preselects Four Days', pg.input_value('#service') == '13', pg.input_value('#service'))
        check('selection summary names that service', 'Four Days' in pg.text_content('#selection'), pg.text_content('#selection'))
        pg.goto(BASE + '/booking.html?service=0', wait_until='domcontentloaded')
        check('valid ID 0 preselects its own service', pg.input_value('#service') == '0')

        ids = pg.eval_on_selector_all('#service option', 'e=>e.map(x=>x.value).filter(Boolean)')
        check('option values are the stable IDs 0-18', ids == [str(i) for i in range(19)], ids)

        # --- AC2: invalid or missing ID preselects nothing ---
        for label, url in [('out-of-range', '?service=99'), ('non-numeric', '?service=abc'),
                           ('negative', '?service=-1'), ('missing', ''), ('empty', '?service=')]:
            pg.goto(BASE + '/booking.html' + url, wait_until='domcontentloaded')
            check('%s ID preselects no service' % label, pg.input_value('#service') == '',
                  pg.input_value('#service'))
            check('%s ID leaves the summary hidden' % label, pg.is_hidden('#selection'))

        # --- Story 6.3: a bookmark for a removed service is explained, never silently rerouted ---
        # Serve the real built page with only service 3 removed from its seed: exactly what a
        # build without that service contains. No network: every request is answered from memory.
        removed_url = BASE + '/booking.html?service=3'
        html = (ROOT / 'booking.html').read_text(encoding='utf8')
        seed3 = "{id:3,group:'local',name:'The Ideal Rendezvous',duration:'2 hours',price:900},"
        assert html.count(seed3) == 1, 'seed entry for service 3 must appear exactly once'
        html = html.replace(seed3, '')
        pg.route('**/*', lambda route: route.fulfill(status=200, content_type='text/html',
                                                    body=html) if route.request.url == removed_url
                 else route.continue_())
        pg.goto(removed_url, wait_until='domcontentloaded')
        check('removed-service bookmark preselects no service', pg.input_value('#service') == '', pg.input_value('#service'))
        check('removed-service bookmark leaves the summary hidden', pg.is_hidden('#selection'))
        check('removed service is absent from the choices',
              '3' not in pg.eval_on_selector_all('#service option', 'e=>e.map(x=>x.value)'))
        check('removed-service bookmark shows an explanation',
              pg.is_visible('#goneService') and 'does not match a current service' in pg.text_content('#goneService'),
              pg.text_content('#goneService'))
        check('removed-service notice never names a replacement service',
              all(name not in pg.text_content('#goneService') for name in
                  ['Coffee or cocktail', 'Meet & Greet', 'Stay Awhile', 'The Real Deal']),
              pg.text_content('#goneService'))
        # A valid service on the same stripped page still preselects: the notice is not a blanket failure.
        pg.unroute('**/*')
        pg.route('**/*', lambda route: route.fulfill(status=200, content_type='text/html',
                                                    body=html) if route.request.url == BASE + '/booking.html?service=4'
                 else route.continue_())
        pg.goto(BASE + '/booking.html?service=4', wait_until='domcontentloaded')
        check('valid service still preselects on the same page', pg.input_value('#service') == '4', pg.input_value('#service'))
        check('valid service shows no removed-service notice', pg.is_hidden('#goneService'))
        pg.unroute('**/*')

        # --- ID links from the home section carry the ID, not the row index ---
        pg.goto(BASE + '/index.html#services', wait_until='domcontentloaded')
        pg.wait_for_selector('#site:not([hidden])')
        for i in range(7):
            pg.click('#service%d summary' % i)
        carried = pg.eval_on_selector_all('#services [data-choice]', 'e=>e.map(x=>x.getAttribute("data-choice"))')
        check('home service links carry stable IDs', set(carried) <= {str(i) for i in range(19)}, carried)
        check('home service links reach booking.html?service=',
              pg.eval_on_selector_all('#services [data-choice]', 'e=>e.every(x=>x.getAttribute("href")==="booking.html?service="+x.getAttribute("data-choice"))'))

        check('no page errors', not errors, errors[:3])
        b.close()
finally:
    srv.shutdown()

print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
