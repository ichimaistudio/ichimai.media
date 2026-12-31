# 木の写真機を、うしろから。すりガラスに、逆さの像がうつる。 anim.py のあとに読む
GY=CK[0][1][1]-.32; GZ=CK[0][1][2]; HW,HH=.1016,.127; c_='vc'
def brd(n,x0,x1,z0,z1,y0,y1,mat='cherry',lg='x',bev=.0022,seg=3,sc=.045):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0))
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.6,affect='EDGES'); me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); co=np.array([v.co for v in me.vertices])
    o=(R0.uniform(-2,2),R0.uniform(-9,9),R0.uniform(-2.2,0)); q=dict(x=(2,0,1),z=(0,2,1),y=(0,1,2))[lg]; W=np.stack([co[:,q[0]]/sc+o[0],co[:,q[1]]/sc+o[1],co[:,q[2]]/sc+o[2]],-1); a=me.attributes.new('W','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',W.astype(np.float32).ravel())
    me.materials.append(M[mat]); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); ob=link(bpy.data.objects.new(n,me),c_); ob.modifiers.new('n','WEIGHTED_NORMAL').keep_sharp=False; ob.location=(0,GY,GZ); return ob
def ring(n,x0,x1,z0,z1,w,y0,y1,**k):   # 額：たて木が通り、よこ木がはさまる
    brd(n+'l',x0-w,x0,z0-w,z1+w,y0,y1,lg='z',**k); brd(n+'r',x1,x1+w,z0-w,z1+w,y0,y1,lg='z',**k); brd(n+'t',x0+.0002,x1-.0002,z1,z1+w,y0,y1,lg='x',**k); brd(n+'b',x0+.0002,x1-.0002,z0-w,z0,y0,y1,lg='x',**k)
def cyl(n,p,r,h,ax='y',mat='brass',bev=.0008,seg=40,knurl=0):
    a=np.linspace(0,2*np.pi,seg if not knurl else knurl*4,endpoint=False); rr=np.full(len(a),r)
    if knurl: rr=r*(1-.035*(np.arange(len(a))%4<2))
    o=slab(n,[(q*math.cos(t),q*math.sin(t)) for q,t in zip(rr,a)],0,h,mat,None,c_,bev=0 if knurl else bev,seg=2); o.matrix_local=MI(p[0],GY+p[1],GZ+p[2])@(rot('X',90) if ax=='y' else rot('Y',90) if ax=='x' else Matrix.Identity(4)); return o
def screw(x,y,z,r=.0036):
    cyl('sc',(x,y,z),r,.0012,bev=.0005,seg=28); a=R0.uniform(0,3); o=slab('sl',[(-r*.9,-r*.11),(r*.9,-r*.11),(r*.9,r*.11),(-r*.9,r*.11)],0,.00135,'dark',None,c_,bev=0); o.matrix_local=MI(x,GY+y,GZ+z)@rot('X',90)@Matrix.Rotation(a,4,'Z')
yb0=-.010     # ガラスは y=0、枠の表は少し手前
ring('g',-HW,HW,-HH,HH,.021,yb0,.012)
ring('o',-HW-.0225,HW+.0225,-HH-.0225,HH+.0225,.027,-.002,.044)
ring('m',-HW-.012,HW+.012,-HH-.012,HH+.012,.052,.046,.092,mat='cherry')
for sx in(-1,1):
    for sz in(-1,1):   # すみの真ちゅう板
        cx,cz=sx*(HW+.0225+.027),sz*(HH+.0225+.027); w=.022; L=.062; s=[(0,0),(L,0),(L,w*.8),(L-.006,w),(w+.006,w),(w,w+.006),(w,L-.006),(w*.8,L),(0,L)]; s=[(cx-sx*(a+.0016),cz-sz*(b+.0016)) for a,b in s]
        if sx*sz<0: s=s[::-1]
        o=slab('pl',s,0,.0011,'brass',None,c_,bev=.0003,seg=2); o.matrix_local=MI(0,GY-.0021,GZ)@rot('X',90)
        for a,b in((.011,.011),(.050,.011),(.011,.050)): screw(cx-sx*(a+.0016),-.0032,cz-sz*(b+.0016),.0031)
    # ガラス枠をおさえる、板ばね
    pts=[(sx*(HW+.0355),-.0045,-.074),(sx*(HW+.024),-.0155,-.050),(sx*(HW+.0125),-.0125,-.022),(sx*(HW+.0125),-.0125,.022),(sx*(HW+.024),-.0155,.050),(sx*(HW+.0355),-.0045,.074)]
    b=bar('spr',pts,.0052,.0006,mat='brass',c=c_,up=(0,1,0),n=60,sq=8,seg=24,cap=.4); b.matrix_local=MI(0,GY,GZ); cyl('kn',(sx*(HW+.0125),-.0125,0),.0062,.0045,bev=.0012); screw(sx*(HW+.0125),-.0172,0,.0040)
    # ピントを合わせる、つまみ
    cyl('ax',(sx*.112-(0 if sx>0 else .03),.062,-HH-.108),.005,.03,'x','brass'); cyl('kb',(sx*.146-.007,.062,-HH-.108),.0205,.014,'x','brass',knurl=44); cyl('kb2',(sx*.146-.0085,.062,-HH-.108),.015,.017,'x','brassd')
# 上の持ち手
h=bar('hd',[(-.072,.066,HH+.066),(-.060,.066,HH+.088),(-.030,.066,HH+.099),(.030,.066,HH+.099),(.060,.066,HH+.088),(.072,.066,HH+.066)],.0105,.0032,mat='leather',c=c_,up=(0,0,1),n=60,sq=5); h.matrix_local=MI(0,GY,GZ)
for sx in(-1,1): cyl('hm',(sx*.074,.056,HH+.0665),.0075,.004,'z','brass')
cyl('lv',(.112,.066,HH+.064),.0095,.006,'z','brass'); cyl('lv2',(.112,.066,HH+.0702),.0070,.0006,'z','dark')
# 台・三脚
brd('bed',-.098,.098,-HH-.122,-HH-.095,-.018,.34,lg='y',bev=.003); 
for sx in(-1,1): brd('trk',sx*.070-.006,sx*.070+.006,-HH-.095,-HH-.091,-.014,.336,mat='brassd',lg='y',bev=.0006)
brd('bk',-.150,.150,-HH-.093,-HH-.066,.030,.092,lg='x',bev=.003); cyl('hd2',(0,.16,-HH-.150),.072,.028,'z','brassd')
for x,y in((-.42,.02),(.42,.02),(0,.72)): l=bar('leg',[(x*.12,.16+(y-.16)*.12,-HH-.150),(x,y,-GZ)],.020,.013,mat='cherry',c=c_,n=20,sq=5); l.matrix_local=MI(0,GY,GZ)
# すりガラス
gm=bpy.data.materials.new('gg'); gm.use_nodes=True; nt=gm.node_tree; N=nt.nodes; L=nt.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); em=N.new('ShaderNodeEmission'); GT=N.new('ShaderNodeTexImage'); GT.extension='EXTEND'; GT.interpolation='Cubic'; uv=N.new('ShaderNodeUVMap'); L.new(uv.outputs[0],GT.inputs[0])
sp=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],sp.inputs[0])
def ma(op,x,y=None,z=None,cl_=False):
    q=N.new('ShaderNodeMath'); q.operation=op; q.use_clamp=cl_
    for i,v in enumerate((x,y,z)):
        if v is None: continue
        if isinstance(v,(int,float)): q.inputs[i].default_value=v
        else: L.new(v,q.inputs[i])
    return q.outputs[0]
def ln(c,n,w): f=ma('ABSOLUTE',ma('SUBTRACT',ma('FRACT',ma('MULTIPLY_ADD',c,n,.5)),.5)); return ma('SUBTRACT',1,ma('DIVIDE',f,w*n),cl_=True)
g=ma('MAXIMUM',ln(sp.outputs[0],8,.0016),ln(sp.outputs[1],10,.00128)); GV=N.new('ShaderNodeValue'); GV.outputs[0].default_value=1.
r2=ma('ADD',ma('POWER',ma('ABSOLUTE',ma('MULTIPLY_ADD',sp.outputs[0],1.6,-.8)),2),ma('POWER',ma('ABSOLUTE',ma('MULTIPLY_ADD',sp.outputs[1],2,-1.)),2))
k=ma('MULTIPLY',ma('SUBTRACT',1,ma('MULTIPLY',ma('MULTIPLY',g,GV.outputs[0]),.42)),ma('SUBTRACT',1,ma('MULTIPLY',ma('MULTIPLY',r2,GV.outputs[0]),.40)))
no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=900; L.new(uv.outputs[0],no.inputs['Vector']); k=ma('MULTIPLY',k,ma('ADD',1,ma('MULTIPLY',ma('SUBTRACT',no.outputs[0],.5),ma('MULTIPLY',GV.outputs[0],.22))))
L.new(GT.outputs[0],em.inputs[0]); k=ma('MULTIPLY',k,ma('MULTIPLY_ADD',GV.outputs[0],.28,1.)); L.new(k,em.inputs[1]); gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.32; mx=N.new('ShaderNodeMixShader'); GF=ma('MULTIPLY',GV.outputs[0],.035); L.new(GF,mx.inputs[0]); L.new(em.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); M['gg']=gm
gp=meshW('glass',[(-HW,GY,GZ-HH),(HW,GY,GZ-HH),(HW,GY,GZ+HH),(-HW,GY,GZ+HH)],[(0,1,2,3)],'gg',c_,None,None,[(0,0),(1,0),(1,1),(0,1)],False)
blk=meshW('blk',[(-HW,GY+.004,GZ-HH),(HW,GY+.004,GZ-HH),(HW,GY+.004,GZ+HH),(-HW,GY+.004,GZ+HH)],[(0,1,2,3)],'dark',c_)
# 写真機のうしろは暗く。左の窓からの光だけ
FILL=12; S.world.node_tree.nodes['Background'].inputs[1].default_value*=.35
rim=light('rim','AREA',(-.95,GY-.35,GZ+.42),11,(1,.90,.76),(.16,.7),c_,rotq=V((-.95,-.42,.40)).to_track_quat('Z','Y').to_euler()); rim2=light('rim2','AREA',(.8,GY-.10,GZ+.55),4.5,(.75,.85,1),(.1,.5),c_,rotq=V((.8,-.12,.55)).to_track_quat('Z','Y').to_euler())
for q in(rim,rim2): q.visible_camera=False
DF=.97*HH/(18/47.); GEND=2.06
def gcam(t):
    u=cl(t/GEND); w=.10*u+.90*(u**3*(u*(6*u-15)+10))**1.0; d=.70+(DF-.70)*w; o=(1-w); cx,cz=.085*o,.035*o; c=V((cx,GY-d,GZ+cz)); q=(V((0.004*o,GY,GZ-.010*o))-c).to_track_quat('-Z','Y').to_matrix().to_4x4()
    cam.matrix_basis=MI(c)@q; cd.lens=47; cd.dof.focus_distance=(V((0,GY,GZ))-c).length; cd.dof.aperture_fstop=1.7
    GV.outputs[0].default_value=1-ez(t,1.45,1.95)
