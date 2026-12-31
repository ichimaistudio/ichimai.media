# 板の間（手斧で彫った床）と、波の形に塗った土壁。単位は m。x=右 y=奥 z=高さ。壁は x=WX、戸口は y=DY
import numpy as np
from scipy.ndimage import gaussian_filter as gf
WX=1.1;DY=4.2;PW=.235          # PW=床板1枚の幅（板は左右に長い）
X0,X1=-2.3,WX+.03;Y0,Y1=-.42,DY+.10
def h2(a,b,k):                # 整数の組 → 0〜1 の乱数
    v=np.sin(a*127.1+b*311.7+k*74.7)*43758.5453;return v-np.floor(v)
_r=np.random.default_rng(5);_T=_r.random((256,256)).astype(np.float32)
def vn(x,y):                  # なめらかな乱れ（-1〜1）
    i=np.floor(x);j=np.floor(y);f=(x-i);g=(y-j);f=f*f*f*(f*(f*6-15)+10);g=g*g*g*(g*(g*6-15)+10);i=i.astype(np.int64);j=j.astype(np.int64)
    t=lambda a,b:_T[a&255,b&255]
    return 2*((t(i,j)*(1-f)+t(i+1,j)*f)*(1-g)+(t(i,j+1)*(1-f)+t(i+1,j+1)*f)*g)-1
def fb(x,y,n=4):
    s=0;a=.5
    for k in range(n):s=s+a*vn(x*2**k+17.3*k,y*2**k+9.1*k);a*=.5
    return s
CX,CY=.088,.052               # 手斧の1打ちの大きさ（長さ・幅）
def floor_h(x,y):             # 床の高さ（板の上面を 0 とする。彫りで低くなる）
    pl=np.floor(y/PW);v=y-pl*PW
    n=np.round(PW/CY);cy=PW/n
    x=x+pl*.37; wx=x+.016*vn(x*5,y*9)
    j0=np.floor(v/cy);z=np.full(np.broadcast(x,y).shape,9.,np.float32)
    for dj in(-1,0,1):
        j=j0+dj;sh=h2(j,pl,1.)*CX;i0=np.floor((wx+sh)/CX)
        for di in(-1,0,1):
            i=i0+di;a=h2(i,j+pl*31,2.);b=h2(i,j+pl*31,3.);c=h2(i,j+pl*31,4.)
            px=(i+.5+.62*(a-.5))*CX-sh;py=(j+.5+.46*(b-.5))*cy
            dx=(wx-px)/CX;dy=(v-py)/cy
            q=(.0074*dx*dx+.0084*dy*dy)*(.75+.5*c)-.0013*c+.0018*dx*(b-.5)
            z=np.minimum(z,q)
    # 板のへり：ほんの少し丸い
    e=np.minimum(v,PW-v);z=z-.0060*np.exp(-(e/.0026)**2)-.0008*np.exp(-(e/.006)**2)-.0022*(h2(pl,0*pl,8.))
    return (z+.0009*vn(x*2.2,y*3.1)-.002).astype(np.float32)
# 壁：波の山を上から順に重ねる
NW=13
def crest(i,s):
    a=h2(i,0,11.);b=h2(i,0,12.);c=h2(i,0,13.);L=.62+.75*a;ph=b*6.28;A=(.030+.062*c)*(.7+.5*a)
    q=s*6.283/L+ph+.85*np.sin(s*1.9+i*1.7);u=np.sin(q+.42*np.sin(q+.6));u=np.sign(u)*np.abs(u)**.9
    return 2.62-.205*i+A*u*(.72+.45*np.sin(s*1.35+i*2.4))+.018*np.sin(s*5.1+i*2.2)
def wall_h(s,z):              # 部屋へ出る高さ（m）
    H=np.zeros(np.broadcast(s,z).shape,np.float32);D=np.full(H.shape,.5,np.float32);O=np.full(H.shape,-1,np.float32)
    for i in range(NW):
        c=crest(i,s);sl=(crest(i,s+.004)-crest(i,s-.004))/.008;d=(c-z)/np.sqrt(1+.75*sl*sl);m=d>0
        D=np.where(m,d,D);O=np.where(m,i,O)
    wob=.0030*vn(s*7+O*3.3,z*7)+.0010*vn(s*31,z*31)
    P=.0165;t=(D+wob)/P;r=np.abs(np.sin(np.pi*t))            # くしの山
    amp=.0043*(.72+.5*vn(s*3.1+O,z*3.1+5))*(1-np.exp(-D/.010))*(.35+.65*np.exp(-D/.16))
    H=.0118*np.exp(-D/.085)+.0016*np.exp(-(D/.012)**2)+amp*(r**.75-.5)
    H=H+.0075*np.sin(s*7.3+z*2.6+1.2*np.sin(s*1.9+z*3))+.0045*fb(s*2.1,z*2.1,3)
    H=H+.00055*fb(s*42,z*42,3)
    return H.astype(np.float32),D.astype(np.float32),O.astype(np.float32)

def wall_grid(s0,s1,z0,z1,st):                       # 細かく作ってから、ごく少しならす（影のふちが点々にならない）
    s=np.arange(s0,s1,st/2);z=np.arange(z0,z1,st/2);H=np.concatenate([wall_h(*np.meshgrid(s,z[a:a+300]))[0] for a in range(0,len(z),300)]);H=gf(H,2.1)[::2,::2];a,b=np.meshgrid(s[::2],z[::2]);return a,b,H
