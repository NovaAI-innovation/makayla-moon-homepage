from uxlib import *
import uxlib as u
page('index',touch=True);t=u.t
snap('gate');tap('#enter');t.wait_for_timeout(900);snap('home');tap('.opener');snap('menu')
t.keyboard.press('Escape');t.evaluate("document.querySelector('#services').scrollIntoView()");tap('#services summary');snap('rates')
tap('#services [data-choice="3"]');t.wait_for_url('**/booking.html*');print(t.url.split('/')[-1]);snap('plan')
tap('button.primary:visible');print(active());snap('invalid',False)
tap('#example');tap('button.primary:visible');snap('contact')
tap('button.primary:visible');snap('review')
tap('[data-step="1"]');tap('[data-step="0"]');print('retained',t.input_value('#city'),t.input_value('#mail'))
tap('button.primary:visible');tap('button.primary:visible');tap('#submitBtn');snap('receipt');tap('#reset');print('reset',t.input_value('#city'),t.input_value('#mail'));t.close()
page('newsletter',touch=True);t=u.t;snap('signup');tap('#adult');tap('#send');snap('noChannel');tap('#email');t.fill('#emailAddress','test@example.invalid');tap('#send');snap('preview')
b.close()
