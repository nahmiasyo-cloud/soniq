from playwright.sync_api import sync_playwright
SET="localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'intermediate',onboarded:true,hinted:true}));Element.prototype.requestFullscreen=undefined;Element.prototype.webkitRequestFullscreen=undefined;window.Capacitor={isNativePlatform:()=>true,isPluginAvailable:()=>false,Plugins:{}}"
with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(viewport={'width':956,'height':440},device_scale_factor=2.5,has_touch=True,is_mobile=True,service_workers='block'); c.add_init_script(SET); pg=c.new_page()
  pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(1200); pg.set_viewport_size({'width':440,'height':956}); pg.evaluate("document.querySelector('#tools-tabs [data-v=inst]').click()"); pg.wait_for_timeout(500)
  pg.evaluate("document.querySelector('#inst-pick [data-v=beats]').click()"); pg.wait_for_timeout(1500); pg.set_viewport_size({'width':956,'height':440}); pg.wait_for_timeout(800)
  pg.evaluate("[...document.querySelectorAll('.bt button')].find(x=>/אלקטרוני/.test(x.textContent)).click()"); pg.wait_for_timeout(1200); pg.evaluate("document.activeElement&&document.activeElement.blur()")
  pg.screenshot(path='/tmp/film/tex/electro.jpg',type='jpeg',quality=94); b.close()
