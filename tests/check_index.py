"""Functional check of the built index.html: gate, sections, nav, letters form."""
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
    pg.on('pageerror', lambda e: errors.append('pageerror: %s' % e))
    pg.on('console', lambda m: errors.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    pg.goto(page_path.as_uri())
    pg.evaluate('document.fonts.ready')

    check('gate renders', pg.is_visible('#enter'))
    check('crest stamp present', pg.locator('.stamp .insignia').count() == 1)
    check('entry kicker shows city', 'Edmonton' in pg.text_content('#entry .kicker'))
    pg.click('#enter')
    pg.wait_for_selector('#letters')
    check('site revealed', pg.is_visible('#home'))

    check('6 sections in DOM', pg.eval_on_selector_all('main>section', 'els=>els.length') == 6)
    check('marker reads 06', '06' in pg.text_content('.marker .meter'))
    check('no #booking section', pg.locator('#booking').count() == 0)
    check('no links to #booking', pg.locator('a[href="#booking"]').count() == 0)
    check('masthead carries only menu + emblem', pg.locator('header .request').count() == 0 and pg.locator('header .opener').count() == 1)
    check('footer #letters link', pg.locator('footer a[href="#letters"]').count() == 1)
    check('footer studio link', pg.locator('footer a[href="studio.html"]').count() == 1)
    pg.click('.mast .opener, .baseline .directoryLink[data-menu], header [data-menu] >> nth=0')
    pg.wait_for_selector('#overview[open]')
    check('menu has Newsletter->#letters', pg.locator('#overview .extras a[href="#letters"]').count() == 1)
    check('menu shows 01..07 tiles', pg.text_content('#overview .controls span').strip() != '')
    pg.keyboard.press('Escape')

    # letters form round trip
    pg.fill('#letterEmail', 'guest@example.com')
    pg.check('#letterConsent')
    pg.click('#lettersForm button.primary')
    pg.wait_for_selector('#lettersResult:not([hidden])')
    check('success shows email', 'guest@example.com' in pg.text_content('#lettersResult'))
    check('signup page linked', pg.locator('#letters a[href="newsletter.html"]').count() == 1)
    pg.click('#lettersReset')
    check('reset restores form', pg.is_visible('#lettersForm'))

    # consent gating
    pg.fill('#letterEmail', 'bad-email')
    pg.click('#lettersForm button.primary')
    check('invalid email blocked', pg.is_hidden('#lettersResult') or pg.is_visible('#lettersForm'))

    # hashing/routing to letters
    pg.click('a[href="#letters"]:visible >> nth=0')
    pg.wait_for_timeout(400)
    check('hash routed to letters', pg.url.endswith('#letters'))
    top = pg.evaluate("document.getElementById('letters').getBoundingClientRect().top")
    check('letters scrolled into view', abs(top) < inner_height if (inner_height := 900) else False)

    check('no page errors', not errors)
    for e in errors[:8]:
        print('  ', e)
    b.close()

print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
