# 年末年始の音（すべて計算で作る。サンプル音源・既存の曲は使わない）
import numpy as np, sys
from scipy.signal import lfilter, butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; DUR=9.5; N=int(SR*DUR); TAIL=SR*3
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

def snap(vel=1.,size=1.,seed=0):      # 紙がパキッと立つ音：細かいひび割れ＋張りのある打音＋風
    r=np.random.default_rng(100+seed); n=int((.34+.42*size)*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for _ in range(int(26+30*size)):
        s_=abs(r.normal(0,.030+.05*size)); i=int(s_*SR); m=min(n-i,int(.010*SR)); 
        if m<50: continue
        k=np.arange(m)/SR; f=r.uniform(1500,6200); y[i:i+m]+=r.uniform(.15,1)*np.sin(2*np.pi*f*k+r.uniform(0,6))*np.exp(-k*r.uniform(500,1400))
    c=bp(r.normal(0,1,n),900,5200)*np.exp(-t*(75-25*size))*1.6; b=bp(r.normal(0,1,n),190-50*size,620-160*size)*np.exp(-t*(34-12*size))*2.6
    w=bp(r.normal(0,1,n),350,1700)*np.sin(np.clip(t/(.20+.30*size),0,1)*np.pi)**2*.30*size
    y=y*.75+c+b+w; return y/np.max(np.abs(y))*vel
def rustle(ln,vel,seed=0):               # 起き上がる前の、かすかな紙ずれ
    r=np.random.default_rng(200+seed); n=int(ln*SR); t=np.arange(n)/SR; g=np.interp(t,np.linspace(0,ln,int(ln*42)+2),r.uniform(0,1,int(ln*42)+2)**2.4)
    return bp(r.normal(0,1,n),1600,7000)*g*np.sin(np.pi*t/ln)*vel
# 紙の音
put(rustle(.34,.10,1),.0,1,.1,.2)
for q,(t,v,z,p) in enumerate([(.33,.50,.15,-.2),(.90,.52,.2,.2),(1.82,.68,.6,0),(2.92,.70,1.,0),(3.46,.26,.05,-.5),(3.62,.24,.05,.5),(3.78,.22,.05,.5),(4.76,.34,.05,-.4),(4.89,.34,.05,-.15),(5.01,.34,.05,.15),(5.13,.36,.05,.4),(4.27,.32,.12,.45)]): put(snap(v,z,q),t-.012,.62,p,.16)
put(rustle(.5,.09,2),1.35,1,0,.2); put(rustle(.55,.12,3),2.40,1,0,.2); put(rustle(.7,.07,4),3.86,1,.4,.3)
# ── はじまり：一枚ずつ、琴の音が上へ
for t,m,v in [(.02,50,.50),(.33,62,.72),(.35,69,.52),(.90,66,.70),(.92,74,.52),(1.36,71,.42),(1.82,57,.72),(1.84,69,.74),(1.86,78,.60),(2.28,76,.42),(2.52,74,.40)]: put(koto(m,3.0,v,.52),t,1.05,(m-64)/36,.42)
put(sho([62,69,74],3.6,.10,.9,1.2),.0,1,0,.6)
for t,f,v in [(.33,98,.34),(.90,88,.40),(1.82,72,.66)]: put(taiko(f,1.2,v,.40),t,.55,0,.26)
# 空が立ち上がる：琴のかけ上がりと、太鼓がふくらむ
run=[50,54,57,59,62,64,66,69,71,74,76,78,81,83,86]
for i,m in enumerate(run): put(koto(m,2.2,.30+.032*i,.5+.012*i),2.92+1.02*(i/len(run))**.92,.48,-.6+1.2*i/len(run),.42)
put(taiko(62,1.6,.86,.42),2.92,.62,0,.28)
for i,t in enumerate(np.arange(3.22,3.98,.118)): put(taiko(92,.5,.08+.05*i,.25),t,.50,.15,.25)
put(sho([69,71,74,76,78,81],6.2,.13,1.1,1.8),3.0,1,0,.55)
# 日の出
B=.43; T0=4.02
put(taiko(60,2.0,1.,.45),T0,.72,0,.30); put(suzu(.55,.8,34,.2),T0,.55,.25,.5)
for k,v in [(1.67,.40),(2,.36),(2.33,.42),(2.67,.50),(4,.70),(5,.36),(5.5,.32),(6,.60),(7,.34),(7.5,.30),(8,.78),(9.5,.34),(10,.74)]: put(taiko(70 if k in(4,6,8,10) else 98,1.0,v,.35),T0+k*B,.48,.1 if k%2 else -.05,.24)
for k in [2,4,6,8,10]: put(suzu(.30 if k<8 else .42),T0+k*B,.5,.3,.45)
mel=[(0,81,.86),(.03,74,.7),(.06,62,.7),(1,83,.62),(1.5,81,.58),(2,78,.76),(2,50,.6),(3,81,.60),(3.5,78,.55),(4,76,.78),(4,57,.6),(4.5,74,.6),(5,76,.66),(5.5,78,.62),(6,83,.82),(6,59,.6),(6.5,81,.6),(7,78,.66),(7.5,76,.58),(8,74,.84),(8,54,.6),(8.5,71,.52),(9,74,.60),(9.5,76,.62),(10,74,.95),(10.04,69,.75),(10.08,66,.65),(10.12,62,.75),(10,50,.85)]
for k,m,v in mel: put(koto(m,3.0,v,.58),T0+k*B,1.08,(m-68)/34,.34)
put(fue([(0,B*1.9,86),(B*2,B*1.9,90),(B*4,B*1.9,88),(B*6,B*.95,90),(B*7,B*.95,88),(B*8,B*1.9,86),(B*10,1.15,86)],.26),T0,.55,-.25,.58)
# 残響
L=int(2.4*SR); tt=np.arange(L)/SR; ir=np.stack([lp(rng.normal(0,1,L),5200)*np.exp(-tt*3.0) for _ in range(2)],1); ir[:int(.012*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
rv=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N+TAIL] for c in range(2)],1)
y=dry+rv*.75; y=np.stack([hp(y[:,c],34) for c in range(2)],1)[:N]
fo=int(.55*SR); y[-fo:]*=(np.cos(np.linspace(0,np.pi,fo))*.5+.5)[:,None]; y[:240]*=np.linspace(0,1,240)[:,None]
y=y/np.max(np.abs(y)); y=np.tanh(y*1.9)/np.tanh(1.9)*.80
wavfile.write(sys.argv[1],SR,(y*32767).astype(np.int16))
