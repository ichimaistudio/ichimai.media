# 一日で影がまわる木の家。上から見た砂の庭。家の中身は reel_kihako（base.py）を使い、外まわりを四方とも格子に作り替える。x=東 y=北 z=高さ
exec(open('/root/hidokei/base.py').read())
def kill(*pre):
    for n in list(P):
        if any(n.startswith(q) for q in pre): o=P.pop(n); bpy.data.objects.remove(o,do_unlink=True)
kill('wedge','rf','und','gable','head','mid','pu','pd','lv','dr','su','sw','sd','dk','po','ground','sf','sr','branch','base','inws')
for o in list(COL['props'].objects)+list(COL['gobo'].objects): bpy.data.objects.remove(o,do_unlink=True)
for n in list(LI): bpy.data.objects.remove(LI.pop(n),do_unlink=True)
# ---------- 木（向きを部品に合わせ、部品ごとに丸太の別の所から切り出す）
RZ={'y':((0,0,0),(0,1,0)),'x':((0,0,math.pi/2),(0,1,0)),'z':((math.pi/2,0,0),(0,1,0))}
AY=.33
def hin(name,axis,sc=3.,tone=0,bump=.35,tint=(1,1,1),spread=1.,var=.16):
    m,nt,b=newmat(name);N=nt.nodes;L=nt.links
    s=N.new('ShaderNodeScript');s.mode='EXTERNAL';s.filepath=D+'hinoki.osl';s.update();s.inputs['tone'].default_value=tone
    tc=N.new('ShaderNodeTexCoord');oi=N.new('ShaderNodeObjectInfo');wn=N.new('ShaderNodeTexWhiteNoise');wn.noise_dimensions='1D';L.new(oi.outputs['Random'],wn.inputs['W'])
    sb=N.new('ShaderNodeVectorMath');sb.operation='MULTIPLY_ADD';sb.inputs[1].default_value=(.55*spread,2.5,.40*spread);sb.inputs[2].default_value=(-.25*spread,0,.05);L.new(wn.outputs['Color'],sb.inputs[0])
    mp=N.new('ShaderNodeMapping');mp.inputs[2].default_value=RZ[axis][0];mp.inputs[3].default_value=tuple(sc*(AY if axis==q else 1) for q in 'xyz');L.new(tc.outputs['Object'],mp.inputs[0])
    ad=N.new('ShaderNodeVectorMath');ad.operation='ADD';L.new(mp.outputs[0],ad.inputs[0]);L.new(sb.outputs[0],ad.inputs[1]);L.new(ad.outputs[0],s.inputs['P0'])
    s.inputs['AX'].default_value={'y':(0,1,0),'x':(1,0,0),'z':(0,0,1)}[axis]
    hv=N.new('ShaderNodeMath');hv.operation='MULTIPLY_ADD';hv.inputs[1].default_value=var;hv.inputs[2].default_value=1-var*.5;L.new(wn.outputs['Value'],hv.inputs[0])
    mu=N.new('ShaderNodeVectorMath');mu.operation='MULTIPLY';L.new(s.outputs['Col'],mu.inputs[0]);mu.inputs[1].default_value=tint
    m2=N.new('ShaderNodeVectorMath');m2.operation='SCALE';L.new(mu.outputs[0],m2.inputs[0]);L.new(hv.outputs[0],m2.inputs['Scale']);L.new(m2.outputs[0],b.inputs['Base Color']);L.new(s.outputs['Rough'],b.inputs['Roughness'])
    bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=bump;bp.inputs['Distance'].default_value=.004;L.new(s.outputs['H'],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Specular IOR Level'].default_value=.3
    return m
M['hy']=hin('hy','y');M['hx']=hin('hx','x');M['hz']=hin('hz','z');M['rf']=hin('rf','y',sc=3.6,tone=-.20,bump=.5,tint=(1.,.94,.86),var=.40);M['dkx']=hin('dkx','x',tone=-.06,var=.26);M['dky']=hin('dky','y',tone=-.06,var=.26)
def slab(n,x0,x1,y0,y1,z0,z1,m,c='fin',bev=.005): return box(n,x0,x1,y0,y1,z0,z1,m,col=c,bev=bev)
LAT=[]
def L_(o): LAT.append(o);return o
# 土台・柱・横の木
slab('bs',-W+.03,W-.03,YF+.03,YB-.03,0,Z0,'dark')
for sx in(-1,1):
    for y0 in(YF,YB-PO): L_(slab(f'pp{sx}{y0}',*sorted((sx*W,sx*(W-PO))),y0,y0+PO,Z0,HE-.02,'hz'))
for k,(a,b) in enumerate(((Z0,Z0+.06),(Z1,Z2),(Z3,Z3+.11))):
    for y0 in(YF,YB-.07):
        L_(slab(f'hb{k}{y0}',-W+PO,W-PO,y0+.005,y0+.07,a,b,'hx'))
    for sx in(-1,1): L_(slab(f'hs{k}{sx}',*sorted((sx*(W-.005),sx*(W-.07))),YF+PO,YB-PO,a,b,'hy'))
for sx in(-1,1): slab(f'hp{sx}',*sorted((sx*W,sx*(W-.07))),YF+PO,YB-PO,Z3+.11,HE-.03,'hy')
# 格子（四方とも）
BW=.036;BD=.034
def bars(n,a,b,k,f):
    s=(b-a)/k
    for i in range(k): f(f'{n}{i:02d}',a+s*(i+.5))
for lv,(a,b) in(('u',(Z2,Z3)),('l',(Z0+.06,Z1))):
    nx=14;ny=17
    for y0,q in((YF+.008,'f'),(YB-.008-BD,'b')):
        if lv=='l' and q=='f': continue
        bars(f'g{lv}{q}',-W+PO,W-PO,nx,lambda n,x:L_(slab(n,x-BW/2,x+BW/2,y0,y0+BD,a,b,'hz',bev=.003)))
    for sx in(-1,1):
        x0=sx*(W-.008-BD/2);bars(f'g{lv}{sx}',YF+PO,YB-PO,ny,lambda n,y:L_(slab(n,x0-BD/2,x0+BD/2,y-BW/2,y+BW/2,a,b,'hz',bev=.003)))
# 正面の1階：広く開けて、格子戸を右に寄せる
for j,(x0,y0) in enumerate(((.36,YF+.01),(.30,YF+.045))):
    x1=x0+.475;y1=y0+.028
    for a,b in((x0,x0+.035),(x1-.035,x1)): L_(slab(f'dv{j}{a:.3f}',a,b,y0,y1,Z0+.062,Z1-.004,'hz',bev=.003))
    for a,b in((Z0+.062,Z0+.13),(Z1-.05,Z1-.004)): L_(slab(f'dh{j}{a:.3f}',x0+.035,x1-.035,y0,y1,a,b,'hx',bev=.003))
    for i in range(8): x=x0+.035+(.405)*(i+.5)/8; L_(slab(f'db{j}{i}',x-.010,x+.010,y0+.004,y1-.004,Z0+.13,Z1-.05,'hz',bev=.002))
# 格子の内側の和紙（1階の横とうしろ）
def paper():
    m=bpy.data.materials.new('paper');m.use_nodes=True;nt=m.node_tree;N=nt.nodes;N.clear();o=N.new('ShaderNodeOutputMaterial');d=N.new('ShaderNodeBsdfDiffuse');t=N.new('ShaderNodeBsdfTranslucent');x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.55
    d.inputs[0].default_value=(.80,.77,.70,1);t.inputs[0].default_value=(.86,.79,.66,1);nt.links.new(d.outputs[0],x.inputs[1]);nt.links.new(t.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],o.inputs[0]);return m
M['paper']=paper()
for sx in(-1,1): slab(f'pa{sx}',*sorted((sx*(W-.072),sx*(W-.075))),YF+PO,YB-PO,Z0+.06,Z1,'paper','in',0)
slab('pab',-W+PO,W-PO,YB-.078,YB-.075,Z0+.06,Z1,'paper','in',0)
# 妻の三角
for k,(y0,y1) in enumerate(((YF+.005,YF+.06),(YB-.06,YB-.005))):
    zz=Z3+.11;n=14
    for i in range(n):
        a=-W+2*W*i/n;b=a+2*W/n-.002;prism(f'gb{k}{i:02d}',[(a,zz),(b,zz)]+([(b,rz(b)-.05),(a,rz(a)-.05)] if a*b>-1e-6 else [(b,rz(b)-.05),(0,H-.05),(a,rz(a)-.05)]),y0,y1,'hz',bev=.003)
# 屋根：軒の深い、板を重ねた屋根
EX=1.30;EY=.34;NR=9;rrf=random.Random(5)
for s in(1,-1):
    d=V((s,0,-SL)).normalized();n_=V((s*SL,0,1)).normalized();L0=EX*NL
    def q(u,h): p=V((0,0,H))+d*u+n_*h;return(p.x,p.z)
    prism(f'rb{s}',[q(0.02,-.055),q(L0-.03,-.055),q(L0-.03,-.012),q(0.0,-.012)],YF-EY+.03,YB+EY-.03,'hy',bev=.004)
    for i in range(NR):
        u0=L0*i/NR-.03*(i>0);u1=L0*(i+1)/NR;
        ys=[YF-EY]+sorted(rrf.uniform(YF-.1,YB+.1)+(-.35 if (i+s)%2 else .35) for _ in range(1))+[YB+EY]
        for k,(ya,yb) in enumerate(zip(ys[:-1],ys[1:])): prism(f'ro{s}{i}{k}',[q(u0,-.010),q(u1,.020),q(u1,.050),q(u0,.012)],ya,yb,'rf',bev=.006)
    for j in range(9):
        y=YF-EY+.10+(YB-YF+2*EY-.2)*j/8;prism(f'rt{s}{j}',[q(.9*NL,-.056),q(L0-.07,-.056),q(L0-.07,-.10),q(.9*NL,-.11)],y-.02,y+.02,'hy',bev=.003)
prism('ridge',[(-.075,H+.005),(0,H+.056),(.075,H+.005),(.062,H-.02),(0,H+.02),(-.062,H-.02)],YF-EY-.02,YB+EY+.02,'rf',bev=.005)
# 縁側（ぐるりと）
DZ=Z0-.012
for i in range(6): y=-1.80+.116*i;slab(f'df{i}',-1.34,1.34,y,y+.112,DZ-.035,DZ,'dkx',bev=.005)
for i in range(2): y=YB+.012+.116*i;slab(f'de{i}',-1.34,1.34,y,y+.112,DZ-.035,DZ,'dkx',bev=.005)
for sx in(-1,1):
    for i in range(4): a=W+.006+.1045*i;slab(f'ds{sx}{i}',*sorted((sx*a,sx*(a+.101))),YF+.0,YB+.008,DZ-.035,DZ,'dky',bev=.005)
for x in(-1.28,-.45,.45,1.28):
    for y in(-1.72,1.26): slab(f'dl{x}{y}',x-.03,x+.03,y-.03,y+.03,0,DZ-.035,'dark',bev=0)
# 沓脱石
def stone2(n,x,y,rx,ry,h,seed,rot=0.,mat='stone'):
    from mathutils import noise
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1)
    for v in bm.verts:
        p=v.co.copy();k=1+.16*noise.noise(p*1.1+V((seed*3.1,0,0)))+.045*noise.noise(p*3+V((0,seed,0)))+.012*noise.noise(p*9);z=p.z;zz=math.copysign(abs(z)**.62,z);v.co=V((p.x*rx*k,p.y*ry*k,zz*h*(1+.10*noise.noise(p*2+V((seed,5,0))))))
    bmesh.ops.transform(bm,matrix=Matrix.Translation((x,y,h*.45))@Matrix.Rotation(rot,4,'Z'),verts=bm.verts);o=obj(n,bm,mat,col='props',bev=0);[setattr(p,'use_smooth',True) for p in o.data.polygons];return o
bpy.data.materials.remove(M['stone']);M['stone']=plaster('stone','st',.55,(2.3,2.3,2.35),.55,.006,.62)
# 時計の文字のような 12 の石
R0=2.5;rr=random.Random(21)
for i in range(12):
    a=i*math.pi/6;big=i%3==0;r=(.205 if big else .125)*rr.uniform(.92,1.08);stone2(f'hr{i}',R0*math.cos(a),R0*math.sin(a),r*1.12,r*.86,(.085 if big else .055),i+2,a+rr.uniform(-.5,.5))
# 砂
ISL=(2.95,3.16,.88)
def sandm():
    m,nt,b=newmat('sand');N=nt.nodes;L=nt.links;s=N.new('ShaderNodeScript');s.mode='EXTERNAL';s.filepath=D+'sand.osl';s.update();g=N.new('ShaderNodeNewGeometry');L.new(g.outputs['Position'],s.inputs['P0']);s.inputs['R0'].default_value=R0;s.inputs['ISL'].default_value=ISL
    b1=N.new('ShaderNodeBump');b1.inputs['Strength'].default_value=1;b1.inputs['Distance'].default_value=.022;L.new(s.outputs['H'],b1.inputs['Height']);b2=N.new('ShaderNodeBump');b2.inputs['Strength'].default_value=1;b2.inputs['Distance'].default_value=.008;L.new(s.outputs['Hf'],b2.inputs['Height']);L.new(b1.outputs[0],b2.inputs['Normal']);L.new(b2.outputs[0],b.inputs['Normal'])
    L.new(s.outputs['Col'],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.93;b.inputs['Specular IOR Level'].default_value=.15;return m
M['sand']=sandm();bm=bmesh.new();bm.faces.new([bm.verts.new(v) for v in((-40,-40,0),(40,-40,0),(40,60,0),(-40,60,0))]);obj('sand',bm,'sand',col='set',bev=0)
# 苔の島と木
def moss():
    m,nt,b=newmat('moss');N=nt.nodes;L=nt.links;g=N.new('ShaderNodeNewGeometry');n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=7;n.inputs['Detail'].default_value=6;L.new(g.outputs['Position'],n.inputs['Vector']);r=N.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.3;r.color_ramp.elements[0].color=(.022,.040,.010,1);r.color_ramp.elements[1].position=.72;r.color_ramp.elements[1].color=(.080,.105,.026,1);L.new(n.outputs[0],r.inputs[0]);L.new(r.outputs[0],b.inputs['Base Color'])
    f=N.new('ShaderNodeTexNoise');f.inputs['Scale'].default_value=85;f.inputs['Detail'].default_value=4;L.new(g.outputs['Position'],f.inputs['Vector']);bp=N.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.02;L.new(f.outputs[0],bp.inputs['Height']);L.new(bp.outputs[0],b.inputs['Normal']);b.inputs['Roughness'].default_value=.95;b.inputs['Specular IOR Level'].default_value=.1;return m
M['moss']=moss()
def mound(n,cx,cy,R):
    from mathutils import noise
    bm=bmesh.new();K=96;J=40;rs=[]
    for j in range(J+1):
        u=j/J;row=[]
        for k in range(K):
            a=2*math.pi*k/K;e=1+.13*noise.noise(V((math.cos(a)*1.3,math.sin(a)*1.3,2.)))+.03*noise.noise(V((math.cos(a)*6,math.sin(a)*6,4.)));x=cx+R*e*u*math.cos(a);y=cy+R*e*u*math.sin(a);c=.5+.5*noise.noise(V((x*5.5,y*5.5,0)));z=(.16*(1-u**2.6)+.055*c*min(1,(1-u)*7)+.012*noise.noise(V((x*19,y*19,0)))*min(1,(1-u)*9))-.004;row.append(bm.verts.new((x,y,z)))
        rs.append(row)
    for a,b in zip(rs[:-1],rs[1:]):
        for k in range(K): bm.faces.new((a[k],b[k],b[(k+1)%K],a[(k+1)%K]))
    o=obj(n,bm,'moss',col='props',bev=0);[setattr(p,'use_smooth',True) for p in o.data.polygons];return o
mound('isl',*ISL)
TREES.clear();tree('ki',(ISL[0]-.05,ISL[1]-.05,.12),2.9,5,4);TREES[0](1.,0.)
stone2('is1',ISL[0]-.55,ISL[1]-.62,.24,.17,.15,31,.4);stone2('is2',ISL[0]-.20,ISL[1]-.80,.12,.10,.08,37,1.2)
# ---------- 光
light('sun','SUN',(0,0,5),5,(1,.9,.76),math.radians(1.3),'sun')
light('moon','SUN',(0,0,5),.1,(.45,.62,1.),math.radians(1.),'sun')
light('in_up','POINT',(.10,-.42,1.92),10,WARM,.03,'in');light('in_up2','POINT',(-.35,.45,1.95),8,WARM,.03,'in');light('in_up3','POINT',(.5,.55,1.95),6,WARM,.03,'in')
light('in_dn','POINT',(-.40,-.60,.90),8,WARM,.03,'in');light('in_dn2','POINT',(.46,.10,.95),9,WARM,.06,'in');light('in_dn3','POINT',(-.5,.35,.95),6,WARM,.06,'in')
light('isl','SPOT',(ISL[0]-.62,ISL[1]-.45,.25),30,(1,.72,.42),.04,'in',rot=V((.5,.35,1)).to_track_quat('-Z','Y').to_euler(),spot_size=1.6,spot_blend=.9)
RC=bpy.data.collections.new('recv');BC=bpy.data.collections.new('blk')
for o in [P['sand']]+list(COL['props'].objects): RC.objects.link(o)
for o in LAT: BC.objects.link(o)
for o in COL['props'].objects:
    if not o.name.startswith('ki'): BC.objects.link(o)
def fan(n,loc,size):   # 砂だけを照らす灯り。届く長さ（RAD）をのばせる
    o=light(n,'POINT',loc,1.,WARM,size,'fan');d=o.data;d.use_nodes=True;nt=d.node_tree;e=[q for q in nt.nodes if q.type=='EMISSION'][0]
    lp=nt.nodes.new('ShaderNodeLightPath');fo=nt.nodes.new('ShaderNodeLightFalloff');fo.inputs[0].default_value=1.
    mr=nt.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';mr.inputs[1].default_value=3.;mr.inputs[2].default_value=4.;mr.inputs[3].default_value=1;mr.inputs[4].default_value=0;nt.links.new(lp.outputs['Ray Length'],mr.inputs[0])
    mu=nt.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';nt.links.new(fo.outputs['Constant'],mu.inputs[0]);nt.links.new(mr.outputs[0],mu.inputs[1]);nt.links.new(mu.outputs[0],e.inputs[1])
    o.light_linking.receiver_collection=RC;o.light_linking.blocker_collection=BC;d['mr']=mr.name;return o
fan('fan','' or (.0,-.05,1.86),.016);fan('fan2',(.0,-.05,1.02),.022)
def fanset(e,r,pos=(0,-.05),s=1.):
    for n,k,z in(('fan',1.,1.86),('fan2',.34,1.02)):
        o=LI[n];o.data.energy=e*k;o.location=(pos[0],pos[1],z);o.hide_render=e<=0;m=o.data.node_tree.nodes[o.data['mr']];m.inputs[1].default_value=max(r-s,.01);m.inputs[2].default_value=max(r,.02)
def inset_(k):
    for n,e in(('in_up',10),('in_up2',8),('in_up3',6),('in_dn',8),('in_dn2',9),('in_dn3',6),('isl',30)): LI[n].data.energy=e*k;LI[n].hide_render=k<=0
    for b in('bulb','bulb2'): M[b].node_tree.nodes['E'].inputs[1].default_value=40*k
# 空（まわりからの弱い光）
def sky(c,e):
    cr.color_ramp.elements[0].color=(c[0]*1.15,c[1]*1.08,c[2],1);cr.color_ramp.elements[1].color=(c[0]*.75,c[1]*.85,c[2],1);bg.inputs[1].default_value=e
def view(tgt,az,el,dist,lens,fst=40.,roll=0.):   # 真上（el=90）でも向きがとびはねないように、向きを自分で計算する
    a,e=math.radians(az),math.radians(el);r=V((math.cos(a),math.sin(a),0));b=V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));u=b.cross(r)
    c=V(tgt)+b*dist;global CM;CM=Matrix(((r.x,u.x,b.x,c.x),(r.y,u.y,b.y,c.y),(r.z,u.z,b.z,c.z),(0,0,0,1)));cam.matrix_basis=CM;cam.data.lens=lens;cam.data.dof.aperture_fstop=fst;cam.data.dof.focus_distance=dist-1.
