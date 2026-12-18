from uxlib import *
import uxlib as u,csv
with open(d/'widths.csv','w',newline='') as f:
 c=csv.writer(f);c.writerow(['template','width','height','docWidth','headerBottom','nav','first label or heading y','visible overflow candidates','select width','text width'])
 for n in ['index','booking','newsletter']:
  page(n);t=u.t
  if n=='index':t.click('#enter');t.wait_for_timeout(850)
  if n=='booking':t.select_option('#service','3')
  if n=='newsletter':t.check('#email');t.check('#sms')
  def measure(mode,w,h):
   t.set_viewport_size(dict(width=w,height=h));t.wait_for_timeout(85)
   a=t.evaluate("""()=>{let s=document.querySelector('#service'),ctx=document.createElement('canvas').getContext('2d');if(s)ctx.font=getComputedStyle(s).font;return [document.documentElement.scrollWidth,document.querySelector('header').getBoundingClientRect().bottom,[...document.querySelectorAll('header a,header button')].filter(e=>e.offsetWidth).map(e=>e.innerText).join('/'),(document.querySelector('fieldset:not([hidden]) label')||document.querySelector('h1')).getBoundingClientRect().y,[...document.querySelectorAll('button,a,h1,h2,label,p,summary')].filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+2&&e.getBoundingClientRect().height).map(e=>e.tagName+'.'+e.className).slice(0,5).join(' '),s?.offsetWidth,s&&ctx.measureText(s.selectedOptions[0].text).width]}""")
   c.writerow([mode,w,h,*a]);f.flush()
  for w in [320,340,350,360,370,371,380,390,440,441,510,511,600,760,761,810,811,920,921,979,980,1030,1031,1050,1051,1200,1440]:
   measure(n,w,844 if w<761 else 900)
   if w in ([340,350,360,370,371,380,390] if n=='booking' else [320]):snap(n+str(w),False)
  measure(n,844,390);snap(n+'Landscape',False)
  if n=='booking':
   t.click('#example');t.click('button.primary:visible')
   for w,h in [(844,390),(390,525),(390,844),(390,900),(390,927),(390,928),(390,950),(390,1000),(390,1050),(390,1100),(1440,900)]:
    measure('contact',w,h);t.evaluate("document.querySelector('fieldset:not([hidden])').scrollIntoView()");measure('aligned',w,h)
  t.close()
b.close()
