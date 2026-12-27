exec(open('/root/kukan/anim.py').read())
S.cycles.use_denoising=True
for t in [float(x) for x in sys.argv[1].split(',')]:
    setup(t); t0=time.time(); render(f'{D}out/p_an{t}.exr',int(sys.argv[3]),int(sys.argv[2]),thr=.03); print('TIME',t,time.time()-t0,flush=True)
