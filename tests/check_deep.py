"""Reproduce the supplemental audit using only a local build and sample data."""
import sys
from pathlib import Path
from datetime import datetime, timezone
from threading import Event
from http.server import BaseHTTPRequestHandler
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_audit import DIST, ThreadingHTTPServer, Thread, sync_playwright, expect, SAMPLES

booking=(DIST/'booking.html').as_uri()
errors=[]

def gate(browser):
    # Deliberately pause the response before the data and late script.
    first,second=(DIST/'index.html').read_bytes().split(b'<script type="application/json"',1)
    resume=Event()
    class Slow(BaseHTTPRequestHandler):
        def log_message(self,*args): pass
        def do_GET(self):
            if not self.path.startswith('/test'):
                return self.send_error(404)
            self.send_response(200)
            self.send_header('Content-Type','text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(first)
            self.wfile.flush()
            resume.wait(8)
            if 'failed' not in self.path:
                self.wfile.write(b'<script type="application/json"'+second)
    server=ThreadingHTTPServer(('127.0.0.1',0),Slow)
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        for key in [False,True]:
            for mode in ['enter','exit','cancel','failed']:
                p=browser.new_page(viewport={'width':390,'height':844},reduced_motion='reduce')
                p.set_default_timeout(3500)
                p.on('pageerror',lambda e:errors.append(str(e)))
                resume.clear()
                p.goto(f'http://127.0.0.1:{server.server_port}/test-{mode}',wait_until='commit')
                def activate(sel):
                    if key:p.press(sel,'Enter')
                    else:p.click(sel)
                if mode!='exit':
                    activate('#enter')
                    assert p.is_disabled('#enter')
                if mode in ['exit','cancel']:
                    activate('#exit')
                    assert p.is_visible('#return')
                assert p.evaluate('document.readyState')=='loading'
                resume.set()
                p.wait_for_load_state('domcontentloaded')
                if mode=='enter':
                    assert p.is_visible('#home')
                    activate('#leave')
                    activate('#exit')
                    assert p.is_visible('#return')
                elif mode=='failed':
                    assert 'Reload' in p.text_content('#enter')
                    activate('#exit')
                    assert p.is_visible('#return')
                else:
                    assert p.is_hidden('#site') and p.is_visible('#return')
                    activate('#return')
                    activate('#enter')
                    assert p.is_visible('#home')
                p.close()
                print('PASS streamed gate',mode,'keyboard' if key else 'pointer')
    finally:
        resume.set()
        server.shutdown()


def plans(browser):
    p=browser.new_page(viewport={'width':390,'height':844},timezone_id='Asia/Tokyo',reduced_motion='reduce')
    p.set_default_timeout(3500)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.clock.set_fixed_time(datetime(2026,12,17,20,0,tzinfo=timezone.utc))
    p.goto(booking+'?service=3')
    p.click('#example')
    p.fill('#notes','Keep my question')
    p.click('#rates summary')
    assert p.locator('#rates li').count()==19 and '$900' in p.inner_text('#rates')
    p.click('#rates summary')
    p.click('fieldset:visible .terms summary')
    assert p.input_value('#notes')=='Keep my question' and p.url.startswith(booking)
    p.fill('#date','2026-12-17')
    for day,hour in [('2026-12-17','09:00'),('2026-12-17','13:00'),('2027-03-14','02:15')]:
        p.fill('#date',day)
        p.fill('#time',hour)
        p.click('fieldset:visible .primary')
        assert p.is_visible('#time') and p.evaluate('!document.getElementById("time").validity.valid')
    p.fill('#date','2026-12-17')
    p.fill('#time','13:01')
    p.click('fieldset:visible .primary')
    assert p.is_visible('#fullName')
    p.click('[data-step="0"]')
    p.clock.set_fixed_time(datetime(2026,12,18,7,0,tzinfo=timezone.utc))
    p.click('fieldset:visible .primary')
    assert p.is_visible('#time')
    p.fill('#date','2026-12-18')
    p.fill('#time','00:01')
    p.click('fieldset:visible .primary')
    assert p.is_visible('#fullName')
    print('PASS in-form rates and notes, Edmonton past, current, future, missing DST hour and midnight from Tokyo')
    for i in [16,17,18]:
        p.goto(booking+'?service='+str(i))
        if i!=17:
            p.check('#questionOnly')
            assert p.is_hidden('#when') and p.is_hidden('#places')
            p.uncheck('#questionOnly')
            assert p.is_visible('#when') and p.is_visible('#places')
            p.check('#questionOnly')
        p.fill('#notes','  ')
        p.click('fieldset:visible .primary')
        expect(p.locator('#notes')).to_be_focused()
        p.fill('#notes','What dates are possible?')
        p.click('fieldset:visible .primary')
        p.fill('#fullName',SAMPLES['fullName'])
        p.fill('#mail',SAMPLES['mail'])
        p.click('fieldset:visible .primary')
        summary=p.inner_text('#summary')
        assert 'Quote required' in summary and 'What dates' in summary and 'Edmonton time' not in summary
        p.click('#submitBtn')
        p.click('#reset')
        assert not p.text_content('#summary') and not p.input_value('#notes')
        print('PASS inquiry',i,'question, flexible timing and reset')
    p.close()


def run():
    with sync_playwright() as pw:
        for name in sys.argv[1:] or ['chromium','firefox','webkit']:
            browser=getattr(pw,name).launch()
            print('ENGINE',name,browser.version)
            gate(browser)
            plans(browser)
            browser.close()
            assert not errors,errors
            print('PASS',name,'no page errors')

if __name__=='__main__':
    run()
