"""Studio check: loads, tabs render, export produces a working five-chapter portable site."""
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
    check('seven tabs', tabs == ['galleryCms', 'linksCms', 'servicesCms', 'sets', 'library', 'pages', 'backup'])
    check('published gallery opens first', pg.get_attribute("nav [data-tab=galleryCms]", "aria-pressed") == "true")
    check('no Inbox or Metrics tab or metrics view', pg.locator('nav [data-tab=inbox], nav [data-tab=metrics], #reading, #livedata, #inboxdata, .kpis, .chart, .readings').count() == 0 and 'Metrics' not in pg.inner_text('nav') and 'Inbox' not in pg.inner_text('nav'))
    pg.click('[data-tab=galleryCms]')
    check('Gallery CMS requires sign-in', 'Sign in to manage the gallery' in pg.text_content('#workspace'))
    pg.click('[data-tab=linksCms]')
    check('Links CMS requires sign-in', 'Sign in to manage public links' in pg.text_content('#workspace'))
    pg.click('[data-tab=servicesCms]')
    check('Services CMS requires sign-in', 'Sign in to manage services' in pg.text_content('#workspace'))

    # The sandbox keeps the draft open while Studio opens sibling pages.
    pg.click('#preview')
    frame = pg.frame_locator('#live iframe')
    frame.locator('#enter').click()
    frame.locator('.onward').click()
    expect(frame.locator('#platforms')).to_be_focused()
    frame.locator('#service3 summary').click()
    for selector, destination in [('[data-choice="15"]', 'booking.html?service=15')]:
        with pg.context.expect_page(timeout=5000) as popup:
            frame.locator(selector).click()
        child = popup.value
        child.wait_for_load_state()
        check('preview opens ' + destination, child.url == page_path.parent.as_uri() + '/' + destination)
        child.close()
    check('preview leaves Studio in place', pg.url == page_path.as_uri() and pg.is_visible('#live'))
    pg.click('#close')

    for tab, marker in [('sets', 'Collections'), ('library', 'Photo details'), ('pages', 'Page text'), ('backup', 'Backups')]:
        pg.click(f'nav [data-tab="{tab}"]')
        pg.wait_for_timeout(120)
        check('tab %s renders %s' % (tab, marker), marker in pg.text_content('#workspace'))

    pg.click('nav [data-tab="backup"]')
    check('backup copy no longer mentions metrics', 'metric' not in pg.text_content('#workspace').lower())
    stores = pg.evaluate("new Promise(r=>{const q=indexedDB.open('makayla-moon-studio-1');q.onsuccess=()=>{r(Array.from(q.result.objectStoreNames).sort());q.result.close()};q.onerror=()=>r(['error'])})")
    check('new database creates no metrics store', stores == ['drafts'])
    check('backup copy explains portable export', 'booking.html' in pg.text_content('#workspace') and 'Moon Letters' not in pg.text_content('#workspace'))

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
        legacy.readings=[{date:'2026-12-14',email:452}]
        const transfer=new DataTransfer()
        transfer.items.add(new File([JSON.stringify(legacy)],'legacy.json',{type:'application/json'}))
        const input=document.querySelector('#restore')
        input.files=transfer.files
        input.dispatchEvent(new Event('change'))
    }""")
    expect(pg.locator('#notice')).to_have_text('Backup restored.')
    check('old backup keeps its photo and drops retired fields', pg.evaluate('Object.hasOwn(draft.photos,"pff") && !Object.hasOwn(draft.links,"Support") && !Object.hasOwn(draft.slots,"booking") && !Object.hasOwn(draft.palettes,"booking")'))
    check('old backup readings key is ignored', pg.evaluate("!Object.hasOwn(draft,'readings')"))

    # An existing browser database keeps its retired metrics store and readings untouched.
    legacy = b.new_page(viewport=dict(width=1440, height=900))
    legacy.on('pageerror', lambda e: errors.append('legacy pageerror: %s' % e))
    legacy.goto(page_path.as_uri())
    expect(legacy.locator('#state')).not_to_contain_text('Opening')
    # Rebuild what an earlier Studio left behind: version 2 with a metrics store and readings.
    legacy.evaluate("""async () => {
        const name='makayla-moon-studio-1'
        if(db)db.close()
        await new Promise((resolve,reject)=>{const del=indexedDB.deleteDatabase(name);del.onsuccess=resolve;del.onerror=()=>reject(del.error)})
        const made=await new Promise((resolve,reject)=>{
            const open=indexedDB.open(name,2)
            open.onupgradeneeded=()=>{const s=open.result;s.createObjectStore('drafts');s.createObjectStore('metrics')}
            open.onsuccess=()=>resolve(open.result);open.onerror=()=>reject(open.error)
        })
        await new Promise((resolve,reject)=>{const tx=made.transaction(['drafts','metrics'],'readwrite');tx.objectStore('drafts').put(structuredClone(draft),'draft');tx.objectStore('metrics').put([{date:'2026-12-14',email:452}],'readings');tx.oncomplete=resolve;tx.onerror=()=>reject(tx.error)})
        made.close()
    }""")
    # Count later transactions on the metrics store: Studio must open none.
    legacy.add_init_script("""window.metricTransactions=0
        const originalTransaction=IDBDatabase.prototype.transaction
        IDBDatabase.prototype.transaction=function(names,mode){const list=Array.isArray(names)?names:[names];if(list.includes('metrics'))window.metricTransactions++;return originalTransaction.call(this,names,mode)}""")
    legacy.reload()
    expect(legacy.locator('#state')).not_to_contain_text('Opening')
    check('existing database opens on the gallery tab with no metrics view', legacy.get_attribute('nav [data-tab=galleryCms]', 'aria-pressed') == 'true' and legacy.locator('.kpis,.chart,.readings').count() == 0)
    check('existing metrics store is not opened', legacy.evaluate('window.metricTransactions') == 0)
    kept = legacy.evaluate("""async () => {
        const made=await new Promise((resolve,reject)=>{const open=indexedDB.open('makayla-moon-studio-1');open.onsuccess=()=>resolve(open.result);open.onerror=()=>reject(open.error)})
        const names=Array.from(made.objectStoreNames).sort().join(','),version=made.version
        const stored=await new Promise((resolve,reject)=>{const get=made.transaction('metrics').objectStore('metrics').get('readings');get.onsuccess=()=>resolve(get.result);get.onerror=()=>reject(get.error)})
        made.close()
        return JSON.stringify({names,version,stored})
    }""")
    expected_kept = '{"names":"drafts,metrics","version":2,"stored":[{"date":"2026-12-14","email":452}]}'
    check('existing metrics store and readings are kept unchanged', kept == expected_kept)
    if kept != expected_kept:
        print('  legacy database result:', kept[:200])
    legacy.close()

    # Export via the download
    with pg.expect_download() as dl:
        pg.click('#export')
    dl.value.save_as(str(export_path))
    check('export downloaded', export_path.exists() and export_path.stat().st_size > 1000000)

    # Load the portable export without hosted media dependencies.
    ex = b.new_page(viewport=dict(width=1440, height=900))
    ex.on('pageerror', lambda e: errors.append('export pageerror: %s' % e))
    ex.goto(export_path.as_uri())
    ex.evaluate('document.fonts.ready')
    ex.click('#enter')
    ex.wait_for_selector('#etiquette')
    check('export: exact five chapters and no retired link', ex.eval_on_selector_all('main>section', 'els=>els.map(e=>e.id)') == ['home','platforms','gallery','services','etiquette'] and ex.locator('a[href="https://example.invalid/retired"]').count() == 0)
    check('export: marker 05', '05' in ex.text_content('.marker .meter'))
    check('export: newsletter absent', ex.locator('#letters,#lettersForm,a[href*="newsletter"],a[href$="#letters"]').count() == 0)
    ex.click('.opener')
    ex.wait_for_selector('#overview[open]')
    check('export: five menu destinations', ex.locator('#overview .tile').count() == 5)
    ex.keyboard.press('Escape')
    check('export: embedded photographs', ex.eval_on_selector_all('main img', "els=>els.length>0&&els.every(e=>(e.getAttribute('src')||e.dataset.original||'').startsWith('data:image/'))"))
    check('export: standalone homepage has no Studio link', ex.locator('a[href="studio.html"]').count() == 0 and dl.value.suggested_filename == 'index.html')
    ex.close()

    check('no studio errors', not errors)
    for e in errors[:8]:
        print('  ', e)
    b.close()

export_path.unlink(missing_ok=True)
print('%d/%d checks passed' % (passed, passed + failed))
sys.exit(1 if failed else 0)
