from lib import *
# five aged ivory keys and one ebony key, seen from the player's seat: each becomes a picture of its own
kind=sys.argv[1]; sc=reset(); TH=math.radians(34)
cam=D.cameras.new('c'); cam.type='ORTHO'; co=D.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.rotation_euler=(TH,0,0)
def ivory(seed):
    x=N('iv').set(Roughness=.38,Coat_Weight=.15,Coat_Roughness=.35,Specular_IOR_Level=.3,Subsurface_Weight=.12,Subsurface_Radius=(.3,.2,.1)); g=x.n('ShaderNodeTexCoord').outputs['Object']
    mp=x.n('ShaderNodeMapping'); mp.inputs['Location'].default_value=(seed*3.7,seed*8.1,0); mp.inputs['Scale'].default_value=(9,.35,1); x.l(g,mp.inputs[0]); grain=x.noise(1.6,8,.65,mp.outputs[0])
    m3=x.n('ShaderNodeMapping'); m3.inputs['Location'].default_value=(seed*5.1,seed*2.2,0); m3.inputs['Scale'].default_value=(.8,.33,1); x.l(g,m3.inputs[0]); st=x.noise(.55,5,.6,m3.outputs[0])
    sep=x.n('ShaderNodeSeparateXYZ'); x.l(g,sep.inputs[0])
    base=x.mix(x.ramp(st,[(.38,(0,0,0)),(.72,(1,1,1))]),(1,.965,.88),(.90,.79,.58)); base=x.mix(x.ramp(grain,[(.45,(0,0,0)),(.8,(.38,)*3)]),base,(.62,.48,.29))
    grime=x.ramp(x.math('ADD',x.math('MULTIPLY',x.math('ABSOLUTE',sep.outputs[0]),.92),x.math('MULTIPLY',st,.22)),[(1.0,(0,0,0)),(1.22,(.5,)*3)]); x.l(x.mix(grime,base,(.24,.16,.09)),x.b.inputs['Base Color'])
    x.bump(grain,.06,.02); return x.m
def key(cx,w,l,h,mat,front,bev):
    o=box(w,l,h,mat,None,bev,6); o.data.transform(Matrix.Translation((0,0,0))); o.location=(cx,front+l/2,-h/2); return o
dark=N('d').set(Base_Color=(.01,.007,.006,1),Roughness=.8).m
if kind=='white':
    n=5; w=2.3; L=11.5; vis_h=L*math.cos(TH)+1.9*math.sin(TH)
    for i in range(n): key((i-2)*w,w*.972,L,2.2,ivory(i+1),0,.13)
    plane(20,20,dark,(0,0,-2.2)); WX,WY=n*w,L*math.cos(TH)+1.55*math.sin(TH); cy=(L*math.cos(TH)-1.55*math.sin(TH))/2
    co.location=Vector((0,0,0))+Vector((0,math.cos(TH),math.sin(TH)))*cy+Vector((0,-math.sin(TH),math.cos(TH)))*30; cam.ortho_scale=max(WX,WY); W,H=1000,int(1000*WY/WX)
else:
    eb=N('eb').set(Base_Color=(.018,.015,.015,1),Roughness=.3,Coat_Weight=.7,Coat_Roughness=.16); g=eb.n('ShaderNodeTexCoord').outputs['Object']; mp=eb.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(10,.5,1); eb.l(g,mp.inputs[0]); gr=eb.noise(2,8,.6,mp.outputs[0]); eb.l(eb.ramp(gr,[(.3,(.22,)*3),(.8,(.5,)*3)]),eb.b.inputs['Roughness']); eb.l(eb.ramp(gr,[(.4,(.012,.01,.01)),(.85,(.06,.045,.038))]),eb.b.inputs['Base Color']); eb.bump(gr,.08,.02)
    # a sharp key: narrower on top, sloping at the front
    w1,w2,L,h=1.38,1.02,8,1.15; s=.85
    vs=[(-w1/2,0,0),(w1/2,0,0),(w1/2,L,0),(-w1/2,L,0),(-w2/2,s,h),(w2/2,s,h),(w2/2,L,h),(-w2/2,L,h)]; o=mesh('k',vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],eb.m); m=o.modifiers.new('b','BEVEL'); m.width=.14; m.segments=8
    y0,y1=0*math.cos(TH),L*math.cos(TH)+h*math.sin(TH); WX,WY=w1*1.0,y1-y0; cy=(y0+y1)/2
    co.location=Vector((0,math.cos(TH),math.sin(TH)))*cy+Vector((0,-math.sin(TH),math.cos(TH)))*30; cam.ortho_scale=max(WX,WY); W,H=int(1000*WX/WY),1000
world((.35,.30,.28),.55); area((-6,2,12),(0,5,0),9,2100,(1,.92,.80)); area((5,14,9),(0,6,0),8,520,(1,.8,.62),2); area((0,-10,6),(0,1,0),10,1300,(1,.92,.84),3)
sc.view_settings.look='AgX - Base Contrast' if False else sc.view_settings.look
render(f'/tmp/b3/key-{kind}.png',W,H,140,alpha=True)
