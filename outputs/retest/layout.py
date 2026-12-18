import sys, json
from pathlib import Path
sys.path.insert(0,'tests')
from check_audit import sync_playwright, DIST, expect, fits
out=Path(__file__).parent
content=json.loads(Path('src/content.json').read_text(encoding='utf8'))
sets=content['sets']
def inside(b):
    return b and b['x']>=-1 and b['y']>=-1 and b['x']+b['width']<=w+1 and b['y']+b['height']<=h+1
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    p=browser.new_page(has_touch=True,reduced_motion='reduce')
    p.set_default_timeout(3500)
    for w,h in [(320,700),(390,844),(568,320),(760,390),(761,390),(979,390),(980,390),(768,950),(1024,900),(1440,900)]:
        p.set_viewport_size(dict(width=w,height=h))
        p.goto((DIST/'index.html').as_uri())
        p.click('#enter')
        p.evaluate('document.fonts.ready')
        fits(p)
        print(w,h,'entry')
        if h<=390:
            if w==568: p.screenshot(path=out/'Landscape568.png')
            for sel in ['.mast .opener','#home h1','.onward']:
                b=p.locator(sel).first.bounding_box()
                print(sel,b)
                assert inside(b)
        p.tap('.mast .opener')
        tiles=p.locator('#overview .tile')
        expect(tiles).to_have_count(6)
        if w in (320,390,1440):
            p.screenshot(path=out/f'Menu{w}.png')
            for a in tiles.all():
                b=a.bounding_box()
                assert inside(b),b
        if w==390:
            p.keyboard.press('ArrowRight')
            p.keyboard.press('Enter')
            dest='services'
        else:
            p.tap('.tile[href="#gallery"]')
            dest='gallery'
        expect(p.locator('#'+dest)).to_be_focused()
        assert p.url.endswith('#'+dest)
        fits(p)
        if w in (320,390,768,1024,1440):
            p.fill('#letterEmail','a'*64+'@'+'b'*55+'.com')
            p.check('#letterConsent')
            p.click('#lettersForm button')
            expect(p.locator('#lettersResult')).to_be_visible()
            fits(p)
            p.click('#lettersReset')
            assert p.text_content('[data-mail]')==''
            print('long email and reset OK')
        p.click('.issue[data-group="0"]')
        p.keyboard.press('ArrowRight')
        expect(p.locator('.photoCount')).to_have_text('Photo 2 of 4')
        pressed=p.locator('.thumbs [aria-pressed=true]')
        assert pressed.get_attribute('data-index')=='1'
        assert p.text_content('.legend')==content['photos'][sets[0]['photos'][1]]['caption']
        if w in (390,1440):
            p.locator('.fullFrame img').evaluate('img=>img.decode()')
            p.screenshot(path=out/f'Gallery{w}.png')
        p.press('.nextStory','Enter')
        expect(p.locator('.byline h2')).to_have_text(sets[1]['title'])
        assert pressed.get_attribute('data-index')=='0'
        assert p.text_content('.photoCount')=='Photo 1 of '+str(len(sets[1]['photos']))
        print('navigation, active photo, caption and next collection OK')
    browser.close()
    print('PASS 10 viewports')
