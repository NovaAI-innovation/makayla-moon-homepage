from uxlib import *
import uxlib as u
out=Path('outputs/conversion/evidence')
def log(*a):print(*a,flush=True)
def capture(n):
 t.wait_for_timeout(250);t.screenshot(path=str(out/f'{n}{w}.png'))
def enter():
 t.click('#enter');t.wait_for_timeout(600)
def follow(s):
 e=t.locator(s+':visible').first;label=e.inner_text();e.click();t.wait_for_timeout(450)
 log(w,label,'=>',t.url.split('/')[-1],'gate',t.locator('#enter').is_visible(),'focus',t.evaluate('document.activeElement.id'))
for w in [390,1440]:
 page('index',w,844 if w==390 else 900);t=u.t;enter()
 for info in ['privacy','terms','contact']:
  t.click('footer [data-info='+info+']');log(w,info,t.inner_text('#panel'));capture(info)
  if info=='terms':
   follow('#panel [data-expand]');log('open',t.locator('#services details[open]').all_inner_texts());capture('deposit')
  elif info=='contact':follow('#panel a')
  else:t.keyboard.press('Escape')
 t.close()
 for s in ['#services a.primary','#etiquette a.primary','#letters a[href="newsletter.html"]']:
  page('index',w,844 if w==390 else 900);t=u.t;enter();follow(s)
  if 'letters' in s:
   t.click('#privacy summary');log(t.inner_text('#privacy'));capture('signupPrivacy')
  else:
   log('initial service',t.input_value('#service'));t.click('#example');follow('a[href="index.html#services"]')
   if t.locator('#enter').is_visible():enter()
   log('rates return',t.url.split('/')[-1],t.evaluate('document.activeElement.id'))
  t.close()
page('index');t=u.t;enter()
for sel in ['#services details','#etiquette details']:
 for el in t.locator(sel).all():
  el.locator('summary').click();log(el.inner_text())
log('external',t.locator('a[target="_blank"]').evaluate_all("es=>[...new Set(es.map(e=>e.hostname))]"))
t.close();b.close()
