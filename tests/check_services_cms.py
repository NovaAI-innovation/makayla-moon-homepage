"""Story 6.3 full-stack Services CMS check: local, deterministic, no network.

The REAL built Worker runs behind a loopback harness with a deterministic store, and the
REAL built Studio page (built with --api pointing at that harness) is driven through its
own sign-in and Services tab. Every write is asserted against the public /v1/content.
Requires the separate backend repository (owner decision D11); set MAKAYLA_API_DIR to override.
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
BACKEND = Path(os.environ.get('MAKAYLA_API_DIR', '/a0/usr/workdir/backend'))
ESBUILD = BACKEND / 'node_modules/.bin/esbuild'
passed = failed = 0


def check(name, cond, extra=''):
    global passed, failed
    ok = bool(cond)
    passed += ok
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name + (('  <- ' + str(extra)) if not ok and extra != '' else ''))


def free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def run():
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        tmp = Path(temp)
        bundle, dist = tmp / 'worker.mjs', tmp / 'dist'
        subprocess.run([str(ESBUILD), 'src/index.ts', '--bundle', '--platform=node',
                        '--format=esm', '--outfile=' + str(bundle)], cwd=BACKEND, check=True)
        port = free_port()
        base = 'http://127.0.0.1:%d' % port
        subprocess.run([sys.executable, '-I', str(ROOT / 'tools/build.py'), str(dist),
                        '--api=' + base], cwd=ROOT, check=True)

        def api(path, method='GET', body=None, token=None, key=None):
            data = None if body is None else json.dumps(body).encode()
            req = urllib.request.Request(base + path, method=method, data=data)
            req.add_header('content-type', 'application/json')
            if token:
                req.add_header('authorization', 'Bearer ' + token)
            if key:
                req.add_header('idempotency-key', key)
            try:
                with urllib.request.urlopen(req, timeout=5) as r:
                    raw = r.read()
                    return r.status, json.loads(raw) if raw else None, dict(r.headers)
            except urllib.error.HTTPError as e:
                raw = e.read()
                return e.code, json.loads(raw) if raw else None, dict(e.headers)

        harness = subprocess.Popen(['node', str(ROOT / 'tests/services_cms_harness.mjs'),
                                    str(bundle), str(dist), str(port)])
        try:
            for _ in range(100):
                try:
                    if api('/v1/content')[0] == 200:
                        break
                except (urllib.error.URLError, ConnectionError, OSError):
                    time.sleep(0.1)
            else:
                check('harness starts', False)
                return
            check('harness starts', True)

            fields = dict(service_id=3, name='The Ideal Rendezvous', group='local', duration='2 hours',
                          price=90000, note=None, description='Two hours together.',
                          details='Edmonton dates require a 20% deposit.', location=True, timing=True, order=3)
            # --- anonymous callers cannot modify service data (real router) ---
            check('anonymous list is refused', api('/v1/studio/content/services')[0] == 401)
            check('anonymous create is refused',
                  api('/v1/studio/content/services', 'POST', dict(slug='service-3', fields=fields),
                      key='anon-key-1')[0] == 401)

            browser = pw.chromium.launch()
            errors = []
            ctx = browser.new_context(viewport=dict(width=1440, height=900))
            pg = ctx.new_page()
            pg.on('pageerror', lambda e: errors.append(str(e)))
            pg.goto(base + '/studio.html')
            expect(pg.locator('#state')).not_to_contain_text('Opening')
            pg.click('nav [data-tab=servicesCms]')
            check('Services tab requires sign-in',
                  'Sign in to manage services.' in pg.text_content('#servicesCmsBox'))
            # Real two-step sign-in through the Studio UI; the fixture accepts any code.
            pg.click('#signin')
            pg.fill('#signemail', 'owner@example.test')
            pg.click('#signgo')
            pg.wait_for_selector('#signcode')
            pg.fill('#signcode', '123456')
            pg.click('#signgo')
            expect(pg.locator('#session')).to_contain_text('Signed in as')
            pg.wait_for_selector('#servicesCmsItem')
            check('signed-in tab lists the empty collection',
                  pg.eval_on_selector_all('#servicesCmsItem option', 'e=>e.map(x=>x.value)') == [''])
            token = pg.evaluate('session.token')

            def choose(slug):
                pg.select_option('#servicesCmsItem', slug)

            def save():
                pg.click('#servicesCmsForm button[type=submit]')

            def status():
                return pg.text_content('#servicesCmsStatus')

            def new_service(sid, name, price='900', group='local'):
                choose('')
                pg.fill('#servicesCmsForm [name=service_id]', str(sid))
                pg.fill('#servicesCmsForm [name=name]', name)
                pg.select_option('#servicesCmsForm [name=group]', group)
                pg.fill('#servicesCmsForm [name=duration]', '2 hours')
                pg.fill('#servicesCmsForm [name=price]', price)
                pg.fill('#servicesCmsForm [name=description]', 'Two hours together.')
                pg.fill('#servicesCmsForm [name=details]', 'Edmonton dates require a 20% deposit.')
                pg.fill('#servicesCmsForm [name=order]', '3')

            # --- typed validation: the server refuses, Studio explains, nothing is claimed ---
            new_service(5, '   ')
            save()
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Change not confirmed: Name is required')
            check('invalid typed field is explained', 'Name is required' in status(), status())
            check('invalid item was not created',
                  api('/v1/studio/content/services', token=token)[1]['data'] == [])

            # --- create draft: public collection unchanged ---
            new_service(3, 'The Ideal Rendezvous')
            save()
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Draft saved. Public services unchanged.')
            check('worked item stays selected after save', pg.input_value('#servicesCmsItem') == 'service-3')
            check('draft is not public', api('/v1/content')[1]['services'] == [])
            check('dollar entry is stored as integer minor units',
                  api('/v1/studio/content/services/service-3', token=token)[1]['fields']['price'] == 90000)
            check('price is shown back in dollars', pg.input_value('#servicesCmsForm [name=price]') == '900.00')
            check('id is read-only once the service exists',
                  pg.get_attribute('#servicesCmsForm [name=service_id]', 'readonly') is not None)

            # --- responsive: the same controls stay usable on a phone viewport ---
            # Screenshots are written only when MAKAYLA_SHOT_DIR is set, for visual review.
            shots = os.environ.get('MAKAYLA_SHOT_DIR')
            if shots:
                Path(shots).mkdir(parents=True, exist_ok=True)
                pg.screenshot(path=str(Path(shots) / 'services-tab-1440.png'), full_page=True)
            pg.set_viewport_size(dict(width=390, height=844))
            pg.wait_for_timeout(250)
            client = pg.evaluate('document.documentElement.clientWidth')
            scroll = pg.evaluate('document.documentElement.scrollWidth')
            check('no horizontal overflow on a phone viewport', scroll <= client, (scroll, client))
            inside = pg.evaluate("""() => ['#servicesCmsItem', '#servicesCmsForm [name=name]',
                '#servicesCmsForm [name=price]', '#servicesPublish', '#servicesRemove'].every(s => {
                const r = document.querySelector(s).getBoundingClientRect();
                return r.width > 0 && r.height > 0 && r.left >= 0 &&
                    r.right <= document.documentElement.clientWidth + 1; })""")
            check('every Services control fits a phone viewport', inside)
            if shots:
                pg.screenshot(path=str(Path(shots) / 'services-tab-390.png'), full_page=True)
            pg.set_viewport_size(dict(width=1440, height=900))
            pg.wait_for_timeout(250)

            # --- publish ---
            pg.click('#servicesPublish')
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Publication confirmed.')
            live = api('/v1/content')[1]['services']
            check('published service is public with its typed fields', live == [fields], live)
            check('studio responses are never cached',
                  api('/v1/studio/content/services', token=token)[2].get('cache-control') == 'no-store')

            # --- edit, then publish; the public name follows only the publish ---
            pg.fill('#servicesCmsForm [name=name]', 'The Rendezvous')
            save()
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Draft saved. Public services unchanged.')
            check('unpublished edit is not public',
                  api('/v1/content')[1]['services'][0]['name'] == 'The Ideal Rendezvous')
            pg.click('#servicesPublish')
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Publication confirmed.')
            check('published edit is public', api('/v1/content')[1]['services'][0]['name'] == 'The Rendezvous')

            # --- stale write: another session moved the revision first ---
            cur = api('/v1/studio/content/services/service-3', token=token)[1]
            check('external edit lands on the current revision',
                  api('/v1/studio/content/services/service-3', 'PATCH',
                      dict(revision=cur['revision'], fields=dict(cur['fields'], note='Set elsewhere')),
                      token=token, key='external-key-1')[0] == 200)
            pg.fill('#servicesCmsForm [name=name]', 'Stale Attempt')
            save()
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Change not confirmed')
            check('stale revision is refused and explained', 'reload before saving' in status(), status())
            check('failed save preserves the typed input',
                  pg.input_value('#servicesCmsForm [name=name]') == 'Stale Attempt')
            check('failed save is not public', api('/v1/content')[1]['services'][0]['name'] == 'The Rendezvous')

            # --- remove: gone from the public collection; the id is retired, never reused ---
            pg.click('nav [data-tab=backup]')
            pg.click('nav [data-tab=servicesCms]')
            pg.wait_for_selector('#servicesCmsItem')
            choose('service-3')
            pg.once('dialog', lambda d: d.accept())
            pg.click('#servicesRemove')
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Removal confirmed. This ID stays retired.')
            check('removed service is no longer public', api('/v1/content')[1]['services'] == [])
            check('removed service is no longer listed',
                  'service-3' not in pg.eval_on_selector_all('#servicesCmsItem option', 'e=>e.map(x=>x.value)'))
            new_service(3, 'Rebirth')
            save()
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Change not confirmed')
            check('retired id cannot be recreated', 'already used' in status(), status())
            check('retired id stays absent publicly', api('/v1/content')[1]['services'] == [])

            # --- approved edits appear in the public listing (runtime fetch, decision G2) ---
            new_service(10, 'Weekend Escape', '6000', 'stay')
            save()
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Draft saved')
            pg.click('#servicesPublish')
            expect(pg.locator('#servicesCmsStatus')).to_contain_text('Publication confirmed.')
            home = ctx.new_page()
            home.on('pageerror', lambda e: errors.append(str(e)))
            home.add_init_script("localStorage.setItem('ageVerified',JSON.stringify({at:Date.now()}))")
            home.goto(base + '/index.html', wait_until='load')
            home.wait_for_selector('#site:not([hidden])')
            end = time.time() + 8
            while time.time() < end and not home.locator('#service1 a.rate[data-choice="10"]').count():
                home.wait_for_timeout(100)
            text = home.text_content('#service1') or ''
            check('published service appears in the public listing',
                  'Weekend Escape' in text, text[:160])
            check('public listing prices it in dollars', '$6,000' in text, text[:160])
            check('public listing keeps the stable id in the booking link',
                  home.get_attribute('#service1 a.rate[data-choice="10"]', 'href') == 'booking.html?service=10')
            home.close()

            booking = browser.new_page(viewport={'width':390,'height':844})
            booking.on('pageerror', lambda e: errors.append(str(e)))
            service_reads = []
            booking.on('request', lambda req: service_reads.append(req) if req.url == base+'/v1/content' else None)
            booking.goto(base+'/booking.html?service=10')
            confirm = booking.get_by_role('button', name='I am 21 or older · Continue')
            check('booking waits for age confirmation before reading CMS', confirm.is_visible() and not service_reads)
            confirm.press('Enter')
            expect(booking.locator('#service')).to_have_value('10')
            check('booking uses published service and stable ID',
                  'Weekend Escape' in booking.locator('#service option:checked').inner_text())
            check('booking reads CMS without visitor data', len(service_reads)==1 and service_reads[0].method=='GET'
                  and service_reads[0].post_data is None and 'authorization' not in service_reads[0].headers)
            booking.goto(base+'/booking.html?service=3')
            expect(booking.locator('#goneService')).to_be_visible()
            check('removed booking ID is never silently reselected', booking.locator('#service').input_value()=='')
            booking.route(base+'/v1/content', lambda route: route.fulfill(status=503))
            booking.goto(base+'/booking.html?service=3')
            expect(booking.locator('#bookingServicesStatus')).to_contain_text('built-in list')
            check('booking falls back with a warning on CMS outage', booking.locator('#service').input_value()=='3')
            booking.close()

            # Exercise the other CMS tabs against the same Worker and fixture.
            def verify_platform(expected):
                for width, height in [(390, 844), (1440, 900)]:
                    visitor.set_viewport_size(dict(width=width, height=height))
                    visitor.goto(base + '/index.html', wait_until='load')
                    visitor.wait_for_selector('#site:not([hidden])')
                    links = visitor.locator('#platforms .linkRow a')
                    if expected:
                        expect(links).to_have_count(1)
                        expect(links).to_contain_text(expected)
                        expect(links).to_have_attribute('href', 'https://platform.fixture.invalid/profile')
                    else:
                        expect(links).to_have_count(0)
                    check(f'Platforms {width}: {expected or "removed"}', True)

            visitor = ctx.new_page()
            visitor.on('pageerror', lambda e: errors.append(str(e)))
            visitor.add_init_script("localStorage.setItem('ageVerified',JSON.stringify({at:Date.now()}))")
            for kind, field, original, updated in [
                ('gallery', 'alt', 'Fixture portrait', 'Updated portrait'),
                ('links', 'platform', 'Fixture platform', 'Updated platform'),
            ]:
                tab = kind + 'Cms'
                public = '/v1/content'
                private = '/v1/studio/content/' + kind
                check(kind + ' anonymous list denied', api(private)[0] == 401)
                pg.set_viewport_size(dict(width=390, height=844))
                pg.click('nav [data-tab=' + tab + ']')
                form = pg.locator('#' + tab + 'Form')
                status_line = pg.locator('#' + tab + 'Status')
                item = pg.locator('#' + tab + 'Item')
                expect(form).to_be_visible()
                if kind == 'gallery':
                    form.locator('[name=src]').select_option('fixture-photo')
                else:
                    form.locator('[name=username]').fill('fixture-user')
                    form.locator('[name=url]').fill('https://platform.fixture.invalid/profile')
                name = form.locator('[name=' + field + ']')
                name.fill(original)
                form.locator('button[type=submit]').click()
                expect(status_line).to_contain_text('Draft saved')
                check(kind + ' draft remains selected', bool(item.input_value()) and name.input_value() == original)
                check(kind + ' draft is private', api(public)[1][kind] == [])
                pg.locator('#' + kind + 'Publish').click()
                expect(status_line).to_contain_text('Publication confirmed')
                check(kind + ' publication reaches public API', api(public)[1][kind][0][field] == original)
                if kind == 'links':
                    verify_platform(original)
                name.fill(updated)
                form.locator('button[type=submit]').click()
                expect(status_line).to_contain_text('Draft saved')
                check(kind + ' edit does not leak', api(public)[1][kind][0][field] == original)
                if kind == 'links':
                    verify_platform(original)
                pg.locator('#' + kind + 'Publish').click()
                expect(status_line).to_contain_text('Publication confirmed')
                check(kind + ' published edit reaches public API', api(public)[1][kind][0][field] == updated)
                if kind == 'links':
                    verify_platform(updated)
                pg.once('dialog', lambda d: d.accept())
                pg.locator('#' + kind + 'Remove').click()
                expect(status_line).to_contain_text('Removal confirmed')
                check(kind + ' removed from public API and Studio list',
                      api(public)[1][kind] == [] and item.locator('option').count() == 1)
                if kind == 'links':
                    verify_platform(None)
            visitor.close()

            pg.set_viewport_size(dict(width=1440, height=900))
            pg.click('nav [data-tab=servicesCms]')
            pg.wait_for_selector('#servicesCmsItem')

            # --- revoked session: writes stop and Studio says so (fixture revokes all) ---
            new_service(7, 'Seventh')
            urllib.request.urlopen(
                urllib.request.Request(base + '/__fixture/revoke', method='POST'), timeout=5).read()
            save()
            expect(pg.locator('#session')).to_contain_text('Session expired')
            check('revoked session leaves the editor',
                  'Sign in to manage services.' in pg.text_content('#servicesCmsBox'))
            check('revoked session cannot write',
                  api('/v1/studio/content/services', token=token)[0] == 401)
            check('no page errors', not errors, errors[:3])
            browser.close()
        finally:
            harness.terminate()
            try:
                harness.wait(timeout=5)
            except subprocess.TimeoutExpired:
                harness.kill()
                harness.wait(timeout=5)
        check('harness stopped', harness.poll() is not None)


if not ESBUILD.exists() or not (BACKEND / 'src/index.ts').exists():
    print('SKIP: backend repository not available at %s (set MAKAYLA_API_DIR)' % BACKEND)
    sys.exit(0)
run()
print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)

