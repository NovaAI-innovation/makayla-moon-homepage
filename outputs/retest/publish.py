from pathlib import Path
from tempfile import TemporaryDirectory
import sys,shutil,subprocess
sys.path.insert(0,'tests')
from check_audit import sync_playwright, DIST, expect,CONFIG,SAMPLES
errors=[]
with TemporaryDirectory() as temp,sync_playwright() as pw:
    folder=Path(temp)
    subprocess.run([sys.executable,'-I','tools/build.py',temp,'--visitors'],check=True)
    names={str(p.relative_to(folder).as_posix()) for p in folder.rglob('*') if p.is_file()}
    assert len(names)==24 and {n for n in names if '/' not in n}=={'index.html','booking.html','newsletter.html'}
    assert all((DIST/n).read_bytes()==(folder/n).read_bytes() for n in names)
    print('PASS fresh visitor build, 3 pages and 21 assets, no Studio')
    b=pw.chromium.launch()
    p=b.new_page(reduced_motion='reduce')
    p.set_default_timeout(4500)
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto((DIST/'studio.html').as_uri())
    expect(p.locator('#state')).not_to_contain_text('Opening')
    p.click('[data-tab="pages"]')
    assert not p.locator('[data-key="copy.booking"]').count()
    fields=dict(bio='.descriptor',location='#location',gallery='#gallery .kicker',services='#services .intro',etiquette='#etiquette .intro')
    for k in fields:p.fill('[data-key="copy.'+k+'"]','TEST '+k)
    with p.expect_download() as dl:
        p.click('#export')
    assert dl.value.suggested_filename=='index.html'
    site=folder/'edited'
    site.mkdir()
    for file in ('booking.html','newsletter.html'):shutil.copyfile(folder/file,site/file)
    dl.value.save_as(site/'index.html')
    for path in [folder/'index.html',site/'index.html']:
        url=path.as_uri()
        p.goto(url)
        p.click('#enter')
        assert not p.locator('[href*="studio.html"]').count()
        if path.parent==site:
            for k,sel in fields.items():assert 'TEST '+k in p.text_content(sel),k
        p.click('.opener')
        for ref in p.locator('a[href^="#"]').evaluate_all('els=>els.map(el=>el.hash)'):
            assert p.locator(ref).count(),ref
        p.keyboard.press('Escape')
        p.click('#service0 summary')
        p.click('[data-choice="3"]')
        p.click('#example')
        for _ in range(3):p.click('fieldset:visible .primary')
        p.click('.result a')
        assert p.url==url
        p.click('#enter')
        p.click('#letters a[href="newsletter.html"]')
        p.click('#home')
        assert p.url==url
        print('PASS',path.parent==site and 'edited offline export, five copy changes' or 'visitor files','sections, rate to receipt to home, signup to home')
    held=[]
    def api(route):
        if route.request.method=='GET':return route.fulfill(json=CONFIG)
        held.append(route)
    p.route('http://127.0.0.1:9999/newsletter.html',lambda r:r.fulfill(path=DIST/'newsletter.html',content_type='text/html; charset=utf-8'))
    p.route('**/api/newsletter/**',api)
    p.goto('http://127.0.0.1:9999/newsletter.html')
    p.check('#adult')
    p.check('#sms')
    for bad in ['+.......','+1 2 3 4','+00000000','+1234567890123456']:
        p.fill('#smsAddress',bad)
        p.click('#send')
        assert p.evaluate('!document.querySelector("#smsAddress").validity.valid')
        assert not held
    p.fill('#smsAddress',SAMPLES['phone'])
    p.click('#send')
    expect(p.locator('#email')).to_be_disabled()
    assert p.is_disabled('#sms') and p.is_disabled('#smsAddress') and p.is_disabled('#adult')
    assert len(held)==1 and set(held[0].request.post_data_json)=={'sms','version','adult'}
    held[0].fulfill(json={'failed':[]})
    expect(p.locator('#lead')).to_contain_text('text message')
    assert not errors,errors
    print('PASS invalid SMS rejected without requests, pending choices locked, accepted channel named')
    b.close()
