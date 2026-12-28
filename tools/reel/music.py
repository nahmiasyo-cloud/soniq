exec(open('/tmp/ab.py').read().split("os.makedirs('/tmp/out'")[0])
import json
from scipy.signal import butter,sosfilt,fftconvolve
sc=json.load(open('score.json')); b=60/sc['bpm']; LEN=35*b; N=int((LEN+.0)*SR)
def bus(): return np.zeros((N+SR*4,2),np.float32)
def mix(o,x,t,g=1,pan=0):
    s=int(t*SR); e=min(len(o),s+len(x)); y=x[:e-s]*g; o[s:e]+=y*np.array([1-max(0,pan),1+min(0,pan)],np.float32)
def filt(x,f,k,o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0).astype(np.float32)
one=lambda f,n:(lambda x:x/np.abs(x).max())(trim(rd(None,base64.b64decode(js(f)[n]))))
K={k:one('drum-pad-mp3.js','dk-'+v) for k,v in dict(kick='kick',snare='snare',hhc='hh-closed',hho='hh-open',crash='crash',ride='ride',tomh='tom-hi',tomm='tom-mid',toml='tom-floor').items()}
G=dict(kick=.95,snare=.72,hhc=.34,hho=.36,crash=.5,ride=.4,tomh=.8,tomm=.8,toml=.9); P=dict(hhc=-.35,hho=-.35,crash=-.25,ride=.35,tomh=-.12,tomm=.05,toml=.3,snare=-.05)
dr=bus(); 
for q,n,v in sc['D']: mix(dr,K[n],q*b,G[n]*v,P.get(n,0))
hk=js('beats-hiphop-mp3.js'); pick=lambda *c:[k for k in hk if any(re.search(x,k) for x in c)][0]
names=dict(kick=pick(r'808',r'kick'),snare=pick('clap','snare'),hh=pick('hh.?c','hat.?c','closed','hh','hat')); print(names)
for q,n,v in sc['H']: mix(dr,one('beats-hiphop-mp3.js',names[n]),q*b,{'kick':.95,'snare':.75,'hh':.4}[n]*v,{'hh':.25}.get(n,0))
mix(dr,one('beats-hiphop-mp3.js',pick('^.*kick')),16*b,.7)
# harmony: E dorian, | Em9 | A13 |
Em,A13=[55,59,62,66],[55,59,61,66]
ch=[(0,Em),(8,Em),(10,A13),(12,Em),(16,Em),(20,Em),(22,A13),(24,Em),(26,A13),(28,Em),(30,A13),(32,Em)]
ev=[]
for q,c in ch:
    if q==0: pat=[(0,3.6,.5)]
    elif q==16: pat=[(0,3.8,.45)]
    elif q==32: pat=[(0,4,.7)]
    elif q==12: pat=[(0,.4,.7),(2.5,.4,.6)]
    else: pat=[(0,.7,.7),(.75,.25,.45),(1.5,.4,.6)]
    for o,d,v in pat: ev+=[((q+o)*b+i*.008,m,d*b,v) for i,m in enumerate(c)]
need=[e[1] for e in ev]; ep=play(oldset('rhodes-mp3.js',need),ev,LEN+3)
org=[]
for q in (20,21,22,23,24,25,26,27,28,29,30,31): 
    c=Em if (q%4)<2 else A13
    org+=[((q+.5)*b,m+12,.3*b,.5) for m in c[1:]]
og=play(oldset('organ_farfisa-mp3.js',[e[1] for e in org]),org,LEN+3)
bl=[]
def riff(q0):
    for o,m,d,v in ((0,28,.7,.95),(1.5,28,.3,.7),(1.75,31,.22,.7),(2,33,.6,.9),(2.75,35,.2,.65),(3,38,.35,.75),(3.5,35,.35,.7)): bl.append(((q0+o)*b,m,d*b,v))
for q in (8,20,24,28): riff(q)
bl+=[(12*b,28,.8*b,.95),(13.5*b,28,.3*b,.8),(14*b,33,.8*b,.9),(32*b,28,2.6*b,.95),(0,28,1.6*b,.6),(2*b,33,1.4*b,.5)]
bs=play(oldset('electric_bass_finger-mp3.js',[e[1] for e in bl]),bl,LEN+3)
hn=[(23.5*b,m,.42*b,.8) for m in (59,62,66,71)]+[(24*b,m,1.3*b,.95) for m in (59,62,67,71)]+[(31.5*b,m,.4*b,.7) for m in (59,62,66,71)]+[(32*b,m,2.2*b,.85) for m in (59,64,67,71)]
br=play(oldset('brass_vsco-mp3.js',[e[1] for e in hn]),hn,LEN+3)
# the string being tuned: same pitch curve as the needle on screen
g=oldset('electric_guitar_clean-mp3.js',[40]); k0=list(g)[0]; x=g[k0]; st=np.zeros((int(3.6*b*SR),2),np.float32); pos=0.; base=2**((40-k0)/12)
n=len(st); t=np.arange(n)/SR/b+4; u=np.clip((t-4.4)/2.5,0,1); f=82.41-(82.41-78.6)*(1-u)**2.2; r=base*f/82.41; p=np.cumsum(r); L_=len(x)-2
# keep the note ringing: plucks on 4, 5 and 6
for pl in (4,5,6,7):
    i0=int((pl-4)*b*SR)
    if i0>=n: break
    q=p[i0:]-p[i0]; q=q[q<L_]; q=q[:int(1.02*b*SR)]; i=q.astype(int); fr=(q-i)[:,None]; y=x[i]*(1-fr)+x[i+1]*fr; y=y.copy(); w=min(600,len(y)); y[-w:]*=np.linspace(1,0,w)[:,None]; st[i0:i0+len(y)]+=y[:len(st)-i0]
gt=bus(); mix(gt,st/np.abs(st).max(),4*b,.75)
vb=[(6.9*b,76,1.2,.8),(7.0*b,83,1.3,.6),(8*b,88,.9,.25)]; dg=play(oldset('vibraphone-mp3.js',[e[1] for e in vb]),vb,LEN+3)
# whooshes into every spin
fx=bus(); rng=np.random.default_rng(3)
for q in (8,12,16,20,24):
    n=int(1.1*b*SR); w=rng.standard_normal((n,2)).astype(np.float32); e=np.sin(np.linspace(0,np.pi,n))[:,None]**2; y=np.zeros_like(w); m=8
    for i in range(m):
        a,c=i*n//m,(i+1)*n//m; fc=500*2**(3.2*np.sin(np.pi*(i+.5)/m)); y[a:c]=filt(w,[fc,fc*1.9],'band',1)[a:c]
    mix(fx,(y*e).astype(np.float32),(q-.6)*b,.32)
def R(x): return np.pad(x,((0,max(0,N+4*SR-len(x))),(0,0)))[:N+4*SR]
def nrm(x,g): return x/ (np.sqrt((x[np.abs(x).max(1)>1e-3]**2).mean())+1e-9)*g
M=nrm(R(dr),.135)+nrm(filt(R(bs),38,'high'),.105)+nrm(filt(R(ep),160,'high'),.052)+nrm(filt(R(og),300,'high'),.030)+nrm(R(br),.055)+nrm(gt,.066)+nrm(R(dg),.05)+fx*.5
ir=rng.standard_normal((int(.9*SR),2)).astype(np.float32)*np.exp(-np.linspace(0,7,int(.9*SR)))[:,None]; ir=filt(ir,[300,5000],'band'); ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(M[:,c],ir[:,c])[:len(M)] for c in(0,1)],1); M=M+.13*filt(wet,250,'high')
M=M[:N]; f=int(1.0*b*SR); M[-f:]*=np.linspace(1,0,f)[:,None]**1.4; M=np.tanh(M*1.5)/1.5
import soundfile as sf; sf.write('music.wav',M/np.abs(M).max()*.9,SR); print(N/SR)
