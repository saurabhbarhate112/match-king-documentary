import sys,subprocess,numpy as np
for n in sys.argv[1:]:
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"assets/music/{n}.mp3","-ac","1","-ar","22050","-f","f32le","-"],capture_output=True).stdout; x=np.frombuffer(raw,"f4"); sr=22050; k=len(x)//(sr*4)
    B=x[:k*sr*4].reshape(k,-1); db=20*np.log10(np.sqrt((B**2).mean(1))+1e-6); F=np.abs(np.fft.rfft(x[:len(x)//1024*1024].reshape(-1,1024)*np.hanning(1024),axis=1)); fl=np.maximum(np.diff(np.log1p(F*3),axis=0),0).mean(1); fl=fl-fl.mean(); lo=int(60/180*sr/1024); hi=int(60/50*sr/1024); ac=np.correlate(fl,fl,"full")[len(fl)-1:]; L=np.arange(lo,hi+1); b=L[np.argmax(ac[L])]
    f=np.fft.rfftfreq(1024,1/sr); c=(F*f).sum(1)/(F.sum(1)+1e-9); w=43*2; cen=[int(c[i*len(c)//k:(i+1)*len(c)//k].mean()/100) for i in range(k)]
    print(f"{n} {len(x)/sr:.0f}s bpm~{60*sr/1024/b:.0f} str {ac[b]/ac[0]:.2f}\n  dB/4s: "+" ".join(f"{v:.0f}" for v in db)+"\n  cen:   "+" ".join(map(str,cen)))
