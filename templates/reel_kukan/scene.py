# 架空の宿「ともしろ」の部屋。座標は m。y が奥。
import bpy, bmesh, math, numpy as np, cv2, os, random
from mathutils import Vector, Matrix
D='/root/kukan/'; V=Vector; LITE=globals().get('LITE',False)
R=1.0; XL=-2.1; XR=2.1; YB=2.6; ZC=4.0; ZS=4.35
ALC=(-.95,.95,.36,2.35); NIC=(1.30,1.72,1.27,2.35)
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
# ---------- 材質
def mat(name,tex=None,scale=4.4,rough=.9,bump=.5,dist=.004,spec=.3,mode='BOX',tint=(1,1,1),gain=1.,rtex=None,fine=0,var=0,sheen=0,offs=(0,0,0),col=None,rot=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear()
    out=N.new('ShaderNodeOutputMaterial'); b=N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0],out.inputs[0])
    b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if tex:
        if mode=='UV':
            v=N.new('ShaderNodeUVMap').outputs[0]
        else:
            g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeVectorMath'); mp.operation='MULTIPLY_ADD'
            mp.inputs[1].default_value=(1/scale,)*3; mp.inputs[2].default_value=offs; L.new(g.outputs['Position'],mp.inputs[0]); v=mp.outputs[0]
        def T(n):
            t=N.new('ShaderNodeTexImage'); t.image=img(n); t.interpolation='Cubic'
            if mode=='BOX': t.projection='BOX'; t.projection_blend=.15
            L.new(v,t.inputs[0]); return t
        c=T(tex+'_c'); mx=N.new('ShaderNodeVectorMath'); mx.operation='MULTIPLY'; mx.inputs[1].default_value=[x*gain for x in tint]
        L.new(c.outputs[0],mx.inputs[0]); src=mx.outputs[0]
        if var:
            oi=N.new('ShaderNodeObjectInfo'); mr=N.new('ShaderNodeMapRange'); mr.inputs[3].default_value=1-var; mr.inputs[4].default_value=1+var
            L.new(oi.outputs['Random'],mr.inputs[0]); m2=N.new('ShaderNodeVectorMath'); m2.operation='SCALE'; L.new(src,m2.inputs[0]); L.new(mr.outputs[0],m2.inputs['Scale']); src=m2.outputs[0]
        L.new(src,b.inputs['Base Color'])
        h=T(tex+'_h'); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist
        L.new(h.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
        if rtex: r=T(rtex); L.new(r.outputs[0],b.inputs['Roughness'])
    else: b.inputs['Base Color'].default_value=(*(col or (.5,.5,.5)),1)
    return m
M={}
M['plaster']=mat('plaster','pl',rough=.95,bump=.9,dist=.007,spec=.15,mode='UV')
M['plasterB']=mat('plasterB','pl',rough=.95,bump=1,dist=.016,spec=.15,offs=(.31,.17,.23))
M['mortar']=mat('mortar','mo',rough=.88,bump=.8,dist=.010,spec=.25)
M['stone']=mat('stone','st',scale=3.,rough=.6,bump=.9,dist=.012,spec=.4,rtex='st_r',var=.22,gain=1.55)
M['stoneW']=mat('stoneW','st',scale=3.,rough=.3,bump=.6,dist=.010,spec=.5,gain=.8)
M['wood']=mat('wood','wd',rough=.5,bump=.5,dist=.0015,spec=.4,mode='UV',var=.20,tint=(.92,1,1.12),gain=.95)
M['woodC']=mat('woodC','wd',rough=.6,bump=.5,dist=.0015,spec=.3,mode='UV',var=.18,gain=.85)
M['pebble']=mat('pebble','st',scale=.9,rough=.45,bump=.4,dist=.004,spec=.45,var=.55,gain=1.15)
M['clayware']=mat('clayware','st',scale=1.2,rough=.55,bump=.6,dist=.004,spec=.4,tint=(1.25,1.05,.9),gain=1.2)
M['twig']=mat('twig','wd',scale=.7,rough=.8,bump=.6,dist=.003,spec=.2,gain=.45)
M['dark']=mat('dark',col=(.02,.018,.016),rough=.7)
M['copper']=mat('copper',col=(.42,.2,.1),rough=.35); M['copper'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
def linen(name,col,sheen=.12):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree;N=nt.nodes;L=nt.links
    b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Specular IOR Level'].default_value=.1
    uv=N.new('ShaderNodeUVMap'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],sep.inputs[0])
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=60; no.inputs['Detail'].default_value=6; L.new(uv.outputs[0],no.inputs['Vector'])
    st=N.new('ShaderNodeMapping'); st.inputs['Scale'].default_value=(260,14,1); L.new(uv.outputs[0],st.inputs[0]); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1; L.new(st.outputs[0],n1.inputs['Vector'])
    s2=N.new('ShaderNodeMapping'); s2.inputs['Scale'].default_value=(14,260,1); L.new(uv.outputs[0],s2.inputs[0]); n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1; L.new(s2.outputs[0],n2.inputs['Vector'])
    ad=N.new('ShaderNodeMath'); L.new(n1.outputs[0],ad.inputs[0]); L.new(n2.outputs[0],ad.inputs[1])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.0025; L.new(ad.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.7; mr.inputs[2].default_value=1.3; mr.inputs[3].default_value=.82; mr.inputs[4].default_value=1.08; L.new(ad.outputs[0],mr.inputs[0])
    vm=N.new('ShaderNodeVectorMath'); vm.operation='SCALE'; vm.inputs[0].default_value=col; L.new(mr.outputs[0],vm.inputs['Scale']); L.new(vm.outputs[0],b.inputs['Base Color'])
    return m
M['linen']=linen('linen',(.60,.545,.47)); M['throw']=linen('throw',(.15,.105,.072),0.); M['cush']=linen('cush',(.33,.26,.19)); M['towel']=linen('towel',(.62,.58,.52))
# 水：薄い反射＋透過
m=bpy.data.materials.new('water'); m.use_nodes=True; nt=m.node_tree;N=nt.nodes;L=nt.links;N.clear()
o=N.new('ShaderNodeOutputMaterial');mx=N.new('ShaderNodeMixShader');gl=N.new('ShaderNodeBsdfAnisotropic') if 0 else N.new('ShaderNodeBsdfGlossy');tr=N.new('ShaderNodeBsdfTransparent');fr=N.new('ShaderNodeFresnel')
gl.inputs['Roughness'].default_value=.015; tr.inputs[0].default_value=(.62,.70,.66,1); fr.inputs[0].default_value=1.62
gg=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(.75,1.5,1);n1=N.new('ShaderNodeTexNoise');n1.noise_dimensions='4D';n1.inputs['Scale'].default_value=4.2;n1.inputs['Detail'].default_value=3;n1.inputs['Roughness'].default_value=.45;n1.name='rip'
bp=N.new('ShaderNodeBump');bp.name='ripb';bp.inputs['Strength'].default_value=1;bp.inputs['Distance'].default_value=.0022
L.new(gg.outputs['Position'],mp.inputs[0]);L.new(mp.outputs[0],n1.inputs['Vector']);L.new(n1.outputs[0],bp.inputs['Height'])
for q in (gl,fr): L.new(bp.outputs[0],q.inputs['Normal'])
L.new(fr.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(gl.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]); M['water']=m
# 紙の灯り
m=mat('paper',col=(.72,.66,.56),rough=.9); N=m.node_tree.nodes; b=N['Principled BSDF']; M['paper']=m
b.inputs['Emission Color'].default_value=(1,.56,.24,1); b.inputs['Emission Strength'].default_value=0
nt=m.node_tree;gg=N.new('ShaderNodeNewGeometry');sx=N.new('ShaderNodeSeparateXYZ');nt.links.new(gg.outputs['Position'],sx.inputs[0]);cr=N.new('ShaderNodeValToRGB');mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.05;mr.inputs[2].default_value=.36;nt.links.new(sx.outputs[2],mr.inputs[0]);nt.links.new(mr.outputs[0],cr.inputs[0])
cr.color_ramp.elements[0].color=(.75,.36,.13,1);cr.color_ramp.elements[1].color=(.30,.12,.035,1);e=cr.color_ramp.elements.new(.38);e.color=(1,.60,.28,1);nt.links.new(cr.outputs[0],b.inputs['Emission Color'])
# 立ち上がり（モルタル色）の材質：object の 'dir'・'g' で伸びる
def clay(nm,offs,gain):
  m=mat(nm,'mo',rough=.88,bump=.8,dist=.010,spec=.25,offs=offs,gain=gain); M[nm]=m
  nt=m.node_tree;N=nt.nodes;L=nt.links; pb=N['Principled BSDF']; o=N['Material Output']
  a1=N.new('ShaderNodeAttribute');a1.attribute_type='OBJECT';a1.attribute_name='dir'; a2=N.new('ShaderNodeAttribute');a2.attribute_type='OBJECT';a2.attribute_name='g'
  g=N.new('ShaderNodeNewGeometry');dt=N.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L.new(g.outputs['Position'],dt.inputs[0]);L.new(a1.outputs['Vector'],dt.inputs[1])
  nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=5;nz.inputs['Detail'].default_value=8;nz.inputs['Roughness'].default_value=.65;L.new(g.outputs['Position'],nz.inputs['Vector'])
  s1=N.new('ShaderNodeMath');s1.operation='MULTIPLY_ADD';s1.inputs[1].default_value=.16;s1.inputs[2].default_value=-.08;L.new(nz.outputs[0],s1.inputs[0])
  s2=N.new('ShaderNodeMath');L.new(dt.outputs['Value'],s2.inputs[0]);L.new(s1.outputs[0],s2.inputs[1])
  s3=N.new('ShaderNodeMath');s3.operation='SUBTRACT';L.new(a2.outputs['Fac'],s3.inputs[0]);L.new(s2.outputs[0],s3.inputs[1])  # >0 = もう出来ている
  vis=N.new('ShaderNodeMath');vis.operation='GREATER_THAN';vis.inputs[1].default_value=0;L.new(s3.outputs[0],vis.inputs[0])
  bd=N.new('ShaderNodeMapRange');bd.inputs[1].default_value=0;bd.inputs[2].default_value=.045;bd.inputs[3].default_value=1;bd.inputs[4].default_value=0;L.new(s3.outputs[0],bd.inputs[0])
  pw=N.new('ShaderNodeMath');pw.operation='POWER';pw.inputs[1].default_value=3;L.new(bd.outputs[0],pw.inputs[0])
  em=N.new('ShaderNodeEmission');em.inputs[0].default_value=(1,.50,.18,1);sm=N.new('ShaderNodeMath');sm.operation='MULTIPLY';sm.inputs[1].default_value=9;sm.name='bandE';L.new(pw.outputs[0],sm.inputs[0]);L.new(sm.outputs[0],em.inputs[1])
  ad=N.new('ShaderNodeAddShader');L.new(pb.outputs[0],ad.inputs[0]);L.new(em.outputs[0],ad.inputs[1])
  tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');L.new(vis.outputs[0],mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(ad.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0])
clay('clay',(.4,.2,.1),1.12); clay('clay0',(0,0,0),1.)
for q in M.values(): q.cycles.emission_sampling='NONE'
M['paper'].cycles.emission_sampling='AUTO'
m=bpy.data.materials.new('line');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();o=N.new('ShaderNodeOutputMaterial');e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(1,.55,.22,1);e.inputs[1].default_value=26;L.new(e.outputs[0],o.inputs[0]);M['line']=m
# ---------- 形
def mesh(name,v,f,c,m,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); 
    v=np.asarray(v,np.float32); f=np.asarray(f,np.int32)
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); n=f.shape[1]
    me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(len(f))*n); 
    me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv,np.float32)[f.ravel()].ravel())
    o=bpy.data.objects.new(name,me); me.materials.append(M[m]); return link(o,c)
def box(name,x0,x1,y0,y1,z0,z1,c,m,bev=.006,seg=3,uvwood=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0))
    if bev: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.6,affect='EDGES')
    l=bm.loops.layers.uv.new('UVMap')
    if uvwood is not None:
        ax,row,off=uvwood
        for f in bm.faces:
            for lp in f.loops:
                p=lp.vert.co; a=p.x if ax=='x' else p.y; w=(p.y-y0)/(y1-y0) if ax=='x' else (p.x-x0)/(x1-x0)
                if abs(f.normal.z)<.5: w=w*.0+ (p.z-z0)*2
                lp[l].uv=(a/4+off,(row+.03+.94*min(max(w,0),1))/12)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); me.materials.append(M[m]); link(o,c)
    md=o.modifiers.new('wn','WEIGHTED_NORMAL'); md.keep_sharp=False; return o
Hp=cv2.imread(D+'tex/pl_h.png',-1).astype(np.float32)/65535-.5
Hlow=cv2.GaussianBlur(cv2.imread(D+'tex/pl_d.png',-1).astype(np.float32)/65535-.5,(0,0),3)
def samp(u,v):  # u,v in tile units
    x=(u%1)*4095; y=((1-v)%1)*4095
    return cv2.remap(Hlow,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR)
def rrect(x,z,r,rad):  # 角丸の開口までの符号付き距離（外が正）
    x0,x1,z0,z1=r; cx,cz=(x0+x1)/2,(z0+z1)/2; qx=np.abs(x-cx)-(x1-x0)/2+rad; qz=np.abs(z-cz)-(z1-z0)/2+rad
    return np.hypot(np.maximum(qx,0),np.maximum(qz,0))+np.minimum(np.maximum(qx,qz),0)-rad
def sheet(step=.03 if LITE else .006):
    yf=-5.5; l1=YB-R-yf; arc=math.pi/2*R; l2=XR-(XL+R); Lt=l1+arc+l2
    # 手前は粗く、奥は細かく
    s=np.concatenate([np.arange(0,l1-1.6,.03),np.arange(l1-1.6,Lt,step),[Lt]]); z=np.arange(0,ZS+step,step)
    # 開口の境目に点をそろえる
    sx=lambda x:l1+arc+(x-(XL+R))
    for o in (ALC,NIC):
        for e in o[:2]: i=np.argmin(abs(s-sx(e))); s[i]=sx(e)
        for e in o[2:]: i=np.argmin(abs(z-e)); z[i]=e
    ss,zz=np.meshgrid(s,z,indexing='ij')
    x=np.empty_like(ss);y=np.empty_like(ss);nx=np.empty_like(ss);ny=np.empty_like(ss)
    a=ss<l1; b=(ss>=l1)&(ss<l1+arc); c=ss>=l1+arc
    x[a]=XL;y[a]=yf+ss[a];nx[a]=1;ny[a]=0
    t=(ss[b]-l1)/R; x[b]=XL+R-R*np.cos(t);y[b]=YB-R+R*np.sin(t);nx[b]=np.cos(t);ny[b]=-np.sin(t)
    x[c]=XL+R+ss[c]-l1-arc;y[c]=YB;nx[c]=0;ny[c]=-1
    u=ss/4.4; v=zz/4.4
    h=samp(u,v)*.0095
    hole=np.zeros(ss.shape,bool)
    for o,rr in ((ALC,.035),(NIC,.022)):
        d=np.where(c,rrect(x,zz,o,.012),9); d0=d
        d=np.clip(d,0,rr); rr=.004 if LITE else rr; d=np.minimum(d,rr); roll=rr-np.sqrt(np.maximum(rr**2-(rr-d)**2,0)); h=h*np.clip(d0/.05,.15,1)-roll; hole|=(d0<-.0005)
    P=np.stack([x+nx*h,y+ny*h,zz],-1).reshape(-1,3); uv=np.stack([u,v],-1).reshape(-1,2)
    n,mm=ss.shape; I=np.arange(n*mm).reshape(n,mm); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1)
    hc=hole[:-1,:-1]|hole[1:,:-1]|hole[1:,1:]|hole[:-1,1:]; return mesh('sheet',P,q[~hc],'fin_wall','plaster',True,uv)
def grid(name,org,du,dv,lu,lv,step,c,m,uo=0,vo=0,amp=.0095,nrm=None):
    step=.06 if LITE else step; a=np.arange(0,lu+step,step);b=np.arange(0,lv+step,step);aa,bb=np.meshgrid(a,b,indexing='ij'); du=np.array(du,float);dv=np.array(dv,float);n=np.cross(du,dv)
    u=(aa+uo)/4.4;v=(bb+vo)/4.4;h=samp(u,v)*amp
    P=np.array(org)+aa[...,None]*du+bb[...,None]*dv+h[...,None]*n; I=np.arange(aa.size).reshape(aa.shape); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    return mesh(name,P.reshape(-1,3),q,c,m,True,np.stack([u,v],-1).reshape(-1,2))
# --- 躯体（空っぽの箱）
box('sh_floor',-2.3,2.3,-6,4.4,-.3,0,'shellF','mortar',0)
SH=dict(l=box('sh_l',-2.4,-2.13,-6,4.4,0,4.7,'shell','mortar',0),r=box('sh_r',2.13,2.4,-6,4.4,0,4.7,'shell','mortar',0),b=box('sh_b',-2.3,2.3,4.2,4.5,0,4.7,'shell','mortar',0),c=box('sh_c',-2.4,2.4,-6,4.5,4.38,4.7,'shell','mortar',0))
def shell_extra():
    # 梁・開口・型枠の丸い跡
    box('sh_beam',-2.2,2.2,2.80,3.20,3.95,4.5,'shell','mortar',.008)
    for x in (-1.35,-.45,.45,1.35):
        for z in (.55,1.45,2.35,3.25):
            bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=28,radius1=.016,radius2=.013,depth=.01)
            me=bpy.data.meshes.new('cone');bm.to_mesh(me);bm.free();me.materials.append(M['dark']);o=bpy.data.objects.new('cone',me);o.location=(x,4.198,z);o.rotation_euler=(math.pi/2,0,0);link(o,'shell')
    for x in (-.9,0,.9): box('jt',x-.0025,x+.0025,4.196,4.21,0,4.4,'shell','dark',0)
    box('jt',-2.2,2.2,4.196,4.21,1.898,1.902,'shell','dark',0)
shell_extra()
# --- 壁
sheet()
grid('wallR',(XR,YB,0),(0,-1,0),(0,0,1),8.1,ZS,.010,'fin_wall','plaster',uo=1.7,vo=.6)
# --- アルコーブの中
a0,a1,az0,az1=ALC; yb=YB+1.35
grid('alc_b',(a0-.02,yb,az0),(1,0,0),(0,0,1),a1-a0+.04,az1-az0+.35,.007,'fin_alc','plaster',uo=.9,vo=2.0,amp=.010)
grid('alc_l',(a0-.004,YB+.03,az0),(0,1,0),(0,0,1),1.35,az1-az0+.35,.009,'fin_alc','plaster',uo=2.1,vo=1.0,amp=.007)
grid('alc_r',(a1+.004,yb,az0),(0,-1,0),(0,0,1),1.32,az1-az0+.35,.009,'fin_alc','plaster',uo=3.1,vo=1.0,amp=.007)
box('alc_t',a0-.02,a1+.02,YB+.03,yb-.16,az1-.0005,az1+.10,'fin_alc','plasterB',.012)   # 奥に16cmの隙間＝光の帯
box('alc_t2',a0-.1,a1+.1,YB+.03,yb+.1,az1+.32,az1+.36,'fin_alc','dark',0)
# 寝台
box('bedbase',a0+.0,a1-.0,YB+.16,yb,.47,.60,'fin_alc','wood',.006,uvwood=('x',2,.1))
box('bedtoe',a0,a1,YB+.42,yb,.36,.47,'fin_alc','dark',0)
# --- 飾り棚
n0,n1,nz0,nz1=NIC; nb=YB+.30
box('nic_b',n0-.05,n1+.05,nb,nb+.03,nz0-.1,nz1+.2,'fin_nic','plasterB',0)
box('nic_l',n0-.03,n0,YB+.02,nb+.01,nz0-.1,nz1+.2,'fin_nic','plasterB',0); box('nic_r',n1,n1+.03,YB+.02,nb+.01,nz0-.1,nz1+.2,'fin_nic','plasterB',0)
box('nic_t',n0-.03,n1+.03,YB+.02,nb-.06,nz1,nz1+.05,'fin_nic','plasterB',.004)
box('nic_s',n0-.03,n1+.03,YB+.012,nb+.02,nz0-.04,nz0+.0,'fin_nic','wood',.004,uvwood=('x',5,.3))
# --- 天井（杉板）
rnd=random.Random(3)
nB=22; w=(XR-XL)/nB
for i in range(nB):
    x=XL+i*w; box(f'ceil{i}',x+.002,x+w-.002,-5.6,YB-.24,ZC,ZC+.03,'fin_ceil','woodC',.003,2,uvwood=('y',rnd.randrange(12),rnd.random()))
box('ceil_up',XL,XR,-5.6,YB-.24,ZC+.03,ZC+.05,'fin_ceil','dark',0); box('ceil_edge',XL,XR,YB-.262,YB-.24,ZC-.012,ZC+.06,'fin_ceil','wood',.004,uvwood=('x',7,.2))
# --- 床（板の間・段）
y=.96; k=0
while y<YB+.45:
    box(f'fl{k}',XL-.02,XR+.02,y+.0012,y+.168,.32,.36,'fin_floor','wood',.0025,2,uvwood=('x',(k*5)%12,k*.37)); y+=.169;k+=1
box('fl_under',XL,XR,1.02,YB+.5,.0,.319,'fin_floor','dark',0)
x=XL-.05; k=0
for wd_ in (.93,1.12,1.02,1.25): box(f'step{k}',x+.0015,x+wd_-.0015,.52,.98,.115,.18,'fin_step','stone',.008); x+=wd_;k+=1
box('step_under',XL,XR,.60,1.0,0,.115,'fin_step','stone',0)
# --- 石の床・湯船
BX0=-.70; BY1=.36; BY0=-3.3; zt=.045
yy=[-3.6,-2.75,-2.0,-1.32,-.66,.02,.60]
for i in range(len(yy)-1): box(f'slab{i}',-1.52,BX0-.002,yy[i]+.002,yy[i+1]-.002,-.05,.012+rnd.uniform(-.0015,.0015),'fin_stone','stone',.006)
xs=[BX0,.12,1.02,1.75,2.12]
for i in range(4): box(f'cope{i}',xs[i]+.0012,xs[i+1]-.0012,BY1-.0,BY1+.18,-.06,zt,'fin_stone','stone',.018,5)
ys=[-3.6,-2.4,-1.45,-.52,BY1+.0]
for i in range(4): box(f'copl{i}',BX0,BX0+.18,ys[i]+.0012,ys[i+1]-.0012,-.06,zt,'fin_stone','stone',.018,5)
box('strip',BX0+.18,2.12,BY1+.18,.60,-.05,.010,'fin_stone','stone',.004)
box('bt_far',BX0,2.2,BY1+.01,BY1+.1,-.75,-.05,'fin_stone','stoneW',.004); box('bt_l',BX0+.08,BX0+.17,-3.6,BY1,-.75,-.05,'fin_stone','stoneW',.004)
box('bt_bot',BX0,2.2,-3.6,BY1+.1,-.80,-.62,'fin_stone','stoneW',0); box('bt_r',2.1,2.2,-3.6,BY1+.1,-.75,.02,'fin_stone','stoneW',0)
box('bt_seat',BX0+.1,2.2,BY1-.42,BY1+.05,-.72,-.36,'fin_stone','stoneW',.015)
box('ch_bot',-2.15,-1.52,-3.6,.6,-.12,-.07,'fin_stone','dark',0); box('ch_e',-1.545,-1.523,-3.6,.52,-.1,.014,'fin_stone','copper',.002)
box('ch_f',-2.15,-1.52,.565,.62,-.2,.004,'fin_stone','stone',.004)
me=bpy.data.meshes.new('w'); me.from_pydata([(BX0+.1,-3.6,0),(2.15,-3.6,0),(2.15,BY1+.03,0),(BX0+.1,BY1+.03,0)],[],[(0,1,2,3)]); me.materials.append(M['water']); W=bpy.data.objects.new('water',me); W.location.z=-.035; link(W,'fin_water')
# --- 器と枝
def lathe(name,prof,loc,c,m,seg=96,K=90,rib=0):
    prof=np.array(prof,float); t=np.linspace(0,1,len(prof)); tt=np.linspace(0,1,K)
    from scipy.interpolate import PchipInterpolator as Pc
    r=Pc(t,prof[:,0])(tt); z=Pc(t,prof[:,1])(tt); r=r*(1-rib*(1-np.abs(np.sin(z*np.pi/.0165)))**3*(r>.05)); a=np.linspace(0,2*np.pi,seg,endpoint=False)
    wob=1+.012*np.sin(a*2+.4)[None]*1+.006*np.sin(a*3)[None]
    P=np.stack([loc[0]+r[:,None]*np.cos(a)*wob,loc[1]+r[:,None]*np.sin(a)*wob,loc[2]+np.repeat(z[:,None],seg,1)],-1).reshape(-1,3)
    I=np.arange(K*seg).reshape(K,seg); J=np.roll(I,-1,1); q=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4); return mesh(name,P,q,c,m)
nxc=(n0+n1)/2; nyc=YB+.155
lathe('vase',[(0,0),(.045,0),(.062,.012),(.086,.075),(.090,.12),(.070,.175),(.030,.205),(.022,.225),(.027,.245),(.021,.245),(.018,.22),(.018,.15)],(nxc-.02,nyc,nz0+.001),'fin_props','clayware')
cu=bpy.data.curves.new('branch','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=3
rb=random.Random(12)
def grow(p,d,L,r,dep):
    n=max(4,int(L/.03)); pts=[p.copy()]; dd=d.copy()
    for i in range(n):
        dd=(dd+V((rb.gauss(0,.16),rb.gauss(0,.10),rb.gauss(0.03,.10)))).normalized(); p=p+dd*(L/n)
        p.x=min(max(p.x,n0+.03),n1-.02); p.y=min(max(p.y,YB+.04),nb-.03); pts.append(p.copy())
        if dep<3 and i>1 and rb.random()<.42:
            s=rb.choice([-1,1]); grow(p.copy(),(dd+V((s*.9,rb.uniform(-.3,.3),.25))).normalized(),L*rb.uniform(.25,.5),r*.55,dep+1)
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i,q in enumerate(pts): sp.points[i].co=(*q,1); sp.points[i].radius=r*(1-.65*i/len(pts))*(1+.12*rb.random())
grow(V((nxc-.02,nyc,nz0+.16)),V((-.10,0,1)),.72,.0048,0); grow(V((nxc-.02,nyc,nz0+.16)),V((.22,.02,1)),.42,.0034,1)
cu.materials.append(M['twig']); link(bpy.data.objects.new('branch',cu),'fin_props')
# --- 手桶と手ぬぐい
px,py=-1.18,-.12; ns=18
for i in range(ns):
    a=2*math.pi*i/ns; o=box(f'pail{i}',-.0165,.0165,-.006,.006,0,.15,'fin_props','wood',.0015,2,uvwood=('x',i%12,i*.13))
    o.matrix_world=Matrix.Translation((px,py,.014))@Matrix.Rotation(a,4,'Z')@Matrix.Translation((0,-.094,0))@Matrix.Rotation(-.06,4,'X')
lathe('pailb',[(0,0),(.09,0),(.09,.012),(0,.012)],(px,py,.02),'fin_props','wood')
for z in (.04,.115):
    bpy.ops.mesh.primitive_torus_add(major_radius=.1015+(z-.04)*.06,minor_radius=.0032,major_segments=90,location=(px,py,.014+z)); o=bpy.context.object; S.collection.objects.unlink(o) if o.name in S.collection.objects else None; o.data.materials.append(M['copper']); link(o,'fin_props'); [setattr(p,'use_smooth',True) for p in o.data.polygons]
def pillow(name,w,h,t,loc,rot,m,seed,c='fin_soft'):
    n=70; u=np.linspace(-1,1,n); a,b=np.meshgrid(u,u,indexing='ij'); r=np.random.default_rng(seed)
    edge=np.clip((1-np.abs(a)**3.2)*(1-np.abs(b)**3.2),0,1)**.42
    pin=1-.06*(1-np.abs(b)**2)*np.abs(a)**4; pin2=1-.06*(1-np.abs(a)**2)*np.abs(b)**4
    wr=sum(np.sin(a*r.uniform(-9,9)+b*r.uniform(-9,9)+r.uniform(0,6))*r.uniform(.3,1) for _ in range(9))/9
    cr=np.exp(-((np.abs(a)-.82)**2+(np.abs(b)-.82)**2)/.07)*np.sin((np.abs(a)-np.abs(b))*26)*.10
    zt_=t/2*edge*(1+.10*wr+cr); zb=-t/2*edge*(1+.08*wr[::-1]-cr)
    P=np.concatenate([np.stack([a*w/2*pin,b*h/2*pin2,z],-1).reshape(-1,3) for z in (zt_,zb)]); I=np.arange(n*n).reshape(n,n); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    uv=np.concatenate([np.stack([a*w/2,b*h/2],-1).reshape(-1,2)]*2); o=mesh(name,P,np.concatenate([q,q[:,::-1]+n*n]),c,m,True,uv)
    o.modifiers.new('w','WELD').merge_threshold=.0005; o.location=loc;o.rotation_euler=rot;return o

for k_,(w_,h_,z_,ro) in enumerate([(.25,.165,.013,.22),(.25,.165,.036,.24),(.245,.16,.059,.20)]):
    o=box(f'tw{k_}',-w_/2,w_/2,-h_/2,h_/2,0,.0235,'fin_props','towel',.0112,6); me=o.data; uvl=me.uv_layers[0].data
    for lp in me.loops: q=me.vertices[lp.vertex_index].co; uvl[lp.index].uv=(q.x,q.y+q.z)
    o.location=(px+.02,py-.37,z_); o.rotation_euler=(0,0,ro)
# --- 寝具（布の計算は cloth.py が作る soft.npz を使う）
o=box('matt',a0+.03,a1-.03,YB+.20,yb-.02,.60,.80,'fin_soft','linen',.05,6)
pillow('pil1',.62,.40,.17,(-.60,yb-.24,1.00),(math.radians(62),0,.05),'linen',1); pillow('pil2',.62,.40,.17,(.02,yb-.23,1.00),(math.radians(64),0,-.04),'linen',2)
pillow('pil3',.46,.32,.14,(-.36,yb-.43,.965),(math.radians(52),0,.10),'cush',3)
if os.path.exists(D+'soft.npz'):
    z=np.load(D+'soft.npz'); CL=z['P']; _d=mesh('sheet2',z['S'],z['SF'],'fin_soft','linen',True,z['Suv']); _d.modifiers.new('s','SOLIDIFY').thickness=.012; q=_d.modifiers.new('ss','SUBSURF'); q.levels=q.render_levels=1
    o=mesh('duvet',CL[-1],z['F'],'fin_soft','throw',True,z['uv']); o.modifiers.new('s','SOLIDIFY').thickness=.006; md=o.modifiers.new('ss','SUBSURF'); md.levels=md.render_levels=1
# --- 玉砂利
def pebbles():
    if not os.path.exists(D+'peb.npz'): return
    z=np.load(D+'peb.npz'); M4=z['M']; pro=[]
    for k in range(int(z['k'])): 
        me=bpy.data.meshes.new(f'pb{k}'); me.from_pydata(z[f'v{k}'].tolist(),[],z[f'f{k}'].tolist()); [setattr(p,'use_smooth',True) for p in me.polygons]; me.materials.append(M['pebble']); pro.append(me)
    for i in range(M4.shape[1]):
        o=bpy.data.objects.new(f'peb{i}',pro[i%len(pro)]); o.matrix_world=Matrix(M4[-1,i].tolist()); link(o,'fin_peb')
pebbles()
# --- 置き行灯
lx,ly=-1.67,.30
box('lampb',lx-.10,lx+.10,ly-.10,ly+.10,.012,.045,'fin_props','wood',.004,uvwood=('x',3,.5)); 
lathe('lamp',[(.0,.0),(.078,.0),(.086,.015),(.090,.15),(.086,.29),(.075,.31),(.055,.31)],(lx,ly,.05),'fin_lamp','paper',96,500,.03)
# ---------- 光
def area(name,loc,rot,sx,sy,W,col,c,spread=180):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=W; l.color=col; l.spread=math.radians(spread); o=bpy.data.objects.new(name,l); o.location=loc; o.rotation_euler=rot; return link(o,c)
WARM=(1,.60,.31); r90=math.pi/2
def strip(name,x0,x1,y,z,rx,W,c,sy=.012):
    o=area(name,((x0+x1)/2,y,z),(rx,0,0),x1-x0,sy,W,WARM,c); o.visible_glossy=(c not in('L_step','L_bed')); return o
# 段の下（下と少し手前へ）
strip('Lstep1',XL,XR,.545,.113,math.radians(0),5.5,'L_step'); strip('Lstep2',XL,XR,1.0,.316,math.radians(0),5.5,'L_step')
strip('Lbed',a0,a1,YB+.20,.468,0,3.5,'L_bed')
strip('Lnic',n0,n1,nb-.03,nz1+.03,math.radians(8),1.9,'L_nic')
strip('Lalc',a0,a1,yb-.07,az1+.15,math.radians(-4),13,'L_alc',.02)
# 天井の際：壁に沿って
cw=34/(XR-XL-R)
for i in range(7):
    t=(i+.5)/7*math.pi/2; rr=R-.10; area(f'Lcv{i+1}',(XL+R-rr*math.cos(t),YB-R+rr*math.sin(t),ZC+.14),(0,0,r90-t),rr*math.pi/2/7,.03,cw*rr*math.pi/2/7,WARM,'L_coveA')
xc=(XL+R+XR)/2
strip('Lcv0',XL+R,xc,YB-.10,ZC+.14,math.radians(3),cw*(xc-XL-R),'L_coveB',.03); strip('Lcv9',xc,XR,YB-.10,ZC+.14,math.radians(3),cw*(XR-xc),'L_coveC',.03)
l=bpy.data.lights.new('Llamp','POINT'); l.energy=5.5; l.color=(1,.52,.21); l.shadow_soft_size=.05; o=bpy.data.objects.new('Llamp',l); o.location=(lx,ly,.22); link(o,'L_lamp')
# 昼：大きな開口（手前左上）と、斜めの日差し
area('Lday',(-1.2,-5.2,3.0),(math.radians(78),0,math.radians(-14)),2.6,2.2,900,(1,.95,.88),'L_day')
def beam(p,q,W,roll,c,col=(1,.84,.64),L=1.5):
    from mathutils import Quaternion as Q
    d=V(q)-V(p); Dq=d.length; d.normalize(); k=.35/Dq; rot=d.to_track_quat('-Z','Y')@Q((0,0,1),math.radians(roll))
    l=bpy.data.lights.new('beam','SPOT'); l.energy=W; l.color=col; l.shadow_soft_size=.004; l.spot_size=math.radians(75); l.spot_blend=.1; o=bpy.data.objects.new('beam',l); o.location=p; o.rotation_mode='QUATERNION'; o.rotation_quaternion=rot; link(o,c); o.visible_glossy=False
    h=L/2*k; e=[-.30*k,-.02*k,.10*k,.22*k]; B=.6
    vs=[];fs=[]
    for x0,x1,y0,y1 in ((-B,e[0],-B,B),(e[1],e[2],-B,B),(e[3],B,-B,B),(e[0],e[1],h,B),(e[0],e[1],-B,-h),(e[2],e[3],h,B),(e[2],e[3],-B,-h)):
        n=len(vs); vs+=[(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)]; fs.append((n,n+1,n+2,n+3))
    me=bpy.data.meshes.new('gobo'); me.from_pydata(vs,[],fs); me.materials.append(M['dark']); g=bpy.data.objects.new('gobo',me); g.location=V(p)+d*.35; g.rotation_mode='QUATERNION'; g.rotation_quaternion=rot; link(g,c)
    g.visible_camera=False;g.visible_diffuse=False;g.visible_glossy=False;g.visible_transmission=False; return o
beam((-1.75,.70,3.70),(.90,YB,2.55),2200,24,'L_sun')
beam((-1.75,1.75,3.70),(.60,4.2,2.55),700,22,'L_cold',(.74,.87,1),1.9)
area('Lcold',(1.3,-5.0,3.2),(math.radians(76),0,math.radians(16)),2.2,2.0,230,(.74,.86,1),'L_cold')
area('Lcold2',(-1.4,1.0,4.3),(0,math.radians(-14),0),.9,1.6,40,(.70,.84,1),'L_cold')
# ---------- カメラ
cd=bpy.data.cameras.new('cam'); cam=bpy.data.objects.new('cam',cd); S.collection.objects.link(cam); S.camera=cam
CZ=1.9; CD=8.0; cam.location=(0,YB-CD,CZ); cam.rotation_euler=(r90,0,0); Hb=9.6; zmid=(5.9-3.7)/2
cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=36*CD/Hb; cd.shift_y=(zmid-CZ)/Hb; cd.clip_start=.05
# ---------- 描く
S.render.resolution_x=1080; S.render.resolution_y=1920; S.cycles.device='CPU'; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'; S.cycles.use_light_tree=False; S.cycles.denoising_prefilter='ACCURATE'
S.cycles.max_bounces=8;S.cycles.diffuse_bounces=5;S.cycles.glossy_bounces=4;S.cycles.transparent_max_bounces=16;S.cycles.caustics_reflective=False;S.cycles.caustics_refractive=False;S.cycles.sample_clamp_indirect=6;S.cycles.blur_glossy=.5
S.render.use_persistent_data=True; S.view_settings.view_transform='Raw' if 'Raw' in [i.identifier for i in S.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
S.world=bpy.data.worlds.new('w'); S.world.use_nodes=True; S.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
vl=S.view_layers[0]; 
FIN=[c for c in COL if c.startswith('fin_')]; LIG=[c for c in COL if c.startswith('L_')]
def show(names):
    for n,c in COL.items(): c.hide_render = n not in names
def render(path,spp=64,pct=100,exr=True,data=False,border=None,thr=.01):
    S.cycles.samples=spp; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=thr; S.render.resolution_percentage=pct
    r=S.render; r.use_border=bool(border); r.use_crop_to_border=bool(border)
    if border: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=border
    f=r.image_settings
    if data: 
        vl.use_pass_z=True; vl.use_pass_position=True; vl.use_pass_normal=True; vl.use_pass_object_index=True; f.media_type='MULTI_LAYER_IMAGE'; f.file_format='OPEN_EXR_MULTILAYER'; f.color_depth='32'
    else:
        vl.use_pass_z=vl.use_pass_position=vl.use_pass_normal=vl.use_pass_object_index=False; f.media_type='IMAGE'; f.file_format='OPEN_EXR'; f.color_depth='16'; f.color_mode='RGB'
    t=path[:-4]+'.tmp.exr'; r.filepath=t; r.use_file_extension=False; bpy.ops.render.render(write_still=True); os.replace(t,path)
