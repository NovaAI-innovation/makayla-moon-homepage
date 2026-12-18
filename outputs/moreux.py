from uxlib import *
import uxlib as u
page('index',1440,900);t=u.t
t.keyboard.press('Tab');t.keyboard.press('Enter');t.wait_for_timeout(850)
for key in ['Shift+Tab','Shift+Tab','Enter','ArrowRight','Escape']:
 t.keyboard.press(key);t.wait_for_timeout(200);print(key,t.evaluate("[document.activeElement.className,document.querySelector('#overview').open]"))
t.close()
page('booking',touch=True);t=u.t;tap('#example');t.fill('#city','   ');tap('button.primary:visible');t.select_option('#met',index=1);t.select_option('#channel',index=1);t.fill('#phone','abc');tap('button.primary:visible');print('review',t.inner_text('#summary'));t.reload();print('reload',t.input_value('#city'),t.input_value('#mail'))
t.close()
page('booking',touch=True);t=u.t;tap('#example');tap('button.primary:visible');t.set_viewport_size(dict(width=390,height=480));tap('#mail');t.fill('#mail','bad');tap('button.primary:visible');print('reduced height error',active());t.fill('#mail','case@example.invalid');tap('button.primary:visible');print('review',t.is_visible('#summary'));tap('#submitBtn');print('receipt',t.is_visible('.result'));t.close()
page('index',touch=True);t=u.t;tap('#enter');t.wait_for_timeout(800);tap('.opener');t.wait_for_timeout(400);print('menu',t.locator('#overview .selected').inner_text())
for i in range(6):
 if 'services' in t.locator('#overview .selected').inner_text().lower():break
 t.get_by_role('button',name='Next',exact=True).tap();t.wait_for_timeout(350)
tap('#overview .selected');t.wait_for_timeout(500);print('target',t.url.split('/')[-1],active());t.close()
b.close()
