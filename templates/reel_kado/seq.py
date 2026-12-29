import sys; exec(open('/root/kado/scene.py').read()); exec(open(D+'gobo.py').read()); from tl import *
def state(t,sunon=True,w=None):
    noren(t,hang(t),wind(t) if w is None else w,amp(t),col(t)); u=snowu(t); snow(u); l=L(t); ls=lights(1,l['d0'],l['d1'],l['lamp'],l['eave'],moon(t),sky(t)); c=SC+ls+(['snow'] if u>0 else [])
    if sunon and t>S0: sunpos(*AZEL,5,suncol(t)); gobo(edge(t)); c+=['L_sun','gobo']
    show(c)
if __name__=='__main__' and len(sys.argv)>3:
    for t in map(float,sys.argv[2].split(',')): state(t); render(f'{D}pv/s_{t:.2f}.exr',8,int(sys.argv[1]),eval(sys.argv[3]),.04)
