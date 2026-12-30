"""Run after the default build. No server: resolve each Studio fetch explicitly."""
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
    src='01.webp', alt='Fixture photo', caption='', focus_x=50, focus_y=50, order=0))], media=['01.webp', '02.webp'])
links = dict(data=[dict(slug='links-fixture', revision=2, published_fields=None, fields=dict(
    platform='X', username='first fixture', url='https://example.invalid/x', description=None, order=0))])
services = dict(data=[dict(slug='service-0', revision=1, published_fields=None, fields=dict(
    service_id=0, name='Fixture service', group='local', duration=None, price=None, note=None,
    description='Fixture description', details='Fixture details', location=True, timing=True, order=0))])


def links_with(username):
    return dict(data=[dict(links['data'][0], fields=dict(links['data'][0]['fields'], username=username))])


def invalid_collections():
    yield {}
    for shape in (None, {}, 'x', [None], [dict(slug='a', fields=None)], [dict(slug='a')]):
        yield dict(data=shape)


def exercise(page):
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script(mock)
    html = studio.read_text().replace('"api":""', '"api":"https://studio.invalid"', 1)
    page.route("**/*", lambda route: route.fulfill(content_type="text/html", body=html)
               if route.request.url == "https://studio.invalid/" else route.abort())
    page.goto("https://studio.invalid/")
    expect(page.locator('#state')).not_to_contain_text('Opening')
    label = page.locator('#session')
    galleryBox = page.locator('#galleryCmsBox')
    linksBox = page.locator('#linksCmsBox')
    servicesBox = page.locator('#servicesCmsBox')

    def reply(key, data, status=200):
        page.evaluate('args=>reply(args)', [key, data, status])

    def login(name):
        page.click('#signin')
        page.fill('#signemail', name+'@example.test')
        page.click('#signgo')
        reply('POST session', {})
        expect(page.locator('#signemail')).to_have_value(name+'@example.test')
        page.fill('#signcode', '123456')
        page.click('#signgo')
        reply('POST session', dict(token=name, email=name+'@example.test'))

    def keyboard(locator):
        locator.focus()
        page.keyboard.press('Enter')

    # Signed out: Studio opens on the Gallery CMS tab, which makes no request before sign-in.
    assert page.eval_on_selector_all('nav [data-tab]', 'els=>els.map(e=>e.dataset.tab)') == \
        ['galleryCms', 'linksCms', 'servicesCms', 'sets', 'library', 'pages', 'backup']
    assert page.locator('nav [data-tab=inbox], nav [data-tab=metrics], #reading, #livedata, #inboxdata').count() == 0
    expect(galleryBox).to_contain_text('Sign in to manage the gallery')
    assert page.evaluate('pending.length') == 0

    login('first')
    reply('GET gallery', gallery)
    page.select_option('#galleryCmsItem', 'gallery-fixture')
    expect(galleryBox.locator('[name=alt]')).to_have_value('Fixture photo')
    expect(galleryBox.locator('#galleryPublish')).to_be_enabled()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.click('[data-tab=servicesCms]')
    reply('GET services', services)
    page.select_option('#servicesCmsItem', 'service-0')
    expect(servicesBox.locator('[name=name]')).to_have_value('Fixture service')
    assert servicesBox.locator('[name=service_id]').evaluate('e=>e.readOnly')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    # A failed load keeps the editor empty and offers a keyboard-operable retry.
    page.click('[data-tab=linksCms]')
    reply('GET links', {}, 503)
    expect(linksBox).to_contain_text('Links could not load')
    expect(linksBox.locator('form')).to_have_count(0)
    keyboard(linksBox.get_by_role('button', name='Retry'))
    reply('GET links', links)
    page.select_option('#linksCmsItem', 'links-fixture')
    expect(linksBox.locator('[name=username]')).to_have_value('first fixture')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')

    # Keep two reloads pending through sign-out and replacement by a second session.
    page.click('[data-tab=linksCms]')
    page.click('[data-tab=linksCms]')
    page.click('#signin')
    assert 'first fixture' not in page.inner_text('#workspace')
    expect(label).to_contain_text('Signed out')
    login('second')
    assert page.evaluate('pending.map(r=>r.opts.headers.authorization)') == \
        ['Bearer first', 'Bearer first', 'Bearer first', 'Bearer second']
    reply('DELETE session', {})
    reply('GET links', {}, 401)  # A stale 401 must not sign the new session out.
    reply('GET links', links_with('Stale private fixture'))
    reply('GET links', links_with('New fixture'))
    expect(label).to_contain_text('second@example.test')
    page.select_option('#linksCmsItem', 'links-fixture')
    expect(linksBox.locator('[name=username]')).to_have_value('New fixture')
    assert 'Stale private fixture' not in linksBox.inner_text()

    page.click('[data-tab=linksCms]')
    for invalid in invalid_collections():
        reply('GET links', invalid)
        expect(linksBox.locator('form')).to_have_count(0)
        expect(linksBox).to_contain_text('Links could not load')
        linksBox.get_by_role('button', name='Retry').click()
    reply('GET links', {}, 401)
    expect(page.locator('#signin')).to_have_text('Sign in')
    assert 'second@' not in label.inner_text()
    expect(linksBox).to_contain_text('Sign in to manage public links')
    expect(linksBox.locator('form')).to_have_count(0)

    login('third')
    page.click('#signin')
    reply('GET links', links)  # Stale success for the signed-out session is ignored.
    reply('DELETE session', {})
    expect(linksBox.locator('form')).to_have_count(0)
    expect(page.locator('#signinbox input')).to_have_count(0)
    login('fourth')
    page.click('[data-tab=galleryCms]')
    reply('GET gallery', {}, 401)
    reply('GET links', links)  # Stale reply from before the expiry is ignored.
    expect(label).to_contain_text('sign in again')
    expect(page.locator('#signin')).to_have_text('Sign in')
    assert not errors, errors
    assert page.evaluate('pending.length') == 0


with sync_playwright() as p:
    browser = p.chromium.launch(args=['--host-resolver-rules=MAP * ~NOTFOUND'])
    try:
        for width, height in [(1440, 900), (390, 844)]:
            pg = browser.new_page(viewport=dict(width=width, height=height))
            pg.set_default_timeout(2500)
            exercise(pg)
            pg.close()
            print('PASS Studio session', width, height)
    finally:
        browser.close()
