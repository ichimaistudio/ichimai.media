# 床板の木目（彫った深さに合わせて年輪が輪になって見える）と、土壁の色・ざらつき・わら
import numpy as np,cv2,time
from geo import *
t0=time.time();ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
R=.00065;xs=np.arange(X0,X1,R,dtype=np.float32);ys=np.arange(Y0,Y1,R,dtype=np.float32);print(len(xs),len(ys))
C=np.empty((len(ys),len(xs),3),np.uint8);BH=np.empty((len(ys),len(xs)),np.uint8);RG=np.empty_like(BH)
for a in range(0,len(ys),400):
    y=ys[a:a+400][:,None];x=xs[None,:];z=floor_h(x,y);pl=np.floor(y/PW);v=y-pl*PW
    k1,k2,k3=h2(pl,0,21.),h2(pl,0,22.),h2(pl,0,23.)
    u=x+k1*50
    cx=PW*(.15+.7*k2)+.018*vn(u*.9,pl*7.)+.007*vn(u*3.1,pl*3.)      # 年輪の中心
    dy=v-cx;dz=(z*2.0)+.030+.05*k3+.006*vn(u*1.3,pl*5+3)
    r=np.sqrt(dy*dy+dz*dz)+.0011*vn(u*2.6,v*26)+.0004*vn(u*9,v*110)
    q=r/(.0046+.0026*k3)+.8*vn(r*70,pl*1.);id=np.floor(q);f=q-id;j=h2(id,pl,24.)
    early=1-ss(.02,.38+.2*j,f)                                   # 栗は春の材に太い穴の帯
    fib=vn(u*38,v*1500)*.55+vn(u*15,v*520)*.45;po=ss(.18,.72,vn(u*85,v*1900+3))*early
    ray=vn(u*120,v*240)
    big=fb(u*1.7,v*7+pl*3,3)
    b=np.array([.285,.172,.095],np.float32);d=np.array([.090,.044,.022],np.float32)
    m=np.clip(.05+.85*early*(.6+.6*j)+.14*fib,0,1)[...,None]
    c=(b*(1-m)+d*m)*(1+.24*fib+.30*big+.05*ray)[...,None]*(1-.62*po)[...,None]*(.62+.80*h2(pl,0,25.))[...,None]
    # 彫りの山は、すれて少し明るい。谷には色が残る
    c=c*(.80+.55*ss(-.0022,.0016,z))[...,None]
    e=np.minimum(v,PW-v);c=c*(1-.85*np.exp(-(e/.0028)**2))[...,None]
    C[a:a+400]=(np.clip(c,0,1)**(1/2.2)*255+.5).astype(np.uint8)
    BH[a:a+400]=np.clip((.5+.13*fib-.42*po-.10*early+.05*ray)*255,0,255).astype(np.uint8)
    RG[a:a+400]=np.clip((.42+.16*early+.12*fib+.18*big-.15*ss(-.0018,.0018,z))*255,0,255).astype(np.uint8)
cv2.imwrite('tex/fl_c.png',C[::-1,:,::-1],[16,1]);cv2.imwrite('tex/fl_h.png',BH[::-1],[16,1]);cv2.imwrite('tex/fl_r.png',RG[::-1],[16,1]);print('floor',time.time()-t0)
R=.0007;S0,S1,Z0,Z1=-.45,4.2,-.02,2.75;s=np.arange(S0,S1,R,dtype=np.float32)[None];z=np.arange(Z0,Z1,R,dtype=np.float32)[:,None];H_,W_=z.size,s.size;print(W_,H_)
g=np.random.default_rng(3)
sand=cv2.GaussianBlur(g.standard_normal((H_,W_)).astype(np.float32),(0,0),.75);sand/=sand.std();s2=cv2.GaussianBlur(g.standard_normal((H_,W_)).astype(np.float32),(0,0),2.1);s2/=s2.std()
grit=np.zeros((H_,W_),np.float32);n=52000;gx=g.integers(0,W_,n);gy=g.integers(0,H_,n);gr=g.random(n)
for a,b,c in zip(gx,gy,gr):cv2.circle(grit,(int(a),int(b)),1 if c<.8 else 2,float(g.uniform(-1,1)),-1,cv2.LINE_AA)
_,D,O=wall_h(s,z)
straw=np.zeros((H_,W_),np.float32);sh=np.zeros((H_,W_),np.float32)
for k in range(9000):                                            # すさ（わら）。くしの向きにだいたい沿う
    a=g.uniform(0,W_);b=g.uniform(0,H_);L=g.uniform(8,38)*(1 if g.random()<.85 else 1.8);o=int(O[int(b),int(a)]);sx=S0+a*R;sl=(crest(max(o,0),sx+.01)-crest(max(o,0),sx-.01))/.02
    th=np.arctan(sl)+g.normal(0,.45);cu=g.normal(0,.25);p=[]
    for t in np.linspace(-.5,.5,6):p.append((a+L*t*np.cos(th)-cu*L*t*t*np.sin(th),b+L*t*np.sin(th)+cu*L*t*t*np.cos(th)))
    p=(np.array(p)*16).astype(np.int32);w=1 if g.random()<.7 else 2;cv2.polylines(straw,[p],False,float(g.uniform(.45,1)),w,cv2.LINE_AA,4)
big=fb(s*1.3,z*1.3,4);mid=fb(s*7,z*7,4);cr=np.exp(-D/.03)
v=.5*(1+.20*big+.13*mid+.075*sand+.05*s2+.10*cr-.10*np.exp(-((D%.0165)/.004)**2)+.16*grit)
cv2.imwrite('tex/wl_v.png',(np.clip(v,0,1)*255).astype(np.uint8)[::-1],[16,1]);cv2.imwrite('tex/wl_s.png',(np.clip(straw,0,1)*255).astype(np.uint8)[::-1],[16,1])
b=.5+.075*sand+.07*s2+.16*grit+.22*straw;cv2.imwrite('tex/wl_h.png',(np.clip(b,0,1)*255).astype(np.uint8)[::-1],[16,1]);print('wall',time.time()-t0)
def mesh(path,f,a,b):pass
np.savez('tex/ext.npz',fl=[X0,X1,Y0,Y1],wl=[S0,S1,Z0,Z1])
