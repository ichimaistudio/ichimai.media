# 小さな店の入口（架空）。単位 m。x=横 y=奥（手前がマイナス） z=高さ。壁の面が y=0
import bpy, bmesh, math, numpy as np, cv2, os, random, time
from mathutils import Vector, Matrix
D='/root/kado/'; V=Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'
COL={}
def coll(n):
    if n not in COL:
        c=bpy.data.collections.new(n); S.collection.children.link(c); COL[n]=c
    return COL[n]
def link(o,c): coll(c).objects.link(o); return o
def img(n,cs='Non-Color'):
    k=n+cs
    if k in bpy.data.images: return bpy.data.images[k]
    i=bpy.data.images.load(D+'tex/'+n+'.png'); i.name=k; i.colorspace_settings.name=cs; return i
M={}
WETN=[]; DUST=[]; GD=[]   # 雪がうっすら積もる材質（値の節点）
def mat(name,tex=None,scale=4.4,rough=.9,bump=.5,dist=.004,spec=.3,mode='BOX',tint=(1,1,1),gain=1.,rtex=None,var=0,offs=(0,0,0),col=None,metal=0,dust=False,gdust=0,wet=0,rot=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear()
    out=N.new('ShaderNodeOutputMaterial'); b=N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0],out.inputs[0])
    b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Metallic'].default_value=metal
    geo=N.new('ShaderNodeNewGeometry')
    if tex:
        if mode=='UV': v=N.new('ShaderNodeUVMap').outputs[0]
        else:
            mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/scale,)*3; mp.inputs['Location'].default_value=offs
            if rot: mp.inputs['Rotation'].default_value=rot
            L.new(geo.outputs['Position'],mp.inputs[0]); v=mp.outputs[0]
            if var:   # 物ごとに模様の場所をずらす
                oi=N.new('ShaderNodeObjectInfo'); av=N.new('ShaderNodeVectorMath'); av.operation='ADD'; L.new(v,av.inputs[0]); L.new(oi.outputs['Random'],av.inputs[1]); v=av.outputs[0]
        def T(n):
            t=N.new('ShaderNodeTexImage'); t.image=img(n); t.interpolation='Cubic'
            if mode=='BOX': t.projection='BOX'; t.projection_blend=.15
            L.new(v,t.inputs[0]); return t
        c=T(tex+'_c'); mx=N.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; mx.inputs[1].default_value=[x*gain for x in tint]; L.new(c.outputs[0],mx.inputs[0]); src=mx.outputs[0]
        if var:
            oi=N.new('ShaderNodeObjectInfo'); mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=1-var; mr.inputs[4].default_value=1+var
            L.new(oi.outputs['Random'],mr.inputs[0]); m2=N.new('ShaderNodeVectorMath'); m2.operation='SCALE'; L.new(src,m2.inputs[0]); L.new(mr.outputs[0],m2.inputs['Scale']); src=m2.outputs[0]
        h=T(tex+'_h'); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist
        L.new(h.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
        if rtex:
            r=T(rtex)
            if wet:   # 打ち水のあと：濡れてつやの出た所と、乾きかけた所
                nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.5; nz.inputs['Detail'].default_value=5; L.new(geo.outputs['Position'],nz.inputs['Vector'])
                mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.42; mr.inputs[2].default_value=.62; mr.inputs[3].default_value=.26; mr.inputs[4].default_value=.80; L.new(nz.outputs[0],mr.inputs[0])
                mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; L.new(r.outputs[0],mm.inputs[0]); L.new(mr.outputs[0],mm.inputs[1]); L.new(mm.outputs[0],b.inputs['Roughness'])
                sc=N.new('ShaderNodeVectorMath'); sc.operation='SCALE'; mr2=N.new('ShaderNodeMapRange'); mr2.inputs[1].default_value=.42; mr2.inputs[2].default_value=.62; mr2.inputs[3].default_value=.62; mr2.inputs[4].default_value=1.1; L.new(nz.outputs[0],mr2.inputs[0]); L.new(src,sc.inputs[0]); L.new(mr2.outputs[0],sc.inputs['Scale']); src=sc.outputs[0]; mr3=N.new('ShaderNodeMapRange'); mr3.inputs[1].default_value=.40; mr3.inputs[2].default_value=.60; mr3.inputs[3].default_value=1; mr3.inputs[4].default_value=.05; L.new(nz.outputs[0],mr3.inputs[0]); L.new(mr3.outputs[0],b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value=.11; b.inputs['Coat IOR'].default_value=1.5; WETN.append(b)
                n9=N.new('ShaderNodeTexNoise'); n9.inputs['Scale'].default_value=9; n9.inputs['Detail'].default_value=3; L.new(geo.outputs['Position'],n9.inputs['Vector']); b9=N.new('ShaderNodeBump'); b9.inputs['Strength'].default_value=.5; b9.inputs['Distance'].default_value=.004; L.new(n9.outputs[0],b9.inputs['Height']); L.new(b9.outputs[0],b.inputs['Coat Normal'])
            else: L.new(r.outputs[0],b.inputs['Roughness'])
        L.new(src,b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*(col or (.5,.5,.5)),1); src=None
    if dust:
        sx=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'],sx.inputs[0]); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=26; nz.inputs['Detail'].default_value=4; L.new(geo.outputs['Position'],nz.inputs['Vector'])
        a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=1.3; a.inputs[2].default_value=-.9; L.new(nz.outputs[0],a.inputs[0])
        s=N.new('ShaderNodeMath'); L.new(a.outputs[0],s.inputs[0]); L.new(sx.outputs[2],s.inputs[1])
        u=N.new('ShaderNodeValue'); u.outputs[0].default_value=0; DUST.append(u)
        s2=N.new('ShaderNodeMath'); L.new(s.outputs[0],s2.inputs[0]); L.new(u.outputs[0],s2.inputs[1]); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.95; mr.inputs[2].default_value=1.15; L.new(s2.outputs[0],mr.inputs[0])
        mi=N.new('ShaderNodeMix'); mi.data_type='RGBA'; L.new(mr.outputs[0],mi.inputs[0]); mi.inputs[7].default_value=(.80,.82,.85,1)
        if src: L.new(src,mi.inputs[6])
        else: mi.inputs[6].default_value=(*(col or (.5,.5,.5)),1)
        L.new(mi.outputs[2],b.inputs['Base Color'])
    if gdust:   # 地面と屋根：石の上にうっすら白くなってから積もる
        nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=7; nz.inputs['Detail'].default_value=9; nz.inputs['Roughness'].default_value=.72; L.new(geo.outputs['Position'],nz.inputs['Vector'])
        sx=N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Position'],sx.inputs[0]); my=N.new('ShaderNodeMapRange'); my.inputs[1].default_value=-.72 if gdust==1 else 9; my.inputs[2].default_value=-1.25 if gdust==1 else 10; my.inputs[3].default_value=-.75 if gdust==1 else 0; my.inputs[4].default_value=0; L.new(sx.outputs[1],my.inputs[0])
        u=N.new('ShaderNodeValue'); u.outputs[0].default_value=0; GD.append(u); a=N.new('ShaderNodeMath'); L.new(nz.outputs[0],a.inputs[0]); L.new(my.outputs[0],a.inputs[1]); a2=N.new('ShaderNodeMath'); L.new(a.outputs[0],a2.inputs[0]); L.new(u.outputs[0],a2.inputs[1])
        mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.80; mr.inputs[2].default_value=1.02; L.new(a2.outputs[0],mr.inputs[0]); mi=N.new('ShaderNodeMix'); mi.data_type='RGBA'; L.new(mr.outputs[0],mi.inputs[0]); L.new(src,mi.inputs[6]); mi.inputs[7].default_value=(.76,.78,.82,1); L.new(mi.outputs[2],b.inputs['Base Color'])
        iv=N.new('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1; L.new(mr.outputs[0],iv.inputs[1])
        for nm in('Coat Weight','Specular IOR Level'):
            k=b.inputs[nm]; mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(iv.outputs[0],mu.inputs[0])
            if k.is_linked: L.new(k.links[0].from_socket,mu.inputs[1])
            else: mu.inputs[1].default_value=k.default_value
            L.new(mu.outputs[0],k)
    M[name]=m; return m
mat('plaster','pl',rough=.95,bump=.9,dist=.007,spec=.12,tint=(1.02,1.0,.98),gain=1.02)
mat('stone','st',scale=2.6,rough=.6,bump=.9,dist=.010,spec=.5,rtex='st_r',var=.38,gain=1.7,wet=1,gdust=1)
mat('kutsu','st',scale=2.,rough=.6,bump=.9,dist=.008,spec=.4,rtex='st_r',gain=2.3,tint=(1.03,1,.96),wet=1)
mat('joint','st',scale=.8,rough=.9,bump=1,dist=.01,spec=.2,gain=1.5,gdust=1)
mat('wood','wd',rough=.55,bump=.6,dist=.0018,spec=.35,mode='UV',var=.20,gain=.50,tint=(.98,.95,.95))
mat('woodD','wd',rough=.62,bump=.8,dist=.0022,spec=.30,mode='UV',var=.22,gain=.30,tint=(.95,.98,1.05))
mat('woodL','wd',rough=.5,bump=.5,dist=.0014,spec=.35,mode='UV',var=.12,gain=.78,tint=(1.0,.95,.88))
mat('iron',col=(.03,.028,.027),rough=.5,metal=.6); mat('dark',col=(.012,.010,.009),rough=.8)
mat('copper','mo',scale=1.6,rough=.42,bump=.3,dist=.002,spec=.5,tint=(.50,.40,.33),gain=.75,gdust=2)
mat('copperG','mo',scale=1.6,rough=.42,bump=.3,dist=.002,spec=.5,tint=(.50,.40,.33),gain=.75)
mat('straw','wd',scale=.35,rough=.85,bump=1,dist=.004,spec=.15,gain=1.55,tint=(1.0,1.18,1.05),dust=True,rot=(0,math.pi/2,0))
mat('rope','wd',scale=.3,rough=.85,bump=1,dist=.003,spec=.15,gain=1.9,tint=(1.0,1.1,.95))
mat('washi',col=(.80,.77,.70),rough=.9)
# 竹：青竹。節のそばは白く粉をふく
m=mat('bamboo',col=(.10,.17,.045),rough=.34,spec=.45,dust=False); 
def bamboo_mat():
    nt=M['bamboo'].node_tree;N=nt.nodes;L=nt.links;b=[n for n in N if n.type=='BSDF_PRINCIPLED'][0]
    a=N.new('ShaderNodeAttribute'); a.attribute_name='nd'; g=N.new('ShaderNodeNewGeometry'); st=N.new('ShaderNodeMapping'); st.inputs['Scale'].default_value=(60,60,2.5); L.new(g.outputs['Position'],st.inputs[0]); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1; nz.inputs['Detail'].default_value=4; L.new(st.outputs[0],nz.inputs['Vector'])
    rp=N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.3; rp.color_ramp.elements[1].position=.75; rp.color_ramp.elements[0].color=(.075,.125,.022,1); rp.color_ramp.elements[1].color=(.20,.25,.055,1); L.new(nz.outputs[0],rp.inputs[0])
    mi=N.new('ShaderNodeMix'); mi.data_type='RGBA'; L.new(a.outputs['Fac'],mi.inputs[0]); L.new(rp.outputs[0],mi.inputs[6]); mi.inputs[7].default_value=(.42,.45,.33,1); L.new(mi.outputs[2],b.inputs['Base Color'])
bamboo_mat(); mat('bcut',col=(.62,.53,.33),rough=.7)
mat('bcut2',col=(.36,.27,.13),rough=.85)
mat('pine',col=(.035,.085,.026),rough=.5,dust=True); mat('bark','wd',scale=.4,rough=.9,bump=1,dist=.004,gain=.45,dust=True); mat('nanten',col=(.42,.014,.010),rough=.25,spec=.6,dust=True)
# 雪
def snowmat():
    m=bpy.data.materials.new('snow'); m.use_nodes=True; nt=m.node_tree;N=nt.nodes;L=nt.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.82,.84,.87,1); b.inputs['Roughness'].default_value=.75; b.inputs['Specular IOR Level'].default_value=.25
    g=N.new('ShaderNodeNewGeometry'); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=55; n1.inputs['Detail'].default_value=7; n1.inputs['Roughness'].default_value=.68; L.new(g.outputs['Position'],n1.inputs['Vector'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.0042; n5=N.new('ShaderNodeTexNoise'); n5.inputs['Scale'].default_value=260; n5.inputs['Detail'].default_value=3; L.new(g.outputs['Position'],n5.inputs['Vector']); a5=N.new('ShaderNodeMath'); a5.operation='MULTIPLY_ADD'; a5.inputs[1].default_value=.45; L.new(n5.outputs[0],a5.inputs[0]); L.new(n1.outputs[0],a5.inputs[2]); L.new(a5.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    b.subsurface_method='RANDOM_WALK'; b.inputs['Subsurface Weight'].default_value=0; M['snow']=m
snowmat()
# 紙と灯り（奥の障子紙：模様つきの光る面）
def glow(name,tex=None,col=(1,.55,.24)):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree;N=nt.nodes;L=nt.links;N.clear(); o=N.new('ShaderNodeOutputMaterial'); e=N.new('ShaderNodeEmission'); e.name='E'; d=N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(.60,.55,.46,1); a=N.new('ShaderNodeAddShader'); L.new(e.outputs[0],a.inputs[0]); L.new(d.outputs[0],a.inputs[1]); L.new(a.outputs[0],o.inputs[0]); e.inputs[1].default_value=0
    if tex: t=N.new('ShaderNodeTexImage'); t.image=img(tex); uv=N.new('ShaderNodeUVMap'); L.new(uv.outputs[0],t.inputs[0]); L.new(t.outputs[0],e.inputs[0])
    else: e.inputs[0].default_value=(*col,1)
    M[name]=m; return m
def door_tex():
    W,H=1660,1960; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); x=xx/1000-.83; z=1.96-yy/1000
    g=.07+1.25*np.exp(-(((x-.28)/.62)**2+((z-1.62)/.55)**2))+.55*np.exp(-(((x+.45)/.40)**2+((z-1.25)/.42)**2))
    g*=.45+.55*np.clip((z-.1)/.9,0,1)
    k=np.ones((H,W),np.float32)
    def r(x0,x1,z0,z1,v): k[int((1.96-z1)*1000):int((1.96-z0)*1000),int((x0+.83)*1000):int((x1+.83)*1000)]=v
    r(-.80,-.05,1.02,1.045,.35); r(-.80,-.05,.70,.90,.45)
    for i,(cx,w,h) in enumerate(((-.68,.05,.16),(-.55,.07,.09),(-.40,.04,.21),(-.27,.06,.12),(-.14,.045,.17))): r(cx-w,cx+w,1.045,1.045+h,.42)
    r(.10,.80,.55,.62,.42); cv2.ellipse(k,(int(1.27*1000),int(1.2*1000)),(120,150),0,0,360,.55,-1); r(.43,.45,.62,.80,.5)
    k=cv2.GaussianBlur(k,(0,0),11); rng=np.random.default_rng(3); f=cv2.GaussianBlur(rng.standard_normal((H,W)).astype(np.float32),(0,0),1.2); f/=f.std(); f2=cv2.GaussianBlur(rng.standard_normal((H,W)).astype(np.float32),(0,0),14); f2/=f2.std()
    g=g*k*(1+.035*f+.05*f2); g=np.clip(g/1.6,0,1); t=np.clip(g*1.3,0,1)[...,None]; c=np.array([1,.30,.07])*(1-t)+np.array([1,.52,.22])*t; o=g[...,None]*c; cv2.imwrite(D+'tex/door.png',(np.clip(o,0,1)[...,::-1]*65535).astype(np.uint16))
if not os.path.exists(D+'tex/door.png'): door_tex()
glow('gdoor','door'); 
# 提灯の紙：高さで明るさが変わる
glow('glamp'); nt=M['glamp'].node_tree;N=nt.nodes;L=nt.links;g=N.new('ShaderNodeNewGeometry');sx=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],sx.inputs[0]);mr=N.new('ShaderNodeMapRange');cr=N.new('ShaderNodeValToRGB');L.new(sx.outputs[2],mr.inputs[0]);L.new(mr.outputs[0],cr.inputs[0]);cr.color_ramp.elements[0].color=(.55,.22,.07,1);cr.color_ramp.elements[1].color=(.30,.11,.03,1);e=cr.color_ramp.elements.new(.45);e.color=(1,.62,.30,1);L.new(cr.outputs[0],N['E'].inputs[0]); LMR=mr
# ---------- 形
def mesh(name,v,f,c,m,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); v=np.asarray(v,np.float32); f=np.asarray(f,np.int32)
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); n=f.shape[1]
    me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(len(f))*n); me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None: l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv,np.float32)[f.ravel()].ravel())
    o=bpy.data.objects.new(name,me); me.materials.append(M[m]); return link(o,c)
RR=random.Random(5)
def box(name,x0,x1,y0,y1,z0,z1,c,m,bev=.004,seg=2,ax=None,row=None,off=None,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0))
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.6,affect='EDGES')
    if ax is None: ax='xyz'[int(np.argmax((x1-x0,y1-y0,z1-z0)))]
    row=RR.randrange(12) if row is None else row; off=RR.random() if off is None else off; l=bm.loops.layers.uv.new('UVMap'); j='xyz'.index(ax)
    for f in bm.faces:
        n=f.normal; o=[q for q in range(3) if q!=j]; k=o[0] if abs(n[o[0]])<abs(n[o[1]]) else o[1]; lo=(x0,y0,z0)[k]
        for lp in f.loops: p=lp.vert.co; lp[l].uv=(p[j]/4+off,(row+.03+min((p[k]-lo)/.34,1)*.94)/12)
    if rot: bmesh.ops.transform(bm,matrix=rot,verts=bm.verts)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); me.materials.append(M[m]); link(o,c); md=o.modifiers.new('wn','WEIGHTED_NORMAL'); md.keep_sharp=False; return o
Hlow=cv2.GaussianBlur(cv2.imread(D+'tex/pl_d.png',-1).astype(np.float32)/65535-.5,(0,0),3)
def wall(name,x0,x1,z0,z1,y=0,step=.006,amp=.010):
    a=np.arange(x0,x1+step,step);b=np.arange(z0,z1+step,step);A,B=np.meshgrid(a,b,indexing='ij'); u=((A/4.4)%1)*4095;v=((1-B/4.4)%1)*4095
    h=cv2.remap(Hlow,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR)*amp; P=np.stack([A,y-h,B],-1); I=np.arange(A.size).reshape(A.shape); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); return mesh(name,P.reshape(-1,3),q,'fin','plaster')
B_='fin'
ZL=2.12; DW=.80; ZF=.13   # かもいの下端・開口の半分・敷居の高さ
for s in(-1,1):
    a,b=sorted((s*(DW+.115),s*2.6)); wall(f'w{s}',a-.01,b+.01,.80,3.1)
    box(f'post{s}',*sorted((s*DW,s*(DW+.115))),-.055,.12,0.05,3.05,B_,'wood',.006)
    # 腰板（縦板）
    x=DW+.115; k=0
    while x<2.6: w=.118; box(f'ko{s}{k}',*sorted((s*(x+.0015),s*(x+w-.0015))),-.030-.004*(k%2),.03,.10,.86,B_,'woodD',.003); x+=w;k+=1
    box(f'kog{s}',a,b,-.055,.03,.86,.90,B_,'wood',.005); box(f'dodai{s}',a,b,-.05,.05,-.02,.10,B_,'woodD',.005)
wall('wtop',-DW-.01,DW+.01,ZL+.17,3.1)
box('kamoi',-DW-.23,DW+.23,-.085,.12,ZL,ZL+.17,B_,'wood',.008)
box('shiki',-DW,DW,-.07,.14,ZF-.055,ZF,B_,'wood',.004)
# 引き違いの格子戸
def door(n,x0,x1,y):
    st=.042; z0,z1=ZF+.003,ZL-.003; f=lambda *a,**k:box(*a,B_,'wood',.0025,**k)
    f(n+'l',x0,x0+st,y,y+.030,z0,z1); f(n+'r',x1-st,x1,y,y+.030,z0,z1); f(n+'t',x0+st,x1-st,y+.002,y+.028,z1-.055,z1); f(n+'b',x0+st,x1-st,y+.002,y+.028,z0,z0+.075)
    box(n+'p',x0+st,x1-st,y+.012,y+.020,z0+.07,z0+.36,B_,'wood',0,ax='x'); f(n+'m',x0+st,x1-st,y+.002,y+.028,z0+.355,z0+.395)
    N_=12; g=(x1-x0-2*st)/N_
    for i in range(1,N_): box(f'{n}v{i}',x0+st+g*i-.0075,x0+st+g*i+.0075,y+.001,y+.020,z0+.39,z1-.05,B_,'wood',.0015,1)
    for i,z in enumerate((.86,1.30,1.74)): box(f'{n}h{i}',x0+st,x1-st,y+.013,y+.024,z-.007,z+.007,B_,'wood',.0012,1)
door('d1',-DW,.035,.030); door('d2',-.035,DW,.068)
def quad(n,x0,x1,z0,z1,y,c,m,uv=(0,1,0,1)): return mesh(n,[(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],c,m,False,[(uv[0],uv[2]),(uv[1],uv[2]),(uv[1],uv[3]),(uv[0],uv[3])])
GL=[quad('pap1',-DW+.02,0.0,ZF+.38,ZL,.0585,B_,'gdoor',(.012,.5,.26,1)),quad('pap2',0.0,DW-.02,ZF+.38,ZL,.0965,B_,'gdoor',(.5,.988,.26,1))]
M['gdoor2']=M['gdoor'].copy(); GL[1].data.materials[0]=M['gdoor2']
box('back',-1.2,1.2,.14,.16,0,3,B_,'dark',0)
# 手掛け
for x in(-DW+.021,DW-.021): box(f'hk{x}',x-.008,x+.008,.026 if x<0 else .064,.05,1.0,1.10,B_,'iron',.002)
# ---------- のきと屋根
EY=-1.15; EZ=2.80; SLP=.36
def rz(y): return EZ+(y-EY)*SLP
def slope_box(n,x0,x1,y0,y1,t0,t1,m,**k):   # 屋根の傾きに沿った箱
    a=math.atan(SLP); L_=(y1-y0)/math.cos(a); return box(n,x0,x1,0,L_,t0,t1,B_,m,rot=Matrix.Translation((0,y0,rz(y0)))@Matrix.Rotation(a,4,'X'),**k)
x=-2.55; k=0
while x<2.6: slope_box(f'tar{k}',x-.024,x+.024,EY+.05,.1,-.075,0,'wood',ax='y'); x+=.303;k+=1
y=EY; k=0
while y<.1: slope_box(f'noj{k}',-2.6,2.6,y+.002,y+.150,0,.014,'woodL',ax='x',bev=.002); y+=.152;k+=1
slope_box('hana',-2.6,2.6,EY-.012,EY+.012,-.028,.022,'wood',ax='x')
# 銅の一文字ぶき。軒先は少し下へ折れる
for r_ in range(9):
    y0=EY-.035+.155*r_; x=-2.6+(.32 if r_%2 else 0)-.3; k=0
    while x<2.6: slope_box(f'ro{r_}_{k}',x+.0015,x+.6385,y0,y0+.18,.018+.004,.024+.004,'copper',bev=.002,seg=1); x+=.64;k+=1
slope_box('drip',-2.6,2.6,EY-.040,EY-.030,-.012,.029,'copperG',bev=.003,ax='x')
# 半月のとい（銅）
def gutter():
    n=14; r=.048; cy,cz=EY-.075,rz(EY)-.030; P=[];xs=np.linspace(-2.7,2.7,40)
    for x in xs:
        for i in range(n+1): a=math.pi+math.pi*i/n; P.append((x,cy+r*math.cos(a),cz+r*math.sin(a)))
    I=np.arange(len(P)).reshape(40,n+1); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); o=mesh('toi',P,q,B_,'copperG'); o.modifiers.new('s','SOLIDIFY').thickness=.0025
    for x in(-1.9,-.95,0.,.95,1.9): box(f'toih{x}',x-.008,x+.008,cy-r-.004,cy+r+.03,cz+.001,cz+.006,B_,'iron',.001)
gutter()
# ---------- 石だたみ
rn=random.Random(21); y=-.62; row=0
box('jo',-4,4,-9.5,.2,-.09,-.006,'grd','joint',0)
while y>-9.2:
    d=rn.uniform(.30,.44); x=-3.2+rn.uniform(-.4,0)
    while x<3.2:
        w=rn.uniform(.42,.86); g=.0045; dz=rn.uniform(-.004,.004); o=box(f'is{row}_{x:.2f}',-w/2+g,w/2-g,-d/2+g,d/2-g,-.10,dz,'grd','stone',.007,3)
        me=o.data; r2=random.Random(row*100+int(x*50)); 
        o.matrix_world=Matrix.Translation((x+w/2,y-d/2,0))@Matrix.Rotation(r2.uniform(-.006,.006),4,'X')@Matrix.Rotation(r2.uniform(-.006,.006),4,'Y'); x+=w
    y-=d; row+=1
box('kutsu',-DW-.16,DW+.16,-.60,-.03,-.05,.115,'grd','kutsu',.020,5); box('inu1',-3,-DW-.162,-.612,.0,-.05,.012,'grd','kutsu',.012,3); box('inu2',DW+.162,3,-.612,.0,-.05,.012,'grd','kutsu',.012,3)
# ---------- のれん棒と金具
RY=-.165; RZ=ZL+.045
def cyl(n,p,q,r,c,m,seg=24,taper=1):
    p=V(p);q=V(q);d=q-p; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r*taper,depth=d.length); l=bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for lp in f.loops: lp[l].uv=(lp.vert.co.z/4,.3+math.atan2(lp.vert.co.y,lp.vert.co.x)*.01)
    bmesh.ops.transform(bm,matrix=Matrix.Translation((p+q)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4(),verts=bm.verts); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); [setattr(f,'use_smooth',len(f.vertices)==4) for f in me.polygons]; me.materials.append(M[m]); return link(bpy.data.objects.new(n,me),c)
cyl('bo',(-DW-.13,RY,RZ),(DW+.13,RY,RZ),.0125,B_,'woodL')
for s in(-1,1): cyl(f'kg{s}',(s*(DW+.06),-.08,RZ-.012),(s*(DW+.06),RY-.012,RZ-.012),.006,B_,'iron'); cyl(f'kh{s}',(s*(DW+.06),RY-.016,RZ-.016),(s*(DW+.06),RY-.016,RZ+.018),.005,B_,'iron')
# ---------- 提灯（丸みのある筒。竹ひごの段）
LX,LY,LZ=-1.045,-.46,1.70; LH=.44; LR=.128
def lathe(name,prof,loc,c,m,seg=80):
    P=[];n=len(prof)
    for r,z in prof:
        for k in range(seg): a=2*math.pi*k/seg; P.append((loc[0]+r*math.cos(a),loc[1]+r*math.sin(a),loc[2]+z))
    I=np.arange(n*seg).reshape(n,seg);J=np.roll(I,-1,1);q=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); return mesh(name,P,q,c,m)
K=420; zz=np.linspace(0,1,K); rr=LR*(.62+.38*np.clip(1-np.abs(2*zz-1)**3.2,0,1)**.6); rr=rr*(1-.045*(1-np.abs(np.sin(zz*np.pi*22)))**2.2)
lathe('lamp',list(zip(rr,(zz-.5)*LH)),(LX,LY,LZ),B_,'glamp'); LMR.inputs[1].default_value=LZ-LH/2; LMR.inputs[2].default_value=LZ+LH/2
for s,z in((1,LZ+LH/2),(-1,LZ-LH/2)): lathe(f'lr{s}',[(LR*.50,-.004),(LR*.66,-.004),(LR*.67,.010),(LR*.66,.026),(LR*.50,.026)] if s>0 else [(LR*.50,.004),(LR*.66,.004),(LR*.67,-.010),(LR*.66,-.026),(.001,-.026)],(LX,LY,z),B_,'woodD')
cyl('lc',(LX,LY,LZ+LH/2+.02),(LX,LY,rz(LY)-.05),.0028,B_,'iron'); cyl('lt',(LX-LR*.6,LY,LZ+LH/2+.02),(LX,LY,LZ+LH/2+.12),.0022,B_,'iron'); cyl('lt2',(LX+LR*.6,LY,LZ+LH/2+.02),(LX,LY,LZ+LH/2+.12),.0022,B_,'iron')
# ---------- 門松
def kadomatsu(px,py,sd,sc=1.):
    r=random.Random(sd); c='kado'; gz=.013
    def bam(x,y,h,rad,az):   # そぎ竹：上を斜めに切る
        seg=40;Kz=150; zs=np.linspace(0,1,Kz); P=[];nd=[]; nodes=[.12+.0*sd,.34+r.uniform(-.02,.02),.58+r.uniform(-.02,.02),.86,1.16]
        cut=.24
        for z in zs:
            for k in range(seg):
                a=2*math.pi*k/seg; top=h+cut*(math.cos(a-az))*-.5*1.0; zz_=z*top; q=min(abs(zz_-n) for n in nodes); rb=rad*(1-.06*zz_)*(1+.05*math.exp(-(q/.006)**2)-.03*math.exp(-((q-.012)/.006)**2)); P.append((px+x+rb*math.cos(a),py+y+rb*math.sin(a),gz+zz_)); nd.append(math.exp(-((q)/.016)**2)*.8)
        I=np.arange(Kz*seg).reshape(Kz,seg);J=np.roll(I,-1,1); q=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); o=mesh(f'bam{px}{x}',P,q,c,'bamboo'); at=o.data.attributes.new('nd','FLOAT','POINT'); at.data.foreach_set('value',np.array(nd,np.float32))
        ring=np.array(P[-seg:]); cen=ring.mean(0); inn=cen+(ring-cen)*.80; dp=cen+(ring-cen)*.74-np.array([0,-.004,.030]); mesh(f'bd{px}{x}',np.concatenate([dp,[dp.mean(0)]]),[(i,(i+1)%seg,seg) for i in range(seg)],c,'bcut2',False); Q=np.concatenate([ring,inn,dp]); n=seg; f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[(n+i,n+(i+1)%n,2*n+(i+1)%n,2*n+i) for i in range(n)]; mesh(f'bc{px}{x}',Q,f,c,'bcut',False)
    az=-math.pi/2   # 切り口は手前を向く
    bam(0,.035,1.08*sc,.036,az); bam(-.062,-.03,.90*sc,.034,az); bam(.064,-.032,.76*sc,.033,az)
    # こも巻きの台（わら）
    seg=220;zs=np.linspace(0,.30,60);P=[]
    rs=np.random.default_rng(sd); w=rs.uniform(-1,1,seg); 
    for z in zs:
        for k in range(seg): a=2*math.pi*k/seg; R=.150+.006*abs(math.sin(k*math.pi/3.6))+.0022*w[k]+.004*math.sin(a*3)-.010*(math.exp(-((z-.07)/.018)**2)+math.exp(-((z-.16)/.018)**2)+math.exp(-((z-.25)/.018)**2)); P.append((px+R*math.cos(a),py+R*math.sin(a),z+.0+ (.012*w[k] if z>.299 else 0)))
    I=np.arange(len(P)).reshape(60,seg);J=np.roll(I,-1,1);q=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); mesh(f'komo{px}',P,q,c,'straw'); lathe(f'komot{px}',[(.001,.285),(.150,.285)],(px,py,0),c,'straw')
    for z in(.07,.16,.25):   # 縄3本
        P=[];n=260;s=10
        for i in range(n):
            a=2*math.pi*i/n; tw=a*34
            for k in range(s): b=2*math.pi*k/s; rr_=.0085*(1+.28*math.cos(2*(b-tw))); R=.150+.002+rr_*math.cos(b); P.append((px+R*math.cos(a),py+R*math.sin(a),z+rr_*math.sin(b)))
        I=np.arange(n*s).reshape(n,s); J=np.roll(I,-1,0);q=np.stack([I,J,np.roll(J,-1,1),np.roll(I,-1,1)],-1).reshape(-1,4); mesh(f'nawa{px}{z}',P,q,c,'rope')
    # 松
    nv=[];nf=[];bv=[]
    def needles(p,d,n=26,ln=.075):
        for _ in range(n):
            e=(d*1.0+V((r.gauss(0,.55),r.gauss(0,.55),r.gauss(.15,.45)))).normalized(); L_=ln*r.uniform(.75,1.15); s_=e.cross(V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))).normalized()*.0011; q=p+V((r.gauss(0,.006),r.gauss(0,.006),r.gauss(0,.006))); i=len(nv); u_=e.cross(s_).normalized()*.0011
            nv.extend([q-s_,q+s_,q+u_,q+e*L_+V((0,0,-.006))]); nf.extend([(i,i+1,i+3),(i+1,i+2,i+3),(i+2,i,i+3)])
    for k in range(15):
        a=k*2.4+r.uniform(-.2,.2); f=abs(math.sin(a)) ; base=V((px+.06*math.cos(a),py+.06*math.sin(a),.28)); up=r.uniform(.55,1.5); d=V((math.cos(a),math.sin(a),up)).normalized(); ln=r.uniform(.16,.30); p=base
        for i in range(7):
            q=p+d*ln/7; cyl(f'tw{px}{k}{i}',p,q,.0042*(1-i*.08),c,'bark',8); p=q; d=(d+V((r.gauss(0,.08),r.gauss(0,.08),.10))).normalized()
            if i>=2: needles(p,d,30 if i<6 else 60,.072)
            if i in(3,5):
                e=(d+V((r.gauss(0,.8),r.gauss(0,.8),.2))).normalized(); t=p+e*.055; cyl(f'tq{px}{k}{i}',p,t,.0025,c,'bark',6); needles(t,e,46,.066)
    mesh(f'pine{px}',[tuple(v) for v in nv],nf,c,'pine',False)
    # 南天の実
    for k in range(3):
        a=(-1.9,-1.2,-.6)[k] if px<0 else (-2.5,-1.9,-1.25)[k]; cx,cy,cz=px+.13*math.cos(a),py+.13*math.sin(a),.40+.05*(k%2)
        for i in range(16):
            t=i/16; o=V((cx+r.gauss(0,.017)*(1.3-t),cy+r.gauss(0,.017)*(1.3-t),cz+.07*t-.035)); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r.uniform(.0062,.0078)); bmesh.ops.translate(bm,vec=o,verts=bm.verts); me=bpy.data.meshes.new('na');bm.to_mesh(me);bm.free();[setattr(p_,'use_smooth',True) for p_ in me.polygons];me.materials.append(M['nanten']);link(bpy.data.objects.new('na',me),c)
kadomatsu(-.985,-.80,3); kadomatsu(1.035,-.80,8)
# ---------- 雪（u=0〜1 で積もる）
from scipy import ndimage as ndi
def fbm(shape,beta,seed,lo=1):
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal(shape)); fy=np.fft.fftfreq(shape[0])[:,None]*shape[0]; fx=np.fft.rfftfreq(shape[1])[None]*shape[1]; k=np.hypot(fx,fy*shape[1]/shape[0]*.5); k[0,0]=1; a=k**(-beta/2); a[k<lo]=0; o=np.fft.irfft2(f*a,s=shape); return (o/o.std()).astype(np.float32)
sx=np.linspace(-2.6,2.6,520); sy=np.concatenate([np.linspace(-.35,-2.6,330),np.linspace(-2.61,-8.5,260)]); SX,SY=np.meshgrid(sx,sy,indexing='ij'); n1=fbm(SX.shape,4.3,5,3); n2=fbm(SX.shape,1.6,6,25); n3=fbm(SX.shape,2.4,16,14)
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
expo=ss((-SY-.78+.10*n1)/.62)       # のきの下は積もりにくい
kd=1-.75*np.maximum(np.exp(-(((SX+.985)/.20)**2+((SY+.80)/.20)**2)**2),np.exp(-(((SX-1.035)/.20)**2+((SY+.80)/.20)**2)**2))
I=np.arange(SX.size).reshape(SX.shape); SQ=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
SN=mesh('snowg',np.stack([SX,SY,SX*0-.03],-1).reshape(-1,3),SQ,'snow','snow')
# 屋根の雪
ex=np.linspace(-2.7,2.7,700); et=np.linspace(0,1,60); en=fbm((700,60),3.4,9,4); en1=ndi.gaussian_filter1d(np.random.default_rng(4).standard_normal(700),16); en1/=en1.std(); en2=ndi.gaussian_filter1d(np.random.default_rng(5).standard_normal(700),4); en2/=en2.std()
IE=np.arange(700*60).reshape(700,60); SE=mesh('snowe',np.zeros((42000,3)),np.stack([IE[:-1,:-1],IE[:-1,1:],IE[1:,1:],IE[1:,:-1]],-1).reshape(-1,4),'snow','snow')
def snow(u):
    coll('snow').hide_render=u<=0
    for d in DUST: d.outputs[0].default_value=.62*ss(np.array(u*1.1))
    for d in GD: d.outputs[0].default_value=-.05+.95*float(np.clip(u/.40,0,1))
    h=-.024+.0065*n3*(1-ss(np.array(u*1.6)))*(u>0)+u*(.098*expo*kd)+(.0022+.0085*u)*n1*expo+.0005*n2-(1-expo)*.012
    SN.data.vertices.foreach_set('co',np.stack([SX,SY,h],-1).astype(np.float32).ravel()); SN.data.update()
    # 屋根：断面は丸くせり出す
    T=(.012+.085*u**.8)*(1+.10*en1+.025*en2)[:,None]; ov=(.016+.034*u)*(1+.28*en1[::-1]+.05*en2)[:,None]
    a=np.clip(et/.28,0,1)[None]*math.pi/2; prof=np.sin(a)**.8; yy=EY-.040-ov*np.sin(np.clip(et/.28,0,1)*math.pi)[None]*.9+np.clip((et-.10)/.9,0,1)[None]**1.3*1.35; zz_=rz(yy)+.012+.018*min(u*5,1)+.006*en*max(0,1-u*4)+T*min(u*5,1)*prof+.0016*en*np.clip(u*2,0,1)*prof
    X_=np.repeat(ex[:,None],60,1); SE.data.vertices.foreach_set('co',np.stack([X_,yy,zz_],-1).astype(np.float32).ravel()); SE.data.update()
snow(0)
# ---------- のれん（3枚）
NW=.518; NL=1.13; NX=[-.527,0.,.527]; Nx,Ns=54,230
TR=dict(ai=(.10,.13,.20),shu=(.62,.055,.02))
def clothmat(name,tex,base,ink):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree;N=nt.nodes;L=nt.links;N.clear(); o=N.new('ShaderNodeOutputMaterial'); uv=N.new('ShaderNodeUVMap'); t=N.new('ShaderNodeTexImage'); t.image=img(tex); t.extension='EXTEND'; L.new(uv.outputs[0],t.inputs[0])
    g=N.new('ShaderNodeUVMap'); 
    def th(sx_,sy_):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sx_,sy_,1); L.new(g.outputs[0],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=2; L.new(mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    ad=N.new('ShaderNodeMath'); L.new(th(1100,22),ad.inputs[0]); L.new(th(34,760),ad.inputs[1])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.7; mr.inputs[2].default_value=1.3; mr.inputs[3].default_value=.74; mr.inputs[4].default_value=1.20; L.new(ad.outputs[0],mr.inputs[0])
    # 染めのむら
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5; nz.inputs['Detail'].default_value=6; L.new(g.outputs[0],nz.inputs['Vector']); mr2=N.new('ShaderNodeMapRange'); mr2.inputs[1].default_value=.3; mr2.inputs[2].default_value=.7; mr2.inputs[3].default_value=.86; mr2.inputs[4].default_value=1.12; L.new(nz.outputs[0],mr2.inputs[0]); mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; L.new(mr.outputs[0],mm.inputs[0]); L.new(mr2.outputs[0],mm.inputs[1])
    def colr(a,b_):
        mi=N.new('ShaderNodeMix'); mi.data_type='RGBA'; L.new(t.outputs[0],mi.inputs[0]); mi.inputs[6].default_value=(*a,1); mi.inputs[7].default_value=(*b_,1); s=N.new('ShaderNodeVectorMath'); s.operation='SCALE'; L.new(mi.outputs[2],s.inputs[0]); L.new(mm.outputs[0],s.inputs['Scale']); return s.outputs[0]
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.0016; L.new(ad.outputs[0],bp.inputs['Height'])
    d=N.new('ShaderNodeBsdfDiffuse'); L.new(colr(*[base,ink]),d.inputs[0]); L.new(bp.outputs[0],d.inputs['Normal']); tr=N.new('ShaderNodeBsdfTranslucent'); L.new(colr(TR[name],tuple(min(x*1.15,1) for x in ink)),tr.inputs[0]); L.new(bp.outputs[0],tr.inputs['Normal'])
    mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.45; L.new(d.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); M[name]=m
clothmat('ai','nr_a',(.022,.046,.100),(.78,.71,.58)); clothmat('shu','nr_b',(.40,.026,.014),(.80,.76,.68))
Iq=np.arange((Nx+1)*(Ns+1)).reshape(Nx+1,Ns+1); QN=np.stack([Iq[:-1,:-1],Iq[1:,:-1],Iq[1:,1:],Iq[:-1,1:]],-1).reshape(-1,4)
U_=np.linspace(0,1,Nx+1); T_=np.linspace(0,1,Ns+1); NO=[]
for k in range(3):
    uv=np.stack(np.meshgrid(U_,1-T_,indexing='ij'),-1).reshape(-1,2).copy(); uv[:,0]=(uv[:,0]*NW+(k*.527)+.0)/(3*.527-.009); NO.append(mesh(f'nr{k}',np.zeros((Iq.size,3)),QN,'noren','ai',True,uv))
    o=NO[-1]; o.modifiers.new('s','SOLIDIFY').thickness=.0022
    # 乳（棒に通す輪）
    for j in range(5):
        x=NX[k]-NW/2+.045+(NW-.09)*j/4; P=[]
        for i in range(17):
            a=math.pi*2*i/16
            for w in(-.021,.021): P.append((x+w,RY+.0165*math.sin(a),RZ+.0165*math.cos(a)-.004*(i==8)))
        q=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(16)]; c=mesh(f'chi{k}{j}',P,q,'noren','ai'); c.data.uv_layers.new(name='UVMap'); c.modifiers.new('s','SOLIDIFY').thickness=.0022
def noren(t,hang=(1,1,1),wind=(0,0,0),amp=1.,color='ai'):
    """hang=各枚の出ている割合（0で巻き上がり） wind=各枚のあおられ具合（ラジアン）"""
    for o in coll('noren').objects: o.data.materials[0]=M[color]
    s=T_*NL; ds=s[1]
    for k in range(3):
        h=max(hang[k]*NL,.004); x=U_*NW-NW/2; w=float(wind[k])
        XX,SS=np.meshgrid(x,s,indexing='ij'); q=SS/NL; ph=k*1.7
        hf=np.clip(h/NL,0,1)
        # 傾きの角：上は棒に止まり、下ほど遅れてなびく
        th=w*(.55+.75*q)*ss(q*3+.15)+amp*(.040*np.sin(2.1*t-3.2*q+ph)+.030*np.sin(3.7*t-5.5*q+ph*2+XX*5)*q+.022*np.sin(1.3*t+XX*7+ph))*ss(q*3)
        th=th*(.35+.65*hf)
        fv=XX*21+ph*2+.5*np.sin(t*1.1+ph)+q*.9+.9*np.sin(XX*6+ph); fold=(.018+.046*q)*(np.sin(fv)+.28*np.sin(2*fv+.6))*ss(q*4)+.013*np.sin(XX*43+ph+q*2.5+t*.7)*ss(q*2.5)*(.35+.65*q)
        fold=fold*(.35+.65*hf); 
        yb=np.cumsum(-np.sin(th),1)*ds; zb=-np.cumsum(np.cos(th),1)*ds; y=yb+fold; z=zb
        # 巻いた所
        m=s>h
        if m.any():
            i0=int(np.argmax(m)); tau=.0042; rc=.010; Ro=math.sqrt(rc**2+(NL-h)*tau/math.pi); sr=s[m]-h
            r=np.sqrt(np.maximum(Ro**2-sr*tau/math.pi,rc**2)); dph=np.concatenate([[0],np.diff(sr)/((r[1:]+r[:-1])/2)]) if len(sr)>1 else np.zeros(len(sr)); a=np.cumsum(dph)+(sr[0]/Ro if len(sr) else 0)
            y0=y[:,i0-1][:,None]; z0=z[:,i0-1][:,None]; tl=th[:,i0-1].mean()
            y[:,m]=y0*.0+y0.mean()+(y0-y0.mean())*.15-Ro+r[None]*np.cos(a)[None]; z[:,m]=z0-r[None]*np.sin(a)[None]
        X=NX[k]+XX*(1-(.018+.030*abs(math.sin(ph+t*.6)))*q*hf)+.004*np.sin(2.*t+ph)*q*amp
        Yw=RY-.004+y; y0=-.02; ym=.020; Yw=np.where(Yw>y0,y0+(ym-y0)*(1-np.exp(-(Yw-y0)/(ym-y0))),Yw)   # 戸の格子に当たったら、その手前で止まる
        P=np.stack([X,Yw,RZ-.017+z*(1-(3.0*fold**2+.006*np.sin(XX*9+ph))*hf)],-1); me=NO[k].data; me.vertices.foreach_set('co',P.astype(np.float32).ravel()); me.update()
        NO[k].update_tag()
# ---------- 光
def area(n,loc,tgt,sx_,sy_,W,col,c):
    l=bpy.data.lights.new(n,'AREA'); l.shape='RECTANGLE'; l.size=sx_; l.size_y=sy_; l.energy=W; l.color=col; o=bpy.data.objects.new(n,l); o.location=loc; o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); return link(o,c)
def point(n,loc,W,col,r,c): l=bpy.data.lights.new(n,'POINT'); l.energy=W;l.color=col;l.shadow_soft_size=r;o=bpy.data.objects.new(n,l);o.location=loc;return link(o,c)
WARM=(1,.56,.26)
def spot(n,loc,tgt,W,col,r,ang,c,blend=.6): l=bpy.data.lights.new(n,'SPOT'); l.energy=W;l.color=col;l.shadow_soft_size=r;l.spot_size=math.radians(ang);l.spot_blend=blend;o=bpy.data.objects.new(n,l);o.location=loc;o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler();return link(o,c)
# 戸の灯り：光る紙に加えて、格子の影を石に落とす小さな灯り
for i,x in enumerate((-.40,.40)):
    o=spot(f'fan{i}',(x*.7,.062+.03*i,1.45),(x*1.2,-2.2,0),0,WARM,.02,115,f'L_door{i}')
MOON=area('moon',(-4.2,-7.5,6.5),(0,-.5,.8),1.6,1.6,0,(.62,.78,1),'L_moon')
RC=bpy.data.collections.new('recv')
for o in coll('grd').objects: RC.objects.link(o)
for i in(0,1): bpy.data.objects[f'fan{i}'].light_linking.receiver_collection=RC
point('Llamp',(LX,LY,LZ),1,WARM,.07,'L_lamp')
EK=dict(Leave0=2.0,Leave1=.22,Leave2=.55)
EV=[area(f'Leave{i}',(x,-.80,2.62),(x*.35,-.13,1.3),.42,.05,0,WARM,'L_eave') for i,x in enumerate((-1.10,.0,.75))]
for o in(bpy.data.objects['lamp'],): o.visible_shadow=False
sun=bpy.data.lights.new('sun','SUN'); sun.angle=math.radians(.9); SUN=link(bpy.data.objects.new('sun',sun),'L_sun')
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sp.inputs[0])
ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.5; ad.inputs[2].default_value=.5; nt.links.new(sp.outputs['X'],ad.inputs[0]); nt.links.new(ad.outputs[0],cr.inputs[0]); cr.color_ramp.elements[0].color=(1.35,1.35,1.35,1); cr.color_ramp.elements[1].color=(.55,.55,.55,1); TN=nt.nodes.new('ShaderNodeVectorMath'); TN.operation='MULTIPLY'; TN.inputs[1].default_value=(1,1,1); nt.links.new(cr.outputs[0],TN.inputs[0]); nt.links.new(TN.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=0
# ---------- カメラ
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); S.collection.objects.link(cam); S.camera=cam
CX,CY,CZ=.62,-9.6,1.16; FH=4.74; ZT=3.42
cam.location=(CX,CY,CZ); cam.rotation_euler=(math.pi/2,0,0); cd.sensor_fit='VERTICAL'; cd.sensor_height=24; cd.lens=24*(-CY)/FH; cd.shift_y=(ZT-FH/2-CZ)/FH; cd.shift_x=-(CX-.0)/FH; cd.clip_start=.05
def px(x,z,y=0): d=(y-CY)/(-CY); return ((x-CX)/d+CX)/FH*1920+540, (ZT-((z-CZ)/d+CZ))/FH*1920
# ---------- 描く
r=S.render; r.resolution_x=1080; r.resolution_y=1920; C=S.cycles; C.device='CPU'; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_input_passes='RGB_ALBEDO_NORMAL'; C.denoising_prefilter='ACCURATE'; C.use_light_tree=False
C.max_bounces=6;C.diffuse_bounces=3;C.glossy_bounces=2;C.transmission_bounces=3;C.transparent_max_bounces=8;C.caustics_reflective=False;C.caustics_refractive=False;C.sample_clamp_indirect=4;C.blur_glossy=.5; r.use_persistent_data=True; r.film_transparent=True; S.view_settings.view_transform='Raw'
for m in M.values(): m.cycles.emission_sampling='NONE'
for k in('gdoor','gdoor2'): M[k].cycles.emission_sampling='FRONT'
SC=['fin','grd','kado','noren']
def show(names):
    for n,c in COL.items(): c.hide_render = n not in names
def lights(sky=0,d0=0,d1=0,lamp=0,eave=0,moon=0,tint=(1,1,1)):
    TN.inputs[1].default_value=tint
    MOON.data.energy=700*moon
    for o in EV: o.data.energy=9*eave*EK[o.name]   # 明るさの単位：1 で標準
    bg.inputs[1].default_value=.55*sky
    for k,g_,f in(('gdoor',d0,'fan0'),('gdoor2',d1,'fan1')): M[k].node_tree.nodes['E'].inputs[1].default_value=3.6*g_; bpy.data.objects[f].data.energy=60*g_
    M['glamp'].node_tree.nodes['E'].inputs[1].default_value=2.6*lamp; bpy.data.objects['Llamp'].data.energy=15*lamp
    return [n for n,v in(('L_door0',d0),('L_door1',d1),('L_lamp',lamp),('L_eave',eave),('L_moon',moon)) if v>0]
def render(path,spp=12,pct=100,border=None,thr=.02):   # border=(x0,y0,x1,y1) 1080x1920 の画素
    C.samples=spp; C.use_adaptive_sampling=True; C.adaptive_threshold=thr; r.resolution_percentage=pct; r.use_border=bool(border); r.use_crop_to_border=bool(border)
    if border: r.border_min_x=border[0]/1080; r.border_max_x=border[2]/1080; r.border_min_y=1-border[3]/1920; r.border_max_y=1-border[1]/1920
    f=r.image_settings; f.media_type='IMAGE'; f.file_format='OPEN_EXR'; f.color_depth='16'; f.color_mode='RGBA'; f.exr_codec='ZIP'
    t=path[:-4]+'.tmp.exr'; r.filepath=t; r.use_file_extension=False; bpy.ops.render.render(write_still=True); os.replace(t,path)
def sunpos(az,el,e,c):
    d=V((math.sin(math.radians(az))*math.cos(math.radians(el)),-math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))); SUN.rotation_euler=d.to_track_quat('Z','Y').to_euler(); sun.energy=e; sun.color=c; return d
