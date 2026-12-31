# 今年の干支、ひつじ。丘Bの右の頂の上に、同じ紙から切り起こす。座標は足もとの折り線を 0 とした (x, 高さ)
import numpy as np, math
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union
from shapely import affinity
SC=1.10; SX=.648; SH0=.268; SHH=.32          # 足の真ん中の x、折り線の高さ（丘のふもとから）、背の高さ
def cr(pts,n=10,closed=False):
    p=np.array(pts,float); q=np.vstack([p[-1],p,p[:2]]) if closed else np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=q[i-1],q[i],q[i+1],q[i+2]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o if closed else o+[p[-1]])
# 毛の渦 (x, 高さ, 半径, 巻き始めの向き, 回る向き)
BC=(.036,.176)
CUR=[]
for i,(a,rx,ry,r) in enumerate([(158,.118,.066,.040),(122,.118,.070,.041),(90,.118,.072,.042),(58,.118,.070,.041),(24,.120,.062,.040),(-12,.122,.058,.038),(-48,.120,.058,.036),(-84,.118,.056,.035),(-118,.118,.056,.035),(-150,.116,.056,.036),(186,.120,.050,.036)]):
    t=math.radians(a); CUR.append((BC[0]+rx*math.cos(t),BC[1]+ry*math.sin(t),r,a*1.7+30,1 if i%2 else -1))
for i,(x,y,r) in enumerate([(-.036,.186,.033),(.022,.182,.036),(.082,.188,.033),(.118,.170,.024),(-.006,.140,.026),(.056,.136,.027)]): CUR.append((x,y,r,i*77+10,1 if i%2 else -1))
CUR.append((-.136,.268,.018,40,1))                     # おでこの毛
HEAD=cr([(-.108,.262),(-.140,.262),(-.166,.238),(-.190,.202),(-.211,.166),(-.212,.148),(-.198,.139),(-.176,.146),(-.150,.156),(-.118,.150),(-.080,.158),(-.070,.210),(-.082,.248)],8,True)
def leg(x,w0,w1,lean): return Polygon([(x-w0/2,.10),(x+w0/2,.10),(x+w1/2+lean,.026),(x+w1/2+lean+.001,0),(x-w1/2+lean-.003,0),(x-w1/2+lean,.026)])
LEGS=[(-.050,.036,.023,-.004),(-.008,.032,.021,.004),(.086,.038,.022,.006),(.128,.036,.023,-.002)]
LG=[leg(*l) for l in LEGS]
TAIL=Point(.182,.186).buffer(.020)
def sil():
    u=unary_union([Point(x,y).buffer(r+.0025,20) for x,y,r,_,_ in CUR]+[Polygon(HEAD).buffer(0),affinity.scale(Point(*BC).buffer(1,40),.118,.068),TAIL]+LG)
    return u.buffer(.003,8).buffer(-.003,8)
S0=affinity.scale(sil(),SC,SC,origin=(0,0))
def dome(x,h): return SC*dome_(x/SC,h/SC)
def dome_(x,h):          # から押しのふくらみ
    u=np.hypot((x-BC[0])/.165,(h-BC[1])/.112); d=.030*np.clip(1-u*u,0,1)**.8
    a=math.radians(38); X=(x+.150)*math.cos(a)+(h-.198)*math.sin(a); Y=-(x+.150)*math.sin(a)+(h-.198)*math.cos(a); return np.maximum(d,.015*np.clip(1-(X/.080)**2-(Y/.040)**2,0,1)**.7)
def curls():            # 細い紙の帯を立てて、くるくる巻く。(x,h,n) と面
    P=[];F=[]; b=0; th=.0042
    for x,y,r,a0,s in CUR:
        T=2.35 if r>.03 else 1.7; m=int(46*T); u=np.linspace(0,1,m); R=r-(r-.0035)*u**.92; a=math.radians(a0)+s*u*T*2*np.pi; cx=x+R*np.cos(a); cy=y+R*np.sin(a)
        H=(.020+.020*u**.8)*(r/.038)**.6; H=H*np.clip(u/.05,.25,1); nx=np.cos(a); ny=np.sin(a)
        for d,k in((th/2,0),(th/2,1),(-th/2,1),(-th/2,0)): P.append(np.c_[cx+nx*d,cy+ny*d,H*k])
        for i in range(m-1):
            for j in range(3): q=(b+j*m+i,b+j*m+i+1,b+(j+1)*m+i+1,b+(j+1)*m+i); F.append(q if s<0 else q[::-1])
        F+=[(b,b+m,b+2*m,b+3*m),(b+m-1,b+2*m-1,b+3*m-1,b+4*m-1)]; b+=4*m
    return np.vstack(P)*SC,F
def horn():             # 巻き角。根もとが太く、先は手前へせり出す
    c=(-.092,.204); m=240; w=13; u=np.linspace(0,1,m); T=1.42; a=math.radians(140)-u*T*2*np.pi; R=.0565-.0450*u**.90; W=.0270*(1-u)**.95+.0050
    cx=c[0]+R*np.cos(a)*1.04; cy=c[1]+R*np.sin(a); t=np.gradient(np.c_[cx,cy],axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.c_[-t[:,1],t[:,0]]; P=[]
    for i in range(m):
        z0=.022+.026*u[i]**.8; rg=.0020*(1-u[i]*.5)*abs(math.sin(u[i]*46))**.6
        for j in range(w):
            s=-1+2*j/(w-1); P.append((cx[i]+N[i,0]*s*W[i]/2,cy[i]+N[i,1]*s*W[i]/2,z0+(W[i]*.42+rg)*math.sqrt(max(0,1-s*s))**.9-(.012 if abs(s)>.999 else 0)))
    F=[(i*w+j,i*w+j+1,(i+1)*w+j+1,(i+1)*w+j) for i in range(m-1) for j in range(w-1)]
    return np.array(P)*SC,F
def ear():
    p=cr([(-.128,.172),(-.143,.170),(-.163,.182),(-.176,.196),(-.160,.199),(-.141,.193)],6,True); c=p.mean(0); return p,c
