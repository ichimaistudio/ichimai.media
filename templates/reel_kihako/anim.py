exec(open('/root/kihako/scene.py').read())
FPS=30
def cl(x): return min(max(x,0),1)
def ez(t,a,b): x=cl((t-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
def eo(t,a,b): x=cl((t-a)/(b-a)); return 1-(1-x)**3
def eio(t,a,b): x=cl((t-a)/(b-a)); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def snap(t,a,b,o=.035):   # 着く瞬間にほんの少し行き過ぎて戻る
    x=cl((t-a)/(b-a)); return eo(x,0,.86)*(1+o*math.sin(math.pi*cl((x-.55)/.45))) if x<1 else 1.
MI=lambda t:Matrix.Translation(t)
def about(c,ax,ang): return MI(c)@Matrix.Rotation(ang,4,ax)@MI(-V(c))
def bez(a,b,c,d,u): return a*(1-u)**3+b*3*u*(1-u)**2+c*3*u*u*(1-u)+d*u**3
CK=[ # 秒, カメラ位置, 見る点, レンズ
 (0.0,(1.7,-8.9,2.35),(.03,-.9,1.60),62),
 (0.95,(3.3,-13.8,3.0),(.02,-.5,1.74),62),
 (2.8,(5.2,-19.2,2.95),(.02,-.3,1.53),62),
 (4.4,(6.10,-21.6,2.95),(.02,-.2,1.44),62)]
def cr(t,k):  # なめらかにつなぐ
    T=[c[0] for c in CK]; t=min(max(t,T[0]),T[-1]); i=max(j for j in range(len(T)-1) if t>=T[j]); h=T[i+1]-T[i]; u=(t-T[i])/h
    p=[np.array(c[k],float) for c in CK]
    def m(j):
        if j==0: return (p[1]-p[0])/(T[1]-T[0])*1.15
        if j==len(T)-1: return p[0]*0
        return (p[j+1]-p[j-1])/(T[j+1]-T[j-1])
    return (2*u**3-3*u*u+1)*p[i]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*p[i+1]+(u**3-u*u)*h*m(i+1)
ZW=1.60
def setm(n,m): P[n].matrix_basis=m
def setup(t):
    cams(tuple(cr(t,1)),tuple(cr(t,2)),float(cr(t,3)),9)
    # 角の三角：ころがって下屋になる
    for s,q,a in((1,'R',-.22),(-1,'L',-.05)):
        c=V((s*W/2,0,(H+HE)/2)); n=V((s*SL,0,1)).normalized()
        u=eio(t,a,a+1.62); e=V((s*(W+.46+.004),.16 if s>0 else .10,ZW-(H-HE)/2))
        p=bez(c,c+n*.80+V((s*.10,0,.12)),V((s*(W+.86),0,2.45)),e,u); r=ez(t,a+.10,a+1.52)
        dr=.010*math.sin(cl((t-a-1.75)/.25)*math.pi)
        setm('wedge'+q,MI(p-c+V((0,0,-dr*0)))@about(c,'Y',s*math.pi*r))
    # 屋根の板：すべって軒になる
    for s,q in((1,'R'),(-1,'L')):
        d=V((s,0,-SL)).normalized()
        for i in range(NS):
            u=snap(t,.85+.05*(NS-1-i),1.65+.05*(NS-1-i)); setm(f'rf{q}{i}',MI(d*(.052*i+.01*(i>0))*u*.72+V((0,-.20,0))*snap(t,1.05,1.9)))
    # 上の縦板：中心から順に回って格子になる
    for i in range(NP):
        x=-(W-PO)+pw*(i+.5); k=abs(x-(-.12))/(W); a=1.42+.95*k
        f=ez(t,a,a+.30); b=ez(t,a+.62,a+1.0); r=snap(t,a+.16,a+.95,.05); fin=math.radians(76+24*(i/(NP-1)))
        setm(f'lv{i:02d}',MI((0,-.075*f+.075*b+.035*b,0))@about(V((x,YF+LT/2,0)),'Z',fin*r))
    # 下の縦板：重なりながら左右へ引かれる
    for i in range(ND):
        L=i<ND//2; j=i if L else ND-1-i   # j=0 が柱ぎわ
        s=-1 if L else 1; a=2.30
        setm(f'dr{i}',MI((s*dw*j*eio(t,a+.22,a+1.35),.037*(j)*ez(t,a,a+.30)+.02*ez(t,a,a+.3),0)))
    # 濡れ縁：引き出される
    DD=.728*eio(t,2.0,3.2); setm('dk5',MI((0,-DD,0)))
    for k in range(5): setm(f'dk{k}',MI((0,-max(0,DD-.728+.06+.146*k),0)))
    # 側面
    for s,q in((1,'R'),(-1,'L')):
        for i in range(3):
            w_=(.25-(YF+.22))/3; setm(f'sd{q}{i}',MI((s*.038*(3-i)*ez(t,2.45,2.7),w_*(3-i)*eio(t,2.65,3.6)*.98,0)))
        for i in range(5): setm(f'sw{q}{i}',MI((-s*.085*ez(t,1.9+.05*i,2.15+.05*i),0,.33*eio(t,2.1+.05*i,2.8+.05*i))))
        x=eio(t,1.95,3.0); setm('sdk'+q,MI((s*.565*x,0,0)))
        for i in range(3): setm(f'po{q}{i}',MI((s*(W-.066+.63*x),0,0)))
    for i in range(3):
        u=ez(t,2.75+.12*i,3.45+.12*i); setm(f'sf{i}',MI((0,0,-.16*(1-u)))); P[f'sf{i}'].hide_render=u<=0
        u=ez(t,3.0+.1*i,3.7+.1*i); setm(f'sr{i}',MI((0,0,-.3*(1-u)))); P[f'sr{i}'].hide_render=u<=0
    sw=.012*(1-ez(t,3.6,4.3)); TREES[0](eo(t,2.5,4.33),sw*math.sin(t*1.9)); TREES[1](eo(t,2.7,4.36),sw*math.sin(t*1.7+1))
def day(t):   # 日差しの向き（5.0秒から日が傾く）
    u=cl((t-4.15)/1.95); u=u*u*(3-2*u); az=-50-34*u; el=40-37*u; c=np.array([1,.87,.70])*(1-u)+np.array([1,.50,.20])*u; e=4.8*(1-u)+3.0*u; e*=1-ez(t,5.6,6.05); return sunset(az,el,e,tuple(c)),e
BR=P['branch']
def branch(d,t):
    R_=Matrix.Rotation(.5+.012*math.sin(t*1.7),4,'Y')@Matrix.Rotation(.010*math.sin(t*2.3+1),4,'X')
    BR.matrix_basis=MI(V((.35,-1,2.55))+d*5.2)@R_
    P['branch2'].matrix_basis=MI(V((.9,5.4,4.4))+d*9)@R_@Matrix.Scale(2.6,4)

def evl(t):
    k=ez(t,2.1,3.2)
    for n in('ev1','ev2'): LI[n].data.energy=4.5*k; LI[n].hide_render=k<=0
# ---------- 動きを 1 コマずつ書き込む（ぶれを付けるため）
def bake(N):
    obs=[o for o in P.values() if o.name not in('ground',)]+[cam]
    mv={}
    for i in range(-1,N+2):
        setup(i/FPS); d,e=day(i/FPS); branch(d,i/FPS); bpy.context.view_layer.update()
        for o in obs:
            m=o.matrix_basis; mv.setdefault(o.name,[]).append((m.to_translation(),m.to_euler('XYZ',mv[o.name][-1][1]) if mv[o.name] else m.to_euler('XYZ'),m.to_scale()))
    n=0
    for o in obs:
        L=mv[o.name]
        if all((a[0]-L[0][0]).length<1e-6 and (V(a[1])-V(L[0][1])).length<1e-6 for a in L): continue
        n+=1; o.rotation_mode='XYZ'
        for i,(p,r,s) in enumerate(L):
            o.location=p; o.rotation_euler=r; o.keyframe_insert('location',frame=i-1); o.keyframe_insert('rotation_euler',frame=i-1)
    print('baked',n)
    S.render.use_motion_blur=True; S.render.motion_blur_shutter=.45
def goto(i):   # カメラの明るさ・木・光はここで、部品の動きは書き込んだ値で
    S.frame_set(i); t=i/FPS; TT_=[ (o,o.matrix_basis.copy()) for o in ()]
    k={o.name:(o.location.copy(),o.rotation_euler.copy()) for o in list(P.values())+[cam]}
    setup(t); d,e=day(t); branch(d,t); evl(t); S.frame_set(i)
