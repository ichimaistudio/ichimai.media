"""日の光を枠とレンズに通し、机に落ちる色の光を計算する（屈折・色の吸収・日の大きさ込み）。
 python3 trace.py <開始> <終了> [間引き] [ずらし] [本数(百万)]  → lm/0000.npy（光の増減。1=まわりの日なた）"""
import sys,os,time,numpy as np,math
from embreex import rtcore_scene as es;from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import gaussian_filter,map_coordinates
import common as C
NAC=1.14                                     # 枠の屈折は弱める（色のついた影をきれいに見せるため）
PX=.0185;X0,Y0=-14.,-15.5;NX,NY=1512,1664             # 机の範囲（cm）
class Tr:
    def __init__(s):
        s.g=[];s.sc=es.EmbreeScene();s.m=[]
        P=[('front_lo','geo2',0),('tip_R','geo',0),('tip_L','geo',0),('lens_R','geo',1),('lens_L','geo',1),('pad_R','geo',3),('pad_L','geo',3)]+[(f'{k}_{c}','geo',4 if k=='wire' else 2) for k in ('wire','arm','hingeA','hingeB','temple','core') for c in 'RL']
        for n,d,m in P:
            v,nr,f=C.load(n,d);f=np.asarray(f)
            if f.shape[1]==4:f=np.vstack([f[:,[0,1,2]],f[:,[0,2,3]]]);f=f[(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
            v=C.place(v);nr=nr@C.R.T;TriangleMesh(s.sc,v.astype('f4'),f.astype('i4'));s.g.append((f,nr));s.m.append(m)
        s.off=np.cumsum([0]+[len(f) for f,_ in s.g]);s.F=np.vstack([f+o for (f,_),o in zip(s.g,np.cumsum([0]+[len(n) for _,n in s.g])[:-1])]);s.N=np.vstack([n for _,n in s.g]).astype('f4');s.m=np.array(s.m)
        s.V=np.vstack([C.place(C.load(n,d)[0])[::7] for n,d,m in P])
        # 模様は箱の格子に入れておく（枠の向きに合わせた座標）
        s.h=.05;s.lo=np.array([-7.4,-.5,-3.]);ax=[np.arange(a,b,s.h) for a,b in zip(s.lo,(7.4,15.6,3.))];X=np.stack(np.meshgrid(*ax,indexing='ij'),-1)
        s.G=C.pattern(X.reshape(-1,3)).reshape(X.shape[:3]).astype('f4')
    def pat(s,p):return map_coordinates(s.G,(((p-C.T)@C.R-s.lo)/s.h).T,order=1,mode='nearest')
    def part(s,L,n,i0,i1,ang,seed,gob):
        rng=np.random.default_rng(seed);L=L/np.linalg.norm(L);u=np.cross(L,[0,0,1.]);u/=np.linalg.norm(u);w=np.cross(u,L)
        # 光の側から見た眼鏡の範囲だけに、むらなく光を送る
        q=np.stack([s.V@u,s.V@w],1);a=q.min(0)-.1;b=q.max(0)+.1;h2=np.prod(b-a)/n
        i=np.arange(i0,i1,dtype='f8');ld=[(i*(1/1.1673039782614187**k)+.5)%1 for k in (1,2,3,4)];e=a+np.stack(ld[:2],1)*(b-a)
        o=e[:,:1]*u+e[:,1:]*w+L*30;r=np.sqrt(ld[2])*math.radians(ang);ph=ld[3]*2*np.pi
        d=-L+(r*np.cos(ph))[:,None]*u+(r*np.sin(ph))[:,None]*w;d/=np.linalg.norm(d,axis=1,keepdims=True)
        H0=s.sc.run(o.astype('f4'),d.astype('f4'),output=1);k=H0['primID']>=0;ga=(o+d*(-o[:,2]/d[:,2])[:,None])[:,:2];o,d=o[k],d[k];n0=len(o)
        g0=(o+d*(-o[:,2]/d[:,2])[:,None])[:,:2];W=np.ones((n0,3),'f4')
        if gob is not None:W*=gob(g0[:,0],g0[:,1])[:,None]
        A=h2/abs(L[2])/PX**2;D=np.zeros((NY,NX,3))
        def dep(p,w,sg):
            fx=(p[:,0]-X0)/PX-.5;fy=(p[:,1]-Y0)/PX-.5;ix=np.floor(fx).astype(int);iy=np.floor(fy).astype(int);fx-=ix;fy-=iy
            for dx,dy,ww in ((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)):
                x,y=ix+dx,iy+dy;ok=(x>=0)&(x<NX)&(y>=0)&(y<NY);I=y[ok]*NX+x[ok]
                for c in range(3):D[...,c]+=sg*np.bincount(I,w[ok,c]*ww[ok],NX*NY).reshape(NY,NX)
        ins=np.zeros(n0,bool)
        # 直接の日ざしがさえぎられる割合（送った本数との比で出すので、影の中がざらつかない）
        def cnt(p):return np.histogram2d(p[:,1],p[:,0],bins=[NY,NX],range=[[Y0,Y0+NY*PX],[X0,X0+NX*PX]])[0]
        c0,c1=cnt(g0),cnt(ga)
        for it in range(14):
            q=s.sc.run(o.astype('f4'),d.astype('f4'),output=1);hit=q['primID']>=0
            m=~hit&(d[:,2]<-.02)
            if m.any():dep((o[m]+d[m]*(-o[m,2]/d[m,2])[:,None])[:,:2],W[m],1)
            if not hit.any():break
            o,d,W,ins=o[hit],d[hit],W[hit],ins[hit];ge=q['geomID'][hit];pr=q['primID'][hit]+s.off[ge];tt=q['tfar'][hit].astype('f8');uu,vv=q['u'][hit],q['v'][hit]
            f=s.F[pr];nn=s.N[f[:,0]]*(1-uu-vv)[:,None]+s.N[f[:,1]]*uu[:,None]+s.N[f[:,2]]*vv[:,None];nn=nn/np.linalg.norm(nn,axis=1,keepdims=True);mt=s.m[ge]
            P=o+d*tt[:,None];Ng=q['Ng'][hit];Ng=Ng*np.sign((Ng*nn).sum(1))[:,None];ent=(d*Ng).sum(1)<0
            c=(d*nn).sum(1);bad=(c<0)!=ent;nn[bad]=(Ng/np.linalg.norm(Ng,axis=1,keepdims=True))[bad];c=(d*nn).sum(1)
            # 中を進んだぶんの色
            z=~ent&(mt==0)
            if z.any():
                sg=0
                for fr in (.17,.5,.83):
                    pm=s.pat(o[z]+d[z]*(tt[z]*fr)[:,None])[:,None];sg=sg+(C.S0+(C.S1-C.S0)*pm)/3
                W[z]*=np.exp(-sg*np.minimum(tt[z],3)[:,None])
            z=~ent&(mt==1);W[z]*=np.exp(-np.array([.05,.015,.022])*tt[z][:,None])
            IOR=np.where(mt==0,NAC,np.where(mt==1,1.53,1.42));eta=np.where(ent,1/IOR,IOR);ca=np.abs(c);nf=np.where(ent[:,None],nn,-nn)
            k2=1-eta**2*(1-ca**2);tir=k2<0;ct=np.sqrt(np.maximum(k2,0));rs=(eta*ca-ct)/(eta*ca+ct+1e-9);rp=(ca-eta*ct)/(ca+eta*ct+1e-9);F=np.where(tir,1,(rs**2+rp**2)/2)
            rf=((rng.random(len(F))<F)|(mt==2))&(mt!=4);rfd=d+2*ca[:,None]*nf
            j=mt==2;rfd[j]+=rng.normal(0,.10,(j.sum(),3));W[j]*=np.array([.50,.46,.41])
            nd=np.where(rf[:,None],rfd,eta[:,None]*d+(eta*ca-ct)[:,None]*nf)
            j=mt==4;nd[j]=d[j];W[j]*=.80                      # 細い金の輪は、影を少し薄くする
            o=P+nd*2e-3;d=nd/np.linalg.norm(nd,axis=1,keepdims=True);k=W.max(1)>.004;o,d,W,ins=o[k],d[k],W[k],ins[k]
            if len(o)==0:break
        return D*A,c0,c1
    def run(s,L,mil=2.,ang=.42,seed=0,gob=None):
        n=int(mil*1e6);st=1200000;D=0;c0=0;c1=0
        for i in range(0,n,st):
            d,a,b=s.part(L,n,i,min(n,i+st),ang,seed+i,gob);D=D+d;c0=c0+a;c1=c1+b
        c0=gaussian_filter(c0,.9);c1=gaussian_filter(c1,.9);cov=c0/np.maximum(c1,1e-3);cov[c1<.25]=0
        xx,yy=np.meshgrid(X0+(np.arange(NX)+.5)*PX,Y0+(np.arange(NY)+.5)*PX);G=1 if gob is None else gob(xx,yy)
        return np.stack([gaussian_filter(D[...,c],1.25)-cov*G for c in range(3)],-1).astype('f4')
if __name__=='__main__':                              # python3 caus.py … order.py の順に、全部のコマの分を lm/ に書く
    import light;from order import ORDER
    T=Tr()
    for f in ORDER:
        p=f'{C.B}lm/{f:04d}.npy'
        if os.path.exists(p):continue
        t=time.time();x=T.run(C.sun(f/30),12. if f==159 else 3. if f<33 else 4.5,gob=lambda x,y:light.gobo(x,y,f/30));np.save(p+'.tmp.npy',x.astype('f2'));os.replace(p+'.tmp.npy',p);print(f,round(time.time()-t,1),flush=True)
