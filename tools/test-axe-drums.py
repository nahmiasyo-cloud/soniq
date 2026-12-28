import sys;sys.path.insert(0,'/tmp');import srv
from playwright.sync_api import sync_playwright
AX=[l for l in open('/tmp/g.py').read().split('\n') if l.startswith('AX=')][0]; exec(AX)
with sync_playwright() as p:
    b=p.chromium.launch()
    for lang in ('he','en'):
        g=b.new_context(viewport={'width':390,'height':844},service_workers='block',has_touch=True).new_page()
        g.add_init_script("localStorage.setItem('soniq-inst','drums');localStorage.setItem('mapat-settings',JSON.stringify({lang:'%s',level:'pro',main:'guitar',onboarded:true,hinted:true}))"%lang)
        g.goto('http://localhost:8811/index.html#tools'); g.wait_for_timeout(900); g.evaluate("document.querySelector('#tools-tabs [data-v=inst]').click()"); g.wait_for_timeout(300); g.evaluate("document.querySelector('#inst-pick [data-v=drums]').click()"); g.wait_for_timeout(1500); g.add_script_tag(path='/tmp/package/axe.min.js'); print(lang,'axe',g.evaluate(AX))
    b.close()
