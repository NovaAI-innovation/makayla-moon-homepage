exec(open("outputs/probe.py").read().split("if __name__")[0])
for w in [390,1440]:
 start('index',w);t.click('#enter');t.wait_for_timeout(900)
 for n in ['platforms','gallery','services']:
  go('#'+n);shot(n)
 t.locator('#services summary').first.click();shot('rates')
 t.locator('.opener').first.click();shot('menu');t.close()
 start('booking',w);t.click('#example')
 for n in ['contact','review','receipt']:
  t.locator('button.primary:visible').first.click();shot(n)
 t.close()
 start('newsletter',w);t.click('#email');go('#email');shot('selected');t.close()
 start('index',w);t.evaluate('document.fonts.clear()');t.evaluate('''()=>{for(let s of document.styleSheets)for(let i=s.cssRules.length-1;i>=0;i--)if(s.cssRules[i].type===5)s.deleteRule(i)}''');t.click('#enter');shot('fallback');t.close()
b.close()
