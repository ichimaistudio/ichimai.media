# 柱と梁が組み合わさるところ（架空の工務店・木取舎）。x=右 y=奥 z=高さ、1=柱の太さ（約12cm）
import bpy,bmesh,math,os,random,time,sys,numpy as np
from mathutils import Vector as V,Matrix,Euler
sys.path.insert(0,'/root/kigumi');D='/root/kigumi/'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';C=S.cycles;C.shading_system=True;C.device='CPU'
COL={}
def coll(n):
    if n not in COL:COL[n]=bpy.data.collections.new(n);S.collection.children.link(COL[n])
    return COL[n]
def newmat(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');b=nt.nodes.new('ShaderNodeBsdfPrincipled');nt.links.new(b.outputs[0],o.inputs[0]);return m,nt,b
RZ={'x':((0,0,math.pi/2),(1,0,0)),'z':((-math.pi/2,0,0),(0,0,1)),'y':((0,0,0),(0,1,0))}
def img(n,cs='Non-Color'):
    i=bpy.data.images.load(D+'tex/'+n+'.png');i.colorspace_settings.name=cs;return i
def wood(name,axis,off=(0,0,0),inks=(),bump=.30,**kw):
    m,nt,b=newmat(name);N=nt.nodes;L=nt.links
    s=N.new('ShaderNodeScript');s.mode='EXTERNAL';s.filepath=D+'hinoki.osl';s.update()
    tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs[1].default_value=off;mp.inputs[2].default_value=RZ[axis][0];L.new(tc.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],s.inputs['P0'])
    s.inputs['AX'].default_value=RZ[axis][1]
    for k,v in kw.items():s.inputs[k].default_value=v
    col=s.outputs['Col']
    if inks:
        sp=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sp.inputs[0]);g=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Normal'],g.inputs[0])
    def ma(op,a,b=None,c=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None:continue
            if isinstance(v,(int,float)):q.inputs[i].default_value=v
            else:L.new(v,q.inputs[i])
        return q.outputs[0]
    for im,(nax,sg),(ua,us,uo),(va,vs,vo) in inks:   # 墨の絵：どの面に、よこ＝ua*us+uo、たて＝va*vs+vo
        cb=N.new('ShaderNodeCombineXYZ');L.new(ma('MULTIPLY_ADD',sp.outputs[ua],us,uo),cb.inputs[0]);L.new(ma('MULTIPLY_ADD',sp.outputs[va],vs,vo),cb.inputs[1])
        t=N.new('ShaderNodeTexImage');t.image=img(im);t.extension='CLIP';t.interpolation='Cubic';L.new(cb.outputs[0],t.inputs[0])
        f=ma('MULTIPLY',ma('MULTIPLY',t.outputs[0],ma('GREATER_THAN',ma('MULTIPLY',g.outputs[nax],sg),.9)),.80)
        mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(f,mx.inputs[0]);L.new(col,mx.inputs[6]);mx.inputs[7].default_value=(.030,.030,.036,1);col=mx.outputs[2]
    L.new(col,b.inputs['Base Color']);L.new(s.outputs['Rough'],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.0045;L.new(s.outputs['H'],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Specular IOR Level'].default_value=.38;return m
def plaster(name,t,scale,tint,bump,dist,rough=.92,flat=.0,base=(.40,.34,.28)):
    m,nt,b=newmat(name);N=nt.nodes;L=nt.links
    g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeVectorMath');mp.operation='SCALE';mp.inputs['Scale'].default_value=1/scale;L.new(g.outputs['Position'],mp.inputs[0])
    def T(k):
        i=N.new('ShaderNodeTexImage');i.image=img(k);i.projection='BOX';i.projection_blend=.3;i.interpolation='Cubic';L.new(mp.outputs[0],i.inputs[0]);return i.outputs[0]
    hs=N.new('ShaderNodeMix');hs.data_type='RGBA';hs.inputs[0].default_value=flat;L.new(T(t+'_c'),hs.inputs[6]);hs.inputs[7].default_value=(*base,1)
    mu=N.new('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;L.new(hs.outputs[2],mu.inputs[6]);mu.inputs[7].default_value=(*tint,1);L.new(mu.outputs[2],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=dist;L.new(T(t+'_h'),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=.25;return m
WALL=globals().get('WALL',(.17,.33,.42))
M=dict(
 post=wood('post','z',HR=1.55,PX=-.75,PZ=1.15,off=(0,3.1,0),KY=1.75,KA=-2.05,KR=.075,TILT=.02,inks=[('ink_post',(0,-1),(1,-1,.5),(2,.125,.5))]),
 beam=wood('beam','x',HR=.6,PX=.35,PZ=-1.75,off=(0,7.3,0),TILT=.045,tone=.03,KY=11.35,KA=1.75,KR=.055,inks=[('ink_top',(2,1),(0,.125,0),(1,1,.5))]),
 joist=wood('joist','y',HR=.5,PX=.9,PZ=-1.5,off=(1.3,2.2,.2),TILT=-.03),
 top=wood('top','x',HR=1.4,PX=.6,PZ=1.6,off=(0,-5.,.1),TILT=.03,tone=-.02),
 key=wood('key','z',HR=9,PX=.8,PZ=.9,off=(.4,.9,.2),tone=-.42,FREQ=44,bump=.2),
 wall=plaster('wall','pl',9.,WALL,.9,.045,flat=.55,base=(.36,.36,.36)))
P={}
def finish(o,mat,col,bev,seg):
    coll(col).objects.link(o);o.data.materials.clear();o.data.materials.append(M[mat])
    if bev:
        md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=seg;md.limit_method='ANGLE';md.angle_limit=math.radians(28);o.modifiers.new('n','WEIGHTED_NORMAL')
        for p in o.data.polygons:p.use_smooth=True
    P[o.name]=o;return o
def ex(poly,a,b,ax):    # poly を ax 方向に a〜b まで押し出した塊
    bm=bmesh.new();f=dict(x=lambda p,t:(t,p[0],p[1]),y=lambda p,t:(p[0],t,p[1]),z=lambda p,t:(p[0],p[1],t))[ax]
    A=[bm.verts.new(f(p,a)) for p in poly];B=[bm.verts.new(f(p,b)) for p in poly];n=len(poly);bm.faces.new(A);bm.faces.new(B[::-1])
    for i in range(n):bm.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('t',me);S.collection.objects.link(o);return o
def bx(x0,x1,y0,y1,z0,z1):return ex([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,'z')
def solid(name,base,ops,mat,col='wood',bev=.012,seg=2):
    for op,t in ops:
        md=base.modifiers.new('x','BOOLEAN');md.operation=op;md.object=t;md.solver='EXACT'
    dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(base.evaluated_get(dg))
    for o in [base]+[t for _,t in ops]:bpy.data.objects.remove(o)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.dissolve_limit(bm,angle_limit=.01,verts=bm.verts,edges=bm.edges);bm.to_mesh(me);bm.free()
    return finish(bpy.data.objects.new(name,me),mat,col,bev,seg)
g=.004
# 柱：角の面取り、通しのほぞ穴、梁の胴を受ける浅い掘り込み、頭のほぞ
c=.045;q=.5;ZT=2.75
oct_=[(-q+c,-q),(q-c,-q),(q,-q+c),(q,q-c),(q-c,q),(-q+c,q),(-q,q-c),(-q,-q+c)]
GY=.44;GZ0,GZ1=-1.05,.60;TY=.27;TZ0,TZ1=-.55,.15
solid('post',ex(oct_,-9,ZT,'z'),[('DIFFERENCE',bx(-.8,.8,-TY-g,TY+g,TZ0-g,TZ1+g)),('DIFFERENCE',bx(.40,.9,-GY-g,GY+g,GZ0-g,GZ1+g)),('UNION',bx(-.34,.34,-.13,.13,ZT-.05,ZT+.95))],'post',bev=.006)
# 梁：先がほぞになって柱を抜ける。先に栓の穴、うしろ側に蟻（あり）の受け
JX=2.05;JW=.42;ax0,ax1=.20,.32;AY=-.10
dov=lambda e:[(JX-ax0-e,GY+.05),(JX+ax0+e,GY+.05),(JX+ax0+e,GY),(JX+ax1+e,AY-e),(JX-ax1-e,AY-e),(JX-ax0-e,GY)]
KX0,KX1=-.735,-.515
solid('beam',bx(.41,11,-GY,GY,GZ0,GZ1),[('UNION',bx(-1.22,.45,-TY,TY,TZ0,TZ1)),('DIFFERENCE',bx(KX0-.03,-.47,-.115,.115,-2,2)),('DIFFERENCE',ex(dov(g),-.12,2,'z'))],'beam',bev=.006)
# 小梁：蟻の形の先を、上から落とす
solid('joist',bx(JX-JW,JX+JW,GY+g,9,-.42,GZ1),[('UNION',ex(dov(-g),-.115,GZ1,'z'))],'joist',bev=.006)
# 上の桁
KZ0,KZ1=ZT+g,ZT+1.55
solid('top',bx(-9,11,-.46,.46,KZ0,KZ1),[('DIFFERENCE',bx(-.35,.35,-.137,.137,ZT-1,ZT+.97)),('DIFFERENCE',ex([(-.17+.075*math.cos(a),ZT+.5+.075*math.sin(a)) for a in np.linspace(0,2*math.pi,33)[:-1]],-1,1,'y')),('DIFFERENCE',ex([(.17+.075*math.cos(a),ZT+.5+.075*math.sin(a)) for a in np.linspace(0,2*math.pi,33)[:-1]],-1,1,'y'))],'top',bev=.007)
# 栓（くさび形。上が広い）
kx=KX0
solid('key',ex([(KX0+.075,-1.0),(-.5-.004,-1.0),(-.5-.004,.62),(KX0-.0,.62)],-.105,.105,'y'),[],'key',bev=.012,seg=3)
for i,x in enumerate((-.17,.17)):
    o=ex([(x+.071*math.cos(a),ZT+.5+.071*math.sin(a)) for a in np.linspace(0,2*math.pi,33)[:-1]],-.485,.45,'y');solid(f'peg{i}',o,[],'key',bev=.012,seg=2)
# 壁
WY=5.2
bm=bmesh.new();bm.faces.new([bm.verts.new(p) for p in((-30,WY,-20),(40,WY,-20),(40,WY,30),(-30,WY,30))]);me=bpy.data.meshes.new('wall');bm.to_mesh(me);bm.free();finish(bpy.data.objects.new('wall',me),'wall','set',0,0)
# カメラ
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam;cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=24;cam.data.dof.use_dof=True;cam.data.clip_start=.02;cam.data.clip_end=200
def cams(loc,tgt,lens,fst=5.6,foc=None):
    cam.location=loc;q=V(tgt)-V(loc);cam.rotation_euler=q.to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;cam.data.dof.aperture_fstop=fst;cam.data.dof.focus_distance=foc or q.length
# 光：窓からの日差し（桟の影つき）と、部屋の青いやわらかい光
sd=bpy.data.lights.new('sun','SUN');sun=bpy.data.objects.new('sun',sd);coll('light').objects.link(sun)
def sunset(az,el,e=6.,c=(1,.80,.56),ang=.9):   # az：手前(-y)から左(-x)へ何度、el：高さ
    a,b=math.radians(az),math.radians(el);d=V((-math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)));sun.rotation_euler=d.to_track_quat('Z','Y').to_euler();sd.energy=e;sd.color=c;sd.angle=math.radians(ang);return d
def area(n,loc,tgt,size,e,c,sy=None):
    d=bpy.data.lights.new(n,'AREA');d.energy=e;d.color=c;d.size=size
    if sy:d.shape='RECTANGLE';d.size_y=sy
    o=bpy.data.objects.new(n,d);coll('light').objects.link(o);o.location=loc;o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;return o
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.50,.68,1,1);bg.inputs[1].default_value=globals().get('SKY',.26)
def render(path,spp=8,pct=100,thr=.04,exr=True):
    r=S.render;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=pct;r.use_persistent_data=True
    C.samples=spp;C.use_adaptive_sampling=thr>0;C.adaptive_threshold=thr;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.denoising_input_passes='RGB_ALBEDO_NORMAL';C.denoising_prefilter='FAST'
    C.max_bounces=3;C.diffuse_bounces=2;C.glossy_bounces=2;C.sample_clamp_indirect=4;C.caustics_reflective=False;C.caustics_refractive=False;C.use_light_tree=False
    r.filepath=path;r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.image_settings.exr_codec='ZIP'
    bpy.ops.render.render(write_still=True)
