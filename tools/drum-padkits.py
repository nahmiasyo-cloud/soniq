# two more kits for the playable drums: "studio" = DRSKit (DrumGizmo, CC BY 4.0), "jazz" = Virtuosity Drums (CC0). One loud and one soft stroke per drum, like the first kit
from kits import *
from build import write
from dr import dec,show
from drs import art,kick,sn,hh,rd
from snares import fr,rd as rdf,F
ref=dec('drum-pad-mp3.js'); r=lambda x,L=.15:np.sqrt((x[onset(x):][:int(L*SR)]**2).mean())
def one(x,L,fade=.3,h=0,speed=1):
    if speed!=1: n=int(len(x)/speed); x=np.interp(np.arange(n)*speed,np.arange(len(x)),x)
    x=x[max(0,onset(x)-40):]; x=hp(x,h) if h else x; x=x[:int(L*SR)].copy(); f=int(len(x)*fade); x[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2; return x
D=lambda a,i,m,L,fade=.4,h=0:art(a,(i,),m,L,fade,h)[0]
cr=(('OHL',1),('OHR',1)); tm=lambda n:((n,1),('OHL',.5),('OHR',.5)); ft=(('Hihat',1),('OHL',.4))
rim=lambda v:(lambda a:one(a,.65,h=95))(sum(g*rdf(f'{F}14a_rimshot/{m}/{v}.flac')[:SR] for m,g in (('top',1),('btm',.5),('oh',.7))))
V='/tmp/src/virtuosity_drums/Samples/'
def v(path,mics,L,fade=.4,h=0,speed=1):
    a=[]
    for m,g in mics:
        x,sr=sf.read(f'{V}{m}/'+path.format(m=m)); x=x if x.ndim==1 else x.mean(1); x=x if sr==SR else resample_poly(x,147,160) if sr==48000 else resample_poly(x,1,2) if sr==88200 else resample_poly(x,147,320); a.append(x[:int(4*SR)]*g)
    k=min(map(len,a)); return one(sum(x[:k] for x in a),L,fade,h,speed)
MO=(('mid',1),('oh',1)); KM=(('kickmic',1),('mid',1.6))
import glob
frs=sorted(os.path.basename(p)[:-5] for p in glob.glob(F+'14a_rimshot/top/sr*.flac')); print(frs)
K={'studio':{'kick':(kick((17,),'Kdrum_with_contact')[0],kick((10,),'Kdrum_without_contact')[0]),'snare':(D('Snare',37,sn,.8,.4,90),D('Snare',12,sn,.7,.4,90)),
  'rimshot':(rim(frs[-1]),rim(frs[0])),'hh-closed':(D('Hihat_closed',14,hh,.5,.4,300),D('Hihat_closed',6,hh,.45,.4,300)),'hh-open':(D('Hihat_open',12,hh,2,.5,300),D('Hihat_open',6,hh,2,.5,300)),'hh-pedal':(D('Hihat_foot',7,ft,.5,.4,250),None),
  'crash':(D('Crash_left_shank',9,cr,2.9,.6,200),D('Crash_left_shank',4,cr,2.6,.6,200)),'ride':(D('Ride_tip',10,rd,2.7,.6,250),D('Ride_tip',5,rd,2.4,.6,250)),'ride-bell':(D('Ride_tip_bell',8,rd,2.3,.6,250),None),
  'tom-hi':(D('Tom1',19,tm('Tom1'),1.4,.5,50),D('Tom1',8,tm('Tom1'),1.2,.5,50)),'tom-mid':(D('Tom2',12,tm('Tom2'),1.4,.5,45),D('Tom2',5,tm('Tom2'),1.2,.5,45)),'tom-floor':(D('Tom3',13,tm('Tom3'),1.7,.5,35),D('Tom3',6,tm('Tom3'),1.4,.5,35))},
 'jazz':{'kick':(v('kick/{m}_kick_snoff_vl4_rr2.flac',KM,.95,.5,30),v('kick/{m}_kick_snoff_vl2_rr2.flac',KM,.85,.5,30)),'snare':(v('snare/{m}_snare_center_vl30.flac',MO,.85,.4,90),v('snare/{m}_snare_center_vl12.flac',MO,.75,.4,90)),
  'rimshot':(v('snare/{m}_snare_rimshot_vl11.flac',MO,.75,.4,90),v('snare/{m}_snare_rimshot_vl4.flac',MO,.65,.4,90)),'hh-closed':(v('hh/{m}_hh_closed_vl4_rr1.flac',MO,.55,.4,250),v('hh/{m}_hh_closed_vl2_rr1.flac',MO,.5,.4,250)),
  'hh-open':(v('hh/{m}_hh_open_vl4_rr1.flac',MO,2,.5,250),v('hh/{m}_hh_open_vl2_rr1.flac',MO,2,.5,250)),'hh-pedal':(v('hh/{m}_hh_pedal_vl3_rr1.flac',MO,.5,.4,200),None),'crash':(v('crash/{m}_crash_crash_vl3_rr1.flac',MO,3.1,.6,180),v('crash/{m}_crash_crash_vl1_rr1.flac',MO,2.6,.6,180)),
  'ride':(v('ride/{m}_ride_ride_vl3_rr1.flac',MO,2.8,.6,200),v('ride/{m}_ride_ride_vl1_rr1.flac',MO,2.4,.6,200)),'ride-bell':(v('ride/{m}_ride_bell_vl2_rr1.flac',MO,2.4,.6,200),None),
  'tom-hi':(v('htom/{m}_htom_center_vl14.flac',MO,1.5,.5,50),v('htom/{m}_htom_center_vl7.flac',MO,1.3,.5,50)),'tom-mid':(v('htom/{m}_htom_center_vl15.flac',MO,1.5,.5,45,.84),v('htom/{m}_htom_center_vl8.flac',MO,1.3,.5,45,.84)),'tom-floor':(v('ltom/{m}_ltom_center_vl14.flac',MO,1.9,.5,35),v('ltom/{m}_ltom_center_vl7.flac',MO,1.6,.5,35))}}
CR={'studio':'DRSKit by the DrumGizmo team (drumgizmo.org), CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ ; mixed to mono, equalized, trimmed and levelled for Klivox. Rimshot: Karoryfer Frankensnare, CC0','jazz':'Virtuosity Drums (Versilian Studios, Karoryfer), CC0 1.0; mixed to mono, trimmed and levelled for Klivox'}
for k,d in K.items():
    it=[]
    for n,(a,b) in d.items():
        for x,s in ((a,''),(b,'-soft')):
            if x is None: continue
            T=r(ref['dk-'+n+s])*(1.5 if n=='crash' else 1.7 if k=='jazz' and n=='rimshot' else 1); x=x*T/r(x); p=abs(x).max(); x=x*min(1,.93/p) if p<1.3 else np.tanh(x/.93)*.93; it.append((f'dk-{n}{s}',x)); show(k+' '+n+s+' %.2f'%p,x)
    write('pad_'+k,it,CR[k],'96k'); p=f'/home/claude/kliv/sounds/pad_{k}-mp3.js'; t=open(p).read(); t=t[t.index('/*'):].replace(f'MIDI.Soundfont.pad_{k}',f'(window.KLIVOX_PADS = window.KLIVOX_PADS || {{}}).{k}'); open(p,'w').write(t); print(k,len(t)//1024,'KB')
