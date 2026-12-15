"""Add the Moon Letters newsletter to the shared generator sources, once.

Edits site.js, site.css, editorial.css and studio.js in src/ in place (idempotent
by marker). Ported from the deployed Layout patches, adapted to the data-driven
generator: slots instead of a photos array, and Studio's template re-encode.
"""
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parent / 'src'
if "'booking','letters']" in (root / 'site.js').read_text(encoding='utf8'):
    print('already patched — nothing to do')
    raise SystemExit(0)

def sub1(text, old, new, label):
    n = text.count(old)
    if n != 1:
        raise SystemExit('FAIL [%s]: expected 1 occurrence, found %d' % (label, n))
    return text.replace(old, new)

# ------------------------------------------------------------------ site.js
site = (root / 'site.js').read_text(encoding='utf8')

site = sub1(site,
    "const sections = ['home','platforms','gallery','services','etiquette','booking']",
    "const sections = ['home','platforms','gallery','services','etiquette','booking','letters']",
    'sections')

site = sub1(site,
    """const marker=(i)=>`<div class="marker"><span class="meter small">${pad(i+1)} <i style="--i:${(i+1)/6*100}%"></i> 06</span><a class="scroll small" href="#${sections[i+1]||'home'}">${icon('down',16)} ${i===0?'Scroll to explore':i===5?'Back to top':'Next · '+sections[i+1]}</a><div class="social">${external('Instagram',icon('ig'))}${external('Twitch',icon('twitch'))}${external('X',icon('x'))}</div></div>`""",
    """const marker=(i)=>`<div class="marker"><span class="meter small">${pad(i+1)} <i style="--i:${(i+1)/sections.length*100}%"></i> ${pad(sections.length)}</span><a class="scroll small" href="#${sections[i+1]||'home'}">${icon('down',16)} ${i===0?'Scroll to explore':i===sections.length-1?'Back to top':'Next · '+sections[i+1]}</a><div class="social">${external('Instagram',icon('ig'))}${external('Twitch',icon('twitch'))}${external('X',icon('x'))}</div></div>`""",
    'marker')

site = sub1(site,
    "${formMarkup()}</div></div>${marker(5)}</section>\n </main>",
    """${formMarkup()}</div></div>${marker(5)}</section>
 <section id="letters" class="editorial reverse" tabindex="-1"><div class="columns"><div class="portrait"><div class="pin"><span class="portraitSlot" data-page="letters"></span><p class="small">Moon Letters &nbsp; / &nbsp; News &amp; offers</p></div></div>
 <div class="reading"><p class="kicker">Newsletter</p><h2>Moon <em>Letters</em></h2>
 <p class="intro">A note from me when a new collection lands, with occasional news and offers. No noise, and you can leave whenever you like.</p>
 <form id="lettersForm" autocomplete="off" novalidate>
 <label>Email address<input type="email" id="letterEmail" placeholder="you@example.com" maxlength="254" autocomplete="email" required></label>
 <label class="consent"><input type="checkbox" id="letterConsent" required><span>I agree to receive the Makayla Moon newsletter with new collections, announcements and offers. I can unsubscribe at any time. <a href="#letters" data-info="privacy">Privacy</a>.</span></label>
 <div class="actions"><button class="button primary">Join the list ${arrow}</button><a href="#gallery" class="inline">See the collections</a></div>
 <p class="hint lettersNote">Preview only. Nothing is sent or saved. Each subscription would be confirmed by email, and links would expire in 24 hours. Text messages and the full opt-in flow are on the <a href="newsletter.html">signup page</a>.</p>
 </form>
 <div class="result" id="lettersResult" hidden tabindex="-1"><p class="kicker lettersFrom">Moon Letters</p><h3>You\u2019re on the list</h3><p>A confirmation note would arrive at <b data-mail></b>. Open its link within 24 hours to confirm. Nothing was sent in this preview.</p><div class="actions"><button type="button" class="inline" id="lettersReset">Use a different email</button></div></div>
 </div></div>${marker(6)}</section>
 </main>""",
    'letters section')

site = sub1(site,
    """<div>${external('Shop')}<a href="newsletter.html" target="_blank" rel="noopener noreferrer" aria-label="Newsletter, opens in a new tab">Newsletter</a><button data-info="contact">Contact</button>""",
    """<div>${external('Shop')}<a href="#letters">Newsletter</a><a href="studio.html">Studio</a><button data-info="contact">Contact</button>""",
    'footer')

site = sub1(site,
    """<div class="extras"><a href="newsletter.html" target="_blank" rel="noopener noreferrer" aria-label="Newsletter, opens in a new tab">Newsletter</a><a href="#etiquette">Etiquette</a>${external('Shop')}</div>""",
    """<div class="extras"><a href="#letters">Newsletter</a><a href="#etiquette">Etiquette</a>${external('Shop')}</div>""",
    'menu')

site = sub1(site,
    " else if(d.info)openPanel(d.info)",
    " else if(d.info){e.preventDefault();openPanel(d.info)}",
    'data-info')

site = sub1(site,
    " initRequest()\n setupScenes()\n followHash()",
    " initRequest()\n setupScenes()\n initLetters()\n followHash()",
    'init call')

init_letters = """function initLetters(){
 const form=$('#lettersForm'), result=$('#lettersResult')
 if(!form)return
 const mail=$('#letterEmail'), consent=$('#letterConsent')
 mail.oninput=()=>mail.setCustomValidity('')
 form.onsubmit=e=>{
  e.preventDefault()
  const value=mail.value.trim()
  if(!value||!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]{2,}$/.test(value)){
   mail.setCustomValidity('Enter an email address like you@example.com')
   mail.reportValidity()
   return
  }
  mail.setCustomValidity('')
  if(!consent.checked){
   consent.setCustomValidity('Please agree to receive Moon Letters')
   consent.reportValidity()
   return
  }
  consent.setCustomValidity('')
  result.querySelector('[data-mail]').textContent=value
  form.hidden=true
  result.hidden=false
  result.focus({preventScroll:true})
 }
 $('#lettersReset').onclick=()=>{
  form.reset()
  result.hidden=true
  form.hidden=false
  mail.focus({preventScroll:true})
 }
}
function initRequest(){"""
site = sub1(site, "function initRequest(){", init_letters, 'initLetters')

# Fill the letters portrait from the second photo of the second collection,
# which no page slot or collection cover uses. Runs after the DOM is built.
site = sub1(site,
    " initRequest()\n setupScenes()\n initLetters()\n followHash()",
    """ initRequest()
 setupScenes()
 initLetters()
 const lettersSlot=$('#letters .portraitSlot')
 if(lettersSlot){const set=sets[1]||sets[0],id=(set&&set.photos[1])||(set&&set.photos[0]);if(id)lettersSlot.outerHTML=imageTag(id)}
 followHash()""",
    'letters portrait')

(root / 'site.js').write_text(site, encoding='utf8', newline='\n')
print('site.js patched')

# ------------------------------------------------------------------ site.css
css = (root / 'site.css').read_text(encoding='utf8')
letters_css = """
/* Newsletter signup */
#letters{background:linear-gradient(120deg,#0f231b,#09140f 55%)}
.consent{display:flex;align-items:flex-start;gap:12px;margin:2px 0 20px;font-size:14px;line-height:1.55}
.consent span{font-size:14px;color:var(--muted);margin-left:0}
.consent input{appearance:none;display:grid;place-content:center;flex:0 0 20px;width:20px;height:20px;min-height:0;margin:3px 0 0;padding:0;border:1px solid #ebcc867d;border-radius:0;background:#0b1a14;cursor:pointer}
.consent input:checked{background:var(--accent);border-color:transparent}
.consent input:checked:before{content:"";width:9px;height:5px;border:solid #fff;border-width:0 0 2px 2px;transform:translateY(-1px) rotate(-45deg)}
.consent a{color:var(--gold);text-decoration:underline;text-underline-offset:4px}
.lettersNote{margin-top:16px}
.lettersFrom{color:var(--gold)}"""
css = sub1(css, "footer{padding:36px var(--edge)", letters_css.strip() + "\nfooter{padding:36px var(--edge)", 'site.css letters')
(root / 'site.css').write_text(css, encoding='utf8', newline='\n')
print('site.css patched')

# ------------------------------------------------------------------ studio.js
studio = (root / 'studio.js').read_text(encoding='utf8')
studio = sub1(studio,
    "Keep newsletter.html next to that file. Signups need the newsletter server.",
    "The newsletter signup is included in the page itself. Signups need the newsletter server.",
    'studio backup copy')
(root / 'studio.js').write_text(studio, encoding='utf8', newline='\n')
print('studio.js patched')

# ------------------------------------------------------------------ editorial.css
ed = (root / 'editorial.css').read_text(encoding='utf8')
if 'portraitSlot' not in ed:
    ed += "\n.portraitSlot{display:block}\n.portraitSlot img{aspect-ratio:4/5;height:auto;max-height:72svh;object-position:50% 22%}\n"
    (root / 'editorial.css').write_text(ed, encoding='utf8', newline='\n')
    print('editorial.css patched')

# ------------------------------------------------------------------ content.json
data = json.loads((root / 'content.json').read_text(encoding='utf8'))
print('content.json: sets=%d, letters portrait will use %s' % (len(data['sets']), data['sets'][1]['photos'][1]))
