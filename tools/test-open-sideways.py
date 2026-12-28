import sys; src=open('/tmp/dk3.py').read(); src=src[:src.index("with sync_playwright")]; exec(src)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    for n,w,h,mob in (('phone',390,758,True),('tablet',820,1180,True),('desktop',1280,850,False)):
        for i in ('drums','beats','bass','keys','gtr'):
            c=b.new_context(viewport={'width':w,'height':h},screen={'width':w,'height':h},service_workers='block',has_touch=mob,is_mobile=mob); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e))
            g.add_init_script(NOFS+"localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',main:'guitar',onboarded:true,hinted:true}));localStorage.setItem('soniq-inst','%s')"%('beats' if i!='beats' else 'keys'))
            g.goto(f'http://127.0.0.1:{S.server_port}/{path}#tools'); g.wait_for_timeout(600); g.evaluate("document.querySelector('#tools-tabs [data-v=inst]').click()"); g.wait_for_timeout(400)
            (g.tap if mob else g.click)(f'#inst-pick [data-v={i}]'); g.wait_for_timeout(900)
            f=g.evaluate("!!document.querySelector('.is-full')"); print(n,i,'opens sideways' if f else 'stays'); 
            if n=='phone': g.screenshot(path=f'/tmp/w-{i}.png')
            if f:
                g.evaluate("[...document.querySelectorAll('.dk-full,.bt-full')].find(x=>x.getAttribute('aria-pressed')==='true').click()"); g.wait_for_timeout(200); assert not g.evaluate("!!document.querySelector('.is-full')")
            g.close()
    b.close()
