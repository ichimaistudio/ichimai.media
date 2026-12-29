exec(open('/root/kukan/low2.py').read())
setup(DUR); S.render.use_motion_blur=False
for o,k in ((cam,'location'),(cam,'rotation_euler'),(cd,'lens')): o.keyframe_delete(k,frame=0);o.keyframe_delete(k,frame=1);o.keyframe_delete(k,frame=2)
camera((-.38,-1.85,.25),(-1.12,2.6,1.02),20.5)
cd.dof.use_dof=False; S.cycles.denoising_prefilter='ACCURATE'
a=sys.argv; render(a[1],int(a[2]),int(a[3]),thr=.01)
