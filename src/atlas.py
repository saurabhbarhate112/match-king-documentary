"""label atlases (portrait 4x2, landscape 2x2) + portrait house label"""
import sys; sys.path.insert(0,"src"); sys.argv=sys.argv[:1]
import cv2,numpy as np; from PIL import Image,ImageDraw; import papers as pp
rd=lambda f:cv2.imdecode(np.fromfile(f,np.uint8),1); ccw=lambda i:cv2.rotate(i,cv2.ROTATE_90_COUNTERCLOCKWISE)
L=[rd("work/lb_a02.jpg"),ccw(rd("work/lb_a12.jpg")),rd("work/lb_a13.jpg"),rd("work/lb_a14.jpg"),ccw(rd("work/lb_a17.jpg")),ccw(rd("work/lb_a20.jpg")),rd("work/lb_a22.jpg"),ccw(rd("work/lb_b00.jpg"))]
c=[cv2.resize(x,(720,1050),interpolation=cv2.INTER_CUBIC) for x in L]; cv2.imwrite("assets/photos/atlas_p.jpg",np.vstack([np.hstack(c[:4]),np.hstack(c[4:])]),[1,93])
# box fronts photographed at a slight angle -> rectify by minAreaRect of the bright area
def front(n,q):
    im=rd(f"assets/photos/{n}.jpg"); h,w=im.shape[:2]; p=np.float32([[x*w,y*h] for x,y in q]); W,H=1050,700; return cv2.warpPerspective(im,cv2.getPerspectiveTransform(p,np.float32([[0,0],[W,0],[W,H],[0,H]])),(W,H),flags=cv2.INTER_CUBIC)
F=[front("label_ship",[(.292,.170),(.846,.178),(.842,.655),(.290,.640)]),front("label_hammock",[(.180,.185),(.668,.185),(.664,.630),(.182,.632)]),cv2.resize(rd("work/lb_b05.jpg"),(1050,700)),cv2.resize(ccw(rd("work/lb_b03.jpg")),(1050,700))]
cv2.imwrite("assets/photos/atlas_l.jpg",np.vstack([np.hstack(F[:2]),np.hstack(F[2:])]),[1,93])
W,H=1440,2100; im=pp.paper(W,H,(238,216,160),92,.16); G=np.zeros((H,W),'u1'); cv2.rectangle(G,(40,40),(W-40,H-40),255,-1); cv2.rectangle(G,(84,84),(W-84,H-84),0,14); cv2.ellipse(G,(W//2,H//2-60),(560,640),0,0,360,0,-1); cv2.rectangle(G,(120,1640),(W-120,1960),0,-1); im=pp.ink(im,Image.fromarray(G),(168,30,20),.3,20)
a=np.zeros((H,W),'u1'); cv2.ellipse(a,(W//2,H//2-60),(540,620),0,0,360,255,7,cv2.LINE_AA); cv2.ellipse(a,(W//2,H//2-60),(518,598),0,0,360,255,3,cv2.LINE_AA)
for i in range(72):
    t=i/72*2*np.pi; k,s=np.cos(t),np.sin(t); cv2.line(a,(int(W/2+k*395),int(H/2-60+s*455)),(int(W/2+k*505),int(H/2-60+s*583)),150,4,cv2.LINE_AA)
K=Image.fromarray(a); d=ImageDraw.Draw(K); cx,y=W/2,560; s=1.35
d.polygon([(cx+x*s,y+q*s) for x,q in((-170,170),(-205,0),(-105,85),(-52,-32),(0,72),(52,-32),(105,85),(205,0),(170,170))],fill=255); d.rectangle((cx-170*s,y+186*s,cx+170*s,y+212*s),fill=255)
pp.ctext(d,880,"THE",pp.OB,90,W,track=26); pp.ctext(d,960,"MATCH","AbrilFatface-Regular.ttf",250,W,maxw=780); pp.ctext(d,1180,"KING","AbrilFatface-Regular.ttf",250,W,maxw=640); pp.ctext(d,1690,"SAFETY MATCHES",pp.OB,104,W,track=6); pp.ctext(d,1820,"SWEDEN",pp.OB,92,W,track=20)
pp.ink(im,K,(26,20,20),.25,21).save("assets/papers/label_p.jpg",quality=94)
