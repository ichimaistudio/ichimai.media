exec(open('/root/kigumi/scene.py').read())
FPS=30;DUR=7.6
cl=lambda x:min(max(x,0),1)
def ez(t,a,b):x=cl((t-a)/(b-a));return x*x*x*(x*(6*x-15)+10)
def eo(t,a,b,p=3):x=cl((t-a)/(b-a));return 1-(1-x)**p
def ei(t,a,b,p=2):return cl((t-a)/(b-a))**p
def kf(t,K):   # (秒,値,つなぎ方)。つなぎ方は、その秒へ着くまでの動き
    if t<=K[0][0]:return K[0][1]
    for (a,u,_),(b,v,f) in zip(K,K[1:]):
        if t<b:return u+(v-u)*f(t,a,b)
    return K[-1][1]
o2=lambda t,a,b:eo(t,a,b,2.2);hit=lambda t,a,b:eo(t,a,b,2);fall=lambda t,a,b:ei(t,a,b,1.7)
BEAM=[(0,.80,ez),(1.22,.035,lambda t,a,b:eo(t,a,b,1.75)),(1.70,.035,ez),(1.77,.014,hit),(1.98,.014,ez),(2.05,0,hit)]
KEY=[(.72,3.0,ez),(1.38,.42,o2),(1.62,.47,ez),(1.70,.17,fall),(1.90,.17,ez),(1.98,0,fall)]
JOIST=[(1.9,3.6,ez),(2.62,.86,o2),(3.22,.0,lambda t,a,b:cl((t-a)/(b-a))**1.5*(1.5-.5*cl((t-a)/(b-a))) )]
TOP=[(2.62,6.2,ez),(3.45,1.05,o2),(3.98,0,lambda t,a,b:cl((t-a)/(b-a))**1.5*(1.5-.5*cl((t-a)/(b-a))))]
PEG=[[(3.45+d,-11,ez),(4.12+d,-.55,o2),(4.18+d,-.55,ez),(4.25+d,-.20,fall),(4.39+d,-.20,ez),(4.46+d,0,fall)] for d in(0,.10)]
CK=[ # 秒, カメラ, 見る点, レンズ, ピントの点, しぼり
 (0.0,(-2.75,-1.45,.62),(-.56,.02,-.20),50,(-.52,-.1,-.2),1.3),
 (1.15,(-3.7,-2.55,1.05),(-.60,-.02,-.12),50,(-.95,-.2,-.1),1.5),
 (2.00,(-4.0,-4.3,2.9),(.10,-.05,.0),50,(-.6,-.2,.1),1.8),
 (2.95,(-2.2,-6.4,5.0),(1.62,.05,.32),50,(1.95,-.2,.6),1.8),
 (4.10,(-5.2,-13.4,4.4),(1.12,0,.90),52,(.4,-.5,1.2),1.8),
 (5.30,(-7.2,-18.0,2.5),(1.02,0,.52),56,(0,-.5,.7),1.8)]
CKT=[c[0] for c in CK]
def cr(t,k):
    T=CKT;t=min(max(t,T[0]),T[-1]);i=max(j for j in range(len(T)-1) if t>=T[j]);h=T[i+1]-T[i];u=(t-T[i])/h;p=[np.array(c[k],float) for c in CK]
    def m(j):
        if j==0:return (p[1]-p[0])/(T[1]-T[0])*.8
        if j==len(T)-1:return p[0]*0
        return (p[j+1]-p[j-1])/(T[j+1]-T[j-1])
    return (2*u**3-3*u*u+1)*p[i]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*p[i+1]+(u**3-u*u)*h*m(i+1)
# たる木の影：日差しの手前に並ぶ、見えない角材
gb=bpy.data.collections.new('gobo');S.collection.children.link(gb);GO=[]
for i in range(-9,10):
    o=bx(-.42,.42,-14,14,-.4,.4);o.location=(i*2.75,0,0);S.collection.objects.unlink(o);gb.objects.link(o);o.visible_camera=False;o.visible_diffuse=False;o.visible_glossy=False;GO.append(o)
GR=bpy.data.objects.new('gr',None);S.collection.objects.link(GR)
for o in GO:o.parent=GR
area('sky',(-8,-5,6),(0,0,0),6,150,(.66,.81,1));area('bou',(3,-9,-6),(0,0,0),7,60,(1,.80,.60))
def lights(t):
    u=t/DUR;az=60-17*u;el=30+7*u;d=sunset(az,el,7.2,(1,.79,.54),.7);GR.location=V((0,0,0))+d*13;q=d.to_track_quat('Z','Y');GR.rotation_mode='QUATERNION';GR.rotation_quaternion=q@Euler((0,0,math.radians(-34))).to_quaternion();GR.location+=(q@Euler((0,0,math.radians(-34))).to_quaternion())@V((.95+2.0*u,0,0))
# 栓を打ったときに落ちる、木のくず
FL=[];rf=random.Random(8)
for k in range(96):
    T0,c,ve=((1.70,(-.62,0,-.56),.5),(1.98,(-.62,0,-.56),.8),(1.72,(-.62,0,.16),.6))[k%3]
    s_=rf.uniform(.0035,.0105);ln=rf.uniform(1.,4.5);bm=bmesh.new();n=5;R_=rf.uniform(1.2,4);vs=[]
    for a in range(n+1):
        th=(a/n-.5)*R_;vs.append([bm.verts.new((s_*ln*math.sin(th)/R_*2,y*s_*.5,s_*ln*(1-math.cos(th))/R_*2)) for y in(-1,1)])
    for a in range(n):bm.faces.new((vs[a][0],vs[a+1][0],vs[a+1][1],vs[a][1]))
    me=bpy.data.meshes.new('fl');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('fl',me);coll('wood').objects.link(o);me.materials.append(M['joist'])
    FL.append((o,T0+rf.uniform(0,.26),V(c)+V((rf.uniform(-.13,.13),rf.choice((-1,1))*rf.uniform(.08,.13),0)),V((rf.gauss(-.30,.42),rf.gauss(-.30,.50),rf.uniform(-.2,.7)*(1 if k%3==2 else -.3)))*ve*1.6,V([rf.uniform(-9,9) for _ in range(3)]),rf.uniform(1.6,3.2)))
def flakes(t):
    for o,T0,c,v,w,dr in FL:
        u=t-T0;o.scale=(1,)*3 if u>0 else (0,)*3;u=max(u,0);e=(1-math.exp(-dr*u))/dr;o.location=c+v*e+V((0,0,-9.8/dr*(u-e)*.55));o.rotation_euler=w*u
def setm(n,p):P[n].matrix_basis=Matrix.Translation(p)
def setup(t):
    l=cr(t,1)+0;tg=cr(t,2);f=V(tuple(cr(t,4)))-V(tuple(l));dr=(V(tuple(tg))-V(tuple(l))).normalized()
    if t>5.30:l=l+(np.array(tg)-l)*.018*(t-5.30)
    cams(tuple(l),tuple(tg),float(cr(t,3)),float(cr(t,5)),max(.3,f.dot(dr)))
    setm('beam',(kf(t,BEAM),0,0));kz=kf(t,KEY);setm('key',(kf(t,BEAM)*.5,0,kz));setm('joist',(0,0,kf(t,JOIST)));setm('top',(0,0,kf(t,TOP)))
    for i in(0,1):setm(f'peg{i}',(0,kf(t,PEG[i]),0))
    lights(t);flakes(t)
def bake(N):
    obs=list(P.values())+[cam,sun,GR];fl=[f[0] for f in FL]
    for i in range(-1,N+2):
        setup(max(i,-1)/FPS)
        for o in fl:
            for k in('location','rotation_euler','scale'):o.keyframe_insert(k,frame=i)
        for o in obs:
            if o in(sun,GR):
                if o is GR:o.keyframe_insert('location',frame=i);o.keyframe_insert('rotation_quaternion',frame=i)
                else:o.keyframe_insert('rotation_euler',frame=i)
            elif o is cam:
                for k in('location','rotation_euler'):o.keyframe_insert(k,frame=i)
                cam.data.keyframe_insert('lens',frame=i);cam.data.dof.keyframe_insert('focus_distance',frame=i);cam.data.dof.keyframe_insert('aperture_fstop',frame=i)
            elif o.name not in('post','wall'):o.location=o.matrix_basis.to_translation();o.keyframe_insert('location',frame=i)
    S.render.use_motion_blur=True;S.render.motion_blur_shutter=.45
