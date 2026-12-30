# 縁側（引き出し）と、庇（ひさし）。部品はすべて閉じた位置に作り、anim.py でずらす
def wo(n,off,**k): M[n]=wood(n,'x',off=off,**{**LOG,**k}); return n
BZ=.075; NB=8; BW=.146; DD=NB*BW-.02
box('base',-W,W,YF,YB,0,BZ); box('baseB',-W,W,YF+.17,YB,BZ,Z0)
box('dkF',-W,W,YF,YF+.034,BZ,Z0,wo('w_f',(0,0,0)),bev=.007)              # いちばん前の板（前の面は、もとの木目のまま）
for i in range(NB): box(f'dk{i}',-W+.003,W-.003,YF+.036,YF+.036+BW-.007,Z0-.040,Z0-.0005,wo(f'w_d{i}',(3.1*i+.7,.23*((i*5)%7)-.3,.05*((i*3)%5)),tone=(-.05,.03,-.02,.05,-.04,.02,.04,-.03)[i],PX=.2+.1*(i%3),KY=(3.1*i+.7)+(-.45 if i in(1,4) else 99),KA=1.57,KR=.026),bev=.006)
for i,x in enumerate((-.80,-.27,.27,.80)):
    box(f'ne{i}',x-.022,x+.022,YF+.05,YF+.05+DD,Z0-.085,Z0-.043,'beam',bev=.004)    # 板を受ける横木
    if i in(0,3): box(f'lg{i}',x-.030,x+.030,YF+.040,YF+.100,BZ+.004-.0,Z0-.044,'beam',bev=.005)
# 中段：庇がしまってあるところ
box('midA',-W,W,YF,YF+.12,1.418,Z2,bev=.004); box('midB',-W,W,YF,YF+.12,Z1,1.378,bev=.005); box('midC',-W,W,YF+.112,YF+.12,1.378,1.418,bev=0)
NE=8; EW=.104; ES=.19; ET=.018
for i in range(NE): box(f'ev{i}',-W-.0+.002*(i>0),W-.002*(i>0),YF+.0+.002*(i<NE-1),YF+.110,1.381+.0004*i,1.381+ET+.0004*i,wo(f'w_e{i}',(2.7*i+9,.31*((i*4)%7),.1*i),tone=(.02,-.05,.04,-.02,.03,-.04,.0,.02)[i],PX=.25),bev=.004)
for i,x in enumerate((-.80,-.27,.27,.80)): box(f'ar{i}',x-.020,x+.020,YF-.007,YF+.86,1.322,1.366,'beam',bev=.004)
# 座布団と湯のみ（戸が開いたあと、縁側へすべって出てくる）
def zab(n,x,y,z,a,h):
    bm=bmesh.new();K=36;v=[[None]*(K+1) for _ in range(K+1)];w_=[[None]*(K+1) for _ in range(K+1)]
    for i in range(K+1):
        for j in range(K+1):
            p,q=2*i/K-1,2*j/K-1;f=(1-abs(p)**3.2)*(1-abs(q)**3.2);f=max(f,0)**.55;r=1-.07*(abs(p*q)**2)*0-.05*(1-abs(p)**2)*(abs(q)>.98)-.05*(1-abs(q)**2)*(abs(p)>.98);d=math.exp(-(p*p+q*q)/.012)*.55
            wr=.05*math.sin(9*math.atan2(q,p)+2*p)*f*(p*p+q*q)
            v[i][j]=bm.verts.new((x+p*a*r,y+q*a*r,z+h*.35+h*.65*(f*(1-d)+wr)));w_[i][j]=v[i][j] if i in(0,K) or j in(0,K) else bm.verts.new((x+p*a*r,y+q*a*r,z+h*.35-h*.35*f))
    for i in range(K):
        for j in range(K):
            bm.faces.new((v[i][j],v[i+1][j],v[i+1][j+1],v[i][j+1]));bm.faces.new((w_[i][j],w_[i][j+1],w_[i+1][j+1],w_[i+1][j]))
    o=obj(n,bm,'indigo',bev=0);[setattr(p,'use_smooth',True) for p in o.data.polygons];return o
