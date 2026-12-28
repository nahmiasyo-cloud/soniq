# v103: toms and bass drum of the Rock and Studio kits brought up to the level of the rest, the way they are heard on a phone:
# overtones of the drum itself (250 Hz to 3 kHz) are added until each drum reaches its target there; the Jazz kit stays as it is
import re,base64,subprocess,sys
from padlev import *
from build import lp,hp,eq
P='/home/claude/kliv/sounds/'
def body(x,ph_t,k_t,tau=.11,ck=0):
    x=x/abs(x).max(); n=len(x); t=np.arange(n)/SR; e=np.exp(-t/tau)
    w=lp(x,900); h=.7*np.tanh(5*w)+.45*(np.tanh(3.2*w+.5)-np.tanh(.5)); h=lp(hp(h,240),2600)*e
    x=eq(x,('pk',3200,3.5,.8))
    P_=lambda v:lev(sosfilt(ph2,sosfilt(ph,v))); best=None
    for a in np.linspace(0,1.25,51):                               # overtones first, then one gain for the whole drum
        y=x+a*h; g=10**((k_t-lev(K(y)))/20)
        if best is None or abs(P_(y*g)-ph_t)<abs(best[0]-ph_t): best=(P_(y*g),a,g)
    y=(x+best[1]*h)*best[2]; pk=abs(y).max()
    if pk>.95: y=np.where(abs(y)>.6,np.sign(y)*(.6+.35*np.tanh((abs(y)-.6)/.35)),y)       # a rounded peak instead of a clipped one
    print('   overtones %.2f'%best[1],'K %.1f ph %.1f pk %.2f'%(lev(K(y)),P_(y),abs(y).max())); return y
T={'tom-hi':(-22.8,-13.8),'tom-mid':(-22.8,-13.4),'tom-floor':(-24,-13.6),'kick':(-27,-14.8)}
SOFT=(-9,-7.2) # the light stroke, below the loud one
def fix(d,speed):
    o={}
    for n,(p,k) in T.items():
        for s in ('','-soft'):
            x=d['dk-'+n+s]; q=speed.get(n,1)
            if q!=1: m=int(len(x)/q); x=np.interp(np.arange(m)*q,np.arange(len(x)),x)
            i=int(np.argmax(abs(x)>abs(x).max()*.03)); x=x[max(0,i-40):]; f=min(3000,len(x)//5); x=x.copy(); x[-f:]*=np.linspace(1,0,f)
            F=abs(np.fft.rfft(x,65536)); print(n+s,'peak freq %.0f'%(F.argmax()*SR/65536)); o['dk-'+n+s]=body(x,p+(SOFT[0] if s else 0),k+(SOFT[1] if s else 0))
    return o
def patch(f,new):
    t=open(P+f).read()
    for k,x in new.items():
        import soundfile as sf
        sf.write('/tmp/src/w/a.wav',x,SR); subprocess.run('ffmpeg -y -v error -i /tmp/src/w/a.wav -ac 1 -b:a 112k -write_xing 1 /tmp/src/w/a.mp3',shell=True,check=True)
        b=base64.b64encode(open('/tmp/src/w/a.mp3','rb').read()).decode(); t,c=re.subn(r'("%s": *")data:audio/\w+;base64,[^"]+"'%re.escape(k),lambda m:m[1]+'data:audio/mp3;base64,'+b+'"',t); assert c==1,(k,c)
    open(P+f,'w').write(t); print(f,len(t)//1024,'KB')
if __name__=='__main__':
    subprocess.run('git -C /home/claude/kliv checkout sounds/drum-pad-mp3.js sounds/pad_studio-mp3.js',shell=True)
    print('ROCK'); patch('drum-pad-mp3.js',fix(dec('drum-pad-mp3.js'),{'tom-mid':1.2,'tom-floor':1.2}))
    print('STUDIO'); patch('pad_studio-mp3.js',fix(dec('pad_studio-mp3.js'),{'tom-mid':1.26,'tom-floor':1.12}))
    for n,r in table().items():
        if 'tom' in n or 'kick' in n or 'snare' in n: print('%-20s'%n,'  '.join('%s K %5.1f ph %5.1f pk %.2f'%(k,*r[k]) for k in ('rock','studio','jazz') if k in r))
