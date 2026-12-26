from lib import *
import random; random.seed(4)
W,H,S=int(sys.argv[1]),int(sys.argv[1])//2,int(sys.argv[2]); OUT=sys.argv[3]; FIN=sys.argv[4] if len(sys.argv)>4 else 'red'
sc=reset(); sc.render.resolution_x,sc.render.resolution_y=W,H; TH=math.radians(30); C,SN=math.cos(TH),math.sin(TH)
cam=D.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=20; co=D.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=(0,-SN*40,C*40); co.rotation_euler=(TH,0,0)
def at(x,y,z): return Vector(((x-50)*.2,((50-y)*.1-z*SN)/C,z))
CH=chrome(); CH2=chrome(.13,(.8,.81,.84))
FINS=dict(red=sparkle(),oyster=sparkle((.02,.018,.028),(.42,.4,.5),9),champagne=sparkle((.3,.19,.07),(.95,.78,.45)),pearl=sparkle((.5,.47,.42),(.96,.94,.9),7))
WR=FINS[FIN]
def headmat(seed,wear=1):
    x=N('head').set(Roughness=.62,Specular_IOR_Level=.3); o=x.obj(); mp=x.n('ShaderNodeVectorMath',operation='ADD'); x.l(o,mp.inputs[0]); mp.inputs[1].default_value=(seed*7.1,seed*3.3,0)
    ln=x.n('ShaderNodeVectorMath',operation='LENGTH'); x.l(o,ln.inputs[0]); d=ln.outputs['Value']
    f=x.noise(2.2,7,.62,mp.outputs[0]); e=x.math('ADD',x.math('MULTIPLY',d,.55),x.math('MULTIPLY',f,.75))
    mark=x.ramp(e,[(.42,(.62*wear,)*3),(.72,(0,0,0))]); y=x.noise(.9,3,.5,mp.outputs[0])
    base=x.mix(x.ramp(y,[(.35,(0,0,0)),(.75,(1,1,1))]),(.90,.865,.78),(.78,.70,.56)); x.l(x.mix(mark,base,(.33,.29,.24)),x.b.inputs['Base Color'])
    x.bump(x.noise(38,3,.6,o),.16,.02); return x.m
def bronze(dark=0,seed=0,ham=0):
    x=N('bronze').set(Metallic=1,Anisotropic=.75); o=x.obj(); t=x.n('ShaderNodeTangent',direction_type='RADIAL',axis='Z'); x.l(t.outputs[0],x.b.inputs['Tangent'])
    mp=x.n('ShaderNodeVectorMath',operation='ADD'); x.l(o,mp.inputs[0]); mp.inputs[1].default_value=(seed*5.3,seed*2.9,0)
    a,b=((.78,.46,.15),(.27,.135,.045)) if not dark else ((.50,.26,.085),(.13,.065,.026))
    n1=x.noise(.8,8,.66,mp.outputs[0]); col=x.mix(x.ramp(n1,[(.36,(0,0,0)),(.68,(1,1,1))]),a,b)
    n2=x.noise(5,6,.7,mp.outputs[0]); x.l(x.mix(x.ramp(n2,[(.62,(0,0,0)),(.78,(.55,.55,.55))]),col,(.10,.085,.05)),x.b.inputs['Base Color'])
    x.l(x.ramp(n1,[(.3,(.24,)*3),(.75,(.46,)*3)]),x.b.inputs['Roughness'])
    ln=x.n('ShaderNodeVectorMath',operation='LENGTH'); x.l(o,ln.inputs[0]); w=x.math('SINE',x.math('MULTIPLY',ln.outputs['Value'],150)); w2=x.math('SINE',x.math('MULTIPLY',ln.outputs['Value'],41)); h=x.math('ADD',x.math('MULTIPLY',w,.5),x.math('MULTIPLY',w2,.3))
    if ham: h=x.math('ADD',h,x.math('MULTIPLY',x.noise(3.4,1,.4,mp.outputs[0]),2.4))
    x.bump(h,.2,.02); return x.m
pads={}
from bpy_extras.object_utils import world_to_camera_view as w2c
def track(name,M,r,z=0):
    bpy.context.view_layer.update(); ps=[w2c(sc,co,M@Vector((r*math.cos(a/36*math.pi*2),r*math.sin(a/36*math.pi*2),z))) for a in range(36)]
    xs=[p.x*100 for p in ps]; ys=[100-p.y*100 for p in ps]; pads[name]=[round((min(xs)+max(xs))/2,2),round((min(ys)+max(ys))/2,2),round(max(xs)-min(xs),2),round(max(ys)-min(ys),2)]
def drum(name,x,y,d,depth,z,tilt,wrap,lugs,seed,steel=False,hoopw=None):
    r=d*.1; M=Matrix.Translation(at(x,y,z))@Euler((math.radians(tilt),0,0)).to_matrix().to_4x4(); k=r/1.6
    hr=r*.955; lathe('head',[(0,.055*k),(hr*.7,.045*k),(hr*.95,.02*k),(hr,-.06*k)],headmat(seed),160,M)
    if steel: p=[(r*.93,-.1*k)]+[(r*(.93+.018*math.exp(-((q-c)/.05)**2)),-depth*q) for q in [i/60 for i in range(3,58)] for c in [min((.28,.5,.72),key=lambda v:abs(v-q))]]+[(r*.93,-depth)]
    else: p=[(r*.93,-.05*k),(r*.93,-depth)]
    lathe('shell',p,wrap,200,M)
    for zz,up in ((0,1),(-depth,-1)):  # triple flange hoops
        lathe('hoop',[(r*.95,zz+up*.02*k),(r*.955,zz+up*.17*k),(r*.985,zz+up*.2*k),(r*1.012,zz+up*.17*k),(r*1.0,zz+up*.1*k),(r*.99,zz-up*.06*k),(r*1.03,zz-up*.1*k),(r*1.045,zz-up*.07*k),(r*1.05,zz-up*.13*k),(r*.98,zz-up*.16*k)],CH,200,M)
    for i in range(lugs):
        a=2*math.pi*(i+.5)/lugs; R=M@Matrix.Rotation(a,4,'Z')
        for s,zz in ((1,0),(-1,-depth)):
            rod(R@Vector((r*1.035,0,zz+s*.14*k)),R@Vector((r*1.035,0,-depth*.5+s*depth*.13)),.035*k,CH,12); b=box(.1*k,.1*k,.13*k,CH,R@Matrix.Translation((r*1.035,0,zz+s*.17*k)),.02*k,2)
        L=min(depth*.42,.75*k); b=box(.12*k,.17*k,L,CH,R@Matrix.Translation((r*.985,0,-depth*.5)),.055*k,5)
    track(name,M,r*1.0,.1*k); return M,r,k
def cymbal(name,x,y,d,z,tx,ty,mat,bell=.2,bow=.16,part=''):
    r=d*.1; M=Matrix.Translation(at(x,y,z))@Euler((math.radians(tx),math.radians(ty),0)).to_matrix().to_4x4(); br=r*bell; pr=[]
    for i in range(0,14): q=i/13; pr.append((br*q,r*bow+r*.085*math.cos(q*math.pi/2)**.9))
    for i in range(1,40): q=i/39; pr.append((br+(r-br)*q,r*bow*(1-q**1.55)))
    pr+= [(r*1.0,-.02),(r*.99,-.03)]
    lathe(name,pr,mat,220,M); track(name.split('#')[0],M,r); return M,r
felt=N('felt').set(Base_Color=(.22,.07,.05,1),Roughness=1).m
def nut(M,r,bow,bell=.085,k=1):
    z=r*(bow+bell); cyl(.16*k,.14*k,felt,M@Matrix.Translation((0,0,z-.03))); cyl(.075*k,.42*k,CH,M@Matrix.Translation((0,0,z)),20); box(.36*k,.07*k,.13*k,CH,M@Matrix.Translation((0,0,z+.24*k))@Matrix.Rotation(.5,4,'Z'),.03*k)
def stand(M,z0,rad=1.6,rot=0,r=.055):
    p=M.translation; rod((p.x,p.y,.1),(p.x,p.y,p.z),r,CH)
    rod((p.x,p.y,1.0),(p.x,p.y,min(p.z-.2,2.2)),r*1.7,CH2)
    for i in range(3):
        a=rot+i*2.094; rod((p.x,p.y,1.0),(p.x+rad*math.cos(a),p.y+rad*math.sin(a),.08),r*1.0,CH); cyl(.11,.12,rubber,Matrix.Translation((p.x+rad*math.cos(a),p.y+rad*math.sin(a),0)))
rubber=N('rub').set(Base_Color=(.012,.011,.012,1),Roughness=.7).m
STEEL=N('steel').set(Base_Color=(.78,.79,.82,1),Metallic=1,Roughness=.12).m
# ---- the kit, same places as the playable pads
drum('tom-hi',42.6,23,14.6,2.0,3.5,6,WR,6,1); drum('tom-mid',59.6,23.4,15.8,2.2,3.5,6,WR,6,2)
drum('tom-floor',79.6,69,20.6,2.9,3.1,3,WR,8,3)
M,r,k=drum('snare',29.6,65,17.4,1.45,2.9,2,STEEL,10,4,steel=True); stand(M@Matrix.Translation((0,0,-1.1)),0,1.5,.5)
for i in range(3): # floor tom legs
    a=-.6+i*2.094; T=at(79.6,69,3.1); rod((T.x+2.08*math.cos(a),T.y+2.08*math.sin(a),1.6),(T.x+2.08*math.cos(a),T.y+2.08*math.sin(a),0),.06,CH)
# bass drum: leans back so its batter head faces the player
el=math.radians(34); r=2.35; Kp=at(51.2,76,2.35); nrm=Vector((0,-math.cos(el),math.sin(el))); KM=Matrix.Translation(Kp)@nrm.to_track_quat('Z','Y').to_matrix().to_4x4()
lathe('kshell',[(r*.93,-.1),(r*.93,-3.6)],WR,220,KM); lathe('khead',[(0,.07),(r*.7,.055),(r*.9,.01),(r*.935,-.06)],headmat(9,.75),200,KM)
lathe('khoop',[(r*.9,.0),(r*.905,.2),(r*.93,.25),(r*.99,.25),(r*1.015,.2),(r*1.015,-.32),(r*.99,-.36),(r*.93,-.34)],WR,220,KM); torus(r*.958,.035,.25,CH,KM)
for i in range(10):
    R=KM@Matrix.Rotation(2*math.pi*(i+.5)/10,4,'Z'); box(.34,.24,.12,CH,R@Matrix.Translation((r*.985,0,.2)),.05); box(.12,.2,.5,CH,R@Matrix.Translation((r*1.06,0,.0)),.05); rod(R@Vector((r*1.07,0,-.1)),R@Vector((r*1.0,0,-1.3)),.045,CH,12); box(.16,.22,.8,CH,R@Matrix.Translation((r*.99,0,-1.6)),.07)
track('kick',KM,r*1.0,.2)
B,BD=bronze(0,1),bronze(1,2,1)
M,rr=cymbal('crash',25.2,20.5,18.6,5.0,8,6,bronze(0,3)); nut(M,rr,.16); stand(M,0,1.8,.2)
M,rr=cymbal('ride',82.6,25.5,22.5,4.8,9,-7,BD,.23,.14); nut(M,rr,.14); stand(M,0,2,.9)
br=rr*.27; track('ride-bell',M,br,rr*.18)
def hats(name,x,y,d,z,gap,tilt):
    r=d*.1; b=Matrix.Translation(at(x,y,z)-Vector((0,0,gap)))@Matrix.Rotation(math.pi,4,'X'); 
    pr=[(r*.2*q/8,r*.1+r*.07*math.cos(q/8*math.pi/2)) for q in range(9)]+[(r*.2+(r*.8)*q/30,r*.1*(1-(q/30)**1.5)) for q in range(1,31)]
    lathe('hb',pr,bronze(1,5),200,b); M,rr=cymbal(name,x,y,d,z+.05,tilt,0 if gap<.2 else 5,bronze(0,6 if gap<.2 else 7),.22,.1); z0=rr*.17
    cyl(.15,.12,felt,M@Matrix.Translation((0,0,z0))); cyl(.13,.34,CH,M@Matrix.Translation((0,0,z0+.1)),20); rod(M@Vector((0,0,z0)),M@Vector((0,0,z0+1.0)),.045,CH); box(.3,.08,.1,CH,M@Matrix.Translation((.14,0,z0+.28)),.03); stand(b,0,1.4,.3); return M
hats('hh-closed',10.6,63,16.6,3.1,.02,3); hats('hh-open',8.6,25,13.6,3.4,.42,7)
# hi-hat pedal
P=at(10.6,91,.35)@Matrix.Identity(3) if False else at(10.6,91.5,.35); PM=Matrix.Translation(P)@Euler((math.radians(16),0,0)).to_matrix().to_4x4()
cast=N('cast').set(Base_Color=(.62,.62,.65,1),Metallic=1,Roughness=.34); cast.bump(cast.noise(14,4,.6,cast.obj()),.12,.02); cast=cast.m
box(2.5,1.0,.12,cast,PM,.06)
for i in range(9): box(.09,.78,.06,CH2,PM@Matrix.Translation((-1.0+i*.25,0,.08)),.025)
pads['hh-pedal']=[10.6,91.5,12.6,8.6]
# floor and rug
wd=N('floor').set(Roughness=.42,Specular_IOR_Level=.4); g=wd.n('ShaderNodeTexCoord').outputs['Object']; br=wd.n('ShaderNodeTexBrick'); mp=wd.n('ShaderNodeMapping'); wd.l(g,mp.inputs[0]); wd.l(mp.outputs[0],br.inputs['Vector']); br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=7; br.inputs['Row Height'].default_value=.95; br.inputs['Mortar Size'].default_value=.02; br.inputs['Color1'].default_value=(.115,.052,.022,1); br.inputs['Color2'].default_value=(.06,.026,.011,1); br.inputs['Mortar'].default_value=(.004,.002,.001,1)
m2=wd.n('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(.35,6,1); wd.l(g,m2.inputs[0]); nn=wd.noise(1.4,9,.7,m2.outputs[0]); wd.l(wd.mix(wd.ramp(nn,[(.3,(.0,)*3),(.75,(.75,)*3)]),br.outputs[0],(.018,.008,.004)),wd.b.inputs['Base Color']); wd.bump(nn,.25,.03)
f=plane(30,22,wd.m,(0,0,0)); f.data.transform(Matrix.Scale(1,4)); bpy.context.view_layer.objects.active=f; f.select_set(True); bpy.ops.object.transform_apply(scale=True)
if os.path.exists('/tmp/g/rug.png'):
    rg=image_mat('/tmp/g/rug.png',.95,.5,dark=.42,spec=.08); o=box(18.6,12.6,.07,rg,Matrix.Translation((.2,-.7,.035)),0); 
    uv=o.data.uv_layers.active.data
    for p in o.data.polygons:
        for li in p.loop_indices:
            v=o.data.vertices[o.data.loops[li].vertex_index].co; uv[li].uv=(v.x/18.6+.5,v.y/12.6+.5)
world((.05,.035,.03),.5)
area((-9,4,15),(0,-1,1),6,3600,(1,.82,.60)); area((11,-6,12),(1,0,2),5,900,(1,.66,.48)); area((0,11,11),(0,0,2),15,1000,(.74,.82,1),2.2)
area((-2,-17,4.5),(0,0,1.2),14,1500,(1,.84,.70),2.2)  # low front light: the sparkle on the shells wakes up
area((6,-15,9),(2,0,2),1.2,700,(1,.95,.88)); area((-7,-13,9),(-3,0,2),1.2,600,(1,.95,.88))
sc.view_settings.exposure=.02
json.dump(pads,open('/tmp/b3/pads.json','w')); print(pads)
render(OUT,W,H,S)
