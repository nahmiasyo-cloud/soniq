# the jam kit chosen by Yonatan (28 Dec 2026): DRSKit by DrumGizmo, CC BY 4.0. Same processing as the demo he picked, soft and hard layers, four takes each
from kits import *
from build import write
from dr import dec,show
R='DrumGizmo.DRSKit'
def art(a,ids,mics,L,fade=.25,h=0,start=.06):
    o=[]
    for i in ids:
        m=None
        for mic,g in mics:
            x,sr=sf.read(f'/tmp/src/{R}/{DB}/{a}/{i}-{a}-{mic}.flac'); x=(x if x.ndim==1 else x.mean(1))[:int(3*SR)]*g; m=x if m is None else m[:min(len(m),len(x))]+x[:min(len(m),len(x))]
        x=m[max(0,onset(m)-40):]
        if h: x=hp(x,h)
        x=x[:int(L*SR)].copy(); f=int(len(x)*fade); x[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2; o.append(x)
    return o
def kick(ids,a):
    o=[]
    for x in art(a,ids,(('Kdrum_front',1),('Kdrum_back',.5),('OHL',.3),('OHR',.3)),.62): x=hp(x,30); o.append(eq(x,('ls',80,3),('pk',400,-4,.8),('pk',3000,2,.9)))
    return o
sn=(('Snare_top',1),('Snare_bottom',.4),('OHL',.6),('OHR',.6)); hh=(('Hihat',1),('OHL',.7),('OHR',.5)); rd=(('Ride',1),('OHL',.6),('OHR',.8))
if __name__=='__main__':
 S={'kick':kick((15,16,17,18),'Kdrum_with_contact'),'kickS':kick((9,10,11,12),'Kdrum_without_contact'),
  'snare':art('Snare',(36,37,38,39),sn,.8,h=90),'snareS':art('Snare',(8,9,10,11),sn,.45,h=110),
  'hatC':art('Hihat_closed',(9,10,11,12),hh,.32,h=350),'hatCS':art('Hihat_closed',(5,6,7,8),hh,.26,h=350),'hatO':art('Hihat_open',(9,10,11),hh,1.1,h=350),
  'ride':art('Ride_tip',(8,9,10,11),rd,1.7,.5,h=300),'rideS':art('Ride_tip',(5,6,7),rd,1.4,.5,h=300),'bell':art('Ride_tip_bell',(6,7,8),rd,2,.5,h=300),
  'tom':art('Tom3',(12,13,14),(('Tom3',1),('OHL',.5),('OHR',.5)),1.1,.5,h=35),'tomS':art('Tom3',(7,8,9),(('Tom3',1),('OHL',.5),('OHR',.5)),.9,.5,h=35),
  'cross':art('Snare_rim',(7,8,9,10),(('Snare_top',1),('OHL',.6),('OHR',.6)),.3,h=110)}
 # X = the same snare, the same strokes, opened up for the dense styles (Yonatan's idea): more of its own snare wires (the bottom
 # microphone, highs only) and more air. The body stays exactly as loud as in the plain snare, so it only gains on top
 def opened(ids,L,h,wires,q):
  o=[]
  for i in ids:
   a={m:sf.read(f'/tmp/src/{R}/{DB}/Snare/{i}-Snare-{m}.flac')[0][:int(2*SR)] for m in ('Snare_top','Snare_bottom','OHL','OHR')}; k=min(map(len,a.values())); a={m:v[:k] for m,v in a.items()}
   base=a['Snare_top']+.4*a['Snare_bottom']+.6*a['OHL']+.6*a['OHR']; st=max(0,onset(base)-40); w=hp(a['Snare_bottom'],1500); x=base+wires*w
   x=eq(hp(x,h),*q); y=hp(base,h); body=lambda v:np.sqrt((lp(hp(v[st:],120),900)[:int(.12*SR)]**2).mean()); x=x*body(y)/body(x); 
   def cut(v): v=v[st:][:int(L*SR)].copy(); f=int(len(v)*.25); v[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2; return v
   o.append((cut(x),cut(y)))
  return o
 EQX=(('pk',2600,3,.8),('pk',5000,5,.7),('hs',8000,5))
 # L = the same idea at half strength, for bands that are full but not packed (blues, gospel)
 EQL=(('pk',2600,1.5,.8),('pk',5000,3,.7),('hs',8000,2.5))
 X={'snareX':opened((36,37,38,39),.8,90,1.4,EQX),'snareXS':opened((8,9,10,11),.45,110,1.0,EQX),
  'snareL':opened((36,37,38,39),.8,90,.6,EQL),'snareLS':opened((8,9,10,11),.45,110,.45,EQL)}
 old={**dec('drum-kit-mp3.js'),**dec('klivox-kit-mp3.js'),**dec('drum_takes-mp3.js')}
 r=lambda x,L=.12:np.sqrt((x[onset(x):][:int(L*SR)]**2).mean())
 ref={'kick':'kick~1','snare':'yk-snare','hatC':'yk-hatC','hatO':'yk-hatO','ride':'yk-ride','bell':'yk-bell','tom':'yk-tom','cross':'kit-cross'}; alt={'kick':'jkick~1','snare':'kit-snare~1','hatC':'kit-hatC~1','hatO':'kit-hatO~1','ride':'kit-ride'}
 it=[]
 for n,ts in X.items(): S[n]=[x/r(y) for x,y in ts]
 for n,ts in S.items():
     b=n[:-1] if n.endswith('S') else n; b='snare' if b.startswith('snare') else b; T=r(old[ref[b]])
     for i,x in enumerate(ts): x=x*T/(1 if n[:6] in ('snareX','snareL') else r(x)); p=abs(x).max(); x=x if p<.9 else np.tanh(x/.9)*.9; it.append((f'd-{n}~{i+1}',x))
     show(n,it[-1][1])
 print('level in the styles that used the other kit:',{k:round(float(r(old[v])/r(old[ref[k]])),2) for k,v in alt.items()})
 write('drums_drs',it,'DRSKit by DrumGizmo (drumgizmo.org), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ ; mixed to mono, equalized, trimmed and levelled for Klivox','96k')
 p='/home/claude/kliv/sounds/drums_drs-mp3.js'; t=open(p).read(); t=t[t.index('/*'):].replace('MIDI.Soundfont.drums_drs','window.SONIQ_DRS'); open(p,'w').write(t); print(len(t)//1024,'KB'); print(t[:300])
