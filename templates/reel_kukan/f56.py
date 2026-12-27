exec(open('/root/kukan/anim.py').read())
setup(.45+56/30)
for o in COL['fin_soft'].objects:
    if o.name.startswith(('sheet2','matt')): o['g']=99.; o.update_tag()
render(D+'an/0056.exr',8,100,thr=.02); print('ok')
