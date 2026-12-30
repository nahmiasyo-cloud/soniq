import sys,time,subprocess,glob; sys.path.insert(0,'/home/claude/night')
import wk
root=sys.argv[1]; port='8790'; srv=subprocess.Popen(['python3','-m','http.server',port,'-d',root],stdout=-3,stderr=-3); time.sleep(1)
PATCH={'full':'','noconv':"BaseAudioContext.prototype.createConvolver=function(){const g=this.createGain();g.gain.value=.1;let b;Object.defineProperty(g,'buffer',{set(x){},get(){return null}});return g}",
'nooversample':"const o=BaseAudioContext.prototype.createWaveShaper;BaseAudioContext.prototype.createWaveShaper=function(){const w=o.call(this);Object.defineProperty(w,'oversample',{set(){}});return w}",
'nobiq':"BaseAudioContext.prototype.createBiquadFilter=function(){const g=this.createGain();g.type='';g.frequency=g.Q=g.gain2=this.createGain().gain;return g}"}
def meas(P,sec):
  def th():
    o={}
    for t in glob.glob(f'/proc/{P}/task/*/stat'):
      s=open(t).read(); n=s[s.index('(')+1:s.rindex(')')]; f=s.rsplit(')',1)[1].split(); o[n]=o.get(n,0)+(int(f[11])+int(f[12]))/100
    return o
  a=th(); time.sleep(sec); b=th(); return {n:round((b[n]-a.get(n,0))/sec*100,1) for n in b if ('webaudio' in n or 'ground' in n or 'Reverb' in n or 'onvol' in n)}
for pt in sys.argv[2].split(','):
  d=wk.mk(390,844); P=[x.split()[1] for x in subprocess.run("ps aux|grep WebKitWebProcess|grep -v grep",shell=True,capture_output=True,text=True).stdout.split('\n') if x][-1]
  d.execute_script(PATCH[pt]); d.execute_script("location.hash='#jam'"); time.sleep(1)
  for sv in sys.argv[3].split(','):
    st,v=sv.split(':'); d.execute_script("[...document.querySelectorAll('.style-list button[data-id]')].find(x=>x.dataset.id===arguments[0]).click()",st); time.sleep(.4)
    d.execute_script("const b=[...document.querySelectorAll('#jam-variants button')].find(b=>b.dataset.v===arguments[0]);b&&b.click()",v); d.find_element('id','jam-play').click(); time.sleep(6)
    print(pt,sv,meas(P,10),flush=True); d.find_element('id','jam-play').click(); time.sleep(3)
  print(pt,'stopped',meas(P,8),flush=True); d.quit()
srv.kill()
