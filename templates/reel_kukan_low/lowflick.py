import subprocess,numpy as np,sys
p=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','scale=270:480','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,480,270).astype(float); m=a.mean((1,2)); d=np.abs(np.diff(a,axis=0)).mean((1,2)); dd=np.diff(m)
print('n',len(a)); print('mean',np.round(m[::10],1)); print('diff',np.round(d,2).tolist())
r=[(i+1,round(d[i],2)) for i in range(2,len(d)-2) if d[i]>1.35*np.median(d[i-2:i+3])+.12]; print('spike',r)
print('sign flips',[(i+1,round(dd[i],2),round(dd[i+1],2)) for i in range(len(dd)-1) if dd[i]*dd[i+1]<0 and min(abs(dd[i]),abs(dd[i+1]))>.15])
