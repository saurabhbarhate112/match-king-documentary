"""Shots 01-12: the strike, the empire, the title, New York, Sweden."""
from props import *
SH={}
def shot(f): SH[f.__name__]=f; return f
WARM=dict(shT=(-.006,.0,.014),hiT=(.02,.006,-.02))
@shot
def s01():   # match dragged along the striker, ignites
    s=new(0,2,dome=((.010,.014,.024),(.004,.004,.006)),envI=.10,center=(0,0,0),radius=5,expo=lambda t:1.35*ss(0,.35,t),leak=0.,**WARM); void(s,(0,0,0),-8)
    s.add(box(9,3.0,.5,.02),Mat(surface=STRIKER,rough=.9),M((0,-1.2,-.30),(-14,0,0))); s.add(box(9.,.05,6,.01),Mat(**KRAFT),M((0,.30,-3.35),(-14,0,0)))
    u=lambda t:eout(.42,1.12,t,1.7); hp=lambda t:np.array([-1.35+2.0*u(t),-.12+.10*u(t),.07])+ss(1.06,1.75,t)*np.array([.02,.62,.55])
    ang=lambda t:-122+ss(1.02,1.8,t)*96+nz(t,2,3)*1.2; X=lambda t:T(*hp(t))@R('y',-18*(1-ss(1.,1.8,t)))@R('z',ang(t))@T(0,-1.06,0)
    lit=lambda t:ss(1.10,1.22,t); hot=lambda t:ss(.50,1.1,t)
    put_match(s,X,lambda t:(.03+.10*ss(1.2,2.,t),hot(t)*.8+lit(t)*.6,lit(t)),2.0)
    fp=lambda t:hp(t)+np.array([0,.02,.0]); flame(s,fp,lambda t:.30+1.05*ss(1.16,1.6,t),lambda t:lit(t)*.62,seed=3.,lean=lambda t:-.5*(1-ss(1.2,1.7,t)))
    fl=lambda t:ss(1.08,1.15,t)*(1-ss(1.22,1.62,t)); s.add(grid(3.2,3.2),Mat(surface=FLARE,blend=2,shadow=False),lambda t:T(*(hp(t)+[0,.12,.15])),data=lambda t:np.array([(1.,.26+.62*ss(1.08,1.3,t),fl(t)*.34,0)]))
    s.dust=[sparks(420,.50,1.14,lambda t:hp(t)+[-.02,.0,.04],(1.5,1.5,.9),.9,(.12,.55),4.,(.003,.010),power=26,seed=1),sparks(520,1.08,1.30,lambda t:hp(t),(0,1.6,.5),1.9,(.25,.8),2.2,(.003,.011),power=30,seed=2),dust(160,(-2,-1,-1),(2,1.6,2.2))]
    smoke(s,lambda t:hp(t)+[0,.55,-.05],1.0,2.4,lambda t:.7*ss(1.2,1.6,t),speed=1.3)
    s.lights=[flame_light(lambda t:hp(t)+[0,.32,.42],lambda t:hp(t)+[0,-.6,-.4],lambda t:.45*hot(t)*(t<1.12)+2.6*lit(t)+7*fl(t),size=.10,ref=1.,angle=165),rim((-3.2,2.2,-1.2),(0,0,0),p=2.6,size=.3),rim((4,1.4,2.4),(0,-.3,0),(.55,.7,1.),p=.55,size=.5)]
    s.cam=cam([(0,(-1.5,.10,1.75),(-1.30,-.10,0)),(.55,(-1.15,.12,1.7),(-.95,-.08,0)),(1.15,(.45,.22,1.95),(.62,.02,.05)),(1.8,(.35,.52,2.75),(.66,.55,.4))],shake=.004,hits=[(1.1,.5)],fov=36,fstop=.34); return s
def _field():
    q=rs_(2); gx,gz=np.meshgrid(np.arange(-26,27)*.52+.26,-np.arange(1,48)*.50-.35); P=np.c_[gx.ravel(),np.zeros(gx.size),gz.ravel()]; P[:,0]+=q.normal(0,.07,len(P)); P[:,2]+=q.normal(0,.07,len(P)); k=(np.abs(P[:,0])<-P[:,2]*.95+3.0); P=P[k]; c=np.round((P[:,0]-.26)/.52).astype(int); r=np.round((-P[:,2]-.85)/.5).astype(int); un=((c+2*(r%2)+(r//4))%4)==0; return P,un
@shot
def s02():   # three of every four: four hero matches, then a field to the horizon
    s=new(1.4,4.2,dome=((.012,.016,.030),(.002,.002,.003)),envI=.15,fog=(.035,0,.25,.5),center=(0,0,-6),radius=15,expo=1.35,**WARM); s.bias=.006; s.fog_lit=.10; s.fog_far=26
    x=[-.78,-.26,.26,.78]; ti=[2.10,2.30,2.52,99]; P,un=_field(); d=np.hypot(P[:,0],P[:,2]*1.0); TI=2.86+(d-.8)/17.+rs_(3).uniform(0,.10,len(P)); TI[un]=99
    lit=lambda t:np.clip((t-TI)/.16,0,1)*(1+.6*np.exp(-np.clip(t-TI,0,9)*6)); hl=lambda t:np.array([ss(a,a+.14,t)*(1+.8*math.exp(-max(0,t-a)*6)) for a in ti])
    gl="float lt=0.; float R_=length(wpos.xz*vec2(1.,1.)); float f_=clamp((time-2.86-(R_-.8)/17.)/.25,0.,1.); vec2 g_=(wpos.xz-vec2(.26,-.35))/vec2(.52,.5); float c_=vn(g_*1.3)*.8+.35; s.emit=vec3(1.,.42,.12)*f_*c_*.05*step(abs(wpos.x),-wpos.z*.95+3.4)*step(wpos.z,.4); s.rough=.32+.3*vn(wpos.xz*6.);"
    s.add(grid(60,60,plane='xz'),Mat(base=(.030,.024,.022),rough=.4,surface=gl),T(0,0,-20)); void(s,(.004,.003,.004),-40)
    for i in range(4): put_match(s,M((x[i],.55,.35),(0,20+i*30,[2,-2,1.5,-1][i])),lambda t,i=i:(.12*min(1,hl(t)[i]),hl(t)[i]*.8,hl(t)[i]),1.1)
    hp=[(M((x[i],.55,.35),(0,20+i*30,[2,-2,1.5,-1][i]))@np.array([0,.60,0,1]))[:3] for i in range(4)]
    for i in range(3): flame(s,tuple(hp[i]),lambda t,i=i:.62*(.3+.7*ss(ti[i],ti[i]+.3,t)),lambda t,i=i:hl(t)[i],seed=i+1.3)
    match_field(s,P,1.02,lit,5,size=.46,fl=.9)
    s.lights=[flame_light((-.26,1.75,.75),(-.1,0,.0),lambda t:2.6*sum(hl(t)[:3])/3,size=.45,ref=1.6,angle=165),flame_light(lambda t:(-2.4,2.4,-2-8*ss(2.9,3.9,t)),(-1,0,-9),lambda t:7*ss(2.9,3.5,t),size=1.2,ref=3.,angle=165,shadow=False,seed=4.),flame_light(lambda t:(2.6,2.4,-4-9*ss(2.9,3.9,t)),(1,0,-12),lambda t:7*ss(3.0,3.6,t),size=1.2,ref=3.,angle=165,shadow=False,seed=7.),rim((-5,4,-7),(0,.6,0),p=2.2,ref=6)]
    s.dust=[embers(260,(-7,.2,-14),(7,5,2),.55,1,(.004,.012),4.,lambda t:ss(2.6,3.4,t)),dust(150,(-2,0,-2),(2,2,3))]
    s.cam=cam([(1.4,(.40,1.02,3.3),(.0,.86,.35),dict(focus=3.0)),(2.6,(.05,1.05,2.75),(0,.90,.35),dict(focus=2.45)),(4.2,(-.35,4.3,4.4),(0,.1,-5.8),dict(focus=6.2))],shake=.003,fov=38,fstop=.40); return s
def portrait(s,name,h,xf,amt=.42,gray=1.,gam=1.05,gain=1.,tint=(1,.97,.93),cut=True,**k):
    W,H=imsize(A('photos',name+'.jpg')); m=relief(depthmap(name),h*W/H,h,amt*h,340); return s.add(m,photo(name,cut,gray,gam,gain,tint,**k),xf)
@shot
def s03():   # the one man, by matchlight
    s=new(3.7,6.2,dome=((.010,.013,.022),(.010,.005,.002)),envI=0.,fog=(.05,0,.1,.7),center=(0,0,0),radius=5,expo=1.0,**WARM); s.fog_lit=.10; s.fog_far=9; on=lambda t:.12+.88*ss(4.45,5.05,t)
    s.add(grid(30,18),Mat(surface=SKY,p0=lambda t:(.55*on(t),.15*on(t),.03*on(t),-.2),p1=(.004,.003,.003,2.6),shadow=False),M((0,0,-6)))
    portrait(s,'ivar_1920',4.2,M((.35,-.35,0),(0,-6,0)),.24,gain=.95,rough=.55)
    s.lights=[flame_light(lambda t:(-1.55+.12*nz(t,3,2),.25+.1*nz(t,1,3),2.1),(.35,.3,.4),lambda t:7.5*on(t),size=.12,ref=2.,angle=120),rim((3.2,2.2,-1.5),(.3,.4,0),p=5,size=.3,angle=80),flame_light((2.8,-2.4,1.6),(.4,0,.4),lambda t:1.2*on(t),ref=2.,size=.3)]
    flame(s,(-1.35,-1.18,1.55),1.25,lambda t:.75,seed=5.); put_match(s,M((-1.35,-1.75,1.55),(0,20,0)),lambda t:(.12,.9,1.)); smoke(s,(-1.3,.0,1.4),1.6,3.4,.35,3.,.9); smoke(s,(1.6,-2,.9),2.4,4.6,.22,7.,.6)
    s.dust=[embers(110,(-2.6,-1.8,.2),(2.6,2.2,2.8),.5,3,(.004,.011),4.),dust(160,(-3,-2,0),(3,2,3.2))]
    s.cam=cam([(3.7,(-.75,-.25,5.9),(.12,.15,.2)),(6.2,(.25,.30,3.75),(.30,.50,.2))],shake=.003,hits=[(4.96,.35)],fov=34,fstop=.40,focus=None,ease=lambda a,b,x:eout(a,b,x,1.6)); return s
@shot
def s04():   # governments beg: parliaments and a queue under a giant
    s=new(5.6,8.1,dome=((.030,.022,.030),(.012,.006,.003)),envI=0.,fog=(.055,.2,.55,.6),center=(0,1,-1),radius=10,expo=1.0,**WARM); s.fog_col=(.10,.034,.010); s.fog_lit=.12; s.fog_far=22
    backdrop(s,-15,54,26,7,(1.5,.46,.10,.35),(.10,.022,.010,2.6),2.); s.add(grid(50,40,plane='xz'),Mat(base=(.05,.035,.028),rough=.55,surface="s.base*=.6+.8*vn(wpos.xz*1.4); s.rough=.35+.4*vn(wpos.xz*3.);"),T(0,0,-6))
    portrait(s,'ivar_1930',12.5,lambda t:M((0,3.6+.25*ss(5.6,8.1,t),-8.2)),.12,gray=.65,gain=.8,tint=(1.,.80,.62))
    for i,(x,z,r,sc_,d,nc) in enumerate([(-5.4,-2.6,24,.78,True,8),(5.5,-2.9,-22,.80,True,8),(-9.2,-5.4,34,.9,False,6),(9.4,-5.6,-32,.9,True,6)]): parliament(s,M((x,0,z),(0,r,0),sc_),win=lambda t:.42,dome=d,nc=nc,flag=[(.5,.05,.05),(.08,.16,.42),(.45,.40,.32),(.10,.32,.14)][i],seed=float(i),base=(.20,.17,.15))
    q=rs_(5); P=[]; 
    for k in range(17): u=k/16; P.append((math.sin(u*5.2)*1.15*(1-u*.3)+q.normal(0,.05),0,2.6-u*8.6))
    P=np.array(P); mv=lambda t:P+np.c_[np.zeros(17),np.abs(np.sin(t*6.+np.arange(17)*1.7))*.025,np.full(17,-.30*(t-5.6))]
    for h,ix in(('top',slice(0,None,2)),('bowler',slice(1,None,2))): s.add(figurine(h),black(rough=.4),lambda t,ix=ix:inst(mv(t)[ix],None,.80))
    s.lights=[Light((0,9,-13),(0,0,1),(1.,.45,.16),30,1.2,110,.5,ref=6.),flame_light((-3.6,1.2,-4.6),(0,5,-8),9,ref=3.2,angle=140,size=.4),flame_light((3.8,.8,-4.4),(0,5,-8),6,ref=3.2,angle=140,size=.4,seed=4.),rim((-6,5,6),(0,.5,0),(.30,.42,.75),2.0,ref=7)]
    s.dust=[embers(200,(-7,0,-8),(7,7,4),.5,5,(.008,.022),2.6),dust(200,(-5,0,-3),(5,4,5),(.003,.008),(1,.7,.45))]
    s.cam=cam([(5.6,(1.5,.75,6.7),(.2,2.5,-3)),(8.1,(-.55,1.05,5.1),(-.05,3.35,-4))],shake=.002,fov=46,fstop=.30,focus=6.2); return s
BURN3="float n_=fbm(opos.xy*3.2+idat.y*7.)*.75+vn(opos.xy*22.)*.12; float e=idat.x*1.45-.30-n_*.9-(.5-opos.y)*.22; float ch=smoothstep(-.20,-.02,e); s.base*=mix(vec3(1.),vec3(.05,.035,.03),ch); s.metal*=1.-ch*.9; s.rough=mix(s.rough,.9,ch); float em=smoothstep(-.09,-.004,e)*step(e,0.); float f_=.45+.9*vn(opos.xy*46.+time*7.); s.emit+=vec3(1.,.22,.03)*em*f_*6.+vec3(1.,.72,.35)*pow(em,5.)*f_*9.; s.alpha*=step(e,0.); "
def _num(burn=False):
    s=new(7.7,12.4,dome=((.020,.020,.028),(.012,.007,.004)),envI=.55,fog=(.02,0,.4,.5),center=(0,.6,-.5),radius=7,expo=.95,**WARM); s.fog_lit=.08; void(s,(.0,.0,.0),-12); table(s,'marble_01',22,14,2.2,base=(.10,.085,.075),rough=.5)
    b=lambda t:np.clip((t-10.72)/1.05,0,1); N="$250,000,000"; at=[8.24+.055*i for i in range(12)]; at=[8.22,8.30,8.36,8.42,8.42,8.74,8.80,8.86,8.86,8.98,9.04,9.10]
    m=gold(rough=.24,surface="s.rough=.18+.16*vn(opos.xy*14.); "+BURN3); letters(s,N,'AbrilFatface-Regular.ttf',1.08,.30,m,M((0,.02,0)),at,2.4,.24,.022,data=lambda t,i:np.array([(float(b(t-.045*((i*5)%12)*.6)),i*.37,0,0)]))
    q=rs_(3); B=[]; 
    for c in range(26):
        x=q.uniform(-6.5,6.5); z=q.uniform(-4.2,-1.5); h=q.randint(2,9); r=q.normal(0,.12)
        for j in range(h): B.append((x+q.normal(0,.03),.1+j*.202,z+q.normal(0,.03),r+q.normal(0,.05)))
    B=np.array(B)
    for k in range(3): bundles(s,B[k::3,:3],B[k::3,3],k)
    cs=[(-3.9,0,1.0),(-3.2,0,1.35),(3.6,0,1.05),(4.3,0,.8),(2.95,0,1.5),(-4.6,0,1.3)]; s.add(coin(.26,.05),coinM(),inst(coin_stack(cs,[9,4,12,7,2,3],4),q.uniform(0,6,37)))
    s.dust=[dust(260,(-5,0,-2),(5,3,4)),embers(420,(-3.8,0,-.6),(3.8,3.6,1.4),1.1,9,(.004,.014),8.,lambda t:ss(10.8,11.2,t)*(1-ss(12.0,12.6,t)))]
    fl=lambda t:ss(10.75,11.2,t)*(1-ss(11.6,12.1,t)); s.lights=[Light((-4.5,4.6,3.6),(0,.3,0),(1.,.70,.40),lambda t:11*(1-.93*ss(10.7,11.5,t)),.5,60,.5,ref=5.),Light((4.5,3.4,-4.5),(0,.6,0),(.45,.62,1.),lambda t:7*(1-.75*ss(10.9,11.8,t)),.5,70,.5,ref=5.),flame_light(lambda t:(-1.5+3*ss(10.8,11.8,t),1.0,.9),(0,.1,-.6),lambda t:9*fl(t),size=.5,ref=1.8,angle=170),Light((0,5,-5),(0,.2,-1),(1.,.55,.25),lambda t:5*(1-ss(10.7,11.5,t)),.6,80,.5,ref=5.)]
    return s
@shot
def s05():
    s=_num(); s.cam=cam([(7.7,(-4.9,.62,2.9),(-2.6,.70,0)),(9.05,(-.9,.90,7.0),(-.12,.82,0)),(10.7,(1.2,1.30,8.1),(.02,.80,0))],shake=.003,hits=[(8.22,.5),(8.74,.6),(9.1,.4)],fov=36,fstop=.36); return s
@shot
def s06():
    s=_num(); s.cam=cam([(10.2,(-1.3,.45,7.9),(-.05,.86,0)),(12.6,(.6,.85,7.0),(.05,.98,0))],shake=.004,hits=[(11.16,.4)],fov=37,fstop=.36); return s
@shot
def s07():   # title: the box slides shut
    s=new(11.8,14.6,dome=((.018,.020,.030),(.012,.008,.005)),envI=.28,fog=(.02,0,.4,.5),center=(0,.4,0),radius=5,expo=.62,con=.6,leak=lambda t:.35*ss(12.9,13.6,t)*(1-ss(13.9,14.6,t)),**WARM); s.fog_lit=.06; table(s,'dark_wood',12,9,1.6,base=(.42,.36,.31))
    op=lambda t:.56*(1-ein(12.15,12.72,t,2.2)); matchbox(s,M((0,.33,0),(0,-9,0)),op); q=rs_(8)
    for i in range(15): a=q.uniform(0,6.28); r=q.uniform(1.75,3.5); put_match(s,M((r*math.cos(a)*1.25,.04,r*math.sin(a)*.85+.1),(0,q.uniform(0,360),90)),lambda t,b=(i%4==0):(.55 if b else 0.,0,0),2.0)
    s.lights=[flame_light((-3.0,2.5,1.0),(.2,.2,0),13,size=.22,ref=3.,angle=95,seed=2.),rim((3.2,3.2,-3.2),(0,.3,0),p=7,size=.5),Light(lambda t:(-3.5+7*ss(12.9,14.2,t),3.4,1.8),(0,.6,0),(1,.92,.8),lambda t:5.5*ss(12.8,13.1,t),.3,22,.9,ref=4.)]
    s.dust=[dust(240,(-3,.1,-2),(3,3,3)),sparks(90,12.70,12.76,(1.5,.35,0),(1.4,.8,0),.8,(.2,.6),2.,(.002,.005),(.9,.8,.65),1.5,3),embers(60,(-3,.1,-2),(3,3,2),.4,4,(.003,.008),4.)]
    s.cam=cam([(11.8,(3.3,1.25,1.9),(1.5,.35,.1),dict(focus=2.3)),(12.72,(1.3,2.3,2.9),(.5,.35,.05),dict(focus=3.3)),(14.6,(.02,3.55,2.05),(0,.42,.03),dict(focus=3.75))],shake=.002,hits=[(12.72,.8)],fov=36,fstop=.40); return s
@shot
def s08():   # the engineer: photograph on the drawings
    s=new(13.7,17.5,dome=((.022,.026,.038),(.012,.010,.008)),envI=.35,fog=(.015,0,.4,.5),center=(0,.4,0),radius=6,expo=.58,con=.6,**WARM); s.fog_lit=.05; table(s,'wood_table_001',14,10,1.8,base=(.55,.48,.42))
    s.add(sheet(6.6,4.57,.05,3),doc('blueprint.jpg',rough=.75),M((.5,.012,-.3),(0,7,0))); print_(s,'ivar_1920',1.72,M((-1.0,.10,.12),(0,-7,1)),gray=1.,gain=1.0,tint=(1.,.90,.76),curl=.05,seed=2); print_(s,'ivar_flight',2.0,M((-2.25,.05,-.55),(0,13,0)),gray=1.,gain=.8,tint=(1.,.86,.66),curl=.03,seed=5)
    letters(s,"IVAR",'AbrilFatface-Regular.ttf',.50,.13,brass(rough=.25,surface="s.emit+=vec3(1.,.66,.30)*.07*step(.6,s.N.y);"),M((.98,.09,-.72),(-52,-4,0)),[14.02,14.09,14.16,14.23],1.2,.22,.014,.02); letters(s,"KREUGER",'AbrilFatface-Regular.ttf',.50,.13,brass(rough=.25,surface="s.emit+=vec3(1.,.66,.30)*.07*step(.6,s.N.y);"),M((1.43,.09,.24),(-52,-4,0)),[14.34+.05*i for i in range(7)],1.2,.22,.014,.02)
    model(s,'round_spectacles',M((-.1,.10,1.42),(0,160,0),8.)); model(s,'magnifying_glass_01',M((2.9,.10,1.25),(0,40,0),6.)); s.add(tube([(0,0,0),(2.3,0,0)],.045,6),Mat(base=(.55,.12,.04),rough=.35),M((.6,.12,1.25),(0,14,0))); s.add(lathe([(0,0),(.04,.12),(.045,.13)],6),Mat(base=(.8,.65,.45)),M((.49,.12,1.277),(0,14,90)))
    s.lights=[Light((-3.4,3.6,-1.4),(0,0,.2),(1.,.72,.42),12,.4,75,.6,ref=4.),rim((4.2,2.6,1.8),(0,0,0),p=3.6),flame_light((1.8,1.5,-2.2),(.6,0,.2),3.0,ref=2.,size=.2)]; s.dust=[dust(260,(-3,.1,-2),(3,2.6,3))]
    s.cam=cam([(13.7,(-2.2,1.9,2.3),(-1.0,.05,.15),dict(focus=2.9)),(15.3,(.2,2.35,3.75),(.42,.05,.12),dict(focus=4.1)),(17.5,(1.25,2.05,3.45),(.98,.05,-.08),dict(focus=3.9))],shake=.003,hits=[(14.02,.3),(14.34,.3)],fov=38,fstop=.46); return s
@shot
def s09a():  # 1906 film of steelworkers, running through a projector gate
    s=new(17.0,18.6,dome=((.01,.012,.018),(.005,.005,.006)),envI=.1,center=(0,0,0),radius=6,expo=1.45,sat=1.1); void(s,(.002,.003,.005),-9); W,H=3.2,2.4; pitch=2.62
    roll=lambda t:-8.2*ein(17.0,17.62,17.0+17.62-min(t,17.62),2.2) if t<17.62 else 0.
    PERF="vec2 q_=vec2(abs(uv.x-.5)*2.,fract(uv.y*32.)); float h_=smoothstep(.04,.0,length(max(abs(vec2((q_.x-.925)*2.3,(q_.y-.5)*.33))-vec2(.045,.055),0.))-.03); s.base=vec3(.012,.010,.012); s.rough=.16; s.alpha=1.-h_;"
    s.add(grid(4.2,pitch*8,1,1),Mat(surface=PERF,use_alpha=False,blend=0),lambda t:M((0,roll(t)%pitch-pitch*0,-.01)))
    for i in range(-3,4): screen(s,'steel' if i%2==0 else 'skyline',17.0,96,W,H,lambda t,i=i:M((0,i*pitch+roll(t)+0.,0)),lambda t:1.5,1.)
    s.lights=[Light((-3,2,4),(0,0,0),(1.,.8,.55),4,.4,70,.6,ref=4.),rim((4,3,-2.),(0,0,0),p=6)]; s.dust=[dust(220,(-3,-2,.2),(3,2,3.5))]
    s.cam=cam([(17.0,(1.9,-.7,5.2),(.2,0,0)),(17.65,(.7,-.2,4.0),(0,0,0)),(18.6,(.05,.05,2.45),(0,.05,0))],shake=.004,hits=[(17.62,.4)],fov=40,fstop=.45); return s
@shot
def s09b():  # a steel frame builds itself skyward
    s=new(18.0,20.9,dome=((.05,.05,.07),(.03,.02,.015)),envI=.25,fog=(.034,2.,.08,.6),center=(0,9,0),radius=15,expo=.92,shT=(-.004,.004,.012),hiT=(.02,.006,-.02)); s.fog_col=(.13,.055,.022); s.fog_lit=.05; s.fog_far=60
    backdrop(s,-46,320,120,22,(1.15,.42,.13,.46),(.05,.04,.055,1.5),5.); q=rs_(11); nf=22; fh=1.05; bx=np.array([-1.8,-.6,.6,1.8]); T0=lambda f:18.0+f*.105
    M_=[];TI=[]; 
    for f in range(nf):
        y=f*fh
        for i,x in enumerate(bx):
            for j,z in enumerate(bx): M_.append(beamline((x,y,z),(x,y+fh,z),.13)); TI.append(T0(f)+q.uniform(0,.12))
        for z in bx: M_.append(beamline((-1.9,y+fh,z),(1.9,y+fh,z),.11)); TI.append(T0(f)+.12+q.uniform(0,.14))
        for x in bx: M_.append(beamline((x,y+fh,-1.9),(x,y+fh,1.9),.11)); TI.append(T0(f)+.12+q.uniform(0,.14))
        if f%2==0:
            for sg in(-1.8,1.8): M_.append(beamline((-1.8,y,sg),(-.6,y+fh,sg),.05)); TI.append(T0(f)+.2); M_.append(beamline((1.8,y,sg),(.6,y+fh,sg),.05)); TI.append(T0(f)+.2)
    M_,TI=np.array(M_),np.array(TI); off=q.normal(0,1,(len(M_),3))*[2.2,1.,2.2]+[0,2.6,0]
    def xf(t): k=np.clip((t-TI)/.30,0,1); e=(1-(1-k)**3); m=M_.copy(); m[:,:3,3]+=off*(1-e)[:,None]; m[:,:3,:3]*=np.where(k>0,1,1e-4)[:,None,None]; return m
    s.add(box(1,1,1,.02),steel(base=(.20,.13,.10),rough=.55,surface="s.base*=.7+.6*vn(opos.xy*vec2(3.,9.)); vec2 r_=fract(uv*vec2(3.,14.))-.5; s.N=normalize(s.N+smoothstep(.22,.10,length(r_))*vec3(r_,0.)*1.6);"),xf)
    # distant city: slabs with lit windows
    n=150; B=np.c_[q.uniform(-34,34,n),np.zeros(n),q.uniform(-30,-7,n)]; hh=q.uniform(3,13,n)*(1+.6*(q.rand(n)>.85)); ww=q.uniform(1.4,3.4,n); B[:,1]=hh/2-1; near=(np.abs(B[:,0])<4.5)&(B[:,2]>-12); hh[near]*=.35
    s.add(box(1,1,1,.004),Mat(base=(.022,.018,.018),rough=.95,surface="vec2 w_=uv*vec2(9.,26.); vec2 c_=floor(w_); vec2 g_=abs(fract(w_)-.5); float l_=step(.80,h21(c_+idat.x*91.))*step(g_.x,.26)*step(g_.y,.30)*step(abs(s.N.y),.5); s.emit=vec3(1.,.52,.20)*l_*.16;"),inst(B,None,np.c_[ww,hh,ww]),data=np.c_[q.rand(n),np.zeros((n,3))])
    wp=lambda t:T0(int(min(nf-1,(t-18.0)/.105)))
    s.dust=[sparks(500,18.1,20.7,lambda t:(bx[int(t*31)%4],((t-18.)/.105)*fh,bx[int(t*47)%4]),(0,.4,0),.8,(.3,.9),4.,(.010,.026),power=18,seed=4),dust(260,(-5,0,-2),(5,24,7),(.008,.02),(1,.8,.6))]
    s.lights=[Light((-14,16,-16),(0,10,0),(1.,.52,.22),26,1.,70,.5,ref=14.),Light((9,16,14),(0,11,0),(.42,.55,.95),4.5,1.,60,.5,ref=14.)]
    s.cam=cam([(18.0,(3.4,.6,6.2),(-.1,3.2,0)),(19.4,(4.6,9.5,8.2),(-.1,10.4,0)),(20.9,(5.6,19.4,8.6),(-1.0,17.2,-3))],shake=.004,fov=48,fstop=.25,focus=8.); return s
@shot
def s10():   # 1912 share certificate: the family factories, engraved; their smoke dies
    s=new(20.3,23.8,dome=((.022,.026,.040),(.012,.010,.008)),envI=.25,fog=(.02,0,.4,.5),center=(0,.2,0),radius=5,expo=lambda t:.98-.42*ss(21.45,21.75,t)*(1-ss(22.5,22.8,t)),sat=lambda t:1.3-.7*ss(21.45,21.8,t)*(1-ss(22.5,22.8,t)),shT=(-.006,.002,.018)); s.fog_lit=.06; table(s,'fabric_leather_01',12,10,3.,base=(.30,.22,.18))
    W=4.; H=W*5513/3899; s.add(sheet(W,H,.045,6),Mat(tex=A('photos','share_1912.jpg'),nrm=A('papers','fibre_nor.jpg'),rough=.75,bump=.6,trans=.2),M((0,.015,0)))
    pt=lambda u,v:np.array([(u-.5)*W,.07,(v-.5)*H]); a,b=pt(.325,.262),pt(.665,.262); dead=lambda t:1-ss(21.4,21.95,t)
    for p,k in((a+[.0,0,-.04],1.),(b+[-.12,0,-.04],2.)):
        for d in(0,.10): smoke(s,tuple(p+[d-.05,0,0]),.55,1.15,lambda t:.95*dead(t),k+d*9,1.1,(.10,.09,.09))
    G=lambda t:ss(22.55,22.85,t); s.lights=[Light(lambda t:(-2.2+1.2*ss(20.3,23.8,t),2.1,-2.2),lambda t:(0,0,-.9+2.4*G(t)),(1.,.76,.48),lambda t:3.4*(1-.85*ss(21.45,21.75,t)*(1-G(t))),.35,95,.6,ref=2.8),rim((3,2.2,.5),(0,0,0),p=1.6,ref=3.5)]
    s.add(lathe([(0,0),(.30,.0),(.34,.02),(.33,.05),(.24,.065),(.23,.055),(0,.05)],40),Mat(base=(.42,.02,.02),rough=.32,surface="s.N=normalize(s.N+.25*vec3(vn(opos.xz*20.)-.5,0,vn(opos.xz*20.+7.)-.5));"),lambda t:M((1.42,.075+1.4*(1-ein(22.95,23.2,t)),1.42),(0,20,0),.72),vis=lambda t:t>22.95); s.add(text3d('K','AbrilFatface-Regular.ttf',.30,.05,.012),Mat(base=(.50,.03,.025),rough=.3),lambda t:M((1.42,.11+1.4*(1-ein(22.95,23.2,t)),1.52),(-90,20,0)),vis=lambda t:t>22.95)
    s.dust=[dust(200,(-2,.1,-2),(2,1.8,3)),ash(90,(-2,.1,-2),(2,2,1.5),4,(.004,.010),.2)]
    s.cam=cam([(20.3,(-1.6,.95,.35),(-.85,.05,-1.25),dict(focus=1.75)),(21.4,(-.35,.95,.35),(-.25,.07,-1.28),dict(focus=1.8)),(22.35,(.5,1.05,.35),(.30,.05,-1.25),dict(focus=1.8)),(23.0,(.85,1.45,3.0),(.62,.05,1.9),dict(focus=1.75)),(23.8,(.70,1.2,2.75),(.62,.05,1.85),dict(focus=1.65))],shake=.003,hits=[(23.2,.6)],fov=36,fstop=.80); return s
DT=[23.42+.205*i for i in range(20)]
@shot
def s11():   # rivals fall like dominoes
    s=new(23.1,26.4,dome=((.022,.026,.040),(.014,.010,.007)),envI=.45,fog=(.02,0,.4,.5),center=(3,.6,0),radius=8,expo=.92,**WARM); s.fog_lit=.06; table(s,'dark_wood',30,14,3.,base=(.34,.27,.23)); void(s,(.002,.002,.003),-9)
    w,h,d,g=1.12,1.62,.44,.98; n=20; F=math.radians(63); th=lambda t,i:F*np.clip((t-DT[i])/.36,0,1)**2.0 - (.05*math.sin(min(1,(t-DT[i]-.36)/.14)*math.pi) if t>DT[i]+.36 else 0)
    def xf(t):
        out=[]
        for i in range(n): a=th(t,i); out.append(T(i*g+d/2,0,math.sin(i*.33)*.10)@R('z',-math.degrees(a))@T(-d/2,h/2,0)@R('y',-90))
        return np.array(out)
    box_block(s,xf,np.c_[np.array([1,4,7,2,5,0,3,1])[np.arange(n)%8],np.zeros((n,3))],w,h,d)
    s.lights=[Light(lambda t:(cx(t)-4.2,3.8,3.6),lambda t:(cx(t)+.6,.5,0),(1.,.72,.42),12,.4,70,.6,ref=5.),Light(lambda t:(cx(t)+4.,2.6,-3.2),lambda t:(cx(t),.7,0),(.42,.6,1.),11,.4,80,.6,ref=4.5)]
    cx=lambda t:-.3+(t-23.42)/.205*g*.93; s.lights=[Light(lambda t:(cx(t)-4.2,3.8,3.6),lambda t:(cx(t)+.6,.5,0),(1.,.72,.42),12,.4,70,.6,ref=5.),Light(lambda t:(cx(t)+4.,2.6,-3.2),lambda t:(cx(t),.7,0),(.42,.6,1.),11,.4,80,.6,ref=4.5)]
    s.dust=[dust(420,(-2,.05,-2),(16,2.8,3.4))]+[sparks(26,DT[i]+.34,DT[i]+.38,((i+1.35)*g,.06,.2),(.9,.35,.6),.45,(.25,.6),.8,(.003,.008),(.8,.7,.6),.55,20+i) for i in range(1,14)]
    s.cam=lambda t:dict(eye=np.array([cx(t)-2.6+.9*ss(23.1,26.4,t),1.05+.35*math.sin((t-23.1)*.9),2.5-.25*ss(23.1,26.4,t)])+np.array([nz(t,1),nz(t,4),0])*.012,at=np.array([cx(t)+.75,.62,-.05]),fov=41,focus=3.35,fstop=.30,roll=-2+1.5*ss(23.1,26.4,t)); return s
@shot
def s12():   # the whole wall turns to one brand
    s=new(26.0,28.7,dome=((.022,.026,.040),(.014,.010,.007)),envI=.35,fog=(.02,0,.3,.5),center=(0,2.6,0),radius=9,expo=.95,**WARM); s.fog_lit=.07; s.add(grid(24,14,plane='xz'),wood('old_wood_floor',4.,base=(.40,.33,.28)),T(0,0,3))
    w,h,d=1.0,1.46,.42; nx,ny=15,6; gx,gy=np.meshgrid(np.arange(nx)-(nx-1)/2,np.arange(ny)); P=np.c_[gx.ravel()*1.06,gy.ravel()*1.52+.76,np.zeros(gx.size)]; r=np.hypot(P[:,0],(P[:,1]-3.0)*1.1); q=rs_(6); t0=26.35+r*.115+q.uniform(0,.06,len(P))
    def xf(t): k=np.clip((t-t0)/.42,0,1); k=k*k*(3-2*k); return inst(P+np.c_[np.zeros(len(P)),np.zeros(len(P)),np.sin(k*np.pi)*.55],k*np.pi)
    box_block(s,xf,np.c_[np.array([0,1,2,3,4,5,7,7])[q.randint(0,8,len(P))],np.zeros((len(P),3))],w,h,d,back='label_p.jpg'); s.add(box(17,.10,1.,.01),wood('dark_wood',2.),np.array([T(0,-.05+j*1.52-.0,-.2) for j in range(7)])@np.eye(4)); s.add(grid(26,14),Mat(base=(.02,.018,.018)),T(0,5,-.6))
    portrait(s,'ivar_1930',4.9,M((.1,2.25,2.7)),.10,gray=.85,gam=1.25,gain=.62,tint=(1,.94,.86)); on=lambda t:.10+.90*ss(27.15,27.65,t)
    s.lights=[Light((-5.,6.2,7.5),(0,2.6,0),(1.,.72,.44),12,.6,62,.6,ref=7.),flame_light((-2.6,1.4,5.6),(0,2.8,2.8),lambda t:1.8*on(t),ref=3.,size=.3,angle=100),rim((4.6,5.6,1.2),(.1,3.,2.8),p=9,ref=4.5),rim((-4.6,5.6,1.0),(.1,3.,2.8),(1.,.55,.25),7,ref=4.5)]; s.dust=[dust(320,(-5,0,.6),(5,6,7),(.003,.008))]
    s.cam=cam([(26.0,(-3.4,3.3,6.2),(-1.4,3.0,0)),(28.7,(.8,2.35,9.4),(.1,3.05,.8))],shake=.002,hits=[(27.59,.35)],fov=42,fstop=.30,focus=7.2); return s
