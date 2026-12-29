from playwright.sync_api import sync_playwright
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
  for lang in ('he','en'):
    g=b.new_context(viewport={'width':768,'height':1024},service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',e))
    g.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'%s',level:'pro',onboarded:true,toured:true,hinted:true,main:'guitar'}))"%lang)
    g.goto('http://localhost:8790/#practice'); g.wait_for_timeout(1000)
    r=g.evaluate("""async()=>{const W=ms=>new Promise(r=>setTimeout(r,ms)),vis=e=>e.checkVisibility();const out=[];const n=document.querySelectorAll('.path-unit').length;
     for(let i=0;i<n;i++){const u=document.querySelectorAll('.path-unit')[i];u.closest('details').open=true;const name=u.querySelector('strong').textContent;u.click();await W(250);
      const pane=document.getElementById('p-back');const ok=vis(pane);let ans=0;
      for(let q=0;q<3;q++){const a=[...document.querySelectorAll('#view-practice button')].filter(b=>vis(b)&&!b.disabled&&!b.id&&!b.closest('.seg')&&!b.closest('header'));if(a.length){a[(i*7+q*3)%a.length].click();ans++;await W(150);} }
      if(!ok||!ans)out.push([i+1,name,ok,ans]);pane.click();await W(80);}
     return [n,'problems',out]}"""); print(lang,r)
  b.close()
