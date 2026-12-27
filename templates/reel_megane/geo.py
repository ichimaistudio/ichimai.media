"""眼鏡の部品を距離関数（SDF）と断面の掃引で作る。単位は cm。x=左右 y=奥行き（前が -） z=上下
 python3 geo.py <出力フォルダ>   部品ごとに .npz（頂点・法線・面）を書き出す"""
import numpy as np,sys,pathlib
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
from matplotlib.path import Path
OUT=pathlib.Path(sys.argv[1]);OUT.mkdir(parents=True,exist_ok=True)
CX=3.38; KY=.0125                       # レンズの中心・フロントの反り
wrap=lambda x:KY*x*x
def save(n,v,nr,f):
    f=np.asarray(f);np.savez(OUT/(n+'.npz'),v=v.astype('f4'),n=nr.astype('f4'),f=f.astype('i4'));print(n,len(v),len(f))
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def rmax(a,b,r):                        # 角の丸い重ね（丸みの半径 r）
    return np.minimum(np.maximum(a,b),-r)+np.hypot(np.maximum(a+r,0),np.maximum(b+r,0)) if r else np.maximum(a,b)
def mc(name,fn,lo,hi,h,mirror=False,post=None):
    ax=[np.arange(l,u+h,h) for l,u in zip(lo,hi)];X,Y,Z=np.meshgrid(*ax,indexing='ij')
    F=fn(X,Y,Z).astype('f4');v,f,n,_=marching_cubes(F,0,spacing=(h,)*3,gradient_direction='ascent')
    v=v+np.array(lo)
    # 法線は距離関数の勾配から（面の筋を消す）
    from scipy.ndimage import map_coordinates
    g=np.gradient(F,h);c=((v-np.array(lo))/h).T
    n=np.stack([map_coordinates(q,c,order=1) for q in g],1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    e=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (e*n[f[:,0]]).sum()<0:f=f[:,::-1]
    if post:v,n=post(v,n)
    save(name,v,n,f)
    if mirror:save(name.replace('_R','_L'),v*[-1,1,1],n*[-1,1,1],f[:,::-1])
# ---- レンズの形（右。x>0 が外側）
P=np.array([(0,2.02),(1.45,1.86),(2.28,1.05),(2.36,.05),(1.92,-1.12),(1.0,-1.92),(-.1,-2.12),(-1.15,-1.8),(-1.92,-.95),(-2.22,.12),(-2.12,1.1),(-1.35,1.82)])
Q=np.vstack([P,P[:1]]);s=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T)**.5)]
cs=CubicSpline(s,Q,bc_type='periodic')
def outline(n):
    t=np.linspace(0,s[-1],20001);p=cs(t);L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    tt=np.interp(np.linspace(0,L[-1],n,endpoint=False),L,t);q=cs(tt);d=cs(tt,1);d/=np.linalg.norm(d,axis=1,keepdims=True)
    return q,np.stack([-d[:,1],d[:,0]],1)    # 点・外向きの法線
Od,_=outline(12000);tree=cKDTree(Od);path=Path(Od)
if (outline(8)[1]*outline(8)[0]).sum()<0:
    _o=outline;outline=lambda n:(lambda q,m:(q,-m))(*_o(n))
def lens2d(X,Z):
    p=np.stack([X.ravel(),Z.ravel()],1);d,_=tree.query(p);return (np.where(path.contains_points(p),-d,d)).reshape(X.shape)
# ---- フロント（べっ甲柄の枠）
def front(X,Y,Z):
    x=np.abs(X[:,0,:]);z=Z[:,0,:];d=lens2d(x-CX,z);a=np.arctan2(z,x-CX)
    w=.47+.15*np.exp(-((a-1.7)/1.0)**2)+.05*np.cos(a)
    rim=d-w
    # 鼻の上のつなぎ（弓形）
    cz=.62-.16*x*x;br=np.abs(z-cz)*.98-(.25+.035*x*x);br=np.maximum(br,x-1.9)
    # 外側の張り出し（丁番の土台）
    ex=np.maximum(np.abs(x-5.95)-1.05,np.abs(z-1.12-.02*(x-5.95))-(.40-.07*(x-5.6)));ex=ex-.02
    o=smin(smin(rim,br,.42),ex,.5)
    hole=-(d-.0)                                    # レンズの穴
    f=rmax(o,hole,.0)
    yy=Y-wrap(X);out=[]
    th=.20+.02*np.exp(-((x-6.2)/1.0)**2)
    O=o[:,None,:];H=hole[:,None,:];T=(np.abs(yy)-th[:,None,:])
    g=rmax(O,T,.115)                                # 外側は大きめの丸み
    g2=rmax(H,T,.055)
    # レンズを受ける溝
    gv=np.hypot(np.maximum(np.abs(yy)-.035,0),d[:,None,:])-.055
    r=np.maximum(np.maximum(g,g2),-gv);return r
mc('front',front,(-7.25,-.35,-2.85),(7.25,1.05,2.85),.02)
# ---- 掃引（断面を道に沿って並べる）
def sweep(name,pos,nrm,bin_,sec,closed=True,cap=False,mirror=False,wr=False):
    """pos:(N,3) nrm,bin_:断面の軸 sec:(N,M,2)"""
    N,M=sec.shape[:2];v=pos[:,None]+sec[...,:1]*nrm[:,None]+sec[...,1:]*bin_[:,None]
    if wr:v[...,1]+=wrap(v[...,0])
    du=(np.roll(v,-1,0)-np.roll(v,1,0)) if closed else np.gradient(v,axis=0);dv=np.roll(v,-1,1)-np.roll(v,1,1)
    n=np.cross(du,dv);n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9
    c=pos.copy()
    if wr:c[:,1]+=wrap(c[:,0])
    if (n*(v-v.mean(1,keepdims=True))).sum()<0:n=-n;fl=True
    else:fl=False
    I=np.arange(N if closed else N-1)[:,None];J=np.arange(M)[None];a=I*M+J;b=((I+1)%N)*M+J;e=((I+1)%N)*M+(J+1)%M;d=I*M+(J+1)%M
    f=np.stack([a,b,e,d],-1).reshape(-1,4)
    v=v.reshape(-1,3);n=n.reshape(-1,3);f=f[:,::-1] if fl else f
    save(name,v,n,f)
    if mirror:save(name.replace('_R','_L'),v*[-1,1,1],n*[-1,1,1],f[:,::-1])
def rrect(M,a,b,p=4):                    # 角の丸い四角（超楕円）
    t=np.linspace(0,2*np.pi,M,endpoint=False);c,s_=np.cos(t),np.sin(t);r=(np.abs(c)**p+np.abs(s_)**p)**(-1/p);return np.stack([a*c*r,b*s_*r],1)
def lens_edge(n):
    q,m=outline(n);pos=np.stack([q[:,0]+CX,np.zeros(n),q[:,1]],1);nr=np.stack([m[:,0],np.zeros(n),m[:,1]],1);return pos,nr,np.tile([0,1.,0],(n,1))
# 細いチタンの内枠
n=720;pos,nr,bn=lens_edge(n);prof=rrect(40,.052,.115,5);prof[:,0]-=.012*np.exp(-(prof[:,1]/.04)**2)*(prof[:,0]>0)
sweep('wire_R',pos-nr*.02,nr,bn,np.tile(prof,(n,1,1)),mirror=True,wr=True)
# ---- レンズ（前後とも球面。ふちは面取り）
def lens(name,R1=7.6,R2=17.,ct=.34):
    n=512;q,m=outline(n);K=72;ins=.05
    q=q-m*.045
    rs=np.sin(np.linspace(0,1,K)*np.pi/2)**.9;V=[]
    def sag(p,R):r2=(p**2).sum(-1);return R-np.sqrt(R*R-r2)
    fr=[np.c_[(q-m*ins)*r] for r in rs[1:]];
    V=[(p,sag(p,R1)-ct/2) for p in fr]
    p=q;e0=sag(q-m*ins,R1)-ct/2;e1=sag(q-m*ins,R2)*1+ct/2
    ring=[(q-m*ins*(1-np.sin(a)),e0+ins*.7*(1-np.cos(a))) for a in np.linspace(0,np.pi/2,8)[1:]]
    ring+=[(q,e0+ins*.7+(e1-e0-ins*1.4)*u) for u in (.33,.66)]
    ring+=[(q-m*ins*(1-np.cos(a)),e1-ins*.7*(1-np.sin(a))) for a in np.linspace(0,np.pi/2,8)[:-1]]
    bk=[(p_,sag(p_,R2)+ct/2) for p_ in fr[::-1]]
    R=V+ring+bk;v=np.array([np.c_[p[:,0]+CX,y,p[:,1]] for p,y in R]);N,M=v.shape[:2]
    du=np.gradient(v,axis=0);dv=np.roll(v,-1,1)-np.roll(v,1,1);nn=np.cross(du,dv);nn/=np.linalg.norm(nn,axis=2,keepdims=True)
    # 球面の部分は正しい法線
    k=len(V)
    for i in range(k-0):
        p=v[i][:,[0,2]]-[CX,0];g=p/np.sqrt(R1**2-(p**2).sum(1))[:,None];a=np.c_[g[:,0],-np.ones(M),g[:,1]];nn[i]=a/np.linalg.norm(a,axis=1,keepdims=True)
    for i in range(N-k,N):
        p=v[i][:,[0,2]]-[CX,0];g=p/np.sqrt(R2**2-(p**2).sum(1))[:,None];a=np.c_[-g[:,0],np.ones(M),-g[:,1]];nn[i]=a/np.linalg.norm(a,axis=1,keepdims=True)
    if (nn[k+8]*np.c_[m[:,0],np.zeros(M),m[:,1]]).sum()<0:
        nn[k:N-k]*=-1
    I=np.arange(N-1)[:,None];J=np.arange(M)[None];a=I*M+J;f=np.stack([a,a+M,(I+1)*M+(J+1)%M,I*M+(J+1)%M],-1).reshape(-1,4)
    vv=np.vstack([v.reshape(-1,3),[[CX,-ct/2,0],[CX,ct/2,0]]]);na=np.vstack([nn.reshape(-1,3),[[0,-1,0],[0,1,0]]])
    f=[list(x) for x in f];c0=N*M
    f=np.array(f);t0=np.stack([np.full(M,c0),J[0],(J[0]+1)%M,(J[0]+1)%M],1);t1=np.stack([np.full(M,c0+1),(N-1)*M+(J[0]+1)%M,(N-1)*M+J[0],(N-1)*M+J[0]],1)
    f=np.vstack([f,t0,t1])
    e=np.cross(vv[f[:,1]]-vv[f[:,0]],vv[f[:,2]]-vv[f[:,0]]);bad=(e*na[f[:,1]]).sum(1)<0
    f[bad]=f[bad][:,[0,2,1,1]] if False else f[bad]
    if bad[:len(f)-2*M].mean()>.5:f[:-2*M]=f[:-2*M,::-1]
    for S in (slice(-2*M,-M),slice(-M,None)):
        if bad[S].mean()>.5:f[S]=f[S][:,[0,2,1,1]]
    vv[:,1]+=wrap(CX)+.0
    save(name,vv,na,f);save(name.replace('_R','_L'),vv*[-1,1,1],na*[-1,1,1],f[:,::-1])
lens('lens_R')
# ---- 鼻あて（やわらかい透明）と、腕
def pad(X,Y,Z):
    # 傾いた平たい楕円
    x=X-1.0;y=Y-.78;z=Z+.55;c,s_=np.cos(.6),np.sin(.6);u=c*x+s_*y;w=-s_*x+c*y;c,s_=np.cos(.22),np.sin(.22);u,z=c*u-s_*z,s_*u+c*z
    w=w+.18*u*u+.05*z*z
    e=(np.sqrt((u/.30)**2+(z/.62)**2)-1)*.30;return rmax(e,np.abs(w)-.075,.07)
mc('pad_R',pad,(.45,.3,-1.4),(1.6,1.2,.3),.014,mirror=True)
A=np.array([(1.36,.16,.38),(1.40,.42,.33),(1.30,.72,.12),(1.18,.98,-.22),(1.10,.97,-.5),(1.06,.88,-.56)]);sp=CubicSpline(np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))],A)
def tube(name,sp_,r,N=220,M=28,taper=0,mirror=True):
    t=np.linspace(0,sp_.x[-1],N);p=sp_(t);T=sp_(t,1);T/=np.linalg.norm(T,axis=1,keepdims=True)
    u=np.cross(T,[1,0,.2]);u/=np.linalg.norm(u,axis=1,keepdims=True);b=np.cross(T,u)
    R=r*np.minimum(1,np.sqrt(np.clip(1-(1-np.minimum(t,t[-1]-t)/r)**2*(np.minimum(t,t[-1]-t)<r),1e-4,1)));a=np.linspace(0,2*np.pi,M,endpoint=False)
    sweep(name,p,u,b,R[:,None,None]*np.stack([np.cos(a),np.sin(a)],1)[None],closed=False,mirror=mirror)
tube('arm_R',sp,.048)
# ---- 丁番（枠側・つる側）
HX,HY,HZ=6.62,.98,1.10
cyl=lambda X,Y,Z,x,y,z,r,h,b:rmax(np.hypot(X-x,Y-y)-r,np.abs(Z-z)-h,b)
box=lambda X,Y,Z,c,s,b:np.minimum(np.maximum(np.maximum(np.abs(X-c[0])-s[0]+b,np.abs(Y-c[1])-s[1]+b),np.abs(Z-c[2])-s[2]+b),0)+np.sqrt(np.maximum(np.abs(X-c[0])-s[0]+b,0)**2+np.maximum(np.abs(Y-c[1])-s[1]+b,0)**2+np.maximum(np.abs(Z-c[2])-s[2]+b,0)**2)-b
def hingeA(X,Y,Z):
    pl=box(X,Y,Z,(6.40,HY-.24,HZ),(.42,.05,.30),.035);k=np.inf
    k=np.full(X.shape,9.,'f4')
    for dz in (-.20,.20):
        a=cyl(X,Y,Z,HX,HY,HZ+dz,.115,.075,.02);w=box(X,Y,Z,(HX,HY-.13,HZ+dz),(.10,.13,.075),.02);k=np.minimum(k,smin(a,w,.03))
    d=smin(pl,k,.05)
    for x in (6.12,6.33):                                                # 皿の丸い留め跡
        d=np.maximum(d,-(np.sqrt((X-x)**2+(Y-HY+.24-.13)**2+(Z-HZ)**2)-.10))
    return np.maximum(d,-(np.hypot(X-HX,Y-HY)-.052))
mc('hingeA_R',hingeA,(5.9,.6,.7),(6.95,1.25,1.5),.0085,mirror=True)
def hingeB(X,Y,Z):
    a=cyl(X,Y,Z,HX,HY,HZ,.115,.115,.02);w=box(X,Y,Z,(HX+.04,HY+.2,HZ),(.07,.24,.115),.025);d=smin(a,w,.04)
    pl=box(X,Y,Z,(HX+.09,HY+.62,HZ),(.045,.40,.19),.035);d=smin(d,pl,.08)
    return np.maximum(d,-(np.hypot(X-HX,Y-HY)-.052))
mc('hingeB_R',hingeB,(6.4,.8,.8),(6.9,2.15,1.4),.0085,mirror=True)
# ---- ネジ（ねじ山・すり割り）。原点に置き、軸は z
def screw(X,Y,Z,r=.047,L=.62,p=.052):
    q=np.hypot(X,Y);a=np.arctan2(Y,X);ph=((Z/p-a/(2*np.pi))%1);tr=np.abs(ph-.5)*2
    body=(q-(r+.012*(np.clip(tr*1.5-.25,0,1)-.5)*np.clip((.10-Z)/.05,0,1)))*.8
    d=rmax(body,np.maximum(Z-.24,-(Z+L-.24)),.02)
    hd=rmax(q-.098,np.abs(Z-.285)-.05,.022);dome=np.sqrt(q**2+(Z-.10)**2)-.232;hd=smax(hd,dome,.01)
    sl=np.maximum(np.abs(Y)-.017,-(Z-.285));return np.maximum(np.minimum(d,hd),-sl)
mc('screw',screw,(-.13,-.13,-.43),(.13,.13,.37),.0042)
# ---- つる（チタンの細い板）と、耳にかかる先（べっ甲柄。中の芯が透ける）
B=np.array([(6.735,1.55,1.10),(6.80,3.5,1.10),(6.82,6.5,1.06),(6.72,9.3,.98),(6.55,11.3,.62),(6.38,12.9,-.35),(6.24,14.1,-1.65)]);tl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))];tp=CubicSpline(tl,B)
def bar(name,t0,t1,fa,fb,p,N=500,M=48,rd=.12):
    t=t0+(t1-t0)*(.5-.5*np.cos(np.linspace(0,np.pi,N)));pos=tp(t);T=tp(t,1);T/=np.linalg.norm(T,axis=1,keepdims=True)
    u=np.cross(T,[0,0,1.]);u=np.cross([0,0,1.],T) if u[0,0]<0 else u
    X_=np.cross(T,np.cross([1.,0,0],T));X_/=np.linalg.norm(X_,axis=1,keepdims=True);Zz=np.cross(X_,T)
    e=np.minimum(t-t0,t1-t);
    ea,eb=fa(t),fb(t);k=np.sqrt(np.clip(1-(1-np.minimum(e/np.maximum(eb*1.0,1e-3),1))**2,1e-5,1));k2=np.sqrt(np.clip(1-(1-np.minimum(e/np.maximum(ea,1e-3),1))**2,1e-5,1))
    base=rrect(M,1,1,p);sec=base[None]*np.stack([ea*k2,eb*k],1)[:,None];sweep(name,pos,X_,Zz,sec,closed=False,mirror=True)
TL=tl[-1];S=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
bar('temple_R',0,9.2,lambda t:.052-.008*S(1,6,t),lambda t:.20-.075*S(.4,6,t),5)
bar('core_R',9.0,TL-.8,lambda t:.034+0*t,lambda t:.085-.03*S(9,13,t),4)
bar('tip_R',7.9,TL,lambda t:.125+.05*S(8.5,13,t),lambda t:.175+.16*S(9.5,14,t),2.7,M=64)
