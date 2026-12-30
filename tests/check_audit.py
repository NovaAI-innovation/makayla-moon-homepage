"""Run against dist via loopback only. No live requests or external links."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import sys

from playwright.sync_api import sync_playwright, expect

DIST = Path(__file__).resolve().parents[1] / 'dist'
SIZES = [(390, 844), (1440, 900)]
PRICES = ['250','500','800','900','1,400','1,800','2,700','3,600','4,400','4,400',
          '6,000','9,000','11,000','13,500','300','350']
SAMPLES = dict(fullName='Alex Example', mail='alex@example.invalid', phone='+1 780 555 0123')


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST), **kwargs)

    def log_message(self, *args):
        pass

    def do_GET(self):
        if not self.path.startswith('/preview/'):
            return self.send_error(404)
        self.path = self.path[len('/preview'):]
        try:
            return super().do_GET()
        except (ConnectionResetError, BrokenPipeError):
            pass  # a test navigated away during an image transfer


def page(browser, width, height, motion='reduce', scale=1, gated=True):
    p = browser.new_page(viewport=dict(width=width,height=height),
                         reduced_motion=motion, device_scale_factor=scale)
    p.set_default_timeout(4000)
    if gated:
        # Story 1.2 / D1: a stored confirmation skips the gate. These checks
        # exercise the gate itself, so start every navigation unconfirmed.
        p.add_init_script("try{localStorage.removeItem('ageVerified')}catch(e){}")
    p.on('pageerror', lambda error: errors.append(str(error)))
    return p


def fits(p):
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth'), p.url


def step(p, selector, motion=False):
    p.click(selector)
    if motion:
        p.wait_for_timeout(850)
    result = p.evaluate("""()=>{
        const top = document.querySelector('header').getBoundingClientRect().bottom
        const f = document.querySelector('fieldset:not([hidden])') || document.querySelector('.result')
        const title = f.querySelector('legend,h3').getBoundingClientRect()
        const label = f.querySelector('label,dt,p').getBoundingClientRect()
        return [top,title.top,label.top,label.top<innerHeight,document.activeElement===f]
    }""")
    top, title, label, visible, focus = result
    assert title >= top and label >= top and visible and focus, (selector, result)
    fits(p)
    return [round(n) for n in result[:3]]


def transitions(browser, w, h, prefix, motion=False):
    p = page(browser,w,h,'no-preference' if motion else 'reduce')
    p.goto(prefix+'booking.html?service=3')
    reply_note = p.locator('.fieldBlock:has(> #formHost #request) > p.hint')
    expect(reply_note).to_have_text(
        'Replies are typically sent within 24 hours, but timing isn’t guaranteed.')
    expect(reply_note).to_be_visible()
    p.click('#example')
    nxt = '#request .primary:visible'
    positions = [step(p, s, motion) for s in
                 (nxt,'[data-step="0"]',nxt,nxt,'[data-step="1"]',nxt,'#submitBtn')]
    p.click('.result a')
    expect(p.locator('#enter')).to_be_visible()
    assert p.url == prefix+'index.html', p.url
    print('PASS',w,h,'motion' if motion else 'reduced',prefix.split(':')[0],
          'header bottom / heading / first label',positions)
    p.close()


def routes(browser, base):
    p = page(browser,390,844)
    p.goto(base+'index.html#services')
    p.click('#enter')
    names = p.eval_on_selector_all('[data-choice]',"""els=>Object.fromEntries(els.map(e=>
        [e.dataset.choice,e.getAttribute('aria-label')||e.textContent]))""")
    assert set(names)==set(map(str,range(19)))
    links = p.eval_on_selector_all('[data-choice]', 'els=>els.map(e=>[e.dataset.choice,e.href])')
    assert len(links)==19 and all(url==base+'booking.html?service='+key for key,url in links)
    for i in range(19):
        p.goto(dict(links)[str(i)])
        assert p.input_value('#service')==str(i)
        assert p.is_visible('#places')==(i not in [14,15,17])
        assert p.is_visible('#when')==(i not in [15,17])
        title=p.inner_text('#service option:checked')
        amount='$'+PRICES[i] if i<16 else 'Quote required'
        selected=p.inner_text('#selection')
        assert title in selected and amount in selected and amount in names[str(i)]
        if i<16:
            name,duration=title.split(' · ')
            assert names[str(i)].startswith(' · '.join([duration,name,amount]))
            assert all(part in names[str(i)] for part in selected.split(' · '))
        assert ('For established clients only.' in selected)==(i==15)
        assert ('International visits and travelling together are for established clients.' in selected)==(i==16)
        assert ('20% deposit' in selected)==(1<=i<=13)
        assert ('Prepaid in full.' in selected)==(i==0)
        assert p.is_visible('fieldset:visible .terms details')==(i not in [14,15])
        p.click('#example')
        p.click('#request .primary:visible')
        p.click('#request .primary:visible')
        assert selected in p.inner_text('#summary')
        assert p.is_visible('fieldset:visible .terms details')==(i not in [14,15])
        p.click('#submitBtn')
        expect(p.locator('.result h3')).to_have_text('Nothing was sent')
        p.click('#reset')
        assert not p.input_value('#mail') and p.is_hidden('#selection') and not p.text_content('#summary')
        print('PASS route',i,selected,'review, receipt, reset')
    for param in ['','bad','19','-1','1.5']:
        p.goto(base+'booking.html?service='+param)
        assert not p.input_value('#service')
    p.goto(base+'index.html#services')
    p.click('#enter')
    p.click('#service3 summary')
    p.click('[data-choice="15"]')
    expect(p.locator('#selection')).to_contain_text('established clients')
    p.select_option('#service','14')
    assert 'established clients' not in p.inner_text('#selection')
    p.click('#example')
    p.click('#request .primary:visible')
    p.click('#request .primary:visible')
    assert '$300' in p.inner_text('#summary') and '$350' not in p.inner_text('#summary')
    print('PASS invalid IDs, Remote link, changed service and Review')
    p.close()


def inputs(browser,base):
    p=page(browser,390,844)
    p.goto(base+'booking.html?service=3')
    for width in [320,360,375,390,1440]:
        p.set_viewport_size(dict(width=width,height=844))
        fits(p)
        assert 'The Ideal Rendezvous · 2 hours · $900' in p.inner_text('#selection')
        assert p.eval_on_selector('#selection','e=>e.scrollWidth===e.clientWidth')
        p.select_option('#service','15')
        assert 'Texting subscription · 30 days · $350' in p.inner_text('#selection')
        assert p.eval_on_selector('#selection','e=>e.scrollWidth===e.clientWidth')
        fits(p)
        p.select_option('#service','3')
    p.set_viewport_size(dict(width=390,height=844))
    p.click('#example')
    for key in ['city','fullName']:
        p.fill('#'+key,'   ')
        p.click('#request .primary:visible')
        expect(p.locator('#'+key)).to_be_focused()
        p.fill('#'+key,' Edmonton ' if key=='city' else SAMPLES[key])
        if key=='city':
            p.click('#request .primary:visible')
    # Story 2.1 / FR8: a phone number is required for every request (contact step).
    assert p.get_attribute('#phone','required') is not None
    assert p.is_visible('#phone'), 'phone must be offered for every request'

    # Story 2.1 / FR8: a fixed-duration service derives its own length, so the
    # selector hides for it and the eight deployed lengths stay for open plans.
    p.click('[data-step="0"]')
    p.select_option('#service','3')
    assert not p.is_visible('#dateLength'), 'fixed-duration service must not ask for a length again'
    p.select_option('#service','18')
    assert p.is_visible('#dateLength'), 'open plans still choose a length'
    lengths = p.eval_on_selector_all('#dateLength option', 'os=>os.map(o=>o.value).filter(Boolean)')
    assert lengths == ['Half Hour','1 Hour','2 Hours','3 Hours','Half Day (4-6 hours)','Full Day (8+ hours)','Overnight','Weekend'], lengths
    assert p.get_attribute('#dateLength','required') is not None
    p.select_option('#dateLength', label='2 Hours')
    p.click('fieldset:visible .primary')
    p.click('fieldset:visible .primary')
    assert '2 Hours' in p.inner_text('#summary')
    p.click('[data-step="1"]')

    p.select_option('#met',index=1)
    for key, token in zip(SAMPLES, ['name','email','tel']):
        assert p.get_attribute('#'+key,'autocomplete')==token
    for channel in ['Phone call','Text message']:
        p.select_option('#channel',label=channel)
        for bad in ['abc','123','+1 (000) abc','+1234567890123456','       ']:
            p.fill('#phone',bad)
            p.click('#request .primary:visible')
            expect(p.locator('#phone')).to_be_focused()
        for key,value in SAMPLES.items():
            p.fill('#'+key,value)
        p.click('#request .primary:visible')
        summary=p.inner_text('#summary')
        assert all(v in summary for v in SAMPLES.values()) and channel in summary
        p.click('[data-step="1"]')
        p.select_option('#channel',label='Email')
        # FR8: the phone number is required for every request, so choosing email
        # must not disable or discard it.
        assert p.is_enabled('#phone') and p.input_value('#phone') == SAMPLES['phone']
        p.click('#request .primary:visible')
        assert SAMPLES['phone'] in p.inner_text('#summary')
        p.click('[data-step="1"]')
    print('PASS widths 320–390 and 1440, spaces, phone format, synthetic values, autocomplete tokens, clearing')
    p.close()


def visitor_files(browser,base):
    p=page(browser,390,844)
    p.goto(base)
    p.click('#enter')
    p.click('.opener')
    # Use the rendered menu, including its collection-derived cover choices.
    images=p.evaluate("""async()=>{
        const paths=new Set(Object.values(content.photos).map(photo=>photo.src))
        for(const img of document.querySelectorAll('#overview .tile img'))
            paths.add(img.getAttribute('src'))
        const background=getComputedStyle(document.querySelector('#entry')).backgroundImage
        if(!background.includes(new URL('src/media/fern.png',document.baseURI).href))
            throw Error('Entry background missing: '+background)
        paths.add('src/media/fern.png')
        // Decode one full-resolution photograph at a time, as in the gallery.
        for(const src of paths){
            const img=new Image()
            img.src=src
            try{await img.decode()}catch(e){throw Error(src+': '+e)}
            img.removeAttribute('src')
        }
        return [...paths]
    }""")
    expected={'index.html','booking.html','studio.html',*images}
    actual={p.relative_to(DIST).as_posix() for p in DIST.rglob('*') if p.is_file()}
    assert actual==expected,actual^expected
    # Owner decision D14: the newsletter route is removed entirely; no page may link to it or to the retired chapter.
    for name in ('index.html', 'booking.html', 'studio.html'):
        assert p.goto(base+name).status == 200
        assert p.locator('a[href*="newsletter"],a[href$="#letters"],#letters').count() == 0, name
    assert p.goto(base+'studio.html').status==200
    expect(p.locator('#workspace')).to_contain_text('Sign in to manage the gallery')
    for path in ('src/studio.html','src/content.json'):
        assert p.request.get(base+path).status==404
    print('PASS',len(actual),'published files, menu and gallery images, no newsletter route, Studio loads, source files excluded')
    p.close()


def homepage(browser,w,h,base):
    p=page(browser,w,h)
    file=(DIST/'index.html').as_uri()
    chapters=['#home','#platforms','#gallery','#services','#etiquette']
    for prefix in [file,base]:
        p.goto(prefix)
        initial=p.evaluate('history.length')
        p.click('#enter')
        assert p.url==prefix+'#home' and p.evaluate('history.length')==initial
        assert p.eval_on_selector_all('main>section',"els=>els.map(e=>'#'+e.id)")==chapters
        p.click('.opener')
        assert p.eval_on_selector_all('#overview .tile','els=>els.map(e=>e.hash)')==chapters
        assert p.eval_on_selector_all('.marker a.scroll','els=>els.map(e=>e.hash)')==chapters[2:]+['#home']
        assert p.evaluate("""()=>[...document.querySelectorAll('a[href^="#"]')].every(a=>{
            const section=document.querySelector(a.hash)
            return section?.matches('main>section') &&
                (!a.dataset.expand || section.querySelector('details#'+a.dataset.expand))
        })""")
        p.keyboard.press('Escape')
        p.click('.onward')
        p.go_back()
        expect(p.locator('#home')).to_be_focused()
        assert p.url==prefix+'#home'
        p.go_forward()
        expect(p.locator('#platforms')).to_be_focused()
        assert p.url==prefix+'#platforms'
        expect(p.locator('#platforms')).to_be_in_viewport()
        fits(p)
    for fragment in ['booking', 'letters', 'confirm/sample-token', 'stop/sample-token']:
        p.goto('about:blank')
        p.goto(base+'index.html#'+fragment)
        p.click('#enter')
        assert p.url==base+'index.html#home', fragment
    p.goto(base+'index.html?rates=1')
    p.click('#enter')
    for key in ['platforms','services']:
        p.click('.routes a[href="#'+key+'"]')
        expect(p.locator('#'+key)).to_be_focused()
        assert p.url.endswith('#'+key)
        fits(p)
    print('PASS',w,'inline preview and panel links, chapter links, unknown and retired fragments, platform focus')
    p.close()


def chapter_snap(browser,w,h,base):
    p=page(browser,w,h,'no-preference')
    root=p.locator('html')
    p.goto(base+'index.html')
    expect(root).to_have_css('scroll-snap-type','none')
    p.click('#enter')
    p.evaluate('document.fonts.ready')
    expect(root).to_have_css('scroll-snap-type','y mandatory')
    # A scroll ending just before the next chapter should settle at its top.
    p.eval_on_selector('#platforms',"el=>scrollTo({top:scrollY+el.getBoundingClientRect().top-24,behavior:'instant'})")
    p.wait_for_function("Math.abs(document.querySelector('#platforms').getBoundingClientRect().top)<2")
    p.click('.opener')
    p.locator('#overview a[href="#services"]').press('Enter')
    p.click('#service1 summary')
    p.click('#service1 [data-expand="guide2"]')
    expect(p.locator('#guide2')).to_have_js_property('open',True)
    expect(p.locator('#guide2 summary')).to_be_in_viewport(ratio=1)
    p.evaluate("scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'})")
    expect(p.locator('#leave')).to_be_in_viewport(ratio=1)
    p.emulate_media(reduced_motion='reduce')
    expect(root).to_have_css('scroll-snap-type','none')
    p.emulate_media(reduced_motion='no-preference')
    p.set_viewport_size(dict(width=w,height=390))
    expect(root).to_have_css('scroll-snap-type','none')
    print('PASS',w,h,'chapter snapping, expanded detail and footer, reduced motion and short viewports')
    p.close()


if __name__=='__main__':
    if '--visitors' in sys.argv:
        sys.argv.remove('--visitors')
        DIST /= 'visitors'
    assert (DIST/'booking.html').stat().st_size < 900000
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}/preview/'
    errors=[]
    try:
        with sync_playwright() as pw:
            skipped=[]
            for engine in sys.argv[1:] or ['chromium','firefox','webkit']:
                try:
                    browser=getattr(pw,engine).launch()
                except Exception as exc:
                    # An engine that is not installed here is an environment gap, not a pass.
                    skipped.append(f'{engine}: {type(exc).__name__}')
                    print('SKIP', engine, 'not installed in this container:', type(exc).__name__)
                    continue
                print('ENGINE',engine,browser.version)
                if DIST.name=='visitors':
                    visitor_files(browser,base)
                for w,h in SIZES:
                    transitions(browser,w,h,base)
                    transitions(browser,w,h,DIST.as_uri()+'/',True)
                    homepage(browser,w,h,base)
                    chapter_snap(browser,w,h,base)
                inputs(browser,base)
                if engine=='chromium':
                    routes(browser,base)
                browser.close()
                assert not errors,errors
                print('PASS',engine,'no page errors')
    finally:
        server.shutdown()
        if skipped:
            print('SKIPPED ENGINES (unverified in this environment):')
            for item in skipped:
                print('  ' + item)
