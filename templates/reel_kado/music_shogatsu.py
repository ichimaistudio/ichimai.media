# 年末年始の音（すべて計算で作る。サンプル音源・既存の曲は使わない）
import numpy as np, sys
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; DUR=11.2; N=int(SR*DUR); TAIL=SR*3
rng=np.random.default_rng(11)
dry=np.zeros((N+TAIL,2)); wet=np.zeros((N+TAIL,2))
f0=lambda m:440*2**((m-69)/12)
def put(x,t,g=1.,pan=0.,rev=.3):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N+TAIL-i); l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4)
    s=np.stack([x[:n]*l,x[:n]*r],1)*g; dry[i:i+n]+=s; wet[i:i+n]+=s*rev
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a,o=2): return sosfilt(butter(o,a,'low',fs=SR,output='sos'),x)
def hp(x,a,o=2): return sosfilt(butter(o,a,'high',fs=SR,output='sos'),x)
def koto(m,ln=2.6,vel=1.,bright=.55):
    f=f0(m); n=int(SR*ln); p=SR/f; D=int(p-.5); fr=p-.5-D
    ex=rng.uniform(-1,1,D); ex=lfilter([bright],[1,-(1-bright)],ex); ex-=ex.mean()
    k=max(1,int(D*.13)); ex=ex-np.roll(ex,k)                     # 爪ではじく位置
    x=np.zeros(n); x[:D]=ex
    g=10**(-3/(f*(.9+2.6*(220/f)**.45)))                         # 高い音ほど早く消える
    # y[n]=x[n]+g*(.5+.5z^-1 の間を補間)
    a=np.zeros(D+3); a[0]=1; s=.5
    c0=(1-fr)*(1-s); c1=fr*(1-s)+(1-fr)*s; c2=fr*s
    a[D]-=g*c0; a[D+1]-=g*c1; a[D+2]-=g*c2
    y=lfilter([1.],a,x)
    body=.55*bp(y,180,420)+.45*bp(y,700,1500)
    click=hp(rng.normal(0,1,int(.012*SR))*np.exp(-np.arange(int(.012*SR))/(.0022*SR)),2500)*.10
    y=y+.7*body; y[:len(click)]+=click
    y*=np.minimum(1,np.arange(n)/(SR*.0012)); y[-2000:]*=np.linspace(1,0,2000)
    return y/np.max(np.abs(y))*vel
def taiko(f=62,ln=1.5,vel=1.,slap=.35):
    n=int(ln*SR); t=np.arange(n)/SR
    ph=2*np.pi*np.cumsum(f*(1+.55*np.exp(-t*34)))/SR
    y=np.sin(ph)*np.exp(-t*4.6)+.45*np.sin(ph*1.59)*np.exp(-t*8)+.25*np.sin(ph*2.14)*np.exp(-t*12)
    nz=lp(rng.normal(0,1,n),1400)*np.exp(-t*46)*slap*2.2
    y=(y+nz)*np.minimum(1,t/.0015); y=y+.55*bp(y+rng.normal(0,.25,n)*np.exp(-t*30),170,520)+.30*np.sin(2*np.pi*f*3.1*t)*np.exp(-t*15)
    return np.tanh(y*1.25)*vel
def hyoshigi(vel=1.):
    n=int(.32*SR); t=np.arange(n)/SR
    y=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in [(1180,1,42),(2310,.7,60),(3420,.35,80),(5100,.2,120)])
    return (y+hp(rng.normal(0,1,n),3000)*np.exp(-t*500)*.5)*vel*.5
def bell(f=104,ln=7.,vel=1.):   # 除夜の鐘
    n=int(ln*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for r,a,d in [(1,.55,.42),(1.006,.45,.40),(1.98,.85,.60),(2.0,.6,.62),(2.72,.75,.85),(3.05,.5,1.1),(4.12,.42,1.6),(5.4,.28,2.5),(6.8,.18,3.6),(8.3,.11,5)]:
        y+=a*np.sin(2*np.pi*f*r*t+rng.uniform(0,6))*np.exp(-t*d)
    hit=lp(rng.normal(0,1,n),900)*np.exp(-t*30)*.9
    y=(y+hit)*np.minimum(1,t/.004); return y/np.max(np.abs(y))*vel
def suzu(vel=1.,ln=.55,grains=22,spread=.16):
    n=int(ln*SR); y=np.zeros(n)
    for _ in range(grains):
        s=abs(rng.normal(0,spread*.5)); i=int(s*SR); m=n-i
        if m<200: continue
        t=np.arange(m)/SR; f=rng.uniform(4200,8200)
        y[i:]+=rng.uniform(.3,1)*(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.47*t))*np.exp(-t*rng.uniform(14,26))
    return y/np.max(np.abs(y))*vel
def sho(ms,ln,vel,att=.8,rel=.9):   # 笙のようなやわらかい和音
    n=int(ln*SR); t=np.arange(n)/SR; y=np.zeros((n))
    for m in ms:
        f=f0(m)*(1+rng.uniform(-.0008,.0008)); v=1+.10*np.sin(2*np.pi*rng.uniform(.25,.5)*t+rng.uniform(0,6))
        y+=v*sum(np.sin(2*np.pi*f*k*t+rng.uniform(0,6))/k**1.25 for k in range(1,7) if f*k<15000)
    e=np.clip(t/att,0,1)**1.4*np.clip((ln-t)/rel,0,1)**1.2
    y=lp(y,5200)*e; return y/np.max(np.abs(y))*vel
def fue(notes,vel):               # 篠笛。notes=[(開始,長さ,音)]
    end=max(s+l for s,l,_ in notes)+.2; n=int(end*SR); fr=np.zeros(n); am=np.zeros(n); t=np.arange(n)/SR
    for s,l,m in notes:
        a,b=int(s*SR),min(n,int((s+l)*SR)); k=np.arange(b-a)/SR
        fr[a:b]=f0(m)*(1-.035*np.exp(-k*38)); am[a:b]=np.minimum(1,k/.035)*np.minimum(1,(l-k)/.06)
    fr[fr==0]=f0(notes[-1][2]); fr=lp(fr-fr[0],40)+fr[0]; am=lp(am,30)
    fr*=1+.0065*np.sin(2*np.pi*5.4*t)*np.clip((t%.75)/.35,0,1)
    ph=2*np.pi*np.cumsum(fr)/SR
    y=np.sin(ph)+.28*np.sin(2*ph)+.10*np.sin(3*ph)+.04*np.sin(4*ph)
    br=bp(rng.normal(0,1,n),1800,5200)*.10
    return (y+br)*am*vel*.6

# ── 大晦日の夕方（0〜2.1秒）：静かな琴
for t,m,v in [(.00,50,.62),(.03,57,.5),(.06,62,.66),(.48,69,.62),(.80,71,.50),(1.12,69,.60),(1.52,66,.62),(1.84,64,.45)]: put(koto(m,3.2,v,.50),t,1.18,(m-62)/40,.42)
put(sho([62,69,74],3.4,.12,.4,1.6),.0,1,0,.6)
# のれんが上がる：拍子木 3つ
for i,t in enumerate([2.12,2.25,2.38]): put(hyoshigi(.62+.14*i),t,.80,.35-.35*i,.55)
# 灯りが消える：除夜の鐘
put(bell(123.5,7.5,1.),2.96,.50,-.05,.55)
# ── 雪の夜（3.6〜6.4秒）：遠い琴の粒
for t,m,v in [(4.02,81,.34),(4.42,78,.28),(4.86,74,.36),(5.30,76,.30),(5.74,69,.36)]: put(koto(m,2.8,v,.42),t,1.25,(m-74)/14,.80)
# ── 初日の出（6.45〜）：琴のかけ上がり＋太鼓がふくらむ
run=[50,54,57,59,62,64,66,69,71,74,76,78,81,83,86]
for i,m in enumerate(run): put(koto(m,2.2,.34+.034*i,.5+.012*i),6.42+.74*(i/len(run))**.88,.50,-.6+1.2*i/len(run),.40)
for i,t in enumerate(np.arange(6.45,7.16,.118)): put(taiko(92,.5,.10+.055*i,.25),t,.55,.15,.25)
put(sho([69,71,74,76,78,81],5.0,.13,.9,1.3),6.5,1,0,.55)
# 朱ののれん 3枚：太鼓
for t,f,v in [(7.22,70,.62),(7.38,66,.74),(7.54,60,.95)]: put(taiko(f+14,1.2,v,.40),t,.60,0,.24)
# ── 元日の朝（8.0〜）：にぎやかに
B=.40; T0=7.94      # 1拍
put(taiko(66,1.8,1.,.45),T0,.70,0,.28)
for k,v in [(1,.42),(1.5,.36),(2,.70),(3,.46),(3.5,.40),(4,.86),(5,.42),(5.5,.38),(6,.72)]: put(taiko(70 if k%2==0 else 98,1.0,v,.35),T0+k*B,.52,.1 if k%2 else -.05,.22)
for k in [0,2,4,6]: put(suzu(.34 if k else .5),T0+k*B,.55,.3,.45)
for k in [1,3,5]: put(suzu(.20,.4,14,.08),T0+k*B,.5,-.3,.45)
mel=[(0,74,.8),(0,62,.6),(0,50,.7),(.5,76,.6),(1,78,.74),(1.5,81,.66),(2,83,.8),(2,57,.6),(2.5,81,.62),(3,78,.7),(3.5,76,.6),(4,78,.8),(4,59,.6),(4.5,76,.6),(5,74,.7),(5.5,71,.6),(6,74,.9),(6.04,69,.7),(6.08,62,.7),(6.0,50,.8)]
for k,m,v in mel: put(koto(m,2.8,v,.60),T0+k*B,1.12,(m-68)/34,.32)
put(fue([(0,B*1.9,86),(B*2,B*.95,88),(B*3,B*.95,90),(B*4,B*1.45,88),(B*5.5,B*.45,83),(B*6,.95,86)],.30),T0,.58,-.25,.55)
# 残響
L=int(2.4*SR); tt=np.arange(L)/SR; ir=np.stack([lp(rng.normal(0,1,L),5200)*np.exp(-tt*3.0) for _ in range(2)],1); ir[:int(.012*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N+TAIL] for c in range(2)],1)
y=dry+rv*.75; y=np.stack([hp(y[:,c],34) for c in range(2)],1)[:N]
fo=int(.45*SR); y[-fo:]*=(np.cos(np.linspace(0,np.pi,fo))*.5+.5)[:,None]; y[:240]*=np.linspace(0,1,240)[:,None]
y=y/np.max(np.abs(y)); y=np.tanh(y*1.9)/np.tanh(1.9)*.80
wavfile.write(sys.argv[1],SR,(y*32767).astype(np.int16))
