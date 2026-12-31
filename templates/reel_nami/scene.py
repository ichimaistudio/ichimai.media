# 板の間と土壁に、戸のすき間から朝の光が走る部屋
import bpy,math,os,sys,time,numpy as np
from mathutils import Vector as V
sys.path.insert(0,'/root/nami');D='/root/nami/';from geo import *
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';C=S.cycles;C.device='CPU';FPS=30
EXT=np.load(D+'tex/ext.npz')
def grid(name,P,UV):
    h,w=P.shape[:2];me=bpy.data.meshes.new(name);n=h*w;me.vertices.add(n);me.vertices.foreach_set('co',P.astype(np.float32).ravel())
    i=np.arange(n,dtype=np.int32).reshape(h,w);q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);m=len(q)
    me.loops.add(4*m);me.loops.foreach_set('vertex_index',q.ravel());me.polygons.add(m);me.polygons.foreach_set('loop_start',np.arange(0,4*m,4,dtype=np.int32));me.polygons.foreach_set('loop_total',np.full(m,4,np.int32))
    me.update(calc_edges=True);me.shade_smooth();u=me.uv_layers.new(name='u');u.data.foreach_set('uv',UV.astype(np.float32).reshape(-1,2)[q.ravel()].ravel())
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);return o
def img(n,cs='Non-Color'):
    i=bpy.data.images.load(D+'tex/'+n+'.png');i.colorspace_settings.name=cs;return i
def newmat(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();o=nt.nodes.new('ShaderNodeOutputMaterial');b=nt.nodes.new('ShaderNodeBsdfPrincipled');nt.links.new(b.outputs[0],o.inputs[0]);return m,nt.nodes,nt.links,b
def tx(N,n,cs='Non-Color'):
    t=N.new('ShaderNodeTexImage');t.image=img(n,cs);t.interpolation='Linear';t.extension='EXTEND';return t.outputs[0]
q=float(os.environ.get('MESHQ','1'))
# 床
xs=np.arange(X0,X1,.0028*q);ys=np.concatenate([np.arange(Y0,1.5,.0021*q),np.arange(1.5,Y1,.0030*q)]);x,y=np.meshgrid(xs,ys);z=floor_h(x.astype(np.float32),y.astype(np.float32))
fl=grid('floor',np.stack([x,y,z],-1),np.stack([(x-X0)/(X1-X0),(y-Y0)/(Y1-Y0)],-1))
m,N,L,b=newmat('floor');L.new(tx(N,'fl_c','sRGB'),b.inputs['Base Color'])
mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=.20;mr.inputs[4].default_value=.62;L.new(tx(N,'fl_r'),mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.5
bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.55;bp.inputs['Distance'].default_value=.0011;L.new(tx(N,'fl_h'),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);fl.data.materials.append(m)
# 土壁
s,zz,H=wall_grid(-.44,DY,-.01,2.74,.0022*q);S0,S1,Z0,Z1=EXT['wl']
wl=grid('wall',np.stack([WX-H,s,zz],-1),np.stack([(s-S0)/(S1-S0),(zz-Z0)/(Z1-Z0)],-1))
m,N,L,b=newmat('wall');TINT=eval(os.environ.get('TINT','(.70,.67,.53)'));WM=N
mu=N.new('ShaderNodeMix');mu.data_type='RGBA';mu.blend_type='MULTIPLY';mu.inputs[0].default_value=1;L.new(tx(N,'wl_v'),mu.inputs[6]);mu.inputs[7].default_value=(*TINT,1)
ms=N.new('ShaderNodeMix');ms.data_type='RGBA';L.new(tx(N,'wl_s'),ms.inputs[0]);L.new(mu.outputs[2],ms.inputs[6]);ms.inputs[7].default_value=(.52,.40,.21,1);L.new(ms.outputs[2],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.93;b.inputs['Specular IOR Level'].default_value=.2
bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.6;bp.inputs['Distance'].default_value=.0016;L.new(tx(N,'wl_h'),bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);wl.data.materials.append(m)
# 戸・柱・上の梁・巾木
def flat(n,c,r=.6):
    m,N,L,b=newmat(n);tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs[3].default_value=(26,26,1.2);L.new(tc.outputs['Object'],mp.inputs[0]);no=N.new('ShaderNodeTexNoise');no.inputs['Detail'].default_value=6;L.new(mp.outputs[0],no.inputs[0]);cr=N.new('ShaderNodeMix');cr.data_type='RGBA';L.new(no.outputs[0],cr.inputs[0]);cr.inputs[6].default_value=(*[v*.45 for v in c],1);cr.inputs[7].default_value=(*[v*1.5 for v in c],1);L.new(cr.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=r;bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.3;bp.inputs['Distance'].default_value=.002;L.new(no.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);return m
DW=flat('dark',(.085,.050,.030))
def box(n,x0,x1,y0,y1,z0,z1,bev=.003,mat=DW):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];me=bpy.data.meshes.new(n);me.from_pydata(v,[],f);me.update();o=bpy.data.objects.new(n,me);S.collection.objects.link(o);me.materials.append(mat)
    if bev:md=o.modifiers.new('b','BEVEL');md.width=bev;md.segments=2
    return o
OX0,OZ=-1.75,2.16
box('post',WX-.065,WX+.05,DY-.012,DY+.10,-.02,3);box('postl',OX0-.12,OX0,DY-.012,DY+.10,-.02,3);box('lintel',OX0,WX,DY-.012,DY+.09,OZ,OZ+.12);box('up',-3,WX,DY,DY+.05,OZ+.1,3.2,0);box('left',-3,OX0-.1,DY,DY+.05,-.02,3.2,0)
door=bpy.data.objects.new('door',None);S.collection.objects.link(door)
for i in range(16):
    a=OX0+i*.178;o=box(f'd{i}',a+.0008,min(a+.1772,WX-.06),DY+.045,DY+.072,0,2.3,.0025);o.parent=door
box('back',OX0,WX-.06,DY+.074,DY+.085,.006,2.29,0).parent=door
for z_ in(.05,.78,1.5):o=box('r',OX0,WX-.06,DY+.024,DY+.046,z_,z_+.045,.003);o.parent=door
box('ceil',-3.2,WX+.1,-1.5,DY+.05,2.73,2.8,0)
for i in range(5):box('beam',-3,WX,.35+i*.86,.35+i*.86+.10,2.56,2.74,.004)
box('sill',OX0,WX,DY+.088,DY+.60,-.10,-.028,.004)
# 空（カメラと映り込みには、もやの庭。まわりの光は、うすい青）
SKY=D+'tex/sky.exr'
if not os.path.exists(SKY):
    import cv2;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1';import OpenEXR
    W_,H_=4096,2048;u,v=np.meshgrid((np.arange(W_)+.5)/W_,.5-(np.arange(H_)+.5)/H_);az=(u-.25)*360;el=v*180
    st=lambda e_,c_:np.stack([np.interp(el,e_,[k[i] for k in c_]) for i in range(3)],-1)
    c=st([-1,2,7,14,30,60],[(1.10,.50,.20),(1.05,.52,.24),(.86,.55,.36),(.60,.56,.52),(.34,.48,.62),(.20,.36,.56)])
    n=fb(az*.05+3,el*.45,4)[...,None];c=c*(1+.22*n*np.exp(-((el-9)/7)**2)[...,None])
    for k,(h0,am,fr,col,se) in enumerate([(3.3,3.0,.050,(.74,.40,.24),1),(1.9,2.6,.075,(.46,.27,.20),2),(.7,1.6,.13,(.24,.16,.13),3)]):
        t=h0+am*fb(az*fr+se*31.7,0*az+se*5.3,5)*1.7;a=1/(1+np.exp((el-t)/.09));mist=np.clip((el-(-1.0))/(t+1.6),0,1);tc=np.array(col)*mist[...,None]**.8+np.array([.98,.50,.24])*(1-mist[...,None]**.8);c=c*(1-a[...,None])+tc*a[...,None]
    g=1/(1+np.exp((el+.55)/.10));d_=np.clip(-el/16,0,1)[...,None];gc=np.array([.60,.34,.17])*(1-d_)**3+np.array([.16,.13,.07])*(1-(1-d_)**3);gc=gc*(1+.16*fb(az*.25,1.5/np.maximum(-el,.4)*14,3))[...,None];c=c*(1-g[...,None])+gc*g[...,None]
    OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':c.astype(np.float32)}).write(SKY)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;bg=N['Background'];AMB=N.new('ShaderNodeBackground');AMB.inputs[0].default_value=(.36,.62,1,1);AMB.inputs[1].default_value=.055
e=N.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(SKY);tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Generated'],e.inputs[0])
SD=N.new('ShaderNodeCombineXYZ');dt=N.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';L.new(tc.outputs['Generated'],dt.inputs[0]);L.new(SD.outputs[0],dt.inputs[1])
def glow(k,c):
    p=N.new('ShaderNodeMath');p.operation='SUBTRACT';L.new(dt.outputs['Value'],p.inputs[0]);p.inputs[1].default_value=1;q=N.new('ShaderNodeMath');q.operation='MULTIPLY';L.new(p.outputs[0],q.inputs[0]);q.inputs[1].default_value=k;x=N.new('ShaderNodeMath');x.operation='EXPONENT';L.new(q.outputs[0],x.inputs[0]);s=N.new('ShaderNodeVectorMath');s.operation='SCALE';s.inputs[0].default_value=c;L.new(x.outputs[0],s.inputs['Scale']);return s.outputs[0]
def add(a,b):
    q=N.new('ShaderNodeVectorMath');q.operation='ADD';L.new(a,q.inputs[0]);L.new(b,q.inputs[1]);return q.outputs[0]
L.new(add(add(e.outputs[0],glow(5200,(14,8.6,4.2))),glow(90,(1.5,.78,.32))),bg.inputs[0]);bg.inputs[1].default_value=1.35
lp=N.new('ShaderNodeLightPath');mx=N.new('ShaderNodeMixShader');ad=N.new('ShaderNodeMath');ad.operation='MAXIMUM';L.new(lp.outputs['Is Camera Ray'],ad.inputs[0]);L.new(lp.outputs['Is Glossy Ray'],ad.inputs[1])
L.new(ad.outputs[0],mx.inputs[0]);L.new(AMB.outputs[0],mx.inputs[1]);L.new(bg.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],N['World Output'].inputs[0])
# 日ざしと、戸口からの空の光
sd=bpy.data.lights.new('sun','SUN');sun=bpy.data.objects.new('sun',sd);S.collection.objects.link(sun);sd.energy=9;sd.color=(1,.58,.27);sd.angle=math.radians(.7);sun.visible_glossy=True
fd=bpy.data.lights.new('fill','AREA');fo=bpy.data.objects.new('fill',fd);S.collection.objects.link(fo);fd.shape='RECTANGLE';fd.color=(.62,.82,1);fo.rotation_euler=(math.radians(-90),0,0);fo.visible_camera=False;fo.visible_glossy=False
# カメラ
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));S.collection.objects.link(cam);S.camera=cam;cd=cam.data;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.dof.use_dof=True;cd.clip_start=.01;cd.clip_end=100;cam.rotation_mode='QUATERNION'
def render(path,spp=8,pct=100,thr=.04):
    r=S.render;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=pct;r.use_persistent_data=True
    C.samples=spp;C.use_adaptive_sampling=thr>0;C.adaptive_threshold=thr;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.denoising_input_passes='RGB_ALBEDO_NORMAL';C.denoising_prefilter='FAST'
    C.max_bounces=3;C.diffuse_bounces=2;C.glossy_bounces=2;C.sample_clamp_indirect=3;C.caustics_reflective=False;C.caustics_refractive=False;C.use_light_tree=False
    r.filepath=path;r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.image_settings.exr_codec='ZIP';bpy.ops.render.render(write_still=True)
