import numpy as np, cv2
from scipy import ndimage as ndi
rng=np.random.default_rng(7)
def spec(h,w,beta,seed,lo=1,ax=1.0,ay=1.0):
    r=np.random.default_rng(seed)
    f=np.fft.rfft2(r.standard_normal((h,w)).astype(np.float32))
    fy=np.fft.fftfreq(h)[:,None]*h*ay; fx=np.fft.rfftfreq(w)[None]*w*ax*h/w
    k=np.sqrt(fx**2+fy**2); k[0,0]=1
    a=k**(-beta/2); a[k<lo]=0
    o=np.fft.irfft2(f*a,s=(h,w)); return ((o-o.mean())/o.std()).astype(np.float32)
def n01(a,s=3): return np.clip(a/(2*s)+.5,0,1)
def save16(p,a): cv2.imwrite(p,(np.clip(a,0,1)*65535).astype(np.uint16))
def savec(p,rgb): cv2.imwrite(p,(np.clip(rgb,0,1)[...,::-1]*65535).astype(np.uint16))
def lerp(a,b,t): return a+(b-a)*t[...,None]
def trowel(H,W,n,seed,rad=(250,900),wd=(60,190),amp=1.0):
    r=np.random.default_rng(seed); h=np.zeros((H,W),np.float32)
    for i in range(n):
        cx,cy=r.uniform(0,W),r.uniform(0,H); R=r.uniform(*rad); w=r.uniform(*wd)
        a0=r.uniform(0,360); da=r.uniform(20,55)
        m=int(w/2+30); 
        t=np.radians(np.linspace(a0,a0+da,24)); ox,oy=cx-R*np.cos(t.mean()),cy-R*np.sin(t.mean())
        px,py=ox+R*np.cos(t),oy+R*np.sin(t)
        x0,x1=int(max(0,px.min()-m)),int(min(W,px.max()+m)); y0,y1=int(max(0,py.min()-m)),int(min(H,py.max()+m))
        if x1-x0<5 or y1-y0<5: continue
        yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
        d=np.hypot(xx-ox,yy-oy)-R; th=np.degrees(np.arctan2(yy-oy,xx-ox)); u=((th-a0)%360)/da
        prof=np.clip((w/2-np.abs(d))/ (w*.10),0,1); end=np.clip(u/.22,0,1)*np.clip((1-u)/.10,0,1)*(u<1)
        k=(prof*end); k=k*k*(3-2*k)*r.uniform(.35,.8)
        tilt=r.uniform(-1,1)*d/w+ r.uniform(-.25,.25)
        ridge=np.exp(-((np.abs(d)-w/2)/5.)**2)*end*r.uniform(.1,.5)
        h[y0:y1,x0:x1]=h[y0:y1,x0:x1]*(1-k)+tilt*k*amp+ridge*amp*.35
    return h
# --- 土壁 (4096 px = 4.4 m)
N=4096
big=spec(N,N,3.2,1,2); mid=spec(N,N,2.2,2,12); fine=spec(N,N,.9,3,250)
tr=trowel(N,N,1500,4)
sand=cv2.GaussianBlur(rng.standard_normal((N,N)).astype(np.float32),(0,0),1.3); sand/=sand.std()
sand=np.maximum(sand-0.6,0)
straw=np.zeros((N,N),np.float32); strawc=np.zeros((N,N),np.float32)
for i in range(5200):
    x,y=rng.uniform(0,N,2); a=rng.normal(0,.9); L=rng.gamma(2.5,9)+6
    q=np.array([[x+np.cos(a+b*.25)*L*s, y+np.sin(a+b*.25)*L*s] for s,b in zip(np.linspace(-.5,.5,6),np.cumsum(rng.normal(0,.6,6)))])
    v=float(rng.uniform(.3,1)); cv2.polylines(strawc,[(q*8).astype(np.int32)],False,v,int(rng.integers(1,3)),cv2.LINE_AA,3)
straw=cv2.GaussianBlur(strawc,(0,0),.7)
save16('tex/pl_d.png',n01(big*.9+mid*.07+cv2.GaussianBlur(tr,(0,0),5)*1.25,4.5))
H=big*.3+mid*.10+tr*1.0+fine*.16+sand*.42-straw*.55
save16('tex/pl_h.png',n01(H,4.5))
c0=np.array([.33,.245,.172],np.float32); c1=np.array([.47,.365,.268],np.float32)
t=np.clip(.5+big*.13+mid*.10+tr*.10+fine*.06+sand*.05-.05,0,1)
C=lerp(c0[None,None],c1[None,None],t)
C=lerp(C,np.array([.62,.50,.34],np.float32),np.clip(straw*.75,0,1))
savec('tex/pl_c.png',C)   # linear値
# --- モルタル/躯体
big=spec(N,N,2.8,11,2); mid=spec(N,N,2.,12,10); fine=spec(N,N,1.,13,200)
tr=trowel(N,N,500,14,(500,1600),(120,320),.6)
crack=np.zeros((N,N),np.float32)
for i in range(7):
    p=rng.uniform(0,N,2); a=rng.uniform(0,6.28); pts=[p.copy()]
    for s in range(rng.integers(60,200)): a+=rng.normal(0,.35); p=p+np.array([np.cos(a),np.sin(a)])*9; pts.append(p.copy())
    cv2.polylines(crack,[(np.array(pts)*8).astype(np.int32)],False,1.,1,cv2.LINE_AA,3)
pin=(spec(N,N,.6,15,150)>3.1).astype(np.float32); pin=cv2.GaussianBlur(cv2.dilate(pin,np.ones((3,3))),(0,0),1.2)
H=big*.4+mid*.25+tr*.9+fine*.22-crack*1.3-pin*2.2
save16('tex/mo_h.png',n01(H,4.5))
drip=spec(N,N,2.4,16,3,ax=.6,ay=5.)
t=np.clip(.5+big*.20+mid*.13+drip*.12+fine*.06+tr*.08,0,1)
C=lerp(np.array([.155,.155,.152],np.float32)[None,None],np.array([.36,.355,.345],np.float32)[None,None],t)
C*= (1-.55*np.clip(crack,0,1)-.5*np.clip(pin,0,1))[...,None]
savec('tex/mo_c.png',C)
# --- 石（炭色・細かな孔・のみ目）4096=3m
big=spec(N,N,2.6,21,3); mid=spec(N,N,1.8,22,20); fine=spec(N,N,.7,23,300)
pn=spec(N,N,1.5,24,90); pits=np.clip((pn-1.55)*2,0,1); pn2=spec(N,N,1.2,25,260); pits=np.maximum(pits,np.clip((pn2-2.0)*2,0,1)*.7)
H=big*.5+mid*.45+fine*.28-pits*2.6
save16('tex/st_h.png',n01(H,4.5))
t=np.clip(.45+big*.13+mid*.13+fine*.09,0,1)
C=lerp(np.array([.040,.038,.036],np.float32)[None,None],np.array([.135,.128,.118],np.float32)[None,None],t)
sp=np.clip((spec(N,N,.3,26,400)-2.2),0,1); C=lerp(C,np.array([.30,.28,.25],np.float32),sp*.6); C*=(1-.6*pits)[...,None]
savec('tex/st_c.png',C); save16('tex/st_r.png',np.clip(.55+mid*.06+fine*.05+pits*.3,0,1))
# --- 木：板8枚分を縦に並べる（横=長さ4m 4096, 縦=8枚×256）
rows=[];hs=[]
for b in range(12):
    r=np.random.default_rng(100+b); L=4096;Wd=340
    yy=np.linspace(-1,1,Wd)[:,None].astype(np.float32); xx=np.linspace(0,1,L)[None].astype(np.float32)
    x0=r.uniform(-.9,.9); wob=spec(Wd,L,3.,200+b,1,ax=6*Wd/L*4,ay=1.)*.05
    dep=.55+.35*np.interp(xx[0],np.linspace(0,1,7),r.uniform(-1,1,7))[None]
    ring=np.sqrt((yy-x0+wob)**2*1.0+dep**2)*r.uniform(16,26)
    fr=ring%1.; late=np.clip((fr-.45)/.5,0,1)**2.2*(1-np.clip((fr-.95)/.05,0,1))
    fib=ndi.gaussian_filter(r.standard_normal((Wd,L)).astype(np.float32),(.6,45)); fib/=fib.std()
    ton=r.uniform(-.12,.12)
    v=.55-late*.42+fib*.075+ton+spec(Wd,L,2.6,300+b,1,ax=2,ay=1)*.03
    rows.append(v);hs.append(.6-late*.18+fib*.07)
V=np.clip(np.concatenate(rows),0,1);Hh=np.concatenate(hs)
C=lerp(np.array([.095,.050,.027],np.float32)[None,None],np.array([.37,.225,.128],np.float32)[None,None],V)
savec('tex/wd_c.png',C); save16('tex/wd_h.png',Hh)
for n in ['pl','mo','st','wd']:
    im=cv2.imread(f'tex/{n}_c.png',-1)[:1200,:1200]; print(n,im.shape); cv2.imwrite(f'out/t_{n}.jpg',(np.clip(im/65535.,0,1)**(1/2.2)*255).astype(np.uint8))
im=np.hstack([cv2.resize(cv2.imread(f'out/t_{n}.jpg'),(700,700)) for n in ['pl','mo','st','wd']]); cv2.imwrite('out/t.jpg',im)
