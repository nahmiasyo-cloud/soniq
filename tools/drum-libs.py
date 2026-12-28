import subprocess,re,os,sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from build import lp,hp,eq,sat,SR
sys.argv=sys.argv[:1]
def git(r,*a): return subprocess.run(['git','-C','/tmp/src/'+r,*a],capture_output=True,text=True).stdout
NK='WilkinsonAudio.NakedDrums'; NB='Wilkinson Audio/Naked Drums'
def naked(code,layer,layers,n=4):
    t=git(NK,'show',f'HEAD:{NB}/Data/file/{code}.txt').replace('\r',''); d=dict(re.findall(r'#define \$(\w+) (\S+)',t)); RR='one two three four five six seven eight nine ten'.split(); o=[]
    for i in range(n): o.append(f"{NB}/Samples/{d['MIC']}_{d['ART']}_{d['VEL%d'%layer]}_{RR[i]}-{d['CODE_%02d'%(i*layers+layer)]}.flac")
    return o
z=lambda *ls:[list(t) for t in zip(*[[(p,g) for p in l] for l,g in ls])]
grp=lambda g,i:re.findall(r'file/(\w+)\.txt',git(NK,'show',f'HEAD:{NB}/Data/group/{g}.txt'))[i]
DB='DrumGizmo/DRSKit/Samples'
drs=lambda art,ids,mics:[[(f'{DB}/{art}/{i}-{art}-{m}.flac',g) for m,g in mics] for i in ids]
VB='Samples'
KITS={
 'naked':(NK,{'kick':z((naked(grp('kick_in',0),4,5),1),(naked(grp('kick_sub',0),4,5),.9),(naked(grp('kick_oh',0),4,5),.35)),
   'snare':z((naked(grp('snare_top1',1),4,5),1),(naked(grp('snare_bot',1),4,5),.4),(naked(grp('snare_oh',1),4,5),.8)),
   'ghost':z((naked(grp('snare_top1',1),1,5),1),(naked(grp('snare_oh',1),1,5),.8)),
   'hatC':z((naked(grp('hats_di',2),2,3),.7),(naked(grp('hats_oh',2),2,3),1)),'hatO':z((naked(grp('hats_di',4),2,3,2),.7),(naked(grp('hats_oh',4),2,3,2),1)),
   'ride':z((naked(grp('ride_di',0),2,3),.7),(naked(grp('ride_oh',0),2,3),1))}),
 'drs':('DrumGizmo.DRSKit',{'kick':drs('Kdrum_with_contact',(15,16,17,18),(('Kdrum_front',1),('Kdrum_back',.5),('OHL',.3),('OHR',.3))),
   'snare':drs('Snare',(36,37,38,39),(('Snare_top',1),('Snare_bottom',.4),('OHL',.6),('OHR',.6))),'ghost':drs('Snare',(8,9,10,11),(('Snare_top',1),('OHL',.6),('OHR',.6))),
   'hatC':drs('Hihat_closed',(9,10,11,12),(('Hihat',1),('OHL',.7),('OHR',.5))),'hatO':drs('Hihat_open',(9,10),(('Hihat',1),('OHL',.7),('OHR',.5))),
   'ride':drs('Ride_tip',(6,7,8,9),(('Ride',1),('OHL',.6),('OHR',.8)))}),
 'virt':('virtuosity_drums',{'kick':[[(f'{VB}/kickmic/kick/kickmic_kick_snon_vl4_rr{i}.flac',1),(f'{VB}/mid/kick/mid_kick_snon_vl4_rr{i}.flac',1.6)] for i in (1,2,3,4)],
   'snare':[[(f'{VB}/mid/snare/mid_snare_center_vl{i}.flac',1),(f'{VB}/oh/snare/oh_snare_center_vl{i}.flac',1)] for i in (28,29,30,31)],
   'ghost':[[(f'{VB}/mid/snare/mid_snare_center_vl{i}.flac',1),(f'{VB}/oh/snare/oh_snare_center_vl{i}.flac',1)] for i in (8,9,10,11)],
   'hatC':[[(f'{VB}/{m}/hh/{m}_hh_closed_vl3_rr{i}.flac',1) for m in ('mid','oh')] for i in (1,2,3,4)],'hatO':[[(f'{VB}/{m}/hh/{m}_hh_open_vl3_rr{i}.flac',1) for m in ('mid','oh')] for i in (1,2)],
   'ride':[[(f'{VB}/{m}/ride/{m}_ride_ride_vl2_rr{i}.flac',1) for m in ('mid','oh')] for i in (1,2,3,4)]})}
def fetch():
    for k,(r,d) in KITS.items():
        have=set(git(r,'ls-tree','-r','--name-only','HEAD').split('\n')); fs=sorted({p for t in d.values() for take in t for p,_ in take}); miss=[f for f in fs if f not in have]
        if miss: print(k,'missing',miss[:4],len(miss))
        subprocess.run(['git','-C','/tmp/src/'+r,'sparse-checkout','set','--no-cone']+['/'+f for f in fs if f in have],check=True); subprocess.run(['git','-C','/tmp/src/'+r,'checkout','-q'],check=True); print(k,len(fs),'files')
def onset(x):
    p=abs(x[:int(.5*SR)]).max(); return int(np.argmax(abs(x)>p*.06))
def takes(k):
    r,d=KITS[k]; out={}
    for name,ts in d.items():
        out[name]=[]
        for t in ts:
            m=None; ph=None
            for p,g in t:
                x,sr=sf.read('/tmp/src/'+r+'/'+p); x=x if x.ndim==1 else x.mean(1)
                if sr!=SR: x=resample_poly(x,147,160) if sr==48000 else resample_poly(x,1,2) if sr==88200 else resample_poly(x,147,320)
                x=x[:int(2.6*SR)]*g; m=x if m is None else m[:min(len(m),len(x))]+x[:min(len(m),len(x))]
            out[name].append(m[max(0,onset(m)-40):])
    return out
