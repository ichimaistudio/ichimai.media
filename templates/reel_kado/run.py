import sys; sys.argv=['x']; exec(open('/root/kado/seq.py').read())
def go(p,f,*a):
    p=D+p
    if os.path.exists(p): return
    t0=time.time(); f(); render(p,*a); print('T',p[-14:],round(time.time()-t0,1),TZ(),flush=True)
def TZ(): return time.strftime('%H:%M:%S')
def st(name,l,sn=0,**k):
    def f():
        noren(3.4,(0,0,0),(0,0,0),1,'ai'); snow(sn); show(SC+lights(**l)); 
    go(f'st/{name}.exr',f,14,100,None,.02)
CE=(120,430,960,1480); CM=(130,440,950,1160)
E_=lambda i:go(f'ev/{i:04d}.exr',lambda:state(i/FPS),8,100,CE,.03)
N_=lambda i:go(f'nt/{i:04d}.exr',lambda:state(i/FPS,False),8,100,None,.03)
M_=lambda i:go(f'mo/{i:04d}.exr',lambda:state(i/FPS),8,100,None,.03)
W_=lambda i:go(f'sw/{i:04d}.exr',lambda:state(i/FPS),8,100,CM,.03)
os.makedirs(D+'sw',exist_ok=True)
NI=sorted(set(list(range(106,142,2))+list(range(142,195,4))+[194])); NE=96; MI=range(194,242); WI=list(range(240,262))+list(range(262,337,2))
# まず粗く全体
for i in range(0,NE,12): E_(i)
for i in NI[::8]: N_(i)
for i in MI[::8]: M_(i)
st('sky',dict(sky=1)); st('d0',dict(d0=1)); st('d1',dict(d1=1)); st('lamp',dict(lamp=1)); st('eave',dict(eave=1)); st('moon',dict(moon=1))
go('st/fin.exr',lambda:state(11.0),20,100,None,.015)
for s_ in(4,2,1):
    for i in range(0,NE,s_): E_(i)
    for i in NI[::s_]: N_(i)
    for i in MI[::s_]: M_(i)
    if s_<=2:
        for i in WI[::s_]: W_(i)
for i in WI: W_(i)
print('ALLDONE')
