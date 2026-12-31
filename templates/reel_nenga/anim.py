# 動きの表と、平らな紙 → 立ち上がった紙 への写し
import numpy as np, math, pickle
FPS=30; VW=2.78; VD,VA,VB,VF=.98,1.14,1.62,2.22; SUN=(.50,VW+1.37,.245); PKX=-.10
ss=lambda a,b,x:(lambda u:u*u*(3-2*u))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def spring(t,f=3.1,z=.20):      # 0→1。少し行きすぎて、ふるえて止まる
    t=np.maximum(np.asarray(t,float),0); w=2*np.pi*f; wd=w*math.sqrt(1-z*z); return 1-np.exp(-z*w*t)*(np.cos(wd*t)+z*w/wd*np.sin(wd*t))
#      ふちが起きる秒, 立ち上がる秒, 最後の角度, はやさ, 上の遅れ
FD={'A':(.00,.30,86,2.4,.070),'B':(.46,.86,87,2.4,.080),'F':(1.30,1.78,86,1.75,.125),'W':(2.30,2.86,86,1.25,.15),
    'd0':(4.42,4.74,84,2.7,.05),'d1':(4.50,4.86,84,2.7,.05),'d2':(4.58,4.98,84,2.7,.05),'d3':(4.66,5.10,84,2.7,.05)}
CL={'c1':(3.42,72),'c2':(3.58,74),'c3':(3.74,70)}; SF=3.86        # 霞がひらく秒・角度／日が裏返る秒
def ang(k,t):       # 折り目の角度（ラジアン）
    a,b,e,f,_=FD[k]; pre=ss(a,b+.10,t)*(.10 if k!='W' else .07); return math.radians(e)*(pre+(1-(.10 if k!='W' else .07))*spring(t-b,f,.23 if k!='W' else .46)*ss(b-.02,b+.09,t))
def curve(k,h,H,t,rc=.012):     # 折り線からの長さ h → (前へ, 上へ, 角度)
    g=np.unique(np.concatenate([np.linspace(0,.03,16),np.linspace(.03,H*1.03+.03,50)])); lag=FD[k][4]
    p=np.array([ang(k,t-lag*min(u/H,1.)**1.4) for u in g]); p=p*ss(-.002,rc,g)
    if k!='W': p=p+math.radians(3.0)*np.sin(np.clip(g/H,0,1)*np.pi)*np.sin(p)        # 紙の張り（わずかな反り）
    else: p=p+math.radians(3.5)*(np.clip(g/H,0,1)-.5)*np.sin(p)
    d=np.diff(g); m=(p[1:]+p[:-1])/2; Y=np.concatenate([[0],np.cumsum(np.cos(m)*d)]); Z=np.concatenate([[0],np.cumsum(np.sin(m)*d)])
    h2=np.clip(h,g[0],g[-1]); return np.interp(h2,g,Y)+np.where(h<0,h,0),np.interp(h2,g,Z),np.interp(h2,g,p)
def lumps(x,v,s=0):      # 紙のごくゆるい起伏
    return (np.sin(x*2.3+v*1.1+1.3+s)*np.cos(v*1.9-x*.7+s)+.6*np.sin(x*4.7-v*3.1+.4+s)*np.sin(v*5.3+x*1.7+s*2))*.5
RID=np.radians([-62,-50,-40,-31,-22,-13.5,-5,4,13,22,31,41,51,62])
def pleat(x,h,t):        # 富士のひだ
    dx=x-PKX; dy=1.02-h; an=np.arctan2(dx,dy); r=np.hypot(dx,dy); tri=np.interp(an,RID,[(-1)**i for i in range(len(RID))],left=0,right=0)
    e=np.clip((np.radians(66)-np.abs(an))/np.radians(16),0,1)
    return tri*.030*np.clip(r/.55,.10,1)*e*ss(0,.16,h)*float(ss(.25,1.0,spring(t-1.83,1.7,.34)))
def fmap(x,v,n):         # 机の上の紙
    z=.006+.007*(1+lumps(x,v)); e=np.minimum(1.05-np.abs(x),v); 
    c=np.clip((x-.55)/.5,0,1)**2*np.clip((.62-v)/.38,0,1)**2; z=z+.09*c; c=np.clip((-x-.72)/.33,0,1)**2*np.clip((.50-v)/.26,0,1)**2; z=z+.035*c
    f=1-ss(0,.10,VW-v); return np.stack([x,v-VW,z*(1-0*f)+n],-1)
def zf(x,v): return fmap(x,v,0*x)[...,2]
def wmap(x,h,n,t):
    Y,Z,p=curve('W',h,2.08,t); m=n+.011*lumps(x,h*1.0+7,2)*ss(0,.4,h)+.020*(x/1.05)**2*ss(0,.8,h)*np.sin(p)      # 左右のふちが、わずかに手前へ
    return np.stack([x,Y-m*np.sin(p),Z+m*np.cos(p)+zf(x,np.full_like(x,VW))],-1)
def world(k,q,t):        # q=(x,v,n)
    x,v,n=q[:,0],q[:,1],q[:,2]
    if k[0]=='f' or k[0]=='i': return fmap(x,v,n)
    if k=='wall': return wmap(x,v-VW,n,t)
    if k[0]=='S': return shmap(k,q,t)
    if k in('A','B','F'):
        vh={'A':VA,'B':VB,'F':VF}[k]; h=v-vh; H={'A':.33,'B':.46,'F':.97}[k]; Y,Z,p=curve(k,h,H,t); m=n+.006*lumps(x*1.4,h*1.5,3+vh)*ss(0,.2,h)
        if k=='F': m=m+pleat(x,h,t)
        return np.stack([x,vh-VW+Y-m*np.sin(p),Z+m*np.cos(p)+zf(x,np.full_like(x,vh))+(zf(x,v)-zf(x,np.full_like(x,vh)))*np.cos(p)],-1)
    if k[0]=='d':
        h=VD-v; Y,Z,p=curve(k,h,.44,t); m=n+.003*lumps(x*2,h*2,int(k[1])); return np.stack([x,VD-VW-Y+m*np.sin(p),Z+m*np.cos(p)+zf(x,np.full_like(x,VD))+(zf(x,v)-zf(x,np.full_like(x,VD)))*np.cos(p)],-1)
    if k[0]=='c':        # 霞は、根もとで一段ふくらんで、前へ浮く
        x0=.95*(-1 if k=='c1' else 1); s=1 if k=='c1' else -1; a=(x-x0)*s; ts,e=CL[k]; g=np.concatenate([np.linspace(-.02,.13,76),np.linspace(.14,.80,40)]); ST=.100
        p0=math.radians(e)*float(spring(t-ts,2.0,.26)*ss(0,.08,t-ts)); tip=math.radians(5)*float(spring(t-ts-.07,2.3,.22)*ss(0,.08,t-ts-.07))
        p=p0*ss(-.002,.010,g)*(1-ss(ST-.006,ST+.006,g))-tip*ss(ST-.006,ST+.006,g)*0+tip*ss(ST,.7,g); d=np.diff(g); m=(p[1:]+p[:-1])/2
        X=np.concatenate([[0],np.cumsum(np.cos(m)*d)])-.02; N=np.concatenate([[0],np.cumsum(np.sin(m)*d)]); ph=np.interp(a,g,p); return wmap(x0+s*(np.interp(a,g,X)-n*np.sin(ph)),v-VW,np.interp(a,g,N)+n*np.cos(ph),t)
    if k=='sun':
        a=x-SUN[0]; psi=math.pi*float(1-np.exp(-0))*0+sunang(t); tw=1.0
        return wmap(SUN[0]+a*np.cos(psi)-n*np.sin(psi),v-VW,a*np.sin(psi)+n*np.cos(psi)+.010*np.sin(psi/2)**2,t)
from sheep import SX,SH0,SHH,dome
VS=VB+SH0; ST0=4.22                # ひつじが起きる秒
def shang(t): # ひつじの角度：丘が立つあいだは、丘のうしろへ垂れて待つ（前からは見えない） → ぱたっと起きて、少しゆれる
    zh=float(world('B',np.array([[SX,VS,0.]]),t)[0,2]); r=-math.asin(min(max((zh-.03)/.36,0),math.sin(math.radians(46)))); return r+(math.radians(87)-r)*float(spring(t-ST0,2.0,.46)*ss(-.01,.07,t-ST0))
def shgrow(t): return .05+.95*float(spring(t-ST0-.05,2.0,.42)*ss(0,.10,t-ST0-.05))       # 毛の渦が、起きながらふくらむ
def shmap(k,q,t):
    x,v,n=q[:,0],q[:,1],q[:,2]; h=v-VS; b=world('B',np.stack([x,np.full_like(x,VS),0*x],1),t); pb=float(curve('B',np.array([SH0]),.46,t)[2][0])
    g=np.concatenate([np.linspace(0,.02,14),np.linspace(.025,.38,40)]); p=np.array([shang(t-.045*min(u/SHH,1.)**1.4) for u in g]); p=pb+(p-pb)*ss(-.001,.008,g); p=p+math.radians(4)*np.sin(np.clip(g/SHH,0,1)*np.pi)*np.sin(p)
    d=np.diff(g); m=(p[1:]+p[:-1])/2; Y=np.concatenate([[0],np.cumsum(np.cos(m)*d)]); Z=np.concatenate([[0],np.cumsum(np.sin(m)*d)]); hh=np.clip(h,0,.38); ph=np.interp(hh,g,p); gr=shgrow(t)
    N=n*(gr if k!='S' else 1)+(dome(x-SX,h)*ss(.02,.07,h)*gr)+(.0006 if k!='S' else 0)
    return b+np.stack([0*x,np.interp(hh,g,Y)-N*np.sin(ph),np.interp(hh,g,Z)+N*np.cos(ph)],-1)
def sunang(t): return math.pi*float(spring(t-SF,1.10,.42)*ss(0,.12,t-SF))
def sm(t,T,Vv):      # なめらかな補間（単調3次）
    T=np.array(T,float); Vv=np.array(Vv,float); h=np.diff(T); d=np.diff(Vv)/h; m=np.zeros(len(T))
    for i in range(1,len(T)-1): m[i]=0 if d[i-1]*d[i]<=0 else (h[i-1]+h[i])*3/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    m[0]=d[0]; t=min(max(t,T[0]),T[-1]); i=min(np.searchsorted(T,t,'right')-1,len(h)-1); s=(t-T[i])/h[i]
    return (2*s**3-3*s*s+1)*Vv[i]+(s**3-2*s*s+s)*h[i]*m[i]+(-2*s**3+3*s*s)*Vv[i+1]+(s**3-s*s)*h[i]*m[i+1]
#      秒,  カメラ x,y,z / 見る点 x,y,z / mm / ピント(y)/ F
CK=[(0.0, -.62,-2.55,.66,  -.42,-1.58,.0, 50, -1.60, 9.),
    (0.45,-.62,-2.66,.60,  -.38,-1.56,.03, 50, -1.60, 9.),
    (1.4, -.44,-3.75,.98, -.14,-1.10,.20, 51, -1.10, 9.),
    (2.35,-.22,-5.6,1.72, -.05,-.66,.46, 55, -.60, 11.),
    (3.75, -.02,-11.0,3.90,  .0,-.86,.42, 78, -.40, 15.),
    (5.2,  .0,-12.3,4.44,  .0,-.86,.42, 85, -.40, 15.),
    (9.6,  .0,-12.05,4.35,  .0,-.86,.42, 85, -.40, 15.)]
SK=[(0,-64,13),(1.5,-60,16),(4,-55,21),(9.6,-45,28)]       # 日の向き（左手前）と高さ
def camv(t): T=[c[0] for c in CK]; return [sm(t,T,[c[i] for c in CK]) for i in range(1,10)]
def sunv(t): T=[c[0] for c in SK]; return sm(t,T,[c[1] for c in SK]),sm(t,T,[c[2] for c in SK])
