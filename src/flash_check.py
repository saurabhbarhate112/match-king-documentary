"""flash_check.py film.mp4 [t0] : large-area flicker test, modelled on the general-flash rule of WCAG 2.3.1 (not a certified broadcast test).
The picture is split into nine areas. A flash is a pair of opposite steps of 0.10 or more in an area's mean relative luminance (darker side under 0.80).
The film fails if three areas make more than three flashes inside one second. Small things moving past do not change an area's mean, so they do not count."""
import cv2,sys,numpy as np
def lum(path):
    c=cv2.VideoCapture(path); fps=c.get(5); Y=[]
    while True:
        ok,f=c.read()
        if not ok: return np.array(Y),fps
        v=cv2.resize(f,(64,36),interpolation=cv2.INTER_AREA).astype(np.float32)/255; l=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); Y.append(l@np.array([.0722,.7152,.2126],np.float32))
def test(Y,fps):
    n=len(Y); W=int(round(fps)); B=Y[:,:,:63].reshape(n,3,12,3,21).mean((2,4)).reshape(n,9); out=np.zeros((n,9))
    for i in range(9):
        y=B[:,i]; lo=hi=y[0]; d=0; S=np.zeros(n)
        for k in range(1,n):
            hi=max(hi,y[k]); lo=min(lo,y[k])
            if d<=0 and y[k]-lo>=.1 and lo<.8: d=1; lo=hi=y[k]; S[k]=1
            elif d>=0 and hi-y[k]>=.1 and y[k]<.8: d=-1; lo=hi=y[k]; S[k]=1
        C=np.concatenate([[0],np.cumsum(S)]); out[:,i]=[(C[min(n,k+W)]-C[k])/2 for k in range(n)]
    return np.sort(out,1)[:,-3]   # flashes per second reached by three of the nine areas
if __name__=="__main__":
    Y,fps=lum(sys.argv[1]); t0=float(sys.argv[2]) if len(sys.argv)>2 else 0.; f=test(Y,fps); used=np.zeros(len(f),bool)
    while True:
        g=np.where(used,-1,f); k=int(g.argmax())
        if g[k]<2: break
        print(f"{t0+k/fps:7.2f}s  {f[k]:.1f} flashes in a second"); used[max(0,k-int(fps)):k+int(fps)]=True
    print("RESULT:","PASS" if f.max()<=3 else "FAIL",f"worst {f.max():.1f} (limit 3)")
