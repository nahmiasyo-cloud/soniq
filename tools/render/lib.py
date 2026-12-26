import bpy, math, sys, json, os
from mathutils import Vector, Matrix, Euler
D=bpy.data
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.max_bounces=8; s.cycles.sample_clamp_indirect=6; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    return s
def mesh(name,vs,fs,mat,smooth=True,parent=None,M=None):
    m=D.meshes.new(name); m.from_pydata(vs,[],fs); m.update()
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    o=D.objects.new(name,m); bpy.context.scene.collection.objects.link(o)
    if mat: m.materials.append(mat)
    if M is not None: o.matrix_world=M
    if parent: o.parent=parent
    return o
def lathe(name,prof,mat,seg=160,M=None,closed=False,parent=None):
    vs=[];fs=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof: vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        j=(i+1)%seg
        for k in range(n if closed else n-1):
            l=(k+1)%n; fs.append((i*n+k,j*n+k,j*n+l,i*n+l))
    return mesh(name,vs,fs,mat,True,parent,M)
def torus(R,r,z,mat,M=None,seg=160,ring=20): return lathe('t',[(R+r*math.cos(2*math.pi*k/ring),z+r*math.sin(2*math.pi*k/ring)) for k in range(ring)],mat,seg,M,True)
def cyl(r,h,mat,M=None,seg=32,cap=True,bev=.12):
    b=min(r,h)*bev; return lathe('c',[(0,h),(r-b,h),(r,h-b),(r,b),(r-b,0),(0,0)],mat,seg,M)
def rod(p,q,r,mat,seg=20):
    p,q=Vector(p),Vector(q); d=q-p; M=Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); return cyl(r,d.length,mat,M,seg)
def box(sx,sy,sz,mat,M=None,bev=.05,segs=4):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(scale=True,location=False,rotation=False)
    if bev: 
        m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=segs; m.limit_method='ANGLE'
    o.data.materials.append(mat); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if M is not None: o.matrix_world=M
    return o
class N:
    def __init__(s,name): s.m=D.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED')
    def n(s,t,**k):
        x=s.t.nodes.new(t)
        for a,v in k.items():
            if a.startswith('i_'): x.inputs[a[2:].replace('_',' ')].default_value=v
            else: setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def set(s,**k):
        for a,v in k.items(): s.b.inputs[a.replace('_',' ')].default_value=v
        return s
    def ramp(s,fac,stops):
        r=s.n('ShaderNodeValToRGB'); e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for x,(p,c) in zip(e,stops): x.position=p; x.color=c if len(c)==4 else (*c,1)
        s.l(fac,r.inputs[0]); return r.outputs[0]
    def noise(s,scale,detail=4,rough=.55,vec=None,out='Fac'):
        n=s.n('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough
        if vec: s.l(vec,n.inputs['Vector'])
        return n.outputs[out] if out in n.outputs else n.outputs[0]
    def obj(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def bump(s,h,strength=.3,dist=.05):
        b=s.n('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; s.l(h,b.inputs['Height']); s.l(b.outputs[0],s.b.inputs['Normal']); return b
    def math(s,op,a,b=None):
        m=s.n('ShaderNodeMath',operation=op)
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): m.inputs[i].default_value=v
            else: s.l(v,m.inputs[i])
        return m.outputs[0]
    def mix(s,f,a,b):
        m=s.n('ShaderNodeMix',data_type='RGBA')
        for i,v in ((0,f),(6,a),(7,b)):
            if isinstance(v,(int,float)): m.inputs[i].default_value=v
            elif isinstance(v,tuple): m.inputs[i].default_value=v if len(v)==4 else (*v,1)
            else: s.l(v,m.inputs[i])
        return m.outputs[2]
def chrome(rough=.07,col=(.86,.87,.9)):
    x=N('chrome').set(Base_Color=(*col,1),Metallic=1,Roughness=rough); f=x.noise(3,5,.6,x.obj()); x.l(x.ramp(f,[(.35,(rough,)*3),(.8,(rough+.16,)*3)]),x.b.inputs['Roughness']); return x.m
def sparkle(dark=(.16,.003,.006),light=(.95,.03,.03),scale=26):
    x=N('sparkle').set(Metallic=.75,Roughness=.24,Coat_Weight=1,Coat_Roughness=.03)
    v=x.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=scale; x.l(x.obj(),v.inputs['Vector'])
    g=x.n('ShaderNodeNewGeometry'); sub=x.n('ShaderNodeVectorMath',operation='SUBTRACT'); x.l(v.outputs['Color'],sub.inputs[0]); sub.inputs[1].default_value=(.5,.5,.5)
    sc=x.n('ShaderNodeVectorMath',operation='SCALE'); x.l(sub.outputs[0],sc.inputs[0]); sc.inputs['Scale'].default_value=1.5
    ad=x.n('ShaderNodeVectorMath',operation='ADD'); x.l(g.outputs['Normal'],ad.inputs[0]); x.l(sc.outputs[0],ad.inputs[1])
    nm=x.n('ShaderNodeVectorMath',operation='NORMALIZE'); x.l(ad.outputs[0],nm.inputs[0]); x.l(nm.outputs[0],x.b.inputs['Normal'])
    sep=x.n('ShaderNodeSeparateColor'); x.l(v.outputs['Color'],sep.inputs[0]); x.l(x.ramp(sep.outputs[0],[(.1,dark),(.75,light),(1,(1,.32,.22) if light[0]>.9 and light[1]<.1 else tuple(min(1,c*1.25) for c in light))]),x.b.inputs['Base Color']); return x.m
def area(loc,target,size,power,col,sy=None):
    l=D.lights.new('a','AREA'); l.energy=power; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=D.objects.new('a',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def world(col,power):
    w=D.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=power
def image_mat(path,rough=.6,bump=.2,scale=(1,1,1),dark=1.0,spec=.4):
    x=N('img').set(Roughness=rough,Specular_IOR_Level=spec); t=x.n('ShaderNodeTexImage'); t.image=D.images.load(path); uv=x.n('ShaderNodeTexCoord'); mp=x.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; x.l(uv.outputs['UV'],mp.inputs[0]); x.l(mp.outputs[0],t.inputs[0])
    x.l(x.mix(1-dark,t.outputs[0],(0,0,0)),x.b.inputs['Base Color'])
    if bump: x.bump(t.outputs[0],bump,.03)
    return x.m
def plane(sx,sy,mat,loc=(0,0,0)):
    bpy.ops.mesh.primitive_plane_add(size=1); o=bpy.context.object; o.scale=(sx,sy,1); o.location=loc; o.data.materials.append(mat); return o
def render(path,w,h,samples,quality=92,alpha=False):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.cycles.samples=samples; s.render.film_transparent=alpha
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if alpha else 'RGB'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
