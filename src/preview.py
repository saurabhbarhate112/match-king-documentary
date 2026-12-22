"""stills: preview.py out.jpg shot@t,t2 shot2@t ... [-w 960] [-n 24] [-c 3]"""
import sys,time,importlib,cv2; from engine import *; from post import Post; import shots
a=sys.argv[1:]; opt=dict(w=800,n=20,c=3)
while '-' in [x[0] for x in a]: i=[x[0] for x in a].index('-'); opt[a[i][1:]]=int(a[i+1]); a=a[:i]+a[i+2:]
W,H=opt['w'],opt['w']*9//16; e=Engine(W,H,1536); P=Post(e); T_=[]
for x in a[1:]:
    n,ts=x.split('@'); t0=time.time(); s=shots.S[n](); b=time.time()-t0
    for t in map(float,ts.split(',')):
        t0=time.time(); acc=e.render(s,t,opt['n']); P.grade(acc,0,t,s.grade); im=P.final(t,grain=.03).copy()[...,::-1].copy(); print(n,t,f"build {b:.1f} render {time.time()-t0:.1f} luma {im.mean():.0f}",flush=True); cv2.putText(im,f"{n} {t:.2f}",(5,14),0,.45,(0,255,255),1); T_.append(im)
    e.free()
while len(T_)%opt['c']: T_.append(np.zeros_like(T_[0]))
c=opt['c']; cv2.imwrite(a[0],np.vstack([np.hstack(T_[i:i+c]) for i in range(0,len(T_),c)]),[1,88])
