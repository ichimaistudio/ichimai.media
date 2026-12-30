# 木のかたまりがひらいて家になる（架空の工務店）。x=横 y=奥 z=高さ。木目は軸 y の丸太から切り出したつもりで、全部品が続いている
import bpy, bmesh, math, os, random, time, numpy as np
from mathutils import Vector as V, Matrix, Euler
import sys; sys.path.insert(0,'/root/engawa'); D='/root/engawa/'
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
RZ={'x':((0,0,math.pi/2),(1,0,0)),'z':((-math.pi/2,0,0),(0,0,1)),'y':((0,0,0),(0,1,0))}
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
def img(n,cs='Non-Color'):
    i=bpy.data.images.load(D+'tex/'+n+'.png'); i.colorspace_settings.name=cs; return i
def plaster(name,t,scale,tint,bump,dist,rough=.92,flat=.0):
    m,nt,b=newmat(name); N=nt.nodes;L=nt.links
    g=N.new('ShaderNodeNewGeometry'); mp=N.new('ShaderNodeVectorMath'); mp.operation='SCALE'; mp.inputs['Scale'].default_value=1/scale; L.new(g.outputs['Position'],mp.inputs[0])
    def T(k):
        i=N.new('ShaderNodeTexImage'); i.image=img(k); i.projection='BOX'; i.projection_blend=.3; i.interpolation='Cubic'; L.new(mp.outputs[0],i.inputs[0]); return i.outputs[0]
    hs=N.new('ShaderNodeMix'); hs.data_type='RGBA'; hs.inputs[0].default_value=flat; L.new(T(t+'_c'),hs.inputs[6]); hs.inputs[7].default_value=(.40,.34,.28,1)
    mu=N.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L.new(hs.outputs[2],mu.inputs[6]); mu.inputs[7].default_value=(*tint,1); L.new(mu.outputs[2],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=dist; L.new(T(t+'_h'),bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.25; return m
def flat(name,c,rough=.5,metal=0,emit=0,trans=0):
    m,nt,b=newmat(name); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    return m
LOG=dict(PX=.42,PZ=.86,HR=.86,FREQ=40,TILT=.05)   # 丸太の芯の位置（x方向に長い丸太）
M=dict(wood=wood('wood','x',KY=.62,KA=2.75,KR=.045,**LOG),woodin=wood('woodin','x',off=(.3,.7,.9),tone=-.06,PX=.3,PZ=.4,FREQ=44,HR=.5),beam=wood('beam','y',off=(2.3,.7,.4),tone=-.22,FREQ=40),
  white=plaster('white','pl',3.,(1.75,1.78,1.75),.4,.01,flat=.6),
  cloth=flat('cloth',(.62,.55,.45),.95),indigo=flat('indigo',(.045,.075,.14),.95),dark=flat('dark',(.035,.028,.022),.45),clay=flat('clay',(.30,.13,.075),.7),bulb=None,paper=None)
def emis(n,c,s):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); e.name='E'; e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; nt.links.new(e.outputs[0],o.inputs[0]); return m
WARM=(1.,.58,.27)
# ---------- 形
P={}   # 動く部品
def obj(name,bm,mat,col='fin',bev=.007,seg=2,smooth=True):
    me=bpy.data.meshes.new(name); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); coll(col).objects.link(o); me.materials.append(M[mat] if isinstance(mat,str) else mat)
    if bev:
        md=o.modifiers.new('b','BEVEL'); md.width=bev; md.segments=seg; md.limit_method='ANGLE'; md.angle_limit=math.radians(25); md.harden_normals=False
        o.modifiers.new('n','WEIGHTED_NORMAL').keep_sharp=False
        for p in me.polygons: p.use_smooth=True
    P[name]=o; return o
G=.0012 # 部品どうしのすき間
def prism(name,poly,y0,y1,mat='wood',**k):   # poly は (x,z)、y 方向に押し出し
    bm=bmesh.new(); a=[bm.verts.new((x,y0+G,z)) for x,z in poly]; b=[bm.verts.new((x,y1-G,z)) for x,z in poly]; n=len(poly)
    bm.faces.new(a); bm.faces.new(b[::-1]); [bm.faces.new((a[i],b[i],b[(i+1)%n],a[(i+1)%n])) for i in range(n)]
    return obj(name,bm,mat,**k)
def box(name,x0,x1,y0,y1,z0,z1,mat='wood',**k): return prism(name,[(x0+G,z0+G),(x1-G,z0+G),(x1-G,z1-G),(x0+G,z1-G)],y0,y1,mat,**k)
W=.92; YF=-1.1; YB=1.1; H=3.05; HE=2.48; SL=(H-HE)/W; NL=math.hypot(1,SL); TH=.13*NL   # TH=屋根の厚み（縦方向）
rz=lambda x:H-SL*abs(x)
Z0=.17; Z1=1.30; Z2=1.43; Z3=2.17     # 床・胴差・上の窓の上端
PO=.085                                 # 柱の太さ
# 屋根：上の板（7枚ずつ、すべって軒になる）と下の板
NS=9; TT=TH*.45
for s,q in((1,'R'),(-1,'L')):
    for i in range(NS):
        x0,x1=W*i/NS,W*(i+1)/NS
        prism(f'rf{q}{i}',[(s*x0,rz(x0)),(s*x1,rz(x1)),(s*x1,rz(x1)-TT),(s*x0,rz(x0)-TT)],YF,YB)
    prism('und'+q,[(0,H-TT),(s*W,HE-TT),(s*W,HE-TH),(0,H-TH)],YF,YB)
# 妻の三角（年輪の中心の上）
zt=Z3+.10
prism('gable',[(-W,zt),(W,zt),(W,HE-TH),(0,H-TH),(-W,HE-TH)],YF,YF+.10)
prism('gableB',[(-W+.004,Z1),(W-.004,Z1),(W-.004,HE-TH),(0,H-TH-.002),(-W+.004,HE-TH)],YB-.10,YB-.002); 
box('head',-W,W,YF,YF+.12,Z3,zt); None
for s,q in((-1,'L'),(1,'R')):
    a,b=sorted((s*W,s*(W-PO)))
    box('pu'+q,a,b,YF,YF+.12,Z2,Z3); box('pd'+q,a,b,YF,YF+.12,Z0,Z1)
# 上の縦板（くるりと回って格子になる）
NP=16; pw=2*(W-PO)/NP; LT=.045
for i in range(NP): box(f'lv{i:02d}',-(W-PO)+pw*i,-(W-PO)+pw*(i+1),YF,YF+LT,Z2,Z3,bev=.005)
# 下の縦板（左右に引かれて開く）
ND=8; dw=2*(W-PO)/ND
for i in range(ND): box(f'dr{i}',-(W-PO)+dw*i-(.012 if i==0 else 0),-(W-PO)+dw*(i+1)+(.012 if i==ND-1 else 0),YF+.001,YF+.036,Z0,Z1,bev=.005)
# 側面（右・左）。右は細い窓がひらく
for s,q in((-1,'L'),(1,'R')):
    a,b=sorted((s*W,s*(W-.08)))
    box('su0'+q,a,b,YF+.12,YB,Z1,1.62); box('su2'+q,a,b,YF+.12,YB,1.98,zt)
    n=5; L_=(YB-.12-(YF+.36))/n
    box('suF'+q,a,b,YF+.12,YF+.36,1.62,1.98); box('suB'+q,a,b,YB-.12,YB,1.62,1.98)
    for i in range(n): box(f'sw{q}{i}',a,b,YF+.36+L_*i,YF+.36+L_*(i+1),1.62,1.98,bev=.005)
    prism('su3'+q,[(a,zt),(b,zt),(b,HE-TH),(a,HE-TH)],YF+.10,YB-.10)
    # 1階の側面：前半分が引き戸
    box('sdB'+q,a,b,.25,YB,Z0,Z1); box('sdF'+q,a,b,YF+.12,YF+.22,Z0,Z1)
    for i in range(3):
        w_=(.25-(YF+.22))/3; o_=s*.0; box(f'sd{q}{i}',*( (s*W-.035,s*W) if s>0 else (s*W,s*W+.035)),YF+.22+w_*i,YF+.22+w_*(i+1),Z0,Z1,bev=.005)
box('sdBack',-W+.081,W-.081,YB-.10,YB-.002,Z0,Z1)
exec(open(D+'deck.py').read())
# ---------- 中（閉じている間は見えない）
IN='in'
box('fl1',-W+.09,W-.09,YF+.13,YB-.11,Z0-.004,Z0+.004,'woodin',col=IN,bev=0)
box('fl2',-W+.09,W-.09,-.30,YB-.11,Z1+.02,Z2-.02,'woodin',col=IN,bev=.004)   # 手前は吹き抜け
box('inw',-W+.085,W-.085,YB-.125,YB-.105,Z0,2.40,'white',col=IN,bev=0)
for s in(-1,1): box(f'inws{s}',*sorted((s*(W-.082),s*(W-.094))),.27,YB-.12,Z0,Z1,'white',col=IN,bev=0)
box('shelfwall',-.12,-.06,.15,YB-.12,Z0,Z1,'white',col=IN,bev=.004)
for i in range(4): box(f'joi{i}',-W+.09,W-.09,-.30+.40*i,-.24+.40*i,Z1-.07,Z1+.018,'beam',col=IN,bev=.005)
for i,x in enumerate((-.45,0.,.45)): prism(f'raf{i}',[(x-.03,Z3+.05),(x+.03,Z3+.05),(x+.03,Z3+.13),(x-.03,Z3+.13)],YF+.13,YB-.12,'beam',col=IN,bev=.005)
for s,q in((1,'R'),(-1,'L')):
    for i in range(6):
        y=YF+.25+.36*i; prism(f'tar{q}{i}',[(0,H-TH-.004),(s*(W-.09),rz(W-.09)-TH-.004),(s*(W-.09),rz(W-.09)-TH-.07),(0,H-TH-.075)],y,y+.045,'beam',col=IN,bev=.004)
box('daikoku',-.05,.05,-.36,-.26,Z0,2.75,'beam',col=IN,bev=.008)
# 階段
for i in range(8): box(f'st{i}',.30,.72,.98-.13*i-.13,.98-.13*i,Z0+.14*(i+1)-.03,Z0+.14*(i+1),'woodin',col=IN,bev=.004)
# 食卓・椅子・器
box('tb',-.66,-.14,-.78,-.46,.455,.48,'woodin',col=IN,bev=.005)
for x in(-.63,-.19):
    for y in(-.75,-.51): box(f'tl{x}{y}',x,x+.025,y,y+.025,Z0,.455,'woodin',col=IN,bev=.003)
def chair(n,x,y,r):
    bm=bmesh.new()
    def b(x0,x1,y0,y1,z0,z1):
        m=bmesh.ops.create_cube(bm,size=1)['verts']
        for v in m: v.co=V(((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0)))
    b(-.07,.07,-.07,.07,.145,.16)
    for a in(-.065,.055):
        b(a,a+.01,-.065,-.055,0,.145); b(a,a+.01,.055,.065,0,.30)
    b(-.07,.07,.055,.066,.24,.30); bmesh.ops.transform(bm,matrix=Matrix.Translation((x,y,Z0))@Matrix.Rotation(r,4,'Z'),verts=bm.verts); return obj(n,bm,'dark',col=IN,bev=.003)
chair('ch1',-.52,-.36,.1); chair('ch2',-.27,-.35,-.15); chair('ch3',-.145,-.87,math.pi+.06)
def lathe(n,prof,loc,mat,col=IN,seg=40):
    bm=bmesh.new(); rs=[]
    for r,z in prof: rs.append([bm.verts.new((loc[0]+r*math.cos(2*math.pi*k/seg),loc[1]+r*math.sin(2*math.pi*k/seg),loc[2]+z)) for k in range(seg)])
    for a,b in zip(rs[:-1],rs[1:]):
        for k in range(seg): bm.faces.new((a[k],a[(k+1)%seg],b[(k+1)%seg],b[k]))
    o=obj(n,bm,mat,col=col,bev=0); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
lathe('vase',[(.001,0),(.028,0),(.036,.03),(.03,.06),(.014,.075),(.017,.085)],(-.34,-.62,.48),'clay')
zab('zab',-.36,-.86,Z0+.006,.125,.042); lathe('yun',[(.001,.004),(.017,.0),(.021,.006),(.0235,.045),(.0215,.046),(.019,.036),(.001,.034)],(-.53,-.93,Z0+.006),'clay')
# 吊り灯り
M['bulb']=emis('bulb',WARM,0); M['bulb2']=emis('bulb2',WARM,0); M['bulb3']=emis('bulb3',WARM,0)
def pend(n,x,y,z,top,mat,r=.055):
    lathe(n+'s',[(.008,.05),(r*.5,.045),(r*.9,.02),(r,0),(r*.96,0),(r*.86,.018),(r*.45,.04)],(x,y,z),'dark'); lathe(n+'b',[(.001,-.004),(.018,.002),(.024,.016),(.018,.032),(.001,.038)],(x,y,z),mat); box(n+'c',x-.0025,x+.0025,y-.0025,y+.0025,z+.05,top,'dark',col=IN,bev=0)
pend('pe1',-.40,-.62,.86,2.6,'bulb2'); pend('pe2',.36,-.58,1.80,2.6,'bulb'); pend('pe3',-.30,-.05,1.93,2.6,'bulb')
# 本棚と本
rnd=random.Random(4)
for i in range(4): box(f'bs{i}',.05,.28,YB-.30,YB-.13,Z0+.05+.26*i,Z0+.07+.26*i,'woodin',col=IN,bev=.002)
# 台所
box('kc',-.80,-.16,.70,.95,Z0,.52,'woodin',col=IN,bev=.004); box('kt',-.81,-.15,.68,.97,.522,.542,'dark',col=IN,bev=.003)
for i,z in enumerate((.78,.98)): box(f'ks{i}',-.76,-.20,.86,.97,z,z+.014,'woodin',col=IN,bev=.002)
for i,(x,z,r,h,mm) in enumerate(((-.70,.794,.022,.05,'clay'),(-.63,.794,.026,.035,'cloth'),(-.55,.794,.026,.035,'cloth'),(-.44,.794,.018,.075,'dark'),(-.36,.794,.03,.03,'clay'),(-.28,.794,.022,.06,'cloth'),(-.68,.994,.035,.03,'cloth'),(-.56,.994,.02,.07,'clay'),(-.46,.994,.03,.045,'dark'),(-.33,.994,.026,.055,'cloth'),(-.62,.542,.045,.06,'clay'),(-.30,.542,.03,.09,'cloth'))): lathe(f'cup{i}',[(.001,0),(r*.7,0),(r,h*.4),(r*.92,h),(r*.8,h),(r*.8,h*.3),(.001,h*.2)],(x,.90 if z>.7 else .82,z),mm)
# 2階：低い手すり・本
box('rail',-W+.09,W-.09,-.30,-.285,Z2+.17,Z2+.19,'dark',col=IN,bev=.002)
for i in range(17): box(f'ra{i}',-.80+.1*i,-.796+.1*i,-.295,-.290,Z2-.02,Z2+.17,'dark',col=IN,bev=0)
x=-.70
while x<-.10:
    w=rnd.uniform(.012,.03); h=rnd.uniform(.11,.17); m=flat(f'bk{x:.3f}',rnd.choice([(.55,.45,.32),(.25,.08,.05),(.08,.10,.10),(.62,.57,.48),(.32,.22,.10)]),.8); box(f'bk{x:.3f}',x,x+w,.80,.92,Z2+.30,Z2+.30+h,m,col=IN,bev=.002); x+=w+.002
box('bkb',-.72,-.06,.78,YB-.12,Z2+.28,Z2+.30,'woodin',col=IN,bev=.002)
# 石と苔
def stone(n,x,y,r,sq,seed):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); rr=random.Random(seed); from mathutils import noise
    for v in bm.verts:
        p=v.co.copy(); k=1+.22*noise.noise(p*1.1+V((seed,0,0)))+.05*noise.noise(p*3+V((0,seed,0))); v.co=V((p.x*r*k,p.y*r*.8*k,p.z*r*sq*k))
    bmesh.ops.transform(bm,matrix=Matrix.Translation((x,y,r*sq*.62))@Matrix.Rotation(rr.uniform(0,6),4,'Z'),verts=bm.verts)
    o=obj(n,bm,M['stone'],col='props',bev=0); [setattr(p,'use_smooth',True) for p in o.data.polygons]; return o
M['stone']=plaster('stone','st',.9,(2.6,2.55,2.5),.5,.008,.75)
# ---------- 庭木（株立ち）。根元から伸びる
bark=flat('bark',(.20,.16,.125),.85); lf=flat('lf',(.105,.17,.045),.5)
nt=lf.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]; tr=nt.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(.30,.42,.07,1); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.42; o=[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0]; nt.links.new(b.outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0])
oi=nt.nodes.new('ShaderNodeAttribute'); oi.attribute_name='rv'; rp=nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color=(.055,.105,.028,1); rp.color_ramp.elements[1].color=(.20,.25,.06,1); nt.links.new(oi.outputs['Fac'],rp.inputs[0]); nt.links.new(rp.outputs[0],b.inputs['Base Color'])
TREES=[]
def tree(n,base,hgt,seed,stems=4,nl=1.):
    r=random.Random(seed); VS=[];FS=[];LVp=[];LVc=[];LVl=[];LVr=[];VL=[]
    def tube(pts,rads,L0):
        k=6; o=len(VS); L=L0
        for i,(p,q) in enumerate(zip(pts,rads)):
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); u=d.cross(V((.2,.97,.1))).normalized(); v=d.cross(u); L+= (p-pts[i-1]).length if i else 0
            for a in range(k): w=a*2*math.pi/k; VS.append(p+(u*math.cos(w)+v*math.sin(w))*q); VL.append(L)
        for i in range(len(pts)-1):
            for a in range(k): FS.append((o+i*k+a,o+i*k+(a+1)%k,o+(i+1)*k+(a+1)%k,o+(i+1)*k+a))
        return L
    def leafs(p,d,L):
        for _ in range(int(r.choice((4,5,6))*nl)):
            c=p+V((r.gauss(0,.035),r.gauss(0,.035),r.gauss(0,.025)))*hgt/2.4; e=(d*.5+V((r.gauss(0,.8),r.gauss(0,.8),r.gauss(-.1,.35)))).normalized(); s=r.uniform(.045,.075)*hgt/2.4; u=e.cross(V((r.gauss(0,.4),r.gauss(0,.4),1))).normalized(); w=u.cross(e)
            for f,g,h in((0,0,0),(.3,.21,.03),(.68,.18,.02),(1,0,-.06),(.68,-.18,.02),(.3,-.21,.03)): LVp.append(c+(e*f+u*g+w*h)*s); LVc.append(c); LVl.append(L)
            LVr.extend([r.random()]*6)
    def branch_(p,d,ln,rad,lv,L):
        n_=7; pts=[p]; rs=[rad]; q=p.copy(); dd=d.copy()
        for i in range(n_): dd=(dd+V((r.gauss(0,.10),r.gauss(0,.10),.05+r.gauss(0,.05)))).normalized(); q=q+dd*ln/n_; pts.append(q.copy()); rs.append(rad*(1-.75*(i+1)/n_))
        tube(pts,rs,L)
        if lv==0:
            for i in range(2,n_+1): leafs(pts[i],dd,L+ln*i/n_)
            return
        for k in range({3:6,2:5,1:4}[lv]):
            i=r.randint(2 if lv<3 else 3,n_); e=(pts[i]-pts[i-1]).normalized(); sd=V((r.gauss(0,1),r.gauss(0,1),r.uniform(-.1,.5))).normalized(); branch_(pts[i],(e*.75+sd*.75).normalized(),ln*r.uniform(.36,.55),rs[i]*.6,lv-1,L+ln*i/n_)
    for k in range(stems):
        a=k*2*math.pi/stems+r.uniform(-.4,.4); branch_(V((.03*math.cos(a),.03*math.sin(a),-.02)),V((.17*math.cos(a),.17*math.sin(a),1)).normalized(),hgt*r.uniform(.62,.85),.017*hgt/2.4,3 if False else 2,0)
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in VS],[],FS); me.materials.append(bark); [setattr(p,'use_smooth',True) for p in me.polygons]; o1=bpy.data.objects.new(n,me); coll('props').objects.link(o1)
    m2=bpy.data.meshes.new(n+'l'); m2.from_pydata([tuple(v) for v in LVp],[],[tuple(range(i,i+6)) for i in range(0,len(LVp),6)]); m2.materials.append(lf); at=m2.attributes.new('rv','FLOAT','POINT'); at.data.foreach_set('value',LVr); o2=bpy.data.objects.new(n+'l',m2); coll('props').objects.link(o2)
    A1=np.array([tuple(v) for v in VS],np.float32); L1=np.array(VL,np.float32); A2=np.array([tuple(v) for v in LVp],np.float32); C2=np.array([tuple(v) for v in LVc],np.float32); L2=np.array(LVl,np.float32); LM=max(L1.max(),L2.max()); print(n,'leaves',len(LVp)//6)
    def grow(u,sway=0.):
        for ob in(o1,o2): ob.hide_render=u<=0; ob.location=base; ob.update_tag(refresh={'OBJECT','DATA'})
        if u<=0: return
        g=.10+.90*u; X=A1*g; me.vertices.foreach_set('co',X.ravel()); me.update()
        k=np.clip((u*1.5-L2/LM*.55-.25)/.45,0,1); k=k*k*(3-2*k)
        sw=np.zeros_like(C2); sw[:,0]=sway*C2[:,2]*(1+.3*np.sin(C2[:,1]*9)); sw[:,1]=sway*.5*C2[:,2]*np.sin(C2[:,0]*7+C2[:,2]*5)
        Y=C2*g+(A2-C2)*k[:,None]+sw; m2.vertices.foreach_set('co',Y.astype(np.float32).ravel()); m2.update()
    TREES.append(grow); return grow
exec(open(D+'garden.py').read())
# ---------- カメラ
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=24; cam.data.lens=50; cam.data.dof.use_dof=True; cam.data.clip_end=100
# ---------- 光
LI={}
def light(n,typ,loc,e,c,size=.02,grp='sky',rot=None,**k):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c
    if typ=='AREA': d.size=size
    elif typ=='SUN': d.angle=size
    else: d.shadow_soft_size=size
    o=bpy.data.objects.new(n,d); coll('L_'+grp).objects.link(o); o.location=loc
    if rot: o.rotation_euler=rot
    for a,b in k.items(): setattr(d,a,b)
    LI[n]=o; return o
exec(open(D+'sky.py').read())
# 葉影：画面の外の枝（日差しをまだらにする）
bm=bmesh.new(); rl=random.Random(11)
def leaf(c,s):
    d=V((rl.gauss(0,1),rl.gauss(0,1),rl.gauss(-.3,.6))).normalized(); u=d.cross(V((rl.gauss(0,1),rl.gauss(0,1),rl.gauss(0,1)))).normalized()
    p=[c, c+d*s*.35+u*s*.20, c+d*s*.7+u*s*.15, c+d*s, c+d*s*.7-u*s*.15, c+d*s*.35-u*s*.20]; bm.faces.new([bm.verts.new(q) for q in p])
def twig(a,b,w,lv):
    d=(b-a); n=d.cross(V((.3,.9,.1))).normalized()*w; bm.faces.new([bm.verts.new(q) for q in(a+n,b+n*.6,b-n*.6,a-n)])
    if lv==0:
        for k in range(7): leaf(a+d*rl.uniform(.1,1.05),rl.uniform(.13,.24))
        return
    for k in range(4+lv):
        t=rl.uniform(.25,1); q=a+d*t; e=(d.normalized()+V((rl.gauss(0,.65),rl.gauss(0,.65),rl.gauss(0,.65)))).normalized()*d.length*rl.uniform(.35,.6); twig(q,q+e,w*.5,lv-1)
for k in range(3): twig(V((-.2+k*.5,-1.6+k*.4,.6*k)),V((-.4+k*1.0,.9,1.1*k-.4)),.03,2)
gb=obj('branch',bm,'cloth',col='gobo',bev=0)
gb2=bpy.data.objects.new('branch2',gb.data); coll('gobo').objects.link(gb2); P['branch2']=gb2
def sunset(az,el,e=4.6,c=(1,.86,.68)):   # az: 右手前から何度、el: 高さ
    d=V((math.sin(math.radians(az))*math.cos(math.radians(el)),-math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el))))
    LI['sun'].rotation_euler=d.to_track_quat('Z','Y').to_euler(); LI['sun'].data.energy=e; LI['sun'].data.color=c; return d
def show(cols):
    for n,c in COL.items(): c.hide_render=n not in cols
def cams(loc,tgt,lens,fst=5.6,foc=None):
    cam.location=loc; q=(V(tgt)-V(loc)); cam.rotation_euler=q.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens; cam.data.dof.aperture_fstop=fst; cam.data.dof.focus_distance=foc or q.length
def render(path,spp=12,pct=100,thr=.03,exr=True,preview=False):
    r=S.render; r.resolution_x=1080; r.resolution_y=1920; r.resolution_percentage=pct; r.film_transparent=False; r.use_persistent_data=True
    C.samples=spp; C.use_adaptive_sampling=thr>0; C.adaptive_threshold=thr; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_input_passes='RGB_ALBEDO_NORMAL'; C.denoising_prefilter='FAST'
    C.max_bounces=4; C.diffuse_bounces=2; C.glossy_bounces=2; C.transmission_bounces=2; C.sample_clamp_indirect=4; C.caustics_reflective=False; C.caustics_refractive=False; C.use_light_tree=False
    r.filepath=path; r.image_settings.file_format='OPEN_EXR' if exr else 'JPEG'
    if exr: r.image_settings.color_depth='16'; r.image_settings.exr_codec='ZIP'
    S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=globals().get('EXPO',0)
    bpy.ops.render.render(write_still=True)
