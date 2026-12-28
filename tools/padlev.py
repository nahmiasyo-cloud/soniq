# loudness of every pad of the three playable kits, as heard on headphones (K-weighted) and on a phone speaker (nothing under ~250 Hz)
import numpy as np,re,base64,subprocess,sys
from scipy.signal import butter,sosfilt,bilinear,lfilter
from dr import dec
SR=44100
hs=butter(2,1500,'hp',fs=SR,output='sos'); lo=butter(2,38,'hp',fs=SR,output='sos'); ph=butter(3,260,'hp',fs=SR,output='sos'); ph2=butter(1,500,'hp',fs=SR,output='sos')
def K(x): return sosfilt(lo,x+.58*sosfilt(hs,x))
def lev(x,L=.2):
    n=int(L*SR); x=np.r_[x,np.zeros(n)]; e=np.convolve(x**2,np.ones(n)/n,'valid')[::64].max(); return 10*np.log10(e+1e-9)
def table():
    o={}
    for k,f in (('rock','drum-pad-mp3.js'),('studio','pad_studio-mp3.js'),('jazz','pad_jazz-mp3.js')):
        d=dec(f)
        for n,x in d.items(): o.setdefault(n,{})[k]=(lev(K(x)),lev(sosfilt(ph2,sosfilt(ph,x))),abs(x).max())
    return o
if __name__=='__main__':
    for n,r in table().items(): print('%-20s'%n,'  '.join('%s K %5.1f ph %5.1f pk %.2f'%(k,*r[k]) if k in r else k+' -' for k in ('rock','studio','jazz')))
