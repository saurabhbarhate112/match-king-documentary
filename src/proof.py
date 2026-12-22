"""proof.py outdir k of N frame,frame,... : full-quality 4K stills, share k of N (used by the workflow's proof mode)"""
import sys,os,math,time,cv2; from engine import *; from post import Post; import shots,edit
d,k,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a=sys.argv[4]; F=sorted({int(x) for x in a.split(",")}) if "/" not in a else sorted(set(range(0,3600,int(a.split("/")[1])))|{int(x) for x in a.split("/")[2:]})
F=[F[i] for i in range(len(F)*k//N,len(F)*(k+1)//N)]; os.makedirs(d,exist_ok=True); e=Engine(3840,2160,2048); P=Post(e); live={}; print(e.rend,F,flush=True)
for f in F:
    t=f/30.; A,B,kind,p,pr=edit.at(t); need=[x for x in(A,B) if x]; t0=time.time()
    if set(live)-set(need): live={n:v for n,v in live.items() if n in need}; e.free()
    for slot,x in enumerate((A,B)):
        if x:
            if x not in live: live[x]=shots.S[x]()
            P.grade(e.render(live[x],t,48),slot,t,live[x].grade)
    j=(math.sin(t*3.1)+math.sin(t*7.7))*.00012; im=P.final(t,kind,p,q=(*pr.get('q',(.5,.5)),0,0),dir=pr.get('dir',(1.,0.)),grain=.042,weave=(j,j*.7)); cv2.imwrite(f"{d}/f{f:04d}.jpg",im[:,:,::-1],[1,93]); print(f,A,B or "",round(time.time()-t0,1),"s",flush=True)
