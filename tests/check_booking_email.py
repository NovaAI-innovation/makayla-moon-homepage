"""Offline Story 2.3 browser contract; all outbound requests intercepted."""
from datetime import date, timedelta
from pathlib import Path
import json
import subprocess
import sys
import tempfile
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
ENDPOINT = 'https://api.emailjs.com/api/v1.0/email/send'


def build(out, *args):
    subprocess.run([sys.executable, '-I', str(ROOT/'tools/build.py'), str(out), *args], check=True)
    return (out/'booking.html').read_text()


def run():
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        out = Path(temp)
        preview = build(out, '--visitors', '--api=https://cms.example.invalid')
        assert 'id="emailConfig">null</script>' in preview
        assert "connect-src https://cms.example.invalid/v1/content;" in preview
        configured = build(out, '--api=https://cms.example.invalid', '--emailjs-public=fixture_service,fixture_template,fixture_public')
        assert 'connect-src https://api.emailjs.com https://cms.example.invalid/v1/content;' in configured
        html = build(out, '--emailjs-public=fixture_service,fixture_template,fixture_public')
        assert 'connect-src https://api.emailjs.com;' in html
        for forbidden in ['/v1/bookings', 'sessionStorage', 'Idempotency-Key', 'makayla.booking.', 'cms.example.invalid']:
            assert forbidden not in html, forbidden
        browser = pw.chromium.launch()
        try:
            for mode in ['accepted', 'rejected', 'server-error', 'network', 'timeout', 'flexible', 'expired']:
                p = browser.new_page(viewport={'width':390 if mode != 'accepted' else 1440,'height':844}, reduced_motion='reduce')
                errors, requests, unexpected = [], [], []
                p.on('pageerror', lambda e: errors.append(str(e)))
                # All page requests are routed; no path reaches the network.
                def route(r):
                    if r.request.url == 'http://fixture.invalid/booking.html?service=3':
                        r.fulfill(status=200, content_type='text/html', body=html)
                    elif r.request.url == ENDPOINT:
                        if r.request.method == 'OPTIONS':
                            r.fulfill(status=204, headers={'access-control-allow-origin':'*','access-control-allow-methods':'POST','access-control-allow-headers':'content-type'})
                            return
                        requests.append(r.request.post_data_json)
                        if mode == 'network':
                            r.abort('failed')
                        else:
                            r.fulfill(status={'rejected':400,'server-error':503}.get(mode,200), body='fixture', headers={'access-control-allow-origin':'*'})
                    else:
                        unexpected.append(r.request.url)
                        r.abort()
                p.route('**/*', route)
                if mode == 'timeout':
                    # Exercise the actual abort signal without waiting 15 wall-clock seconds.
                    p.add_init_script('''window.fetch=(url,opts)=>{window.timeoutBody=JSON.parse(opts.body);return new Promise((resolve,reject)=>opts.signal.addEventListener('abort',()=>reject(new DOMException('aborted','AbortError'))))};''')
                    p.clock.install()
                p.goto('http://fixture.invalid/booking.html?service=3')
                expect(p.locator('#bookingTitle')).to_have_text('Send a request')
                assert p.locator('#example').count()==0
                future=(date.today()+timedelta(days=14)).isoformat()
                p.fill('#city','Edmonton'); p.select_option('#place',label='To be arranged')
                p.fill('#date',future); p.fill('#time','17:30')  # service 3 pins a 2-hour length; the hidden selector needs no choice
                if mode == 'flexible':
                    p.select_option('#service','16'); p.check('#questionOnly')
                p.fill('#notes','Please advise <availability>')
                p.click('fieldset:visible .primary')
                p.fill('#fullName','Alex Example'); p.fill('#pronouns','they/them'); p.fill('#mail','invalid')
                p.fill('#phone','123'); p.click('fieldset:visible .primary')
                assert p.is_visible('#mail') and not requests
                p.fill('#mail','alex@example.invalid'); p.click('fieldset:visible .primary')
                assert p.is_visible('#phone') and not requests
                p.fill('#phone','+1 780 555 0123'); p.select_option('#channel',label='Text message'); p.select_option('#met',label='Returning client')
                p.click('fieldset:visible .primary')
                if mode == 'expired':
                    p.evaluate("document.querySelector('#date').value='2000-01-01'")
                    p.click('#submitBtn'); assert p.is_visible('#date') and not requests
                    p.close(); print('PASS expired date revalidated at final submit'); continue
                # Two concurrent submits in the same JS turn, before a response can arrive.
                p.evaluate("()=>{const f=document.querySelector('#request');f.requestSubmit();f.dispatchEvent(new Event('submit',{cancelable:true}));}")
                if mode == 'timeout':
                    p.clock.fast_forward(15001)
                    body=p.evaluate('window.timeoutBody')
                    assert not requests
                else:
                    expected = '#resultHeading' if mode in ('accepted','flexible') else '#sendFeedback'
                    expect(p.locator(expected)).to_contain_text('accepted' if mode in ('accepted','flexible') else 'details are kept')
                    assert len(requests)==1, requests
                    body=requests[0]
                assert set(body)=={'user_id','service_id','template_id','template_params'}
                assert body['service_id']=='fixture_service' and body['template_id']=='fixture_template' and body['user_id']=='fixture_public'
                fields=body['template_params']
                flexible = mode == 'flexible'
                assert set(fields) == {'subject','from_name','from_email','reply_to','client_name',
                    'client_email','client_phone','client_pronouns','preferred_contact','desired_city',
                    'date_length','preferred_datetime','location_type','additional_info','message',
                    'service_id','service','meeting_history','flexible_inquiry','location_preference',
                    'preferred_date','preferred_time','timezone'}
                assert fields['from_name'] == fields['client_name'] == 'Alex Example'
                assert fields['from_email'] == fields['client_email'] == fields['reply_to'] == 'alex@example.invalid'
                assert fields['subject'] == 'New Booking Request from Alex Example'
                assert fields['client_phone'] == '+1 780 555 0123' and fields['client_pronouns'] == 'they/them'
                assert fields['preferred_contact'] == 'Text message' and fields['meeting_history'] == 'Returning client'
                assert fields['service_id'] == ('16' if flexible else '3')
                assert fields['service'].startswith('Travel inquiry' if flexible else 'The Ideal Rendezvous')
                assert fields['flexible_inquiry'] == ('Yes' if flexible else 'No')
                assert fields['desired_city'] == ('' if flexible else 'Edmonton')
                assert fields['date_length'] == ('' if flexible else '2 hours')  # derived from the service duration
                assert fields['location_type'] == fields['location_preference'] == ('' if flexible else 'To be arranged')
                assert fields['preferred_date'] == ('' if flexible else future)
                assert fields['preferred_time'] == ('' if flexible else '17:30')
                assert fields['preferred_datetime'] == ('' if flexible else future + ' 17:30 (America/Edmonton)')
                assert fields['timezone'] == 'America/Edmonton'
                assert fields['additional_info'] == 'Please advise <availability>'
                assert 'Phone: +1 780 555 0123' in fields['message'].splitlines()
                assert 'Please advise <availability>' in fields['message'].splitlines()
                if mode in ('accepted','flexible'):
                    expect(p.locator('#resultBody')).to_contain_text('Inbox delivery is not confirmed and no appointment is confirmed or reserved')
                    expect(p.locator('.result')).to_be_focused()
                else:
                    expect(p.locator('#sendFeedback')).to_contain_text('rejected' if mode=='rejected' else 'uncertain')
                    if mode=='timeout': expect(p.locator('#sendFeedback')).to_contain_text('timed out')
                    if mode!='rejected': expect(p.locator('#sendFeedback')).to_contain_text('may duplicate')
                    expect(p.locator('#submitBtn')).to_be_enabled()
                    expect(p.locator('#sendFeedback')).to_be_focused()
                    assert p.input_value('#mail')=='alex@example.invalid' and p.input_value('#notes')=='Please advise <availability>' and p.input_value('#date')==future
                    assert p.is_visible('#summary')
                assert p.evaluate('localStorage.length===0 && sessionStorage.length===0')
                assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
                assert not errors and not unexpected, (errors,unexpected)
                p.close(); print('PASS',mode,'payload, outcome, single submit, no storage or unexpected requests')
        finally:
            browser.close()

if __name__=='__main__': run()
