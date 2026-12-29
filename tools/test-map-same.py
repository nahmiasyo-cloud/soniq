import asyncio,hashlib
from playwright.async_api import async_playwright
J="""async()=>{const q=s=>[...document.querySelectorAll(s)],R={},click=s=>{const e=typeof s==='string'?document.querySelector(s):s;e&&e.click()};
const snap=()=>['guitar','bass','piano'].filter(k=>!document.getElementById('inst-'+k).hidden).map(k=>q('#host-'+k+' button').map(b=>b.className.replace(/\\s+/g,' ').trim()+'|'+b.getAttribute('aria-label')+'|'+(b.firstElementChild?b.firstElementChild.className+b.textContent:'')).join('\\n')).join('##')+document.getElementById('shape-label').textContent;
const roots=q('#roots button');
for(const inst of ['all','bass','piano','guitar']){click('#inst-switch [data-v='+inst+']');
for(const cat of ['interval','chord','scale']){click('#cats [data-v='+cat+']');
 for(const fam of cat==='chord'?['full','sets','all']:cat==='scale'?['pos','all']:['']){if(fam)click('#view-seg [data-v='+fam+']');
  for(const lab of ['names','degrees']){click('#labels [data-v='+lab+']');
  for(const id of q('#item-lib .lib-grid button').map(b=>b.dataset.id)){click('#item-lib [data-id="'+id+'"]');for(const r of inst==='all'?[0,1,6]:[4]){click(roots[r]);R[[inst,cat,fam,lab,id,r]]=snap();}
   if(cat==='chord'&&fam==='full'&&id==='maj'){click('.arp-toggle');click('#shape-next');R['arp'+inst+lab]=snap();click('.arp-toggle');}}}}}
 await new Promise(r=>setTimeout(r));}return R}"""
D="""async()=>{location.hash='#jam';await new Promise(r=>setTimeout(r,600));[...document.querySelectorAll('.style-list button[data-id]')].find(b=>b.dataset.id==='drone').click();
let n=0;const o=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){n++;return o.apply(this,a)};
document.getElementById('jam-play').click();await new Promise(r=>setTimeout(r,4000));const before=n;const t=performance.now();while(performance.now()-t<25000);n=0;await new Promise(r=>setTimeout(r,400));return [before,'after 25s sleep, notes at once:',n]}"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required']); out=[]
    for port in (8791,8790):
      for lefty,names in ((False,'letters'),(True,'solfege')):
        c=await b.new_context(viewport={'width':768,'height':1024},service_workers='block')
        await c.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'he',level:'pro',onboarded:true,toured:true,hinted:true,main:'guitar',lefty:%s,names:'%s'}))"%(str(lefty).lower(),names))
        pg=await c.new_page(); pg.on('pageerror',lambda e:print('ERR',e)); await pg.goto(f'http://localhost:{port}/#map'); await pg.wait_for_timeout(1500)
        r=await pg.evaluate(J); out.append(r)
        if not lefty: print(port,'drone',await pg.evaluate(D))
        await c.close()
    for a,b2 in ((out[0],out[2]),(out[1],out[3])):
      df=[k for k in a if a[k]!=b2.get(k)]; print(len(a),'states; different:',len(df),df[:5])
    await b.close()
asyncio.run(main())
