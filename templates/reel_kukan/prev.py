import sys,time; exec(open('/root/kukan/scene.py').read())
which=sys.argv[1].split(','); pct=int(sys.argv[2]); spp=int(sys.argv[3])
ST={'raw':['shell','shellF','L_cold'],'day':['shell']+FIN+['L_day'],**{l[2:]:['shell']+FIN+[l] for l in LIG}}
for w in which:
    if w=='lamp': M['paper'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.5
    if w!='raw':
        for k in ('l','r','b'): pass
    show(ST[w]); t=time.time(); render(f'{D}out/p_{w}.exr',spp,pct); print('TIME',w,time.time()-t,flush=True)
    M['paper'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
