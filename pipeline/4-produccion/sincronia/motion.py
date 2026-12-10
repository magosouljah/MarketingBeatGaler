import sys, subprocess, numpy as np
path=sys.argv[1]; W=int(sys.argv[2]); H=int(sys.argv[3]); t0=float(sys.argv[4]); t1=float(sys.argv[5])
p=subprocess.run(["ffmpeg","-v","error","-ss",str(t0),"-to",str(t1),"-i",path,"-vf",f"scale={W}:{H},format=gray","-f","rawvideo","-"],capture_output=True)
f=np.frombuffer(p.stdout,np.uint8).reshape(-1,H,W).astype(np.float32)
win=np.outer(np.hanning(H),np.hanning(W))
def pc(a,b):
    A=np.fft.fft2(a*win);B=np.fft.fft2(b*win);R=A*np.conj(B);R/=np.abs(R)+1e-9
    r=np.fft.ifft2(R).real; y,x=np.unravel_index(r.argmax(),r.shape)
    if y>H/2:y-=H
    if x>W/2:x-=W
    return x,y,r.max()
d=np.array([pc(f[i+1],f[i]) for i in range(len(f)-1)])
dx,dy,c=d[:,0],d[:,1],d[:,2]
scale=720/W
dx*=scale; dy*=scale
k=9
def sm(v): return np.convolve(v,np.ones(k)/k,mode='same')
jx=dx-sm(dx); jy=dy-sm(dy)
print(f"{path.split('/')[-1]} {t0}-{t1}s frames={len(f)}")
print(" vel px/frame (720px) dx: mean %.1f max %.1f | dy: mean %.1f max %.1f"%(np.abs(dx).mean(),np.abs(dx).max(),np.abs(dy).mean(),np.abs(dy).max()))
print(" jitter residual rms px/frame x %.2f y %.2f  corr-peak mean %.3f"%(jx.std(),jy.std(),c.mean()))
print(" dx seq:", " ".join(f"{v:.0f}" for v in dx))
print(" dy seq:", " ".join(f"{v:.0f}" for v in dy))
