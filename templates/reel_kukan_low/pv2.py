exec(open('/root/kukan/low2.py').read())
S.cycles.denoising_prefilter='FAST'; pct=int(sys.argv[2]); spp=int(sys.argv[3]); pre=sys.argv[4]
for x in sys.argv[1].split(','):
    t=float(x); setup(t); a=time.time(); render(f'{D}out/{pre}{t:.2f}.exr',spp,pct,thr=.03); print('TIME',t,round(time.time()-a,1),flush=True)
