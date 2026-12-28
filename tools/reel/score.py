import json
BPM=108; B=60/BPM
D=[] # (beat, sound, vel)
def bar(b0,full=True,ride=False):
    for e in range(8): D.append((b0+e/2,'hhc',.5 if e%2==0 else .32))
    for x in (0,1.5,2.5): D.append((b0+x,'kick',.95 if x==0 else .75))
    for x in (1,3): D.append((b0+x,'snare',.9))
    D.append((b0+1.75,'snare',.22)); D.append((b0+2.25,'snare',.22))
for e in range(8): D.append((e/2,'hhc',.3 if e%2 else .42))
D+= [(0,'kick',.9),(2,'kick',.7),(3.5,'kick',.6)]
D+= [(7.25,'snare',.4),(7.5,'snare',.6),(7.75,'snare',.8)]
bar(8); D.append((8,'crash',.7))
# drums scene: a real drum moment
D+=[(12,'crash',.8),(12,'kick',1),(12.5,'hhc',.5),(13,'snare',.95),(13.5,'hho',.45),(13.5,'kick',.8),(14,'ride',.5),(14,'kick',.85),(14.5,'ride',.4),(15,'snare',.95),
    (15.25,'tomh',.8),(15.5,'tomm',.85),(15.75,'toml',.95)]
# beats scene: hip-hop kit, exactly the pattern on screen (2 rows of 8 = 16 steps)
H=[]
for s in range(16):
    b=16+s/4
    if s in (0,7,10): H.append((b,'kick',1))
    if s in (4,12): H.append((b,'snare',1))
    if s%2==0: H.append((b,'hh',.7))
bar(20); D.append((20,'crash',.7))
for b0 in (24,28): bar(b0)
D.append((24,'crash',.85)); D.append((32,'crash',.7)); D.append((32,'kick',.9))
json.dump({'bpm':BPM,'D':sorted(D),'H':H},open('/tmp/film/score.json','w'))
