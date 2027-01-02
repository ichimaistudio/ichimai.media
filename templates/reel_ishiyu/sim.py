# 湯の面のゆれ（波の計算）・水底の光の網・泡。結果は sim/NNNN.npz
import numpy as np,cv2;from numba import njit,prange;from common import *
N=336;L0=.84;dx=2*L0/N;ax=(np.arange(N)+.5)*dx-L0;X,Y=np.meshgrid(ax,ax);R=np.hypot(X,Y);TH=np.arctan2(Y,X);M=(R<Ri(TH)+.012)
@njit(parallel=True,fastmath=True)
def step(h,v,M,k,dp,F):
    n=h.shape[0];o=v.copy()
    for i in prange(1,n-1):
        for j in range(1,n-1):
            if M[i,j]:
                c=h[i,j];l=0.
                if M[i-1,j]:l+=h[i-1,j]-c
                if M[i+1,j]:l+=h[i+1,j]-c
                if M[i,j-1]:l+=h[i,j-1]-c
                if M[i,j+1]:l+=h[i,j+1]-c
                e=M[i-1,j] and M[i+1,j] and M[i,j-1] and M[i,j+1]
                o[i,j]=(v[i,j]+k*l+F[i,j])*(dp if e else dp*.985)
    return h+o,o
@njit
def splat(px,py,w,n):
    o=np.zeros((n,n),np.float32)
    for q in range(px.size):
        x=px.flat[q];y=py.flat[q];i=int(np.floor(x));j=int(np.floor(y))
        if 0<=i<n-1 and 0<=j<n-1:
            a=x-i;b=y-j;c=w.flat[q];o[j,i]+=c*(1-a)*(1-b);o[j,i+1]+=c*a*(1-b);o[j+1,i]+=c*(1-a)*b;o[j+1,i+1]+=c*a*b
    return o
rg=np.random.default_rng(5);SUB=8;c=.46;k=(c/FPS/SUB/dx)**2;h=np.zeros((N,N));v=h*0
tt=np.arange(0,16,1/FPS/SUB);ph=np.cumsum(5.6+1.6*np.interp(tt,np.arange(0,17,.16),rg.standard_normal(107)))*2*np.pi/FPS/SUB;am=.75+.45*np.interp(tt,np.arange(0,17,.11),rg.standard_normal(155))
jx=.010*np.interp(tt,np.arange(0,17,.09),rg.standard_normal(189));jy=.010*np.interp(tt,np.arange(0,17,.09),rg.standard_normal(189))
B=[];T0=-3.;q=0;UP=4
for f in range(int(-T0*FPS)+int(DUR*FPS)+4):
    t=T0+f/FPS
    for s in range(SUB):
        ts=t+s/FPS/SUB;hx,hy,_=hit(ts);big=1+1.0*np.interp(ts,[-9,1.2,2.6],[1,1,0]);big*=np.interp(ts,[2.4,4.0],[1,.34])
        F=2.7e-4*big*am[q]*np.sin(ph[q])*np.exp(-((X-hx-jx[q])**2+(Y-hy-jy[q])**2)/(2*.014**2))
        if rg.random()<.075*big:                            # 湯船のあちこちの、小さなゆらぎ
            a=rg.uniform(0,6.28);r=.55*np.sqrt(rg.random());F=F+rg.normal()*2.2e-4*np.exp(-((X-r*np.cos(a))**2+(Y-r*np.sin(a))**2)/(2*.03**2))
        h,v=step(h,v,M,k,.9986,F);q+=1
        h-=h[M].mean()*M
    # 泡
    hx,hy,lz=hit(t);nb=rg.poisson(17*np.interp(t,[2.5,5],[1,.55]))
    for _ in range(nb):
        r=np.clip(np.exp(rg.normal(-6.75,.52)),.0004,.0046);a=rg.uniform(0,6.28);d=abs(rg.normal(0,.012));B.append([hx+d*np.cos(a),hy+d*np.sin(a),lz-.004,rg.normal(0,.10)+.1*np.cos(a),rg.normal(-.05,.10)+.1*np.sin(a),-rg.uniform(.25,1.15),r,0,rg.uniform(.05,.35)])
    if B:
        b=np.array(B)
        for s in range(4):
            d=1/FPS/4;vt=.10+.16*np.clip(b[:,6]/.003,0,1);b[:,3:5]*=np.exp(-d/.35);b[:,3:5]+=rg.normal(0,.02,(len(b),2));b[:,5]+=(vt-b[:,5])*(1-np.exp(-d/.14));b[:,:3]+=b[:,3:6]*d
        lz2=float(LV(t+1/FPS));up=b[:,2]>lz2-b[:,6]*.5;b[up,2]=lz2-b[up,6]*.35;b[up,7]+=1/FPS
        rr=np.hypot(b[:,0],b[:,1])<Ri(np.arctan2(b[:,1],b[:,0]))-.012;b=b[(b[:,7]<b[:,8])&rr&(b[:,2]>ZF+.01)];B=b.tolist()
    if t>-.04:
        i=int(round(t*FPS))
        hh=cv2.GaussianBlur(np.where(M,h,0).astype(np.float32),(0,0),.6)
        if f%3==0:print(i,'slope',float(np.abs(np.gradient(hh,dx)[0][M]).std()).__round__(4),'amp',float(hh.std()).__round__(5),len(B),flush=True)
        # 光の網
        H=cv2.resize(hh,(N*UP,N*UP),interpolation=cv2.INTER_CUBIC);H=cv2.GaussianBlur(H,(0,0),UP*.8);e=dx/UP;gy,gx=np.gradient(H,e);D=float(np.clip(LV(t)-ZF,.05,.5))*.62
        n=N*UP;out=np.zeros((n,n),np.float32);jj,ii=np.mgrid[0:n,0:n].astype(np.float32)
        for a_,b_ in((-.25,-.25),(.25,-.25),(-.25,.25),(.25,.25)):
            g1=cv2.remap(gx.astype(np.float32),ii+a_,jj+b_,1,borderMode=cv2.BORDER_REPLICATE);g2=cv2.remap(gy.astype(np.float32),ii+a_,jj+b_,1,borderMode=cv2.BORDER_REPLICATE)
            out+=splat((ii+a_-g1*.33*D/e).astype(np.float32),(jj+b_-g2*.33*D/e).astype(np.float32),np.full((n,n),.25,np.float32),n)
        out=cv2.GaussianBlur(out,(0,0),1.3)
        np.savez(f'sim/{i:04d}.npz',h=hh.astype(np.float32),b=np.array(B,np.float32)[:,[0,1,2,6]] if B else np.zeros((0,4)),c=np.clip(out,0,9).astype(np.float16))
        if i in(0,24,45,90,180):cv2.imwrite(f'pv/c{i:03d}.jpg',np.clip(out/3.2,0,1)**.5*255)
print('SIMDONE')
