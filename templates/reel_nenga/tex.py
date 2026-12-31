# 和紙の模様（繊維・地合い・金の切箔）を計算で作る。1枚で 2.2dm 四方、つなぎ目なし
import numpy as np,cv2,sys
T=int(sys.argv[1]) if len(sys.argv)>1 else 8192; K=T/2.2; rng=np.random.default_rng(3); P=int(T*.09)
def wrapsum(a):
    b=a[P:P+T,P:P+T].copy(); b[:P]+=a[P+T:,P:P+T]; b[-P:]+=a[:P,P:P+T]; b[:,:P]+=a[P:P+T,P+T:]; b[:,-P:]+=a[P:P+T,:P]; return b
def layer(n,lmin,lmax,wmin,wmax,curl,amp=255):
    a=np.zeros((T+2*P,T+2*P),np.uint8)
    for _ in range(n):
        L=rng.uniform(lmin,lmax)*K; m=max(8,int(L/14)); th=rng.uniform(0,2*np.pi)+np.cumsum(rng.normal(0,curl,m))+np.linspace(0,rng.normal(0,1.1),m)
        x=np.cumsum(np.cos(th))*L/m; y=np.cumsum(np.sin(th))*L/m; x+=rng.uniform(P,P+T)-x.mean(); y+=rng.uniform(P,P+T)-y.mean()
        w=max(1,int(round(rng.uniform(wmin,wmax)*K))); cv2.polylines(a,[np.stack([x*16,y*16],1).astype(np.int32)],False,int(amp*rng.uniform(.45,1)),w,cv2.LINE_AA,4)
    return wrapsum(a.astype(np.float32))/255
def noise(f,oct=4,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((T,T),np.float32); s=0
    for k in range(oct):
        n=f*2**k; g=r.standard_normal((n,n)).astype(np.float32); g=np.pad(g,2,'wrap'); c=T/n
        big=cv2.resize(g,(int((n+4)*c),int((n+4)*c)),interpolation=cv2.INTER_CUBIC); q=int(2*c); o+=big[q:q+T,q:q+T]*.5**k; s+=.5**k
    return o/s
H=np.zeros((T,T),np.float32); D=np.zeros((T,T),np.float32)
for i in range(7): f=np.minimum(layer(9000,.06,.34,.0011,.0022,.10),1.3); H+=cv2.GaussianBlur(f,(0,0),.9); D+=f*(1 if i%2 else -1)      # 細い繊維
print('fine',flush=True)
for i in range(3): f=np.minimum(layer(900,.25,.95,.0024,.0052,.07),1.2); H+=cv2.GaussianBlur(f,(0,0),1.6)*1.5; D+=f*(1.6 if i else -1.6)   # 太い繊維
L=layer(260,.5,1.7,.0045,.0085,.05); L=np.minimum(L,1); H+=cv2.GaussianBlur(L,(0,0),2.6)*2.2; D+=L*2.6
clump=noise(26,5,1); fine=np.random.default_rng(5).standard_normal((T,T)).astype(np.float32); fine=cv2.GaussianBlur(fine,(0,0),1.3); fine/=fine.std()
H=H+clump*.9+fine*.22; H=(H-H.mean())/H.std(); H=np.clip(H/8+.5,0,1); cv2.imwrite('tex/h.png',(H*65535).astype(np.uint16))
D/=D.std(); c=1+.016*np.clip(D,-4,4)+.012*clump+.007*fine
base=np.array([.885,.835,.735],np.float32); col=base[None,None]*c[...,None]
# ちり（木の皮のかけら）
ch=np.zeros((T+2*P,T+2*P),np.uint8)
for _ in range(150):
    L_=rng.uniform(.008,.05)*K; a=rng.uniform(0,np.pi); x,y=rng.uniform(P,P+T,2); b=a+rng.normal(0,.5); q=np.array([[x,y],[x+np.cos(a)*L_,y+np.sin(a)*L_],[x+np.cos(a)*L_+np.cos(b)*L_*.6,y+np.sin(a)*L_+np.sin(b)*L_*.6]])
    cv2.polylines(ch,[(q*16).astype(np.int32)],False,int(rng.uniform(70,190)),max(2,int(rng.uniform(.0025,.007)*K)),cv2.LINE_AA,4)
ch=cv2.GaussianBlur(np.minimum(wrapsum(ch.astype(np.float32))/255,1),(0,0),1.2)[...,None]; col=col*(1-ch)+np.array([.36,.23,.11],np.float32)*ch
srgb=np.where(col<.0031308,col*12.92,1.055*np.clip(col,0,1)**(1/2.4)-.055); cv2.imwrite('tex/c.png',(np.clip(srgb,0,1)[...,::-1]*255+.5).astype(np.uint8))
cv2.imwrite('tex/peek.jpg',cv2.resize((np.clip(srgb,0,1)[:1500,:1500,::-1]*255).astype(np.uint8),(1000,1000)),[1,92]); cv2.imwrite('tex/peekh.jpg',(H[:1000,:1000]*255).astype(np.uint8))
