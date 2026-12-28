# python3 mov.py 出力先 倍率% サンプル : 0〜132コマ。大きな間隔から埋める。描いたコマは飛ばす
import sys; exec(open('/root/kihako/anim.py').read())
out,pct,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); N=133
os.makedirs(out,exist_ok=True); bake(N); show(['fin','in','set','props','gobo','L_sun','L_up','L_dn','L_ev'])
for n in('bulb','bulb2'): M[n].node_tree.nodes['E'].inputs[1].default_value=8
o=[]
for st in(12,6,3,1): o+=[i for i in range(0,N,st) if i not in o]
for i in o:
    p=f'{out}/{i:04d}.exr'
    if os.path.exists(p): continue
    goto(i); t0=time.time(); render(p,spp,pct,thr=.04); print('T',i,round(time.time()-t0,1),flush=True)
print('ALLDONE')
