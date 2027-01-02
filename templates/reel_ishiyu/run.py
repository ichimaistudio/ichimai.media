# python3 run.py 出力先 倍率 サンプル コマ,a:b:step,…
import sys;exec(open('/root/ishiyu/anim.py').read())
out,pct,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);Q=[]
for q in sys.argv[4].split(','):
    r=[int(x) for x in q.split(':')];Q+=[r[0]] if len(r)==1 else list(range(*r))
os.makedirs(out,exist_ok=True);SH=.20;S.render.use_motion_blur=True;S.render.motion_blur_shutter=1.;S.render.motion_blur_position='START';S.frame_start=0;S.frame_end=9999
def frame(i):
    cam.animation_data_clear();last=None
    for j,dt in enumerate((-SH,SH)):
        camset((i+dt)/FPS);q=cam.rotation_quaternion.copy()
        if last is not None and last.dot(q)<0:q.negate();cam.rotation_quaternion=q
        last=q;cam.keyframe_insert('location',frame=10+j);cam.keyframe_insert('rotation_quaternion',frame=10+j)
    for l in cam.animation_data.action.layers:
        for s_ in l.strips:
            for cb in s_.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    objs(i);cd.lens=float(_c[2](i/FPS));S.frame_set(10)
for i in Q:
    p=f'{out}/{i:04d}.exr'
    if os.path.exists(D+'STOP'):print('STOPPED');break
    if os.path.exists(p):continue
    t0=time.time();frame(i);t1=time.time();render(p[:-4]+'_tmp.exr',spp,pct,float(os.environ.get('THR','.03')));os.replace(p[:-4]+'_tmp.exr',p);print('T',i,round(time.time()-t0,1),round(t1-t0,1),flush=True)
print('ALLDONE')
