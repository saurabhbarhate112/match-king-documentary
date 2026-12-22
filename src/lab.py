"""prop tests: lab.py name [W H N]"""
import sys,time,cv2; from sets import *; from post import Post
def L_match():
    s=new(0,4,expo=1.2); s.cam=cam([(0,(0,.55,2.2),(0,.45,0)),(4,(0,.55,2.0),(0,.45,0))],fov=34,focus=2.1,fstop=.6); void(s)
    put_match(s,M((0,0,0),(0,20,8)),lambda t:(.18,1.,1.)); flame(s,lambda t:(-.08,.50,0),1.0,lambda t:1.); s.lights=[flame_light((-.08,1.0,.25),(-.08,0,0),9,shadow=False)]
    P=photo('ivar_1920',cut=False,gray=1.,tint=(1,.95,.9)); s.add(photo_mesh('ivar_1920',2.6,.35),P,M((1.05,.75,-1.2),(0,-14,0))); s.lights.append(flame_light((.1,1.,-.3),(1.,.7,-1.2),14,angle=120)); s.dust=[dust(200,(-2,-.5,-2),(2,2,1.5))]; return s
def L_phone():
    s=new(0,4); s.add(grid(9,6,plane='xz'),wood('rosewood_veneer1',1.6)); void(s,(.004,.003,.003),-6); phone(s,M((0,0,0),(0,-20,0))); L=lamp(s,(-1.7,0,-.7),20); s.lights=[L,Light((3,3.5,-2.5),(0,.7,0),(.45,.62,1.),10,.6,60,ref=4)]
    nib_pen(s,M((1.4,.12,.9),(-86,60,0))); model(s,'vintage_pocket_watch',M((.95,.0,.75),(0,30,0),9.)); s.cam=cam([(0,(.9,1.55,4.2),(0,.72,0)),(4,(.6,1.45,3.8),(0,.75,0))],fov=30,fstop=.5,focus=4.1); s.fog=(.03,0,.4,.5); s.fog_lit=.25; s.dust=[dust(250,(-3,0,-2),(3,3,2))]; return s
def L_map():
    s=new(0,4,dome=((.03,.035,.05),(.01,.01,.01))); s.add(grid(8,6,plane='xz'),doc('map.jpg',shadow=False)); s.add(grid(16,12,plane='xz'),wood('dark_wood',3.),T(0,-.02,0)); u=json.load(open(A('papers','map_meta.json')))
    for i,k in enumerate(('Poland','Greece','Hungary')):
        x,z=(u[k][0]-.5)*8,(u[k][1]-.5)*6; put_match(s,M((x,.21,z),(0,i*40,4),.42),lambda t:(.12,1,1)); flame(s,(x-.01,.44,z),.42,lambda t:1.,seed=i+1.); s.lights.append(flame_light((x,.75,z+.05),(x,0,z),2.2,ref=1.,angle=160,size=.06,seed=i))
    s.lights.append(Light((-3,5,-3),(0,0,0),(.35,.5,1.),5,.6,70,ref=5)); s.cam=cam([(0,(.6,2.6,3.6),(.8,0,-.1)),(4,(.6,2.4,3.3),(.8,0,-.1))],fov=34,fstop=.45,focus=4.2); return s
if __name__=="__main__":
    a=sys.argv; W,H,N=(int(x) for x in (a[2:5] or (960,540,24))); e=Engine(W,H); P=Post(e)
    for n in a[1].split(","):
        t0=time.time(); s=globals()['L_'+n](); t1=time.time(); acc=e.render(s,1.,N); P.grade(acc,0,1.,s.grade); cv2.imwrite(f"work/lab_{n}.jpg",P.final(1.)[...,::-1],[1,92]); print(n,f"build {t1-t0:.1f} render {time.time()-t1:.1f}",flush=True)
