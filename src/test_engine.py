import sys,time,cv2,numpy as np; sys.path.insert(0,"src")
from kit import *; from post import Post
W,H,N=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
e=Engine(W,H); P=Post(e); print(e.rend); sc=Scene()
wood=Mat(tex=A('tex','dark_wood_diff.jpg'),nrm=A('tex','dark_wood_nor.jpg'),arm=A('tex','dark_wood_arm.jpg'),rough=.7,tile=(2,2,0,0),base=(.8,.7,.6))
sc.add(grid(14,14,plane='xz'),wood)
import os
if os.path.exists(A('photos','ivar_1920.jpg')):
    sc.add(grid(2.3,2.95),Mat(tex=A('photos','ivar_1920.jpg'),rough=.5),M((0,1.5,-1),(-8,0,0)))
sc.add(text3d("THREE OUT OF FOUR",'Anton-Regular.ttf',.62,.14,.012),Mat(base=(.75,.6,.35),rough=.32,metal=1.),M((0,.0,.6),(0,-12,0)))
sc.add(box(1.1,.32,.8),Mat(base=(.5,.1,.05),rough=.5),M((-1.9,.16,1.),(0,28,0)))
sc.add(lathe([(0,0),(.35,0),(.36,.03),(.3,.07),(.08,.12),(.06,.5),(.1,.9),(.0,.95)]),Mat(base=(.9,.65,.25),metal=1.,rough=.25),M((2.0,0,.9)))
sc.lights=[Light((-3,4.2,2.5),(0,.7,0),(1,.62,.30),14,.35,70,ref=4),Light((3.5,2.5,-3.5),(0,1,0),(.35,.55,1.),10,.5,80,ref=4)]
sc.env=None; sc.fog=(.06,0.,.4,.6); sc.fog_col=(.004,.005,.008); sc.center=(0,.8,0); sc.radius=6
import cv2 as cv
hd=cv.imdecode(np.fromfile(A('tex','combination_room.hdr'),np.uint8),cv.IMREAD_UNCHANGED)[...,::-1].astype('f4').copy(); sc.env=np.minimum(hd,20); sc.env_i=.25
rs=np.random.RandomState(1); dp=np.c_[rs.uniform(-4,4,(500,1)),rs.uniform(0,3.5,(500,1)),rs.uniform(-3,4.5,(500,1)),rs.uniform(.002,.006,(500,1))]
sc.dust=[dict(pos=lambda t:dp,col=(1.,1,1,0))]
sc.cam=lambda t:dict(eye=(-1.2+t*.4,1.25,5.2),at=(0,1.0,0),fov=34,focus=4.6,fstop=1.0)
for k in range(2):
    t0=time.time(); a=e.render(sc,.5+k,N); P.grade(a,0,.5,{}); im=P.final(.5); e.ctx.finish(); print(f"{W}x{H} N={N}: {time.time()-t0:.2f}s")
cv2.imwrite(sys.argv[4],im[...,::-1])
