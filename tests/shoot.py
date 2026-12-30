"""Render preview screenshots of the built pages at desktop + mobile widths."""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

repo = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
build = repo / 'dist'
out = repo / 'preview'
out.mkdir(exist_ok=True)

shots = [
    ('index.html', 'home', [(1440, 900), (390, 844)], '#home'),
]
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, label, sizes, anchor in shots:
        for w, h in sizes:
            pg = b.new_page(viewport=dict(width=w, height=h), device_scale_factor=1)
            pg.goto((build / name).as_uri() + anchor)
            pg.evaluate('document.fonts.ready')
            if w >= 1440:
                pg.screenshot(path=str(out / ('%s-gate-%d.png' % (label, w))))
            pg.click('#enter')
            pg.wait_for_selector('#site:not([hidden])')
            pg.wait_for_selector(anchor + ':focus')
            pg.wait_for_timeout(900)
            pg.screenshot(path=str(out / ('%s-%d.png' % (label, w))))
            pg.close()
    for label, w, h in [('desktop', 1440, 900), ('mobile', 390, 844)]:
        pg = b.new_page(viewport=dict(width=w, height=h))
        pg.goto((build / 'booking.html').as_uri())
        pg.wait_for_selector('#service')
        pg.evaluate('document.fonts.ready')
        pg.screenshot(path=str(out / ('booking-' + label + '.png')))
        pg.close()
    # studio page (no gate) — opens on the Published gallery CMS tab
    pg = b.new_page(viewport=dict(width=1440, height=900))
    pg.goto((build / 'studio.html').as_uri())
    pg.wait_for_selector('#galleryCmsBox')
    assert pg.eval_on_selector_all('nav [data-tab]', 'els=>els.map(e=>e.dataset.tab)') == ['galleryCms', 'linksCms', 'servicesCms', 'sets', 'library', 'pages', 'backup']
    assert pg.locator('nav [data-tab=inbox], nav [data-tab=metrics], #reading, .kpis, .chart, .readings').count() == 0
    pg.wait_for_timeout(600)
    pg.screenshot(path=str(out / 'studio-gallery-cms.png'))
    pg.click('nav [data-tab="pages"]')
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(out / 'studio-pages.png'))
    pg.close()
    b.close()
print('screenshots in', out)
