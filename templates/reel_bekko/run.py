"""本番。0〜2.9秒は 864幅、そこから 1080幅。描いたコマは飛ばす。STOP というファイルで止まる"""
import scene3 as S,common as C,bpy,os,time,numpy as np
from order import ORDER
R=S.setup((1080,1920),10);sc=R['sc'];r=sc.render
for f in range(-1,161):S.setcam(R,min(max(f,0)/30,C.END),key=f)
r.use_motion_blur=True;r.motion_blur_shutter=.4;tot=time.time();n=0
for f in ORDER:
    p=f'{C.B}fr/{f:04d}.exr'
    if os.path.exists(p):continue
    if os.path.exists(C.B+'STOP'):break
    l=f'{C.B}lm/{f:04d}.npy'
    while not os.path.exists(l):time.sleep(1)
    t=time.time();big=f>=88;r.resolution_x,r.resolution_y=(1080,1920) if big else (756,1344) if f<40 else (864,1536);sc.cycles.samples=40 if f==159 else 8 if big else 6
    S.setlight(R,f/30,np.load(l).astype('f4'));sc.frame_set(f);r.filepath=f'{C.B}fr/tmp_{f:04d}.exr';bpy.ops.render.render(write_still=True);os.replace(r.filepath,p);n+=1;print('F',f,round(time.time()-t,1),n,round(time.time()-tot),flush=True)
