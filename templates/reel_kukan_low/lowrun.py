exec(open('/root/kukan/low2.py').read())
os.makedirs(D+'lw',exist_ok=True)
A=135; NF=int(DUR*FPS); hi=list(range(A,NF,4))+[NF-1]
od=[]
def add(l):
    for i in l:
        if i not in od: od.append(i)
add(range(0,A,16)); add(hi[::5]); add(range(0,A,8)); add(range(0,A,4)); add(range(0,A,2)); add(range(1,48,2)); add(hi)
for i in od:
    p=f'{D}lw/{i:04d}.exr'
    if os.path.exists(p): continue
    if os.path.exists(D+'STOP'): break
    setup(i/FPS); t0=time.time(); h=i>=A; render(p,10 if h else 8,100 if h else 80,thr=.02); print('TIME',i,round(time.time()-t0,1),flush=True)
print('ALLDONE',flush=True)
