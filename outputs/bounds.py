from uxlib import *
import uxlib as u
page('booking');t=u.t;t.select_option('#service','3')
for w in range(370,381):
 t.set_viewport_size(dict(width=w,height=844))
 print(w,t.locator('#service').bounding_box()['width'])
 t.locator('#service').screenshot(path=str(d/f'select{w}.png'))
t.click('#example');t.click('button.primary:visible')
for h in [890,893,894,927,928,929,930]:
 t.set_viewport_size(dict(width=390,height=h));t.evaluate("document.querySelector('fieldset:not([hidden])').scrollIntoView()")
 print(h,t.locator('fieldset:visible legend').bounding_box()['y'],t.locator('fieldset:visible label').first.bounding_box()['y'])
print(t.evaluate("[...document.querySelectorAll('input')].map(e=>[e.id,e.type,e.autocomplete])"))
b.close()
