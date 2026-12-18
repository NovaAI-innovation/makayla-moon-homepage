from pathlib import Path
import sys,json
sys.path.insert(0,'tests')
from check_audit import Handler,ThreadingHTTPServer,Thread,sync_playwright,DIST,expect,fits
out=Path(__file__).parent
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/preview/'
data=json.loads(Path('src/content.json').read_text(encoding='utf8'))
def decode(p,sel):
 im=p.locator(sel)
 im.evaluate('async img=>{await img.decode()}')
 return im.evaluate('img=>[img.naturalWidth,img.naturalHeight,getComputedStyle(img).objectFit, img.currentSrc.split("/").pop()]')
def resources(p):
 return p.evaluate("""()=>performance.getEntriesByType('resource').filter(e=>e.name.endsWith('.webp')).map(e=>[e.name.split('/media/').pop(),e.transferSize,e.encodedBodySize])""")
for n in range(10):assert (DIST/f'src/media/0{n}.webp').read_bytes()==Path(f'src/media/0{n}.webp').read_bytes()
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for w,h,scale in [(390,844,2),(761,900,1),(1440,900,1),(320,700,1),(844,390,1)]:
  p=b.new_page(viewport=dict(width=w,height=h),device_scale_factor=scale,reduced_motion='reduce')
  problems=[]
  p.on('pageerror',lambda e:problems.append(str(e)))
  p.on('response',lambda r:problems.append(r.url) if r.status>=400 else None)
  p.set_default_timeout(4000)
  p.goto(base+'index.html?rates=1')
  p.evaluate('document.fonts.ready')
  assert not resources(p)
  fits(p)
  p.click('#enter')
  assert decode(p,'.heroPic img')[:2]==[2313,2993]
  p.wait_for_timeout(300)
  print(w,'after entry',resources(p))
  assert all(n[0] in ['00.webp','01.webp'] for n in resources(p))
  fits(p)
  boxes=p.locator('.routes a').evaluate_all('els=>els.map(e=>e.getBoundingClientRect().toJSON())')
  print(w,'shortcut boxes',[[round(i[k]) for k in ['left','right','top','bottom']] for i in boxes])
  assert all(i['left']>=0 and i['right']<=w+1 and i['height']>=44 for i in boxes)
  p.click('.opener')
  for im in p.locator('.tile img').all():
   im.evaluate('async img=>{await img.decode()}')
   assert '/tiles/' in im.get_attribute('src')
  assert decode(p,'.tile[href="#letters"] img')[2]=='contain'
  print(w,'menu',resources(p))
  p.keyboard.press('Escape')
  p.click('#etiquette .scroll')
  expect(p.locator('#letters')).to_be_focused()
  if p.is_visible('#letters .pin'):
   expect(p.locator('#letters .pin img')).to_have_attribute('src','src/media/09.webp')
   val=decode(p,'#letters .pin img')
   geom=[p.locator('#letters .pin '+s).bounding_box() for s in ['img','p']]
   print(w,'pin',val,geom)
   assert val==[4032,2688,'contain','09.webp']
   assert geom[0]['y']>=p.locator('header').bounding_box()['height']-1
   assert geom[1]['y']+geom[1]['height']<=h
   p.locator('#letters .pin').screenshot(path=out/f'Letters{w}.png')
  else:
   print(w,'pin hidden')
   assert w<=760
  if w in (390,1440):
   p.click('#lettersForm a[href="#gallery"]')
   seen=set()
   for i,s in enumerate(data['sets']):
    p.click(f'.issue[data-group="{i}"]')
    for j,key in enumerate(s['photos']):
     p.click(f'.thumbs [data-index="{j}"]')
     info=decode(p,'.fullFrame img')
     assert info[2]=='contain' and info[3]==Path(data['photos'][key]['src']).name
     assert p.inner_text('.legend')==data['photos'][key]['caption']
     assert p.eval_on_selector(f'.thumbs [data-index="{j}"] img','e=>getComputedStyle(e).objectFit')=='contain'
     seen.add(info[-1])
    p.keyboard.press('Escape')
   assert len(seen)==10
   p.goto(base+'index.html?rates=1')
   p.click('#enter')
   decode(p,'.heroPic img')
   p.wait_for_timeout(250)
   print(w,'return',resources(p))
   assert any(n[0]=='00.webp' and n[1]<=300 for n in resources(p))
   print('PASS gallery with captions, full frame, thumbnails, return cache',w,scale)
  assert not problems,problems
  p.close()
 p=b.new_page(reduced_motion='reduce')
 p.goto((DIST/'index.html').as_uri())
 p.click('#enter')
 assert decode(p,'.heroPic img')[:2]==[2313,2993]
 p.click('.opener')
 assert decode(p,'.tile[href="#letters"] img')[2]=='contain'
 print('PASS file originals and menu')
 b.close()
server.shutdown()
