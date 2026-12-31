exec(open('/root/shashin/scene.py').read())
FPS=30; DUR=11.4
cl=lambda x:min(max(x,0.),1.)
def ez(t,a,b): x=cl((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
TD=dict(pA=-.82,pB=3.25,pC=5.75); TL=1.75          # 紙が落ち始める秒と、かかる秒
def sroll(k,t): u=max((t-TD[k])/TL,0); return min(.05+8.6*u**1.55,SMAX[k])
def tat(k,y):     # 巻きが奥行き y を通る秒
    a,b=TD[k],TD[k]+4
    for _ in range(40):
        m=(a+b)/2; a,b=(m,b) if path(k,sroll(k,m))[0]>y else (a,m)
    return a
# 椅子の動き：立つ場所と、とび移る時刻。(始め, 終わり, 高さ, 次の x, y, 向き°)
HA=tat('pA',0)-.24; HB=tat('pB',.05); HC=tat('pC',.15)
HOP=dict(
 c1=dict(p=(0,0,0),h=[(HA,HA+.52,.30,0,0,-9),(HB-.25,HB+.27,.31,-.30,.06,13),(HC-.29,HC+.23,.30,-.60,.16,20)]),
 c2=dict(p=(2.35,.10,-40),h=[(HB-.10,HB+.40,.42,1.15,.02,-25),(HB+.42,HB+.86,.26,.31,.04,-13),(HC-.25,HC+.29,.33,.00,.42,-3)]),
 c3=dict(p=(2.6,.2,-30),h=[(HC+.02,HC+.52,.36,1.45,.20,-25),(HC+.55,HC+.99,.17,.66,.18,-17)]),
 c4=dict(p=(-2.5,-.4,0),h=[(HC+.12,HC+.58,.40,-1.15,-.36,60),(HC+.60,HC+1.00,.22,-.33,-.40,130)]),
 c5=dict(p=(2.3,-.75,-30),h=[(HC+.62,HC+.93,.22,1.45,-.72,-45),(HC+.95,HC+1.22,.15,.92,-.66,-30),(HC+1.24,HC+1.50,.13,.55,-.60,-24),(HC+1.52,HC+1.82,.18,.22,-.52,-10)]))
def chair(n,t):
    q=HOP[n]; x,y,r=q['p']; z=0; tilt=roll=0; zf=.0015
    for a,b,h,x1,y1,r1 in q['h']:
        if t>=b: 
            dx=x1-x; x,y,r=x1,y1,r1; w=t-b
            if w<.7: roll=math.radians(2.6)*math.exp(-w*8)*math.sin(w*30)*(1 if dx>=0 else -1); tilt=math.radians(1.6)*math.exp(-w*9)*math.sin(w*27)
        elif t>a:
            u=(t-a)/(b-a); s=u*.9+.1*u*u*(3-2*u); dx=x1-x; z=4*h*u*(1-u); x+=dx*s; y+=(y1-y)*s; r+=(r1-r)*s; roll=-math.radians(min(max(dx*16,-13),13))*math.sin(2*math.pi*u)*.8; tilt=math.radians(5)*math.sin(2*math.pi*u); break
        else: break
    for k in('pA','pB','pC'):
        if t>TD[k]+1.3: zf=ZF[k]
    pv=.2*(1 if roll>0 else -1)
    return MI(x,y,zf+.0008+z)@rot('Z',r)@MI(pv,0,0)@Matrix.Rotation(roll,4,'Y')@MI(-pv,0,0)@Matrix.Rotation(tilt,4,'X')
# カメラ： 秒, 位置, 見る点の高さ(その距離での), レンズ, ピント, しぼり
CK=[(1.9,(0,-2.45,.78),.56,47,2.4,2.8),(3.25,(.0,-3.75,.96),.68,47,3.7,3.2),(5.2,(0,-4.65,1.08),.80,47,4.7,4.),(8.7,(0,-5.45,1.16),.93,47,5.5,4.),(11.4,(0,-5.55,1.17),.94,47,5.6,4.)]
def cr(t,k):
    T=[c[0] for c in CK]; t=min(max(t,T[0]),T[-1]); i=max(j for j in range(len(T)-1) if t>=T[j]); h=T[i+1]-T[i]; u=(t-T[i])/h; p=[np.array(c[k],float) for c in CK]
    def m(j):
        if j in(0,len(T)-1): return p[0]*0
        a=(p[j]-p[j-1])/(T[j]-T[j-1]); b=(p[j+1]-p[j])/(T[j+1]-T[j]); return np.where(a*b>0,2*a*b/(a+b+1e-12),0)
    return (2*u**3-3*u*u+1)*p[i]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*p[i+1]+(u**3-u*u)*h*m(i+1)
FLIP=(1.95,3.15)
def eflip(t): x=cl((t-FLIP[0])/(FLIP[1]-FLIP[0])); return 1-(1-x)**2*(1+2*x) if 0 else (4*x**3 if x<.5 else 1-(2-2*x)**3/2)
def camset(t):
    c=cr(t,1); h=float(cr(t,2)); d=6.0; q=(V((0,1.0,h))-V(tuple(c))).to_track_quat('-Z','Y').to_matrix().to_4x4()
    cam.matrix_basis=MI(tuple(c))@q@Matrix.Rotation(math.pi*(1-eflip(t)),4,'Z'); cd.lens=float(cr(t,3)); cd.dof.focus_distance=float(cr(t,4)); cd.dof.aperture_fstop=float(cr(t,5))
def day(t):       # 窓の日ざし：左手前から。少しずつまわって、低く、あたたかく
    u=ez(t,-1,10.2); az=58-9*u; el=30-5*u; d=V((-math.sin(math.radians(az))*math.cos(math.radians(el)),-math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))); P['sun'].matrix_basis=d.to_track_quat('Z','Y').to_matrix().to_4x4(); P['sun'].data.energy=SUNE; P['fill'].data.energy=FILL*(1+.7*ez(t,6.6,9.2))
SUNE=6.5; FILL=55
def rollr(k,t): return .088-.036*cl(sroll(k,t)/SMAX[k])
def rollm(k,t):
    s=sroll(k,t); y,z,ny,nz=[float(q) for q in path(k,s)]; r=rollr(k,t); return MI(0,y+ny*r,z+nz*r)@Matrix.Rotation(s/.07*(1),4,'X')@Matrix.Diagonal((1,r,r,1))
MV=['c1','c2','c3','c4','c5']
def objs(t):
    for n in MV: P[n].matrix_basis=chair(n,t)
    for k,e in RO.items(): e.matrix_basis=rollm(k,t)
    day(t)
def setsheet(k,ts):   # ts=[前,後]：シャッターの間の形を、形状キーで動かす
    me=SH[k].data
    if len(ts)==1: me.shape_keys and SH[k].shape_key_clear(); me.vertices.foreach_set('co',sheetv(k,sroll(k,ts[0]),ts[0]-TD[k])[0].astype(np.float32).ravel()); 
    me.update()
def pose(t):          # 静止画の下見
    objs(t); camset(t)
    for k in('pA','pB','pC'):
        v,uv=sheetv(k,sroll(k,t),t-TD[k]); me=SH[k].data; me.vertices.foreach_set('co',v.astype(np.float32).ravel()); ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',ix); me.uv_layers[0].data.foreach_set('uv',uv.astype(np.float32)[ix].ravel()); me.update()
        vis=TD[k]<t; SH[k].hide_render=not vis
        for o in RO[k].children: o.hide_render=not(vis and sroll(k,t)<SMAX[k]-.01)
