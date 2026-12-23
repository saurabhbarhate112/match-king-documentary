"""Shots 25-37: dividends, the money ring, Time and the crash, the forgery, the empty vault."""
from shots_b import *; from shots_b import _desk
SH={}
def shot(f): SH[f.__name__]=f; return f
@shot
def s25():   # investors, dazzled: an audience before the silver screen
    s=new(57.0,59.3,dome=((.012,.014,.022),(.006,.005,.005)),envI=.1,fog=(.05,0,.12,.7),center=(0,1.2,0),radius=8,expo=1.5,**{**WARM,'sat':1.15}); s.fog_lit=.05; s.fog_far=16; s.fog_col=(.002,.002,.003); void(s,(0,0,0),-9)
    fl=lambda t:.85+.15*math.sin(t*151)*math.sin(t*97); screen(s,'stk_boat',57.0,90,7.2,5.4,M((0,3.15,-5.4)),lambda t:4.2*fl(t)*ss(57.0,57.25,t),1.,(1.,.93,.80)); s.add(Mesh.join([box(8.4,.5,.3).xf(T(0,6.15,-5.3)),box(8.4,.5,.3).xf(T(0,.15,-5.3)),box(.5,6.4,.3).xf(T(-4.0,3.15,-5.3)),box(.5,6.4,.3).xf(T(4.0,3.15,-5.3))]),gold(base=(.55,.34,.14),rough=.45))
    for x in(-6.4,6.4): s.add(grid(4.6,8,60,4),Mat(**tex('velour_velvet'),tile=(2,3,0,0),base=(.55,.03,.03),rough=.9,deform="p.z+=sin(p.x*7.)*.22; n=normalize(vec3(-cos(p.x*7.)*1.3,0.,1.));"),M((x,3.6,-4.7)))
    q=rs_(7); P=[];R_=[]
    for r in range(6):
        for i in range(17): P.append(((i-8)*.72+(r%2)*.36+q.normal(0,.05),-.45+r*-.02,-2.9+r*1.05+q.normal(0,.05))); R_.append(q.uniform(0,360))
    P=np.array(P); h=q.randint(0,3,len(P)); s.add(grid(30,20,plane='xz'),Mat(base=(.05,.03,.03),rough=.8),T(0,-.5,0))
    for k,n in enumerate(('bowler','top','none')): s.add(figurine(n),black(rough=.5),lambda t,k=k:inst(P[h==k]+np.c_[np.zeros((h==k).sum()),.012*np.sin(t*3+P[h==k,0]*5),np.zeros((h==k).sum())],None,.92))
    s.lights=[Light((0,3.2,-5.0),(0,.4,3),(.95,.90,.80),lambda t:8.5*fl(t),1.4,150,.6,ref=3.4),Light((.6,5.2,9.),(0,3.1,-5.4),(1.,.92,.78),lambda t:2.2*fl(t),.05,34,.12,ref=8.,shadow=True)]; s.dust=[dust(520,(-4,.4,-4),(4,5.5,6),(.003,.008))]
    s.cam=cam([(57.0,(1.6,1.75,5.9),(.2,2.2,-4)),(59.3,(-.5,1.45,3.9),(0,2.45,-4.6))],shake=.002,fov=44,fstop=.30,focus=7.6); return s
@shot
def s26():   # twenty percent, year after year: coin towers rising on the beat
    s=new(58.6,62.0,dome=((.022,.022,.030),(.014,.010,.006)),envI=.55,fog=(.022,0,.3,.5),center=(0,1.2,0),radius=9,expo=1.1,**WARM); s.fog_lit=.09; s.fog_far=16; void(s,(.0,.0,.0),-12); s.add(grid(40,30,plane='xz'),Mat(base=(.022,.020,.022),rough=.22,tex=A('tex','marble_01_diff.jpg'),tile=(9,7,0,0),nrm=A('tex','marble_01_nor.jpg'),bump=.3))
    g=gold(rough=.22,surface="s.rough=.16+.14*vn(opos.xy*14.);"); letters(s,"20%",'AbrilFatface-Regular.ttf',2.3,.5,g,M((0,.02,-.35),(0,0,0)),[59.42,59.52,59.70],3.,.24,.03)
    q=rs_(8); X=[];TT=[]; beats=[59.90+.155*i for i in range(12)]
    for i in range(12):
        sd=-1 if i%2 else 1; k=i//2; x=sd*(2.15+k*.62); z=-.2+(k%3)*.55-.4*(k%2); n=10+int(k*5.5)
        for j in range(n): X.append((x+q.normal(0,.012),(j+.5)*.052,z+q.normal(0,.012))); TT.append(beats[i]+j*.010)
    for x,z,n in((-1.1,1.25,5),(-.6,1.6,2),(1.2,1.4,4),(.5,1.75,1),(1.75,1.7,3)):
        for j in range(n): X.append((x,(j+.5)*.052,z)); TT.append(58)
    X,TT=np.array(X),np.array(TT); rr=q.uniform(0,6,len(X)); s.add(coin(.265,.05),coinM(),lambda t:inst(X+np.c_[np.zeros(len(X)),3.2*np.clip((TT-t)/.20+1,0,1)**1.6*(t<TT)+40*(t<TT-.20),np.zeros(len(X))],rr))
    n=90; f0=q.uniform(-4.5,4.5,(n,3)); f0[:,2]=q.uniform(-2.4,2.6,n); tf=q.uniform(59.4,61.8,n); sp=q.uniform(5,14,(n,2)); s.add(coin(.20,.036),coinM(),lambda t:inst(np.c_[f0[:,0],np.where(t>tf-.8,7-9*np.maximum(t-tf+.8,0)**1.6,60),f0[:,2]],sp[:,0]*t*.2,None,sp[:,0]*t,sp[:,1]*t))
    s.lights=[Light((-4,6.2,5),(0,.9,0),(1.,.76,.46),16,.6,64,.6,ref=6.),rim((5,4.4,-4.5),(0,1.2,0),p=18,ref=6.),rim((-5.5,3.2,-4),(0,1.2,0),(1.,.50,.2),12,ref=6.)]
    s.dust=[dust(300,(-5,.1,-3),(5,5,4)),sparks(80,59.42,59.46,(0,.1,.1),(0,1.2,.4),1.3,(.3,.8),2.4,(.003,.008),(1.,.8,.5),6,4)]
    s.cam=cam([(58.6,(-1.6,.55,4.6),(-.3,.95,0)),(59.6,(-.6,.75,4.9),(0,1.0,0)),(62.0,(.9,1.55,7.0),(.05,1.2,0))],shake=.003,hits=[(59.42,.6),(59.52,.4),(59.70,.7)]+[(b,.12) for b in beats],fov=44,fstop=.30,focus=5.1); return s
def _ring(t0,t1,dry=None,**k):
    s=new(t0,t1,dome=((.020,.022,.032),(.012,.009,.006)),envI=.30,fog=(.03,0,.3,.6),center=(0,.6,0),radius=8,**{**dict(expo=.80,con=.58),**WARM,**k}); s.fog_lit=.09; s.fog_far=18; s.add(grid(40,40,plane='xz'),wood('dark_wood',9.,base=(.26,.21,.18))); q=rs_(21); N=16; R0=3.3
    a=np.arange(N)/N*2*np.pi; P=np.c_[np.cos(a)*R0,np.zeros(N),np.sin(a)*R0]; al=dry or (lambda t:1.)
    s.add(lathe([(R0-.42,.0),(R0-.42,.03),(R0-.36,.05),(R0+.36,.05),(R0+.42,.03),(R0+.42,.0)],120),brass(base=(.55,.34,.13),rough=.35),T(0,0,0)); fg=[i for i in range(N)]
    for h,ix in(('top',fg[::2]),('bowler',fg[1::2])): s.add(figurine(h),Mat(base=(.045,.042,.05),rough=.3),inst(P[ix]+[0,.05,0],None,.78))
    n=150; u0=q.rand(n); jr=q.normal(0,.16,n); jy=q.normal(0,.12,n); ph=q.uniform(0,6.28,n); drop=q.uniform(0,1,n)
    def pos(t,i):
        d=1-al(t); u=(u0[i]+t*.115*(1 if dry is None else .7))%1.; th=u*2*np.pi; hop=np.abs(np.sin(u*N*np.pi)); r=R0+jr[i]; y=1.40+.45*hop+jy[i]; gone=np.clip((d*1.35-drop[i])/.30,0,1); y=np.maximum(y*(1-gone**2),.06+.02*drop[i]); m=inst(np.c_[np.cos(th)*r,y,np.sin(th)*r],-th-np.pi/2,None,.45*np.sin(t*5+ph[i])*(1-gone),.35*np.cos(t*4+ph[i])*(1-gone)); m[:,:3,:3]*=np.where(gone>=1,.0001,1.)[:,None,None]; return m
    notes(s,n,pos,9,w=.92); s.k=q; return s
@shot
def s27():   # each investor is paid with the next one's money
    s=_ring(61.5,64.6); s.add(coin(.265,.05),coinM(),inst(coin_stack([(0,0,0),(.52,0,.1),(-.2,0,.5),(.2,0,-.5),(-.5,0,-.1)],[26,17,13,9,6],3),rs_(2).uniform(0,6,71))); put=portrait(s,'ivar_1930',2.35,M((0,1.75,-.9),(-6,0,0)),.10,gray=.8,gain=.95,tint=(1.,.92,.82))
    s.lights=[Light((0,7.5,1.5),(0,0,0),(1.,.74,.44),17,.5,80,.6,ref=6.),rim((6,3.5,-6),(0,.8,0),p=17,ref=7.),flame_light((-1.2,1.0,1.6),(0,1.8,-.8),3.,ref=2.,size=.25)]; s.dust=[dust(300,(-5,.1,-5),(5,4,5))]
    s.cam=lambda t:(lambda u:dict(eye=np.array([math.sin(-.75+u*1.05)*(6.4-1.1*u),3.0+1.7*u+nz(t,2)*.02,math.cos(-.75+u*1.05)*(6.4-1.1*u)]),at=np.array([0,.85,0]),fov=45,focus=5.3-.4*u,fstop=.28))(ss(61.2,65.2,t)); return s
def cal_page(s,name,xf,vis=None,curl=None):
    d="float k_=P0.x; float a_=(uv.y)*3.0; float b_=smoothstep(0.,1.,k_*1.6-(1.-uv.y)*.6)*2.7; float y0=.6; float L_=y0-p.y; p.y=y0-L_*cos(b_*.8)*(1.-.25*b_/2.7); p.z+=L_*sin(b_)*.9; n=normalize(vec3(0.,sin(b_*.8),cos(b_*.8)));" if curl else ''
    s.add(grid(1.,1.2,4,30),doc(name,rough=.8,trans=.3,deform=d,p0=(lambda t:(curl(t),0,0,0)) if curl else None),xf,vis=vis)
def _cal(s,x=0,y=1.6,z=-1.2,sc=1.9):
    s.add(box(1.16,1.62,.09,.012),wood('dark_wood',.6,base=(.30,.24,.2)),M((x,y+.02*sc,z-.055*sc),(0,0,0),sc)); s.add(Mesh.join([box(1.02,.05,.05,.01).xf(T(0,.62,.02)),box(.05,.09,.07,.01).xf(T(-.35,.62,.025)),box(.05,.09,.07,.01).xf(T(.35,.62,.025))]),brass(rough=.3),M((x,y,z),(0,0,0),sc)); return M((x,y,z),(0,0,0),sc)
@shot
def s28():   # October 28th
    s=new(64.0,69.9,dome=((.020,.022,.032),(.012,.009,.006)),envI=.25,fog=(.03,0,.2,.6),center=(0,1.4,0),radius=6,expo=.66,con=.6,**WARM); s.fog_lit=.08; s.fog_far=12; s.add(grid(20,10),Mat(**tex('patterned_plaster_wall'),tile=(5,2.5,0,0),base=(.36,.26,.20),rough=.9),M((0,2.6,-1.42))); X=_cal(s)
    tr=lambda t:ein(68.66,69.12,t,1.5); cal_page(s,'cal_oct2.jpg',X@T(0,0,.004)); cal_page(s,'cal_oct.jpg',lambda t:M((0,1.6+.6*ss(68.85,69.3,t),-1.2+1.6*ein(68.85,69.45,t,1.4)),(0,0,-14*ss(68.8,69.4,t)),1.9)@T(0,0,.010),lambda t:t<69.5,tr)
    s.add(sheet(.8,1.15,.0,1),black(),T(0,-9,0)); fb=lambda t:sum(math.exp(-max(0,t-a)*16)*(t>=a) for a in(64.95,65.62,66.05)); s.lights=[Light((-2.6,3.5,2.2),(0,1.6,-1.2),(1.,.70,.40),6.5,.25,70,.7,ref=3.4),rim((3.2,2.6,.6),(0,1.6,-1.2),p=3.2,ref=3.),Light((1.2,1.2,3.4),(0,1.6,-1.2),(1.,.95,.88),lambda t:15*fb(t),.1,110,.6,ref=4.)]
    s.dust=[dust(220,(-2,.4,-1),(2,3,2.6))]; s.cam=cam([(64.0,(-1.35,1.05,3.1),(-.15,1.75,-1.2)),(66.8,(.25,1.45,2.35),(.0,1.60,-1.2)),(68.4,(.50,1.55,2.5),(.05,1.60,-1.2)),(69.9,(.15,1.42,1.45),(.0,1.42,-1.2))],shake=.003,hits=[(69.16,.5)],fov=40,fstop=.36); return s
@shot
def s29():   # the cover of Time
    s=new(66.3,68.9,dome=((.022,.022,.030),(.014,.010,.007)),envI=.30,fog=(.02,0,.4,.5),center=(0,.4,0),radius=6,expo=.56,con=.58,**WARM); s.fog_lit=.05; table(s,'wood_table_001',16,12,2.6,base=(.36,.30,.26)); w,h=2.6,2.6*527/400; q=rs_(4); C=Mat(tex=A('photos','ivar_time.jpg'),rough=.30,bump=.3); b=67.40
    for i in range(9): s.add(box(w,.045,h,.006),Mat(base=(.68,.64,.56),rough=.8),M((q.normal(0,.05),.03+i*.05,q.normal(0,.05)),(0,q.normal(0,3),0))); s.add(grid(w*.995,h*.995,plane='xz'),C,M((q.normal(0,.05),.0535+i*.05,q.normal(0,.05)),(0,q.normal(0,3),0))) if i==8 else None
    for x,z,r in((-3.3,-.6,24),(3.2,-1.2,-31),(3.6,1.9,12),(-3.5,2.4,-15)): s.add(sheet(w,h,.03,int(x*3)%7+1),C,M((x,.02,z),(0,r,0)))
    k=lambda t:ein(67.02,b,t,2.); Y=lambda t:M((-.02-1.6*(1-k(t)),.50+3.4*(1-k(t)),.0+1.8*(1-k(t))),(-70*(1-k(t))**1.3,-4+38*(1-k(t)),12*(1-k(t)))); s.add(box(w,.045,h,.006),Mat(base=(.68,.64,.56),rough=.8),Y,vis=lambda t:t>67.0); s.add(sheet(w*.995,h*.995,.012,3),C,lambda t:Y(t)@T(0,.024,0),vis=lambda t:t>67.0)
    fb=lambda t:sum(A_*math.exp(-max(0,t-a)*15)*(t>=a) for a,A_ in((67.42,1.),(67.66,.7),(67.98,.9),(68.3,.6))); s.lights=[Light((-3.6,4.2,-1.8),(0,.3,0),(1.,.72,.42),10,.4,70,.6,ref=4.5),rim((4,3,2.6),(0,.4,0),p=4.5,ref=4.5),Light((1.6,2.8,4.4),(0,.4,0),(1.,.96,.90),lambda t:8*fb(t),.08,100,.6,ref=5.)]
    s.dust=[dust(220,(-3,.1,-2),(3,3,3)),sparks(80,b,b+.04,(0,.3,1.),(0,.6,.3),1.5,(.25,.7),1.2,(.003,.007),(.9,.8,.65),.9,5)]
    s.cam=cam([(66.3,(1.3,2.6,4.2),(.1,.4,-.1)),(67.4,(.45,3.1,3.5),(0,.45,-.05)),(68.9,(-.25,3.25,2.35),(-.0,.45,-.20))],shake=.003,hits=[(b,.9)],fov=40,fstop=.36); return s
@shot
def s30():   # Wall Street collapses: the line falls through the crowd
    s=new(69.2,71.8,dome=((.030,.034,.044),(.014,.013,.014)),envI=0.,fog=(.0,0,.3,0),center=(0,1.4,0),radius=9,expo=1.15,shT=(-.008,.002,.016),hiT=(.012,.002,-.012),sat=1.15,con=.6); void(s,(.012,.010,.012),-14)
    s.add(photo_mesh('crash_a',12.6,4.0,nx=360),photo('crash_a',cut=False,gray=1.,gam=1.7,gain=.42,tint=(.80,.90,1.),rough=.9),M((0,3.0,-7.4))); b=70.13
    for i in range(5): fogcard(s,(-1.5+i*1.1,.6+.2*(i%3),-2.6+i*.7),9,3.2,.34,.14,i+3.,(.075,.060,.064))
    L=[(-5.2,3.4),(-4.5,3.9),(-4.0,3.55),(-3.4,4.25),(-2.8,3.95),(-2.2,4.5),(-1.6,4.05),(-1.1,3.2),(-.6,3.35),(-.1,1.9),(.35,2.1),(.75,.4),(.95,-1.2)]; Z=-.6; P=np.array(L,float); seg=np.linalg.norm(np.diff(P,axis=0),axis=1); cum=np.r_[0,np.cumsum(seg)]/seg.sum()
    pr=lambda t:.60*ss(69.2,69.95,t)+.40*ein(69.78,b,t,2.6); red=Mat(base=(.75,.03,.015),rough=.35,emit=(.55,.018,.006))
    for i in range(len(P)-1):
        a,c=np.r_[P[i],Z],np.r_[P[i+1],Z]; s.add(box(1,1,1,.02),red,lambda t,i=i,a=a,c=c:beamline(a,a+(c-a)*max(1e-3,cl((pr(t)-cum[i])/(cum[i+1]-cum[i]))),.17),vis=lambda t,i=i:pr(t)>cum[i]); s.add(lathe([(0,-.1),(.105,-.1),(.105,.1),(0,.1)],20).xf(R('x',90)),red,T(*a),vis=lambda t,i=i:pr(t)>=cum[i]) if i else None
    s.add(grid(30,20,plane='xz'),wood('concrete_wall_006',7.,base=(.24,.23,.24)),T(0,-.35,0)); q=rs_(15); n=70   # floor slabs thrown up
    x0=np.c_[.95+q.normal(0,.35,n),np.full(n,-.30),Z+q.normal(0,.35,n)]; v=np.c_[q.normal(0,1.9,n),q.uniform(1.5,5.2,n),q.normal(.7,1.7,n)]; sz=q.uniform(.06,.30,n)*(1); w_=q.uniform(-9,9,(n,3))
    s.add(box(1,.45,.8,.02),wood('concrete_wall_006',.5,base=(.36,.35,.36)),lambda t:(lambda a:inst(np.c_[x0[:,0]+v[:,0]*a,np.maximum(x0[:,1]+v[:,1]*a-4.9*a*a,-.30),x0[:,2]+v[:,2]*a],w_[:,0]*a,sz,w_[:,1]*a,w_[:,2]*a))(max(0,t-b)),vis=lambda t:t>b)
    n2=130; u0=q.rand(n2,3); vf=q.uniform(.7,1.4,n2); ph=q.uniform(0,6.28,(n2,2)); D=np.c_[q.uniform(.6,1.4,n2),q.rand(n2),q.uniform(3,7,n2),q.rand(n2)]; s.add(grid(.5,.075,8,1,'xz'),Mat(tex=A('papers','tape.jpg'),tile=(.10,1,0,0),rough=.8,trans=.4,deform=CURL.replace('*.16','*.10')),lambda t:inst(np.c_[-5+10*u0[:,0]+.3*np.sin(t*2+ph[:,0]),(6.5*u0[:,1]-vf*(t-69.))%6.5-.3,-3+6.4*u0[:,2]],ph[:,0]+t*1.5,None,np.sin(t*3+ph[:,1]),np.cos(t*2.5+ph[:,0])),data=D)
    s.lights=[Light((-6,7,1.5),(0,2,-4),(.62,.76,1.),13,.9,90,.6,ref=8.),Light((3,.2,1.4),(.6,1.4,-3),(1.,.10,.04),lambda t:1.2+7*math.exp(-max(0,t-b)*3)*(t>=b),.4,140,.6,ref=3.5),Light((3.5,6.5,4.5),(0,.6,0),(1.,.78,.55),6,.5,70,.6,ref=7.)]
    s.dust=[sparks(320,b,b+.05,(.95,-.2,Z),(0,2.2,.6),1.9,(.4,1.1),3.4,(.006,.018),(1.,.25,.08),10,7),dust(260,(-4,0,-3),(4,5,4),(.004,.010)),sparks(260,b,b+.10,(.95,-.25,Z),(0,1.1,.6),1.4,(.5,1.4),1.2,(.02,.07),(.55,.48,.44),.16,8)]
    s.cam=cam([(69.2,(-3.6,2.5,5.2),(-2.6,3.2,-1)),(70.13,(.1,1.35,5.0),(.5,1.75,-1)),(71.8,(.55,1.0,5.9),(.35,1.75,-2))],shake=.004,hits=[(b,1.8)],fov=46,fstop=.32,focus=5.5); return s
@shot
def s31():   # the new money dries up
    s=_ring(71.2,73.6,lambda t:1-ss(71.5,72.65,t),shT=(-.010,.002,.022),sat=1.0,expo=1.05); s.lights=[Light((0,7.5,1.5),(0,0,0),(1.,.80,.56),lambda t:15*(1-.90*ss(72.0,72.7,t)),.5,80,.6,ref=6.),rim((6,3.5,-6),(0,.8,0),p=7.5,ref=7.),rim((-6,3,-4),(0,.8,0),p=6,ref=7.)]; s.dust=[dust(220,(-5,.1,-5),(5,4,5)),ash(80,(-4,0,-4),(4,3,4),2,(.004,.010),.3)]
    b=72.62; s.add(coin(.265,.05),coinM(),lambda t:(lambda k:M((.6*k,.035+.265*math.sin(math.radians(66*k**.55)),1.4+.5*k),(0,-(t-71)*(260+520*(1-k)),0))@R('x',66*k**.55)@R('y',t*400))(cl((b-t)/1.4)))
    s.cam=cam([(71.2,(2.7,2.9,5.4),(.2,.8,.2),dict(focus=5.4,fstop=.30)),(73.6,(.7,.62,4.2),(.12,.40,.6),dict(focus=2.8,fstop=.75))],shake=.002,fov=44); return s
@shot
def s32():   # alone in the palace at night
    s=new(73.0,75.9,dome=((.018,.026,.050),(.006,.007,.010)),envI=0.,fog=(.04,0,.15,.6),center=(0,1.6,0),radius=8,expo=1.45,**{**COLD,'sat':1.25}); s.fog_lit=.16; s.fog_far=12; s.add(photo_mesh('palace_board',7.6,2.6,nx=360),photo('palace_board',cut=False,gray=1.,gam=1.25,gain=.62,tint=(.62,.78,1.),rough=.8),M((0,2.7,-4.2)))
    s.add(grid(20,10,plane='xz'),wood('old_wood_floor',4.,base=(.20,.17,.16),rough=.6),T(0,-.55,1.5)); s.add(box(3.4,.10,1.35,.02),wood('rosewood_veneer1',1.6,base=(.42,.32,.28)),T(.35,.52,1.15)); s.add(box(.2,1.05,1.1,.02),wood('rosewood_veneer1',1.,base=(.4,.3,.26)),T(-1.2,0,1.15)); s.add(box(.2,1.05,1.1,.02),wood('rosewood_veneer1',1.,base=(.4,.3,.26)),T(1.9,0,1.15))
    L=lamp(s,(1.35,.57,1.05),-150,lambda t:1.,13.); portrait(s,'ivar_office',1.75,M((.18,.99,.80),(0,-4,0)),.22,gray=1.,gain=.8,tint=(1.,.90,.78)); W=box(.07,6.4,.07,.005); gob=np.zeros((256,256,3),'u1'); 
    for i in range(3):
        for j in range(4): gob[18+j*58:66+j*58,30+i*70:88+i*70]=255
    import cv2; gob=cv2.GaussianBlur(gob,(0,0),2.2); s.lights=[L,Light((-6.4,6.4,4.6),(.3,1.2,-2.2),(.42,.62,1.),26,.10,46,.2,ref=8.,gobo=gob),flame_light((1.0,1.35,2.0),(.15,1.2,.8),1.5,(1.,.66,.34),ref=1.6,angle=120)]
    s.dust=[dust(420,(-3.5,0,-2.5),(3.5,4.5,3.4),(.003,.008))]; s.cam=cam([(73.0,(-2.3,1.9,6.4),(-.1,1.75,-1)),(75.9,(-.25,1.35,4.3),(.25,1.25,0))],shake=.002,fov=42,fstop=.34,focus=None); return s
def spline_sig():
    """stroke path of a handwritten signature, unit width"""
    P=[(.02,.55),(.06,.86),(.11,.93),(.10,.55),(.05,.20),(.03,.12),(.09,.30),(.16,.52),(.19,.40),(.22,.34),(.26,.52),(.29,.36),(.33,.50),(.36,.34),(.40,.88),(.42,.90),(.41,.36),(.46,.52),(.49,.34),(.53,.88),(.55,.90),(.54,.35),(.60,.52),(.63,.33),(.68,.55),(.72,.34),(.77,.60),(.84,.36),(.93,.42),(.99,.62)]
    return spline([(x,0,y) for x,y in P],420)[:,[0,2]]
BW,BH=3.6,3.6*1840/2600
SGN="vec2 q_=(uv-P1.xy)/P1.zw; float m_=step(0.,q_.x)*step(q_.x,1.)*step(0.,q_.y)*step(q_.y,1.); if(m_>.5){ float a_=texture(tAux,q_,lodb).r; float w_=smoothstep(P0.x+.004,P0.x-.004,q_.x+(q_.y-.5)*.05); a_=smoothstep(.25,.7,a_)*w_; s.base=mix(s.base,vec3(.010,.014,.055),a_*.95); s.rough=mix(s.rough,mix(.34,.7,clamp((P0.x-q_.x)*3.,0.,1.)),a_); }"
def bondM(k=0,prog=lambda t:1.3): return doc('bond.jpg',aux=A('papers','sig_boselli.png' if k==0 else 'sig_mosconi.png'),surface=SGN,p0=lambda t:(prog(t),0,0,0),p1=(.195,.665,.27,.155))
SIGPATH=np.array([(40,330),(70,325),(108,200),(185,95),(262,100),(296,240),(322,328),(440,175),(560,92),(600,130),(634,262),(662,312),(692,240),(722,318),(764,242),(800,316),(868,205),(938,112),(966,190),(1000,112),(1030,215),(1060,300),(1140,300)],float)/(1100,420)   # height of the nib over each part of "G. Boselli"
_sx=np.linspace(SIGPATH[0,0],SIGPATH[-1,0],600); _sy=np.interp(_sx,SIGPATH[:,0],SIGPATH[:,1]); _k=np.exp(-.5*(np.arange(-24,25)/8.)**2); _sy=np.convolve(np.pad(_sy,24,'edge'),_k/_k.sum(),'valid')
def turn_to(a,b):
    """rotation that takes direction a to direction b"""
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); m=np.eye(4); m[:3,:3]+=K+K@K/(1+a@b); return m
PEN0=R('y',-34)@R('z',-34)@R('x',22)
def _forge(s,wr):
    """the bond, and the nib's position on it: it follows the letters exactly where the ink appears"""
    s.add(sheet(BW,BH,.018,4),bondM(0,wr),T(0,.03,0))
    def pt(t,flat=0.):
        w=float(cl(wr(t))); y=float(np.interp(w,_sx,_sy)); y=y+(.52-y)*flat; return np.array([(.195+.27*(w-(y-.5)*.05)-.5)*BW,.05,(.665+.155*y-.5)*BH])
    def pose(t,off=(0,0,0)):   # the pen turns about the hand that holds it, so its tail hardly moves
        o=np.array(off,float); tip=pt(t)+o; up=PEN0[:3,1]; grip=pt(t,.8)+o+up*.80; return T(*tip)@turn_to(up,grip-tip)@PEN0@S(.62)
    return pt,pose
@shot
def s33():   # the king picks up a pen
    s=_desk(75.3,78.0,expo=.72); void(s,(0,0,0),-7); s.add(sheet(BW,BH,.018,4),bondM(0,lambda t:-.1),T(0,.03,0)); up=lambda t:s5(76.02,77.3,t)
    X=lambda t:M(tuple(lerp((1.05,.14,1.15),(.10,.62,.80),up(t))),(0,0,0))@R('y',lerp(62,28,up(t))[()] if np.ndim(lerp(62,28,up(t)))==0 else 0)@R('z',float(-84+48*up(t)))@R('y',float(200*up(t)))@S(.62); nib_pen(s,X); s.add(lathe([(0,0),(.27,0),(.29,.03),(.29,.24),(.22,.30),(.13,.33),(.13,.40),(.15,.42),(.15,.44),(.10,.44),(.10,.30),(.0,.26)],40),Mat(base=(.02,.03,.06),rough=.06,metal=.0),T(-1.45,.02,-1.05))
    s.lights=[Light((-2.4,2.6,-1.2),(.3,.1,.7),(1.,.70,.38),7.5,.16,70,.7,ref=3.),rim((2.8,1.7,2.2),(.3,.3,.7),p=6.5,ref=3.),rim((2.2,1.4,-1.8),(.3,.4,.7),(1.,.62,.3),5,ref=3.)]; s.dust=[dust(260,(-2,.1,-1),(2.4,2,3))]
    s.cam=cam([(75.3,(1.75,.55,2.75),(.75,.18,1.0),dict(focus=2.0)),(76.6,(1.15,.62,2.75),(.45,.45,.85),dict(focus=2.05)),(78.0,(.35,.72,2.3),(.12,.62,.70),dict(focus=1.55))],shake=.003,fov=36,fstop=.50); return s
@shot
def s34():   # ...and forges Italian government bonds
    s=_desk(77.3,81.7,expo=.70); s.center=(0,.3,0); s.radius=7; void(s,(0,0,0),-9); wr=lambda t:-.02+1.05*cl((t-77.62)/1.55) if t<79.3 else 1.1; pt,pose=_forge(s,wr); lf=lambda t:ss(79.18,79.6,t)
    nib_pen(s,lambda t:pose(t,(1.7*lf(t),.012+.9*lf(t),.7*lf(t))))
    q=rs_(6); n=26; tx=q.uniform(-5.6,5.6,n); tz=q.uniform(-4.2,3.0,n); k=(np.abs(tx)<2.6)&(np.abs(tz)<2.0); tx[k]+=np.sign(tx[k]+.01)*3.0; ta=79.30+q.uniform(0,1.25,n); rr=np.radians(q.uniform(-28,28,n))
    for i in range(n): s.add(sheet(BW*.80,BH*.80,.03,i%5+1),bondM(i%2),(lambda t,i=i:(lambda e:M((tx[i]*(1+.6*(1-e)),.045+.006*i+2.6*(1-e)**1.5,tz[i]+2.4*(1-e)),(-38*(1-e),math.degrees(rr[i])+60*(1-e),24*(1-e))))(eout(ta[i]-.34,ta[i],t,2.))),vis=lambda t,i=i:t>ta[i]-.34)
    letters(s,"$100,000,000",'AbrilFatface-Regular.ttf',.92,.24,Mat(base=(.46,.012,.010),rough=.24,surface="s.rough=.20+.10*vn(opos.xy*20.); s.emit+=vec3(1.,.03,.015)*.05;"),M((.05,.08,1.15),(-38,-3,0)),[78.12+1.65+.045*i for i in range(12)],1.8,.22,.016)
    s.lights=[Light((-3.0,4.2,-2.4),(0,0,.2),(1.,.72,.40),11,.3,88,.7,ref=4.4),rim((4.6,3.0,3.0),(0,0,.3),p=6.,ref=5.)]; s.dust=[dust(300,(-3,.1,-2),(3,3,3))]
    kc=cam([(77.3,(-1.25,1.05,1.65),(-.78,.05,.50),dict(focus=1.62)),(79.1,(-.05,1.20,1.75),(-.34,.05,.52),dict(focus=1.75)),(80.0,(.15,3.4,4.3),(0,.05,.35),dict(focus=5.0)),(81.7,(-.35,6.0,4.9),(0,0,.25),dict(focus=7.3))],shake=.003,hits=[(80.3,.25)],fov=40,fstop=.52)
    def follow(t):   # the lens holds the fresh ink beside the nib, then lets go as the camera rises
        c=kc(t); e=np.asarray(c['eye'],float); f=np.asarray(c['at'],float)-e; d=float((pt(t,.8)-[.10,0,0]-e)@(f/np.linalg.norm(f))); k=float(ss(79.05,79.6,t)); c['focus']=d*(1-k)+c['focus']*k; return c
    s.cam=follow; return s
def _vault(s,ang,inside=True):
    st=dict(tex=A('tex','metal_plate_diff.jpg'),nrm=A('tex','metal_plate_nor.jpg'),arm=A('tex','metal_plate_arm.jpg')); W=6.4;H=4.2;D=7.
    for m,x in((grid(D,H).xf(R('y',90)),T(-W/2,H/2,0)),(grid(D,H).xf(R('y',-90)),T(W/2,H/2,0)),(grid(W,D,plane='xz').xf(R('x',180)),T(0,H,0))): s.add(m,Mat(**st,tile=(3,2,0,0),base=(.55,.56,.60),rough=.8),x)
    s.add(grid(W,D+20,plane='xz'),Mat(**tex('concrete_wall_006'),tile=(2.4,9,0,0),base=(.34,.34,.36),rough=.42),T(0,0,-10)); from shapely.geometry import Polygon,Point; R1=1.62; wall=Polygon([(-W/2-3,-.1),(W/2+3,-.1),(W/2+3,H+2),(-W/2-3,H+2)]).difference(Point(0,1.72).buffer(R1,64)).difference(Polygon([(-1.05,-.2),(1.05,-.2),(1.05,.8),(-1.05,.8)]))
    s.add(extrude(wall,.5,.02),Mat(**st,tile=(3,2,0,0),base=(.45,.46,.5),rough=.8),T(0,0,-D/2)); door=Mesh.join([lathe([(0,-.28),(1.50,-.28),(1.56,-.24),(1.56,.05),(1.66,.08),(1.66,.26),(0,.26)],72).xf(R('x',90))]); Y=lambda t:T(1.72,1.72,-D/2-.05)@R('y',ev(ang,t))@T(-1.72,0,0); s.add(door,steel(base=(.55,.54,.53),rough=.33),Y)
    B=[M((math.cos(a)*1.38,math.sin(a)*1.38,.30),(90,0,0)) for a in np.arange(16)/16*2*np.pi]; s.add(lathe([(0,0),(.075,0),(.075,.22),(.06,.24),(0,.24)],16),brass(rough=.25),lambda t:Y(t)@np.array(B)); wh=[tube([(0,0,0),(math.cos(a)*.62,math.sin(a)*.62,0)],.035,8) for a in np.arange(5)/5*2*np.pi]+[tube([(math.cos(a)*.55,math.sin(a)*.55,0) for a in np.linspace(0,2*np.pi,40)],.030,8),lathe([(0,-.08),(.13,-.08),(.13,.08),(0,.1)],24).xf(R('x',90))]; s.add(Mesh.join(wh),brass(rough=.25),lambda t:Y(t)@T(0,0,.36)@R('z',-240*ss(81.3,82.3,t)))
    sh=[]; 
    for sd in(-1,1):
        for y in(.55,1.25,1.95,2.65,3.3): sh.append(T(sd*2.62,y,.2)@S(1.05,.05,5.4))
        for z in(-2.4,-.7,1.1,2.8): sh.append(T(sd*2.14,1.8,z)@S(.06,3.3,.06))
    s.add(box(1,1,1,.01),steel(base=(.34,.35,.38),rough=.5),np.array(sh))
@shot
def s35():   # the auditors open the vault
    s=new(81.0,84.6,dome=((.006,.008,.014),(.003,.003,.004)),envI=.06,fog=(.055,0,.05,.6),center=(0,1.6,-1),radius=8,expo=1.35,**{**COLD,'sat':1.15}); s.fog_lit=.22; s.fog_far=16; s.fog_col=(.0008,.001,.0018); A_=lambda t:-(4*ss(82.2,82.5,t)+96*s5(82.45,84.4,t)); _vault(s,A_); op=lambda t:ss(82.3,83.4,t)
    s.add(grid(16,9),Mat(emit=lambda t:np.array((.95,.80,.58))*.75*op(t),surface="s.emit*=.25+.9*exp(-length((uv-vec2(.5,.55))*vec2(1.8,1.1))*2.2); s.spec=0.;",base=(0,0,0),shadow=False),T(0,2.4,-11)); P=np.array([(-.62,0,-5.0),(.02,0,-4.7),(.66,0,-5.2)]); mv=lambda t:P+np.array([0,0,.55])*ss(82.6,84.6,t)
    s.add(figurine('bowler'),black(rough=.5),lambda t:inst(mv(t),None,(1.55,1.62,1.5)[0]*np.array([1.,1.05,.97])))
    s.lights=[Light((.2,3.4,-9.5),(0,.7,1.),(1.,.88,.68),lambda t:15*op(t),.25,46,.5,ref=7.),rim((-2.4,3.9,2.8),(0,1.4,-3.4),p=1.7,ref=5.),Light((2.2,3.9,1.6),(.6,1.6,-3.4),(.6,.7,1.),lambda t:1.7,.3,90,.6,ref=4.)]; s.dust=[dust(520,(-2,.05,-3.6),(2,3.6,3.4),(.003,.008))]
    s.cam=cam([(81.0,(.45,1.35,2.2),(.15,1.75,-3.4)),(84.6,(-.35,1.05,3.3),(.0,1.60,-3.4))],shake=.002,hits=[(82.42,.5)],fov=46,fstop=.34,focus=6.0); return s
@shot
def s36():   # nothing but a burnt match
    s=new(84.1,87.2,dome=((.010,.013,.022),(.004,.004,.005)),envI=.08,fog=(.05,0,.08,.6),center=(0,1.2,0),radius=8,expo=1.35,**{**COLD,'sat':1.1}); s.fog_lit=.20; s.fog_far=16; _vault(s,lambda t:-100); s.add(grid(16,9),Mat(emit=(.62,.52,.37),surface="s.emit*=.25+.9*exp(-length((uv-vec2(.5,.55))*vec2(1.8,1.1))*2.2);",base=(0,0,0),shadow=False),T(0,2.4,-11))
    s.add(figurine('bowler'),black(rough=.5),inst([(.45,0,-4.1)],None,1.55)); X=M((.05,.034,1.75),(0,58,90)); put_match(s,X,lambda t:(.62,.0,0),.95); smoke(s,tuple((X@np.array([0,.5,0,1.]))[:3]),.30,.95,lambda t:.8*(1-ss(85.4,87.,t)),5.,.8)
    s.lights=[Light((.5,3.5,-9.5),(0,.1,2.),(1.,.88,.68),13,.25,44,.5,ref=7.),Light((.9,3.8,2.2),(.05,0,1.75),(.85,.90,1.),5.5,.10,30,.8,ref=3.2),rim((-2.4,3.9,3.2),(0,.6,0),p=1.4,ref=5.)]; s.dust=[dust(520,(-2,.05,-3.4),(2,3.4,3.6),(.003,.008))]
    s.cam=cam([(84.1,(-1.3,3.0,4.9),(.1,1.1,-1.6),dict(focus=6.)),(85.4,(-.7,1.9,4.4),(.05,.35,.8),dict(focus=3.6)),(87.2,(-.32,.62,3.05),(.03,.10,1.7),dict(focus=1.5))],shake=.002,fov=44,fstop=.32); return s
