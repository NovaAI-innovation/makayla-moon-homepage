"""Run after the default build. Verifies the Studio magic-link exchange without a server."""
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

studio = Path(__file__).resolve().parents[1] / 'dist/studio.html'
mock = '''
const pending=window.pending=[];window.fetch=(url,opts)=>new Promise(resolve=>pending.push({url,opts,resolve}));
window.reply=([key,data,status])=>{
 const i=pending.findIndex(r=>(r.opts.method||'GET')+' '+r.url.split('/').pop()===key);
 if(i<0)throw Error('Missing request '+key);
 pending.splice(i,1)[0].resolve({ok:status===200,status,json:async()=>data});
};
'''
gallery = dict(data=[dict(slug='gallery-fixture', revision=3, published_fields=None, fields=dict(
    src='01.webp', alt='Fixture photo', caption='', focus_x=50, focus_y=50, order=0))], media=['01.webp'])


def exercise(page, query, expected_token, label):
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script(mock)
    html = studio.read_text().replace('"api":""', '"api":"https://studio.invalid"', 1)
    page.route("**/*", lambda route: route.fulfill(content_type="text/html", body=html)
               if route.request.url.startswith("https://studio.invalid/") else route.abort())
    page.goto("https://studio.invalid/studio.html" + query)
    page.wait_for_function('pending.length > 0')

    # The exchange is the first request, carries the token, and the URL is cleaned.
    request = page.evaluate('pending[0] && ({url: pending[0].url, method: pending[0].opts.method, body: pending[0].opts.body})')
    assert request['url'] == 'https://studio.invalid/v1/studio/session', request['url']
    assert request['method'] == 'POST'
    assert request['body'] == '{"email":"","magic_token":"' + expected_token + '"}'
    assert page.evaluate('location.search') == '', page.evaluate('location.search')

    page.evaluate('reply(["POST session", {token: "session-token", email: "operator@example.test"}, 200])')
    expect(page.locator('#session')).to_contain_text('operator@example.test')
    expect(page.locator('#state')).not_to_contain_text('Opening')
    page.evaluate('(data) => reply(["GET gallery", data, 200])', gallery)
    assert not errors, errors
    print('PASS Studio magic link', label)


with sync_playwright() as p:
    browser = p.chromium.launch(args=['--host-resolver-rules=MAP * ~NOTFOUND'])
    try:
        for width, height in [(1440, 900), (390, 844)]:
            pg = browser.new_page(viewport=dict(width=width, height=height))
            pg.set_default_timeout(2500)
            exercise(pg, '?token_hash=hash-fixture&type=magiclink', 'hash-fixture', 'token_hash %d' % width)
            pg.close()
            pg = browser.new_page(viewport=dict(width=width, height=height))
            pg.set_default_timeout(2500)
            exercise(pg, '?token=legacy-fixture&type=email', 'legacy-fixture', 'legacy %d' % width)
            pg.close()
    finally:
        browser.close()
