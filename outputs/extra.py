exec(open("outputs/probe.py").read().split("if __name__")[0])
for w in [390,1440]:
 start('booking',w);t.click('#example');t.locator('button.primary:visible').first.click();t.wait_for_timeout(1300);shot('settled');t.close()
 start('index',w);t.click('#enter');t.wait_for_timeout(2200);shot('stable')
 print(t.locator('.onward').first.evaluate("""e=>{let a=[];for(;e;e=e.parentElement)a.push([e.className,getComputedStyle(e).opacity,getComputedStyle(e).filter]);return a}"""))
 for n in ['etiquette','payments','gallery']:
  go('#'+n);shot(n)
 t.locator('.issue').nth(1).click();shot('bloom')
 t.keyboard.press('Escape');t.wait_for_timeout(450);t.locator('.issue').nth(2).click();shot('duty')
 t.close()
b.close()
