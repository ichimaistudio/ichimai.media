"""表紙の絵。python3 cover.py <秒> <サンプル> <出力.exr>"""
import scene3 as S,caus,light,common as C,bpy,sys
t,spp,out=float(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
D=caus.Tr().run(C.sun(t),12.,gob=lambda x,y:light.gobo(x,y,t));R=S.setup((1080,1920),spp);S.setcam(R,t);S.setlight(R,t,D);R['sc'].render.filepath=out;bpy.ops.render.render(write_still=True)
