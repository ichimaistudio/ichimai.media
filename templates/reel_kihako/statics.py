# 光ごとの1枚絵（止まったあと）と、日が傾く間の日差しだけの連番。python3 statics.py st  /  python3 statics.py sun
import sys; exec(open('/root/kihako/anim.py').read())
os.makedirs(D+'st2',exist_ok=True); os.makedirs(D+'sn2',exist_ok=True)
setup(4.4); d,e=day(4.4); branch(d,4.4); BASE=['fin','in','set','props']
if sys.argv[1]=='st':
    for n in sys.argv[2].split(','):
        p=f'{D}st2/{n}.exr'
        if os.path.exists(p): continue
        for b in('bulb','bulb2'): M[b].node_tree.nodes['E'].inputs[1].default_value=dict(up=60*(b=='bulb'),dn=60*(b=='bulb2')).get(n,0)
        bg.inputs[1].default_value=.38 if n=='sky' else 0
        show(BASE+(['L_'+n] if n!='sky' else [])); t0=time.time(); render(p,20 if n!='sky' else 14,100,thr=.02); print('T',n,round(time.time()-t0,1),flush=True)
else:
    bg.inputs[1].default_value=0; show(BASE+['gobo','L_sun']); BR.visible_camera=False; P['branch2'].visible_camera=False; o=[]
    for s in(8,4,2,1): o+=[i for i in range(133,182,s) if i not in o]
    for i in o:
        p=f'{D}sn2/{i:04d}.exr'
        if os.path.exists(p): continue
        d,e=day(i/FPS); branch(d,i/FPS); t0=time.time(); render(p,8,100,thr=.04); print('T',i,round(time.time()-t0,1),flush=True)
print('ALLDONE')
