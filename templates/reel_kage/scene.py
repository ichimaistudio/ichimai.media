# 小さな椅子と、大きな影。手前に、真ちゅうのレンズ（羽根がひらく）。x=横 y=奥 z=高さ（m）
exec(open('/root/kage/parts.py').read())
for k in list(M):
    if k in('p0','pA','pB','pC','teal','steel','card','leather'): M.pop(k)
M['black']=flat('black',(.010,.0098,.0095),.46,0,.35,700,.0002,.5); M['ivory']=flat('ivory',(.80,.70,.52),.6); M['inkf']=flat('inkf',(.012,.008,.005),.6)
def baked(n,c,bs,bd,rough,wall):    # 先に絵にした、むらと凹凸（tex.py）
    m,nt,b=newmat(n);N=nt.nodes;L=nt.links
    if wall: u=N.new('ShaderNodeUVMap').outputs[0]
    else: a=N.new('ShaderNodeAttribute');a.attribute_name='W';u=a.outputs['Vector']
    def T(k): i=N.new('ShaderNodeTexImage');i.image=img(k);L.new(u,i.inputs[0]);return i.outputs[0]
    v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=c;L.new(T(('wall' if wall else 'deck')+'_c'),v.inputs[0]);o=v.outputs[0]
    if not wall: oi=N.new('ShaderNodeObjectInfo');mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=.90;mr.inputs[4].default_value=1.05;L.new(oi.outputs['Random'],mr.inputs[0]);s=N.new('ShaderNodeVectorMath');s.operation='SCALE';L.new(o,s.inputs[0]);L.new(mr.outputs[0],s.inputs['Scale']);o=s.outputs[0];L.new(T('deck_r'),b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=rough
    L.new(o,b.inputs['Base Color']);bump(nt,b,T(('wall' if wall else 'deck')+'_h'),bs,bd);b.inputs['Specular IOR Level'].default_value=.3 if wall else .5;M[n]=m
baked('paper',(.94,.90,.845),.8,.006,.82,True); baked('deck',(.86,.83,.775),.6,.0016,.4,False)
M['skirt']=flat('skirt',(.76,.735,.69),.38)
def worn(m):       # 塗りのかどが、少しはげて木が見える
    nt=m.node_tree;N=nt.nodes;L=nt.links;mx=[q for q in N if q.type=='MIX'][0];g=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=38;n.inputs['Detail'].default_value=5;tc=N.new('ShaderNodeTexCoord');L.new(tc.outputs['Object'],n.inputs['Vector'])
    a=N.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=WR[0];L.new(g.outputs['Pointiness'],a.inputs[0]);a.inputs[2].default_value=WR[1];b=N.new('ShaderNodeMath');b.operation='MULTIPLY_ADD';L.new(n.outputs[0],b.inputs[0]);b.inputs[1].default_value=6.;b.inputs[2].default_value=-3.9;c=N.new('ShaderNodeMath');c.operation='ADD';L.new(a.outputs[0],c.inputs[0]);L.new(b.outputs[0],c.inputs[1]);d=N.new('ShaderNodeMapRange');d.inputs[3].default_value=.95;d.inputs[4].default_value=.12;L.new(c.outputs[0],d.inputs[0]);L.new(d.outputs[0],mx.inputs[0])
def boardmat():
    m,nt,b=newmat('cherry2');N=nt.nodes;L=nt.links;g=N.new('ShaderNodeTexCoord');p=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Object'],p.inputs[0]);q=N.new('ShaderNodeCombineXYZ')
    for k,(o,w) in enumerate(((0,.60),(2,.84))):
        a=N.new('ShaderNodeMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=1/w;a.inputs[2].default_value=.5;L.new(p.outputs[o],a.inputs[0]);L.new(a.outputs[0],q.inputs[k])
    def T(k): i=N.new('ShaderNodeTexImage');i.image=img('board_'+k);L.new(q.outputs[0],i.inputs[0]);return i.outputs[0]
    v=N.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(.085,.036,.024);L.new(T('Col'),v.inputs[0]);L.new(v.outputs[0],b.inputs['Base Color']);bump(nt,b,T('H'),.35,.0006);b.inputs['Roughness'].default_value=.5;b.inputs['Specular IOR Level'].default_value=.2;M['cherry2']=m
def redmat():      # 赤い塗り。木目がうっすら浮き、かどは少しはげている
    m,nt,b=newmat('red');N=nt.nodes;L=nt.links;a=N.new('ShaderNodeAttribute');a.attribute_name='W';v=N.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs['Scale'].default_value=.22;L.new(a.outputs['Vector'],v.inputs[0])
    def T(k): i=N.new('ShaderNodeTexImage');i.image=img('deck_'+k);L.new(v.outputs[0],i.inputs[0]);return i.outputs[0]
    def sc(c,s): q=N.new('ShaderNodeVectorMath');q.operation='MULTIPLY';q.inputs[1].default_value=[x/.84 for x in c];L.new(s,q.inputs[0]);return q.outputs[0]
    t=T('c');mx=N.new('ShaderNodeMix');mx.data_type='RGBA';L.new(sc((.50,.33,.18),t),mx.inputs[6]);L.new(sc((.47,.034,.015),t),mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color']);bump(nt,b,T('h'),.5,.0006);b.inputs['Roughness'].default_value=.36;b.inputs['Specular IOR Level'].default_value=.45;M['red']=m
boardmat(); redmat(); WR=(9.,-4.5); worn(M['red'])
def turned_brass(n,c,r,amp):    # 旋盤でひいた、ごく細い輪の跡
    m,nt,b=newmat(n);N=nt.nodes;L=nt.links;tc=N.new('ShaderNodeTexCoord');sp=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Object'],sp.inputs[0]);cb=N.new('ShaderNodeCombineXYZ');L.new(sp.outputs[0],cb.inputs[0]);L.new(sp.outputs[2],cb.inputs[1])
    ln=N.new('ShaderNodeVectorMath');ln.operation='LENGTH';L.new(cb.outputs[0],ln.inputs[0]);n1=N.new('ShaderNodeTexNoise');n1.noise_dimensions='1D';n1.inputs['Scale'].default_value=1900;n1.inputs['Detail'].default_value=2;L.new(ln.outputs['Value'],n1.inputs['W'])
    n2=N.new('ShaderNodeTexNoise');n2.inputs['Scale'].default_value=34;n2.inputs['Detail'].default_value=5;L.new(tc.outputs['Object'],n2.inputs['Vector'])
    bump(nt,b,n1.outputs[0],amp,.0001);mr=N.new('ShaderNodeMapRange');mr.inputs[1].default_value=.3;mr.inputs[2].default_value=.7;mr.inputs[3].default_value=r-.03;mr.inputs[4].default_value=r+.07;L.new(n2.outputs[0],mr.inputs[0]);L.new(mr.outputs[0],b.inputs['Roughness'])
    v=N.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=c;m2=N.new('ShaderNodeMapRange');m2.inputs[1].default_value=.3;m2.inputs[2].default_value=.72;m2.inputs[3].default_value=1.04;m2.inputs[4].default_value=.86;L.new(n2.outputs[0],m2.inputs[0]);L.new(m2.outputs[0],v.inputs['Scale']);L.new(v.outputs[0],b.inputs['Base Color']);b.inputs['Metallic'].default_value=1;M[n]=m
turned_brass('br1',(.86,.58,.26),.20,.22); turned_brass('br2',(.80,.52,.22),.30,.3)
def blademat():    # 青みのある薄い鋼。弧にそって、みがいた跡
    m,nt,b=newmat('blade');N=nt.nodes;L=nt.links;uv=N.new('ShaderNodeUVMap');p=N.new('ShaderNodeVectorMath');p.operation='MULTIPLY';p.inputs[1].default_value=(22,1500,1);L.new(uv.outputs[0],p.inputs[0]);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=3;L.new(p.outputs[0],n.inputs['Vector']);bump(nt,b,n.outputs[0],.14,.0001)
    oi=N.new('ShaderNodeObjectInfo');mr=N.new('ShaderNodeMapRange');mr.inputs[3].default_value=.84;mr.inputs[4].default_value=1.14;L.new(oi.outputs['Random'],mr.inputs[0]);v=N.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs[0].default_value=(.46,.49,.56);L.new(mr.outputs[0],v.inputs['Scale']);L.new(v.outputs[0],b.inputs['Base Color'])
    b.inputs['Metallic'].default_value=1;m2=N.new('ShaderNodeMapRange');m2.inputs[1].default_value=.3;m2.inputs[2].default_value=.7;m2.inputs[3].default_value=.25;m2.inputs[4].default_value=.40;L.new(n.outputs[0],m2.inputs[0]);L.new(m2.outputs[0],b.inputs['Roughness']);M['blade']=m
blademat()
def glassmat():
    m=bpy.data.materials.new('glass');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;L=nt.links;N.clear();o=N.new('ShaderNodeOutputMaterial');t=N.new('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.97,.985,.975,1);g=N.new('ShaderNodeBsdfGlossy');g.inputs['Roughness'].default_value=.012
    lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;rp=N.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].color=(.60,.42,1,1);rp.color_ramp.elements[1].color=(1,.72,.40,1);rp.color_ramp.elements[0].position=.02;rp.color_ramp.elements[1].position=.5;L.new(lw.outputs['Facing'],rp.inputs[0]);L.new(rp.outputs[0],g.inputs[0])
    f=N.new('ShaderNodeFresnel');f.inputs[0].default_value=1.5;k=N.new('ShaderNodeMath');k.operation='MULTIPLY';k.inputs[1].default_value=1.15;k.use_clamp=True;L.new(f.outputs[0],k.inputs[0]);mx=N.new('ShaderNodeMixShader');L.new(k.outputs[0],mx.inputs[0]);L.new(t.outputs[0],mx.inputs[1]);L.new(g.outputs[0],mx.inputs[2]);L.new(mx.outputs[0],o.inputs[0]);M['glass']=m
glassmat()
C.shading_system=False      # OSL は使わない（ふつうの計算のほうが、ずっと速い）
# ---------- 写真室：紙、赤い小さな椅子、影だけの椅子
PW=1.9; YB=1.12; RC=.004; ZT=3.4
def cyc():
    Lv=ZT-RC; La=RC*math.pi/2; s=np.linspace(0,ZT,160); x=np.linspace(-PW,PW,90); a=np.clip((s-Lv)/RC,0,math.pi/2)
    y=np.where(s<Lv,YB,np.where(s<Lv+La,YB-RC*(1-np.cos(a)),YB-RC-(s-Lv-La))); z=np.where(s<Lv,ZT-s,np.where(s<Lv+La,RC*(1-np.sin(a)),0)); X,G=np.meshgrid(x,s,indexing='ij'); d=np.clip((Lv+.2-G)/.6,0,1)*(.006*np.sin(X*2.1+G*.7)+.004*np.sin(X*3.7-G*1.1+2))
    Y=y[None]-np.cos(a)[None]*d; v=np.stack([X,Y,np.broadcast_to(z,X.shape)],-1).reshape(-1,3); I=np.arange(len(x)*len(s)).reshape(len(x),len(s)); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); return meshW('paper',v,q,'paper','pa',None,None,np.stack([X/3.8+.5,1-G/3.4],-1).reshape(-1,2))
PAP=cyc(); FLR=[]
bw=.142
for i in range(27):
    x=-PW+i*bw; off=R0.uniform(0,3); yy=[YB-.004]; 
    while yy[-1]>-6: yy.append(yy[-1]-(R0.uniform(1.6,2.6) if len(yy)>1 else R0.uniform(.5,2.4)))
    for y1,y0 in zip(yy[:-1],yy[1:]): FLR.append(slab('fp',[(x+.0008,y0+.0008),(x+bw-.0008,y0+.0008),(x+bw-.0008,y1-.0008),(x+.0008,y1-.0008)],-.02,0,'deck',None,'pa',bev=.0016,seg=2,scale=1.024))
FLR.append(slab('fb',[(-PW,-7),(PW,-7),(PW,YB),(-PW,YB)],-.05,-.012,'dark',None,'pa',bev=0))
FLR.append(slab('sk',[(YB-.013,0),(YB+.01,0),(YB+.01,.088),(YB-.007,.088),(YB-.013,.078)],-PW,PW,'skirt',None,'pa',bev=.0015,seg=2)); FLR[-1].matrix_local=Matrix(((0,0,1,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
KID=chair_kid('kid')
OAK=chair_oak('oak'); bpy.context.view_layer.update(); vv=[];ff=[];n0=0
for o in OAK.children:
    me=o.data; c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); vv.append(c.reshape(-1,3)); ff+=[[i+n0 for i in p.vertices] for p in me.polygons]; n0+=len(me.vertices)
OV=np.concatenate(vv)
for o in list(OAK.children)+[OAK]: bpy.data.objects.remove(o)
SDW=meshW('shadow',OV,ff,'dark','sh'); 
for a in('camera','diffuse','glossy','transmission','volume_scatter'): setattr(SDW,'visible_'+a,False)
S0=.613
def grow(s,cx=0.):      # 影のもとの形。足もとは赤い椅子に合わせたまま、上へいくほど大きく
    z=OV[:,2]; g=np.clip(z/.44,0,1); k=S0+(s-S0)*g; v=np.stack([OV[:,0]*k,OV[:,1]*k,z*s],-1); return v.astype(np.float32)
# ---------- レンズ
LE=empty('lens','le'); LP=[]
def lathe(n,prof,mat,seg=180,par=LE,knurl=0,kd=.0):     # prof=(半径, 奥行き) の並び
    p=np.array(prof,float); a=np.linspace(0,2*np.pi,seg,endpoint=False); r=p[:,0][:,None]*np.ones(seg)
    if knurl: r=r-(kd*(np.arange(seg)%4<2))[None]*np.array([q[2] if len(q)>2 else 1 for q in prof])[:,None] if False else r
    v=np.stack([r*np.cos(a),np.broadcast_to(p[:,1][:,None],r.shape),r*np.sin(a)],-1); I=np.arange(r.size).reshape(r.shape); J=np.roll(I,-1,1); f=np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4); o=meshW(n,v.reshape(-1,3),f,mat,'le',par,np.zeros((r.size,3))); return o
def rnd(pts,b=.0007,k=4):   # 角を小さく丸める
    p=[np.array(q,float) for q in pts]; o=[p[0]]
    for i in range(1,len(p)-1):
        u,w=p[i-1]-p[i],p[i+1]-p[i]; lu,lw=np.linalg.norm(u),np.linalg.norm(w); e=min(b,lu*.45,lw*.45); A,B_=p[i]+u/lu*e,p[i]+w/lw*e
        for t in np.linspace(0,1,k+1): o.append((1-t)**2*A+2*t*(1-t)*p[i]+t*t*B_)
    return o+[p[-1]]
# 奥から手前へ（y は手前がマイナス）
lathe('tube',rnd([(.0505,.045),(.0505,.006),(.082,.006),(.082,.0052)]),'black')            # 奥の筒
con=[(.0505,-.0045)]; 
for i in range(7): r=.0505+i*.0021; y=-.0045-i*.0034; con+=[(r,y-.0030),(r+.0021,y-.0034)]
lathe('cone',rnd([(.082,-.0040),(.0505,-.0040)]+con[1:]+[(.0665,-.0300)],.0004,2),'black')   # 段のついた黒い内がわ
lathe('bez',rnd([(.0655,-.0262),(.0655,-.0322),(.0672,-.0336),(.0705,-.0336),(.0712,-.0326),(.0712,-.0300)],.0006),'br1')
NUM=empty('num','le'); NUM.parent=LE
lathe('face',rnd([(.0716,-.0285),(.0716,-.0312),(.0870,-.0312),(.0878,-.0304),(.0878,-.027)],.0005),'br2',par=NUM)
def knr(n,r0,r1,y0,y1,k,mat,par):   # すべり止めの刻み
    seg=k*6; a=np.linspace(0,2*np.pi,seg,endpoint=False); d=.5+.5*np.cos(np.arange(seg)%6/6*2*np.pi); pr=rnd([(r0,y1),(r1,y1),(r1,y0)],.0009,4); v=[]
    for r,y in pr: g=np.clip((r-r0)/(r1-r0),0,1)**3; R_=r-.0011*d*g; v.append(np.stack([R_*np.cos(a),np.full(seg,y),R_*np.sin(a)],-1))
    v=np.array(v); I=np.arange(len(pr)*seg).reshape(len(pr),seg); J=np.roll(I,-1,1); return meshW(n,v.reshape(-1,3),np.stack([I[1:],I[:-1],J[:-1],J[1:]],-1).reshape(-1,4),mat,'le',par,np.zeros((v.size//3,3)))
knr('knurl',.0885,.0975,-.006,-.0285,120,'br1',NUM)
lathe('fl',rnd([(.0955,-.0105),(.0990,-.0105),(.1000,-.0085),(.1215,-.0085),(.1230,-.0070),(.1230,-.0005)],.0010),'br1')
for i in range(6):
    a=math.radians(30+60*i); x,z=.1118*math.cos(a),.1118*math.sin(a); sc=lathe('sc',rnd([(.0002,-.0024),(.0032,-.0021),(.0046,-.0008),(.0046,0)],.0005),'br2',48); sc.matrix_local=MI(x,-.0085,z); w=R0.uniform(0,3)
    o=slab('sl',[(-.0043,-.00045),(.0043,-.00045),(.0043,.00045),(-.0043,.00045)],0,.0025,'inkf',LE,'le',bev=0); o.matrix_local=MI(x,-.0085,z)@rot('X',90)@Matrix.Rotation(w,4,'Z')
def text(s,r,ang,size,mat,par,y=-.0313,ext=.00012):
    cu=bpy.data.curves.new('t','FONT'); cu.body=s; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.extrude=ext; cu.font=FT; cu.materials.append(M[mat]); o=bpy.data.objects.new('t',cu); link(o,'le',par); o.matrix_local=Matrix.Rotation(-ang,4,'Y')@MI(0,y,r)@rot('X',90); return o
FT=bpy.data.fonts.load(FONT) if (FONT:='/root/kage/num.ttf') and os.path.exists(FONT) else bpy.data.fonts.load('<builtin>')
for i,s in enumerate(('4','5.6','8','11','16','22','32','45')):
    a=math.radians(-i*26); text(s,.0796,a,.0094,'inkf',NUM)
    for k in range(4):
        b=a-math.radians(26/4*k+0); h=.0030 if k==0 else .0016; o=slab('tk',[(-.00018,0),(.00018,0),(.00018,h),(-.00018,h)],0,.00012,'inkf',NUM,'le',bev=0); o.matrix_local=Matrix.Rotation(-b,4,'Y')@MI(0,-.0312,.0868-h)@rot('X',90)
# しるし（動かない赤い点）
dt=lathe('dot',[(.0001,-.0006),(.0014,-.0006),(.0019,0)],'red',32); dt.matrix_local=MI(0,-.0105,.1035); M['dotr']=flat('dotr',(.55,.03,.015),.35); dt.data.materials[0]=M['dotr']
# ガラス（ふくらんだ面）
def cap(n,R,r,y0,s=1):
    t=np.linspace(0,math.asin(r/R),28); return lathe(n,[(R*math.sin(q)+1e-5,y0-s*(R*math.cos(q)-math.sqrt(R*R-r*r))) for q in t],'glass',120)
GLS=[cap('g1',.115,.0650,-.0265)]
for g in GLS: g.visible_shadow=False
# 羽根
NB=14; RI=.052; BW=.030; RPV=RI+BW/2; SP=math.radians(172); BL=[]
for i in range(NB):
    e=empty(f'bl{i}','le'); e.parent=LE; a0=2*math.pi*i/NB; nt_,nr=90,10; u=np.linspace(0,1,nt_); v=np.linspace(0,1,nr); U,V_=np.meshgrid(u,v,indexing='ij'); th=U*SP
    ed=np.minimum(U,1-U)*SP*RPV; rr=BW/2; f=np.where(ed<rr,np.sqrt(np.clip(1-(1-ed/rr)**2,0,1)),1); r=RPV+(V_-.5)*BW*np.maximum(f,.02)
    y=.0016-.0052*U+.0008*((V_-.5)*2)**2*0+.00045*(V_-.5); X=r*np.cos(a0+th); Z=r*np.sin(a0+th); I=np.arange(nt_*nr).reshape(nt_,nr); q=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4)
    o=meshW(f'b{i}',np.stack([X,y,Z],-1).reshape(-1,3),q,'blade','le',e,None,np.stack([U*.15+i*.37,V_*BW+i*.013],-1).reshape(-1,2)); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.00022; md.offset=0; BL.append((e,a0))
def iris(h):        # h＝ひらいた穴の半径
    ph=2*math.asin(max(RI-h,-.004)/(2*RPV))
    for e,a in BL: P_=MI(RPV*math.cos(a),0,RPV*math.sin(a)); e.matrix_basis=P_@Matrix.Rotation(-ph,4,'Y')@P_.inverted()
# 木の板（丸い穴をあける）
def board():
    k=96; n=96; a=np.linspace(0,2*np.pi,n,endpoint=False); v=[];hw,hh=.30,.42
    for s in np.linspace(0,1,14)**1.0:
        t=np.maximum(np.abs(np.cos(a))/hw,np.abs(np.sin(a))/hh); R_=.0985*(1-s)+s/t; v.append(np.stack([R_*np.cos(a),np.zeros(n),R_*np.sin(a)],-1))
    v=np.array(v); I=np.arange(14*n).reshape(14,n); J=np.roll(I,-1,1); q=np.stack([I[:-1],I[1:],J[1:],J[:-1]],-1).reshape(-1,4); v=v.reshape(-1,3); W=np.stack([v[:,0]/.046+.2,v[:,2]/.046+3.,v[:,1]/.046-1.5],-1); return meshW('board',v,q,'cherry2','le',LE,W)
board(); bb=board(); bb.matrix_local=MI(0,.012,0)
# ---------- 灯り。照らす相手と、影を落とす相手を決めておく
def grp(n,objs):
    c=bpy.data.collections.new(n)
    for o in objs: c.objects.link(o)
    return c
kid=list(KID.children); lens=[o for o in COL['le'].objects if o.type!='EMPTY']
def gobo():        # 窓の形。上が丸い窓と、細い桟。太陽のほうへ 5m 離した板
    bm=bmesh.new(); 
    def sh(x,z,w,h): return None
    pts=[]; W_,H0,H1=GW,-.35,GH
    hole=[(-W_,H0),(W_,H0),(W_,H1)]+[(W_*math.cos(t),H1+GR*math.sin(t)) for t in np.linspace(0,math.pi,40)[1:-1]]+[(-W_,H1)]
    k=len(hole); cx,cz=0,.6; out=[]
    for x,z in hole: d=V((x-cx,z-cz)); d=d/max(abs(d.x),abs(d.y)); out.append((cx+d.x*6,cz+d.y*6))
    v=[(x,z,0) for x,z in hole]+[(x,z,0) for x,z in out]; f=[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)]
    b=len(v); 
    for x0,x1,z0,z1 in GBARS: v+=[(x0,z0,.001),(x1,z0,.001),(x1,z1,.001),(x0,z1,.001)]; f.append((b,b+1,b+2,b+3)); b+=4
    o=meshW('gobo',v,f,'dark','gb',None,None,None,False)
    for a in('camera','diffuse','glossy','transmission'): setattr(o,'visible_'+a,False)
    return o
GW=.62; GH=1.13; GR=.34; GBARS=[(-.7,.7,1.13,1.15),(-.009,.009,1.13,1.6),(-.33,-.314,1.13,1.6),(.314,.33,1.13,1.6)]
GB=gobo()
def light(name,kind,loc,e,c,size=.1,rotq=None,rec=None,blk=None):
    l=bpy.data.lights.new(name,kind); l.energy=e; l.color=c
    if kind=='AREA': l.shape='RECTANGLE'; l.size,l.size_y=size
    elif kind=='SUN': l.angle=size
    o=bpy.data.objects.new(name,l); o.location=loc; o.visible_camera=False
    if rotq is not None: o.rotation_euler=rotq
    coll('li').objects.link(o); P[name]=o
    o.light_linking.receiver_collection=rec; o.light_linking.blocker_collection=blk; return o
qz=lambda *d:V(d).to_track_quat('Z','Y').to_euler()
cK=grp('k_',kid); cP=grp('p_',[PAP]+FLR); cKP=grp('kp_',kid+[PAP]+FLR); cS=grp('s_',[SDW,GB]); cL=grp('l_',lens); cB=grp('kb_',[o for o in lens if not o.name.startswith('g1')])
SUNC=(1,.66,.34); SUNE=11.
light('sunP','SUN',(0,0,5),SUNE,SUNC,math.radians(.55),None,cP,cS); light('sunK','SUN',(0,0,5),SUNE,SUNC,math.radians(.55),None,cK,cK)
light('sky','AREA',(-2.9,-1.6,2.3),62,(.50,.52,1.),(3.,3.),qz(-1,-.35,.45),cKP,cKP); light('fill','AREA',(1.2,-4.6,3.2),34,(.66,.54,1.),(4,2.5),qz(.25,-1,.5),cKP,cKP)
AZ,EL=32.,12.
def sun(az,el,tgt):
    d=V((-math.sin(math.radians(az))*math.cos(math.radians(el)),-math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))); q=d.to_track_quat('Z','Y').to_matrix().to_4x4()
    for n in('sunP','sunK'): P[n].matrix_basis=q
    GB.matrix_basis=MI(*(V(tgt)+d*5))@q
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
# レンズの灯り：左の大きな窓、右うしろの細い光、上の弱い光
LL=[('wn',(-.62,-.50,.30),9.5,(1,.86,.68),(.34,.62)),('rm',(.55,-.22,.20),4.2,(.58,.70,1),(.12,.60)),('tp',(.05,-.75,.75),3.6,(.86,.86,1),(.9,.22)),('lw',(.25,-.62,-.50),1.5,(1,.72,.45),(.5,.18))]
for n,p,e,c,s in LL: light(n,'AREA',p,e,c,s,qz(*p),cL,cB); P[n].parent=LE
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera=cam; cd=cam.data; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=47; cd.clip_start=.004; cd.dof.use_dof=True
def render(path,spp=8,pct=100,thr=.04,size=(1080,1920),bounce=3):
    r=S.render; r.resolution_x,r.resolution_y=size; r.resolution_percentage=pct; r.film_transparent=False; r.use_persistent_data=True
    C.samples=spp; C.use_adaptive_sampling=thr>0; C.adaptive_threshold=thr; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.denoising_input_passes='RGB_ALBEDO_NORMAL'; C.denoising_prefilter='FAST'
    C.max_bounces=bounce+1; C.diffuse_bounces=bounce; C.glossy_bounces=2; C.transmission_bounces=2; C.transparent_max_bounces=6; C.sample_clamp_indirect=4; C.caustics_reflective=False; C.caustics_refractive=False; C.use_light_tree=False
    r.filepath=path; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='ZIP'; bpy.ops.render.render(write_still=True)
