import soundfile as sf,numpy as np,glob,re,sys,os
NM={'c':0,'db':1,'d':2,'eb':3,'e':4,'f':5,'gb':6,'g':7,'ab':8,'a':9,'bb':10,'b':11}
def f0(x,sr,lo=20,hi=1500):
    x=x[int(.15*sr):int(.75*sr)]; x=x-x.mean(); n=len(x); F=np.fft.rfft(x,2*n); r=np.fft.irfft(abs(F)**2)[:n]; r/=r[0]; r*=n/(n-np.arange(n))
    a,b=int(sr/hi),min(int(sr/lo),n-2); seg=r[a:b]; m=seg.max(); 
    for i in range(1,len(seg)-1):
        if seg[i]>.9*m and seg[i]>=seg[i-1] and seg[i]>=seg[i+1]: break
    i+=a; d=(r[i-1]-r[i+1])/(2*(r[i-1]-2*r[i]+r[i+1])); return sr/(i+d)
for pat in (sys.argv[1:] if __name__=='__main__' else []):
    for f in sorted(glob.glob(pat)):
        x,sr=sf.read(f); y=x if x.ndim==1 else x.mean(1); q=f0(y,sr); print(os.path.basename(f),x.shape,sr,'%.2f'%(69+12*np.log2(q/440)),'pk %.2f'%abs(y).max(),'len %.1f'%(len(y)/sr))
