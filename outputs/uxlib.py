from pathlib import Path
from playwright.sync_api import sync_playwright
import json
d=Path('outputs/ux/evidence')
p=sync_playwright().start();b=p.chromium.launch()
def page(n,w=390,h=844,touch=False):
 global t
 t=b.new_page(viewport=dict(width=w,height=h),has_touch=touch,is_mobile=touch,reduced_motion='reduce')
 t.set_default_timeout(3500)
 t.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:') else r.abort())
 t.goto(Path(n+'.html').resolve().as_uri());t.evaluate('document.fonts.ready')
def snap(n,axe=True):
 t.wait_for_timeout(380)
 print(n,t.evaluate('document.activeElement.id||document.activeElement.tagName'),flush=True)
 t.screenshot(path=str(d/(n+'.png')))
 (d/(n+'.txt')).write_text(t.locator('body').aria_snapshot(),encoding='utf8')
 if axe:
  if not t.evaluate('!!window.axe'):t.add_script_tag(path='outputs/package/axe.min.js')
  a=t.evaluate("""async()=>{let r=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return {version:r.testEngine.version,passes:r.passes.map(x=>x.id),incomplete:r.incomplete.map(x=>x.id),issues:r.violations.map(v=>[v.id,v.nodes.map(n=>[n.target,n.failureSummary])])}}""")
  (d/(n+'.json')).write_text(json.dumps(a,indent=1))
  print([v[0] for v in a['issues']],flush=True)
def tap(s):t.locator(s).first.tap()
def active():return t.evaluate('[document.activeElement.id,document.activeElement.validationMessage]')
