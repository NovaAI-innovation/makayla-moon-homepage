"""Functional check of the built index.html: gate, retained sections and navigation."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

page_path = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'dist/index.html'
errors = []
passed = failed = 0

def check(name, cond):
    global passed, failed
    ok = bool(cond)
    passed += ok
    failed += not ok
    print(('PASS ' if ok else 'FAIL ') + name)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport=dict(width=1440, height=900))
    # Story 1.2 / D1: a stored confirmation skips the gate. These checks
    # exercise the gate itself, so start every navigation unconfirmed.
    pg.add_init_script("try{localStorage.removeItem('ageVerified')}catch(e){}")
    pg.on('pageerror', lambda e: errors.append('pageerror: %s' % e))
    pg.on('console', lambda m: errors.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    pg.goto(page_path.as_uri())
    pg.evaluate('document.fonts.ready')

    check('gate renders', pg.is_visible('#enter'))
    check('crest stamp present', pg.locator('.stamp .insignia').count() == 1)
    check('entry kicker shows city', 'Edmonton' in pg.text_content('#entry .kicker'))
    pg.click('#enter')
    pg.wait_for_selector('#etiquette')
    check('site revealed', pg.is_visible('#home'))

    check('5 homepage chapters', pg.eval_on_selector_all('main>section', 'els=>els.length') == 5)
    check('marker reads 05', '05' in pg.text_content('.marker .meter'))
    check('masthead carries only menu + emblem', pg.locator('header .request').count() == 0 and pg.locator('header .opener').count() == 1)
    check('no visitor link to Studio', pg.locator('a[href="studio.html"]').count() == 0)
    pg.click('header.mast .opener')
    pg.wait_for_selector('#overview[open]')
    check('menu shows five tiles', pg.locator('#overview .tile').count() == 5 and pg.text_content('#overview .controls span').strip().endswith('/ 05'))
    pg.keyboard.press('Escape')

    check('exact retained chapter order', pg.eval_on_selector_all('main>section', 'els=>els.map(e=>e.id)') == ['home','platforms','gallery','services','etiquette'])
    check('newsletter UI and links absent', pg.locator('#letters,#lettersForm,a[href*="newsletter"],a[href$="#letters"]').count() == 0)
    pg.goto('about:blank')
    pg.goto(page_path.as_uri()+'#letters')
    pg.click('#enter')
    check('retired fragment resolves to home', pg.url.endswith('#home'))
    check('retired fragment focuses the home chapter', pg.evaluate("document.activeElement&&document.activeElement.id")=='home')

    check('no page errors', not errors)
    for e in errors[:8]:
        print('  ', e)
    b.close()

print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
