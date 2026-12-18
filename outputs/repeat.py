exec(open("outputs/probe.py").read().split("if __name__")[0])
w=360
start('booking',w);t.set_viewport_size(dict(width=w,height=740));t.click('#example');t.locator('button.primary:visible').first.click();t.wait_for_timeout(1200);shot('settled')
t.close()
for w in [390,1440]:
 start('index',w);t.click('#enter');t.wait_for_timeout(1550)
 t.add_style_tag(content='.address,.descriptor,.onward,.opener{visibility:hidden!important}')
 t.screenshot(path=str(out/f'backdrop{w}.png'));t.close()
b.close()
