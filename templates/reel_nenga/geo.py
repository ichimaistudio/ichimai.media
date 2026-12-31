# 一枚の紙を、切り込みと折り線で部品に分ける。座標は平らな紙の上の (x, v)。v=0 が手前のふち。単位 dm
import numpy as np, math, bpy, sys, pickle
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector as V2
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
from shapely import prepared, affinity
import shapely
rng=np.random.default_rng(7)
W=2.1; VD=.98; VA=1.14; VB=1.62; VF=2.22; VW=2.78; L=VW+2.08; GAP=.0016; V0=.24
def smooth(pts,n=12):   # 通る点を、なめらかにつなぐ
    p=np.array(pts,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=q[i-1],q[i],q[i+1],q[i+2]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return o+[p[-1]]
# ── 切り抜く形
hillA=[(-.93,0)]+smooth([(-.93,.0),(-.84,.10),(-.66,.235),(-.50,.27),(-.33,.20),(-.12,.085),(.06,.055),(.24,.12),(.46,.265),(.63,.33),(.78,.25),(.88,.10),(.935,0)])[1:]
hillB=[(-.95,0)]+smooth([(-.95,.0),(-.90,.11),(-.76,.20),(-.60,.25),(-.40,.40),(-.24,.46),(-.08,.37),(.10,.255),(.27,.205),(.42,.235),(.55,.264),(.68,.271),(.80,.258),(.880,.16),(.95,0)])[1:]
PK=(-.10,.97)
fuji=[(-.955,0)]+smooth([(-.955,0),(-.80,.115),(-.62,.29),(-.45,.505),(-.32,.72),(-.225,.905),(-.195,.955)],8)[1:]+[(-.150,.945),(-.105,.968),(-.055,.940),(-.012,.952)]+smooth([(-.012,.952),(.03,.895),(.13,.71),(.27,.50),(.46,.295),(.70,.115),(.90,.0)],8)[1:]
from sheep import S0,SX,SH0,SHH
def off(p,v): return Polygon([(x,y+v) for x,y in p]).buffer(0)
fA,fB,fF=off(hillA,VA),off(hillB,VB),off(fuji,VF)
VS=VB+SH0; fS=affinity.translate(S0,SX,VS).intersection(box(-9,VS,9,9))          # ひつじ。足もと（VS）で丘につながる
_x=[g.bounds for g in (lambda g:g.geoms if hasattr(g,'geoms') else [g])(fS.intersection(LineString([(-9,VS),(9,VS)]))) if g.length>.002]
fB=unary_union([fB]+[box(a,VS-.09,b,VS) for a,_,b,_ in _x]).difference(box(-9,VS,9,9).intersection(box(SX-.3,VS,SX+.3,9))).buffer(0)
SUN=(.50,VW+1.37,.245)
sun=Point(SUN[0],SUN[1]).buffer(SUN[2],96)
def cloud(rows,hx,s):   # 霞。rows=(根もとからの始まり, 終わり, 高さ, 太さ)
    q=[]
    for a,b,h,w in rows: q.append(LineString([(hx+s*(a+w/2),VW+h),(hx+s*(b-w/2),VW+h)]).buffer(w/2,24))
    u=unary_union(q); u=u.buffer(-.012).buffer(.012) if False else u; u=u.buffer(.030,24).buffer(-.044,24).buffer(.014,24); return u
c1=cloud([(-.1,.66,.745,.088),(-.1,.40,.660,.086),(.22,.54,.829,.084)],-.95,1)
c2=cloud([(-.1,.64,.905,.090),(-.1,.42,.818,.088),(.16,.50,.992,.086)],.95,-1)
c3=cloud([(-.1,.50,1.815,.080),(-.1,.32,1.738,.076)],.95,-1)
c1=c1.intersection(box(-.95,0,2,9)); c2=c2.intersection(box(-2,0,.95,9)); c3=c3.intersection(box(-2,0,.95,9))
# 2027（裏の朱が見えるように、奥を折り線にして手前へ寝かせておく → 形は左右そのまま・上下逆さ）
DF=dict(b1=('shippori-mincho-b1/files/shippori-mincho-b1-latin-800-normal.woff2',.0045),zen=('zen-antique/files/zen-antique-latin-400-normal.woff2',.0045),noto=('noto-serif-jp/files/noto-serif-jp-latin-900-normal.woff2',.003),zo=('zen-old-mincho/files/zen-old-mincho-latin-900-normal.woff2',.004))[__import__('os').environ.get('DF','b1')]
def digits():
    import cv2
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f=TTFont('/root/nenga/font/node_modules/@fontsource/'+DF[0]); gs=f.getGlyphSet(); cm=f.getBestCmap(); out=[]; x=0
    for ch in '2027':
        g=cm[ord(ch)]; pen=DecomposingRecordingPen(gs); gs[g].draw(pen); cs=[]; cur=[]
        for op,a in pen.value:
            if op=='moveTo': cur=[a[0]]
            elif op=='lineTo': cur.append(a[0])
            elif op=='qCurveTo':
                p0=cur[-1]; pts=list(a); 
                for i in range(len(pts)-1):
                    c=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                    for t in np.linspace(0,1,24)[1:]: cur.append(((1-t)**2*p0[0]+2*t*(1-t)*c[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*c[1]+t*t*e[1]))
                    p0=e
            elif op=='curveTo':
                p0=cur[-1]; c,d,e=a
                for t in np.linspace(0,1,30)[1:]: cur.append(tuple((1-t)**3*p0[k]+3*t*(1-t)**2*c[k]+3*t*t*(1-t)*d[k]+t**3*e[k] for k in(0,1)))
            elif op in('closePath','endPath'): cs.append(cur)
        ps=sorted([Polygon(c).buffer(0) for c in cs],key=lambda p:-p.area); s=ps[0]
        for p in ps[1:]: s=s.difference(p) if s.contains(p.representative_point()) else s.union(p)
        out.append((s,gs[g].width))
    return out
DH=.44; DG=[]; GG=.066          # 高さ、字と字のすき間
gl=digits(); xs=[]; Q=[]
for i,(s,w) in enumerate(gl):                       # 高さと底をそろえ、細い所を少し太らせる。底は平らに切って、折り線にしっかりつなぐ
    b=s.bounds; e=.010 if i in(1,3) else .002; B=DF[1]; k=(DH+e-2*B)/(b[3]-b[1]); s=affinity.translate(affinity.scale(s,k,k,origin=(0,0)),0,B-b[1]*k-e)
    s=s.buffer(DF[1],8).simplify(.00012); s=s.intersection(box(-9,0,9,DH)); s=max(s.geoms,key=lambda g:g.area) if s.geom_type!='Polygon' else s; Q.append(s)
x=0
for i,s in enumerate(Q):
    b=s.bounds; Q[i]=affinity.translate(s,x-b[0],0); x+=b[2]-b[0]+GG*(1.0,.9,.62,0)[i]
x-=0
for i,s in enumerate(Q):
    s=affinity.translate(s,-x/2+.004,0); s=affinity.scale(s,1,-1,origin=(0,0)); DG.append(affinity.translate(s,0,VD))
flaps={'A':fA,'B':fB,'S':fS,'F':fF,'c1':c1,'c2':c2,'c3':c3,'sun':sun,**{f'd{i}':DG[i] for i in range(4)}}
hinge={'A':('v',VA),'S':('v',VS),'B':('v',VB),'F':('v',VF),'c1':('x',-.95),'c2':('x',.95),'c3':('x',.95),**{f'd{i}':('v',VD) for i in range(4)}}
def onhinge(k,p):
    if k in hinge: a,c=hinge[k]; return abs(p[1 if a=='v' else 0]-c)<1e-6
    if k=='sun': return abs(p[0]-SUN[0])<.010      # 上下のつなぎ
    return False
# 外のふちは、漉いたままの「耳」。ゆるくうねる
def deckle():
    P=[]; N=2600; per=2*(W+L)
    c=[(-W/2,V0),(W/2,V0),(W/2,L),(-W/2,L),(-W/2,V0)]; ls=LineString(c)
    def ns(f,s): r=np.random.default_rng(s); g=r.standard_normal(f); g=np.append(g,g[0]); u=np.linspace(0,f,N,endpoint=False); i=u.astype(int); t=u-i; t=t*t*(3-2*t); return g[i]*(1-t)+g[i+1]*t
    d=.0055*ns(60,1)+.0045*ns(260,2)+.0030*ns(900,3)
    for i in range(N):
        s=per*i/N; p=np.array(ls.interpolate(s).coords[0]); q=np.array(ls.interpolate((s+.002)%per).coords[0]); t=q-p; n=np.array([t[1],-t[0]])/max(np.linalg.norm(t),1e-9); P.append(p+n*d[i])
    return Polygon(P).buffer(0)
sheet=deckle()
holes=unary_union([g.buffer(GAP,8) for g in flaps.values()])
rest=sheet.difference(holes)
floor=rest.intersection(box(-9,-9,9,VW)); wall=rest.intersection(box(-9,VW,9,99))
floor=max(floor.geoms,key=lambda g:g.area) if floor.geom_type!='Polygon' else floor
isl=[g for g in (rest.intersection(box(-9,-9,9,VW)).geoms if rest.intersection(box(-9,-9,9,VW)).geom_type!='Polygon' else []) if g.area<.1]
wall=max(wall.geoms,key=lambda g:g.area) if wall.geom_type!='Polygon' else wall
# 部品と隣の紙が、折り線でつながるように、切り込みの幅だけ折り線の側を戻す
def close(P,k):
    a,c=hinge[k]; g=flaps[k]; b=g.bounds
    if a=='v': 
        y=[s for s in g.intersection(LineString([(-9,c),(9,c)])).geoms] if hasattr(g.intersection(LineString([(-9,c),(9,c)])),'geoms') else [g.intersection(LineString([(-9,c),(9,c)]))]
        for s in y:
            x0,_,x1,_=s.bounds
            P=P.union(box(x0,c-2*GAP,x1,c) if k in 'ABF' else box(x0,c,x1,c+2*GAP))
    else:
        s=g.intersection(LineString([(c,-9),(c,9)])); y0,y1=s.bounds[1],s.bounds[3]; P=P.union(box(c-2*GAP,y0,c,y1) if c<0 else box(c,y0,c+2*GAP,y1))
    return P
for k in('A','B','F','d0','d1','d2','d3'): floor=close(floor,k)
for k in('c1','c2','c3'): wall=close(wall,k)
def ridges(k):      # 富士のひだ（頂から放射状に折る）
    if k!='F': return []
    c=np.array([PK[0],VF+1.02]); o=[]
    for a in RID: 
        d=np.array([math.sin(a),-math.cos(a)]); o.append(LineString([c,c+d*1.6]))
    return o
RID=np.radians([-62,-50,-40,-31,-22,-13.5,-5,4,13,22,31,41,51,62])
def mesh(k,poly,step):
    polys=[poly] if poly.geom_type=='Polygon' else list(poly.geoms); vs=[];es=[]
    def ring(r):
        p=np.array(r.coords)[:-1]; n0=len(vs); 
        # 長い辺は刻む
        q=[]
        for i in range(len(p)):
            a,b=p[i],p[(i+1)%len(p)]; m=max(1,int(np.linalg.norm(b-a)/step)); q+=[a+(b-a)*j/m for j in range(m)]
        vs.extend(q); es.extend([(n0+i,n0+(i+1)%len(q)) for i in range(len(q))])
    for P in polys:
        ring(P.exterior); [ring(r) for r in P.interiors]
    for ln in ridges(k):
        for P in polys:
            g=ln.intersection(P)
            for s in (g.geoms if hasattr(g,'geoms') else [g]):
                if s.is_empty or s.length<.02: continue
                m=max(2,int(s.length/step)); n0=len(vs); vs.extend([np.array(s.interpolate(j/m*.998+.001,True).coords[0]) for j in range(m+1)]); es.extend([(n0+j,n0+j+1) for j in range(m)])
    x0,y0,x1,y1=poly.bounds; xs=np.arange(x0,x1,step); ys=np.arange(y0,y1,step); g=np.stack(np.meshgrid(xs,ys),-1).reshape(-1,2); g[:,0]+=rng.uniform(-.2,.2,len(g))*step; g[:,1]+=rng.uniform(-.2,.2,len(g))*step
    ins=poly.buffer(-step*.35); vs_=g[shapely.contains_xy(ins,g[:,0],g[:,1])]
    if k in hinge:       # 折り線のきわを細かく
        a,c=hinge[k]
        for d in((.003,.006,.010,.016,.026) if k[0]!='c' else (.003,.006,.010,.05,.090,.096,.100,.104,.110,.116)):
            m=int((x1-x0 if a=='v' else y1-y0)/ (step*.5)); u=np.linspace(x0,x1,m) if a=='v' else np.linspace(y0,y1,m)
            s=1 if k in('A','B','F','S','c1') else -1
            q=np.stack([u,np.full(m,c+s*d)],1) if a=='v' else np.stack([np.full(m,c+s*d),u],1); vs_=np.vstack([vs_,q[shapely.contains_xy(poly.buffer(-.001),q[:,0],q[:,1])]])
    al=[V2((float(a),float(b))) for a,b in vs]+[V2((float(a),float(b))) for a,b in vs_]
    v,e,f,*_=delaunay_2d_cdt(al,es,[],0,1e-7); v=np.array([(p[0],p[1]) for p in v]); f=np.array(f); c=v[f].mean(1); f=f[shapely.contains_xy(poly,c[:,0],c[:,1])]
    p1=v[f[:,1]]-v[f[:,0]]; p2=v[f[:,2]]-v[f[:,0]]; a=p1[:,0]*p2[:,1]-p1[:,1]*p2[:,0]; f[a<0]=f[a<0][:,::-1]; f=f[np.abs(a)>1e-10]
    u=np.unique(f); mp=-np.ones(len(v),int); mp[u]=np.arange(len(u)); v=v[u]; f=mp[f]
    # ふち
    E={}
    for t in f:
        for i in range(3): a,b=t[i],t[(i+1)%3]; E[(a,b)]=1
    bd=[(a,b) for a,b in E if (b,a) not in E]
    bd=[(a,b) for a,b in bd if not(onhinge(k,v[a]) and onhinge(k,v[b])) and not((k in('floor','wall')) and abs(v[a][1]-VW)<1e-6 and abs(v[b][1]-VW)<1e-6)]
    return v,f,np.array(bd)
def hairs(k,v,bd,dens,lmax):   # ふちから出る毛羽。(x,v,n) の折れ線
    o=[]
    a=v[bd[:,0]]; b=v[bd[:,1]]; ln=np.linalg.norm(b-a,axis=1); n=int(ln.sum()*dens); idx=rng.choice(len(bd),n,p=ln/ln.sum())
    for i in idx:
        p=a[i]+(b[i]-a[i])*rng.random(); t=(b[i]-a[i])/max(ln[i],1e-9); nn=np.array([t[1],-t[0]]); L_=lmax*rng.beta(1.3,3.2)+.002; th=rng.normal(0,.75); th2=rng.normal(0,1.3); d=nn*math.cos(th)+t*math.sin(th); e=np.array([-d[1],d[0]]); m=6; u=np.linspace(-.25,1,m); q=p+np.outer(u*L_,d)+np.outer(u*u*th2*L_*.5,e); z=rng.normal(0,.0008)+u*L_*rng.normal(.0,.35)+u*u*L_*rng.normal(0,.4)
        o.append(np.c_[q,z])
    return o
if __name__=='__main__':
    O={}
    st={'floor':.035,'wall':.035,'A':.022,'B':.022,'F':.022,'S':.0075}
    for k,p in [('floor',floor),('wall',wall)]+[(f'i{j}',g) for j,g in enumerate(isl)]+list(flaps.items()):
        v,f,bd=mesh(k,p,st.get(k,.018)); 
        ex=np.zeros(len(bd),bool)
        if k in('floor','wall'): m=(v[bd[:,0]]+v[bd[:,1]])/2; ex=(np.abs(m[:,0])>W/2-.03)|(m[:,1]<V0+.03)|(m[:,1]>L-.03)
        h=hairs(k,v,bd[ex],170,.044)+hairs(k,v,bd[~ex],36,.014) if ex.any() else hairs(k,v,bd,55,.016)
        O[k]=dict(v=v,f=f,bd=bd,hair=h); print(k,len(v),len(f),len(bd),len(h))
    pickle.dump(O,open('geo.pkl','wb'))
