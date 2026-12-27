import sys,time; exec(open('/root/kukan/scene.py').read())
os.makedirs(D+'st',exist_ok=True); os.makedirs(D+'rg',exist_ok=True)
DV=bpy.data.objects['duvet']; LD=bpy.data.objects['Lday'].data; E0=LD.energy
import json
def go(p,*a,**k):
    if os.path.exists(p): return
    t=time.time(); render(p,*a,**k); print('TIME',os.path.basename(p),time.time()-t,flush=True)
PE=M['paper'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
F0=[c for c in FIN if c not in('fin_water','fin_peb')]; SPP=int(os.environ.get('SPP','32'))
what=sys.argv[1].split(',')
# 湯の水位・玉砂利・掛け布（動く所だけ切り出して描く）
P=bpy.data.objects
nW=52; nT=34; nP=46
def region(kind,i):
    if kind=='water':
        x=i/(nW-1); lv=1-(1-x)**1.9; W.location.z=-.60+(.565)*lv
        n=M['water'].node_tree.nodes; n['rip'].inputs['W'].default_value=1.7*(1-(1-x)**2)+0*x; n['ripb'].inputs['Distance'].default_value=.0022+.007*(1-x)**1.5
    if kind=='throw':
        k=[0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,22,24,26,28,30,33,36,40,45,52,60,72,89][i]
        DV.data.vertices.foreach_set('co',CL[k].ravel()); DV.data.update()
    if kind=='peb':
        up=(M4[20:,:,2,3].max(0)>.12)
        for j,o in enumerate(COL['fin_peb'].objects): o.hide_render=bool(up[j]); o.matrix_world=Matrix(M4[i,j].tolist())
M4=np.load(D+'peb.npz')['M']; CL=np.load(D+'soft.npz')['P']
BD=dict(water=(.18,1,0,.315),throw=(.45,.72,.38,.60),peb=(0,.15,.16,.47))
def final():
    region('water',nW-1); W.location.z=-.035; region('throw',nT-1); DV.data.vertices.foreach_set('co',CL[-1].ravel()); DV.data.update(); region('peb',149)
for w in what:
    LD.energy=E0; DV.hide_render=False; final(); PE.default_value=1.5 if w=='lamp' else 0
    if w=='D0' or w.startswith('r_'):
        LD.energy=E0*.45; DV.hide_render=True
        if w=='D0': show(['shell','L_day','L_sun']+F0); go(D+'st/D0.exr',SPP)
        else:
            k=w[2:]; show(['shell','L_day','L_sun']+F0+{'water':['fin_water'],'throw':[],'peb':['fin_peb']}[k]); DV.hide_render= k!='throw'
            for i in range(dict(water=nW,throw=nT,peb=nP)[k]): region(k,i); go(f'{D}rg/{k}{i:03d}.exr',12,border=BD[k])
    elif w=='data':
        S.cycles.use_denoising=False
        show(['shell']+FIN+['L_day']); go(D+'st/data1.exr',4,data=True)
        DV.hide_render=True; show(['shell','L_day']+F0); go(D+'st/data0.exr',4,data=True); S.cycles.use_denoising=True
    else:
        show(['shell']+FIN+['L_'+w]); go(f'{D}st/{w}.exr',SPP)
print('ALLDONE',flush=True)
