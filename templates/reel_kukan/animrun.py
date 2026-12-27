exec(open('/root/kukan/anim.py').read())
os.makedirs(D+'an',exist_ok=True)
# 大きな間隔から埋めていく（途中で止まっても全体が見える）
N=82; order=[]
for st in (8,4,2,1): order+=[i for i in range(0,N,st) if i not in order]
for i in order:
    p=f'{D}an/{i:04d}.exr'
    if os.path.exists(p): continue
    setup(.45+i/30); t0=time.time(); render(p,8,100,thr=.02); print('TIME',i,time.time()-t0,flush=True)
print('ALLDONE',flush=True)
