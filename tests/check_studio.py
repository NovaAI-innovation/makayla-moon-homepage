"""Studio check: loads, tabs render, export produces a working letters-inclusive site."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright, expect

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
    expect(pg.locator('#state')).not_to_contain_text('Opening')

    check('studio loads, draft open', 'draft' in pg.text_content('#state').lower() or 'memory' in pg.text_content('#state').lower())
    tabs = pg.eval_on_selector_all('nav [data-tab]', 'els=>els.map(e=>e.dataset.tab)')
    check('five tabs', tabs == ['metrics', 'sets', 'library', 'pages', 'backup'])
    check('metrics opens first', 'Audience overview' in pg.text_content('#workspace'))

    # The sandbox keeps the draft open while Studio opens sibling pages.
    pg.click('#preview')
    frame = pg.frame_locator('#live iframe')
    frame.locator('#enter').click()
    frame.locator('.onward').click()
    expect(frame.locator('#platforms')).to_be_focused()
    frame.locator('#service3 summary').click()
    for selector, destination in [('[data-choice="15"]', 'booking.html?service=15'),
                                  ('#letters a[href="newsletter.html"]', 'newsletter.html')]:
        with pg.context.expect_page(timeout=5000) as popup:
            frame.locator(selector).click()
        child = popup.value
        child.wait_for_load_state()
        check('preview opens ' + destination, child.url == page_path.parent.as_uri() + '/' + destination)
        child.close()
    check('preview leaves Studio in place', pg.url == page_path.as_uri() and pg.is_visible('#live'))
    pg.click('#close')

    # metrics dashboard: sample data, chart, add reading, persistence in IndexedDB
    check('five KPI cards', pg.locator('.card').count() == 5)
    check('chart plots every sample reading', pg.locator('.chart circle').count() == 12)
    check('sample rows are labelled', pg.locator('.sampleTag').count() == 12)
    pg.click('button[data-act="series"][data-id="visits"]')
    check('trend switches series', 'Site visits' in pg.get_attribute('.chart', 'aria-label'))
    pg.click('button[data-act="addReading"]')
    pg.wait_for_selector('#reading[open]')
    check('blank reading starts empty, not prefilled from samples', pg.input_value('#reading input[name=email]') == '')
    pg.fill('#reading input[name=date]', '2026-12-15')
    pg.fill('#reading input[name=email]', '460')
    pg.fill('#reading input[name=sms]', '101')
    pg.fill('#reading input[name=visits]', '1200')
    pg.fill('#reading input[name=inquiries]', '10')
    pg.click('#reading button[type=submit]')
    pg.wait_for_timeout(300)
    check('first real reading replaces samples', pg.locator('.readings tbody tr').count() == 1 and pg.locator('.sampleTag').count() == 0)
    pg.reload()
    expect(pg.locator('#state')).not_to_contain_text('Opening')
    pg.wait_for_timeout(250)
    check('readings survive reload', pg.locator('.readings tbody tr').count() == 1 and '460' in pg.text_content('.card b'))
    with pg.expect_download() as csv:
        pg.click('button[data-act="csv"]')
    check('CSV export downloads', csv.value.suggested_filename.endswith('.csv'))

    for tab, marker in [('sets', 'Collections'), ('library', 'Photo details'), ('pages', 'Page text'), ('backup', 'Backups')]:
        pg.click(f'nav [data-tab="{tab}"]')
        pg.wait_for_timeout(120)
        check('tab %s renders %s' % (tab, marker), marker in pg.text_content('#workspace'))

    pg.click('nav [data-tab="backup"]')
    check('backup copy mentions in-page newsletter', 'included in the page itself' in pg.text_content('#workspace'))

    # Simulate the schema of an existing browser draft and its equivalent backup.
    pg.evaluate("""async () => {
        const legacy=structuredClone(draft)
        legacy.links.Support='https://example.invalid/retired'
        legacy.slots.booking='pff'
        legacy.palettes.booking='rose'
        legacy.photos.pff={...legacy.photos.p0,alt:'Previously assigned photo'}
        await new Promise((resolve,reject)=>{
            const tx=db.transaction('drafts','readwrite')
            tx.objectStore('drafts').put(legacy,'draft')
            tx.oncomplete=resolve
            tx.onerror=reject
        })
    }""")
    pg.reload()
    expect(pg.locator('#state')).not_to_contain_text('Opening')
    pg.click('nav [data-tab="pages"]')
    check('old draft hides the retired link and slot', pg.locator('[data-key="links.Support"],[data-key="slots.booking"]').count() == 0)
    check('old draft keeps its unassigned photo', pg.evaluate('Object.hasOwn(draft.photos,"pff")'))
    pg.once('dialog', lambda dialog: dialog.accept())
    pg.evaluate("""() => {
        const legacy=structuredClone(draft)
        legacy.links.Support='https://example.invalid/retired'
        legacy.slots.booking='pff'
        legacy.palettes.booking='rose'
        const transfer=new DataTransfer()
        transfer.items.add(new File([JSON.stringify(legacy)],'legacy.json',{type:'application/json'}))
        const input=document.querySelector('#restore')
        input.files=transfer.files
        input.dispatchEvent(new Event('change'))
    }""")
    expect(pg.locator('#notice')).to_have_text('Backup restored.')
    check('old backup keeps its photo and drops retired fields', pg.evaluate('Object.hasOwn(draft.photos,"pff") && !Object.hasOwn(draft.links,"Support") && !Object.hasOwn(draft.slots,"booking") && !Object.hasOwn(draft.palettes,"booking")'))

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
    check('export: six chapters and no retired link', ex.eval_on_selector_all('main>section', 'els=>els.length') == 6 and ex.locator('a[href="https://example.invalid/retired"]').count() == 0)
    check('export: marker 06', '06' in ex.text_content('.marker .meter'))
    ex.fill('#letterEmail', 'export-check@example.com')
    ex.check('#letterConsent')
    ex.click('#lettersForm button.primary')
    ex.wait_for_selector('#lettersResult:not([hidden])')
    check('export: letters form works', 'export-check@example.com' in ex.text_content('#lettersResult'))
    check('export: standalone homepage has no Studio link', ex.locator('a[href="studio.html"]').count() == 0 and dl.value.suggested_filename == 'index.html')
    ex.close()

    check('no studio errors', not errors)
    for e in errors[:8]:
        print('  ', e)
    b.close()

export_path.unlink(missing_ok=True)
print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
