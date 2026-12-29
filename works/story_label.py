# 実績のストーリー用：動画の下にお店のメンションの札を焼き込む
import sys,subprocess
from PIL import Image,ImageDraw,ImageFont
src,handle,out=sys.argv[1:4]; cy=float(sys.argv[4]) if len(sys.argv)>4 else .868
W,H=1080,1920; S=3
f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',46*S)
t='@'+handle; b=f.getbbox(t); w=b[2]-b[0]; h=100*S; pw=w+72*S
im=Image.new('RGBA',(pw+40*S,h+40*S),(0,0,0,0)); d=ImageDraw.Draw(im)
from PIL import ImageFilter
sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((20*S,24*S,20*S+pw,24*S+h),26*S,fill=(0,0,0,90)); im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(8*S))); d=ImageDraw.Draw(im)
d.rounded_rectangle((20*S,20*S,20*S+pw,20*S+h),26*S,fill=(255,255,255,255))
m=f.getmetrics(); d.text((20*S+36*S-b[0],20*S+h/2),t,font=f,fill=(24,24,24,255),anchor='lm')
im=im.resize((im.width//S,im.height//S),Image.LANCZOS); im.save('/tmp/lab.png')
x=(W-im.width)//2; y=int(H*cy-im.height/2)
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-i','/tmp/lab.png','-filter_complex',f'[0:v][1:v]overlay={x}:{y}','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',out],check=True)
