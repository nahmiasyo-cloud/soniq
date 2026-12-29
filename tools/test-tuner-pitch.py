import numpy as np,wave
from playwright.sync_api import sync_playwright
SR=48000
def wav(f):
  t=np.arange(SR*3)/SR; x=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9))*np.exp(-t*0.8)*.2; w=wave.open('t.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*20000).astype('<i2').tobytes()); w.close()
with sync_playwright() as p:
  for n,f,w,h in (('E2',82.41,390,844),('A2 +20c',110*2**(20/1200),768,1024),('D3',146.83,768,1024),('E4 -15c',329.63*2**(-15/1200),390,844)):
    wav(f); b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox','--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--use-file-for-fake-audio-capture=/home/claude/night/t.wav','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':w,'height':h},service_workers='block',permissions=['microphone']); g=c.new_page(); g.on('pageerror',lambda e:print('ERR',e))
    g.add_init_script("localStorage.setItem('mapat-settings',JSON.stringify({lang:'en',level:'pro',onboarded:true,toured:true,hinted:true,main:'guitar'}))")
    g.goto('http://localhost:8790/#tools'); g.wait_for_timeout(1000)
    if g.evaluate("(()=>{const x=[...document.querySelectorAll('.tuner-listen button')].find(b=>b.offsetParent);const on=x.getAttribute('aria-pressed')==='true';if(!on)x.click();return on})()"): pass
    g.wait_for_timeout(2600); T=' '.join(g.evaluate("document.querySelector('#view-tools').innerText").split()) ; import re as R; print(n,'|',R.findall(r'[A-G][♯♭#]?\d · \S+ · \S+',T), 'In tune' in T); g.screenshot(path=f'tun{w}.png'); b.close()
