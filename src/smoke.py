"""one small frame of every shot -> contact sheet (checks that every asset loads on this machine)"""
import sys,time,cv2,numpy as np; from engine import *; from post import Post; import shots,edit
e=Engine(480,270,1024); P=Post(e); T=[]; seen=set(); print(e.rend)
for k,(t0,n,*_) in enumerate(edit.EDIT):
    if n in seen: continue
    seen.add(n); t=t0+.62*((edit.EDIT[k+1][0] if k+1<len(edit.EDIT) else 120)-t0); s=shots.S[n](); t1=time.time(); P.grade(e.render(s,t,10),0,t,s.grade); im=P.final(t,0,0.)[:,:,::-1].copy(); print(n,f"{t:.2f} luma {im.mean():.0f} {time.time()-t1:.1f}s",flush=True); cv2.putText(im,f"{n} {t:.1f}",(6,18),0,.5,(0,255,255),1); T.append(im); e.free()
while len(T)%6: T.append(np.zeros_like(T[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+6]) for i in range(0,len(T),6)]),[1,85])
