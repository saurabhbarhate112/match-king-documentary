"""Shots 37-51: Paris, the books, the wreckage, and the dark."""
from shots_c import *; from shots_c import _cal
from shots_b import _desk
SH={}
def shot(f): SH[f.__name__]=f; return f
NOIR=dict(shT=(-.010,.001,.018),hiT=(.004,.002,-.004),sat=.95,con=.6)
@shot
def s37():   # March twelfth
    s=new(86.6,88.9,dome=((.018,.024,.040),(.008,.008,.010)),envI=.2,fog=(.035,0,.2,.6),center=(0,1.4,0),radius=6,expo=.95,**NOIR); s.fog_lit=.12; s.fog_far=12; s.add(grid(20,10),Mat(**tex('worn_plaster_wall'),tile=(5,2.5,0,0),base=(.26,.28,.32),rough=.95),M((0,2.6,-1.42))); X=_cal(s); cal_page(s,'cal_mar.jpg',X@T(0,0,.004))
    gob=np.zeros((256,256,3),'u1'); import cv2; [cv2.rectangle(gob,(0,18+i*30),(255,34+i*30),(255,255,255),-1) for i in range(8)]; gob=cv2.GaussianBlur(gob,(0,0),1.6)
    s.lights=[Light(lambda t:(-3.0+.5*(t-86.6),3.2,3.0),(0,1.55,-1.2),(.62,.76,1.),19,.05,48,.3,ref=4.2,gobo=gob),flame_light((1.7,.4,.6),(.2,1.3,-1.2),1.6,(1.,.55,.24),ref=2.2)]; s.dust=[dust(260,(-2,.4,-1),(2,3,2.6))]; smoke(s,(1.15,.2,-.3),1.2,3.,.35,6.,.6,(.4,.45,.55))
    s.cam=cam([(86.6,(1.0,1.30,2.9),(.15,1.62,-1.2)),(88.9,(-.28,1.50,1.75),(-.03,1.52,-1.2))],shake=.003,hits=[(87.36,.25)],fov=40,fstop=.36); return s
@shot
def s38():   # Paris, 1932
    s=new(88.3,90.3,dome=((.030,.036,.050),(.012,.012,.014)),envI=0.,fog=(.0,0,.3,0),center=(0,1.4,0),radius=9,expo=1.25,**NOIR); void(s,(.006,.008,.012),-16)
    s.add(photo_mesh('paris_crowd_a',10.6,3.8,nx=380),photo('paris_crowd_a',cut=False,gray=1.,gam=1.35,gain=.62,tint=(.74,.88,1.),rough=.9),M((0,2.6,-6.4))); model(s,'street_lamp_01',M((-2.5,-.7,-.2),(0,14,0),1.15)); model(s,'large_iron_gate',M((3.5,-.8,1.2),(0,-38,0),1.25),base=(.05,.05,.055))
    for i in range(6): fogcard(s,(-2.4+i*1.0,.2+.3*(i%3),-3.4+i*.8),10,3.2,.26,.12,i+2.,(.10,.125,.16))
    q=rs_(19); n=520; p0=q.rand(n,3); s.add(box(.006,.34,.006,.001),Mat(base=(.20,.25,.32),alpha=.28,rough=.4,emit=(.004,.006,.008),shadow=False),lambda t:inst(np.c_[-5+10*p0[:,0],(7*p0[:,1]-11*(t-88))%7-.8,-4+7.6*p0[:,2]],None,None,None,np.full(n,.10)))
    s.lights=[Light((-6,7.5,.5),(0,1.8,-5),(.60,.77,1.),17,.9,90,.6,ref=8.),flame_light((-2.1,3.4,.2),(-1.2,1.,-3.),7,(1.,.64,.30),ref=2.6,size=.2,angle=165),rim((6,4,-3),(1,1,0),p=8,ref=6.)]
    s.cam=cam([(88.3,(2.0,1.0,6.0),(.3,1.9,-3)),(90.3,(.2,1.25,4.4),(-.2,2.05,-4))],shake=.003,fov=44,fstop=.32,focus=8.6); return s
@shot
def s39():   # the bankers wait; eleven o'clock
    s=new(89.8,92.0,dome=((.018,.022,.034),(.010,.008,.007)),envI=.32,fog=(.03,0,.3,.6),center=(0,.7,0),radius=6,expo=.95,**WARM); s.fog_lit=.10; s.fog_far=12; table(s,'fabric_leather_01',16,12,3.4,base=(.050,.105,.080)); s.add(grid(22,9),wood('dark_paneled_wood',4.,base=(.34,.29,.26)),M((0,3.2,-4.6)))
    model(s,'mantel_clock_01',M((1.15,0,-1.0),(0,-22,0),9.)); X=M((-.35,.075,1.15),(-90,18,0),13.); model(s,'vintage_pocket_watch',X,skip=('glass',)); C=tube([(-.35+.0,.10,.50),(-.52,.05,.25),(-.95,.035,.22),(-1.35,.035,.55),(-1.75,.035,.45),(-2.3,.035,.9),(-3.,.035,.8)],.030,8); s.add(Mesh(spline([(0,0,0)]*4,4),np.tile((0,1,0),(4,1)),np.zeros((4,2)),[0,1,2]),black()) if False else None
    s.add(tube(spline([(-.13,.09,.50),(-.05,.05,.15),(-.55,.035,-.10),(-1.15,.035,.25),(-1.7,.035,.1),(-2.4,.035,.6),(-3.2,.035,.4)],90),.022,8),gold(rough=.3,surface="s.base*=.55+.6*step(.5,fract(uv.y*46.)); s.N=normalize(s.N+.5*sin(uv.y*289.)*vec3(1,0,0));"))
    P=[(-2.9,0,-1.6),(-2.1,0,-2.3),(-1.1,0,-2.6),(-.1,0,-2.4),(2.9,0,-1.7)]; s.add(figurine('top'),black(rough=.3),lambda t:inst(np.array(P),np.sin(t*1.3+np.arange(5)*2.)*.4,1.15))
    s.lights=[Light((-3.2,3.3,.6),(-.2,.2,.6),(1.,.72,.42),8.5,.25,82,.7,ref=3.6),rim((3.8,3.4,-3.4),(0,.8,0),p=12,ref=4.6),Light((2.2,2.6,3.0),(-.2,0,1.),(.6,.72,1.),2.4,.4,60,.6,ref=3.6)]; s.dust=[dust(260,(-3,.1,-2),(3,3,3))]
    tk=[90.0+.5*i for i in range(4)]; s.cam=cam([(89.8,(.85,1.75,3.1),(-.2,.05,1.05),dict(focus=2.75)),(91.0,(-.15,1.55,2.45),(-.30,.05,1.05),dict(focus=2.05)),(92.0,(-.75,.72,3.4),(-.2,.75,-1.0),dict(focus=5.0))],shake=.002,fov=40,fstop=.32); return s
@shot
def s40():   # an empty chair
    s=new(91.3,93.6,dome=((.016,.022,.036),(.007,.007,.009)),envI=.10,fog=(.055,0,.12,.6),center=(0,1.0,0),radius=6,expo=1.15,**NOIR); s.fog_lit=.26; s.fog_far=12; s.add(grid(16,12,plane='xz'),wood('old_wood_floor',4.,base=(.26,.24,.24),rough=.55)); s.add(grid(16,7),Mat(**tex('dark_paneled_wood'),tile=(4,1.8,0,0),base=(.26,.25,.27),rough=.8),M((0,3.0,-3.0)))
    model(s,'ArmChair_01',M((.1,0,-.4),(0,-16,0),1.75)); model(s,'ClassicConsole_01',M((2.6,0,-2.3),(0,-8,0),1.6)); model(s,'brass_candleholders',M((2.6,1.52,-2.3),(0,20,0),1.0)); import cv2; gob=np.zeros((256,256,3),'u1')
    for i in range(3):
        for j in range(4): gob[20+j*56:66+j*56,36+i*66:90+i*66]=255
    gob=cv2.GaussianBlur(gob,(0,0),2.); s.lights=[Light((-5.2,5.2,-.2),(.25,.4,-.35),(.64,.78,1.),34,.08,40,.2,ref=6.5,gobo=gob),flame_light((2.2,2.6,-1.6),(2.2,1.2,-2.4),1.4,ref=1.6),rim((3.2,3.8,2.6),(0,.8,-.4),p=1.8,ref=4.5)]
    s.dust=[dust(620,(-3,0,-2.4),(3,3.8,2.6),(.002,.006))]; s.cam=cam([(91.3,(-1.3,1.05,4.9),(-.1,1.1,-.5)),(93.6,(.45,1.25,3.15),(.12,.95,-.5))],shake=.002,fov=40,fstop=.34); return s
@shot
def s41():   # the door of number five
    s=new(92.9,95.5,dome=((.024,.030,.044),(.010,.010,.012)),envI=0.,fog=(.0,0,.3,0),center=(0,1.4,0),radius=9,expo=lambda t:1.2*(1-.55*ss(93.7,95.4,t)),**NOIR); void(s,(.004,.005,.008),-14)
    s.add(photo_mesh('paris_crowd_b',11.,3.0,nx=380),photo('paris_crowd_b',cut=False,gray=1.,gam=1.45,gain=.62,tint=(.70,.84,1.),rough=.9),M((0,2.6,-6.2)))
    for i in range(4): fogcard(s,(-1.6+i*1.1,-.1+.3*(i%3),-3.0+i*.9),10,2.8,.22,.12,i+5.,(.08,.10,.135))
    q=rs_(19); n=420; p0=q.rand(n,3); s.add(box(.006,.34,.006,.001),Mat(base=(.20,.25,.32),alpha=.28,rough=.4,emit=(.004,.005,.007),shadow=False),lambda t:inst(np.c_[-4+8*p0[:,0],(7*p0[:,1]-11*(t-88))%7-.8,-3.4+6*p0[:,2]],None,None,None,np.full(n,.10)))
    s.lights=[Light((-5,7.5,1.5),(.2,1.6,-5),(.60,.77,1.),15,.9,80,.6,ref=8.),Light((0,6.0,4.),(.2,1.4,-6),(.7,.82,1.),lambda t:10*(1-.6*ss(93.8,95.3,t)),.5,34,.8,ref=8.)]
    s.cam=cam([(92.9,(-1.3,1.2,4.3),(-.15,2.2,-4)),(95.5,(.10,1.75,-.6),(.05,2.0,-6))],shake=.003,hits=[(93.76,.5)],fov=42,fstop=.34,focus=None,ease=lambda a,b,x:ein(a,b,x,1.5)); return s
@shot
def s42():   # the letter; the match goes out
    s=new(94.9,98.0,dome=((.010,.012,.020),(.004,.003,.003)),envI=.10,fog=(.03,0,.4,.6),center=(0,.4,0),radius=5,expo=1.05,fade=lambda t:1-ss(96.75,97.15,t),**WARM); s.fog_lit=.08; table(s,'dark_wood',12,9,2.4,base=(.24,.19,.17)); void(s,(0,0,0),-7); b=96.02
    s.add(sheet(2.9,2.9*2400/1900,.05,8),doc('letter.jpg'),M((-.25,.02,.15),(0,9,0))); s.add(sheet(2.6,1.5,.03,3),Mat(base=(.62,.58,.50),rough=.8),M((1.5,.012,-.9),(0,-24,0))); li=lambda t:(1-ss(b-.10,b+.05,t))*(1-.35*ss(95.3,95.9,t)*(.5+.5*math.sin(t*31)))
    s.add(lathe([(0,0),(.34,0),(.36,.03),(.33,.05),(.12,.07),(.085,.10),(.085,.30),(.11,.33),(.11,.36),(.045,.36),(.045,.20),(0,.20)],40),brass(rough=.3),T(1.22,.02,.38)); X=M((1.22,.72,.38),(0,20,3)); put_match(s,X,lambda t:(.10+.42*ss(94.9,96.,t),max(li(t),.55*(1-ss(b,b+.7,t))),li(t)),1.); tip=(X@np.array([0,.54,0,1]))[:3]; flame(s,tuple(tip-[0,.02,0]),lambda t:.62*(.35+.65*li(t)),lambda t:li(t)*.9,seed=6.,lean=lambda t:.5*ss(b-.22,b,t)); smoke(s,tuple(tip),.7,2.4,lambda t:.95*ss(b,b+.25,t),4.,1.1,(.5,.55,.65),(.006,.008,.012))
    s.lights=[flame_light(tuple(tip+[0,.30,.06]),(.2,0,.2),lambda t:3.4*li(t),size=.08,ref=1.5,angle=168),rim((-3.2,3.0,-2.4),(0,.2,0),p=2.6,ref=4.)]; s.dust=[dust(140,(-2,.1,-1),(2,2,2)),embers(20,(1.0,.9,.2),(1.5,2.2,.6),.6,4,(.003,.007),3.,lambda t:1-ss(b,b+.4,t))]
    s.cam=cam([(94.9,(-1.0,1.35,2.5),(-.35,.08,.0),dict(focus=2.1)),(95.9,(.1,1.3,2.75),(.45,.45,.2),dict(focus=2.55)),(98.0,(.65,1.25,2.6),(.95,.95,.3),dict(focus=2.4))],shake=.002,fov=40,fstop=.30); return s
def page(s,name,X,ang,w,h):
    """a turning page hinged at x=0; ang(t) 0..180 deg, bends while moving"""
    d="float A_=P0.x; float B_=sin(A_)*.9; float x_=p.x; float th=A_-B_*(1.-x_/%f)*.75; p.x=x_*cos(th); p.y=p.y+x_*sin(th)+.004; n=normalize(vec3(-sin(th),cos(th),0.));"%w
    m=grid(w,h,40,2,'xz').xf(T(w/2,0,0)); s.add(m,doc(name,deform=d,p0=lambda t:(math.radians(ang(t)),0,0,0)),X)
@shot
def s43():   # the books are opened
    s=new(97.3,100.0,dome=((.018,.022,.034),(.010,.008,.006)),envI=.22,fog=(.03,0,.4,.6),center=(0,.4,0),radius=6,expo=lambda t:.66*ss(97.3,97.75,t),**{**WARM,'con':.6}); s.fog_lit=.10; table(s,'fabric_leather_01',16,12,4.,base=(.20,.13,.11)); W,H=2.5,2.5*1.35; cov=lambda t:s5(97.75,98.72,t)
    s.add(box(W+.1,.42,H+.12,.02),Mat(base=(.72,.66,.52),rough=.9,surface="if(abs(s.N.y)<.5) s.base*=.5+.7*vn(vec2(opos.y*260.,opos.x*2.+opos.z*2.));"),T(W/2,.23,0)); s.add(box(W+.18,.05,H+.24,.015),Mat(**tex('fabric_leather_01'),base=(.42,.07,.05),rough=.6),T(W/2+.02,.025,0))
    s.add(sheet(W,H,.012,2),doc('ledger0.jpg'),T(W/2,.445,0)); cv=lambda t:T(0,.46,0)@R('z',float(176*cov(t)))@T(W/2+.02,.012,0); s.add(box(W+.18,.05,H+.24,.015),Mat(**tex('fabric_leather_01'),base=(.42,.07,.05),rough=.55),cv); s.add(grid(W*.98,H*.98,plane='xz').xf(R('z',180)),doc('ledger1.jpg'),lambda t:cv(t)@T(0,-.028,0)); s.add(text3d('KREUGER & TOLL','AbrilFatface-Regular.ttf',.24,.02,.004,.02),gold(rough=.3),lambda t:cv(t)@M((0,.03,-.35),(-90,0,0)))
    for i in range(5): a=98.55+i*.17; page(s,'ledger%d.jpg'%(i%2),T(0,.455+.003*(5-i),0),lambda t,a=a,i=i:172*s5(a,a+.55,t)+i*.5,W*.985,H*.985)
    red=lambda t:ss(99.15,99.75,t); s.lights=[Light((-2.8,3.4,-1.6),(.4,.3,.1),(1.,.72,.42),8,.26,86,.7,ref=3.6),rim((3.6,2.7,2.4),(.8,.4,0),p=4.5,ref=4.)]; s.dust=[dust(300,(-2,.3,-2),(3,3,3)),sparks(120,98.62,98.74,(-1.2,.35,.2),(-.5,.8,.3),.9,(.4,1.1),.7,(.003,.010),(.8,.72,.6),.35,7)]
    s.cam=cam([(97.3,(2.6,1.9,3.6),(1.1,.45,.1),dict(focus=3.8)),(98.7,(.9,2.7,3.3),(.35,.45,.0),dict(focus=3.9)),(100.0,(1.05,1.35,1.55),(1.15,.45,-.25),dict(focus=2.0))],shake=.003,hits=[(98.70,.5)],fov=40,fstop=.34); return s
def _tower(t0,t1):
    s=new(t0,t1,dome=((.020,.022,.032),(.012,.009,.006)),envI=.5,fog=(.03,0,.10,.6),center=(0,4.5,0),radius=11,expo=.95,**WARM); s.fog_lit=.07; s.fog_far=26; void(s,(.0,.0,.0),-20); s.add(grid(60,50,plane='xz'),wood('dark_wood',12.,base=(.22,.18,.155))); q=rs_(31); X=[];R_=[];L=[]
    for lv in range(44):
        for k in range(4 if lv<43 else 4):
            a=(k*90+45*(lv%2))*math.pi/180+q.normal(0,.03); r=1.02; X.append((math.cos(a)*r,.10+lv*.205,math.sin(a)*r)); R_.append(-a+math.pi/2*(lv%2)+q.normal(0,.05)); L.append(lv)
    s.X,s.R,s.L,s.q=np.array(X),np.array(R_),np.array(L),q; return s
@shot
def s44():   # three hundred million, reported
    s=_tower(99.6,103.5); X,R_,L,q=s.X,s.R,s.L,s.q; ta=99.75+L*.036+q.uniform(0,.03,len(L))
    for k in range(3): ix=np.arange(k,len(X),3); s.add(_b(),Mat(base=(.6,.62,.5),surface=EDGE,rough=.9),lambda t,ix=ix:_fall(X[ix],R_[ix],ta[ix],t)); s.add(notemesh(k,1.75,1,1),Mat(tex=A('papers','notes.jpg'),rough=.75,surface="if(abs(uv.x-.5)<.085){s.base=vec3(.66,.54,.32)*(.9+.2*vn(uv*300.));}"),lambda t,ix=ix:_fall(X[ix],R_[ix],ta[ix],t)@T(0,.1015,0))
    H=9.05; letters(s,"$300,000,000",'AbrilFatface-Regular.ttf',1.05,.32,gold(rough=.22,surface="s.rough=.17+.14*vn(opos.xy*14.); s.emit+=vec3(1.,.62,.24)*(.10+.22*step(.7,s.N.z));"),M((0,H+.08,.35)),[101.02+.055*i for i in range(12)],2.4,.22,.018)
    s.add(lathe([(0,-.12),(3.55,-.12),(3.6,-.06),(3.6,.0),(3.52,.05),(0,.05)],96).xf(S(1,1,.40)),brass(base=(.42,.26,.10),rough=.4),lambda t:T(0,H+.02+3*(1-ein(100.55,100.92,t,2.)),.30),vis=lambda t:t>100.5)
    n=60; p0=q.rand(n,3); near=p0[:,2]>.42; p0[near,0]=np.where(p0[near,0]<.5,p0[near,0]*.34,1-(1-p0[near,0])*.34); ph=q.uniform(0,6.28,(n,2)); notes(s,n,lambda t,i:inst(np.c_[-5+10*p0[i,0],(11*p0[i,1]-1.1*(t-99))%11,-4+7*p0[i,2]],ph[i,0]+t,None,.8*np.sin(t*2.4+ph[i,1]),.8*np.cos(t*2+ph[i,0])),4,w=1.2)
    s.lights=[Light((-7,12.5,8),(0,7.2,0),(1.,.74,.44),22,.7,64,.6,ref=9.),rim((7,9,-7),(0,7.,0),p=24,ref=9.),Light((-3,2.5,7),(0,2,0),(1.,.62,.32),5,.6,80,.6,ref=6.),Light((0,14,5),(0,9.4,.3),(1.,.88,.66),lambda t:9*ss(100.9,101.3,t),.3,50,.6,ref=5.)]; s.dust=[dust(420,(-5,0,-4),(5,12,7),(.005,.014))]
    s.cam=cam([(99.6,(3.8,.7,5.4),(0,1.4,0),dict(focus=6.4)),(100.9,(1.6,6.4,8.3),(0,7.3,0),dict(focus=8.)),(103.5,(-1.5,10.2,8.4),(0,9.35,0),dict(focus=8.3))],shake=.003,hits=[(100.92,.5),(101.02,.4),(101.6,.4)],fov=46,fstop=.26); return s
_b=lambda:box(1.75,.20,1.75*.44,.006)
def _fall(X,R_,ta,t): k=np.clip((t-ta+.22)/.22,0,1); m=inst(X+np.c_[np.zeros(len(X)),5*(1-k*k)+60*(k<=0),np.zeros(len(X))],R_); return m
@shot
def s45():   # the real number
    s=_tower(103.1,106.2); s.grade.update(shT=(-.012,.002,.022),expo=1.0); X,R_,L,q=s.X,s.R,s.L,s.q; b=103.42; n=len(X); keep=L<6; ta=b+(44-L)*.012+q.uniform(0,.05,n); V=np.c_[q.normal(0,2.1,n)+X[:,0]*1.6,q.uniform(-1,2.2,n),q.normal(.9,1.9,n)+X[:,2]*1.4]; w_=q.uniform(-5,5,(n,3)); rest=q.uniform(.08,.34,n)
    def f(ix):
        def g(t):
            a=np.maximum(t-ta[ix],0)*(~keep[ix]); y=X[ix,1]+V[ix,1]*a-5.2*a*a; hit=y<rest[ix]; a2=a.copy(); disc=(V[ix,1]+np.sqrt(V[ix,1]**2+4*5.2*(X[ix,1]-rest[ix]).clip(0)))/(2*5.2); a2=np.minimum(a,disc)
            fl=1-(a>=disc)*(~keep[ix]); return inst(np.c_[X[ix,0]+V[ix,0]*a2,np.maximum(y,np.where(keep[ix],X[ix,1],rest[ix])),X[ix,2]+V[ix,2]*a2],R_[ix]+w_[ix,0]*a2,None,w_[ix,1]*a2*fl,w_[ix,2]*a2*fl)
        return g
    bn=lambda t:np.clip((t-103.55)/1.5,0,1)
    for k in range(3): ix=np.arange(k,n,3); s.add(_b(),Mat(base=(.6,.62,.5),surface=EDGE,rough=.9),f(ix)); g=f(ix); s.add(notemesh(k,1.75,1,1),Mat(tex=A('papers','notes.jpg'),rough=.75),lambda t,g=g:g(t)@T(0,.1015,0))
    m=80; p0=q.rand(m,3); near=p0[:,2]>.45; p0[near,0]=np.where(p0[near,0]<.5,p0[near,0]*.44,1-(1-p0[near,0])*.44); ph=q.uniform(0,6.28,(m,2)); notes(s,m,lambda t,i:inst(np.c_[-4.5+9*p0[i,0],np.maximum(9*p0[i,1]-1.5*(t-103.4),.05),-3.5+7*p0[i,2]],ph[i,0]+t*.8,None,.8*np.sin(t*2.8+ph[i,1])*(9*p0[i,1]>1.5*(t-103.4)),.7*np.cos(t*2.3+ph[i,0])*(9*p0[i,1]>1.5*(t-103.4))),4,w=1.1)
    H=1.33; letters(s,"$40,000,000",'AbrilFatface-Regular.ttf',.62,.18,Mat(base=(.62,.05,.03),rough=.28,metal=.6,surface="s.emit+=vec3(1.,.06,.02)*.07;"),M((.05,H,.62)),[104.85+.03*i for i in range(11)],1.8,.20,.012)
    s.lights=[Light((-4.5,6.,5),(0,1.0,0),(1.,.76,.50),lambda t:13*(1-.45*ss(103.4,104.2,t)),.5,70,.6,ref=6.5),rim((5.5,4.5,-5),(0,1.2,0),p=16,ref=6.5),Light((1.8,2.6,4.2),(0,1.5,.5),(1.,.24,.12),lambda t:7*ss(104.7,104.95,t),.3,70,.6,ref=3.6)]
    s.dust=[dust(300,(-4,0,-3),(4,6,5),(.004,.011)),sparks(320,103.9,104.5,(0,.2,.6),(0,1.0,.4),1.5,(.5,1.4),.9,(.02,.07),(.5,.44,.38),.14,8)]; s.cam=cam([(103.1,(-1.2,8.6,8.2),(0,7.9,0),dict(focus=8.2)),(104.35,(-1.6,2.2,7.2),(0,1.6,0),dict(focus=7.2)),(106.2,(.5,1.75,4.7),(.05,1.45,.3),dict(focus=4.2))],shake=.003,hits=[(103.5,.6),(104.0,.7),(104.85,.9)],fov=44,fstop=.28); return s
@shot
def s46():   # fortunes vanish: the presses scream, the papers burn
    s=new(105.6,108.4,dome=((.020,.020,.026),(.022,.010,.004)),envI=.15,fog=(.04,0,.1,.6),center=(0,1.6,0),radius=9,expo=.62,**{**WARM,'con':.62}); s.fog_lit=.08; s.fog_far=18; s.fog_col=(.008,.003,.001); backdrop(s,-13,60,30,5,(.60,.14,.03,-.6),(.02,.008,.006,1.6),9.); q=rs_(41); n=46; N_=['np_sv.jpg','np_fr.jpg','np_en.jpg']; hero=[(-2.25,1.95,-.3,-14,'np_sv.jpg'),(.15,2.05,.35,3,'np_en.jpg'),(2.5,1.9,-.2,13,'np_fr.jpg')]
    m=grid(2.,2.7,16,20); CR="float c_=d.x; float a_=uv.x*3.0+uv.y*2.2+d.y*6.+time*d.z*.45; p.z+=sin(a_)*c_*.16+sin(uv.y*6.+d.y*9.-time*d.z*.6)*c_*.06; n=normalize(vec3(-cos(a_)*c_*.24,cos(a_)*c_*.16,1.));"
    for i,(x,y,z,r,f) in enumerate(hero): ta=105.95+i*.30; bt=[107.0,107.25,106.85][i]; s.add(m,doc(f,deform=CR,trans=.45,surface=BURN.replace('uTile.xy*','')+"" ,p0=(0,0,0,0)),lambda t,x=x,y=y,z=z,r=r,ta=ta,i=i:M((x+4*(i-1)*(1-eout(ta-.4,ta,t)),y+.06*math.sin(t*2+i)-1.2*(1-eout(ta-.4,ta,t)),z+3.2*(1-eout(ta-.4,ta,t))),(-6+4*math.sin(t*1.4+i*2),-x*7+30*(1-eout(ta-.4,ta,t)),r*.35+r*3*(1-eout(ta-.4,ta,t))),1.12),data=lambda t,bt=bt,i=i:np.array([(max(0,(t-bt)/1.5),i*.3,1.,1.)]),vis=lambda t,ta=ta:t>ta-.4)
    p0=q.rand(n,3); ph=q.uniform(0,6.28,(n,3))
    for k in range(3):
        ix=np.arange(k,n,3); D0=np.c_[q.uniform(.6,1.3,len(ix)),q.rand(len(ix)),q.uniform(2,5,len(ix)),np.ones(len(ix))]
        s.add(m,doc(N_[k],deform=CR,trans=.5,base=(.8,.7,.6)),lambda t,ix=ix:inst(np.c_[-8+16*((p0[ix,0]+.05*(t-105))%1),-2+8.5*((p0[ix,1]+.16*(t-105))%1),-7.5+5.5*p0[ix,2]],ph[ix,0]+t*.8,.75,.9*np.sin(t*1.3+ph[ix,1]),ph[ix,2]+t*.5),data=D0)
    s.lights=[Light((-3,3.6,5.5),(0,1.9,0),(1.,.74,.48),8.5,.4,80,.6,ref=5.5),flame_light((0,-1.6,1.4),(0,1.8,0),lambda t:4+7*ss(106.8,107.5,t),size=.6,ref=3.2,angle=165),flame_light((2.2,-1.,-3.5),(0,2,-1),9,size=.6,ref=3.4,angle=165,seed=5.),rim((-5,4,-5),(0,2,0),p=7,ref=6.)]
    s.dust=[embers(420,(-5,-1,-5),(5,5.5,3.6),1.2,4,(.005,.016),6.),ash(120,(-4,-1,-3),(4,5,3.6),3,(.006,.018),-.4,(.4,.36,.34))]
    s.cam=cam([(105.6,(-.9,1.55,6.6),(-.2,1.95,0)),(108.4,(.5,1.95,4.6),(.12,2.0,0))],shake=.004,hits=[(105.95,.35),(106.25,.35),(106.55,.35)],fov=44,fstop=.30); return s
@shot
def s47():   # a prime minister falls
    s=new(107.8,110.0,dome=((.024,.028,.040),(.012,.011,.012)),envI=.2,fog=(.035,0,.2,.6),center=(0,1.4,0),radius=8,expo=1.05,**NOIR); s.fog_lit=.12; s.fog_far=16; s.add(grid(40,30,plane='xz'),wood('marble_01',10.,base=(.20,.20,.22),rough=.35)); parliament(s,M((0,0,-6.6),(0,0,0),1.35),win=lambda t:.5,flag=(.06,.14,.38),base=(.24,.24,.26)); b=108.74
    H=2.9; W=H*875/1010; k=lambda t:ein(108.18,b,t,2.6); Y=lambda t:M((0,.09,.6),(0,-7,0))@R('x',float(-90*k(t)+3.0*math.sin(cl((t-b)/.18)*math.pi)*(t>b)+1.2*math.sin(t*9)*(1-k(t))*ss(107.9,108.2,t))); fr=Y
    s.add(grid(W,H).xf(T(0,H/2,.035)),Mat(tex=A('photos','cut_ekman.png'),use_alpha=True,rough=.6,surface=PHOTO,p0=(1.,1.25,.62,0),base=(1,.96,.90)),Y); s.add(grid(W,H).xf(T(0,H/2,-.0)),Mat(tex=A('photos','cut_ekman.png'),use_alpha=True,rough=.9,surface="s.base=vec3(.42,.34,.24);"),Y); s.add(box(1.7,.09,.7,.02),wood('dark_wood',1.,base=(.4,.32,.27)),M((0,.045,.6),(0,-7,0)))
    s.lights=[Light((-3.4,4.8,5),(0,1.2,.4),(1.,.80,.56),12,.35,64,.6,ref=5.5),rim((4.2,4.2,-2.6),(0,1.4,.3),p=15,ref=5.),flame_light((0,2.2,-4.2),(0,1.4,-6.),3.,ref=2.6)]; s.dust=[dust(260,(-3,.1,-3),(3,4,4)),sparks(420,b,b+.05,(0,.06,-1.0),(0,.7,-.2),1.5,(.5,1.5),.6,(.012,.05),(.52,.50,.50),.17,8)]
    s.cam=cam([(107.8,(1.7,.75,5.3),(.1,1.55,0)),(110.0,(-.5,.62,4.3),(.0,1.15,-.6))],shake=.003,hits=[(b,1.4)],fov=42,fstop=.32,focus=4.4); return s
@shot
def s48():   # America rewrites its laws
    s=new(109.3,112.6,dome=((.026,.028,.036),(.014,.012,.010)),envI=.2,fog=(.03,0,.2,.5),center=(0,1.4,0),radius=9,expo=1.0,**WARM); s.fog_lit=.10; s.fog_far=16; void(s,(.004,.004,.005),-14); s.add(photo_mesh('capitol',10.4,3.0,crop=(.03,.03,.965,.88),nx=380),photo('capitol',cut=False,gray=1.,gam=1.25,gain=.62,tint=(1.,.90,.74),rough=.9),M((0,3.0,-6.6)))
    s.add(box(9,.18,3.6,.03),wood('rosewood_veneer1',3.,base=(.28,.33,.32)),T(0,-.09,1.2)); b=111.02; k=lambda t:ein(110.62,b,t,2.2); W=2.0; s.add(sheet(W*1.0,W*1.35,.02,3),doc('act.jpg',base=(.94,.92,.88)),lambda t:M((-.05,.03+2.6*(1-k(t)),1.35-.6*(1-k(t))),(26*(1-k(t)),-5+24*(1-k(t)),0)),vis=lambda t:t>110.58)
    a=[lambda t:0]; g=lathe([(.0,-.30),(.17,-.30),(.19,-.26),(.19,-.17),(.165,-.14),(.165,.14),(.19,.17),(.19,.26),(.17,.30),(0,.30)],40).xf(R('z',90)); hd=box(.07,1.25,.07,.02).xf(T(0,-.7,0)); G=b+.02; sw=lambda t:-62*(1-ein(G-.20,G,t,2.))*ss(110.0,110.6,t)-6*(1-ss(110.0,110.6,t))+9*math.exp(-max(0,t-G)*7)*math.sin((t-G)*30)*(t>G)
    s.add(lathe([(0,0),(.42,0),(.44,.03),(.44,.09),(.40,.12),(0,.12)],48),wood('dark_wood',.6,base=(.45,.33,.26),rough=.5),T(1.95,0,1.25)); X=lambda t:M((2.75,.32,2.05),(0,45,0))@R('z',float(sw(t)*-1))@T(-1.13,0,0)@R('z',90)@T(0,0,0)
    s.add(Mesh.join([g.xf(R('z',90)@T(0,0,0)),]),wood('dark_wood',.5,base=(.62,.40,.28),rough=.35),lambda t:M((2.75,.35,2.05),(0,-45,0))@R('z',float(sw(t)))@T(-1.13,0,0)); s.add(tube([(0,0,0),(-1.15,0,0)],.045,12),wood('dark_wood',.5,base=(.62,.40,.28),rough=.35),lambda t:M((2.75,.35,2.05),(0,-45,0))@R('z',float(sw(t))))
    s.lights=[Light((-3.6,4.4,3.6),(0,.3,1.2),(1.,.78,.50),lambda t:10,.3,70,.6,ref=5.),rim((4.2,3.4,-1.6),(.4,.4,1.2),p=4,ref=4.6),Light((0,7.5,.5),(0,2.8,-6),(1.,.86,.62),13,.8,80,.6,ref=8.)]; s.dust=[dust(320,(-4,.1,-3),(4,4.5,4)),sparks(120,G,G+.04,(1.95,.14,1.25),(0,.8,0),1.1,(.3,.8),1.2,(.003,.010),(.9,.8,.65),.6,5)]
    s.cam=cam([(109.3,(-1.2,2.9,5.8),(-.1,2.7,-3),dict(focus=9.4)),(110.5,(-.2,2.1,5.2),(.2,1.3,-.5),dict(focus=6.0)),(112.6,(.45,2.35,4.1),(.42,.28,1.15),dict(focus=3.65))],shake=.003,hits=[(b,.8),(G+.02,.6)],fov=44,fstop=.30); return s
@functools.lru_cache(None)
def _mapfield():
    import cv2; im=cv2.imdecode(np.fromfile(A('papers','map_land.png'),np.uint8),0); h,w=im.shape; q=rs_(9); P=[]
    for i in range(96):
        for j in range(72): u,v=(i+.5+q.uniform(-.3,.3))/96,(j+.5+q.uniform(-.3,.3))/72; P.append(((u-.5)*16,0,(v-.5)*12)) if im[int(v*h),int(u*w)]>128 else None
    return np.array(P)
@shot
def s49():   # he sold the world its light: Europe drawn in flame
    s=new(112.0,116.4,dome=((.012,.016,.030),(.004,.003,.003)),envI=.12,fog=(.022,0,.3,.6),center=(0,0,0),radius=11,expo=1.35,**WARM); s.bias=.006; s.fog_lit=.10; s.fog_far=22; P=_mapfield(); c=(uv2('Sweden')*np.array([16/12,1,12/9])); d=np.hypot(P[:,0]-c[0],P[:,2]-c[2]); TI=112.75+d*.17+rs_(4).uniform(0,.12,len(P)); lit=lambda t:np.clip((t-TI)/.18,0,1)*(1+.6*np.exp(-np.clip(t-TI,0,9)*5))
    s.add(grid(60,50,plane='xz'),Mat(tex=A('papers','map.jpg'),tile=(60/16,50/12,.5-30/16,.5-25/12),base=(.055,.050,.048),rough=.45,surface="vec2 m_=st; float in_=step(0.,m_.x)*step(m_.x,1.)*step(0.,m_.y)*step(m_.y,1.); s.base=mix(vec3(.012,.012,.016),s.base,in_); float f_=clamp((time-112.75-length(wpos.xz-P0.xy)*.17)/.3,0.,1.)*in_; float l_=texture(tAux,m_).r; s.emit=vec3(1.,.42,.12)*f_*l_*(.045+.05*vn(wpos.xz*6.+time*.8));",aux=A('papers','map_land.png'),p0=(c[0],c[2],0,0)))
    match_field(s,P,.42,lit,5,size=.52,fl=.85,tilt=3.); s.lights=[flame_light(lambda t:(c[0]+.4,1.5,c[2]),(c[0],0,c[2]),lambda t:5*ss(112.75,113.1,t),size=.5,ref=2.,angle=165),flame_light((-2.,3.4,2.),(-2,0,2),lambda t:8*ss(113.3,114.2,t),size=1.6,ref=3.,angle=165,shadow=False,seed=3.),flame_light((3.,3.4,0),(3,0,0),lambda t:8*ss(113.3,114.2,t),size=1.6,ref=3.,angle=165,shadow=False,seed=7.),rim((-9,9,-9),(0,0,0),p=.9,ref=11,angle=110)]
    s.dust=[embers(420,(-7,.2,-6),(7,5,6),.6,8,(.006,.018),4.,lambda t:ss(112.9,114.2,t)),dust(160,(-5,0,-4),(5,4,6))]
    s.cam=cam([(112.0,(c[0]+1.0,.85,c[2]+2.3),(c[0]-.05,.42,c[2]),dict(focus=2.5)),(113.6,(c[0]+1.0,3.0,c[2]+5.6),(c[0]-.2,.1,c[2]+.7),dict(focus=6.0)),(116.4,(-.2,11.2,8.6),(-.5,0,.55),dict(focus=13.6))],shake=.002,fov=44,fstop=.26); return s
@shot
def s50():   # and kept it in the dark
    s=new(115.7,120.2,dome=((.008,.011,.022),(.003,.003,.004)),envI=.0,fog=(.045,0,.1,.7),center=(0,0,0),radius=5,expo=1.05,fade=lambda t:1-ss(117.85,118.45,t),**WARM); b=116.92; s.fog_lit=.10; s.fog_far=9; li=lambda t:(1-ss(b-.06,b+.05,t))*(.92+.08*math.sin(t*23)); void(s,(0,0,0),-7)
    portrait(s,'ivar_1920',4.2,M((.75,-.35,-.6),(0,-9,0)),.24,gain=.95,rough=.55); X=M((-.62,-.78,1.35),(0,20,2)); put_match(s,X,lambda t:(.12+.25*ss(115.7,117,t),max(li(t),.75*(1-ss(b,b+1.1,t))),li(t)),1.); tip=(X@np.array([0,.54,0,1.]))[:3]
    flame(s,tuple(tip-[0,.02,0]),lambda t:.92*(.3+.7*li(t))*(1-.25*ss(b-.5,b-.1,t)),lambda t:li(t)*.72,seed=5.,lean=lambda t:.75*ss(b-.16,b,t)); smoke(s,tuple(tip),.9,3.4,lambda t:1.*ss(b,b+.2,t),3.,1.15,(.55,.60,.70),(.010,.013,.020)); smoke(s,tuple(tip+[.02,0,-.02]),.7,2.6,lambda t:.8*ss(b+.05,b+.3,t),8.,1.3,(.55,.60,.70),(.008,.011,.017))
    s.lights=[flame_light(tuple(tip+[0,.42,.12]),(.5,.4,-.5),lambda t:4.6*li(t),size=.10,ref=1.7,angle=168),rim((3.6,2.6,-2.2),(.6,.5,-.6),p=lambda t:4.2*(1-.45*ss(b,b+.4,t)),size=.3,angle=80,ref=4.),rim((-2.6,1.6,-.6),(-.6,.4,1.35),p=1.5,size=.3,ref=2.6)]; s.dust=[dust(150,(-3,-2,0),(3,2,3)),embers(26,(-.9,-.3,1.1),(-.3,1.6,1.6),.6,3,(.003,.007),3.5,lambda t:1-ss(b,b+.5,t))]
    s.cam=cam([(115.7,(-.35,.05,5.1),(.12,.22,.2)),(120.2,(.02,.32,4.05),(.10,.45,.2))],shake=.002,fov=36,fstop=.34,focus=None,ease=lambda a,b_,x:ss(a,b_,x)); return s
@shot
def s51():   # end title, embossed in the dark
    s=new(118.0,121,dome=((.006,.008,.014),(.003,.003,.003)),envI=.45,fog=(.006,0,.4,.5),center=(0,0,0),radius=5,expo=1.0,fade=lambda t:ss(118.42,118.80,t)*(1-ss(119.62,119.95,t)),**WARM); void(s,(0,0,0),-6); s.add(text3d("THE MATCH KING",'AbrilFatface-Regular.ttf',.52,.10,.010,.06),gold(rough=.26,surface="s.emit+=vec3(1.,.60,.22)*.10*step(.7,s.N.z);"),M((0,-.02,0))); s.add(text3d("1880 — 1932",'OldStandard-Regular.ttf',.19,.03,.003,.12),gold(rough=.35,surface="s.emit+=vec3(1.,.66,.32)*.22*step(.7,s.N.z);"),M((0,-.42,0)))
    s.lights=[Light(lambda t:(-3.4+2.6*(t-118.6),1.8,2.6),(0,0,0),(1.,.74,.44),7,.2,60,.7,ref=3.4),rim((3,2,-2),(0,0,0),p=5,ref=3.6)]; s.dust=[dust(120,(-2,-1,-1),(2,1,2)),embers(30,(-2,-1,-1),(2,1.2,1.6),.4,4,(.003,.007),3.)]; s.cam=cam([(118.2,(-.25,.10,5.0),(0,-.08,0)),(121,(.18,.14,4.5),(0,-.08,0))],shake=.001,fov=34,fstop=.4); return s
