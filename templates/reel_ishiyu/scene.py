# 石の湯船のある湯殿。竹の庭の見える細長い窓、天窓からの日ざし
import bpy,math,os,sys,time,numpy as np,cv2
from mathutils import Vector as V
sys.path.insert(0,'/root/ishiyu');D='/root/ishiyu/';from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';C=S.cycles;C.device='CPU';col=S.collection
def link(n,me):o=bpy.data.objects.new(n,me);col.objects.link(o);return o
def mesh(n,P,q,smooth=True,old=None):
    me=bpy.data.meshes.new(n);P=P.reshape(-1,3).astype(np.float32);me.vertices.add(len(P));me.vertices.foreach_set('co',P.ravel());q=np.asarray(q,np.int32);m=len(q);k=q.shape[1]
    me.loops.add(k*m);me.loops.foreach_set('vertex_index',q.ravel());me.polygons.add(m);me.polygons.foreach_set('loop_start',np.arange(0,k*m,k,dtype=np.int32));me.update(calc_edges=True)
    if smooth:me.shade_smooth()
    return me
def quads(h,w,wrap=False):
    i=np.arange(h*w,dtype=np.int32).reshape(h,w)
    if wrap:i=np.concatenate([i,i[:1]],0)
    return np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
def attr(me,n,v):a=me.attributes.new(n,'FLOAT','POINT');a.data.foreach_set('value',v.astype(np.float32).ravel())
class M:                                                        # 材質を短く書くための道具
    def __init__(s,n):
        s.m=bpy.data.materials.new(n);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.o=s.N('ShaderNodeOutputMaterial')
    def N(s,k,**a):
        n=s.t.nodes.new(k)
        for x,y in a.items():setattr(n,x,y)
        return n
    def L(s,a,b):
        if hasattr(a,'node'):s.t.links.new(a,b)
        else:b.default_value=a
    def math(s,op,*v):
        n=s.N('ShaderNodeMath',operation=op)
        for i,x in enumerate(v):s.L(x,n.inputs[i])
        return n.outputs[0]
    def mr(s,x,a,b,c=0,d=1,sm=False):
        n=s.N('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP' if sm else 'LINEAR')
        for i,v in enumerate((x,a,b,c,d)):s.L(v,n.inputs[i])
        return n.outputs[0]
    def mix(s,f,a,b,bt='MIX'):
        n=s.N('ShaderNodeMix',data_type='RGBA',blend_type=bt)
        for v,i in((f,0),(a,6),(b,7)):s.L((*v,1) if isinstance(v,tuple) and len(v)==3 else v,n.inputs[i])
        return n.outputs[2]
    def vm(s,op,a,b):
        n=s.N('ShaderNodeVectorMath',operation=op);s.L(a,n.inputs[0]);s.L(b,n.inputs[3] if op=='SCALE' else n.inputs[1]);return n.outputs['Value' if op=='DOT_PRODUCT' else 0]
    def noise(s,v,sc,det=3,ro=.5):
        n=s.N('ShaderNodeTexNoise');s.L(v,n.inputs['Vector']);n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=det;n.inputs['Roughness'].default_value=ro;return n.outputs[0]
    def at(s,n):return s.N('ShaderNodeAttribute',attribute_name=n).outputs['Fac']
    def bump(s,h,st,di,nm=None):
        n=s.N('ShaderNodeBump');s.L(h,n.inputs['Height']);n.inputs['Strength'].default_value=st;n.inputs['Distance'].default_value=di
        if nm:s.L(nm,n.inputs['Normal'])
        return n.outputs[0]
    def pb(s,**k):
        b=s.N('ShaderNodeBsdfPrincipled')
        for a,v in k.items():s.L((*v,1) if isinstance(v,tuple) and len(v)==3 else v,b.inputs[a.replace('_',' ')])
        s.t.links.new(b.outputs[0],s.o.inputs[0]);return b
TV=[];LVN=[]                                                           # 今の秒を入れる所
def stone(n,lo,hi,wetc,sc=1.,tub=True):
    m=M(n);p=m.N('ShaderNodeNewGeometry').outputs['Position'];big=m.noise(p,5*sc,6,.62);fl=m.noise(p,300,2,.6);fi=m.noise(p,46*sc,4,.6)
    c=m.mix(m.mr(m.math('ADD',m.math('MULTIPLY',big,.7),m.math('MULTIPLY',fi,.3)),.34,.66),lo,hi)
    c=m.mix(m.mr(fl,.60,.68,0,.42),c,tuple(x*.25 for x in lo));c=m.mix(m.mr(fl,.37,.31,0,.55),c,(.66,.65,.60))   # 黒と白の粒
    tv=m.N('ShaderNodeValue');TV.append(tv.outputs[0]);d=m.math('SUBTRACT',tv.outputs[0],m.math('ADD',m.at('T'),m.math('MULTIPLY',m.math('SUBTRACT',m.noise(p,26,4,.6),.5),.34)))
    wet=m.mr(d,0,.10,sm=True);soak=m.mr(d,-.10,.06,sm=True);thin=m.mr(d,0,1.1)                                     # ぬれた所・しみた所・水の流れの落ち着き
    gr=m.noise(p,120*sc,3,.7);c=m.mix(soak,c,m.mix(1.,m.mix(1.,c,wetc,'MULTIPLY'),m.mix(m.mr(m.math('ADD',m.math('MULTIPLY',gr,.55),m.math('MULTIPLY',big,.45)),.36,.62),(.30,.33,.36),(1.45,1.42,1.30)),'MULTIPLY'))
    if not tub:g=m.at('G');c=m.mix(m.math('MULTIPLY',g,.8),c,(.02,.02,.02))
    flow=m.N('ShaderNodeMapping');m.L(p,flow.inputs[0]);ty=m.N('ShaderNodeCombineXYZ');TV.append(ty.inputs[2]);m.t.links.new(ty.outputs[0],flow.inputs[1]);flow.inputs[3].default_value=(1,1,.42 if tub else 1)
    fn=m.noise(flow.outputs[0],34 if tub else 20,2)
    b1=m.bump(fi,.55,.0024 if tub else .0012);b2=m.bump(fl,.35,.0006,b1)
    h=m.math('ADD',m.math('MULTIPLY',wet,.55),m.math('MULTIPLY',m.math('MULTIPLY',fn,wet),m.mr(thin,0,1,1.3,.42)));wb=m.bump(h,.55,.0032,m.bump(fi,.60,.0026 if tub else .0007))
    nx=m.N('ShaderNodeMix',data_type='VECTOR');m.L(wet,nx.inputs[0]);m.L(b2,nx.inputs[4]);m.L(wb,nx.inputs[5])
    ro=m.mr(wet,0,1,.78,.055);sp=m.mr(wet,0,1,.32,.55)
    if tub:
        pz=m.N('ShaderNodeSeparateXYZ');m.L(p,pz.inputs[0]);lv=m.N('ShaderNodeValue');LVN.append(lv.outputs[0]);uw=m.math('MULTIPLY',m.at('I'),m.math('LESS_THAN',pz.outputs[2],lv.outputs[0]));sp=m.math('MULTIPLY',sp,m.mr(uw,0,1,1,0));c=m.mix(m.math('MULTIPLY',uw,.5),c,tuple(.47*y for y in wetc));c=m.vm('SCALE',c,m.mr(uw,0,1,1,1.95));ro=m.math('MAXIMUM',ro,m.math('MULTIPLY',uw,.6))
    b=m.pb(Base_Color=c,Roughness=ro,Specular_IOR_Level=sp,Normal=nx.outputs[1]);df=m.N('ShaderNodeBsdfDiffuse');mid=tuple((x+y)/2 for x,y in zip(lo,hi));m.L(m.mix(m.mr(m.math('SUBTRACT',tv.outputs[0],m.at('T')),0,.1),mid,tuple(x*y for x,y in zip(mid,wetc))),df.inputs[0]);mx=m.N('ShaderNodeMixShader');m.L(m.N('ShaderNodeLightPath').outputs['Is Diffuse Ray'],mx.inputs[0]);m.L(b.outputs[0],mx.inputs[1]);m.L(df.outputs[0],mx.inputs[2]);m.t.links.new(mx.outputs[0],m.o.inputs[0]);return m
g=np.load(D+'tex/geo.npz');P=g['P'];q=float(os.environ.get('MESHQ','1'));k=2 if q>1 else 1
me=mesh('tub',P[::k,::k],quads(*P[::k,::k].shape[:2],True));attr(me,'T',g['T'][::k,::k]);attr(me,'I',(g['S'][::k,::k]<0)*1.);tub=link('tub',me);me.materials.append(stone('ishi',(.34,.325,.295),(.60,.58,.53),(.118,.146,.163)).m)
F=g['F'];me=mesh('floor',F,quads(*F.shape[:2]));attr(me,'T',g['FT']);attr(me,'G',g['FG']);fl=link('floor',me);me.materials.append(stone('yuka',(.15,.148,.140),(.27,.262,.245),(.17,.20,.21),.6,False).m)
# 湯
def watermat():
    m=M('yu');lp=m.N('ShaderNodeLightPath');gl=m.N('ShaderNodeBsdfGlass');gl.inputs['IOR'].default_value=1.33;gl.inputs['Roughness'].default_value=0;tr=m.N('ShaderNodeBsdfTransparent');a=m.N('ShaderNodeMixShader')
    im=m.N('ShaderNodeTexImage',interpolation='Linear',extension='EXTEND');p=m.N('ShaderNodeNewGeometry').outputs['Position'];mp=m.N('ShaderNodeMapping');m.L(p,mp.inputs[0]);mp.inputs[1].default_value=(.5,.5,0);mp.inputs[3].default_value=(1/1.68,1/1.68,0);m.L(mp.outputs[0],im.inputs[0])
    nz=m.N('ShaderNodeSeparateXYZ');m.L(m.N('ShaderNodeNewGeometry').outputs['True Normal'],nz.inputs[0]);top=m.mr(m.math('ABSOLUTE',nz.outputs[2]),.5,.7)
    cc=m.mix(top,(1,1,1),im.outputs[0]);m.L(m.mix(lp.outputs['Is Shadow Ray'],(1,1,1),cc),tr.inputs[0])
    m.L(m.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']),a.inputs[0]);m.L(gl.outputs[0],a.inputs[1]);m.L(tr.outputs[0],a.inputs[2]);m.t.links.new(a.outputs[0],m.o.inputs[0])
    va=m.N('ShaderNodeVolumeAbsorption');va.inputs[0].default_value=(.30,.865,.895,1);va.inputs[1].default_value=float(os.environ.get('ABS','1.25'));m.t.links.new(va.outputs[0],m.o.inputs[1]);return m,im
WM,CI=watermat()
def glass(n,ior,thr=(1,1,1)):
    m=M(n);lp=m.N('ShaderNodeLightPath');gl=m.N('ShaderNodeBsdfGlass');gl.inputs['IOR'].default_value=ior;gl.inputs['Roughness'].default_value=0;tr=m.N('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(*thr,1);a=m.N('ShaderNodeMixShader');m.L(m.math('MAXIMUM',lp.outputs['Is Shadow Ray'],lp.outputs['Is Diffuse Ray']),a.inputs[0]);m.L(gl.outputs[0],a.inputs[1]);m.L(tr.outputs[0],a.inputs[2]);m.t.links.new(a.outputs[0],m.o.inputs[0]);return m.m
POUR=glass('pour',1.33,(.86,.88,.88));BUB=glass('bub',.752,(.9,.9,.9))
wat=link('water',bpy.data.meshes.new('w0'));pour=link('pour',bpy.data.meshes.new('p0'));bub=link('bub',bpy.data.meshes.new('b0'))
NW=672;_a=(np.arange(NW)+.5)/NW*1.68-.84;WX_,WY_=np.meshgrid(_a,_a);_r=np.hypot(WX_,WY_);_ri=Ri(np.arctan2(WY_,WX_));_in=_r<_ri+.045
_id=-np.ones((NW,NW),np.int32);_fq=_in[:-1,:-1]&_in[1:,:-1]&_in[:-1,1:]&_in[1:,1:];_use=np.zeros((NW,NW),bool)
for a_,b_ in((0,0),(1,0),(0,1),(1,1)):_use[a_:NW-1+a_,b_:NW-1+b_]|=_fq
_id[_use]=np.arange(_use.sum());_j,_i=np.nonzero(_fq);Q0=np.stack([_id[_j,_i],_id[_j,_i+1],_id[_j+1,_i+1],_id[_j+1,_i]],-1);_n=int(_use.sum())
def _edges():
    e=np.concatenate([Q0[:,[0,1]],Q0[:,[1,2]],Q0[:,[2,3]],Q0[:,[3,0]]]);key=np.sort(e,1);_,ix,ct=np.unique(key[:,0].astype(np.int64)*_n+key[:,1],return_index=True,return_counts=True);return e[ix[ct==1]]
E0=_edges()
import bmesh
def ico(sub):
    b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=sub,radius=1);v=np.array([x.co[:] for x in b.verts]);f=np.array([[y.index for y in x.verts] for x in b.faces]);b.free();return v,f
IV,IF=ico(2)
def swap(o,me,mat):
    old=o.data;me.materials.append(mat);o.data=me;bpy.data.meshes.remove(old)
def ri_(c,f):                                                   # 壁に映るゆらぎは、ぼかした絵
    c=cv2.GaussianBlur(np.minimum(np.flipud(c.astype(np.float32)),5),(0,0),3.5);c=cv2.resize(c,(672,672),interpolation=cv2.INTER_AREA);import OpenEXR
    p=D+f'tex/_r{f:04d}.exr';OpenEXR.File({'compression':OpenEXR.NO_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':np.ascontiguousarray(np.repeat(np.maximum(c,0)[...,None],3,2))}).write(p);o=RI.image;RI.image=bpy.data.images.load(p);RI.image.colorspace_settings.name='Non-Color'
    if o:
        try:os.remove(bpy.path.abspath(o.filepath))
        except OSError:pass
        bpy.data.images.remove(o)
def water(f):
    z=np.load(D+f'sim/{f:04d}.npz');t=f/FPS;lz=float(LV(t));h=cv2.resize(z['h'],(NW,NW),interpolation=cv2.INTER_CUBIC);h=cv2.GaussianBlur(h,(0,0),1.2)
    hx,hy,_=hit(t);h=h+.0035*np.exp(-((WX_-hx)**2+(WY_-hy)**2)/(2*.016**2));Z=lz+h-np.clip(_r-_ri-.008,0,1)*.30
    top=np.stack([WX_[_use],WY_[_use],Z[_use]],-1);bot=top.copy();bot[:,2]=.035
    # 底は石の中にかくす
    P=np.concatenate([top,bot]);Q=np.concatenate([Q0,Q0[:,::-1]+_n,np.stack([E0[:,1],E0[:,0],E0[:,0]+_n,E0[:,1]+_n],-1)])
    me=mesh('w',P,Q,False);s=np.zeros(len(Q),bool);s[:len(Q0)]=True;me.polygons.foreach_set('use_smooth',s);swap(wat,me,WM.m)
    p=D+f'tex/_c{f:04d}.exr'
    import OpenEXR
    c=np.flipud(z['c'].astype(np.float32));c=np.minimum(c,7.)*(1+.06*np.clip(c-2,0,5));OpenEXR.File({'compression':OpenEXR.NO_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':np.ascontiguousarray(np.repeat(c[...,None],3,2))}).write(p)
    old=CI.image;CI.image=bpy.data.images.load(p);CI.image.colorspace_settings.name='Non-Color';ri_(z['c'],f)
    if old:
        try:os.remove(bpy.path.abspath(old.filepath))
        except OSError:pass
        bpy.data.images.remove(old)
    # 注がれる湯：細くなりながら落ちるガラスのような帯
    from slow import tau
    t=tau(f)/FPS                                               # 注ぐ湯の表面も、同じ速さで
    n,k=150,44;ue=fall(lz-.006);u=np.linspace(-.03,ue,n);uu=np.maximum(u,0);c=LIP+V0*u[:,None]+np.array([0,0,-G/2])*(uu**2)[:,None];vz=np.abs(V0[2])+G*uu+.5;r=.0215*(.5/vz)**.5*1.05;w=.50*np.exp(-uu*4.2)*np.cos(uu*26);a=np.linspace(0,2*np.pi,k,endpoint=False)
    nz_=.5*(np.sin(uu[:,None]*95-t*41+2*np.cos(a)+np.sin(t*7.))*.5+np.sin(uu[:,None]*171-t*63+3*np.sin(a+1))*.35+np.sin(uu[:,None]*37-t*23+1.5*np.cos(2*a+t*3))*.6)
    rr=r[:,None]*(1+.10*nz_*np.clip(uu*9,0,1)[:,None]);X=c[:,None,0]+rr*np.cos(a)*(1+w)[:,None]+.0022*np.sin(t*9+uu*9)[:,None]*uu[:,None]*4;tx=np.stack([0*u,np.full(n,V0[1]),-vz],-1);tx/=np.linalg.norm(tx,axis=1,keepdims=True)
    nb=np.stack([0*u,-tx[:,2],tx[:,1]],-1);P=np.stack([X,c[:,None,1]+rr*np.sin(a)*(1-w*.6)[:,None]*nb[:,1:2],c[:,None,2]+rr*np.sin(a)*(1-w*.6)[:,None]*nb[:,2:3]],-1);fl_=np.clip((u-ue+.012)/.012,0,1);P[...,0]=c[:,None,0]+(P[...,0]-c[:,None,0])*(1+.5*fl_**2)[:,None]
    q=quads(k,n,True);P=P.transpose(1,0,2);me=mesh('p',P,q[:,::-1]);swap(pour,me,POUR)
    b=z['b'];b=b[b[:,3]>.0005] if len(b) else b
    if len(b)==0:b=np.array([[0,0,-1,.001]])
    nv=len(IV);P=(IV[None]*b[:,3][:,None,None]+b[:,None,:3]);q=(IF[None]+np.arange(len(b))[:,None,None]*nv);swap(bub,mesh('b',P,q.reshape(-1,3)),BUB)
# 壁・窓・天井
def plaster(n,c0,c1,rip=False):
    m=M(n);p=m.N('ShaderNodeNewGeometry').outputs['Position'];a=m.noise(p,1.7,5,.6);b=m.noise(p,15,6,.68);c=m.noise(p,160,2,.6);h=m.math('ADD',m.math('MULTIPLY',b,1.),m.math('MULTIPLY',c,.16))
    co=m.mix(m.mr(m.math('ADD',m.math('MULTIPLY',a,.75),m.math('MULTIPLY',b,.25)),.36,.64),c0,c1);B=m.pb(Base_Color=co,Roughness=.9,Specular_IOR_Level=.2,Normal=m.bump(h,.65,.010));m.B=B;m.P=p;m.co=co;return m
WALL=plaster('kabe',(.060,.068,.064),(.118,.126,.116))
def wood(n,c,sc=(22,22,1.6),r=.6):
    m=M(n);tc=m.N('ShaderNodeTexCoord');mp=m.N('ShaderNodeMapping');mp.inputs[3].default_value=sc;m.L(tc.outputs['Object'],mp.inputs[0]);no=m.noise(mp.outputs[0],1.,7,.62);c2=m.noise(mp.outputs[0],5.,3,.6);v=m.math('ADD',m.math('MULTIPLY',no,.7),m.math('MULTIPLY',c2,.3))
    m.pb(Base_Color=m.mix(m.mr(v,.34,.66),tuple(x*.52 for x in c),tuple(x*1.25 for x in c)),Roughness=r,Normal=m.bump(v,.4,.002));return m.m
HIN=wood('hinoki',(.52,.34,.19));DARK=wood('kuro',(.055,.040,.030),(1.6,22,22))
def box(n,x0,x1,y0,y1,z0,z1,mat,bev=.004):
    v=np.array([(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float);c=v.mean(0);me=bpy.data.meshes.new(n);me.from_pydata((v-c).tolist(),[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.update();me.materials.append(mat);o=link(n,me);o.location=c
    if bev:b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
WY=1.13;wx0,wx1,wz0,wz1=-.74,.86,1.10,1.62
K=WALL.m;box('k1',-2.2,wx0,WY,WY+.22,-.1,3.1,K,0);box('k2',wx1,2.2,WY,WY+.22,-.1,3.1,K,0);box('k3',wx0,wx1,WY,WY+.22,-.1,wz0,K,0);box('k4',wx0,wx1,WY,WY+.22,wz1,3.1,K,0)
box('kl',-2.0,-1.75,-4,WY,-.1,3.1,K,0);setattr(box('kr',1.75,2.0,-4,WY,-.1,3.1,K,0),'visible_shadow',False);box('kb',-2,2,-4.3,-4.1,-.1,3.1,K,0)
box('fb',wx0-.03,wx1+.03,WY-.055,WY+.20,wz0-.001,wz0+.028,HIN);box('ft',wx0,wx1,WY+.04,WY+.20,wz1-.026,wz1+.001,DARK);box('fl',wx0-.001,wx0+.026,WY+.04,WY+.20,wz0,wz1,DARK);box('fr',wx1-.026,wx1+.001,WY+.04,WY+.20,wz0,wz1,DARK)
box('ce',-2,2,-4.2,WY+.2,2.95,3.1,DARK,0).visible_shadow=False
# 注ぎ口：ひのきの樋
def spout():
    w,h,t=.062,.040,.010;y0,y1=LIP[1]+.004,WY+.05;zc=LIP[2]-.016;a=.045
    for n,x0,x1,z0,z1 in(('a',-w,w,-t,0),('b',-w,-w+t,0,h),('c',w-t,w,0,h)):
        o=box('sp'+n,LIP[0]+x0,LIP[0]+x1,y0,y1,zc+z0,zc+z1,WS,.0025);o.rotation_euler=(a,0,0);o.location.z+=(0);
    P=np.array([(x,y,0) for x in np.linspace(-w+t,w-t,12) for y in np.linspace(y0,y1,90)]);P[:,2]=.018+.0012*np.sin(P[:,1]*60+P[:,0]*50)+.0008*np.sin(P[:,1]*113-P[:,0]*90);yc=(y0+y1)/2;P[:,2]+=zc+(P[:,1]-yc)*math.tan(a);P[:,0]+=LIP[0];link('sw',mesh('sw',P,quads(12,90))).data.materials.append(WF)
WS=wood('toi',(.42,.27,.15),(22,1.3,22),.35)
_m=M('wf');_m.pb(Base_Color=(.16,.10,.055),Roughness=.03);WF=_m.m;spout()
# 竹の庭
rg=np.random.default_rng(8)
def garden():
    mm=[];fog=(.47,.60,.42)
    def mat(n,c,fog=fog,far=.80,fs=1.25):
        m=M(n);p=m.N('ShaderNodeSeparateXYZ');m.L(m.N('ShaderNodeNewGeometry').outputs['Position'],p.inputs[0]);f=m.mr(p.outputs[1],1.5,10.5,.0,far);e=m.N('ShaderNodeEmission');m.L((*fog,1),e.inputs[0]);e.inputs[1].default_value=fs;oi=m.N('ShaderNodeObjectInfo')
        b=m.N('ShaderNodeBsdfPrincipled');zz=m.noise(m.N('ShaderNodeNewGeometry').outputs['Position'],3,3);m.L(m.mix(m.mr(zz,.35,.65),tuple(x*.55 for x in c),c),b.inputs['Base Color']);b.inputs['Roughness'].default_value=.45;b.inputs['Transmission Weight'].default_value=0;em=m.N('ShaderNodeEmission');m.L((*c,1),em.inputs[0]);em.inputs[1].default_value=.35;ad=m.N('ShaderNodeAddShader');m.L(b.outputs[0],ad.inputs[0]);m.L(em.outputs[0],ad.inputs[1]);x=m.N('ShaderNodeMixShader');m.L(f,x.inputs[0]);m.L(ad.outputs[0],x.inputs[1]);m.L(e.outputs[0],x.inputs[2]);e2=m.N('ShaderNodeEmission');e2.inputs[0].default_value=(.80,.92,.78,1);e2.inputs[1].default_value=.74;x2=m.N('ShaderNodeMixShader');m.L(m.mr(m.math('SUBTRACT',p.outputs[2],m.math('MULTIPLY',p.outputs[1],.04)),.0,.72,1,0,True),x2.inputs[0]);m.L(x.outputs[0],x2.inputs[1]);m.L(e2.outputs[0],x2.inputs[2]);m.t.links.new(x2.outputs[0],m.o.inputs[0]);return m.m
    CU=mat('take',(.13,.225,.055));LE=mat('ha',(.14,.29,.045));Ps=[];Qs=[];o=0;k=14
    for i in range(150):
        y=2.0+8.5*(i/150)**.62+rg.uniform(-.2,.2);x=rg.uniform(-1,1)*(1.4+y*.62)+.3;r=rg.uniform(.024,.046);ln=rg.normal(0,.035);ly=rg.normal(0,.03);zs=[];z=-.3
        while z<7.5:
            sg=rg.uniform(.26,.36);zs+=[(z,1.10),(z+.006,1.16),(z+.016,1.02),(z+.03,1.0),(z+sg-.01,1.0)];z+=sg
        zs=np.array(zs);a=np.linspace(0,2*np.pi,k,endpoint=False);P=np.stack([x+ln*zs[:,0][:,None]+r*zs[:,1][:,None]*np.cos(a),y+ly*zs[:,0][:,None]+r*zs[:,1][:,None]*np.sin(a),np.repeat(zs[:,:1],k,1)],-1);Ps.append(P.transpose(1,0,2).reshape(-1,3));Qs.append(quads(k,len(zs),True)+o);o+=k*len(zs)
    link('take',mesh('take',np.concatenate(Ps),np.concatenate(Qs))).data.materials.append(CU)
    P=[];Q=[];n=0
    for i in range(900):
        y=rg.uniform(1.7,9.0);x=rg.uniform(-1,1)*(1.0+y*.6)+.3;z=rg.uniform(.9,1.2)+rg.random()**.8*(.5+y*.55)
        if y<2.6 and (z<1.42 and x<.55):continue
        for j in range(rg.integers(5,11)):
            a=rg.uniform(0,6.28);dn=rg.uniform(-.9,.1);l=rg.uniform(.07,.14);d=np.array([np.cos(a),np.sin(a),dn]);d/=np.linalg.norm(d);s=np.cross(d,[0,0,1]);s/=np.linalg.norm(s);w=l*.085;b=np.array([x,y,z])+rg.normal(0,.07,3)
            P+=[b,b+d*l*.35+s*w,b+d*l-np.array([0,0,l*.15]),b+d*l*.35-s*w];Q.append([n,n+1,n+2,n+3]);n+=4
    link('ha',mesh('ha',np.array(P),np.array(Q),False)).data.materials.append(LE)
    g=mesh('ji',np.array([(-8,1.3,.1),(8,1.3,.1),(8,11,.5),(-8,11,.5)],float),[[0,1,2,3]]);link('ji',g).data.materials.append(mat('koke',(.10,.19,.04),(.80,.92,.78),1.,.74))
garden()
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.80,.92,.78,1);bg.inputs[1].default_value=.74
# 天窓からの日ざし（四角く切った穴を通す）
sd=bpy.data.lights.new('sun','SUN');sun=link('sun',sd);sd.angle=math.radians(.5);sd.color=(1,.87,.68);sd.energy=float(os.environ.get('SUN','8'))
SUNV=V((.50,-.34,1.04)).normalized();sun.rotation_mode='QUATERNION';sun.rotation_quaternion=SUNV.to_track_quat('Z','Y')
def hole(x0,x1,y0,y1,z=2.9):                                    # 縁の高さで見た、日の当たる範囲
    o=SUNV*((z-ZR)/SUNV.z);x0+=o.x;x1+=o.x;y0+=o.y;y1+=o.y;P=[(-9,-9),(9,-9),(9,9),(-9,9),(x0,y0),(x1,y0),(x1,y1),(x0,y1)];me=mesh('hole',np.array([(a,b,z) for a,b in P],float),[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],False);m=M('h');m.pb(Base_Color=(0,0,0));me.materials.append(m.m);h=link('hole',me)
    for a in('visible_camera','visible_diffuse','visible_glossy','visible_transmission'):setattr(h,a,False)
    Pp=[];Q=[];n=0                                              # 天窓にかかる竹の葉の影
    for i in range(78):
        c=np.array([x1-abs(rg.normal(0,.42))+.05 if i<46 else rg.uniform(x0,x1),rg.uniform(y0,y0+1.9) if i<46 else y0+rg.uniform(0,1.1),z+rg.uniform(.2,1.0)])
        for j in range(6):
            a=rg.uniform(-1.2,.6);l=rg.uniform(.10,.17);d=np.array([np.cos(a),np.sin(a),0]);s_=np.array([-d[1],d[0],0]);b=c+rg.normal(0,.05,3);wd=l*.09;Pp+=[b,b+d*l*.4+s_*wd,b+d*l,b+d*l*.4-s_*wd];Q.append([n,n+1,n+2,n+3]);n+=4
    me=mesh('hl',np.array(Pp),np.array(Q),False);me.materials.append(m.m);h=link('hl',me)
    for a in('visible_camera','visible_diffuse','visible_glossy','visible_transmission'):setattr(h,a,False)
hole(-.95,1.02,-2.05,.72)
def area(n,loc,to,sx,sy,e,c):
    d=bpy.data.lights.new(n,'AREA');o=link(n,d);d.shape='RECTANGLE';d.size=sx;d.size_y=sy;d.energy=e;d.color=c;o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();o.visible_camera=False;o.visible_glossy=False;o.visible_transmission=False;return o
WL=area('win',((wx0+wx1)/2,WY-.03,(wz0+wz1)/2),((wx0+wx1)/2,-1,.5),wx1-wx0-.1,wz1-wz0-.08,14,(.80,1,.90))
TL=area('top',(.3,-.5,2.85),(0,-.3,0),2.2,2.2,17,(.72,.88,1))
def ripple():
    m=WALL;im=m.N('ShaderNodeTexImage',interpolation='Cubic',extension='CLIP');sp=m.N('ShaderNodeSeparateXYZ');m.L(m.P,sp.inputs[0]);x,y,z=sp.outputs
    v=m.math('SUBTRACT',z,ZR);u=m.N('ShaderNodeCombineXYZ');m.L(m.math('ADD',m.math('MULTIPLY',m.math('ADD',x,m.math('MULTIPLY',v,.30)),.30),.5),u.inputs[0]);m.L(m.math('ADD',m.math('MULTIPLY',v,-.36),.92),u.inputs[1]);m.L(u.outputs[0],im.inputs[0])
    f=m.math('MULTIPLY',m.mr(z,1.0,1.9,.2,1,True),m.mr(z,2.05,2.75,1,0,True));f=m.math('MULTIPLY',f,m.mr(m.math('ABSOLUTE',m.math('ADD',x,.15)),.1,1.2,1,0,True));e=m.math('MULTIPLY',m.math('POWER',m.math('MAXIMUM',m.math('SUBTRACT',im.outputs[0],.75),0),1.25),f)
    m.L(m.mix(.55,m.co,(.16,.18,.165)),m.B.inputs['Emission Color']);m.L(m.math('MULTIPLY',e,float(os.environ.get('RIP','.20'))),m.B.inputs['Emission Strength']);return im
RI=ripple();STV=[]
def steam(y,x0,x1,z0,z1,sd_,al):
    m=M('yuge');g=m.N('ShaderNodeTexCoord').outputs['Generated'];sp=m.N('ShaderNodeSeparateXYZ');m.L(g,sp.inputs[0]);p=m.N('ShaderNodeNewGeometry').outputs['Position'];o=m.N('ShaderNodeCombineXYZ');o.inputs[0].default_value=sd_*3.1;o.inputs[1].default_value=sd_*7.7;STV.append((o.inputs[2],o.inputs[1],sd_*7.7));q=m.vm('ADD',p,o.outputs[0])
    w=m.N('ShaderNodeTexNoise');m.L(q,w.inputs['Vector']);w.inputs['Scale'].default_value=1.7;w.inputs['Detail'].default_value=2;q=m.vm('ADD',q,m.vm('SCALE',w.outputs[1],.55));mp=m.N('ShaderNodeMapping');m.L(q,mp.inputs[0]);mp.inputs[3].default_value=(1.5,1.5,.62);n=m.noise(mp.outputs[0],2.3,5,.54)
    a=m.math('MULTIPLY',m.mr(n,.45,.82,sm=True),m.math('MULTIPLY',m.mr(sp.outputs[2],0,.16,sm=True),m.mr(sp.outputs[2],.25,1,1,0,sm=True)));a=m.math('MULTIPLY',a,m.math('MULTIPLY',m.mr(sp.outputs[0],0,.30,sm=True),m.mr(sp.outputs[0],1,.70,sm=True)));v=m.N('ShaderNodeValue');STA.append((v.outputs[0],al))
    e=m.N('ShaderNodeEmission');e.inputs[0].default_value=(.80,.93,.88,1);e.inputs[1].default_value=.62;t=m.N('ShaderNodeBsdfTransparent');x=m.N('ShaderNodeMixShader');m.L(m.math('MULTIPLY',a,v.outputs[0]),x.inputs[0]);m.L(t.outputs[0],x.inputs[1]);m.L(e.outputs[0],x.inputs[2]);m.t.links.new(x.outputs[0],m.o.inputs[0])
    b=link('yuge',mesh('yuge',np.array([(x0,y,z0),(x1,y,z0),(x1,y+.02,z1),(x0,y+.02,z1)],float),[[0,1,2,3]],False));b.data.materials.append(m.m)
    for k_ in('visible_diffuse','visible_glossy','visible_transmission','visible_shadow'):setattr(b,k_,False)
    return b
STA=[];ST=[steam(.42,-.75,.75,.66,1.75,1,.30),steam(-.05,-.85,.85,.67,1.70,2,.22)]
def strip(x0,y0,x1,y1,z0,z1,e,c):
    m=M('st');em=m.N('ShaderNodeEmission');em.inputs[0].default_value=(*c,1);em.inputs[1].default_value=e;m.t.links.new(em.outputs[0],m.o.inputs[0]);b=link('st',mesh('st',np.array([(x0,y0,z0),(x1,y1,z0),(x1,y1,z1),(x0,y0,z1)],float),[[0,1,2,3]],False));b.data.materials.append(m.m);b.visible_camera=False;b.visible_diffuse=False;b.visible_shadow=False
strip(-1.70,-1.0,-1.70,.3,.5,2.6,1.5,(.85,1,.95))
GL=area('glow',((wx0+wx1)/2,WY-.026,wz0-.004),((wx0+wx1)/2,WY-.010,.2),wx1-wx0,.030,1,(1,.56,.24))
# カメラ
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));col.objects.link(cam);S.camera=cam;cd=cam.data;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.dof.use_dof=True;cd.clip_end=100;cam.rotation_mode='QUATERNION'
def render(path,spp=8,pct=100,thr=.03):
    r=S.render;r.resolution_x=1080;r.resolution_y=1920;r.resolution_percentage=pct;r.use_persistent_data=True
    C.samples=spp;C.use_adaptive_sampling=thr>0;C.adaptive_threshold=thr;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.denoising_input_passes='RGB_ALBEDO_NORMAL';C.denoising_prefilter='FAST'
    C.max_bounces=int(os.environ.get('MB','8'));C.diffuse_bounces=2;C.glossy_bounces=4;C.transmission_bounces=8;C.transparent_max_bounces=12;C.sample_clamp_indirect=4;C.caustics_reflective=False;C.caustics_refractive=False;C.use_light_tree=False;C.volume_bounces=0
    r.filepath=path;r.image_settings.file_format='OPEN_EXR';r.image_settings.color_depth='16';r.image_settings.exr_codec='ZIP';bpy.ops.render.render(write_still=True)
