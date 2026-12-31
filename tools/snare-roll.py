import sys; sys.path.insert(0,'/home/claude/w')
import numpy as np,scipy.signal as S,soundfile as sf,subprocess,base64,json,re,os
D='/tmp/src/DrumGizmo.DRSKit/DrumGizmo/DRSKit/Samples/Snare/'; SR=44100
def rd(i,m): x,sr=sf.read(f'{D}{i}-Snare-{m}.flac'); x=(x if x.ndim==1 else x.mean(1)); assert sr==SR,sr; return x[:int(1.5*SR)]
hp=lambda x,f,n=2:S.sosfilt(S.butter(n,f,'high',fs=SR,output='sos'),x); lp=lambda x,f:S.sosfilt(S.butter(2,f,'low',fs=SR,output='sos'),x)
def bq(x,k,f,g,q=.8):
    A=10**(g/40); w=2*np.pi*f/SR; c,s=np.cos(w),np.sin(w); a=s/2/q
    if k=='pk': b=[1+a*A,-2*c,1-a*A]; d=[1+a/A,-2*c,1-a/A]
    else: r=2*np.sqrt(A)*a; b=[A*((A+1)+(A-1)*c+r),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-r)]; d=[(A+1)-(A-1)*c+r,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-r]
    return S.lfilter(np.array(b)/d[0],np.array(d)/d[0],x)
def onset(x): e=abs(x); return int(np.argmax(e>e.max()*.08))
rms=lambda x,L=.09:np.sqrt((x[:int(L*SR)]**2).mean())
H=[]
for i in range(1,50):
    a={m:rd(i,m) for m in ('Snare_top','Snare_bottom','OHL','OHR')}; k=min(map(len,a.values()))
    # the chosen snare (same microphones), its own wires opened up a little, a tight studio ring
    x=a['Snare_top'][:k]+.4*a['Snare_bottom'][:k]+.55*(a['OHL'][:k]+a['OHR'][:k])+.8*hp(a['Snare_bottom'][:k],1500)
    st=max(0,onset(x)-30); H.append((rms(x[st:]),i,x[st:]))
H.sort(key=lambda h:h[0]); print([(i,round(20*np.log10(r/H[-1][0]),1)) for r,i,_ in H])
def finish(x,L,up=1.0):
    n=int(len(x)/2**(up/12)); x=S.resample(x,n); x=hp(x,105); x=bq(x,'pk',420,-2.5,1); x=bq(x,'pk',2400,2.5,.8); x=bq(x,'pk',5000,2,.7); x=lp(x,14000)
    x=x[:int(L*SR)].copy(); f=int(len(x)*.75); x[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**1.6; return x
def soft(x):
    # the stick's own spike (a single millisecond) comes down to the level of the drum behind it, so it cracks and does not tick
    e=np.maximum.accumulate(abs(x)); T=np.percentile(abs(x[int(.0025*SR):int(.02*SR)]),97)*1.0; y=np.where(abs(x)>T,np.sign(x)*(T+ (abs(x)-T)*.0+ .25*T*np.tanh((abs(x)-T)/(.6*T))),x); return y if abs(y).max()<.95 else np.tanh(y/.95)*.95
db=lambda h:20*np.log10(h[0]/H[-1][0]); out={}; used=set()
LV=[(-27,.2),(-21,.24),(-15,.28),(-9.5,.33),(-5,.38),(-1,.44)]
for n,(t,L) in enumerate(LV):
    c=sorted([h for h in H if h[1] not in used],key=lambda h:abs(db(h)-t))[:4]; print('layer',n+1,t,[(h[1],round(db(h),1)) for h in c]); 
    for j,h in enumerate(c): used.add(h[1]); out[f'r-snare{n+1}~{j+1}']=finish(h[2],L)
if __name__=='__main__':
    from an import dec
    ref=dec('dr/drums_drs__d-snare~1.mp3'); T=rms(ref[onset(ref):])
    os.makedirs('rl',exist_ok=True); E={}
    for k,x in out.items():
        x=x*T/rms(x); p=abs(x).max(); x=soft(x)
        sf.write(f'rl/{k}.wav',np.r_[np.zeros(64),x].astype(np.float32),SR,subtype='FLOAT'); subprocess.run(['ffmpeg','-v','error','-y','-i',f'rl/{k}.wav','-c:a','libmp3lame','-b:a','96k','-ac','1',f'rl/{k}.mp3'],check=True)
        E[k]='data:audio/mp3;base64,'+base64.b64encode(open(f'rl/{k}.mp3','rb').read()).decode()
    t='/* Snare in six strengths for the rolling Greek and funk grooves: DRSKit by DrumGizmo (drumgizmo.org), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ ; mixed to mono, equalized, tuned, trimmed and levelled for Klivox */\nwindow.SONIQ_ROLL = '+json.dumps(E)+';\n'
    open('/home/claude/soniq/sounds/snare_roll-mp3.js','w').write(t); print(len(E),len(t)//1024,'KB')
