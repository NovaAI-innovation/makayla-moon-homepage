from uxlib import *
import uxlib as u
def key(k):t.keyboard.press(k)
def tab(sel):
 for i in range(70):
  if t.evaluate("s=>document.activeElement.matches(s)",sel):
   print(sel,i,'tabs');return True
  key('Tab')
 print('missed',sel,active());return False
page('index',1440,900);t=u.t
tab('#enter');key('Enter');t.wait_for_timeout(900);tab('.opener');key('Enter');t.wait_for_timeout(400);print('open',t.evaluate("document.activeElement.outerHTML.slice(0,90)"));key('ArrowRight');key('Escape');print('escape',t.evaluate('document.activeElement.className'))
tab('.issue');key('Enter');t.wait_for_timeout(500);print('lightbox',t.evaluate("document.querySelector('#lightbox').open"));key('ArrowRight');print('photo',t.locator('#lightbox').inner_text()[-110:]);key('Escape');print('returned',t.evaluate('document.activeElement.className'))
tab('#services summary');key('Enter');tab('.rate');key('Enter');t.wait_for_timeout(500);print(t.url.split('/')[-1],t.input_value('#service'))
tab('#example');key('Enter');tab('button.primary');key('Enter');tab('button.primary');key('Enter');print('review',t.inner_text('#summary'));tab('#submitBtn');key('Enter');print('receipt',t.inner_text('.result')[:145]);t.close()
page('booking');t=u.t;t.click('#example');t.click('button.primary:visible');t.fill('#fullName','   ');t.click('button.primary:visible');print('blank',t.inner_text('#summary'));snap('blank',False);t.close()
page('index');t=u.t;t.click('#enter');t.wait_for_timeout(800);t.fill('#letterEmail','case@example.invalid');t.click('#lettersForm button');print('missing',active());t.check('#letterConsent');t.click('#lettersForm button');print('recovered',active(),t.is_visible('#lettersResult'));snap('inline',False)
if t.is_visible('#lettersResult'):t.click('#lettersReset');print('reset',active())
print('targets',t.evaluate("""()=>[...document.querySelectorAll('.opener,#lettersForm input,footer button,.issue,.onward')].map(e=>[e.id||e.innerText.slice(0,12),e.offsetWidth,e.offsetHeight,getComputedStyle(e).padding])"""))
t.close();page('newsletter');t=u.t
tab('#email');key('Space');tab('#emailAddress');t.keyboard.type('case@example.invalid');tab('#adult');key('Space');tab('#send');key('Enter');print('newsletter',active(),t.inner_text('#notice'))
b.close()
