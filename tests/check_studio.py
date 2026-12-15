"""Studio check: loads, tabs render, export produces a working letters-inclusive site."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

page_path = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / 'dist/studio.html'
export_path = page_path.parent / 'studio-export-test.html'
errors = []
passed = failed = 0

def check(name, cond):
    global passed, failed
    passed += bool(cond)
    failed += not bool(cond)
    print(('PASS ' if cond else 'FAIL ') + name)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport=dict(width=1440, height=900))
    pg.on('pageerror', lambda e: errors.append('pageerror: %s' % e))
    pg.on('console', lambda m: errors.append('console.%s: %s' % (m.type, m.text)) if m.type == 'error' else None)
    pg.goto(page_path.as_uri())
    pg.wait_for_function("document.querySelector('#state') && !/Opening/.test(document.querySelector('#state').textContent)")

    check('studio loads, draft open', 'draft' in pg.text_content('#state').lower() or 'memory' in pg.text_content('#state').lower())
    tabs = pg.eval_on_selector_all('nav [data-tab]', 'els=>els.map(e=>e.dataset.tab)')
    check('four tabs', tabs == ['sets', 'library', 'pages', 'backup'])

    for tab, marker in [('sets', 'Collections'), ('library', 'Photo details'), ('pages', 'Page text'), ('backup', 'Backups')]:
        pg.click(f'nav [data-tab="{tab}"]')
        pg.wait_for_timeout(120)
        check('tab %s renders %s' % (tab, marker), marker in pg.text_content('#workspace'))

    pg.click('nav [data-tab="backup"]')
    check('backup copy mentions in-page newsletter', 'included in the page itself' in pg.text_content('#workspace'))

    # Export via the download
    with pg.expect_download() as dl:
        pg.click('#export')
    dl.value.save_as(str(export_path))
    check('export downloaded', export_path.exists() and export_path.stat().st_size > 1000000)

    # Load the export standalone and run the letters round trip on it
    ex = b.new_page(viewport=dict(width=1440, height=900))
    ex.on('pageerror', lambda e: errors.append('export pageerror: %s' % e))
    ex.goto(export_path.as_uri())
    ex.evaluate('document.fonts.ready')
    ex.click('#enter')
    ex.wait_for_selector('#letters')
    check('export: 7 sections', ex.eval_on_selector_all('main>section', 'els=>els.length') == 7)
    check('export: marker 07', '07' in ex.text_content('.marker .meter'))
    ex.fill('#letterEmail', 'export-check@example.com')
    ex.check('#letterConsent')
    ex.click('#lettersForm button.primary')
    ex.wait_for_selector('#lettersResult:not([hidden])')
    check('export: letters form works', 'export-check@example.com' in ex.text_content('#lettersResult'))
    check('export: footer studio link', ex.locator('footer a[href="studio.html"]').count() == 1)
    ex.close()

    check('no studio errors', not errors)
    for e in errors[:8]:
        print('  ', e)
    b.close()

export_path.unlink(missing_ok=True)
print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
