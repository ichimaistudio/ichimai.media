import caus,light,common as C,numpy as np,os
from tau import *
T=caus.Tr()
for f in range(F0+1,F1):
    p=f'{C.B}lm2/{f:04d}.npy';t=tau(f)/30
    if os.path.exists(p):continue
    x=T.run(C.sun(t),4.5,gob=lambda x,y:light.gobo(x,y,t));np.save(p+'.tmp.npy',x.astype('f2'));os.replace(p+'.tmp.npy',p);print(f,flush=True)
