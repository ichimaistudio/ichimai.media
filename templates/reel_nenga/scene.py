import bpy, math, os, sys, time, pickle, numpy as np
from mathutils import Vector as V, Matrix
D='/root/nenga/'; exec(open(D+'anim.py').read()); GEO=pickle.load(open(D+'geo.pkl','rb'))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'
def img(n,cs='Non-Color'): i=bpy.data.images.load(D+'tex/'+n+'.png'); i.colorspace_settings.name=cs; return i
class NT:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
    def n(s,k,**a):
        q=s.t.nodes.new('ShaderNode'+k); [setattr(q,x,y) for x,y in a.items()]; return q
    def l(s,a,b): s.t.links.new(a,b)
    def math(s,op,a,b=None,c=None,cl=False):
        q=s.n('Math',operation=op,use_clamp=cl)
        for i,z in enumerate((a,b,c)):
            if z is None: continue
            if isinstance(z,(int,float)): q.inputs[i].default_value=z
            else: s.l(z,q.inputs[i])
        return q.outputs[0]
    def mix(s,f,a,b):
        q=s.n('Mix',data_type='RGBA'); 
        for i,z in((0,f),(6,a),(7,b)):
            if isinstance(z,(int,float,tuple)): q.inputs[i].default_value=z
            else: s.l(z,q.inputs[i])
        return q.outputs[2]
VAL={}
def paper(name,rim=False):
    N=NT(name); uv=N.n('UVMap',uv_map='UVMap'); mp=N.n('Mapping'); mp.inputs['Scale'].default_value=(1/2.2,)*3; mp.inputs['Rotation'].default_value=(0,0,.0); N.l(uv.outputs[0],mp.inputs[0])
    ic=N.n('TexImage'); ic.image=IC; N.l(mp.outputs[0],ic.inputs[0]); ih=N.n('TexImage'); ih.image=IH; N.l(mp.outputs[0],ih.inputs[0]); sx=N.n('SeparateXYZ'); N.l(uv.outputs[0],sx.inputs[0]); X,Vv=sx.outputs[0],sx.outputs[1]
    def tex(im,x0,y0,w,h):
        c=N.n('CombineXYZ'); N.l(N.math('DIVIDE',N.math('SUBTRACT',X,x0),w),c.inputs[0]); N.l(N.math('DIVIDE',N.math('SUBTRACT',Vv,y0),h),c.inputs[1]); q=N.n('TexImage',extension='CLIP'); q.image=im; N.l(c.outputs[0],q.inputs[0]); r=N.n('SeparateColor'); N.l(q.outputs[0],r.inputs[0]); return r.outputs
    def val(k,v): q=N.n('Value'); q.outputs[0].default_value=v; VAL.setdefault(k,[]).append(q); return q.outputs[0]
    fib=N.math('MULTIPLY',N.math('SUBTRACT',ih.outputs[0],.5),.22)
    a=tex(II,-1.1,0,2.2,5.0); am=N.math('MULTIPLY',N.math('MULTIPLY',N.math('SUBTRACT',N.math('ADD',val('ink',0),fib),a[0]),4.,cl=True),a[1],cl=True)
    col=N.mix(N.math('MULTIPLY',am,.90),ic.outputs[0],INDIGO)
    b=tex(IT,*TXT); tm=N.math('MULTIPLY',N.math('MULTIPLY',N.math('SUBTRACT',N.math('ADD',val('txt',0),N.math('MULTIPLY',fib,.35)),b[0]),16.,cl=True),b[1],cl=True)
    col=N.mix(N.math('MULTIPLY',tm,.988),col,(.005,.004,.006,1)); mu=N.n('Mix',data_type='RGBA',blend_type='MULTIPLY'); mu.inputs[0].default_value=1; N.l(ic.outputs[0],mu.inputs[6]); mu.inputs[7].default_value=SHU; g=N.n('NewGeometry')
    col0=col; col=N.mix(g.outputs['Backfacing'],col,mu.outputs[2]); dry=N.math('SUBTRACT',1.,N.math('MAXIMUM',tm,N.math('MULTIPLY',am,.6)))
    bp=N.n('Bump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=BUMP; N.l(ih.outputs[0],bp.inputs['Height'])
    p=N.n('BsdfPrincipled'); p.inputs['Roughness'].default_value=.80; N.l(N.math('MULTIPLY',dry,.20),p.inputs['Specular IOR Level']); N.l(N.math('MULTIPLY',dry,.10),p.inputs['Sheen Weight']); p.inputs['Sheen Roughness'].default_value=.5; N.l(col,p.inputs['Base Color']); N.l(bp.outputs[0],p.inputs['Normal'])
    tr=N.n('BsdfTranslucent'); N.l(bp.outputs[0],tr.inputs['Normal']); tc=N.n('Mix',data_type='RGBA',blend_type='MULTIPLY'); tc.inputs[0].default_value=1; N.l(col,tc.inputs[6]); tc.inputs[7].default_value=TRC; N.l(tc.outputs[2],tr.inputs[0]); ms=N.n('MixShader'); ms.inputs[0].default_value=TRW; N.l(p.outputs[0],ms.inputs[1]); N.l(tr.outputs[0],ms.inputs[2])
    q=tex(IG,-1.05,VW,2.1,2.1); gl=N.n('BsdfPrincipled'); gl.inputs['Base Color'].default_value=(.83,.50,.15,1); gl.inputs['Metallic'].default_value=1; gl.inputs['Roughness'].default_value=.34; b2=N.n('Bump'); b2.inputs['Distance'].default_value=BUMP*.8; N.l(ih.outputs[0],b2.inputs['Height']); N.l(b2.outputs[0],gl.inputs['Normal'])
    m2=N.n('MixShader'); N.l(N.math('MULTIPLY',q[0],N.math('SUBTRACT',1,g.outputs['Backfacing'])),m2.inputs[0]); N.l(ms.outputs[0],m2.inputs[1]); N.l(gl.outputs[0],m2.inputs[2]); o=N.n('OutputMaterial'); N.l(m2.outputs[0],o.inputs[0]); return N.m
SHU=(.60,.020,.007,1); INDIGO=(.010,.070,.235,1); TRC=(1.0,.78,.55,1); TRW=.16; BUMP=.0055; TXT=(-1.045,VW+.79,1.2,1.2)
IC=img('c','sRGB'); IH=img('h'); II=img('ink'); IT=img('txt'); IG=img('gold'); PAP=paper('paper')
R=NT('rim'); p=R.n('BsdfPrincipled'); p.inputs['Base Color'].default_value=(.86,.78,.64,1); p.inputs['Roughness'].default_value=.9; o=R.n('OutputMaterial'); R.l(p.outputs[0],o.inputs[0]); RIM=R.m
TH=.0052; OB={}
for k,g in GEO.items():
    v,f,bd=g['v'],g['f'],g['bd']; n=len(v); q=[np.c_[v,np.zeros(n)]]; F=[tuple(map(int,t)) for t in f]; mi=[0]*len(F)
    a=np.unique(bd); mp={int(j):i for i,j in enumerate(a)}; m=len(a); q+=[np.c_[v[a],np.full(m,TH/2)],np.c_[v[a],np.full(m,-TH/2)]]
    for i,j in bd: F.append((n+mp[int(i)],n+m+mp[int(i)],n+m+mp[int(j)],n+mp[int(j)])); mi.append(1)
    b=n+2*m
    for h in g['hair']:         # 毛羽は三角の断面の細い筋
        m_=len(h); w=.00075; 
        for i,pt in enumerate(h):
            r=w*(1-.75*i/(m_-1)); q.append(np.array([[pt[0]+r,pt[1],pt[2]-r*.6],[pt[0]-r*.5,pt[1]+r*.87,pt[2]-r*.6],[pt[0]-r*.5,pt[1]-r*.87,pt[2]+r]]))
        for i in range(m_-1):
            for j in range(3): F.append((b+i*3+j,b+i*3+(j+1)%3,b+i*3+3+(j+1)%3,b+i*3+3+j)); mi.append(1)
        b+=3*m_
    q=np.vstack(q); me=bpy.data.meshes.new(k); me.from_pydata([tuple(p) for p in q],[],F); me.materials.append(PAP); me.materials.append(RIM); me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[k!='F' or x==1 for x in mi])
    if k=='F':                  # ひだの稜は角のまま。面の中はなめらか
        c=v[f].mean(1); an=np.arctan2(c[:,0]-PKX,1.02-(c[:,1]-VF)); ids=np.digitize(an,RID); E={}
        for t,i in zip(f,ids):
            for a_ in range(3): E.setdefault(tuple(sorted((int(t[a_]),int(t[(a_+1)%3])))),set()).add(int(i))
        me.polygons.foreach_set('use_smooth',[True]*len(F)); sh=np.zeros(len(me.edges),bool); ev=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',ev)
        for i,(x,y) in enumerate(ev.reshape(-1,2)): sh[i]=len(E.get((min(x,y),max(x,y)),()))>1
        at=me.attributes.new('sharp_edge','BOOLEAN','EDGE'); at.data.foreach_set('value',sh)
    ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',ix); me.uv_layers.new(name='UVMap').data.foreach_set('uv',q[ix][:,:2].astype(np.float32).ravel()); me.update(); ob=bpy.data.objects.new(k,me); S.collection.objects.link(ob); OB[k]=(ob,q)
# ひつじの毛（細い紙の帯の渦）と、金の切箔を散らした角
import sheep
def curlmat(name,gold):
    N=NT(name); uv=N.n('UVMap',uv_map='UVMap'); mp=N.n('Mapping'); mp.inputs['Scale'].default_value=(1/2.2,)*3; N.l(uv.outputs[0],mp.inputs[0]); ic=N.n('TexImage'); ic.image=IC; N.l(mp.outputs[0],ic.inputs[0]); ih=N.n('TexImage'); ih.image=IH; N.l(mp.outputs[0],ih.inputs[0])
    bp=N.n('Bump'); bp.inputs['Distance'].default_value=BUMP*.7; N.l(ih.outputs[0],bp.inputs['Height']); col=N.mix(.55,ic.outputs[0],(.93,.90,.83,1))
    p=N.n('BsdfPrincipled'); p.inputs['Roughness'].default_value=.8; p.inputs['Specular IOR Level'].default_value=.2; N.l(col,p.inputs['Base Color']); N.l(bp.outputs[0],p.inputs['Normal']); tr=N.n('BsdfTranslucent'); tr.inputs[0].default_value=(.86,.66,.42,1); ms=N.n('MixShader'); ms.inputs[0].default_value=.18; N.l(p.outputs[0],ms.inputs[1]); N.l(tr.outputs[0],ms.inputs[2]); s=ms.outputs[0]
    if gold:
        gl=N.n('BsdfPrincipled'); gl.inputs['Base Color'].default_value=(.83,.50,.15,1); gl.inputs['Metallic'].default_value=1; gl.inputs['Roughness'].default_value=.36; N.l(bp.outputs[0],gl.inputs['Normal'])
        vo=N.n('TexVoronoi'); vo.inputs['Scale'].default_value=GOLDS; N.l(uv.outputs[0],vo.inputs[0]); sc=N.n('SeparateColor'); N.l(vo.outputs['Color'],sc.inputs[0]); k=N.math('LESS_THAN',sc.outputs[0],GOLDF); m2=N.n('MixShader'); N.l(k,m2.inputs[0]); N.l(s,m2.inputs[1]); N.l(gl.outputs[0],m2.inputs[2]); s=m2.outputs[0]
    o=N.n('OutputMaterial'); N.l(s,o.inputs[0]); return N.m
GOLDS=70.; GOLDF=.80
def addS(k,P,F,mat):
    q=np.c_[P[:,0]+SX,P[:,1]+VS,P[:,2]]; me=bpy.data.meshes.new(k); me.from_pydata([tuple(p) for p in q],[],F); me.materials.append(mat); me.polygons.foreach_set('use_smooth',[k=='Sh']*len(F)); ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',ix); me.uv_layers.new(name='UVMap').data.foreach_set('uv',q[ix][:,:2].astype(np.float32).ravel()); me.update(); ob=bpy.data.objects.new(k,me); S.collection.objects.link(ob); OB[k]=(ob,q)
addS('Sw',*sheep.curls(),curlmat('curl',False)); addS('Sh',*sheep.horn(),curlmat('horn',True))
# 机：黒く染めた木
W_=NT('desk'); tc=W_.n('TexCoord'); mp=W_.n('Mapping'); mp.inputs['Scale'].default_value=(.35,6.,1); W_.l(tc.outputs['Object'],mp.inputs[0])
n1=W_.n('TexNoise'); n1.inputs['Scale'].default_value=1.6; n1.inputs['Detail'].default_value=7; n1.inputs['Distortion'].default_value=.5; W_.l(mp.outputs[0],n1.inputs[0]); mp2=W_.n('Mapping'); mp2.inputs['Scale'].default_value=(1.6,60,1); W_.l(tc.outputs['Object'],mp2.inputs[0]); n2=W_.n('TexNoise'); n2.inputs['Scale'].default_value=2.2; n2.inputs['Detail'].default_value=4; W_.l(mp2.outputs[0],n2.inputs[0])
hh=W_.math('ADD',W_.math('MULTIPLY',n1.outputs[0],1.12),W_.math('MULTIPLY',n2.outputs[0],.10)); cr=W_.n('ValToRGB'); cr.color_ramp.elements[0].position=.42; cr.color_ramp.elements[0].color=(.0022,.0024,.0040,1); cr.color_ramp.elements[1].position=.86; cr.color_ramp.elements[1].color=(.013,.011,.012,1); W_.l(hh,cr.inputs[0])
p=W_.n('BsdfPrincipled'); W_.l(cr.outputs[0],p.inputs['Base Color']); p.inputs['Specular IOR Level'].default_value=.45; W_.l(W_.math('ADD',W_.math('MULTIPLY',n1.outputs[0],.14),.10),p.inputs['Roughness']); b=W_.n('Bump'); b.inputs['Distance'].default_value=.0022; b.inputs['Strength'].default_value=.4; W_.l(hh,b.inputs['Height']); W_.l(b.outputs[0],p.inputs['Normal']); o=W_.n('OutputMaterial'); W_.l(p.outputs[0],o.inputs[0])
me=bpy.data.meshes.new('desk'); me.from_pydata([(-60,-40,0),(60,-40,0),(60,60,0),(-60,60,0)],[],[(0,1,2,3)]); me.materials.append(W_.m); S.collection.objects.link(bpy.data.objects.new('desk',me))
def light(n,k,e,c,size=1.,loc=(0,0,0),to=None):
    l=bpy.data.lights.new(n,k); l.energy=e; l.color=c
    if k=='AREA': l.shape='RECTANGLE'; l.size,l.size_y=size
    if k=='SUN': l.angle=size
    o=bpy.data.objects.new(n,l); o.location=loc; S.collection.objects.link(o)
    if to is not None: o.rotation_euler=(V(loc)-V(to)).to_track_quat('Z','Y').to_euler()
    return o
B_=NT('dawn'); tc=B_.n('TexCoord'); sx=B_.n('SeparateXYZ'); B_.l(tc.outputs['Object'],sx.inputs[0]); r=B_.n('ValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(1.25,.60,.32,1); e[1].position=1; e[1].color=(.004,.008,.022,1)
for p_,c_ in((.035,(.62,.34,.28,1)),(.085,(.16,.14,.21,1)),(.17,(.034,.050,.115,1)),(.5,(.011,.021,.060,1))): q=e.new(p_); q.color=c_
B_.l(B_.math('DIVIDE',sx.outputs[2],22.),r.inputs[0]); em=B_.n('Emission'); B_.l(r.outputs[0],em.inputs[0]); em.inputs[1].default_value=.55; o=B_.n('OutputMaterial'); B_.l(em.outputs[0],o.inputs[0])
me=bpy.data.meshes.new('dawn'); me.from_pydata([(-60,30,-1),(60,30,-1),(60,30,50),(-60,30,50)],[],[(0,1,2,3)]); me.materials.append(B_.m); DW=bpy.data.objects.new('dawn',me); S.collection.objects.link(DW); DW.visible_shadow=False
G_=NT('glow'); tc=G_.n('TexCoord'); sx=G_.n('SeparateXYZ'); G_.l(tc.outputs['Object'],sx.inputs[0]); em=G_.n('Emission'); r=G_.n('ValToRGB'); r.color_ramp.elements[0].position=.45; r.color_ramp.elements[0].color=(1.,.36,.10,1); r.color_ramp.elements[1].position=1; r.color_ramp.elements[1].color=(1.,.62,.22,1); G_.l(G_.math('DIVIDE',sx.outputs[2],1.9),r.inputs[0]); G_.l(r.outputs[0],em.inputs[0]); o=G_.n('OutputMaterial'); G_.l(em.outputs[0],o.inputs[0])
me=bpy.data.meshes.new('glow'); me.from_pydata([(-.99,.42,.5),(.99,.42,.5),(.99,.42,1.93),(-.99,.42,1.93)],[],[(0,1,2,3)]); me.materials.append(G_.m); GLW=bpy.data.objects.new('glow',me); S.collection.objects.link(GLW); GLW.visible_glossy=GLW.visible_shadow=False
me=bpy.data.meshes.new('gobo'); me.from_pydata([(-40,0,-40),(0,0,-40),(0,0,40),(-40,0,40)],[],[(0,1,2,3)]); GB=bpy.data.objects.new('gobo',me); S.collection.objects.link(GB); GB.visible_camera=GB.visible_glossy=GB.visible_diffuse=False
SUNL=light('sun','SUN',SUNE,(1,.80,.56),math.radians(1.1)) if (SUNE:=11.) else None
SKYL=light('sky','AREA',620,(.50,.68,1.),(9,7),(5,-3,10),(0,-1,0)); SKYL.visible_camera=False       # 窓の空の、青い光（右上から）
RIML=light('rim','AREA',150,(1.,.62,.36),(6,2.),(-1.,7.,3.2),(0,0,.6)); RIML.visible_camera=RIML.visible_glossy=False   # うしろから、紙をほんのり透かす
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.45,.80,1); w.node_tree.nodes['Background'].inputs[1].default_value=.10
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cd=cam.data; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_start=.01; cd.dof.use_dof=True
def camset(t):
    x,y,z,a,b,c,mm,fy,fn=camv(t); P=V((x,y,z)); Q=V((a,b,c)); d=(Q-P).normalized(); cam.location=P; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(P-Q).to_track_quat('Z','Y'); cd.lens=mm; cd.dof.focus_distance=max(.05,(V((a,fy,c))-P).dot(d)); cd.dof.aperture_fstop=fn/100*1.0*10      # dm 単位なので、ぼけの大きさを合わせる
def sunset_(t):
    az,el=map(math.radians,sunv(t)); d=V((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el))); SUNL.rotation_mode='QUATERNION'; SUNL.rotation_quaternion=d.to_track_quat('Z','Y'); q=d.to_track_quat('Y','Z'); GB.rotation_mode='QUATERNION'; GB.rotation_quaternion=q; GB.location=V((-.35,-1.6,0))+d*9+(q@V((1,0,0)))*GBX(t)
GBX=lambda t:float(.16-1.0*ss(-.1,.5,t)-6*ss(.35,1.6,t))
GLO=2.2
INKT=lambda t:float(-.12+.44*ss(.45,1.75,t)+1.05*ss(2.35,4.5,t)); TXTT=lambda t:float(-.10+1.25*ss(4.9,6.5,t)**.9)
def vals(t):
    u=float(ss(.3,2.6,t)); SKYL.data.energy=620*(.50+.50*u); SUNL.data.color=(1,.70+.10*u,.40+.16*u); SUNL.data.energy=SUNE*(1.25-.25*u); w.node_tree.nodes['Background'].inputs[1].default_value=.05+.05*u
    GLW.hide_render=t<3.38; em.inputs[1].default_value=GLO*float(ss(3.38,4.3,t))
    for q in VAL['ink']: q.outputs[0].default_value=INKT(t)
    for q in VAL['txt']: q.outputs[0].default_value=TXTT(t)
SHT=.24
def setf(t,mb=True):
    for k,(ob,q) in OB.items():
        me=ob.data
        if me.shape_keys: ob.shape_key_clear()
        if not mb: me.vertices.foreach_set('co',world(k,q,t).astype(np.float32).ravel()); me.update(); continue
        a=world(k,q,t-SHT/FPS); b=world(k,q,t+SHT/FPS)
        if np.abs(a-b).max()<2e-5: me.vertices.foreach_set('co',((a+b)/2).astype(np.float32).ravel()); me.update(); continue
        me.vertices.foreach_set('co',a.astype(np.float32).ravel()); me.update(); ob.shape_key_add(name='Basis'); kb=ob.shape_key_add(name='b'); kb.data.foreach_set('co',b.astype(np.float32).ravel()); kb.value=0; kb.keyframe_insert('value',frame=10); kb.value=1; kb.keyframe_insert('value',frame=11); lin(me.shape_keys)
    sunset_(t); vals(t); S.render.use_motion_blur=mb; S.render.motion_blur_shutter=1.; S.render.motion_blur_position='START'
    if mb:
        cam.animation_data_clear(); cd.animation_data_clear(); 
        for f,dt in((10,-SHT),(11,SHT)):
            camset(t+dt/FPS); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f)
        lin(cam); camset_dof(t); S.frame_set(10)
    else: cam.animation_data_clear(); camset(t)
def camset_dof(t):
    x,y,z,a,b,c,mm,fy,fn=camv(t); P=V((x,y,z)); Q=V((a,b,c)); d=(Q-P).normalized(); cd.dof.focus_distance=max(.05,(V((a,fy,c))-P).dot(d)); cd.dof.aperture_fstop=fn*.1
def lin(o):
    for lay in o.animation_data.action.layers:
        for s in lay.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
def render(path,spp=8,pct=100,thr=.04,size=(1080,1920),bounce=4):
    r=S.render; r.resolution_x,r.resolution_y=size; r.resolution_percentage=pct; r.use_persistent_data=True; C.samples=spp; C.use_adaptive_sampling=thr>0; C.adaptive_threshold=thr; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_input_passes='RGB_ALBEDO_NORMAL'; C.denoising_prefilter='FAST'
    C.max_bounces=bounce+1; C.diffuse_bounces=bounce; C.glossy_bounces=2; C.transmission_bounces=3; C.sample_clamp_indirect=4; C.caustics_reflective=False; C.caustics_refractive=False
    r.filepath=path; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='ZIP'; bpy.ops.render.render(write_still=True)
