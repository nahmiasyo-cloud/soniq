import sys;sys.path.insert(0,'/tmp');import srv
from playwright.sync_api import sync_playwright
from PIL import Image
AX="async()=>{const r=await axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa','best-practice']});return r.violations.map(v=>v.id+' '+v.nodes.length+' '+v.nodes[0].html.slice(0,110))}"
ims=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for l,w,h,lv,st,n in (('en',320,570,'pro','dancehall','true'),('he',320,570,'beginner','blues','false'),('he',390,844,'pro','funk','false'),('de',320,640,'pro','country','false'),('ru',360,740,'pro','maqsum','true'),('he',390,844,'pro','anadolu','true')):
        g=b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True,service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',l,e))
        g.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'%s',level:'%s',main:'guitar',onboarded:true,hinted:true,night:%s}))"%(l,lv,n))
        g.goto('http://localhost:8811/index.html#jam'); g.wait_for_timeout(1200); g.add_script_tag(path='/tmp/package/axe.min.js')
        g.evaluate("id=>[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===id).click()",st); g.wait_for_timeout(300); g.evaluate("scrollTo(0,0)")
        r=g.evaluate("""()=>{const q=s=>[...document.querySelectorAll(s)].filter(e=>e.checkVisibility()),bar=document.querySelector('.bar').getBoundingClientRect().top,gr=document.getElementById('jam-variants').getBoundingClientRect(),P=document.getElementById('jam-play').getBoundingClientRect();
        const ov=q('.bar .tempo button').filter(e=>{const r=e.getBoundingClientRect();return r.right>P.left&&r.left<P.right}).length;
        return {grooves:q('#jam-variants button').length,grooveBottom:Math.round(gr.bottom),barTop:Math.round(bar),overlap:ov,wide:document.documentElement.scrollWidth-innerWidth,small:q('#view-jam button,#view-jam summary,.bar button').filter(e=>e.getBoundingClientRect().height<44).map(e=>e.id||e.textContent.trim().slice(0,15)).slice(0,6)}}""")
        print(l,w,st,r,g.evaluate(AX)); f=f'/tmp/g{len(ims)}.png'; g.screenshot(path=f); ims.append((f,w,h))
        if len(ims)==1:
            g.evaluate("document.querySelectorAll('#jam-variants button')[1].focus()"); g.keyboard.press('Enter'); print('  by keyboard:',g.evaluate("[...document.querySelectorAll('#jam-variants button')].map(b=>b.textContent+'='+b.getAttribute('aria-pressed')).join(', ')+' | focus stays: '+(document.activeElement.closest('#jam-variants')?1:0)"))
    g=b.new_context(viewport={'width':390,'height':1500},service_workers='block').new_page(); g.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true}))"); g.goto('http://localhost:8811/index.html#jam'); g.wait_for_timeout(1000); g.evaluate("[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id==='maqsum').click()"); g.wait_for_timeout(300); g.screenshot(path='/tmp/g9.png')
    b.close()
o=Image.new('RGB',(2700,1510),'#777'); x=0
for i,(f,w,h) in enumerate(ims): o.paste(Image.open(f),(x,0)); x+=w+12
o.paste(Image.open('/tmp/g9.png'),(x,0)); o.save('/tmp/g.png')
