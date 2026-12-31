# 架空の写真室「ひと椅子」。x=横 y=奥 z=高さ（m）。紙・椅子・窓の光・木の写真機。
import bpy, bmesh, math, os, sys, time, random, numpy as np
from mathutils import Vector as V, Matrix, Euler
sys.path.insert(0,'/root/shashin'); D='/root/shashin/'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.render.engine='CYCLES'; C=S.cycles; C.shading_system=True; C.device='CPU'
COL={}
def coll(n):
    if n not in COL: COL[n]=bpy.data.collections.new(n); S.collection.children.link(COL[n])
    return COL[n]
# ---------- 材質
def newmat(n):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); nt.links.new(b.outputs[0],o.inputs[0]); return m,nt,b
def img(n,cs='Non-Color'):
    k=n+cs
    if k in bpy.data.images: return bpy.data.images[k]
    i=bpy.data.images.load(D+'tex/'+n+'.png'); i.name=k; i.colorspace_settings.name=cs; return i
def bump(nt,b,h,st,d):
    q=nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=d; nt.links.new(h,q.inputs['Height']); nt.links.new(q.outputs[0],b.inputs['Normal'])
def wood(name,tint=(1,1,1),rough=0,bst=.35,paint=None,gain=1.,spec=.4,coat=0):
    # 木目は、部品ごとに持たせた「丸太の中の位置」(属性 W) で決める
    m,nt,b=newmat(name);N=nt.nodes;L=nt.links
    s=N.new('ShaderNodeScript');s.mode='EXTERNAL';s.filepath=D+'hinoki.osl';s.update()
    a=N.new('ShaderNodeAttribute');a.attribute_name='W';L.new(a.outputs['Vector'],s.inputs['P0']);s.inputs['AX'].default_value=(0,0,0)
    s.inputs['PX'].default_value=-.5; s.inputs['PZ'].default_value=2.2; s.inputs['FREQ'].default_value=9.; s.inputs['HR'].default_value=.6
    v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=[t*gain for t in tint];L.new(s.outputs['Col'],v.inputs[0]);c=v.outputs[0]
    if paint:
        mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.inputs[0].default_value=.93;L.new(c,mx.inputs[6]);mx.inputs[7].default_value=(*paint,1);c=mx.outputs[2]
    L.new(c,b.inputs['Base Color'])
    r=N.new('ShaderNodeMath');r.operation='ADD';r.inputs[1].default_value=rough;L.new(s.outputs['Rough'],r.inputs[0]);L.new(r.outputs[0],b.inputs['Roughness'])
    bump(nt,b,s.outputs['H'],bst,.0006); b.inputs['Specular IOR Level'].default_value=spec
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.18
    return m
def flat(name,c,rough=.5,metal=0,noise=0,nsc=400,nd=.0004,spec=.4,sheen=0):
    m,nt,b=newmat(name); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=spec
    if sheen: b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.5
    if noise:
        tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=nsc; n.inputs['Detail'].default_value=3; nt.links.new(tc.outputs['Object'],n.inputs['Vector']); bump(nt,b,n.outputs[0],noise,nd)
        mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.25; mr.inputs[2].default_value=.75; mr.inputs[3].default_value=.82; mr.inputs[4].default_value=1.12; nt.links.new(n.outputs[0],mr.inputs[0])
        vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='SCALE'; vm.inputs[0].default_value=c; nt.links.new(mr.outputs[0],vm.inputs['Scale']); nt.links.new(vm.outputs[0],b.inputs['Base Color'])
    return m
def paper(name,c):   # 背景紙：つやの無い紙。ごく薄いむらと、漉いた繊維
    m,nt,b=newmat(name);N=nt.nodes;L=nt.links; uv=N.new('ShaderNodeUVMap')
    n1=N.new('ShaderNodeTexNoise');n1.inputs['Scale'].default_value=1.3;n1.inputs['Detail'].default_value=4;L.new(uv.outputs[0],n1.inputs['Vector'])
    n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=240;n2.inputs['Detail'].default_value=3;L.new(uv.outputs[0],n2.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=.955;mr.inputs[4].default_value=1.045;L.new(n1.outputs[0],mr.inputs[0])
    m2=N.new('ShaderNodeMath');m2.operation='MULTIPLY_ADD';m2.inputs[1].default_value=.09;m2.inputs[2].default_value=-.045;L.new(n2.outputs[0],m2.inputs[0]);ad=N.new('ShaderNodeMath');L.new(mr.outputs[0],ad.inputs[0]);L.new(m2.outputs[0],ad.inputs[1])
    vm=N.new('ShaderNodeVectorMath');vm.operation='SCALE';vm.inputs[0].default_value=c;L.new(ad.outputs[0],vm.inputs['Scale']);L.new(vm.outputs[0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.88;b.inputs['Specular IOR Level'].default_value=.18;bump(nt,b,n2.outputs[0],.25,.0004);return m
def plaster(name,t,scale,tint,bs,dist,rough=.92):
    m,nt,b=newmat(name); N=nt.nodes;L=nt.links
    g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeVectorMath'); mp.operation='SCALE'; mp.inputs['Scale'].default_value=1/scale; L.new(g.outputs['Position'],mp.inputs[0])
    def T(k):
        i=N.new('ShaderNodeTexImage'); i.image=img(k); i.projection='BOX'; i.projection_blend=.3; L.new(mp.outputs[0],i.inputs[0]); return i.outputs[0]
    mu=N.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=tint; L.new(T(t+'_c'),mu.inputs[0]); L.new(mu.outputs[0],b.inputs['Base Color'])
    bump(nt,b,T(t+'_h'),bs,dist); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.25; return m
def planks():
    m,nt,b=newmat('planks');N=nt.nodes;L=nt.links;uv=N.new('ShaderNodeUVMap')
    t=N.new('ShaderNodeTexImage');t.image=img('wd_c');L.new(uv.outputs[0],t.inputs[0]);v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(.62,.66,.70);L.new(t.outputs[0],v.inputs[0])
    oi=N.new('ShaderNodeObjectInfo');mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=.75;mr.inputs[4].default_value=1.2;L.new(oi.outputs['Random'],mr.inputs[0]);s=N.new('ShaderNodeVectorMath');s.operation='SCALE';L.new(v.outputs[0],s.inputs[0]);L.new(mr.outputs[0],s.inputs['Scale']);L.new(s.outputs[0],b.inputs['Base Color'])
    h=N.new('ShaderNodeTexImage');h.image=img('wd_h');L.new(uv.outputs[0],h.inputs[0]);bump(nt,b,h.outputs[0],.5,.0012);b.inputs['Roughness'].default_value=.52;return m
def cord():   # 紙ひもの座：四方の枠から、対角線で出会う編み方
    m,nt,b=newmat('cord');N=nt.nodes;L=nt.links;a=N.new('ShaderNodeAttribute');a.attribute_name='W';sp=N.new('ShaderNodeSeparateXYZ');L.new(a.outputs['Vector'],sp.inputs[0])
    def ma(op,x,y=None,z=None):
        q=N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((x,y,z)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    k=ma('GREATER_THAN',ma('ABSOLUTE',sp.outputs[0]),ma('ABSOLUTE',sp.outputs[1])); u=ma('ADD',ma('MULTIPLY',sp.outputs[1],k),ma('MULTIPLY',sp.outputs[0],ma('SUBTRACT',1,k)))
    f=ma('ABSOLUTE',ma('SINE',ma('MULTIPLY',u,math.pi*30))); h=ma('POWER',f,.5)
    n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=30;L.new(a.outputs['Vector'],n.inputs['Vector'])
    g=ma('MULTIPLY',ma('MULTIPLY_ADD',h,.55,.45),ma('MULTIPLY_ADD',n.outputs[0],.5,.75)); vm=N.new('ShaderNodeVectorMath');vm.operation='SCALE';vm.inputs[0].default_value=(.60,.44,.26);L.new(g,vm.inputs['Scale']);L.new(vm.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.8;bump(nt,b,h,.9,.0035);return m
def weave(name,c):
    m,nt,b=newmat(name);N=nt.nodes;L=nt.links;uv=N.new('ShaderNodeAttribute');uv.attribute_name='W'
    def st(s):
        p=N.new('ShaderNodeVectorMath');p.operation='MULTIPLY';p.inputs[1].default_value=s;L.new(uv.outputs['Vector'],p.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=2;L.new(p.outputs[0],n.inputs['Vector']);return n.outputs[0]
    ad=N.new('ShaderNodeMath');L.new(st((330,26,26)),ad.inputs[0]);L.new(st((26,330,330)),ad.inputs[1]);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.7;mr.inputs[2].default_value=1.3;mr.inputs[3].default_value=.62;mr.inputs[4].default_value=1.35;L.new(ad.outputs[0],mr.inputs[0])
    vm=N.new('ShaderNodeVectorMath');vm.operation='SCALE';vm.inputs[0].default_value=c;L.new(mr.outputs[0],vm.inputs['Scale']);L.new(vm.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.95;b.inputs['Sheen Weight'].default_value=.25;b.inputs['Specular IOR Level'].default_value=.12;bump(nt,b,ad.outputs[0],.6,.0016);return m
PC=dict(p0=(.52,.50,.46),pA=(.62,.135,.055),pB=(.022,.105,.105),pC=(.80,.46,.085))
M=dict(oak=wood('oak',(1.0,.90,.74),gain=.92),walnut=wood('walnut',(.40,.27,.20),gain=1.,rough=-.08),red=wood('red',paint=(.46,.028,.013),rough=-.14,bst=.25),ink=wood('ink',(.060,.060,.062),rough=-.06,spec=.5),cherry=wood('cherry',(.235,.120,.078),rough=-.2,coat=.7),
  cord=cord(),teal=weave('teal',(.045,.13,.135)),brass=flat('brass',(.80,.52,.20),.26,1),brassd=flat('brassd',(.55,.35,.14),.42,1),leather=flat('leather',(.018,.014,.012),.55,0,.5,260,.0006),steel=flat('steel',(.5,.5,.5),.35,1),dark=flat('dark',(.012,.011,.011),.8),card=flat('card',(.42,.30,.19),.85),
  wall=plaster('wall','pl',4.4,(1.42,1.60,1.86),.5,.004),floor=planks(),**{k:paper(k,c) for k,c in PC.items()})
# ---------- 形
P={}
def link(o,c,par=None):
    coll(c).objects.link(o)
    if par is not None: o.parent=par
    return o
def empty(n,c='st'):
    o=bpy.data.objects.new(n,None); P[n]=link(o,c); return o
R0=random.Random(5)
def meshW(name,v,f,mat,c='st',par=None,W=None,uv=None,smooth=True):
    v=np.asarray(v,np.float32); me=bpy.data.meshes.new(name)
    if isinstance(f,np.ndarray):
        me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); n=f.shape[1]; me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*n); me.update(calc_edges=True)
    else: me.from_pydata(v.tolist(),[],f)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if W is not None: a=me.attributes.new('W','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(W,np.float32).ravel())
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',ix); l.data.foreach_set('uv',np.asarray(uv,np.float32)[ix].ravel())
    me.materials.append(M[mat]); return link(bpy.data.objects.new(name,me),c,par)
def spl(p,n):
    p=np.array(p,float)
    if len(p)==2: return p[0]+(p[1]-p[0])*np.linspace(0,1,n)[:,None]
    from scipy.interpolate import CubicSpline
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; return CubicSpline(d,p)(np.linspace(0,d[-1],n))
def bar(name,pts,rx,ry=None,mat='oak',par=None,c='st',up=(0,1,0),n=40,seg=22,sq=2.,cap=.6,raw=False):
    """棒・曲げ木・板。pts=芯の線、rx,ry=太さ（数か、並び）、sq=断面の角ばり、up=ry の向き"""
    q=np.array(pts,float) if raw else spl(pts,n); n=len(q); t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    ip=lambda r:np.interp(np.linspace(0,1,n),np.linspace(0,1,len(r)),r) if hasattr(r,'__len__') else np.full(n,float(r))
    rx=ip(rx); ry=ip(ry) if ry is not None else rx.copy()
    # 端を丸める：端の近くに輪を足す
    e=np.minimum(rx,ry)*cap; Q=[];RX=[];RY=[];TT=[];LL=[]
    for k in(0,.15,.4,.7): Q.append(q[0]+t[0]*e[0]*k);g=math.sqrt(1-(1-k)**2)*.4+.6 if k<1 else 1;RX.append(rx[0]-e[0]*(1-math.sqrt(1-(1-k)**2)));RY.append(ry[0]-e[0]*(1-math.sqrt(1-(1-k)**2)));TT.append(t[0]);LL.append(e[0]*k)
    ok=[i for i in range(n) if L[i]>e[0] and L[-1]-L[i]>e[-1]]
    for i in ok: Q.append(q[i]);RX.append(rx[i]);RY.append(ry[i]);TT.append(t[i]);LL.append(L[i])
    for k in(.7,.4,.15,0): Q.append(q[-1]-t[-1]*e[-1]*k);RX.append(rx[-1]-e[-1]*(1-math.sqrt(1-(1-k)**2)));RY.append(ry[-1]-e[-1]*(1-math.sqrt(1-(1-k)**2)));TT.append(t[-1]);LL.append(L[-1]-e[-1]*k)
    Q,TT,RX,RY,LL=map(np.array,(Q,TT,RX,RY,LL)); u=np.array(up,float); B=u[None]-TT*(TT@u)[:,None]; B/=np.linalg.norm(B,axis=1)[:,None]; A=np.cross(B,TT)
    a=np.linspace(0,2*np.pi,seg,endpoint=False); ca,sa=np.cos(a),np.sin(a); ca,sa=np.sign(ca)*np.abs(ca)**(2/sq),np.sign(sa)*np.abs(sa)**(2/sq)
    X=RX[:,None]*ca; Y=RY[:,None]*sa; vv=Q[:,None]+A[:,None]*X[...,None]+B[:,None]*Y[...,None]; m=len(Q); I=np.arange(m*seg).reshape(m,seg); J=np.roll(I,-1,1)
    f=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4).tolist()+[I[0][::-1].tolist(),I[-1].tolist()]
    o=np.array([R0.uniform(-3,3),R0.uniform(-9,9),R0.uniform(-1.4,1.0)]); W=np.stack([X/.12+o[0]*0+R0.uniform(-.3,.3),np.repeat(LL[:,None],seg,1)/.12+o[1],Y/.12+o[2]],-1)
    ob=meshW(name,vv.reshape(-1,3),f,mat,c,par,W.reshape(-1,3)); return ob
def slab(name,outline,z0,z1,mat,par=None,c='st',bev=.006,seg=3,dish=0,M_=None,holes=None,res=0,scale=.12):
    """輪郭 (x,y) を z0→z1 に押し出した板"""
    bm=bmesh.new(); v=[bm.verts.new((x,y,z0)) for x,y in outline]; f=bm.faces.new(v); r=bmesh.ops.extrude_face_region(bm,geom=[f]); [setattr(q.co,'z',z1) for q in r['geom'] if isinstance(q,bmesh.types.BMVert)]
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    if bev: ed=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle()>.6]; bmesh.ops.bevel(bm,geom=ed,offset=bev,segments=seg,profile=.6,affect='EDGES',clamp_overlap=True)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); co=np.array([q.co for q in me.vertices]); o=(R0.uniform(-1,1),R0.uniform(-9,9),R0.uniform(-1.2,.6)); W=np.stack([co[:,0]/scale+o[0],co[:,1]/scale+o[1],co[:,2]/scale+o[2]],-1)
    a=me.attributes.new('W','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',W.astype(np.float32).ravel()); me.materials.append(M[mat]); ob=link(bpy.data.objects.new(name,me),c,par)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); ob.modifiers.new('n','WEIGHTED_NORMAL').keep_sharp=False
    if M_ is not None: ob.matrix_local=M_
    return ob
def sup(cx,cy,a,b,n=4.,k=72,taper=0):  # 角丸の輪郭（taper：奥をせまく）
    t=np.linspace(0,2*np.pi,k,endpoint=False); x=np.sign(np.cos(t))*np.abs(np.cos(t))**(2/n)*a; y=np.sign(np.sin(t))*np.abs(np.sin(t))**(2/n)*b; return list(zip(cx+x*(1-taper*y/b),cy+y))
def cushion(name,w,d,h,mat,par,mtx,pw=5.,seed=0,puff=1.):  # 詰めもの：ふくらみと縫い目
    n=64; u=np.linspace(-1,1,n); u=np.sign(u)*(1-(1-np.abs(u))**1.6); a,b=np.meshgrid(u,u,indexing='ij'); e=np.clip((1-np.abs(a)**pw)*(1-np.abs(b)**pw),0,1)**.36; r=np.random.default_rng(seed)
    wr=sum(np.sin(a*r.uniform(-5,5)+b*r.uniform(-5,5)+r.uniform(0,6)) for _ in range(6))/6; z=h/2*e*(1+.05*wr)*(1-.10*puff*(1-(1-a**2)*(1-b**2)))
    rc=1-.02*(np.abs(a)**8*np.abs(b)**8)*3; X=a*w/2*rc; Y=b*d/2*rc; v=np.concatenate([np.stack([X,Y,z],-1).reshape(-1,3),np.stack([X,Y,-z*.8],-1).reshape(-1,3)]); I=np.arange(n*n).reshape(n,n); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    o=meshW(name,v,np.concatenate([q,q[:,::-1]+n*n]),mat,'st',par,np.concatenate([v[:n*n],v[:n*n]])); o.modifiers.new('w','WELD').merge_threshold=.0004; o.matrix_local=mtx
    # 縁の玉ぶち
    t=np.linspace(0,2*np.pi,160); 
    pp=[(np.sign(np.cos(x))*abs(np.cos(x))**(2/14)*w/2*.992,np.sign(np.sin(x))*abs(np.sin(x))**(2/14)*d/2*.992,0) for x in t]; g=bar(name+'p',pp,.0042,mat=mat,par=par,up=(0,0,1),n=200,seg=8,cap=.2); g.matrix_local=mtx; return o
MI=lambda *t:Matrix.Translation(t if len(t)==3 else t[0])
def rot(ax,d): return Matrix.Rotation(math.radians(d),4,ax)
# 椅子はすべて、前が -y（写す側）を向く。足の下が z=0
def chair_oak(n):   # 紙ひもの座の食卓椅子
    e=empty(n); sh=.435
    for s in(-1,1):
        bar(n+'f',[(s*.226,-.205,0),(s*.215,-.198,sh+.012)],[.0125,.0165,.0185,.0175],mat='oak',par=e,cap=.5)
        bar(n+'b',[(s*.198,.250,0),(s*.186,.205,.22),(s*.182,.195,.44),(s*.188,.232,.66),(s*.196,.292,.80)],[.0125,.0165,.0185,.0165,.0125],mat='oak',par=e,cap=.9,n=60)
        bar(n+'s1',[(s*.222,-.19,sh-.022),(s*.184,.195,sh-.022)],.0135,.0165,mat='oak',par=e,up=(0,0,1))
        bar(n+'s2',[(s*.224,-.20,.205),(s*.187,.20,.235)],[.0085,.0115,.0085],mat='oak',par=e)
    bar(n+'fr',[(-.215,-.198,sh-.022),(.215,-.198,sh-.022)],.0135,.0165,mat='oak',par=e,up=(0,0,1)); bar(n+'br',[(-.183,.195,sh-.022),(.183,.195,sh-.022)],.0135,.0165,mat='oak',par=e,up=(0,0,1)); bar(n+'st',[(-.206,0,.220),(.206,0,.220)],[.0085,.0115,.0085],mat='oak',par=e)
    # 座：四すみをよけた、少しくぼむ面
    k=70; u=np.linspace(-1,1,k); a,b=np.meshgrid(u,u,indexing='ij'); X=a*(.232-.019*(b+1)); Y=-.004+b*.214; ed=np.maximum(np.abs(a),np.abs(b)); z=sh+.004-.013*(1-ed**2)-.017*np.clip((ed-.90)/.10,0,1)**2; z2=np.full_like(z,sh-.034)
    vv=np.concatenate([np.stack([X,Y,z],-1).reshape(-1,3),np.stack([X*.97,Y*.97,z2],-1).reshape(-1,3)]); I=np.arange(k*k).reshape(k,k); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); rim=np.r_[I[:,0],I[-1,1:],I[-2::-1,-1],I[0,-2:0:-1]]; r2=np.roll(rim,-1); sd=np.stack([rim,rim+k*k,r2+k*k,r2],-1)
    keep=lambda f:f[~((np.abs(vv[f].mean(1)[:,0])>.198)&(vv[f].mean(1)[:,1]<-.178)|(np.abs(vv[f].mean(1)[:,0])>.166)&(vv[f].mean(1)[:,1]>.178))]
    q=keep(q); W=np.stack([a,b,a*0],-1).reshape(-1,3); meshW(n+'seat',vv,np.concatenate([q,q[:,::-1]+k*k,sd]),'cord','st',e,np.concatenate([W,W]))
    bar(n+'t',[(-.196,.262,.735),(-.10,.318,.742),(0,.336,.744),(.10,.318,.742),(.196,.262,.735)],.046,.0085,mat='oak',par=e,up=(0,1,0),n=50,sq=3.4,cap=.9)
    bar(n+'t2',[(-.188,.222,.60),(-.10,.262,.602),(0,.275,.603),(.10,.262,.602),(.188,.222,.60)],.0155,.0075,mat='oak',par=e,up=(0,1,0),n=50,sq=3,cap=.9); return e
def turned(L): return [.0095,.0125,.0150,.0185,.0200,.0170,.0125,.0165,.0165,.0130]
def chair_spin(n,mat='ink'):   # 細い棒を並べた、曲げ木の背の椅子
    e=empty(n); sh=.44; slab(n+'seat',sup(0,0,.222,.212,2.9,96,.07),sh-.034,sh,mat,e,bev=.012,seg=5)
    for sx in(-1,1):
        for sy,yy in((-1,-.13),(1,.145)): bar(n+'l',[(sx*.215,yy+sy*.075,0),(sx*.145,yy,sh-.028)],turned(0),mat=mat,par=e,n=70,cap=.5)
        bar(n+'h',[(sx*.190,-.180,.185),(sx*.186,.196,.185)],[.008,.0135,.008],mat=mat,par=e)
    bar(n+'hh',[(-.188,.005,.185),(.188,.005,.185)],[.008,.0135,.008],mat=mat,par=e)
    t=np.linspace(0,math.pi,60); bk=lambda x,z:(x,.150+.19*(z-sh)/.45+.045*(1-(x/.2)**2)*min(1,(z-sh)/.2),z); hp=[]
    for a in t: x=-.205*np.sign(math.cos(a))*abs(math.cos(a))**.62; z=sh-.01+.445*math.sin(a)**.62 if 0<a<math.pi else sh-.01; hp.append(bk(x*(1 if z>sh+.05 else .93),z))
    bar(n+'hoop',hp,.0115,mat=mat,par=e,n=110,cap=.5)
    for i in range(7):
        x=(i-3)*.0475; xt=x*1.22; zt=sh+.435*(1-abs(xt/.205)**3.2)**(.31)-.004; p0=(x,.158+.03*(1-(x/.2)**2),sh-.01); p1=bk(xt,zt); bar(n+'sp',[p0,p1],[.0050,.0062,.0078,.0062,.0048],mat=mat,par=e,seg=14,cap=.3)
    return e
def chair_soft(n):   # 布ばりの低い肘かけ椅子
    e=empty(n); 
    for s in(-1,1):
        bar(n+'f',[(s*.300,-.265,0),(s*.292,-.255,.30),(s*.292,-.250,.535)],[.0135,.0185,.0165],.0155,mat='walnut',par=e,cap=.5,sq=2.6); bar(n+'b',[(s*.290,.330,0),(s*.284,.265,.25),(s*.284,.262,.50),(s*.276,.375,.80)],[.0135,.0195,.0185,.0130],.0165,mat='walnut',par=e,cap=.8,n=60,sq=2.6)
        bar(n+'a',[(s*.294,-.315,.548),(s*.300,-.15,.556),(s*.300,.10,.545),(s*.284,.300,.535)],[.022,.030,.027,.016],.0115,mat='walnut',par=e,up=(0,0,1),n=50,sq=2.8,cap=.95)
        bar(n+'r',[(s*.288,-.25,.262),(s*.282,.27,.215)],.0115,.022,mat='walnut',par=e,up=(0,0,1),sq=3)
    bar(n+'fr',[(-.288,-.25,.262),(.288,-.25,.262)],.0115,.022,mat='walnut',par=e,up=(0,0,1),sq=3); bar(n+'br',[(-.282,.27,.215),(.282,.27,.215)],.0115,.022,mat='walnut',par=e,up=(0,0,1),sq=3); bar(n+'tr',[(-.277,.355,.752),(0,.372,.758),(.277,.355,.752)],.020,.010,mat='walnut',par=e,sq=3)
    cushion(n+'c1',.545,.565,.145,'teal',e,MI(0,-.012,.342)@rot('X',-5),6,3); cushion(n+'c2',.535,.50,.135,'teal',e,MI(0,.262,.605)@rot('X',73),6,4); return e
def stool(n):   # 三本足の丸い腰かけ
    e=empty(n); sh=.42; slab(n+'s',sup(0,0,.165,.165,2.,96),sh-.036,sh,'walnut',e,bev=.013,seg=6)
    for k in range(3): a=math.radians(90+120*k+20); bar(n+'l',[(math.cos(a)*.190,math.sin(a)*.190,0),(math.cos(a)*.092,math.sin(a)*.092,sh-.03)],[.0115,.0150,.0175,.0165],mat='walnut',par=e,cap=.5)
    for k in range(3): a,b=[math.radians(90+120*q+20) for q in(k,k+1)]; r=.148; bar(n+'r',[(math.cos(a)*r,math.sin(a)*r,.18+.02*k),(math.cos(b)*r,math.sin(b)*r,.18+.02*k)],.0078,mat='walnut',par=e,seg=14)
    return e
def chair_kid(n):   # 子どもの小さな椅子
    e=empty(n); sh=.265; slab(n+'s',sup(0,-.005,.150,.142,3.6,80,.05),sh-.022,sh,'red',e,bev=.008,seg=4)
    for s in(-1,1):
        bar(n+'f',[(s*.140,-.128,0),(s*.122,-.106,sh-.012)],[.0110,.0145,.0155],mat='red',par=e,cap=.5); bar(n+'b',[(s*.136,.158,0),(s*.124,.118,sh-.02),(s*.122,.132,.40),(s*.128,.172,.515)],[.0110,.0145,.0140,.0110],mat='red',par=e,cap=.95,n=50)
        bar(n+'r',[(s*.133,-.118,.12),(s*.131,.140,.12)],.0072,mat='red',par=e,seg=14)
    bar(n+'t',[(-.128,.155,.462),(0,.182,.468),(.128,.155,.462)],.034,.0070,mat='red',par=e,sq=3,n=40,cap=.95); bar(n+'t2',[(-.123,.128,.372),(0,.150,.374),(.123,.128,.372)],.0115,.0062,mat='red',par=e,sq=3,n=40,cap=.9); return e
CH=[chair_oak('c1'),chair_spin('c2'),chair_soft('c3'),stool('c4'),chair_kid('c5')]
# ---------- 背景紙
PW=1.36; ZT=3.78; RC=.50; NX=26; NS=300; YB=dict(p0=1.74,pA=1.60,pB=1.46,pC=1.32); ZF=dict(p0=.002,pA=.008,pB=.014,pC=.020)
def path(k,s):   # s に沿った位置と、手前・上を向く法線
    y0=YB[k]; zf=ZF[k]; Lv=ZT-RC-zf; La=RC*math.pi/2; s=np.asarray(s,float); a=np.clip((s-Lv)/RC,0,math.pi/2); y=np.where(s<Lv,y0,np.where(s<Lv+La,y0-RC*(1-np.cos(a)),y0-RC-(s-Lv-La))); z=np.where(s<Lv,ZT-s,np.where(s<Lv+La,zf+RC*(1-np.sin(a)),zf)); return y,z,-np.cos(a),np.sin(a)
SMAX=dict((k,(ZT-RC)+RC*math.pi/2+(y-RC)+6.2) for k,y in YB.items())
def sheetv(k,s1,t):    # 紙の形。s1＝ほどけた長さ、t＝落ち始めからの秒
    s=np.linspace(0,max(s1,.02),NS); y,z,ny,nz=path(k,s); x=np.linspace(-PW,PW,NX); Lv=ZT-RC; X,Sg=np.meshgrid(x,s,indexing='ij'); sd=sum(map(ord,k)); r=np.random.default_rng(sd); ph=r.uniform(0,6,8)
    dec=math.exp(-max(t-1.0,0)*2.6); lag=np.clip((s1-Sg)/.5,0,1); vert=np.clip((Lv+.3-Sg)/.6,0,1)
    d=vert*lag*np.clip(Sg/.7,0,1)*(.030*dec*np.sin(Sg*3.1-t*9+ph[0]+X*.5)+.0045*np.sin(X*2.2+ph[1]+Sg*.6)+.003*np.sin(X*4.1+ph[2]-Sg*.9))      # 垂れた所のゆれ
    fl=np.clip((Sg-Lv-RC*.6)/.5,0,1); d=d+fl*lag*(.012*dec*np.abs(np.sin(Sg*4.2-t*8+ph[3]))+.0016*(1+np.sin(Sg*1.7+X*1.3))*np.clip(np.abs(X)/PW,0,1)**2)
    Y=y[None]+d*ny[None]; Z=z[None]+d*nz[None]; return np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([X/2.72+.5,Sg/2.72],-1).reshape(-1,2)
I_=np.arange(NX*NS).reshape(NX,NS); QF=np.stack([I_[:-1,:-1],I_[1:,:-1],I_[1:,1:],I_[:-1,1:]],-1).reshape(-1,4)
SH={}
for k in YB:
    v,uv=sheetv(k,SMAX[k] if k=='p0' else .05,9); o=meshW('sh_'+k,v,QF,k,'st',None,None,uv); o.modifiers.new('s','SOLIDIFY').thickness=.0006; P['sh_'+k]=o; SH[k]=o
    # 上の棒に残る巻き
    bar('top_'+k,[(-PW,YB[k]+.052,ZT+.02),(PW,YB[k]+.052,ZT+.02)],.052,mat=k,up=(0,0,1),seg=40,cap=.02); bar('core_'+k,[(-PW-.10,YB[k]+.052,ZT+.02),(PW+.10,YB[k]+.052,ZT+.02)],.021,mat='steel',up=(0,0,1),cap=.1)
for sx in(-1,1):
    bar('pole',[(sx*1.50,1.62,0),(sx*1.50,1.62,4.3)],.019,mat='steel',up=(0,1,0),cap=.1); slab('brk',[(-.012,-.24),(.012,-.24),(.012,.24),(-.012,.24)],-.03,.03,'dark',M_=MI(sx*1.47,1.60,ZT+.02),bev=.003)
for sx in(-1,1):
    pts=[(sx*1.44+math.sin(q*.9)*.004,1.33+.004*math.cos(q),ZT+.02-q*.03) for q in range(80)]
def rollmesh(k):   # 転がる巻き：端に、巻いた紙の層が見える
    e=empty('ro_'+k); seg=64; a=np.linspace(0,2*np.pi,seg,endpoint=False); v=[];f=[]
    for x in(-PW-.002,PW+.002): v+=[(x,math.cos(t),math.sin(t)) for t in a]
    f=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]; uv=[(0,i/seg*.2) for i in range(seg)]+[(1,i/seg*.2) for i in range(seg)]; o=meshW('rb_'+k,v,f,k,'st',e,None,uv); P['rb_'+k]=o
    for x,s in((-PW-.002,-1),(PW+.002,1)):   # 端の渦
        n=420; th=np.linspace(0,2*np.pi*9,n); r=.42+.58*np.linspace(0,1,n); 
        vv=[(x,0,0)]+[(x,math.cos(t),math.sin(t)) for t in a]; meshW('re_'+k,vv,[(0,1+i,1+(i+1)%seg) for i in range(seg)],k,'st',e,None,[(0,0)]*(seg+1),False)
        for rr in np.linspace(.45,.97,7): bar('rs_'+k,[(x,rr*math.cos(t),rr*math.sin(t)) for t in np.linspace(0,2*np.pi,49)],.006,mat='card',par=e,up=(1,0,0),seg=5,raw=True,cap=.01)
        bar('rc_'+k,[(x-.004*s,.36*math.cos(t),.36*math.sin(t)) for t in np.linspace(0,2*np.pi,49)],.06,.01,mat='card',par=e,up=(1,0,0),seg=8,raw=True,cap=.01)
    return e
RO={k:rollmesh(k) for k in('pA','pB','pC')}
# ---------- 部屋
def quad(n,p,mat,c='st',uv=None): return meshW(n,p,[(0,1,2,3)],mat,c,None,None,uv or [(0,0),(1,0),(1,1),(0,1)],False)
bw=.135
for i in range(44):
    x=-3.0+i*bw; o=slab(f'pl{i}',[(x+.0015,-6.5),(x+bw-.0015,-6.5),(x+bw-.0015,2.6),(x+.0015,2.6)],-.03,0,'floor',bev=.0025,seg=2); me=o.data; l=me.uv_layers.new(name='UVMap').data; rw=R0.randrange(12); of=R0.random()
    for lp in me.loops: q=me.vertices[lp.vertex_index].co; l[lp.index].uv=(q.y/4+of,(rw+.03+.94*(q.x-x)/bw)/12)
quad('back',[(-3,2.5,0),(3,2.5,0),(3,2.5,4.6),(-3,2.5,4.6)],'wall'); quad('right',[(2.7,2.5,0),(2.7,-6.5,0),(2.7,-6.5,4.6),(2.7,2.5,4.6)],'wall'); quad('ceil',[(-3,-6.5,4.6),(-3,2.5,4.6),(3,2.5,4.6),(3,-6.5,4.6)],'wall')
XW=-2.55; WY=(-3.3,.95); WZ=(.75,3.95)     # 左の大きな窓
def wl(y0,y1,z0,z1,m='wall',x0=XW-.12,x1=XW): slab('w',[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,m,bev=0)
wl(-12,WY[0],0,4.6); wl(WY[1],2.5,0,4.6); wl(*WY,0,WZ[0]); wl(*WY,WZ[1],4.6)
for i in range(1,5): y=WY[0]+(WY[1]-WY[0])*i/5; wl(y-.022,y+.022,*WZ,'ink',XW-.09,XW-.03)
for i in range(1,4): z=WZ[0]+(WZ[1]-WZ[0])*i/4; wl(*WY,z-.018,z+.018,'ink',XW-.085,XW-.035)
for i,(x,k,r,h) in enumerate([(1.72,'pB',.05,2.72),(1.86,'p0',.055,2.72),(1.96,'pA',.045,2.72),(2.10,'pC',.05,2.4),(-1.78,'pC',.05,2.72),(-1.92,'pA',.05,2.5)]): bar('lean',[(x,1.95-.05*i%.2,0),(x+.03,2.42,h)],r,mat=k,seg=36,cap=.05)
def light(name,kind,loc,e,c,size=.1,col='st',rotq=None,**k):
    l=bpy.data.lights.new(name,kind); l.energy=e; l.color=c
    if kind=='AREA': l.shape='RECTANGLE'; l.size,l.size_y=size
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new(name,l); o.location=loc
    if rotq: o.rotation_euler=rotq
    coll(col).objects.link(o); P[name]=o; return o
light('sun','SUN',(0,0,5),7,(1,.86,.68),math.radians(.9))
sky=light('skyw','AREA',(XW-.35,-1.4,2.4),150,(.80,.90,1.),(4.2,3.6),rotq=(0,math.radians(-90),0)); sky.visible_camera=False
fill=light('fill','AREA',(.6,-7.2,3.2),55,(1,.95,.88),(5,3),rotq=V((.05,-1,.28)).to_track_quat('Z','Y').to_euler()); fill.visible_camera=False
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.80,.88,1); w.node_tree.nodes['Background'].inputs[1].default_value=.16
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cd=cam.data; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_start=.01; cd.dof.use_dof=True; cd.dof.aperture_blades=0
def render(path,spp=8,pct=100,thr=.04,size=(1080,1920),bounce=3):
    r=S.render; r.resolution_x,r.resolution_y=size; r.resolution_percentage=pct; r.film_transparent=False; r.use_persistent_data=True
    C.samples=spp; C.use_adaptive_sampling=thr>0; C.adaptive_threshold=thr; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_input_passes='RGB_ALBEDO_NORMAL'; C.denoising_prefilter='FAST'
    C.max_bounces=bounce+1; C.diffuse_bounces=bounce; C.glossy_bounces=2; C.transmission_bounces=2; C.sample_clamp_indirect=4; C.caustics_reflective=False; C.caustics_refractive=False; C.use_light_tree=False
    r.filepath=path; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='ZIP'; bpy.ops.render.render(write_still=True)
