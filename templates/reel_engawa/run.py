# python3 run.py 出力先 倍率 サンプル コマ,コマ,… ／ a:b:step
import sys;exec(open('/root/engawa/anim.py').read())
out,pct,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);L=[]
for q in sys.argv[4].split(','):
    r=[int(x) for x in q.split(':')];L+=[r[0]] if len(r)==1 else list(range(*r))
os.makedirs(out,exist_ok=True);bake(int(DUR*FPS)+2)
for i in L:
    p=f'{out}/{i:04d}.exr'
    if os.path.exists(D+'STOP'):print('STOPPED');break
    if os.path.exists(p):continue
    t0=time.time();S.frame_set(i);render(p[:-4]+'_tmp.exr',spp,pct,thr=float(os.environ.get('THR','.03')));os.replace(p[:-4]+'_tmp.exr',p);print('T',i,round(time.time()-t0,1),flush=True)
print('ALLDONE')
