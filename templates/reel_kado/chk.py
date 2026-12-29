exec(open('/root/kado/scene.py').read()); from tl import *
a=np.empty(Iq.size*3,np.float32); o=[]
for i in list(range(0,96))+list(range(214,337)):
    t=i/30; noren(t,hang(t),wind(t),amp(t),col(t)); m=[]
    for k in range(3): NO[k].data.vertices.foreach_get('co',a); m.append(a.reshape(-1,3)[:,1].max())
    if max(m)>-.019: o.append((i,[round(float(x),3) for x in m]))
print('CHK',o)
