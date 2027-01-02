# python3 run.py 出力先 倍率 サンプル コマ,コマ,a:b:step
import sys;exec(open('/root/kage/anim.py').read())
out,pct,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);F=[]
for q in sys.argv[4].split(','):
    r=[int(x) for x in q.split(':')];F+=[r[0]] if len(r)==1 else list(range(*r))
os.makedirs(out,exist_ok=True);SHT=.22      # シャッターの半分（コマ）
S.render.use_motion_blur=True;S.render.motion_blur_shutter=1.;S.render.motion_blur_position='START';S.frame_start=0;S.frame_end=9999
AN=[KID,NUM,cam]+[e for e,_ in BL]
for o in AN:o.rotation_mode='QUATERNION'
def key(o,m,f,last):
    l,q,s=m.decompose()
    if last is not None and last.dot(q)<0:q=-q
    o.location=l;o.rotation_quaternion=q;o.scale=s
    for p in('location','rotation_quaternion','scale'):o.keyframe_insert(p,frame=f)
    return q
def lin(a):
    for lay in a.layers:
        for st_ in lay.strips:
            for cb in st_.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
def frame(i):
    f0=10;L={}
    for o in AN:o.animation_data_clear()
    for j,dt in enumerate((-SHT,SHT)):
        t=(i+dt)/FPS;objs(t);camset(t)
        for o in AN:L[o.name]=key(o,o.matrix_basis.copy(),f0+j,L.get(o.name))
    for o in AN:lin(o.animation_data.action)
    t=i/FPS;c_=cam.matrix_basis.copy();camset(t);cam.matrix_basis=c_        # ピントとレンズの寄せは、まん中の値
    if SDW.data.shape_keys:SDW.shape_key_clear()
    a,b=shv((i-SHT)/FPS),shv((i+SHT)/FPS);SDW.data.vertices.foreach_set('co',a.ravel());SDW.data.update()
    if np.abs(a-b).max()>1e-5:
        SDW.shape_key_add(name='Basis');kb=SDW.shape_key_add(name='b');kb.data.foreach_set('co',b.ravel());kb.value=0;kb.keyframe_insert('value',frame=f0);kb.value=1;kb.keyframe_insert('value',frame=f0+1);lin(SDW.data.shape_keys.animation_data.action)
    S.frame_set(f0)
for i in F:
    p=f'{out}/{i:04d}.exr'
    if os.path.exists(D+'STOP'):print('STOPPED');break
    if os.path.exists(p):continue
    t0=time.time();frame(i);render(p[:-4]+'_tmp.exr',spp,pct,thr=float(os.environ.get('THR','.04')));os.replace(p[:-4]+'_tmp.exr',p);print('T',i,round(time.time()-t0,1),flush=True)
print('ALLDONE')
