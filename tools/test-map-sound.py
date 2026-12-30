import http.server,functools,threading
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
S=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/klivox')); threading.Thread(target=S.serve_forever,daemon=True).start()
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
  for lang,main,level in (('he','guitar','pro'),('en','bass','pro'),('ru','piano','beginner')):
    g=b.new_context(viewport={'width':390,'height':844},service_workers='block').new_page(); g.on('pageerror',lambda e:print('ERR',e)); E=g.evaluate
    g.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'%s',level:'%s',onboarded:true,toured:true,hinted:true,main:'%s'}));"%(lang,level,main)+"""
    window.NM=new WeakMap();window.LOG=[];const da=BaseAudioContext.prototype.decodeAudioData;
    const st=AudioBufferSourceNode.prototype.start;AudioBufferSourceNode.prototype.start=function(...a){LOG.push([this.buffer,this.playbackRate.value]);return st.apply(this,a)};
    window.which=()=>{const L=LOG;LOG=[];return L.map(([b,r])=>{const d=b.getChannelData(0),sr=b.sampleRate,o=Math.floor(sr*.25),n=Math.min(8192,d.length-o-2000);let best=0,at=0;for(let l=Math.floor(sr/1100);l<Math.floor(sr/38);l++){let c=0,e=0;for(let i=0;i<n-l;i+=2){c+=d[o+i]*d[o+i+l];e+=d[o+i]*d[o+i]+d[o+i+l]*d[o+i+l]}const v=2*c/(e||1);if(v>best+.02){best=v;at=l}}return Math.round((69+12*Math.log2(sr/at*r/440))*1)+'/'+b.numberOfChannels+'ch'+b.duration.toFixed(2)})}""")
    g.goto(f'http://127.0.0.1:{S.server_port}/#map'); g.wait_for_timeout(2500)
    insts=E("[...document.querySelectorAll('#inst-switch button')].map(b=>b.dataset.v)")
    for cat in('chord','scale','interval'):
      E("c=>document.querySelector(`#cats [data-v=${c}]`).click()",cat)
      for i in insts:
        E("i=>document.querySelector(`#inst-switch [data-v=${i}]`).click()",i)
        for snd in (['guitar','bass','piano'] if i=='all' else ['']):
          if snd: E("i=>document.querySelector(`#sound [data-v=${i}]`).click()",snd)
          E("which()"); E("document.getElementById('play-seq').click()"); g.wait_for_timeout(700); r=E("which()")
          E("document.getElementById('play-chord').hidden||document.getElementById('play-chord').click()"); g.wait_for_timeout(300); r2=E("which()")
          print(lang,cat,i,snd,'seq',r[:8],'together',r2[:4],'row',not E("document.getElementById('sound-row').hidden"),'shape btn',E("document.getElementById('shape-play').checkVisibility()"))
  b.close()
