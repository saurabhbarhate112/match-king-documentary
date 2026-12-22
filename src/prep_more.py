"""labels atlas, depth-assisted mattes, film frame sequences.  prep_more.py labels|matte|film"""
import cv2,numpy as np,os,sys,subprocess
P="assets/photos/"; rd=lambda f,m=1:cv2.imdecode(np.fromfile(f,np.uint8),m)
def crops(n,sel=None):
    im=rd(P+n+".jpg"); h,w=im.shape[:2]; hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); m=((hsv[...,1]>45)|(g<150)).astype('u1')*255; m[:int(h*.03)]=0; b=int(w*.012); m[:,:b]=m[:,-b:]=0; m[-b:]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25))); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((25,25))); c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); R=[]
    for q in c:
        if cv2.contourArea(q)<(w*.05)**2: continue
        r=cv2.minAreaRect(q); (cx,cy),(a,b_),t=r
        if t>45: a,b_,t=b_,a,t-90
        M=cv2.getRotationMatrix2D((cx,cy),t,1); x=cv2.warpAffine(im,M,(w,h),flags=cv2.INTER_CUBIC); a,b_=a*.965,b_*.965; R.append((cy,cx,x[int(cy-b_/2):int(cy+b_/2),int(cx-a/2):int(cx+a/2)]))
    R.sort(key=lambda r:(round(r[0]/(h*.12)),r[1])); return [r[2] for r in R]
def labels():
    for n in("labels_a","labels_b"):
        for i,c in enumerate(crops(n)): cv2.imwrite(f"work/lb_{n[-1]}{i:02d}.jpg",c,[1,94])
def matte():
    for n,lo,hi in(("ivar_1920",.18,.34),("mussolini",.25,.42)):
        a=cv2.imread(P+f"cut_{n}.png",-1); im=cv2.resize(rd(P+n+".jpg"),(a.shape[1],a.shape[0])); d=cv2.resize(cv2.imread(P+f"depth_{n}.png",-1).astype('f4')/65535,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
        g=cv2.ximgproc.guidedFilter(im,d,24,60.) if hasattr(cv2,"ximgproc") else d; m=np.clip((g-lo)/(hi-lo),0,1); m=m*m*(3-2*m); al=a[...,3]/255.; yy=np.linspace(0,1,a.shape[0])[:,None]; k=np.clip((yy-.42)/.12,0,1); al=np.maximum(al,m*k); a[...,3]=(al*255).astype('u1'); a[...,:3]=np.where((al>.5)[...,None],im,a[...,:3]); cv2.imwrite(P+f"cut_{n}.png",a); print(n,"depth pct",np.percentile(d,[5,25,50,75,95]).round(2))
def film():
    F=dict(steel=("sky1906",99.0,3.2),skyline=("sky1906",30.0,3.2),stk_crowd=("stockholm24",112.0,3.0),stk_boat=("stockholm24",300.0,3.0))
    for k,(f,s,d) in F.items():
        o=f"assets/film/{k}"; os.makedirs(o,exist_ok=True); subprocess.run(["ffmpeg","-y","-v","fatal","-ss",str(s),"-i",f"assets/footage/{f}.mp4","-t",str(d),"-vf","fps=30,scale=1280:-2:flags=lanczos,hqdn3d=1.5:1.5:3:3,unsharp=5:5:.5","-q:v","3",o+"/%03d.jpg"]); print(k,len(os.listdir(o)))
for a in sys.argv[1:]: globals()[a]()
