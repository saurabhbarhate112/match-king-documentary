"""Shots 13-24: Europe's debts, the monopoly bargain, the map, the palace, the telephone, the dividends."""
from shots_a import *
SH={}
def shot(f): SH[f.__name__]=f; return f
COLD=dict(shT=(-.012,.002,.022),hiT=(.0,.004,.006),sat=.95)
U=json.load(open(A('papers','map_meta.json'))); MW,MH=12.,9.
uv2=lambda k:np.array([(U[k][0]-.5)*MW,0,(U[k][1]-.5)*MH])
def mapbase(s,lit=None,col=(1.,.50,.16),glow=1.):
    """map on a dark table; lit(t)-> dict id->0..1 lights whole countries"""
    s.add(grid(MW,MH,plane='xz'),doc('map.jpg',shadow=False,aux=A('papers','map_id.png'),tile=(1,1,0,0),base=(.92,.86,.78),surface=(("int id_=int(texture(tAux,uv,-2.).r*255./18.+.5); vec4 q_=vec4(P0); float g_=0.; if(id_==1) g_=P0.x; if(id_==2) g_=P0.y; if(id_==3) g_=P0.z; if(id_==4) g_=P0.w; if(id_==5) g_=P1.x; if(id_>=9) g_=P1.y; float m_=.55+.6*fbm(uv*26.+vec2(0.,-time*.5)); s.emit+=vec3(%f,%f,%f)*g_*m_*s.base*%f;"%(*col,glow)) if lit else ''),p0=(lambda t:lit(t)[:4]) if lit else None,p1=(lambda t:(*lit(t)[4:],0,0)) if lit else None))
    s.add(box(MW+.5,.12,MH+.5,.02),brass(base=(.40,.26,.12),rough=.45),T(0,-.075,0)); s.add(grid(40,30,plane='xz'),wood('dark_wood',7.,base=(.35,.30,.26)),T(0,-.14,0))
@shot
def s13():   # the prize: Europe on the table, a lamp swings on
    s=new(28.1,30.4,dome=((.020,.026,.045),(.010,.008,.006)),envI=.12,fog=(.035,0,.35,.7),center=(0,.3,0),radius=8,expo=1.0,**WARM); s.fog_lit=.16; s.fog_far=14; mapbase(s)
    on=lambda t:(ss(29.38,29.46,t)*(1-.7*ss(29.47,29.52,t))+.7*ss(29.53,29.60,t)); sw=lambda t:.55*math.exp(-(t-29.4)*.35)*math.sin((t-29.4)*2.6+.6) if t>28 else 0
    lp=lambda t:np.array([1.0*math.sin(sw(t))*2.4-.2,4.4,.0+.3*math.cos(t)]); s.lights=[Light(lp,lambda t:(lp(t)[0]*1.8,0,-.2),(1.,.70,.38),lambda t:15*on(t),.16,74,.35,ref=4.),rim((-6,4.5,-6),(0,0,0),p=4.2,ref=7,size=.7,angle=80)]
    s.add(lathe([(.05,.5),(.10,.48),(.16,.30),(.62,.02),(.66,.0),(.60,.01),(.13,.27)],44),black(rough=.3),lambda t:T(*lp(t))); s.add(lathe([(0,-.12),(.09,-.08),(.12,0),(.06,.12),(0,.14)],20),Mat(emit=lambda t:np.array((1.,.72,.40))*26*on(t)),lambda t:T(*lp(t)),shadow=False); s.add(beamline((0,.5,0),(0,6,0),.02),black()) if False else None
    q=rs_(3); P=np.array([uv2(k)+[q.normal(0,.12),0,.30] for k in('Poland','Greece','Hungary','France','Germany','Yugoslavia','Romania','Italy','Turkey')]); s.add(figurine('top'),Mat(base=(.30,.28,.26),rough=.35),inst(P,q.uniform(0,6,len(P)),.34))
    model(s,'magnifying_glass_01',M((4.6,.02,3.0),(0,35,0),7.)); s.dust=[dust(420,(-5,.1,-4),(5,4,5),(.003,.009))]
    s.cam=cam([(28.1,(-4.6,.85,4.2),(-1.2,.25,.4),dict(focus=4.4)),(29.4,(-1.8,1.5,5.1),(-.2,.25,.2),dict(focus=5.0)),(30.4,(-.2,2.9,5.7),(.0,.0,-.1),dict(focus=6.2))],shake=.002,fov=42,fstop=.28); return s
@shot
def s14():   # after the war: ruins in layers
    s=new(30.1,33.4,dome=((.05,.065,.09),(.02,.022,.026)),envI=0.,fog=(.0,0,.3,0),center=(0,1,0),radius=8,expo=1.2,**{**COLD,'con':.55}); void(s,(.02,.026,.034),-14)
    s.add(photo_mesh('ypres',14.5,4.6,nx=360),photo('ypres',cut=False,gray=1.,gam=1.5,gain=.42,tint=(.60,.80,1.),rough=.95,shadow=True),M((-.6,3.0,-8.2)))
    for i in range(7): fogcard(s,(-2+1.3*i-2.2,.5+.25*(i%3),-4.6+i*.8),11,3.4,.30,.10+.02*i,i+1.,(.10,.135,.18))
    q=rs_(5)   # foreground: barbed wire and splintered posts
    for x,z,r in((-3.0,1.3,8),(-.9,1.9,-10),(1.9,1.5,6),(4.0,1.9,-6)): s.add(box(.13,2.2,.13,.02),Mat(base=(.05,.05,.055),rough=.95),M((x,.35,z),(q.normal(0,5),q.uniform(0,90),r)))
    for k in range(5):
        u=np.linspace(-5,5,60); y=.35+k*.25+.10*np.sin(u*1.3+k)+q.normal(0,.012,60); z=1.6+.18*np.sin(u*2.1+k*2); s.add(tube(np.c_[u,y,z],.010,5),Mat(base=(.05,.05,.055),rough=.6,metal=.6))
        for j in range(18): x=q.uniform(-4.5,4.5); i=int((x+5)/10*59); a=q.uniform(0,3); [s.add(tube([(x-.05*math.cos(b),y[i]-.05*math.sin(b),z[i]),(x+.05*math.cos(b),y[i]+.05*math.sin(b),z[i]+.02)],.008,4),Mat(base=(.05,.05,.055),rough=.6)) for b in(a,a+1.4)] if j<9 else None
    letters(s,"1918",'AbrilFatface-Regular.ttf',2.5,.22,Mat(base=(.26,.30,.36),rough=.7,surface="s.base*=.35+1.1*fbm(opos.xy*2.2)*smoothstep(-.1,.7,opos.y+.2);"),M((.2,.35,-1.4),(0,0,0)),[30.44+.05*i for i in range(4)],.0,.5,.03)
    fl=lambda t:max(0,math.exp(-abs(t-31.42)*9)*1.0)+.7*math.exp(-abs(t-31.66)*12); s.lights=[Light((-7,8,-3),(0,1.8,-5),(.55,.75,1.),20,1.,90,.6,ref=8.),Light((6,2.2,2),(0,1.8,-5),(1.,.50,.22),lambda t:5+16*fl(t),.6,100,.6,ref=7.),Light((0,7,3),(0,.6,1.5),(.5,.66,.95),2.2,.6,80,.6,ref=6.)]
    s.dust=[ash(420,(-5,-.5,-4),(5,5,3.2),6,(.006,.018),.32,(.62,.68,.78)),embers(90,(-5,0,-4),(5,4,2),.4,7,(.006,.014),2.6)]
    s.cam=cam([(30.1,(-1.7,1.15,6.4),(-.4,1.65,-3)),(33.4,(1.25,1.45,4.9),(.25,1.75,-3))],shake=.004,hits=[(31.42,.5),(31.66,.3)],fov=42,fstop=.34,focus=8.2); return s
@shot
def s15():   # broke: the lights of a government go out; a last coin settles
    s=new(32.0,33.9,dome=((.028,.038,.060),(.010,.010,.012)),envI=.2,fog=(.05,0,.5,.7),center=(0,.8,0),radius=6,expo=1.1,**COLD); s.fog_col=(.006,.010,.018); s.fog_lit=.12; s.fog_far=14; backdrop(s,-14,60,30,6,(.05,.085,.15,.6),(.012,.018,.032,2.2),3.)
    s.add(grid(40,30,plane='xz'),Mat(base=(.06,.065,.075),rough=.5,surface="s.rough=.25+.5*vn(wpos.xz*2.); s.base*=.6+.8*vn(wpos.xz*3.);"))
    off=lambda t:1-ss(32.70,32.76,t)*.94-.5*(ss(32.45,32.48,t)-ss(32.50,32.55,t)); parliament(s,M((.7,0,-2.2),(0,-16,0),.95),win=lambda t:.8*off(t),flag=(.16,.17,.20),base=(.30,.31,.34)); b=32.72
    def c(t):   # Euler disc settling
        k=cl((b-t)/1.2); a=62*k**.6; sp=(t-32.)*(1300/(.25+k)); r=.42; return M((-1.05,.03+r*math.sin(math.radians(a))*.98,1.75),(0,sp*.35,0))@R('x',a)@R('y',sp)
    s.add(coin(.42,.055),coinM(p1=(.42,0,0,0)),c); s.lights=[Light((-3.2,2.8,3.6),(-.9,.1,1.7),(1.,.72,.40),5,.2,46,.7,ref=3.5),rim((4,4.5,-4),(0,.8,-1),p=11,ref=5.5),flame_light((.7,1.5,-.2),(.7,.4,-1.6),lambda t:2.0*off(t),ref=1.6)]
    s.dust=[ash(240,(-4,0,-3),(4,4,3.5),9,(.003,.010),.25,(.7,.8,1.))]; s.cam=cam([(32.0,(-1.9,.95,4.4),(-.4,.75,0)),(33.9,(-1.35,.42,3.55),(-.55,.55,0))],shake=.003,hits=[(32.72,.35)],fov=40,fstop=.30,focus=2.5); return s
@shot
def s16():   # the offer: Kreuger at his desk
    s=new(33.5,35.9,dome=((.020,.022,.032),(.012,.008,.005)),envI=.12,fog=(.04,0,.3,.6),center=(0,1,0),radius=6,expo=1.0,**WARM); s.fog_lit=.14; s.fog_far=12; s.add(grid(18,9),wood('dark_paneled_wood',3.,base=(.50,.42,.36)),M((0,2.5,-2.6)))
    portrait(s,'ivar_office',3.35,M((.15,.86,.05),(0,-3,0)),.26,gain=1.0,tint=(1.,.93,.84)); s.add(box(8,.16,2.6,.02),wood('rosewood_veneer1',2.4,base=(.6,.5,.44)),T(0,-.06,.75))
    L=lamp(s,(-1.95,.02,.25),28,lambda t:1.,9.); phone(s,M((1.95,.02,.35),(0,-32,0),.72)); bundles(s,[(1.05,.12,1.05),(1.02,.32,1.03)],[.2,.32],0,.95); s.add(sheet(1.2,1.6,.03,4),doc('contract.jpg'),M((-.55,.03,1.2),(0,12,0)))
    s.lights=[L,Light((-1.6,2.0,2.6),(.1,1.0,0),(1.,.68,.38),6.5,.25,70,.7,ref=2.8),rim((3.4,3.6,-1.4),(.2,1.7,-.3),p=9,ref=4.)]; smoke(s,(1.15,.3,.7),1.2,2.8,.32,3.,.7); s.dust=[dust(260,(-3,0,-1),(3,3,3))]
    s.cam=cam([(33.5,(1.75,1.15,5.0),(.30,.95,0)),(35.9,(-.45,1.30,3.75),(.10,1.12,0))],shake=.002,fov=38,fstop=.38,focus=None); return s
@shot
def s17():   # millions: a storm of notes
    s=new(35.2,37.5,dome=((.03,.03,.036),(.02,.014,.010)),envI=.35,fog=(.03,0,.2,.5),center=(0,1.5,0),radius=8,expo=1.0,**WARM); s.fog_lit=.10; s.fog_far=16; void(s,(.004,.003,.002),-12); table(s,'dark_wood',30,20,5.,base=(.35,.29,.25)); q=rs_(12); n=330
    x0=q.uniform(-7,7,n); z0=q.uniform(-7,4.6,n); t0=q.uniform(34.4,37.3,n); v=q.uniform(2.5,4.2,n); ph=q.uniform(0,6.28,(n,3)); H=8.; ry=q.uniform(0,6.28,n); lay=q.uniform(.01,.16,n)
    def pos(t,i):
        a=t-t0[i]; y=np.maximum(H-v[i]*np.maximum(a,0)-(a<0)*0,lay[i]); fl=np.clip((y-lay[i])/1.0,0,1); return inst(np.c_[x0[i]+.5*np.sin(a*2.4+ph[i,0])*fl,y+(a<0)*20,z0[i]+.4*np.cos(a*2.1+ph[i,1])*fl],ry[i]+a*1.2*fl,None,.7*np.sin(a*3.6+ph[i,1])*fl,.8*np.sin(a*3.1+ph[i,2])*fl)
    notes(s,n,pos,3,w=1.5); hits=[35.55+.0,35.78,36.02,36.23]; B=[(-1.9,0,.4,.2),(-.1,0,-.1,-.12),(1.8,0,.35,.15),(-.1,.62,-.05,.08)]
    for (x,y,z,r),h in zip(B,hits):
        for j in range(3): bundles(s,(lambda t,x=x,y=y,z=z,r=r,h=h,j=j:inst([(x,.1+y+j*.204+6*(1-ein(h-.25,h,t,2.)),z)],[r+j*.05])),0,(j+int(x>0))%3,1.75)
    s.lights=[Light((-4,6.5,3.5),(0,.6,0),(1.,.74,.44),14,.5,72,.6,ref=6.),rim((4.5,4.,-5),(0,1,0),p=15,ref=6.),flame_light((0,1.2,4.5),(0,.5,0),2.2,ref=3.)]
    s.dust=[dust(200,(-4,0,-3),(4,5,5))]; s.cam=cam([(35.2,(-2.9,.85,5.6),(-.7,1.15,0)),(37.5,(1.7,1.65,4.9),(.1,.95,0))],shake=.003,hits=[(h,.6) for h in hits],fov=44,fstop=.30,focus=5.3); return s
@shot
def s18():   # the price: every match sold in your country; the seal comes down
    s=new(37.0,40.3,dome=((.020,.022,.030),(.012,.010,.008)),envI=.25,fog=(.02,0,.4,.5),center=(0,.2,0),radius=5,expo=.80,**WARM); s.fog_lit=.06; table(s,'fabric_leather_01',14,12,3.,base=(.26,.16,.12)); W,H=3.6,3.6*2700/2000
    s.add(sheet(W,H,.03,7),doc('contract.jpg'),M((0,.012,0))); pt=lambda u,v,y=.05:np.array([(u-.5)*W,y,(v-.5)*H]); hl=lambda t:(ss(37.95,38.2,t),ss(38.15,38.75,t))
    s.add(grid(1,1,plane='xz'),Mat(base=(.75,.10,.03),alpha=.9,blend=1,surface="float e_=vn(uv*vec2(60.,5.))*.3; s.alpha=.55*step(uv.x+e_*.06,P0.x)*smoothstep(0.,.22,uv.y+e_*.2)*smoothstep(1.,.75,uv.y-e_*.2);",p0=lambda t:(hl(t)[1],0,0,0),shadow=False),M(tuple(pt(.415,.6245,.045)),(0,0,0),(.51*W,1,.012*H)))
    K=39.03; dn=lambda t:.115+2.1*(1-ein(K-.22,K,t,2.4))+1.3*ss(K+.22,K+.75,t); X=lambda t:M(tuple(pt(.72,.76,dn(t))),(0,25,0))
    s.add(lathe([(0,0),(.30,0),(.31,.02),(.31,.13),(.24,.18),(.10,.26),(.085,.40),(.13,.70),(.16,1.0),(.12,1.28),(.05,1.36),(0,1.37)],48),brass(rough=.25),X,vis=lambda t:t>K-.3)
    s.add(lathe([(0,.0),(.385,0),(.42,.03),(.40,.075),(.335,.085),(.32,.045),(0,.045)],56),Mat(base=(.46,.018,.016),rough=.28,surface="s.N=normalize(s.N+.4*vec3(vn(opos.xz*9.)-.5,0,vn(opos.xz*9.+7.)-.5)*step(.3,length(opos.xz)));"),M(tuple(pt(.72,.76,.04))),vis=lambda t:t>K-.02)
    s.add(text3d('KT','AbrilFatface-Regular.ttf',.34,.05,.012),Mat(base=(.50,.022,.018),rough=.3),M(tuple(pt(.72,.785,.085)),(-90,8,0)),vis=lambda t:t>K)
    s.lights=[Light((-2.6,2.4,-1.6),(0,0,.4),(1.,.74,.45),5.2,.28,90,.6,ref=3.),rim((3,1.8,2.2),(0,0,.4),p=1.8,ref=3.2)]; s.dust=[dust(220,(-2,.1,-2),(2,2,3)),sparks(70,K,K+.03,tuple(pt(.72,.76,.1)),(0,.7,0),1.0,(.25,.7),1.5,(.003,.007),(.9,.8,.65),.9,8)]
    s.cam=cam([(37.0,(-1.35,.85,.95),(-.95,.04,-.35),dict(focus=1.6)),(38.1,(-.55,.95,1.75),(-.45,.04,.35),dict(focus=1.7)),(38.9,(.55,1.15,2.75),(.45,.05,1.05),dict(focus=2.1)),(40.3,(.75,1.35,3.3),(.35,.05,.85),dict(focus=2.7))],shake=.003,hits=[(K,1.)],fov=38,fstop=.36); return s
IG=dict(Poland=40.61,Greece=42.02,Hungary=43.02,France=44.19,Germany=46.72,Yugoslavia=47.45,Romania=47.6,Latvia=47.72,Lithuania=47.8,Estonia=47.9,Turkey=48.0)
def _map():
    s=new(39.9,49.2,dome=((.016,.020,.034),(.008,.006,.005)),envI=.10,env='brown_photostudio_02',fog=(.03,0,.4,.6),center=(0,.4,0),radius=8,expo=1.15,**WARM); s.fog_lit=.10; s.fog_far=14; g=lambda k,t:ss(IG[k],IG[k]+.45,t)*(1+1.2*math.exp(-max(0,t-IG[k])*4))
    mapbase(s,lambda t:(g('Poland',t),g('Greece',t),g('Hungary',t),g('France',t),g('Germany',t),.8*ss(47.45,48.1,t)),glow=1.15); L=.62
    for i,k in enumerate(IG):
        p=uv2(k); h=L*(1. if i<5 else .62); m=M((p[0],h/2-.02,p[2]),(0,i*40,(-1)**i*3)); b=IG[k]; li=lambda t,b=b:ss(b,b+.12,t)*(1+.9*math.exp(-max(0,t-b)*7))
        put_match(s,lambda t,m=m,b=b,h=h:T(0,2.2*(1-ein(b-.42,b-.16,t,2.)),0)@m,lambda t,li=li,b=b:(.04+.10*ss(b,b+.5,t)*(t>b),li(t)*.8,li(t)),h)
        tip=(m@np.array([0,h/2+.05,0,1]))[:3]; flame(s,tuple(tip),lambda t,b=b,h=h:h*.95*(.3+.7*ss(b,b+.3,t)),li,seed=i+2.); s.dust.append(sparks(60,b-.01,b+.10,tuple(tip),(0,1.2,0),.9,(.2,.6),1.8,(.003,.008),power=20,seed=30+i))
    gold_=gold(rough=.22,surface="s.rough=.17+.14*vn(opos.xy*20.); vec3 r_=reflect(-V,s.N); s.emit+=vec3(1.,.60,.22)*(.10+.55*pow(clamp(r_.y*.5+.5,0.,1.),2.)+.8*exp(-pow((r_.y-.25+.25*r_.x)*3.5,2.)))*.55;")
    a=uv2('France')+[-.55,.02,.95]; letters(s,"$75,000,000",'AbrilFatface-Regular.ttf',.46,.13,gold_,M(tuple(a),(-14,9,0)),[44.80,44.90,45.0,45.08,45.20,45.26,45.32,45.38,45.44,45.50,45.56],1.5,.22,.010)
    a=uv2('Germany')+[-.45,.02,.62]; letters(s,"$125,000,000",'AbrilFatface-Regular.ttf',.54,.15,gold_,M(tuple(a),(-14,-7,0)),[47.33,47.41,47.49,47.57,47.69,47.74,47.79,47.84,47.92,47.97,48.02,48.07],1.5,.22,.012)
    f=[max(IG,key=lambda k:0)]; act=lambda t:[k for k in list(IG)[:5] if t>=IG[k]-.1][-1] if t>IG['Poland']-.1 else 'Poland'
    def lp(k): return tuple(uv2(k)+[0,1.05,.10])
    Pw=lambda k,p=1.35:(lambda t:p*g(k,t)*(1. if t<IG[k]+3.5 else .8))
    kf=lambda t:np.asarray(cam_c(t)['at'],float); s.lights=[flame_light(lambda t:lp('Poland') if t<44.0 else lp('France'),lambda t:tuple(uv2('Poland' if t<44.0 else 'France')),lambda t:Pw('Poland')(t) if t<44.0 else Pw('France',1.6)(t),ref=1.3,angle=165,size=.10),flame_light(lambda t:lp('Hungary') if t<46.0 else lp('Germany'),lambda t:tuple(uv2('Hungary' if t<46 else 'Germany')),lambda t:Pw('Hungary')(t) if t<46 else Pw('Germany',1.8)(t),ref=1.3,angle=165,size=.10,seed=3.),
        flame_light(lambda t:lp('Greece') if t<45. else lp('Romania'),lambda t:tuple(uv2('Greece' if t<45 else 'Romania')),lambda t:Pw('Greece')(t) if t<45 else 1.2*ss(47.5,48.,t),ref=1.3,angle=165,size=.10,seed=6.),Light((-5,5.5,-5),(0,0,0),(.40,.56,1.),4.6,.8,80,.6,ref=7.)]
    s.dust+= [dust(320,(-5,.1,-4),(5,3,5),(.002,.007)),embers(160,(-4,.2,-3),(4,2.6,4),.45,6,(.003,.009),4.,lambda t:ss(41,47,t))]; return s
p3=lambda k,dx=0,dy=0,dz=0:tuple(uv2(k)+[dx,dy,dz])
cam_c=cam([(39.9,p3('Poland',-1.5,1.5,2.3),p3('Poland',.0,.35,0)),(41.3,p3('Poland',-.6,1.15,2.15),p3('Poland',.02,.42,0)),(42.2,p3('Greece',-1.0,1.25,2.25),p3('Greece',.0,.35,-.2)),(43.2,p3('Hungary',1.0,1.10,2.2),p3('Hungary',.0,.35,0)),(44.3,p3('France',1.5,1.3,3.1),p3('France',-.25,.28,.5))],shake=.003,hits=[(IG[k],.35) for k in list(IG)[:4]],fov=40,fstop=.32)
@shot
def s19(): s=_map(); s.cam=cam_c; return s
@shot
def s20(): s=_map(); s.cam=cam([(44.0,p3('France',1.1,.70,3.7),p3('France',-.45,.45,.6)),(46.4,p3('France',-1.5,1.0,3.6),p3('France',-.55,.38,.7))],shake=.003,hits=[(44.19,.4),(44.8,.5),(45.2,.35)],fov=40,fstop=.32,focus=2.95); return s
@shot
def s21(): s=_map(); s.cam=cam([(46.1,p3('Germany',1.6,.75,2.7),p3('Germany',-.2,.40,.3),dict(focus=2.5)),(47.5,p3('Germany',.6,1.0,3.0),p3('Germany',-.35,.35,.5),dict(focus=2.6)),(49.2,(-.3,5.4,6.2),(-.1,0,.25),dict(focus=7.2))],shake=.003,hits=[(46.72,.45),(47.33,.5),(47.69,.4)],fov=42,fstop=.32); return s
@shot
def s22():   # the Match Palace, through its columns, at blue hour
    s=new(48.6,51.4,dome=((.030,.042,.075),(.012,.012,.016)),envI=0.,fog=(.045,0,.2,.6),center=(0,1.6,0),radius=8,expo=1.25,**{**COLD,'sat':1.2}); s.fog_col=(.004,.008,.018); s.fog_lit=.14; s.fog_far=14
    s.add(photo_mesh('palace_portik',6.6,2.6,nx=340),photo('palace_portik',cut=False,gray=1.,gam=1.1,gain=.9,tint=(.80,.90,1.),rough=.85),M((0,2.5,-3.6))); s.add(grid(26,14,plane='xz'),wood('marble_01',5.,base=(.35,.36,.40),rough=.4),T(0,-.55,1))
    col=lathe([(.62,0),(.62,.14),(.52,.20),(.46,.30),(.44,.40),(.40,5.4),(.50,5.6),(.60,5.9)],40)
    for x,z in((-3.4,1.6),(-1.15,2.3),(1.75,2.0),(4.0,1.5)): s.add(col,Mat(tex=A('tex','marble_01_diff.jpg'),nrm=A('tex','marble_01_nor.jpg'),base=(.10,.10,.12),rough=.45,surface="float a_=atan(opos.z,opos.x); s.N=normalize(s.N+.30*sin(a_*20.)*vec3(-s.N.z,0,s.N.x));"),T(x,-.55,z))
    model(s,'street_lamp_01',M((-2.35,-.55,-.4),(0,0,0),1.05)); s.lights=[flame_light((-1.9,2.7,-.9),(0,1.5,-3.2),9,(1.,.62,.28),ref=2.6,angle=165,size=.2),flame_light((2.6,.9,-1.7),(1.2,2.6,-3.2),7,(1.,.60,.26),ref=2.4,angle=150,size=.3,seed=3.),Light((-5,7,3),(0,1.4,-3),(.46,.64,1.),13,.8,80,.6,ref=8.),rim((5,4,-1),(1,1.6,2),p=7,ref=5.)]
    s.dust=[ash(360,(-4,-.4,-3),(4,5.5,4.4),8,(.004,.012),.42,(.8,.88,1.))]; s.cam=cam([(48.6,(-2.4,.75,6.6),(-.7,2.1,-1)),(51.4,(1.0,1.05,5.2),(.15,2.35,-1.6))],shake=.002,fov=44,fstop=.32,focus=8.4); return s
CORD=[(.0,.05,-.45),(-.35,.03,-.75),(-.9,.03,-.55),(-1.3,.03,.1),(-1.0,.03,.75),(-.3,.03,1.05),(.5,.03,1.1),(1.15,.03,1.35),(1.8,.03,1.25),(2.35,.03,1.5),(2.9,.035,1.42),(3.25,.06,1.62)]
def spline(P,n=160):
    P=np.array(P,float); u=np.linspace(0,len(P)-1.001,n); i=u.astype(int); f=(u-i)[:,None]; g=lambda k:P[np.clip(k,0,len(P)-1)]; a,b,c,d=g(i-1),g(i),g(i+1),g(i+2); return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f**2+(-a+3*b-3*c+d)*f**3)
def _desk(t0,t1,**k):
    s=new(t0,t1,dome=((.018,.022,.036),(.012,.009,.006)),envI=.30,fog=(.028,0,.3,.6),center=(.4,.8,0),radius=6,**{**dict(expo=1.05),**WARM,**k}); s.fog_lit=.11; s.fog_far=13; table(s,'rosewood_veneer1',18,12,3.2,base=(.34,.40,.39)); s.add(grid(5.2,3.4,plane='xz'),Mat(**tex('fabric_leather_01'),tile=(2,1.3,0,0),base=(.10,.22,.15),rough=.7),T(.3,.008,.3)); return s
@shot
def s23():   # the telephone, and where its wire goes
    s=_desk(50.8,55.2); void(s,(.002,.002,.003),-7); s.add(grid(22,9),wood('dark_paneled_wood',4.,base=(.30,.26,.24)),M((0,3.2,-4.2))); phone(s,M((0,.01,0),(0,-24,0))); L=lamp(s,(-1.95,.01,-.9),24,lambda t:1.,9.)
    C=spline(CORD); s.add(tube(C,.034,10),Mat(base=(.03,.022,.02),rough=.7,surface="float w_=sin(uv.y*900.+uv.x*12.566); s.base*=.7+.6*w_*w_; s.N=normalize(s.N+w_*.25*vec3(0,1,0));")); e=C[-1]; q=rs_(4)
    for i in range(15): a=q.uniform(0,6.28); r=q.uniform(.02,.10); s.add(tube([e,e+[.07,.01+.5*r*math.sin(a),r*math.cos(a)*.5],e+[.15+q.uniform(0,.08),.0+r*math.sin(a),r*math.cos(a)*1.2]],.0045,5),Mat(base=(.95,.45,.20),metal=1.,rough=.3))
    model(s,'vintage_pocket_watch',M((1.5,.075,-.35),(-90,-30,0),8.)); s.add(sheet(1.25,1.7,.02,4),doc('letter.jpg'),M((1.95,.02,.15),(0,-18,0))) if False else None; bundles(s,[(-1.2,.12,1.75),(-1.15,.32,1.72)],[.3,.42],1,1.2)
    sp=lambda t:ss(52.9,53.6,t); s.lights=[L,Light((2.6,3.2,2.6),(1.8,0,1.),(1.,.74,.45),lambda t:3.+6*sp(t),.2,58,.7,ref=3.5),rim((3.6,3.2,-3.6),(0,.8,0),p=9,ref=4.6)]; s.dust=[dust(320,(-3,.1,-2),(4,3,4))]
    s.cam=cam([(50.8,(-1.3,1.5,4.6),(-.45,.72,0),dict(focus=4.6)),(52.1,(-.55,1.25,3.6),(.0,.80,0),dict(focus=3.55)),(52.9,(.35,.95,3.4),(.4,.25,.8),dict(focus=2.7)),(53.7,(2.95,.62,3.15),(3.0,.10,1.55),dict(focus=1.65)),(55.2,(3.25,.42,2.75),(3.15,.09,1.6),dict(focus=1.2))],shake=.003,hits=[(53.67,.35)],fov=38,fstop=.34); return s
@shot
def s24():   # it rings anyway; a dictator's shadow answers
    s=_desk(54.7,57.8,expo=1.15); s.add(grid(26,12),Mat(**tex('worn_plaster_wall'),tile=(5,2.4,0,0),base=(.55,.20,.15),rough=.95),M((0,3.6,-4.4))); r=lambda t:.9*(ss(54.95,55.0,t)-ss(55.40,55.45,t))+.9*(ss(55.75,55.8,t)-ss(56.12,56.16,t)); up=lambda t:ss(56.12,56.42,t)
    phone(s,M((.95,.01,.75),(0,-16,0)),r,lambda t:up(t)*.55); on=lambda t:ss(56.05,56.35,t)
    portrait(s,'mussolini',7.4,lambda t:M((-1.15,2.55+.5*on(t),-3.3)),.10,gain=.85,tint=(1.,.62,.48))
    s.lights=[Light((-3.8,.35,1.6),(-.9,3.0,-3.6),(1.,.20,.09),lambda t:17*on(t)+1.2,.12,86,.5,ref=4.2),Light((-2.4,3.6,3.),(.9,.8,.7),(1.,.72,.42),5.5,.25,50,.7,ref=4.),rim((4.4,3.2,-2.6),(.9,.9,.7),p=9,ref=4.4)]; smoke(s,(2.2,.2,-1.4),2.0,4.6,.30,4.,.6); smoke(s,(-3.4,.2,-2.),2.0,5.,.25,9.,.5); s.dust=[dust(300,(-4,.1,-3),(4,4,4))]
    s.cam=cam([(54.7,(2.3,1.05,4.3),(.75,1.0,.4),dict(focus=3.8)),(56.1,(1.5,1.0,4.4),(.35,1.35,0),dict(focus=3.8)),(57.8,(.95,.95,4.9),(-.05,1.95,-1),dict(focus=5.6))],shake=.003,hits=[(55.36,.2),(56.21,.7)],fov=44,fstop=.32); return s
