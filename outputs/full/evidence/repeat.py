from pathlib import Path
exec(Path('outputs/full/evidence/lab.py').read_text(encoding='utf-8-sig').split('with sync_playwright()')[0])
import hashlib,re
with sync_playwright() as pw:
 b=pw.chromium.launch()
 for w,h in [(390,844),(1440,900)]:
  for i in range(3):
   t=b.new_page(viewport=dict(width=w,height=h),reduced_motion='reduce')
   t.add_init_script("""window.shifts=[];new PerformanceObserver(l=>l.getEntries().filter(e=>!e.hadRecentInput).forEach(e=>shifts.push([e.value,e.sources.map(s=>s.node?.tagName+'.'+s.node?.className)]))).observe({type:'layout-shift',buffered:true})""")
   for page in ['newsletter','index','booking']:
    for j in range(2 if i==0 else 1):
     t.goto(base+page+'.html');t.evaluate('document.fonts.ready');t.wait_for_timeout(350)
     print(w,i,page,j,t.evaluate("""()=>{let e=performance.getEntriesByType('navigation')[0];return [e.transferSize,Math.round(e.loadEventEnd),shifts]}"""))
   if i==0:
    def shot():
     return hashlib.sha256(t.screenshot(full_page=True)).hexdigest()[:16]
    print('booking',w,'all',shot(),t.evaluate("""Array.from(document.querySelectorAll('*')).flatMap(e=>['','::before','::after'].map(p=>[e.tagName,e.className,p,getComputedStyle(e,p||null).backgroundImage.length])).filter(x=>x[3]>5000)"""))
    original=Path('booking.html').read_text(encoding='utf8')
    trimmed=re.sub(r'data:image/png;base64,[a-zA-Z0-9+/=]{1000000,}','',original)
    t.route('**/booking.html',lambda r:r.fulfill(content_type='text/html',body=trimmed))
    t.goto(base+'booking.html');t.evaluate('document.fonts.ready');t.wait_for_timeout(350)
    print('booking',w,'temporary removal two PNGs',shot(),'bytes removed',len(original)-len(trimmed))
   t.close()
 b.close()
s.shutdown()
