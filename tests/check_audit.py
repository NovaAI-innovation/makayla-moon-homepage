"""Run against dist via loopback only. No live signup requests or external links."""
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
CONFIG = dict(channels=['email','sms'], consent=dict(adult='Age',email='Mail',sms='Texts'),
              version=1, sender='Sample sender')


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


def page(browser, width, height, motion='reduce', scale=1):
    p = browser.new_page(viewport=dict(width=width,height=height),
                         reduced_motion=motion, device_scale_factor=scale)
    p.set_default_timeout(4000)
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
        assert p.is_disabled('#phone') and not p.input_value('#phone')
        p.click('#request .primary:visible')
        assert SAMPLES['phone'] not in p.inner_text('#summary')
        p.click('[data-step="1"]')
    print('PASS widths 320–390 and 1440, spaces, phone format, synthetic values, autocomplete tokens, clearing')
    p.close()


def signup(browser,base):
    p=page(browser,390,844)
    p.goto((DIST/'newsletter.html').as_uri())
    p.click('#privacy summary')
    assert 'Nothing is sent or saved' in p.inner_text('#privacy')
    assert p.is_hidden('#livePrivacy') and p.is_visible('#discretion')
    p.check('#email')
    p.fill('#emailAddress',SAMPLES['mail'])
    p.check('#adult')
    p.click('#send')
    assert 'Nothing was sent' in p.inner_text('#notice')
    posts=[]
    config=CONFIG
    def api(route):
        if route.request.method=='GET':
            return route.fulfill(json=config,status=200 if config is not None else 404)
        posts.append(route.request.post_data_json)
        if not status:
            return route.abort()
        return route.fulfill(status=status,json=body)
    p.route('**/api/newsletter/**', api)
    url=base+'newsletter.html'
    for config in [dict(channels=[]),dict(channels=['unknown']),None]:
        p.goto(url)
        expect(p.locator('#lead')).to_have_attribute('data-unavailable','')
        assert p.is_hidden('#join')
    config=CONFIG
    p.click('#retry')
    expect(p.locator('#join')).to_be_visible()
    p.click('#privacy summary')
    assert p.is_visible('#livePrivacy') and p.is_hidden('#localPrivacy')
    print('PASS sample privacy, preview, closed, malformed, missing and retry config')
    for status,failed in [(200,'sms'),(502,'sms'),(200,'email'),(502,'email')]:
        p.goto(url)
        for c,value in [('email',SAMPLES['mail']),('sms',SAMPLES['phone'])]:
            p.check('#'+c)
            p.fill('#'+c+'Address',value)
        p.check('#adult')
        count=len(posts)
        body={'failed':[failed]}
        initial=status
        p.evaluate("()=>{const b=document.querySelector('#send');b.click();b.click()}")
        expect(p.locator('#notice')).to_contain_text('text message' if failed=='sms' else 'email')
        assert len(posts)==count+1 and set(posts[-1])=={'email','sms','adult','version'}
        assert p.is_visible('#join') and p.is_checked('#'+failed)
        status,body=200,dict(failed=[])
        p.click('#send')
        expect(p.locator('#title')).to_have_text('Check your messages')
        assert set(posts[-1])=={'adult','version',failed} and len(posts)==count+2
        print('PASS mixed',initial,failed,'double click suppressed, retry keys',list(posts[-1]))
    for c,value in [('email',SAMPLES['mail']),('sms',SAMPLES['phone'])]:
        config={**CONFIG,'channels':[c]}
        p.goto(url)
        p.check('#'+c)
        p.fill('#'+c+'Address',value)
        p.check('#adult')
        for status,body,match in [(0,{},'connection'),(429,{},'Too many'),(422,{'error':c},'address' if c=='email' else 'mobile'),
                                  (200,{},'verify'),(200,{'failed':['bogus']},'verify'),
                                  (502,{'failed':[c]},'verify'),(200,{'failed':[]},'')]:
            p.click('#send')
            if match:
                expect(p.locator('#notice')).to_contain_text(match)
                assert p.is_checked('#'+c) and p.input_value('#'+c+'Address')==value
                assert p.is_enabled('#send')
            else:
                expect(p.locator('#title')).to_have_text('Check your messages')
            assert set(posts[-1])=={'adult','version',c}
        for mode in ['confirm','stop']:
            p.goto('about:blank')
            p.goto(url+'#'+mode+'/'+'a'*32)
            body={'channel':c}
            for status,match in [(410,'expired'),(0,'connection'),(200,'')]:
                p.click('#action')
                if match:
                    expect(p.locator('#notice')).to_contain_text(match)
                    assert 'on the list' not in p.inner_text('#title')
                else:
                    expect(p.locator('#title')).to_have_text('Unsubscribed' if mode=='stop' else 'You’re on the list')
        print('PASS',c,'offline, limit, validation, malformed response, success, expired, confirm and stop')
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
    expected={'index.html','newsletter.html','booking.html','studio.html',*images}
    actual={p.relative_to(DIST).as_posix() for p in DIST.rglob('*') if p.is_file()}
    assert actual==expected,actual^expected
    assert p.goto(base+'studio.html').status==200
    expect(p.locator('#workspace')).to_contain_text('Audience overview')
    for path in ('src/studio.html','src/content.json'):
        assert p.request.get(base+path).status==404
    print('PASS',len(actual),'published files, menu and gallery images, Studio loads, source files excluded')
    p.close()


def homepage(browser,w,h,base):
    p=page(browser,w,h)
    file=(DIST/'index.html').as_uri()
    chapters=['#home','#platforms','#gallery','#services','#etiquette','#letters']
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
        p.click('#etiquette .scroll')
        expect(p.locator('#letters')).to_be_focused()
        assert '06' in p.inner_text('#letters .meter')
        p.click('#letters button[data-info="privacy"]')
        assert 'Nothing is sent or saved' in p.inner_text('#panel')
        p.click('#panel [data-close]')
        assert not p.is_checked('#letterConsent') and p.url==prefix+'#letters'
        p.fill('#letterEmail',SAMPLES['mail'])
        p.check('#letterConsent')
        p.click('#lettersForm button.primary')
        assert 'Nothing was sent' in p.inner_text('#lettersResult')
        p.click('#lettersReset')
        assert p.input_value('#letterEmail')=='' and p.text_content('[data-mail]')==''
        fits(p)
    p.goto(base+'index.html#booking')
    p.click('#enter')
    assert p.url==base+'index.html#home'
    p.goto(base+'index.html?rates=1')
    p.click('#enter')
    for key in ['platforms','services']:
        p.click('.routes a[href="#'+key+'"]')
        expect(p.locator('#'+key)).to_be_focused()
        assert p.url.endswith('#'+key)
        fits(p)
    print('PASS',w,'inline preview and privacy, chapter links, opt-in shortcut, platform focus')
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
            for engine in sys.argv[1:] or ['chromium','firefox','webkit']:
                browser=getattr(pw,engine).launch()
                print('ENGINE',engine,browser.version)
                if DIST.name=='visitors':
                    visitor_files(browser,base)
                for w,h in SIZES:
                    transitions(browser,w,h,base)
                    transitions(browser,w,h,DIST.as_uri()+'/',True)
                    homepage(browser,w,h,base)
                    chapter_snap(browser,w,h,base)
                inputs(browser,base)
                signup(browser,base)
                if engine=='chromium':
                    routes(browser,base)
                browser.close()
                assert not errors,errors
                print('PASS',engine,'no page errors')
    finally:
        server.shutdown()
