# 低い位置のカメラ：灯りだけの夜（r46）
import sys,time; exec(open('/root/kukan/scene.py').read())
GAIN=dict(step=1.5,bed=1.7,nic=2.1,alc=2.3,coveA=2.5,coveB=2.5,coveC=2.5,lamp=1.0); K0=1.28
BASE={o.name:o.data.energy for c in LIG for o in COL[c].objects if o.type=='LIGHT'}
PE=M['paper'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
for o in COL['L_day'].objects: o.data.color=(.74,.87,1.0)
def lights(w,day=.075):  # w: 灯りごとの 0〜1
    for c in LIG:
        k=c[2:]; g=day if k=='day' else (w.get(k,0)*GAIN[k]*K0 if k in GAIN else 0)
        COL[c].hide_render = g<=1e-4
        for o in COL[c].objects:
            if o.type=='LIGHT': o.data.energy=BASE[o.name]*g
    PE.default_value=1.5*K0*w.get('lamp',0)
def camera(p,q,lens,shift=(0,0),roll=0,dof=None,f=2.8):
    d=(V(q)-V(p)); cam.location=p; e=d.to_track_quat('-Z','Y').to_euler(); cam.rotation_euler=e
    cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.lens=lens; cd.shift_x,cd.shift_y=shift
    cd.dof.use_dof=bool(dof)
    if dof: cd.dof.focus_distance=dof; cd.dof.aperture_fstop=f
show(['shell']+FIN+LIG)
