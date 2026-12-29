"""漆喰の机の面（くり返せる 32cm 角）。でこぼこの向きと色を絵にしておく（毎回計算すると描く時間の8割を使うため）"""
import numpy as np,cv2
N=4096;S=32.;r=np.random.default_rng(5);fx=np.fft.rfftfreq(N,S/N);fy=np.fft.fftfreq(N,S/N);FX,FY=np.meshgrid(fx,fy)
def band(lo,hi,p,an=1.,th=0.):                        # lo〜hi（1cmあたりの波の数）のむら
    c,s=np.cos(th),np.sin(th);f=np.hypot((FX*c+FY*s)*an,-FX*s+FY*c);A=np.where(f>0,1/np.maximum(f,1e-6)**p,0)*(1/(1+(lo/np.maximum(f,1e-6))**6))*np.exp(-(f/hi)**2)
    z=np.fft.irfft2(np.fft.rfft2(r.standard_normal((N,N)))*A,s=(N,N));return z/z.std()
trowel=band(.10,1.6,1.9,3.2,.25);grain=band(1.2,9,1.5);sand=band(8,42,.7)
h=.020*trowel+.0036*grain+.00085*sand
q=r.random((620,2))*N;pit=np.zeros((N,N),'f4')
for (x,y),a in zip(q,r.random(620)**3):cv2.ellipse(pit,(int(x),int(y)),(int(3+9*a),int(2+6*a)),r.random()*180,0,360,1.,-1)
pit=cv2.GaussianBlur(pit,(0,0),1.6);h=h-.010*pit
px=S/N;gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*px);gy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*px);n=np.stack([-gx,-gy,np.ones_like(h)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
m=np.clip(.5+.17*band(.05,1.2,1.6)+.10*grain+.05*sand,0,1)[...,None];al=np.array([.70,.640,.565])*(1-m)+np.array([.785,.732,.66])*m;al*=1-.22*pit[...,None]
np.save('/root/bk/tab_n.npy',n.astype('f4'));np.save('/root/bk/tab_a.npy',al.astype('f4'));print(np.degrees(np.arccos(n[...,2])).mean())
