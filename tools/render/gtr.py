from lib import *
kind=sys.argv[1]; sc=reset(); W,H=1800,820; A=W/H
cam=D.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=20; co=D.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(0,0,30)
HX=5.6; CH=chrome(.1)
def holed(mat,R):   # a flat top with a round hole
    n=160; vs=[];fs=[]
    for i in range(n):
        a=2*math.pi*i/n; c,s=math.cos(a),math.sin(a); vs.append((HX+R*c,R*s,0))
        t=min(((11-HX)/c if c>1e-6 else (-11-HX)/c if c<-1e-6 else 1e9),(6/s if s>1e-6 else -6/s if s<-1e-6 else 1e9)); vs.append((HX+t*c,t*s,0))
    # corners
    for i in range(n): j=(i+1)%n; fs.append((2*i,2*i+1,2*j+1,2*j))
    o=mesh('top',vs,fs,mat,False); uv=o.data.uv_layers.new().data
    for l in o.data.loops: v=o.data.vertices[l.vertex_index].co; uv[l.index].uv=(v.x/20+.5,v.y/20*16/9+.5)
    return o
if kind=='acoustic':
    x=N('spruce').set(Roughness=.28,Coat_Weight=.5,Coat_Roughness=.12); t=x.n('ShaderNodeTexImage'); t.image=D.images.load('/tmp/g/spruce.png'); uv=x.n('ShaderNodeTexCoord'); x.l(uv.outputs['UV'],t.inputs[0])
    hs=x.n('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.80; hs.inputs['Value'].default_value=1.05; x.l(t.outputs[0],hs.inputs['Color'])
    g=uv.outputs['Object']; mp=x.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/11.5,1/5.2,1); x.l(g,mp.inputs[0]); ln=x.n('ShaderNodeVectorMath',operation='LENGTH'); x.l(mp.outputs[0],ln.inputs[0])
    burst=x.ramp(ln.outputs['Value'],[(.42,(0,0,0)),(.86,(.75,)*3),(1,(.96,)*3)]); x.l(x.mix(burst,hs.outputs[0],(.05,.014,.006)),x.b.inputs['Base Color'])
    R=2.55; holed(x.m,R)
    # rosette: rings of dark wood, pearl and maple
    pearl=N('pearl').set(Roughness=.16,Coat_Weight=1); v=pearl.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=5; pearl.l(pearl.obj(),v.inputs['Vector']); sp=pearl.n('ShaderNodeSeparateColor'); pearl.l(v.outputs['Color'],sp.inputs[0]); pearl.l(pearl.ramp(sp.outputs[0],[(0,(.35,.62,.55)),(.3,(.85,.88,.78)),(.6,(.62,.50,.62)),(.85,(.92,.86,.72)),(1,(.45,.66,.72))]),pearl.b.inputs['Base Color'])
    blk=N('blk').set(Base_Color=(.012,.006,.004,1),Roughness=.3).m; mpl=N('mpl').set(Base_Color=(.62,.40,.18,1),Roughness=.35).m
    for a,b,m in ((.0,.08,blk),(.20,.25,mpl),(.25,.33,blk),(.33,.58,pearl.m),(.58,.66,blk),(.66,.71,mpl),(.86,.90,blk)): lathe('ros',[(R+a,.012),(R+b,.012)],m,220,Matrix.Translation((HX,0,0)))
    lathe('edge',[(R,.0),(R-.03,-.06),(R-.02,-.3)],mpl,200,Matrix.Translation((HX,0,0)))
    ins=N('in').set(Base_Color=(.10,.045,.018,1),Roughness=.8).m; plane(24,14,ins,(0,0,-3.4))
else:
    x=N('red').set(Roughness=.12,Coat_Weight=1,Coat_Roughness=.03); g=x.obj(); mp=x.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.5,.22,1); x.l(g,mp.inputs[0]); fl=x.noise(1.25,5,.55,mp.outputs[0]); mp2=x.n('ShaderNodeMapping'); mp2.inputs['Scale'].default_value=(.2,5,1); x.l(g,mp2.inputs[0]); gr=x.noise(1.6,6,.6,mp2.outputs[0])
    wood=x.mix(x.ramp(fl,[(.35,(0,0,0)),(.65,(1,1,1))]),(.50,.028,.012),(.20,.007,.004)); wood=x.mix(x.ramp(gr,[(.4,(0,0,0)),(.8,(.4,)*3)]),wood,(.09,.004,.003))
    m3=x.n('ShaderNodeMapping'); m3.inputs['Scale'].default_value=(1/11.8,1/5.4,1); x.l(g,m3.inputs[0]); ln=x.n('ShaderNodeVectorMath',operation='LENGTH'); x.l(m3.outputs[0],ln.inputs[0]); x.l(x.mix(x.ramp(ln.outputs['Value'],[(.45,(0,0,0)),(1,(.92,)*3)]),wood,(.035,.003,.002)),x.b.inputs['Base Color'])
    v=x.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); m4=x.n('ShaderNodeMapping'); m4.inputs['Scale'].default_value=(.9,.12,1); x.l(g,m4.inputs[0]); x.l(m4.outputs[0],v.inputs['Vector']); v.inputs['Scale'].default_value=1.6; b=x.n('ShaderNodeBump'); b.inputs['Strength'].default_value=.12; b.inputs['Distance'].default_value=.02; x.l(x.ramp(v.outputs[0],[(0,(0,0,0)),(.012,(1,1,1))]),b.inputs['Height']); x.l(b.outputs[0],x.b.inputs['Coat Normal'])
    plane(24,14,x.m)
    cream=N('cr').set(Base_Color=(.80,.68,.44,1),Roughness=.3,Coat_Weight=.3).m; blk=N('b').set(Base_Color=(.012,.012,.013,1),Roughness=.35).m
    for px,cov in ((HX,1),(-4.2+HX-2.6,1)):
        box(2.7,9.0,.3,cream,Matrix.Translation((px,0,.15)),.12); box(1.95,8.25,.75,CH,Matrix.Translation((px,0,.36)),.2,8)
        for i in range(6): 
            y=(i-2.5)*20*H/W/6; cyl(.17,.09,CH,Matrix.Translation((px-.42,y,.70)),28); box(.05,.26,.02,blk,Matrix.Translation((px-.42,y,.795)),0)
        for s in (1,-1): cyl(.14,.12,CH,Matrix.Translation((px,s*4.31,.28)),24)
world((.05,.04,.036),.7)
for a in (area((-9,7,11),(0,0,0),6,1700,(1,.86,.66)),area((9,-5,10),(2,0,0),6,420,(1,.76,.6))): a.visible_glossy=False   # no window shapes in the lacquer
# what the metal and the lacquer mirror: a soft bright band above, dark at the edges
em=N('em'); em.b.inputs['Base Color'].default_value=(0,0,0,1); em.b.inputs['Emission Strength'].default_value=1.5; g=em.n('ShaderNodeTexCoord').outputs['Object']; sp=em.n('ShaderNodeSeparateXYZ'); em.l(g,sp.inputs[0]); em.l(em.ramp(em.math('ADD',em.math('MULTIPLY',sp.outputs[1],.9),.5),[(0,(.02,.015,.012)),(.35,(.10,.08,.07)),(.62,(.95,.86,.74)),(.75,(.25,.2,.17)),(1,(.03,.025,.03))]),em.b.inputs['Emission Color'])
sky=plane(60,34,em.m,(0,0,34)); sky.visible_camera=False; sky.visible_shadow=False; sky.visible_diffuse=False
render(f'/tmp/b3/gtr-{kind}.png',W,H,110)
