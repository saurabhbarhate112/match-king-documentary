"""contact sheet: sheet.py out.jpg W cols video@step[:start[:n]] | image images..."""
import sys,cv2,numpy as np
o,W,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); T=[]
def add(im,l):
    h,w=im.shape[:2]; im=cv2.resize(im,(W,int(W*h/w)),interpolation=cv2.INTER_AREA); cv2.putText(im,l,(4,16),0,.5,(0,0,0),3); cv2.putText(im,l,(4,16),0,.5,(0,255,255),1); T.append(im)
for a in sys.argv[4:]:
    if "@" in a:
        f,r=a.split("@"); r=[float(x) for x in r.split(":")]; c=cv2.VideoCapture(f); fps=c.get(5); n=c.get(7); t=r[1] if len(r)>1 else 0; k=0
        while t*fps<n and (len(r)<3 or k<r[2]): c.set(1,int(t*fps)); ok,im=c.read(); t0=t; t+=r[0]; k+=1; ok and add(im,f"{t0:.1f}")
    else: add(cv2.imdecode(np.fromfile(a,np.uint8),1),a.replace("\\","/").split("/")[-1])
H=max(t.shape[0] for t in T); T=[cv2.copyMakeBorder(t,0,H-t.shape[0],0,0,0) for t in T]
while len(T)%C: T.append(np.zeros_like(T[0]))
cv2.imwrite(o,np.vstack([np.hstack(T[i:i+C]) for i in range(0,len(T),C)]),[1,80])
