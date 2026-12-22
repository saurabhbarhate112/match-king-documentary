"""Archive photo prep: alpha cut-outs (rembg/isnet) and monocular depth (Depth Anything V2 small), all offline.
usage: prep_photos.py cut:name[:x0,y0,x1,y1] depth:name ..."""
import sys,cv2,numpy as np,glob,os,onnxruntime as ort
P="assets/photos/"; ims={}
def load(n):
    f=[x for x in glob.glob(P+n+".*") if x[-4:] in(".jpg",".png")][0]; return cv2.imdecode(np.fromfile(f,np.uint8),cv2.IMREAD_COLOR)
sess=dep=None
for a in sys.argv[1:]:
    k,n,*r=a.split(":"); im=load(n)
    if max(im.shape)>4096: im=cv2.resize(im,None,fx=4096/max(im.shape),fy=4096/max(im.shape),interpolation=cv2.INTER_AREA)
    if k=="cut":
        if r: h,w=im.shape[:2]; x=[float(v) for v in r[0].split(",")]; im=im[int(x[1]*h):int(x[3]*h),int(x[0]*w):int(x[2]*w)]
        from rembg import new_session,remove; sess=sess or new_session("isnet-general-use")
        m=remove(im,session=sess,only_mask=True,post_process_mask=False); m=cv2.GaussianBlur(m,(0,0),.8); out=np.dstack([im,m]); o=n+(r[1] if len(r)>1 else "")
        # bleed foreground colour outwards so edges never pick up the old backdrop
        fg=im.astype("f4"); w=(m>200).astype("f4"); num=cv2.GaussianBlur(fg*w[...,None],(0,0),6); den=cv2.GaussianBlur(w,(0,0),6)[...,None]; e=(m<=200)[...,None]; out[...,:3]=np.where(e&(den>.01),num/np.maximum(den,.01),fg).clip(0,255)
        cv2.imwrite(P+"cut_"+o+".png",out); print("cut",o,out.shape,f"{(m>128).mean():.2f}",flush=True)
    else:
        dep=dep or ort.InferenceSession("D:/tools/depth_anything_v2_vits.onnx",providers=["CPUExecutionProvider"])
        h,w=im.shape[:2]; s=700/max(h,w); W,H=[max(14,int(round(v*s/14))*14) for v in (w,h)]; x=cv2.cvtColor(cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB).astype("f4")/255; x=(x-[.485,.456,.406])/[.229,.224,.225]
        d=dep.run(None,{dep.get_inputs()[0].name:x.transpose(2,0,1)[None].astype("f4")})[0].squeeze(); d=(d-d.min())/(d.max()-d.min()); d=cv2.resize(d,(1024,int(1024*h/w)),interpolation=cv2.INTER_CUBIC).clip(0,1)
        cv2.imwrite(P+"depth_"+n+".png",(d*65535).astype("u2")); print("depth",n,flush=True)
