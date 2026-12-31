# 墨のことばと、富士にしみる藍。R=しみる順番 G=濃さ（藍）／ことばは別の絵
import numpy as np,cv2
from playwright.sync_api import sync_playwright
exec(open('/root/nenga/geo.py').read().split("if __name__")[0])
FW=float(__import__('os').environ.get('FW','.88')); K=880; HH=int(5*K); WW=int(2.2*K); Y,X=np.mgrid[0:HH,0:WW].astype(np.float32); x=X/K-1.1; v=5-Y/K       # 上が奥
def pm(P):
    m=np.zeros((HH,WW),np.uint8); q=np.array(P.buffer(.006).exterior.coords); cv2.fillPoly(m,[np.stack([(q[:,0]+1.1)*K,(5-q[:,1])*K],1).round().astype(np.int32)],1); return m.astype(np.float32)
def nz(f,s):
    r=np.random.default_rng(s).standard_normal((int(f*5),int(f*2.2))).astype(np.float32); return cv2.resize(r,(WW,HH),interpolation=cv2.INTER_CUBIC)
n=nz(9,1)*.5+nz(24,2)*.3+nz(70,3)*.2
h=v-VF; dx=x-PK[0]; r=np.hypot(dx,1.02-h)+1e-6; an=np.arctan2(dx,1.02-h)
rid=np.interp(an,RID,np.arange(len(RID))); saw=np.abs((rid%1)-.5)*2        # 0..1（ひだの谷と山）
line=.40+.115*saw+.05*np.sin(an*9+1)+.018*n       # 雪の下がる線：頂からの距離
d=r-line
den=np.clip(d/.045,0,1); den=den*den*(3-2*den)*np.clip(1.0-(r-.45)/.78,0,1)**1.15*(1+.10*n); mF=pm(fF)
arr=np.clip(.36+.64*np.clip((r-.38)/.9+.05*n,0,1),0,1); G=den*mF; R=arr*mF                # 雪の線からすそへ、にじみ下りる
for vh,p,a,sh in((VB,hillB,.80,.30),(VA,hillA,.62,.24)):
    q=np.array(p); top=np.interp(x[0],q[:,0],q[:,1],left=0,right=0).astype(np.float32)[None]; hh=v-vh; m=pm(fB if vh==VB else fA)>0; u=np.clip((top-hh)/sh,0,1); G=np.where(m,a*(1-u)**1.5*(1+.10*n),G); R=np.where(m,np.clip((.13 if vh==VB else .02)+u*.12+.01*n,0,1),R)
# ひつじの顔と足に、うすい藍
from sheep import HEAD,LG,CUR; from sheep import SC; hx=(x-SX)/SC; hh=(v-VS)/SC; mS=pm(fS)
def pl(P): return pm(affinity.translate(affinity.scale(P,SC,SC,origin=(0,0)),SX,VS))
fc=pl(Polygon(HEAD).buffer(0)); g1=FW*np.clip((-.085-hx)/.10,0,1)**.8; g2=FW*np.clip((.085-hh)/.05,0,1)
G=np.where(mS>0,np.maximum(fc*g1,(hh<.10)*g2)*(1+.08*n),G); R=np.where(mS>0,.30+.02*n,R)
cv2.imwrite('tex/ink.png',(np.stack([np.zeros_like(R),np.clip(G,0,1),np.clip(R,0,1)],-1)*65535).astype(np.uint16))
# ことば
html='''<meta charset=utf-8><style>@import url("/root/nenga/font/node_modules/@fontsource/shippori-mincho/600.css");@import url("/root/nenga/font/node_modules/@fontsource/shippori-mincho/500.css");
body{margin:0;background:#fff;width:3000px;height:3000px;position:relative;overflow:hidden}div{position:absolute;right:150px;top:110px;writing-mode:vertical-rl;font:600 430px/1.62 "Shippori Mincho";letter-spacing:.19em;color:#000}</style><div>あけまして<br>おめでとう<br>ございます</div>'''
open('txt3.html','w').write(html)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={"width":3000,"height":3000});g.goto("file:///root/nenga/txt3.html");g.wait_for_timeout(1500);print(g.evaluate("(()=>{const r=document.querySelector('div').getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]})()"));g.screenshot(path="tex/t0.png")
m=1-cv2.imread('tex/t0.png',0).astype(np.float32)/255; S=3000
dt=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); Y,X=np.mgrid[0:S,0:S].astype(np.float32)
nn=cv2.resize(np.random.default_rng(4).standard_normal((300,300)).astype(np.float32),(S,S),interpolation=cv2.INTER_CUBIC)
ys,xs=np.where(m>.5); u=(xs.max()-X)/(xs.max()-xs.min()); w=(Y-ys.min())/(ys.max()-ys.min()); col=np.clip(np.floor(u*3),0,2)
order=(col+np.clip(w,0,1)*.9)/3                          # 右の行から、上から下へ
ar=np.clip(order*.80+.13*(1-np.clip(dt/22,0,1))+.02*nn,0,1); m2=cv2.GaussianBlur(m,(0,0),1.2)
dens=np.clip(m2*(1.03+.03*nn),0,1)
arb=cv2.dilate(ar*(m>.5),np.ones((9,9)));ar=np.where(m>.5,ar,arb)
cv2.imwrite('tex/txt.png',(np.stack([np.zeros_like(ar),dens,np.clip(ar,0,1)],-1)*65535).astype(np.uint16)); print(xs.min(),xs.max(),ys.min(),ys.max())
# 金の切箔：B=金
S=4096; g=np.zeros((S,S),np.uint8); rg=np.random.default_rng(9)
def fl(n,a,b,dens):
    for _ in range(n):
        s=rg.uniform(a,b)*S/2.1; x0,y0=rg.uniform(0,S,2)
        if rg.random()>dens(x0/S*2.1-1.05,(1-y0/S)*2.1): continue
        t=rg.uniform(0,np.pi); k=rg.integers(4,6); q=np.array([[np.cos(t+j*2*np.pi/k)*s*rg.uniform(.6,1),np.sin(t+j*2*np.pi/k)*s*rg.uniform(.6,1)] for j in range(k)])+[x0,y0]; cv2.fillPoly(g,[(q*16).astype(np.int32)],int(rg.uniform(150,255)),cv2.LINE_AA,4)
def dn(x,h):       # 霞のあたりと、右上のすみに多く
    t=(x>.12 or h<.92); a=np.exp(-((h-.85)/.15)**2)*(.35+.65*abs(x)**1.0)+.9*np.exp(-((h-1.80)/.14)**2)*np.clip((x-.3)/.6,0,1); return a*t
fl(1500,.0035,.010,dn); fl(700,.010,.024,lambda x,h:dn(x,h)**1.4); fl(9000,.0009,.0028,dn); cv2.imwrite('tex/gold.png',g)
