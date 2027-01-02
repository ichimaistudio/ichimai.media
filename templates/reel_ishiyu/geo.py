# 石の湯船：ひとつながりの面。くりぬいた内側（のみ跡）→ 磨いた縁 → 割ったままの外側。T＝湯でぬれる時刻
import numpy as np;from scipy.spatial import cKDTree;from common import *
def fbm(P,seed,oct=5,fr=1.,gain=.5):                            # 3次元のむら
    o=np.zeros(P.shape[:-1],np.float32);a=1.;r=np.random.default_rng(seed)
    for k in range(oct):
        g=r.standard_normal((32,32,32)).astype(np.float32);q=P*fr*2**k+r.uniform(0,32,3);i=np.floor(q).astype(np.int64);f=(q-i).astype(np.float32);f=f*f*f*(f*(f*6-15)+10);i&=31;j=(i+1)&31;x,y,z=f[...,0],f[...,1],f[...,2]
        I=lambda a_,b_,c_:g[a_,b_,c_]
        c=((I(i[...,0],i[...,1],i[...,2])*(1-x)+I(j[...,0],i[...,1],i[...,2])*x)*(1-y)+(I(i[...,0],j[...,1],i[...,2])*(1-x)+I(j[...,0],j[...,1],i[...,2])*x)*y)*(1-z)+((I(i[...,0],i[...,1],j[...,2])*(1-x)+I(j[...,0],i[...,1],j[...,2])*x)*(1-y)+(I(i[...,0],j[...,1],j[...,2])*(1-x)+I(j[...,0],j[...,1],j[...,2])*x)*y)*z
        o+=a*c;a*=gain
    return o
def cells(P,Q,w,seed,tilt):                                     # 割れ面：点ごとに傾いた平らな面を、なめらかな最大でつなぐ
    t=cKDTree(Q);d,i=t.query(P.reshape(-1,3),k=5,workers=2);r=np.random.default_rng(seed);n=r.standard_normal((len(Q),3))*tilt;v=(P.reshape(-1,3)[:,None]-Q[i]);h=(v*n[i]).sum(-1)+r.normal(0,1,len(Q))[i]*w;k=np.exp(-(d/np.maximum(d[:,:1],1e-4))**2*3.2);return ((h*k).sum(1)/np.maximum(k.sum(1),1e-9)).reshape(P.shape[:-1]).astype(np.float32)
def tub(nt=1700,q=1.):
    a=np.linspace(-np.pi,np.pi,nt,endpoint=False)+.0;ri,ro=Ri(a),Ro(a);L=[]
    def arc(cr,cz,r,a0,a1,n):
        u=np.radians(np.linspace(a0,a1,n));return [(cr+r*np.cos(x),cz+r*np.sin(x)) for x in u]
    pts=[(np.zeros(nt),np.full(nt,ZF)),(ri-.26,np.full(nt,ZF))]+arc(ri-.245,ZF+.20,.20,-88,-6,14)+[(ri-.030,ZF+.30),(ri-.006,ZR-.05)]+arc(ri+.020,ZR-.024,.024,176,92,8)+[(ri*.5+ro*.5,np.full(nt,ZR+.000))]+arc(ro-.050,ZR-.050,.050,88,8,8)+[(ro+.030,ZR-.17),(ro+.050,ZR-.33),(ro+.020,ZR-.50),(ro-.045,np.full(nt,.0)),(ro-.06,np.full(nt,-.05))]
    R=np.stack([np.broadcast_to(p[0],nt) for p in pts],1);Z=np.stack([np.broadcast_to(p[1],nt) for p in pts],1)
    s=np.concatenate([np.zeros((nt,1)),np.cumsum(np.hypot(np.diff(R,axis=1),np.diff(Z,axis=1)),1)],1);rimk=2+14+2+4             # 縁のいちばん内
    from scipy.interpolate import PchipInterpolator
    nm=int(s[:,-1].mean()/(.0027*q));u=np.linspace(0,1,nm);RR=np.empty((nt,nm),np.float32);ZZ=RR.copy();SS=RR.copy()
    for i in range(nt):
        x=u*s[i,-1];RR[i]=np.interp(x,s[i],R[i]);ZZ[i]=np.interp(x,s[i],Z[i]);SS[i]=x-s[i,rimk]
    from scipy.ndimage import gaussian_filter1d as g1
    g=max(1.2,3/q);r0=RR.copy();RR=g1(RR,g,axis=1,mode='nearest');ZZ=g1(ZZ,g,axis=1,mode='nearest');RR[:,0]=0
    P=np.stack([RR*np.cos(a)[:,None],RR*np.sin(a)[:,None],ZZ],-1)
    dt=np.roll(P,-1,0)-np.roll(P,1,0);ds=np.gradient(P,axis=1);N=np.cross(ds,dt);N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9);N[:,:3]=(0,0,1);N*=np.sign((N[nt//2,5,2]))
    W=np.array([(ro-ri).mean()]);ins=np.clip(-SS/.03,0,1);out=np.clip((SS-(ro-ri)[:,None]+.055)/.045,0,1);out=out*out*(3-2*out)
    r=np.random.default_rng(3);h=np.zeros_like(RR)
    # 内側：のみで彫った浅いくぼみ
    Q=P[::3,::3].reshape(-1,3);Q=Q[(ins[::3,::3].ravel()>0)];Q=Q[r.permutation(len(Q))];
    keep=[];t=None;g_={}
    for p in Q:                                                 # ほぼ等間隔の点
        c=tuple((p/.040).astype(int))
        if all(((p-g_[k])**2).sum()>.040**2 for k in[(c[0]+i,c[1]+j,c[2]+l) for i in(-1,0,1) for j in(-1,0,1) for l in(-1,0,1)] if k in g_):g_[c]=p
    K=np.array(list(g_.values()));K=K+r.normal(0,.004,K.shape);d,_=cKDTree(K).query(P.reshape(-1,3),k=2,workers=2);d=d.reshape(nt,nm,2)
    dim=(d[...,0]/.030)**2;h+=ins*(np.minimum(dim,1.6)*.0044-.003+fbm(P,11,4,30)*.0005)
    # 縁：磨いた面のわずかなうねり ／ 外側：割れ面
    h+=(1-ins)*(1-out)*(fbm(P,12,2,5)*.0009)
    K2=P[::9,::9].reshape(-1,3);K2=K2[r.permutation(len(K2))[:190]];K3=P[::5,::5].reshape(-1,3);K3=K3[r.permutation(len(K3))[:3600]]
    h+=out*(cells(P,K2,.020,21,.30)+cells(P,K3,.0028,22,.17)+fbm(P,13,5,20,.58)*.0032-.004)
    P=P+N*h[...,None]
    # ぬれる時刻
    A=np.stack([np.cos(a),np.sin(a),a*0],-1);tb=2.72+.30*np.clip(fbm(A*1.0,31,2,1.3),-1.2,1.2)+.25*(1+np.sin(a+.25))*.5
    wd=(ro-ri)[:,None];fin=fbm(np.stack([np.repeat(a[:,None]*.9,nm,1)*7,SS*2.2,SS*0],-1),32,4,1.,.55)
    To=tb[:,None]+np.clip(SS,0,None)/.40-np.clip(SS-wd,0,None)*(1/.40-1/.62)+.20*fin*np.clip(SS/.08,0,1)
    T=np.where(ZZ+h*0<LV(3.1)-.004,LI(np.minimum(P[...,2]+.004,LV(3.1)-.001)),To);T=np.where((SS<-.02),LI(np.minimum(P[...,2]+.006,LV(3.1)-.001)),np.where(SS>0,To,np.minimum(T,To)))
    lo=To[:,-int(.06/.0027/q)];return P,T.astype(np.float32),SS,out.astype(np.float32),(a,ro,lo)
def floor(q=1.):
    x=np.arange(-1.75,1.75,.007*q);y=np.arange(-2.7,1.14,.007*q);X,Y=np.meshgrid(x,y);a=np.arctan2(Y,X);d=np.hypot(X,Y)-Ro(a);P=np.stack([X,Y,X*0],-1).astype(np.float32)
    jx=np.minimum(np.abs(((X+.33)/.90+.5)%1-.5)*.90,9);k=np.floor((X+.33)/.90+.5);yy=Y+.37*k;jy=np.abs(((yy)/1.25+.5)%1-.5)*1.25;j=np.minimum(jx,jy);groove=np.clip(1-j/.0045,0,1)
    cell=(k*7+np.floor(yy/1.25+.5)*13)%11;h=-.006*groove+fbm(P,41,4,2.6)*.0011+fbm(P,42,4,22)*.0004+((cell*.37)%1-.5)*.0022
    P[...,2]=h;T=4.15+np.clip(d+.03,0,None)/.42+.50*fbm(P*np.array([1,1,0]),43,4,2.4)*np.clip(d/.25,0,1)+.10*np.cos(a*2)-.35*groove*np.clip(d/.2,0,1)
    return P,T.astype(np.float32),groove.astype(np.float32),((cell*.618)%1).astype(np.float32)
if __name__=='__main__':
    import time;t=time.time();P,T,S_,O,e=tub();F=floor();np.savez('tex/geo.npz',P=P.astype(np.float32),T=T,S=S_.astype(np.float32),O=O,F=F[0],FT=F[1],FG=F[2],FC=F[3]);print(P.shape,F[0].shape,T.min(),T.max(),time.time()-t)
