"""Render the concept sheets to PNGs for review."""
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent.parent.parent
OUT = HERE / 'look' / 'concepts' / 'rendered'
OUT.mkdir(exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch()
    for name in ['buttons', 'navigation']:
        pg = b.new_page(viewport=dict(width=1440, height=1000))
        pg.goto((HERE / 'look' / 'concepts' / (name + '.html')).as_uri())
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT / (name + '.png')), full_page=True)
        pg.close()
    b.close()
print('rendered:', OUT)
