"""大写しに耐える細かい枠と、中の色の層（枠を少しずつ内側へ縮めた殻）を作る。先に geo.py を動かしておく
 python3 geo2.py"""
import numpy as np,re,pathlib
from skimage.measure import marching_cubes
from scipy.ndimage import map_coordinates
B='/root/bk/'
src=open(B+'geo_base.py').read().split("mc('front'")[0].replace("OUT=pathlib.Path(sys.argv[1])","OUT=pathlib.Path('/root/bk/geo2')")
exec(src)
def half(name,h,levels):
    ax=[np.arange(0,int(7.3/h)+1)*h,np.arange(-.36,1.05,h),np.arange(-2.86,2.86,h)]
    lo=np.array([a[0] for a in ax]);X,Y,Z=np.meshgrid(*[a.astype('f4') for a in ax],indexing='ij')
    F=front(X,Y,Z).astype('f4');del X,Y,Z
    from scipy.ndimage import gaussian_filter
    G=F if h>.02 else gaussian_filter(F,(.8,.8,.8),mode='nearest')     # 段々を消す
    g=np.gradient(G,h)
    for nm,l in levels:
        v,f,_,_=marching_cubes(G,l,spacing=(h,)*3,gradient_direction='ascent');c=(v/h).T
        n=np.stack([map_coordinates(q,c,order=1) for q in g],1);v=v+lo;n[v[:,0]<1e-6,0]=0;n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
        e=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        if (e*n[f[:,0]]).sum()<0:f=f[:,::-1]
        m=[-1,1,1];V=np.vstack([v,v*m]);N=np.vstack([n,n*m]);FF=np.vstack([f,f[:,::-1]+len(v)]);save(nm,V,N,FF)
half('front',.0125,[('front',0)])
half('fr_lo',.025,[('front_lo',0),('sh1',-.03),('sh2',-.07),('sh3',-.11),('sh4',-.15)])
