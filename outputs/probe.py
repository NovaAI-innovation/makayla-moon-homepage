from playwright.sync_api import sync_playwright
from pathlib import Path
import json
out=Path("outputs/design/evidence")
p=sync_playwright().start()
b=p.chromium.launch()
def start(name,w):
 global t
 t=b.new_page(viewport=dict(width=w,height=844 if w<500 else 900))
 t.set_default_timeout(2500)
 t.route("http**/*",lambda r:r.abort())
 t.goto(Path(name+'.html').resolve().as_uri())
 t.evaluate('document.fonts.ready')
def shot(n):
 t.wait_for_timeout(780)
 f=out/(n+str(w))
 t.screenshot(path=str(f)+'.png')
 a=t.evaluate("""()=>[...document.querySelectorAll('body *')].flatMap(e=>{
 const r=e.getBoundingClientRect(),s=getComputedStyle(e),d=[...e.childNodes].filter(x=>x.nodeType==3).map(x=>x.textContent.trim()).join('').slice(0,60)||e.placeholder||'';
 if(!r.width||!r.height||!(d||e.matches('section,img,button,input,a,header,select,textarea,footer')))return [];
 return [[e.localName+(e.id?'#'+e.id:'')+'.'+e.className,d,...[r.x,r.y,r.width,r.height].map(Math.round),s.fontFamily,s.fontSize,s.fontWeight,s.lineHeight,s.color,s.backgroundColor,s.borderColor,s.opacity,e.naturalWidth,e.naturalHeight,s.objectPosition]]})""")
 Path(str(f)+'.json').write_text(json.dumps(a,indent=1))
 print(n,w,t.evaluate('document.documentElement.scrollWidth'),flush=True)
def go(sel):
 t.locator(sel).first.evaluate("e=>e.scrollIntoView({behavior:'instant'})")
if __name__=='__main__':
 for w in [390,1440]:
  start('index',w);shot('gate');t.click('#enter');shot('home');go('#letters');shot('letters');t.close()
  for n in ['booking','newsletter']:
   start(n,w);shot(n);print(t.locator('body').inner_text()[:850].encode('ascii','replace'));t.close()
 b.close()
