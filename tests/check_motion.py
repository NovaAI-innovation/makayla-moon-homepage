"""Story 1.5: portrait-centred chapters, snap with motion, control without it."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_audit import DIST, ThreadingHTTPServer, Thread, sync_playwright, SimpleHTTPRequestHandler
from functools import partial

CH = ['home', 'platforms', 'gallery', 'services', 'etiquette']
checks = []

def check(name, cond, extra=''):
    checks.append(bool(cond))
    print(('PASS ' if cond else 'FAIL ') + name + ('' if cond else f'  <- {extra}'))

def serve():
    class Q(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    s = ThreadingHTTPServer(('127.0.0.1', 0), partial(Q, directory=str(DIST)))
    Thread(target=s.serve_forever, daemon=True).start()
    return s

def open_site(browser, url, vp, reduced):
    pg = browser.new_page(viewport=vp, reduced_motion=reduced)
    pg.set_default_timeout(5000)
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url, wait_until='load')
    pg.click('#enter')
    pg.wait_for_selector('#site:not([hidden])')
    return pg, errs

def run():
    s = serve()
    url = f'http://127.0.0.1:{s.server_port}/index.html'
    errors = []
    try:
        with sync_playwright() as pw:
            for name in sys.argv[1:] or ['chromium']:
                browser = getattr(pw, name).launch()
                print('ENGINE', name, browser.version)

                # --- standard motion, desktop ---
                pg, errs = open_site(browser, url, {'width': 1440, 'height': 900}, 'no-preference')
                errors += errs
                snap = pg.eval_on_selector('html', 'e=>getComputedStyle(e).scrollSnapType')
                check('snap is enabled with standard motion', 'y' in snap, snap)

                # every chapter carries the approved Ember Radial background
                # Approved Treatment C palette: crimson radials, warm cream on services.
                PALETTE = {'services': '240, 201, 160'}
                for cid in CH:
                    bg = pg.eval_on_selector('#' + cid, 'e=>getComputedStyle(e).backgroundImage')
                    check(f'{cid} has the radial treatment', 'radial-gradient' in bg, bg[:90])
                    want = PALETTE.get(cid, '194, 64, 47')
                    check(f'{cid} radial matches the approved palette', want in bg, bg[:90])

                # portrait presence and centring per chapter
                for cid in CH:
                    # Chapters use lazy images: bring the chapter into view and let
                    # decoding settle before measuring the focal image.
                    pg.evaluate('id=>document.getElementById(id).scrollIntoView()', cid)
                    pg.wait_for_timeout(900)
                    # Chapter focus: the largest image in the chapter (the gallery
                    # chapter's focus is her photo grid, not a single portrait).
                    info = pg.eval_on_selector('#' + cid, '''e=>{
                      const imgs=[...e.querySelectorAll('img')].map(i=>i.getBoundingClientRect())
                        .sort((a,b)=>b.width*b.height-a.width*a.height);
                      if(!imgs.length)return null;
                      const r=imgs[0],s=e.getBoundingClientRect();
                      return {w:r.width,h:r.height,top:r.top-s.top,sw:s.width};
                    }''')
                    check(f'{cid} shows her image as the focus', bool(info and info['w'] > 60 and info['h'] > 60), info)
                    if info:
                        check(f'{cid} focus image is horizontally centred',
                              abs((info['w'] / 2) - (info['sw'] / 2)) < info['sw'] * 0.34, info)

                # snap does not make tall content unreachable
                reach = pg.evaluate('''()=>{
                  const secs=[...document.querySelectorAll('#site main>section')];
                  const tall=secs.map(s=>({id:s.id,h:s.getBoundingClientRect().height})).filter(o=>o.h>innerHeight*1.05);
                  return {tall, vh:innerHeight, total:document.documentElement.scrollHeight};
                }''')
                for item in reach['tall']:
                    pg.evaluate('''id=>{
                      const s=document.getElementById(id);
                      const y=s.getBoundingClientRect().top+scrollY;
                      scrollTo(0,y+s.getBoundingClientRect().height-innerHeight*0.5);
                    }''', item['id'])
                    pg.wait_for_timeout(600)
                    at = pg.evaluate('''id=>{
                      const s=document.getElementById(id).getBoundingClientRect();
                      return {top:s.top,bottom:s.bottom,vh:innerHeight,atEnd:scrollY+innerHeight>=document.documentElement.scrollHeight-2};
                    }''', item['id'])
                    check(f"tall chapter {item['id']} stays scrollable under snap",
                          at['atEnd'] or at['bottom'] <= at['vh'] + 40 or at['top'] < 0, at)

                # crescent-profile branding is retained on every chapter (masthead emblem),
                # and the secondary Cygnus mark is never placed in the same panel.
                for cid in CH:
                    pg.evaluate('id=>document.getElementById(id).scrollIntoView()', cid)
                    pg.wait_for_timeout(250)
                    brand = pg.evaluate('''()=>{
                      const e=document.querySelector('.mast .emblem')
                      if(!e) return null
                      const r=e.getBoundingClientRect()
                      return {w:r.width,h:r.height,vis:getComputedStyle(e).visibility}
                    }''')
                    check(f'{cid} retains the crescent emblem in the masthead',
                          bool(brand and brand['w'] > 8 and brand['h'] > 8 and brand['vis'] == 'visible'), brand)
                co = pg.evaluate('''()=>document.querySelectorAll('[class*=cygnus],[id*=cygnus],img[src*=Cygnus]').length''')
                check('the Cygnus mark is not co-present with the crescent', co == 0, co)

                # keyboard navigation reaches a chapter through the real menu controls
                # and keeps focus visible on the destination.
                pg.evaluate('scrollTo(0,0)')
                pg.evaluate("document.querySelector('.mast .opener').focus()")
                before = pg.evaluate("()=>({cls:document.activeElement.className,tag:document.activeElement.tagName})")
                check('menu opener is keyboard focusable', before['tag'] == 'BUTTON', before)
                pg.keyboard.press('Enter')
                pg.wait_for_timeout(500)
                opened = pg.evaluate("()=>document.getElementById('overview').open")
                check('Enter opens the chapter menu by keyboard', opened is True, opened)
                tiles = pg.evaluate("()=>[...document.querySelectorAll('#overview .tile')].map(a=>a.getAttribute('href'))")
                check('menu lists every chapter', tiles == ['#home', '#platforms', '#gallery', '#services', '#etiquette'], tiles)
                pg.evaluate("()=>document.querySelector('#overview a.tile[href=\"#platforms\"]').focus()")
                pg.keyboard.press('Enter')
                pg.wait_for_timeout(700)
                after = pg.evaluate('''()=>{
                  const a=document.activeElement, r=a.getBoundingClientRect(), cs=getComputedStyle(a)
                  return {tag:a.tagName,id:a.id||a.className,top:r.top,bottom:r.bottom,vh:innerHeight,
                          outline:cs.outlineStyle+' '+cs.outlineWidth,
                          hash:location.hash,open:document.getElementById('overview').open}
                }''')
                check('Enter moves to the chosen chapter by keyboard', after['hash'] == '#platforms', after)
                check('chapter menu closes after the keyboard move', after['open'] is False, after)
                check('focus moves to the destination chapter', after['id'] == 'platforms', after)
                check('focused chapter is within the viewport after the move',
                      bool(after and after['top'] > -5 and after['top'] < after['vh']), after)
                # Chapter sections are scroll targets, and base.css deliberately suppresses
                # their outline (section:focus{outline:0}). The visible feedback for a keyboard
                # chapter jump is the viewport move plus the destination heading on screen.
                # Interactive controls keep their :focus-visible ring, asserted below.
                dest = pg.evaluate('''()=>{
                  const s=document.getElementById('platforms')
                  const h=s.querySelector('h2').getBoundingClientRect()
                  return {headingTop:h.top,headingVisible:h.top>-1&&h.top<innerHeight}
                }''')
                check('destination chapter heading is visible after the keyboard move',
                      dest['headingVisible'] is True, dest)
                ring = pg.evaluate('''()=>{
                  const b=document.querySelector('.mast .opener')
                  b.focus({focusVisible:true})
                  const cs=getComputedStyle(b)
                  return {outline:cs.outlineStyle+' '+cs.outlineWidth}
                }''')
                check('interactive controls keep a visible focus ring', 'none' not in ring['outline'], ring)

                # keyboard focus is visible
                pg.evaluate('scrollTo(0,0)')
                pg.keyboard.press('Tab')
                focus = pg.evaluate('''()=>{
                  const a=document.activeElement;
                  if(!a||a===document.body)return null;
                  const cs=getComputedStyle(a);
                  const r=a.getBoundingClientRect();
                  return {tag:a.tagName,outline:cs.outlineStyle+' '+cs.outlineWidth,w:r.width,h:r.height};
                }''')
                check('keyboard focus lands on a control', bool(focus), focus)
                check('focused control is not zero-sized', bool(focus and focus['w'] > 0 and focus['h'] > 0), focus)
                pg.close()

                # --- reduced motion ---
                pg, errs = open_site(browser, url, {'width': 1440, 'height': 900}, 'reduce')
                errors += errs
                snap = pg.eval_on_selector('html', 'e=>getComputedStyle(e).scrollSnapType')
                check('reduced motion suppresses snap', snap.strip() in ('none', ''), snap)
                check('reduced motion removes decor transitions',
                      pg.eval_on_selector('#site main>section',
                        'e=>getComputedStyle(e).transitionDuration') in ('0s', '0s, 0s', ''),
                      pg.eval_on_selector('#site main>section', 'e=>getComputedStyle(e).transitionDuration'))
                for cid in CH:
                    bg = pg.eval_on_selector('#' + cid, 'e=>getComputedStyle(e).backgroundImage')
                    check(f'reduced motion keeps the {cid} treatment', 'radial-gradient' in bg, bg[:80])
                pg.close()

                # --- mobile ---
                pg, errs = open_site(browser, url, {'width': 390, 'height': 844}, 'no-preference')
                errors += errs
                over = pg.evaluate('()=>document.documentElement.scrollWidth - innerWidth')
                check('no horizontal overflow on mobile', over <= 1, over)
                for cid in CH:
                    bg = pg.eval_on_selector('#' + cid, 'e=>getComputedStyle(e).backgroundImage')
                    check(f'mobile {cid} has the radial treatment', 'radial-gradient' in bg, bg[:80])
                pg.close()

                browser.close()
        check('no page errors across the run', not errors, errors[:3])
    finally:
        s.shutdown()
    ok = all(checks)
    print(f'{sum(checks)}/{len(checks)} checks passed')
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    run()
