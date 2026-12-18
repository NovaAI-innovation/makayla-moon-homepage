from playwright.sync_api import sync_playwright
from pathlib import Path
import hashlib,re,json
with sync_playwright() as pw:
 b=pw.chromium.launch()
 orig=Path('booking.html').read_bytes()
 trim=re.sub(rb'data:image/png;base64,[a-zA-Z0-9+/=]{1000000,}',b'',orig)
 print('bytes',len(orig),len(trim))
 for w,h in [(390,844),(1440,900)]:
  t=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce')
  t.set_default_timeout(2500)
  t.route('**/*',lambda r:r.fulfill(body=data,content_type='text/html') if r.request.url.startswith('https://site.invalid/booking') else r.abort())
  def shot():
   t.wait_for_timeout(200);return hashlib.sha256(t.screenshot(full_page=True,animations='disabled')).hexdigest()
  for data in [orig,trim]:
   shots=[]
   for i in (range(19) if w==390 and data==orig else [3]):
    t.goto('https://site.invalid/booking.html?service='+str(i));t.evaluate('document.fonts.ready')
    assert t.input_value('#service')==str(i)
    label=t.locator('#service option:checked').inner_text()
    if i==3:shots.append(shot())
    t.click('#example');t.click('#request .primary:visible')
    if i==3:shots.append(shot())
    t.click('#request .primary:visible')
    assert label in t.inner_text('#summary')
    if i==3:shots.append(shot())
    t.click('#submitBtn');assert t.locator('.result').is_visible()
    if i==3:shots.append(shot())
    t.click('#reset');assert not t.input_value('#mail')
    print(w,len(data),i,label,'review receipt reset OK')
   print(w,len(data),shots)
   if data==orig:before=shots
   else:print('matches',w,[x==y for x,y in zip(before,shots)])
  t.close()
 b.close()
