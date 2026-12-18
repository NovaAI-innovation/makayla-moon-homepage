from uxlib import *
import uxlib as u
out=Path('outputs/conversion/evidence')
for w,choice in [(1440,16),(390,17),(390,18),(390,15)]:
 page('index',w,844 if w==390 else 900);t=u.t;t.click('#enter');t.wait_for_timeout(450)
 el=t.locator(f'[data-choice="{choice}"]').first
 el.locator('xpath=ancestor::details/summary').click()
 print(w,el.inner_text().replace('\n',' '),flush=True);el.click();t.wait_for_url('**/booking.html*')
 print(t.url.split('/')[-1],t.locator('#service option:checked').inner_text(),t.locator('fieldset:visible label').all_inner_texts(),flush=True)
 if w==1440:
  t.click('#example');t.click('fieldset:visible a.inline');print('View rates',t.url.split('/')[-1],t.is_visible('#enter'));t.click('#enter');t.wait_for_timeout(750);print('after enter',t.evaluate('document.activeElement.id'))
 t.close()
t=b.new_page(viewport=dict(width=390,height=844))
def static(r):
 print(r.request.method,r.request.url,flush=True)
 if r.request.url.endswith('/newsletter.html'):r.fulfill(path='newsletter.html',content_type='text/html')
 else:r.fulfill(status=404,body='')
t.route('**/*',static);t.goto('https://static.invalid/newsletter.html');t.wait_for_timeout(500);print(t.locator('body').inner_text());t.screenshot(path=str(out/'static390.png'))
b.close()
