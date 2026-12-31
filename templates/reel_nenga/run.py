# python3 run.py 出力先 倍率 サンプル コマ,a:b:step,…   （mb=0 で動きのぶれ無し）
import sys,os; exec(open('/root/nenga/scene.py').read())
out,pct,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=[]
for q in sys.argv[4].split(','):
    r=[int(x) for x in q.split(':')]; F+=[r[0]] if len(r)==1 else list(range(*r))
if os.environ.get('PATCH'): exec(os.environ['PATCH'])
os.makedirs(out,exist_ok=True); mb=os.environ.get('MB','1')=='1'
for i in F:
    p=f'{out}/{i:04d}.exr'
    if os.path.exists(D+'STOP'): print('STOPPED'); break
    if os.path.exists(p) and not os.environ.get('FORCE'): continue
    t0=time.time(); setf(i/FPS,mb); t1=time.time(); render(p[:-4]+'_tmp.exr',spp,pct,thr=float(os.environ.get('THR','.04'))); os.replace(p[:-4]+'_tmp.exr',p); print('T',i,round(t1-t0,1),round(time.time()-t0,1),flush=True)
print('ALLDONE')
