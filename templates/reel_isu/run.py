# python3 run.py st|tex|gl 出力先 倍率 サンプル コマ,コマ,… ／ a:b:step    st=写真室  tex=ガラスにうつす絵  gl=写真機のうしろ
import sys;exec(open('/root/shashin/anim.py').read())
kind,out,pct,spp=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);F=[]
for q in sys.argv[5].split(','):
    r=[int(x) for x in q.split(':')];F+=[r[0]] if len(r)==1 else list(range(*r))
if kind=='gl': exec(open('/root/shashin/vcam.py').read())
os.makedirs(out,exist_ok=True); SHT=.22      # シャッターの半分（コマ）
S.render.use_motion_blur=True; S.render.motion_blur_shutter=1.; S.render.motion_blur_position='START'; S.frame_start=0; S.frame_end=9999
AN=[P[n] for n in MV]+[RO[k] for k in RO]+[cam]
for o in AN: o.rotation_mode='QUATERNION'
def key(o,m,f,last):
    l,q,s=m.decompose()
    if last is not None and last.dot(q)<0: q=-q
    o.location=l;o.rotation_quaternion=q;o.scale=s
    for p in('location','rotation_quaternion','scale'): o.keyframe_insert(p,frame=f)
    return q
def frame(n,i):      # コマ n*10 → n*10+1 の間に、シャッターの間の動きを入れる
    f0=10; L={}
    for o in AN: o.animation_data_clear()
    cd.animation_data_clear()
    for j,dt in enumerate((-SHT,SHT)):
        t=(i+dt)/FPS; objs(t); (gcam if kind=='gl' else camset)(t)
        if kind=='tex': cd.lens*=.97
        for o in AN:
            L[o.name]=key(o,o.matrix_basis.copy(),f0+j,L.get(o.name))
    for o in AN:
        for lay in o.animation_data.action.layers:
            for st_ in lay.strips:
                for cb in st_.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    t=i/FPS
    for k in('pA','pB','pC'):
        o=SH[k]; me=o.data; vis=TD[k]<t; o.hide_render=not vis; mv=vis and t-TD[k]<TL+1.4
        for q in RO[k].children: q.hide_render=not(vis and sroll(k,t)<SMAX[k]-.01)
        if me.shape_keys: o.shape_key_clear()
        a,_=sheetv(k,sroll(k,t-SHT/FPS),t-SHT/FPS-TD[k]); b,uv=sheetv(k,sroll(k,t+SHT/FPS),t+SHT/FPS-TD[k]); me.vertices.foreach_set('co',a.astype(np.float32).ravel()); ix=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',ix); me.uv_layers[0].data.foreach_set('uv',uv.astype(np.float32)[ix].ravel()); me.update()
        if mv:
            o.shape_key_add(name='Basis'); kb=o.shape_key_add(name='b'); kb.data.foreach_set('co',b.astype(np.float32).ravel()); kb.value=0; kb.keyframe_insert('value',frame=f0); kb.value=1; kb.keyframe_insert('value',frame=f0+1)
    S.frame_set(f0)
SZ=(1080,1350) if kind=='tex' else (1080,1920)
for n,i in enumerate(F):
    p=f'{out}/{i:04d}.exr'
    if os.path.exists(D+'STOP'):print('STOPPED');break
    if os.path.exists(p):continue
    t0=time.time();frame(n,i)
    if kind=='gl':
        g_=f'{D}tex2/{i:04d}.exr'; im=bpy.data.images.load(g_); old=GT.image; GT.image=im
        if old: bpy.data.images.remove(old)
    render(p[:-4]+'_tmp.exr',spp,pct,thr=float(os.environ.get('THR','.04')),size=SZ);os.replace(p[:-4]+'_tmp.exr',p);print('T',i,round(time.time()-t0,1),flush=True)
print('ALLDONE')
