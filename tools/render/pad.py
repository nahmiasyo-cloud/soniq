from lib import *
kind=sys.argv[1]; sc=reset(); cam=D.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=2.3; co=D.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; co.location=(0,0,10)
if kind=='rubber':
    x=N('r').set(Base_Color=(.055,.050,.047,1),Roughness=.62,Specular_IOR_Level=.45); o=x.obj(); f=x.noise(2.1,7,.65,o); x.l(x.mix(x.ramp(f,[(.4,(0,0,0)),(.75,(1,1,1))]),(.034,.031,.030),(.088,.080,.073)),x.b.inputs['Base Color']); x.l(x.ramp(f,[(.35,(.42,)*3),(.8,(.78,)*3)]),x.b.inputs['Roughness']); x.bump(x.noise(60,3,.6,o),.10,.01); b=.13
else:
    x=N('s').set(Base_Color=(.018,.018,.021,1),Roughness=.34,Coat_Weight=.4,Coat_Roughness=.3); o=x.obj(); x.bump(x.noise(90,2,.5,o),.04,.01); b=.26
box(2.06,2.06,.62,x.m,Matrix.Translation((0,0,.31)),b,10)
world((.2,.18,.17),.4); area((-3.5,4,4.5),(0,0,.3),2.5,190,(1,.90,.78) if kind=='rubber' else (.86,.92,1)); area((4,-3,4),(0,0,0),2.5,42,(1,.7,.45) if kind=='rubber' else (1,.25,.2)); area((0,5,1.6),(0,0,.4),4,60,(1,.95,.9),.6)
render(f'/tmp/b3/pad-{kind}.png',420,420,90,alpha=True)
