# Yonatan's own iPhone snare strokes (greek loop), rebuilt: bass drum and room out, EQ, compression, and DRSKit's snare as a quiet trigger under them
import sys; sys.path.insert(0,'/home/claude/w')
import numpy as np,scipy.signal as S,soundfile as sf,subprocess,base64,json,os,re
from an import dec
from mk import hp,lp,bq,onset,rms,SR
B='/home/claude/old/sounds/klivox-loops-mp3.js'
src=lambda i:dec(f'yl/yl-greek-{i}.mp3')
def onhi(x):
    y=abs(hp(x,1800,4)); y=np.convolve(y,np.ones(20)/20,'same'); return max(0,int(np.argmax(y>y.max()*.18))-24)
def comp(x,thr,ratio,at,rl,makeup):
    e=0; g=np.empty(len(x)); a=np.exp(-1/(at*SR)); r=np.exp(-1/(rl*SR)); ax=abs(x)
    for i,v in enumerate(ax): e=a*e+(1-a)*v if v>e else r*e+(1-r)*v; g[i]=1 if e<thr else (thr/e)**(1-1/ratio)
    return x*g*makeup
def chain(x,L=.26,soft=False):
    x=x[:-int(.023*SR)] if len(x)>.09*SR else x; x=x[onhi(x):]; x=x/abs(x).max()
    x=hp(x,150,4); x=bq(x,'pk',210,4,1.1); x=bq(x,'pk',480,-5,1.2); x=bq(x,'pk',1100,-2.5,1); x=bq(x,'pk',3300,5,.8); x=bq(x,'hs',6500,6 if not soft else 1,.7)
    x=x/abs(x).max(); x=comp(x,.22,3.5,.006,.07,1.6); x=np.tanh(x*1.2)/1.2
    f=int(min(len(x)*.6,.05*SR)); x[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2; n=int(L*SR); y=np.zeros(n); y[:min(n,len(x))]=x[:n]; return y
def trig(k,L=.30): x,_=sf.read(f'rl/{k}.wav'); x=x[64:]; x=x[onset(x):] if 0 else x[max(0,onset(x)-24):]; y=np.zeros(int(L*SR)); y[:min(len(x),len(y))]=x[:len(y)]; return y
def mix(a,t,db):
    n=max(len(a),len(t)); a=np.pad(a,(0,n-len(a))); t=np.pad(t,(0,n-len(t))); a=a/rms(a); t=t/rms(t); 
    # same polarity in the first 4 ms, or the two would hollow each other out
    if (a[:200]*t[:200]).sum()<0: t=-t
    return a+t*10**(db/20)
acc=[3,11,18,20,25]; out={}
for j,i in enumerate(acc): out[f'y-snare3~{j+1}']=mix(chain(src(i)),trig(f'r-snare{5 if j%2 else 6}~{j%4+1}'),-9)
for j,i in enumerate([25,3,18,11]): out[f'y-snare2~{j+1}']=mix(chain(src(i),.2,True),trig(f'r-snare4~{j+1}'),-6)
for j,i in enumerate([3,25,11,18]): out[f'y-snare1~{j+1}']=mix(lp(chain(src(i),.11,True),5200),trig(f'r-snare{2 if j%2 else 1}~{j+1}',.2),0)
ref=dec('dr/drums_drs__d-snare~1.mp3'); T=rms(ref[onset(ref):]); E={}; os.makedirs('ysn',exist_ok=True)
for k,x in out.items():
    x=x*T/rms(x); p=np.percentile(abs(x),99.9); x=np.tanh(x/.8)*.8; r=int(.0004*SR); x[:r]*=np.linspace(0,1,r); sf.write(f'ysn/{k}.wav',np.r_[np.zeros(64),x].astype(np.float32),SR,subtype='FLOAT')
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'ysn/{k}.wav','-c:a','libmp3lame','-b:a','96k','-ac','1',f'ysn/{k}.mp3'],check=True); E[k]='data:audio/mp3;base64,'+base64.b64encode(open(f'ysn/{k}.mp3','rb').read()).decode()
    F=abs(np.fft.rfft(x))**2; fr=np.fft.rfftfreq(len(x),1/SR); b=lambda a,z:round(10*np.log10(F[(fr>=a)&(fr<z)].sum()/F.sum()),0); print(k,'pk',round(float(abs(x).max()),2),'60-130',b(60,130),'150-400',b(150,400),'1-4k',b(1000,4000),'4k+',b(4000,16000))
json.dump(E,open('ysn.json','w'))
