"""机の上の眼鏡。材質・光・カメラ。 python3 scene3.py <出力の前置き> <秒,秒,…> <幅> <サンプル>   … 下見"""
import bpy,numpy as np,math,sys,os,time
from mathutils import Vector
import common as C,light,caus
PI=math.pi;SUNC=np.array([1.,.90,.755]);ES=4.3
class N:
    def __init__(s,tree):s.t=tree;s.n=tree.nodes;s.n.clear()
    def __call__(s,typ,inp={},**kw):
        q=s.n.new(typ)
        for k,v in kw.items():setattr(q,k,v)
        for k,v in inp.items():
            i=q.inputs[k]
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,i)
            else:i.default_value=v
        return q
    def m(s,op,a,b=0.,c=0.):return s('ShaderNodeMath',{0:a,1:b,2:c},operation=op).outputs[0]
    def vm(s,op,a,b=(0,0,0)):q=s('ShaderNodeVectorMath',{0:a,1:b},operation=op);return q.outputs['Value' if op in('DOT_PRODUCT','LENGTH') else 0]
def mat(name):m=bpy.data.materials.new(name);m.use_nodes=True;return m,N(m.node_tree)
def tint(n,mm,ds):                                          # 模様 m と進んだ長さから、残る色を出す
    ch=[n.m('EXPONENT',n.m('MULTIPLY',n.m('MULTIPLY_ADD',mm,float(C.S1[i]-C.S0[i]),float(C.S0[i])),n.m('MULTIPLY',ds,-1.))) for i in range(3)]
    return n('ShaderNodeCombineColor',{0:ch[0],1:ch[1],2:ch[2]}).outputs[0]
def shadowmix(n,sh,col):
    lp=n('ShaderNodeLightPath');tr=n('ShaderNodeBsdfTransparent',{'Color':col});return n('ShaderNodeMixShader',{0:lp.outputs['Is Shadow Ray'],1:sh,2:tr.outputs[0]}).outputs[0]
def acetate(name,surf_ds,scat_ds,scat=.07):
    m,n=mat(name);mm=n('ShaderNodeAttribute',attribute_name='m').outputs['Fac'];tc=n('ShaderNodeTexCoord')
    fine=n('ShaderNodeTexNoise',{'Vector':tc.outputs['Object'],'Scale':14,'Detail':5});rg=n('ShaderNodeMapRange',{'Value':fine.outputs[0],'From Min':.35,'From Max':.7,'To Min':.008,'To Max':.05})
    bm=n('ShaderNodeBump',{'Height':n('ShaderNodeTexNoise',{'Vector':tc.outputs['Object'],'Scale':2.2,'Detail':2}).outputs[0],'Strength':.03,'Distance':.1})
    c1=tint(n,mm,surf_ds);g=n('ShaderNodeBsdfPrincipled',{'Base Color':c1,'Transmission Weight':1,'IOR':1.49,'Roughness':rg.outputs[0],'Normal':bm.outputs[0]})
    c2=tint(n,mm,scat_ds);tl=n('ShaderNodeBsdfTranslucent',{'Color':c2});df=n('ShaderNodeBsdfDiffuse',{'Color':c2});q=n('ShaderNodeMixShader',{0:.25,1:tl.outputs[0],2:df.outputs[0]})
    mx=n('ShaderNodeMixShader',{0:scat,1:g.outputs[0],2:q.outputs[0]});n('ShaderNodeOutputMaterial',{'Surface':shadowmix(n,mx.outputs[0],tint(n,mm,surf_ds*1.0))});return m
def shell(ds):
    m,n=mat('shell');mm=n('ShaderNodeAttribute',attribute_name='m').outputs['Fac'];g=n('ShaderNodeNewGeometry');nv=n.m('ABSOLUTE',n.vm('DOT_PRODUCT',g.outputs['Normal'],g.outputs['Incoming']))
    k=n('ShaderNodeMapRange',{'Value':nv,'From Min':.02,'From Max':.42},interpolation_type='SMOOTHSTEP').outputs[0];l=n.m('MULTIPLY',n.m('DIVIDE',ds,n.m('MAXIMUM',nv,.5)),k)
    tr=n('ShaderNodeBsdfTransparent',{'Color':tint(n,mm,l)});n('ShaderNodeOutputMaterial',{'Surface':tr.outputs[0]});return m
def metal(name,col,r):
    m,n=mat(name);tc=n('ShaderNodeTexCoord');a=n('ShaderNodeTexNoise',{'Vector':n('ShaderNodeMapping',{'Vector':tc.outputs['Object'],'Scale':(9,1.,9)}).outputs[0],'Scale':1.6,'Detail':1})
    rr=n('ShaderNodeMapRange',{'Value':a.outputs[0],'From Min':.3,'From Max':.7,'To Min':r-.03,'To Max':r+.05});p=n('ShaderNodeBsdfPrincipled',{'Base Color':(*col,1),'Metallic':1,'Roughness':rr.outputs[0]});n('ShaderNodeOutputMaterial',{'Surface':p.outputs[0]});return m
def world():
    W,H=1024,512;ph=((np.arange(W)+.5)/W-.5)*2*PI;th=((np.arange(H)+.5)/H-.5)*PI;PH,TH=np.meshgrid(ph,th)
    # Blender の背景：u=0.5 が +x 向き… を実際の向き(dx,dy,dz)で書く
    d=np.stack([np.cos(PH)*np.cos(TH),-np.sin(PH)*np.cos(TH),np.sin(TH)],-1)
    img=np.zeros((H,W,3));z=d[...,2:3];img[:]=np.array([.040,.036,.034])*(.65+.35*np.clip(z,0,1))
    img*=1+.5*np.clip(d[...,1:2],-1,1)                               # 窓のある奥がわずかに明るい
    def box(dr,up,w,h,col,soft=.06):
        nonlocal img
        f=Vector(dr).normalized();r=f.cross(Vector(up)).normalized();q=r.cross(f);c=d@np.array(f);x=(d@np.array(r))/np.maximum(c,1e-3);y=(d@np.array(q))/np.maximum(c,1e-3)
        m=(c>0)*C.ss(w+soft,w-soft,np.abs(x))*C.ss(h+soft,h-soft,np.abs(y));img=img*(1-m[...,None])+m[...,None]*np.array(col)
    box((-.45,1,.75),(0,0,1),.16,.22,(1.9,1.85,1.8),.05)              # 奥の窓
    box((.95,.45,.5),(0,0,1),.035,.9,(1.6,1.58,1.55),.03)               # 右の細い光
    box((-.9,-.5,.6),(0,0,1),.025,1.,(1.5,1.5,1.5),.02)              # 左手前の細い光
    box((.1,-.75,1.1),(1,0,0),.03,.6,(1.3,1.27,1.25),.04)              # 手前の上
    im=bpy.data.images.new('env',W,H,float_buffer=True);im.colorspace_settings.name='Linear Rec.709';im.pixels.foreach_set(np.concatenate([img,np.ones((H,W,1))],-1).astype('f4').ravel());im.pack()
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;n=N(w.node_tree);e=n('ShaderNodeTexEnvironment');e.image=im;b=n('ShaderNodeBackground',{'Color':e.outputs[0]});n('ShaderNodeOutputWorld',{'Surface':b.outputs[0]});w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=512
def newimg(name,w,h):im=bpy.data.images.new(name,w,h,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color';return im
GX0,GY0,GS,GN=-40.,-40.,80.,800                      # 光の窓の絵（机の座標・80cm角）
def table():
    m,n=mat('table');geo=n('ShaderNodeNewGeometry');P=geo.outputs['Position'];xyz=n('ShaderNodeSeparateXYZ',{0:P})
    def tx(name,f):
        a=np.load(C.B+f);h,w=a.shape[:2];im=newimg(name,w,h);px=np.ones((h,w,4),'f4');px[...,:3]=a;im.pixels.foreach_set(px.ravel());im.update();del a,px
        t=n('ShaderNodeTexImage',{'Vector':n.vm('DIVIDE',P,(32.,32.,1.))},extension='REPEAT');t.image=im;return t.outputs[0]
    bm=n.vm('NORMALIZE',tx('tabn','tab_n.npy'));al=tx('taba','tab_a.npy')
    L=n('ShaderNodeCombineXYZ');L.name='L';dl=n.m('MAXIMUM',n.vm('DOT_PRODUCT',bm,L.outputs[0]),0.)
    def im(name,w,hh,x0,y0,sx,sy):
        uv=n('ShaderNodeCombineXYZ',{0:n.m('DIVIDE',n.m('SUBTRACT',xyz.outputs[0],x0),sx),1:n.m('DIVIDE',n.m('SUBTRACT',xyz.outputs[1],y0),sy)}).outputs[0]
        t=n('ShaderNodeTexImage',{'Vector':uv},extension='CLIP' if name=='lm' else 'EXTEND',interpolation='Linear');t.image=newimg(name,w,hh);return t.outputs[0]
    g=im('gobo',GN,GN,GX0,GY0,GS,GS);l=im('lm',caus.NX,caus.NY,caus.X0,caus.Y0,caus.NX*caus.PX,caus.NY*caus.PX)
    e=n.vm('MULTIPLY',n.vm('ADD',g,l),al);e=n.vm('MULTIPLY',e,tuple(SUNC*ES/PI));sc=n('ShaderNodeVectorMath',{0:e,'Scale':dl},operation='SCALE').outputs[0]
    em=n('ShaderNodeEmission',{'Color':sc});df=n('ShaderNodeBsdfDiffuse',{'Color':al,'Normal':bm});n('ShaderNodeOutputMaterial',{'Surface':n('ShaderNodeAddShader',{0:em.outputs[0],1:df.outputs[0]}).outputs[0]});m.cycles.emission_sampling='NONE'
    me=bpy.data.meshes.new('table');A=90;me.from_pydata([(-A,-A,0),(A,-A,0),(A,A,0),(-A,A,0)],[],[(0,1,2,3)]);me.materials.append(m);o=bpy.data.objects.new('table',me);bpy.context.collection.objects.link(o);return o,L
def blocker():                                               # 日ざしの窓の形。眼鏡に当たる光だけを、机と同じ形で切る
    m,n=mat('gob');geo=n('ShaderNodeNewGeometry');of=n('ShaderNodeCombineXYZ');p=n.vm('SUBTRACT',geo.outputs['Position'],of.outputs[0]);x=n('ShaderNodeSeparateXYZ',{0:p})
    uv=n('ShaderNodeCombineXYZ',{0:n.m('DIVIDE',n.m('SUBTRACT',x.outputs[0],GX0),GS),1:n.m('DIVIDE',n.m('SUBTRACT',x.outputs[1],GY0),GS)}).outputs[0];t=n('ShaderNodeTexImage',{'Vector':uv},extension='EXTEND');t.image=bpy.data.images['gobo']
    n('ShaderNodeOutputMaterial',{'Surface':n('ShaderNodeBsdfTransparent',{'Color':t.outputs[0]}).outputs[0]})
    me=bpy.data.meshes.new('gob');A=300;me.from_pydata([(-A,-A,0),(A,-A,0),(A,A,0),(-A,A,0)],[],[(0,1,2,3)]);me.materials.append(m);o=bpy.data.objects.new('gob',me);bpy.context.collection.objects.link(o);o.location=(0,0,30)
    for a in ('camera','diffuse','glossy','transmission','volume_scatter'):setattr(o,'visible_'+a,False)
    return of
def setup(res,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=res;r.fps=30
    c=sc.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=False;c.sampling_pattern='TABULATED_SOBOL';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE'
    c.use_light_tree=False;c.max_bounces=10;c.transmission_bounces=9;c.glossy_bounces=4;c.diffuse_bounces=1;c.transparent_max_bounces=64;c.volume_bounces=0;c.caustics_reflective=False;c.caustics_refractive=True;c.blur_glossy=.5;c.sample_clamp_indirect=5;c.sample_clamp_direct=9;r.use_persistent_data=True
    r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.image_settings.exr_codec='ZIP';r.image_settings.color_mode='RGB';sc.view_settings.view_transform='Standard'
    world();M={'ac':acetate('ac',.03,.11),'tip':acetate('tip',.13,.16),'sh':shell(.052),'ti':metal('ti',(.62,.575,.52),.25),'ti2':metal('ti2',(.60,.555,.50),.32)}
    m,n=mat('glass');p=n('ShaderNodeBsdfPrincipled',{'Base Color':(1,1,1,1),'Transmission Weight':1,'IOR':1.09,'Roughness':0,'Coat Weight':1,'Coat IOR':1.5,'Coat Roughness':0,'Coat Tint':(1,1,1,1)});n('ShaderNodeOutputMaterial',{'Surface':shadowmix(n,p.outputs[0],(.95,.965,.96,1))});M['glass']=m
    m,n=mat('tis');p=n('ShaderNodeBsdfPrincipled',{'Base Color':(.62,.575,.52,1),'Metallic':1,'Roughness':.24});n('ShaderNodeOutputMaterial',{'Surface':p.outputs[0]});M['tis']=m
    m,n=mat('pad');p=n('ShaderNodeBsdfPrincipled',{'Base Color':(.99,.965,.92,1),'Transmission Weight':.94,'IOR':1.42,'Roughness':.05});n('ShaderNodeOutputMaterial',{'Surface':shadowmix(n,p.outputs[0],(.85,.82,.77,1))});M['pad']=m
    L=[('front','geo2','ac')]+[(f'sh{i}','geo2','sh') for i in (1,2,3,4)]+[(f'{k}_{s}','geo',mm) for k,mm in (('wire','tis'),('lens','glass'),('pad','pad'),('arm','ti'),('hingeA','ti2'),('hingeB','ti2'),('temple','ti2'),('core','ti'),('tip','tip')) for s in 'RL']
    for nme,d,mm in L:
        v,nr,f=C.load(nme,d);v0=v;v=C.place(v);nr=nr@C.R.T;me=bpy.data.meshes.new(nme);f=np.asarray(f)
        if f.shape[1]==4 and (f[:,2]==f[:,3]).any():t=f[:,2]==f[:,3];fc=[*map(tuple,f[~t].tolist()),*map(tuple,f[t][:,:3].tolist())]
        else:fc=f.tolist()
        me.from_pydata(v.tolist(),[],fc);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update()
        a=me.attributes.new('custom_normal','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',nr.astype('f4').ravel())
        if mm in('ac','sh','tip'):a=me.attributes.new('m','FLOAT','POINT');a.data.foreach_set('value',C.pattern(v0).astype('f4'))
        me.materials.append(M[mm]);o=bpy.data.objects.new(nme,me);bpy.context.collection.objects.link(o)
    # ねじ
    v,nr,f=C.load('screw')
    for s in (1,-1):
        me=bpy.data.meshes.new('screw');me.from_pydata(C.place(v+[s*6.62,.98,1.10]).tolist(),[],f.tolist());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.materials.append(M['ti']);o=bpy.data.objects.new('screw',me);bpy.context.collection.objects.link(o)
    tb,Ln=table();of=blocker()
    S=bpy.data.lights.new('sun','SUN');S.energy=ES;S.angle=math.radians(1.6);S.color=SUNC;s=bpy.data.objects.new('sun',S);bpy.context.collection.objects.link(s)
    col=bpy.data.collections.new('nosun');s.light_linking.receiver_collection=col;col.objects.link(tb);col.collection_objects[0].light_linking.link_state='EXCLUDE'
    cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);bpy.context.collection.objects.link(cam);sc.camera=cam;cd.sensor_fit='HORIZONTAL';cd.sensor_width=36;cd.dof.use_dof=True;cam.rotation_mode='QUATERNION'
    return dict(sc=sc,cam=cam,sun=s,Ln=Ln,of=of)
def setlight(R,t,D):
    L=C.sun(t);R['sun'].rotation_euler=Vector(-L).to_track_quat('-Z','Y').to_euler()
    for i in range(3):R['Ln'].inputs[i].default_value=L[i];R['of'].inputs[i].default_value=(L*30/L[2])[i] if i<2 else 0
    g=GX0+(np.arange(GN)+.5)*GS/GN;x,y=np.meshgrid(g,g);G=light.gobo(x,y,t).astype('f4');swap(R,'gobo',np.repeat(G[...,None],3,2));swap(R,'lm',D)
def swap(R,name,a):                                       # 絵は毎回新しく作って差しかえる（書きかえだけでは、描くときに反映されない）
    h,w=a.shape[:2];px=np.ones((h,w,4),'f4');px[...,:3]=a;R['k']=R.get('k',0)+1;im=newimg(f"{name}_{R['k']}",w,h);im.pixels.foreach_set(px.ravel());im.update();im.pack()
    old=set()
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and n.image.name.split('_')[0]==name:old.add(n.image);n.image=im
    for o in old:bpy.data.images.remove(o)
def setcam(R,t,key=None):
    import cam
    p,tg,w,fs,fd=cam.cam(t);o=R['cam'];o.location=p;v=Vector(tg)-Vector(p);o.rotation_quaternion=v.to_track_quat('-Z','Y');d=v.length;o.data.lens=36*d/w;o.data.dof.aperture_fstop=fs;o.data.dof.focus_distance=fd
    if key is not None:
        o.keyframe_insert('location',frame=key);o.keyframe_insert('rotation_quaternion',frame=key);o.data.keyframe_insert('lens',frame=key);o.data.dof.keyframe_insert('focus_distance',frame=key);o.data.dof.keyframe_insert('aperture_fstop',frame=key)
if __name__=='__main__':
    pre,ts,w,spp=sys.argv[1],[float(x) for x in sys.argv[2].split(',')],int(sys.argv[3]),int(sys.argv[4]);t0=time.time()
    R=setup((w,w*16//9),spp);print('setup',time.time()-t0,flush=True);T=caus.Tr()
    for t in ts:
        t1=time.time();D=T.run(C.sun(t),5.,gob=lambda x,y:light.gobo(x,y,t));setlight(R,t,D);setcam(R,t);[setattr(R['sc'].cycles,k,v) for k,v in eval(os.environ.get('CY','{}')).items()];R['sc'].render.filepath=f'{pre}{t:05.2f}.exr';t2=time.time();bpy.ops.render.render(write_still=True);print(t,round(t2-t1,1),round(time.time()-t2,1),flush=True)
