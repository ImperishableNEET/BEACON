from pathlib import Path
from playwright.sync_api import sync_playwright
import os
with sync_playwright() as pw:
 browser=pw.firefox.launch(headless=True,executable_path=os.getenv("TEST_FIREFOX"))
 p=browser.new_page(offline=True)
 p.add_init_script("""window.peak=0;window.played=0;
 const play=AudioBufferSourceNode.prototype.start;
 AudioBufferSourceNode.prototype.start=function(...args){
   window.played++;
   for(const v of this.buffer.getChannelData(0))window.peak=Math.max(window.peak,Math.abs(v));
   return play.apply(this,args);
 };""")
 p.goto(Path('Beacon.html').resolve().as_uri())
 p.wait_for_function('!!cart && !delay')
 for width,height in [(360,780),(820,900),(1280,720)]:
  p.set_viewport_size(dict(width=width,height=height))
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  for label in ['123','ABC']:
   p.get_by_role('button',name=label,exact=True).click()
   print(width,label,p.evaluate('[...document.querySelectorAll(".keys button")].filter(b=>b.scrollWidth>b.clientWidth+1).map(b=>[b.textContent,b.clientWidth,b.scrollWidth])'))
  assert p.evaluate('[...document.querySelectorAll(".keys button")].every(b=>b.scrollWidth<=b.clientWidth+1)')
 p.mouse.move(0,0)
 p.screenshot(path='player-preview.png')
 p.keyboard.type("HI")
 p.keyboard.press("Enter")
 p.wait_for_function("!queue.length && !delay")
 p.wait_for_timeout(800)
 print(p.evaluate('({state:audioCtx.state,peak,played})'))
 assert p.evaluate('peak>0 && played>0')
 browser.close()

