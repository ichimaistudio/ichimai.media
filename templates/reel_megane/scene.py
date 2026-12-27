"""眼鏡の場面（材質・光・背景・カメラ）。anim.py と still から使う"""
import bpy,numpy as np,math,pathlib
from mathutils import Matrix,Vector,Euler
SEC=88.0;WY=27.0                                      # 背景（ページの面）の奥行き
def smooth(a,b,x):x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
class N:                                     # ノードを短く書く
    def __init__(s,tree):s.t=tree;s.n=tree.nodes;s.n.clear()
    def __call__(s,typ,inp={},**kw):
        q=s.n.new(typ)
        for k,v in kw.items():setattr(q,k,v)
        for k,v in inp.items():
            i=q.inputs[k]
            if isinstance(v,bpy.types.NodeSocket):s.t.links.new(v,i)
            else:i.default_value=v
        return q
def mat(name):m=bpy.data.materials.new(name);m.use_nodes=True;return m,N(m.node_tree)
def ramp(n,fac,stops,interp='B_SPLINE'):
    r=n('ShaderNodeValToRGB',{'Fac':fac});e=r.color_ramp;e.interpolation=interp
    while len(e.elements)<len(stops):e.elements.new(.5)
    for q,(p,c) in zip(e.elements,stops):q.position=p;q.color=(*c,1)
    return r.outputs[0]
def world(path,strength=1.0):
    W,H=1536,768;u=(np.arange(W)+.5)/W;v=(np.arange(H)+.5)/H
    ph=(u-.5)*2*np.pi;th=(v-.5)*np.pi;PH,TH=np.meshgrid(ph,th)
    d=np.stack([-np.cos(PH)*np.cos(TH),np.sin(PH)*np.cos(TH),np.sin(TH)],-1)
    img=np.zeros((H,W,3));
    z=d[...,2:3];img[:]=np.array([.075,.070,.064])*(.7+.3*z)            # 全体の弱い明るさ（黒つぶれを防ぐ）
    # 床の暖かい照り返し
    img+=np.array([.10,.075,.05])*np.clip(-z,0,1)**1.5
    def box(dir_,up,w,h,col,soft=.06,grad=0):
        f=Vector(dir_).normalized();r=f.cross(Vector(up)).normalized();q=r.cross(f)
        c=d@np.array(f);x=(d@np.array(r))/np.maximum(c,1e-3);y=(d@np.array(q))/np.maximum(c,1e-3)
        m=(c>0)*smooth(w+soft,w-soft,np.abs(x))*smooth(h+soft,h-soft,np.abs(y));m=m*(1+grad*y/h)
        nonlocal img;img=img*(1-m[...,None])+m[...,None]*np.array(col)
    # 注意：ここの向きは、実際の場面では上から見て180度まわる（x と y の正負が逆になる）。見た目で決めた値なので、このまま使う
    box((-.86,-.30,.85),(0,0,1),.20,.62,(8.0,7.7,7.2),.12,.5)          # 主（場面では右うしろの上）
    box((.98,-.30,.10),(0,0,1),.075,1.3,(3.4,3.3,3.1),.06)               # 場面では左うしろの帯
    box((.74,-.85,.05),(0,0,1),.018,1.2,(5,4.85,4.6),.012)               # さらに細い帯
    box((-.95,.50,.05),(0,0,1),.06,1.2,(8,7.9,7.7),.05)               # 場面では右手前の帯。金属の縁に走る光
    box((.20,.85,.90),(1,0,0),.10,.70,(4.2,4.0,3.7),.14)                 # 場面では手前の上
    box((.95,.65,-.2),(0,0,1),.022,.95,(4.4,4.35,4.3),.02)                  # 場面では左手前。レンズと枠の面を横切る細い光
    box((-.2,-.75,-1.),(1,0,0),.10,.22,(.5,.42,.33),.10)              # 下からの弱い光
    im=bpy.data.images.new('env',W,H,float_buffer=True);im.colorspace_settings.name='Linear Rec.709'
    im.pixels.foreach_set(np.concatenate([img,np.ones((H,W,1))],-1).astype('f4').ravel());im.pack()
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;n=N(w.node_tree)
    e=n('ShaderNodeTexEnvironment');e.image=im;b=n('ShaderNodeBackground',{'Color':e.outputs[0],'Strength':strength});n('ShaderNodeOutputWorld',{'Surface':b.outputs[0]})
    w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=1024
def shadowmix(n,sh,col):
    lp=n('ShaderNodeLightPath');tr=n('ShaderNodeBsdfTransparent',{'Color':col});return n('ShaderNodeMixShader',{0:lp.outputs['Is Shadow Ray'],1:sh,2:tr.outputs[0]}).outputs[0]
def materials():
    M={}
    # --- べっ甲柄（生地の中まで続く模様。透ける琥珀と濃い茶）
    m,n=mat('acetate');tc=n('ShaderNodeTexCoord');mp=n('ShaderNodeMapping',{'Vector':tc.outputs['Object'],'Scale':(1,1.25,1.0),'Rotation':(.3,.5,.4),'Location':(3.1,.4,1.7)})
    n1=n('ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':.62,'Detail':3.5,'Roughness':.52,'Distortion':.9});n2=n('ShaderNodeTexNoise',{'Vector':mp.outputs[0],'Scale':2.6,'Detail':5,'Roughness':.6,'Distortion':.5})
    f=n('ShaderNodeMath',{0:n1.outputs[0],1:n('ShaderNodeMath',{0:n2.outputs[0],1:.16},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0]
    col=ramp(n,f,[(.38,(1.0,.76,.26)),(.49,(.95,.50,.07)),(.555,(.60,.165,.012)),(.605,(.12,.018,.004)),(.70,(.022,.005,.003))],'EASE')
    fine=n('ShaderNodeTexNoise',{'Vector':tc.outputs['Object'],'Scale':9,'Detail':6});rg=n('ShaderNodeMapRange',{'Value':fine.outputs[0],'From Min':.3,'From Max':.7,'To Min':.02,'To Max':.055})
    bm=n('ShaderNodeBump',{'Height':n('ShaderNodeTexNoise',{'Vector':tc.outputs['Object'],'Scale':1.6,'Detail':2}).outputs[0],'Strength':.035,'Distance':.1})
    g=n('ShaderNodeBsdfPrincipled',{'Base Color':col,'Transmission Weight':1,'IOR':1.49,'Roughness':rg.outputs[0],'Normal':bm.outputs[0],'Coat Weight':1.0,'Coat Roughness':.012})
    ss=n('ShaderNodeBsdfTranslucent',{'Color':col});di=n('ShaderNodeBsdfDiffuse',{'Color':col});gl=n('ShaderNodeMixShader',{0:.12,1:ss.outputs[0],2:di.outputs[0]})
    mx=n('ShaderNodeMixShader',{0:.26,1:g.outputs[0],2:gl.outputs[0]})
    sc=n('ShaderNodeMixRGB',{0:.35,1:col,2:(1,.8,.5,1)})
    va=n('ShaderNodeVolumeAbsorption',{'Color':(.97,.62,.22,1),'Density':.45})
    n('ShaderNodeOutputMaterial',{'Surface':shadowmix(n,mx.outputs[0],sc.outputs[0]),'Volume':va.outputs[0]});M['acetate']=m
    # --- チタン（細いヘアライン・ごく小さなムラ）
    m,n=mat('ti');tc=n('ShaderNodeTexCoord')
    a=n('ShaderNodeTexNoise',{'Vector':n('ShaderNodeMapping',{'Vector':tc.outputs['Object'],'Scale':(9,1.0,9)}).outputs[0],'Scale':1.6,'Detail':1});b=n('ShaderNodeTexNoise',{'Vector':tc.outputs['Object'],'Scale':3,'Detail':4})
    r=n('ShaderNodeMath',{0:n('ShaderNodeMapRange',{'Value':a.outputs[0],'From Min':.3,'From Max':.7,'To Min':.17,'To Max':.23}).outputs[0],1:n('ShaderNodeMapRange',{'Value':b.outputs[0],'From Min':.3,'From Max':.7,'To Min':-.02,'To Max':.07}).outputs[0]},operation='ADD')
    bm=n('ShaderNodeBump',{'Height':a.outputs[0],'Strength':.0,'Distance':.001})
    p=n('ShaderNodeBsdfPrincipled',{'Base Color':(.60,.555,.50,1),'Metallic':1,'Roughness':r.outputs[0],'Normal':bm.outputs[0]});n('ShaderNodeOutputMaterial',{'Surface':p.outputs[0]});M['ti']=m
    # --- レンズ（反射を抑える膜の、ごく淡い色）
    m,n=mat('glass');p=n('ShaderNodeBsdfPrincipled',{'Base Color':(1,1,1,1),'Transmission Weight':1,'IOR':1.53,'Roughness':0,'Thin Film Thickness':116,'Thin Film IOR':1.36})
    va=n('ShaderNodeVolumeAbsorption',{'Color':(.62,.86,.80,1),'Density':.10})
    n('ShaderNodeOutputMaterial',{'Surface':shadowmix(n,p.outputs[0],(.93,.95,.94,1)),'Volume':va.outputs[0]});M['glass']=m
    # --- 鼻あて
    m,n=mat('pad');p=n('ShaderNodeBsdfPrincipled',{'Base Color':(.99,.965,.92,1),'Transmission Weight':.92,'IOR':1.42,'Roughness':.05});n('ShaderNodeOutputMaterial',{'Surface':shadowmix(n,p.outputs[0],(.85,.82,.77,1))});M['pad']=m
    return M
PARTS={'front':'acetate','wire':'ti_s','lens':'glass','pad':'pad','arm':'ti_s','hingeA':'ti2','hingeB':'ti2','screw':'ti_s','temple':'ti2','core':'ti_s','tip':'acetate'}
def load(geo):
    M=materials();O={};root=bpy.data.objects.new('root',None);bpy.context.collection.objects.link(root)
    def add(name,file,m):
        d=np.load(pathlib.Path(geo)/(file+'.npz'));v,nr,f=d['v'],d['n'],d['f'];me=bpy.data.meshes.new(name)
        if f.shape[1]==4 and (f[:,2]==f[:,3]).any():
            t=f[:,2]==f[:,3];faces=[*map(tuple,f[~t]),*map(tuple,f[t][:,:3])]
        else:faces=f.tolist()
        me.from_pydata(v.tolist(),[],faces);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.update();a=me.attributes.new('custom_normal','FLOAT_VECTOR','POINT');a.data.foreach_set('vector',nr.ravel())
        me.materials.append(M[m]);o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.parent=root;o.rotation_mode='XYZ';O[name]=o
    MT=M['ti'].copy();MT.name='ti2';M['ti2']=MT                          # 広い面はつやを少し落とす
    q=[x for x in MT.node_tree.nodes if x.type=='MAP_RANGE' and abs(x.inputs['To Min'].default_value-.17)<1e-3][0];q.inputs['To Min'].default_value=.27;q.inputs['To Max'].default_value=.36
    MS=bpy.data.materials.new('ti_s');MS.use_nodes=True;n=N(MS.node_tree);p=n('ShaderNodeBsdfPrincipled',{'Base Color':(.62,.575,.52,1),'Metallic':1,'Roughness':.24});n('ShaderNodeOutputMaterial',{'Surface':p.outputs[0]});M['ti_s']=MS   # 細い部品は模様なし（粒立って見えるため）
    for k,m in PARTS.items():
        if k=='front':add('front','front',m)
        elif k=='screw':
            for s in 'RL':add('screw_'+s,'screw',m)
        else:
            for s in 'RL':add(f'{k}_{s}',f'{k}_{s}',m)
    return root,O
HX,HY,HZ=6.62,.98,1.10
TIPDIR=np.array([0,.93,-.36]);
def explode(O,e,extra={}):
    """e: 部品のまとまりごとの開き具合 0〜1"""
    E=lambda k:float(e[k] if isinstance(e,dict) else e)
    OFF={'front':(0,-7.0,0),'lens':(.25,-4.4,0),'wire':(.10,-1.9,0),'arm':(-.15,.5,0),'pad':(-.15,1.5,-.25),'hingeA':(.25,1.5,0),'hingeB':(.45,4.0,0),'temple':(.45,5.6,0),'core':(.45,5.6,0)}
    for n,o in O.items():
        k,_,s=n.partition('_');sg=-1 if s=='L' else 1
        if k=='screw':
            q=E('screw');lift=2.3*q;turn=-sg*lift/.052*.32*2*math.pi*.5
            a=E('hingeB');o.location=(sg*(HX+.35*a),HY+2.75*a,HZ+lift);o.rotation_euler=(0,0,turn)
        elif k=='tip':
            a=E('temple');q=E('tip');o.location=(sg*.45*a,5.6*a+TIPDIR[1]*5.6*q,TIPDIR[2]*5.6*q)
        else:
            a=E(k);x,y,z=OFF[k];o.location=(sg*x*a if k!='front' else 0,y*a,z*a)
def setup(geo,wall_png,res=(720,1280),spp=32,tint=(.905,.875,.820),ink=(.030,.027,.024)):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
    r=sc.render;r.engine='CYCLES';r.resolution_x,r.resolution_y=res;r.resolution_percentage=100;r.fps=30
    c=sc.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=False;c.sampling_pattern='TABULATED_SOBOL';c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE'
    c.use_light_tree=False;c.max_bounces=12;c.transmission_bounces=12;c.glossy_bounces=4;c.diffuse_bounces=2;c.transparent_max_bounces=16;c.volume_bounces=0
    c.caustics_reflective=False;c.caustics_refractive=True;c.blur_glossy=.6;c.sample_clamp_indirect=6;c.sample_clamp_direct=3.5;r.use_persistent_data=True
    sc.view_settings.view_transform='Standard';sc.view_settings.look='None'
    world(None,1.0);root,O=load(geo)
    # 光（背景に色のついた影を落とす）
    L=bpy.data.lights.new('sun','SUN');L.energy=1.9;L.angle=math.radians(10);L.color=(1,.95,.87);s=bpy.data.objects.new('sun',L);bpy.context.collection.objects.link(s);s.visible_glossy=False;s.rotation_euler=Vector((.20,1,-.40)).to_track_quat('-Z','Y').to_euler()
    # ページの面（文字）。横 24 = 画像の幅
    m,n=mat('wall');tc=n('ShaderNodeTexCoord');im=n('ShaderNodeTexImage',extension='EXTEND');im.image=bpy.data.images.load(str(wall_png));im.image.colorspace_settings.name='Non-Color'
    n.t.links.new(tc.outputs['UV'],im.inputs[0])
    op=n('ShaderNodeValue');op.name='ink';op.outputs[0].default_value=1
    fac=n('ShaderNodeMath',{0:n('ShaderNodeMath',{0:1,1:im.outputs[0]},operation='SUBTRACT').outputs[0],1:op.outputs[0]},operation='MULTIPLY')
    # 画面の中の位置で決まる光だまり（中心が明るく、外が暗い）
    geo_=n('ShaderNodeNewGeometry');gm=n('ShaderNodeMapping',{'Vector':geo_.outputs['Position'],'Scale':(1/20,0,1/28),'Location':(0,0,-.05)});gm.name='glow'
    ln=n('ShaderNodeVectorMath',{0:gm.outputs[0]},operation='LENGTH');gr=n('ShaderNodeMapRange',{'Value':ln.outputs['Value'],'From Min':0,'From Max':1.2,'To Min':1,'To Max':0},interpolation_type='SMOOTHERSTEP')
    pg=n('ShaderNodeMixRGB',{0:gr.outputs[0],1:(.0046,.0040,.0038,1),2:(.0265,.0185,.0140,1)});pg.name='page'
    wc=n('ShaderNodeMixRGB',{0:fac.outputs[0],1:pg.outputs[0],2:(.86,.80,.70,1)})
    dark=n('ShaderNodeEmission',{'Color':wc.outputs[0]})
    # 下の段（明るいページ）。影が落ちるよう、半分は光を受ける面にする
    lc=n('ShaderNodeMixRGB',{0:n('ShaderNodeMapRange',{'Value':ln.outputs['Value'],'From Min':.1,'From Max':1.5,'To Min':0,'To Max':1}).outputs[0],1:(.80,.812,.825,1),2:(.735,.745,.755,1)})
    light=n('ShaderNodeAddShader',{0:n('ShaderNodeBsdfDiffuse',{'Color':lc.outputs[0]}).outputs[0],1:n('ShaderNodeEmission',{'Color':lc.outputs[0],'Strength':.13}).outputs[0]})
    sz=n('ShaderNodeSeparateXYZ',{0:tc.outputs['Object']});sv=n('ShaderNodeValue');sv.outputs[0].default_value=-SEC;sec=n('ShaderNodeMath',{0:sz.outputs[2],1:sv.outputs[0]},operation='LESS_THAN')
    ad=n('ShaderNodeMixShader',{0:sec.outputs[0],1:dark.outputs[0],2:light.outputs[0]})
    n('ShaderNodeOutputMaterial',{'Surface':ad.outputs[0]})
    me=bpy.data.meshes.new('wall');A=300;me.from_pydata([(-A,0,-A),(A,0,-A),(A,0,A),(-A,0,A)],[],[(0,1,2,3)]);uv=me.uv_layers.new();w=im.image.size[0];h=im.image.size[1];tw,th=24.,24.*h/w
    for i,(x,z) in enumerate([(-A,-A),(A,-A),(A,A),(-A,A)]):uv.data[i].uv=(x/tw+.5,1+z/th)
    me.materials.append(m);wl=bpy.data.objects.new('wall',me);bpy.context.collection.objects.link(wl);wl.location=(0,WY,8);wl.visible_shadow=False;wl.visible_glossy=False;wl.visible_diffuse=False
    # カメラ
    cd=bpy.data.cameras.new('cam');cam=bpy.data.objects.new('cam',cd);bpy.context.collection.objects.link(cam);sc.camera=cam;cd.sensor_fit='VERTICAL';cd.sensor_height=36;cd.dof.use_dof=True;cd.dof.aperture_blades=0
    cam.rotation_mode='QUATERNION';root.rotation_mode='QUATERNION'
    return dict(sc=sc,root=root,O=O,wall=wl,cam=cam,sun=s,ink=op,sec=sv.outputs[0])
def pose(R,st):
    """st: cam(x,y,z) look(x,y,z) lens focus fstop rot(度) loc ex wallz ink"""
    root,cam=R['root'],R['cam'];root.location=st['loc'];root.rotation_quaternion=Euler([math.radians(a) for a in st['rot']],'YXZ' if False else 'XYZ').to_quaternion()
    cam.location=st['cam'];cam.rotation_quaternion=(Vector(st['look'])-Vector(st['cam'])).to_track_quat('-Z','Y');cam.data.lens=st['lens'];cam.data.dof.focus_distance=st['focus'];cam.data.dof.aperture_fstop=st['fstop']
    explode(R['O'],st['ex']);R['wall'].location=(st.get('wallx',0),WY,st['wallz']);R['sec'].default_value=-SEC if st.get('light',1) else -400.;R['ink'].outputs[0].default_value=st.get('ink',1)
