from playwright.sync_api import sync_playwright
SEL={'drums':'.dk','beats':'.bt','bass':'#bass-host .bp','keys':'#keys-host .kp','gtr':'.gp'}
with sync_playwright() as p:
  b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
  for lang in ('he','en'):
    c=b.new_context(viewport={'width':440,'height':956},device_scale_factor=3,has_touch=True,is_mobile=True,service_workers='block')
    c.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'%s',level:'intermediate',onboarded:true,hinted:true}));Element.prototype.requestFullscreen=undefined;Element.prototype.webkitRequestFullscreen=undefined;window.Capacitor={isNativePlatform:()=>true,isPluginAvailable:()=>false,Plugins:{}}"%lang)
    pg=c.new_page(); pg.goto('http://localhost:8766/index.html'); pg.wait_for_timeout(1000)
    pg.evaluate("document.querySelector('#tools-tabs [data-v=inst]').click()"); pg.wait_for_timeout(500)
    for i,q in SEL.items():
      pg.set_viewport_size({'width':440,'height':956}); pg.wait_for_timeout(300)
      pg.evaluate("i=>document.querySelector('#inst-pick [data-v='+i+']').click()",i); pg.wait_for_timeout(1500)
      pg.screenshot(path=f'/tmp/shots/v-{lang}-{i}.png')
      pg.set_viewport_size({'width':956,'height':440}); pg.wait_for_timeout(900)
      pg.evaluate("document.activeElement&&document.activeElement.blur()")
      if i=='beats':
        print(pg.evaluate("[...document.querySelectorAll('.bt button')].map(b=>(b.getAttribute('aria-label')||b.textContent).trim().slice(0,22)).slice(0,30)"))
      pg.screenshot(path=f'/tmp/shots/l-{lang}-{i}.png')
    c.close()
  b.close()
