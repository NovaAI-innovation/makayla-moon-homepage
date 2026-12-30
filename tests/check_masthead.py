"""Local masthead regression, with optional pre-change geometry capture."""
import argparse
import base64
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument('--build', type=Path, default=ROOT/'dist')
parser.add_argument('--shots', type=Path)
parser.add_argument('--baseline', type=Path)
parser.add_argument('--capture', action='store_true')
a = parser.parse_args()
if a.capture and not a.shots:
    parser.error('--capture requires --shots')
errors = []
geometry = {}
if a.shots:
    a.shots.mkdir(parents=True, exist_ok=True)

def shot(page, name):
    if a.shots:
        page.screenshot(path=a.shots/(name+'.png'), animations='disabled')

def measure(page):
    return page.evaluate('''() => Object.fromEntries(['.mast','.mast nav','.mast .insignia','.mast .opener','#home .heroPic img'].map(s=>{const e=document.querySelector(s),r=e.getBoundingClientRect(),c=getComputedStyle(e);return [s,[r.x,r.y,r.width,r.height,c.objectPosition,c.objectFit,c.maskImage,e.getAttribute('src')?.startsWith('data:')?'embedded':e.getAttribute('src')]]}))''')

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for label,w,h in [('desktop',1440,900),('mobile',390,844),('landscape',844,390)]:
        page = browser.new_page(viewport={'width':w,'height':h}, reduced_motion='reduce')
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(('file:','data:','blob:')) else route.abort())
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('console', lambda m: errors.append(m.text) if m.type=='error' else None)
        page.goto((a.build.resolve()/'index.html').as_uri())
        page.evaluate('document.fonts.ready')
        assert page.is_visible('#enter')
        shot(page,label+'-gate')
        page.click('#enter')
        page.wait_for_selector('#home')
        page.evaluate('document.fonts.ready')
        page.wait_for_timeout(400)
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.eval_on_selector_all('main>section','es=>es.map(e=>e.id)')==['home','platforms','gallery','services','etiquette']
        geometry[label]=measure(page)
        shot(page,label+'-home')
        if a.capture:
            page.add_style_tag(content='.mastSilk{display:none!important}')
            shot(page,label+'-variant-a')
        else:
            assert page.locator('.mastSilk').count()==0, 'ribbon DOM remains'
        page.click('.mast .opener')
        page.wait_for_selector('#overview[open]')
        assert page.locator('#overview .tile').count()==5
        shot(page,label+'-menu')
        page.keyboard.press('Escape')
        assert not page.locator('#overview').evaluate('e=>e.open')
        page.click('.mast .opener')
        page.locator('#overview .tile.selected').click()
        page.wait_for_selector(".mast.scrolled")
        assert not page.locator("#overview").evaluate("e=>e.open")
        geometry[label+'-scrolled']=measure(page)
        page.close()
    browser.close()
assert not errors, errors
if a.capture:
    (a.shots/'geometry.json').write_text(json.dumps(geometry,indent=2))
else:
    if a.baseline:
        assert geometry==json.loads(a.baseline.read_text()), 'masthead geometry or photo crop changed'
    payloads=[base64.b64encode((ROOT/'look'/f'silk-{side}.png').read_bytes()) for side in ('left','right')]
    for name in ('index.html','booking.html','studio.html'):
        data=(a.build/name).read_bytes()
        assert all(x not in data for x in [b'mastSilk',b'--silk-height',b'SILK_RIGHT',*payloads]), name
print('PASS gate, menu, overflow, errors and '+('baseline capture' if a.capture else 'ribbon absence; geometry compared' if a.baseline else 'ribbon absence; geometry comparison skipped'))
