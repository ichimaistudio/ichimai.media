# 墨つけ（ほぞ穴のまわりの線・芯の線・番付）を絵にする。白=墨。512px = 柱1本分の幅
import numpy as np,cv2
from playwright.sync_api import sync_playwright
K=512
def line(im,x0,y0,x1,y1,w,seed):
    r=np.random.default_rng(seed); n=int(np.hypot(x1-x0,y1-y0)); t=np.linspace(0,1,n); 
    k=np.interp(t*n,np.arange(0,n+60,30),r.normal(0,1,len(np.arange(0,n+60,30)))); d=np.interp(t*n,np.arange(0,n+20,7),r.uniform(.55,1,len(np.arange(0,n+20,7))))
    for i in range(n):
        x=x0+(x1-x0)*t[i]; y=y0+(y1-y0)*t[i]; cv2.circle(im,(int((x+k[i]*.5)*16),int((y+k[i]*.5)*16)),int(w*(1+.18*k[i])*16),float(d[i]),-1,cv2.LINE_AA,4)
def text(s,px,vertical=True):
    with sync_playwright() as p:
        b=p.chromium.launch(); g=b.new_page(viewport={'width':700,'height':900})
        g.set_content(f'<link href="https://fonts.googleapis.com/css2?family=Yuji+Syuku&display=swap" rel="stylesheet"><body style="margin:0;background:#000;color:#fff"><div style="font:{px}px/1.0 Yuji Syuku;writing-mode:vertical-rl;padding:40px">{s}</div>')
        g.wait_for_load_state('networkidle'); g.evaluate("document.fonts.load('40px \"Yuji Syuku\"','はい三')"); g.evaluate('document.fonts.ready'); g.wait_for_timeout(800); print(g.evaluate("[...document.fonts].filter(f=>f.status=='loaded').length")); g.screenshot(path='tex/_t.png')
    a=cv2.imread('tex/_t.png',0).astype(np.float32)/255; r=np.where(a.max(1)>.1)[0]; c=np.where(a.max(0)>.1)[0]; return a[r[0]:r[-1]+1,c[0]:c[-1]+1]
def fin(im,n):
    r=np.random.default_rng(3); h,w=im.shape; g=cv2.resize(r.random((h//3,w//2)).astype(np.float32),(w,h)); g2=cv2.GaussianBlur(r.standard_normal((h,w)).astype(np.float32),(0,0),9,None,2); g2/=g2.std()
    im=cv2.GaussianBlur(im,(0,0),1.1); im=np.clip(im*(.72+.38*g+.07*g2),0,1); cv2.imwrite(f'tex/{n}.png',(im*255).astype(np.uint8))
def stamp(im,t,cx,cy):
    h,w=t.shape; y=int(cy-h/2); x=int(cx-w/2); im[y:y+h,x:x+w]=np.maximum(im[y:y+h,x:x+w],t*.95)
# 柱の面（よこ=幅 -.5〜.5、たて= z 4〜-4）
P=np.zeros((8*K,K),np.float32); Y=lambda z:(4-z)*K; X=lambda u:(u+.5)*K
line(P,X(0),0,X(0),8*K-1,1.6,1)
for i,z in enumerate((.15,-.55)): line(P,X(-.5),Y(z),X(.5),Y(z),1.7,i+5)
for i,u in enumerate((-.28,.28)): line(P,X(u),Y(.42),X(u),Y(-.82),1.5,i+9)
stamp(P,text('は三',185),X(-.0)+K*.20,Y(-1.55)); fin(P,'ink_post')
# 梁の上の面（よこ= x 0〜8、たて= y .5〜-.5）
G=np.zeros((K,8*K),np.float32); X=lambda x:x*K; Y=lambda y:(.5-y)*K
line(G,0,Y(0),8*K-1,Y(0),1.6,21)
for i,x in enumerate((1.6,2.4)): line(G,X(x),0,X(x),K,1.5,30+i)
fin(G,'ink_top')
F=np.zeros((2*K,8*K),np.float32) # 梁の正面（x 0〜8、z .9〜-1.1）
t=text('は三',150); stamp(F,t,X(3.25),(.9+.2)*K); line(F,0,(.9+.2)*K,8*K-1,(.9+.2)*K,1.5,44) if 0 else 0
fin(F,'ink_front')
