import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
from kits import *
from dr import dec
S=butter(4,220,'hp',fs=SR,output='sos')
def lev(x): 
    x=np.r_[np.zeros(200),x]; f=lambda y:20*np.log10(max(np.sqrt((y[:int(.09*SR)]**2).mean()),1e-6)); p=sosfilt(S,x); return 'full %.1f phone %.1f phone-peak %.2f'%(f(x),f(p),abs(p).max())
y=dec('klivox-kit-mp3.js'); t=dec('drum_takes-mp3.js')
for n in ('yk-kick','yk-snare'): print('old',n,lev(y[n]))
for n in ('kick~1','kick~2','jkick~1','kit-snare~1'): 
    if n in t: print('new',n,lev(t[n]))
for s in ('soul-all','blues-all','rock-drums'):
    for v in ('v95','v96'):
        x,sr=sf.read(f'/tmp/r-{v}-{s}.wav'); x=x if x.ndim==1 else x.mean(1); p=sosfilt(S,x); print(v,s,'full %.1f phone %.1f'%tuple(20*np.log10(np.sqrt((q**2).mean())) for q in (x,p)))
