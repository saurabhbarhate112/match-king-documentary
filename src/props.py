"""Second-level props: matchboxes, flame fields, parliaments, figurines, banknotes, sparks, film strips."""
from sets import *
rs_=lambda s:np.random.RandomState(s)
# ---------------------------------------------------------------- particles
def sparks(n,t0,t1,src,vel=(0,1,0),spread=1.,life=(.2,.7),g=3.,r=(.002,.006),col=(1.,.55,.2),power=14.,seed=0,drag=1.2,floor=None):
    """self-lit ballistic particles born uniformly in [t0,t1] at src(t)"""
    q=rs_(seed); tb=np.sort(q.uniform(t0,t1,n)); L=q.uniform(*life,n); V=np.array(vel)+q.normal(0,1,(n,3))*spread; rr=q.uniform(*r,n); P0=np.array([ev(src,x) for x in tb],float); I=q.uniform(.4,1.4,n)
    def pos(t):
        a=np.clip(t-tb,0,L)[:,None]; k=(1-np.exp(-drag*a))/drag; p=P0+V*k-np.array([0,g,0])*a*a*.5
        if floor is not None: p[:,1]=np.maximum(p[:,1],floor)
        on=(t>tb)&(t<tb+L); return np.c_[p,np.where(on,rr*(1-.6*(t-tb)/L),1e-5)]
    def c(t): x=np.clip((t-tb)/L,0,1); on=(t>tb)&(t<tb+L); return np.c_[np.array(col)*np.c_[np.ones(n),1-.45*x,1-.7*x]*(power*I*(1-x)**1.3*on)[:,None],np.ones(n)]
    return dict(pos=pos,col=c)
def embers(n,lo,hi,rise=.5,seed=0,r=(.003,.009),power=5.,on=lambda t:1.,col=(1.,.42,.12)):
    d=dust(n,lo,hi,r,col,(.10,.05,.08),seed,True,rise); c=d['col']; return dict(pos=d['pos'],col=lambda t:np.c_[c(t)[:,:3]*power*on(t),np.ones(n)])
def ash(n,lo,hi,seed=0,r=(.004,.012),fall=.35,col=(.8,.78,.75)): return dust(n,lo,hi,r,col,(.12,.04,.08),seed,False,-fall)
# ---------------------------------------------------------------- matches en masse
@functools.lru_cache(None)
def lowstick(L=1.): return box(.05,L,.05,.002)
@functools.lru_cache(None)
def lowhead(): return lathe([(0,-.07),(.036,-.05),(.047,.01),(.032,.06),(0,.08)],8)
def match_field(sc,P,H,lit,seed=0,size=.55,fl=1.,tilt=4.,flames=True,char=None):
    """P (n,3) foot positions, H stick length, lit(t)->(n,) 0..1 flame amount; char(t)->(n,) burnt fraction"""
    q=rs_(seed); n=len(P); ry=q.uniform(0,6.28,n); rx,rz=np.radians(q.normal(0,tilt,n)),np.radians(q.normal(0,tilt,n)); m=inst(P+[0,H/2,0],ry,H,rx,rz); hd=m@T(0,.53,0); sd=q.rand(n)
    ch=char or (lambda t:np.clip(ev(lit,t),0,1)*.10)
    D=lambda t:np.c_[ch(t),np.clip(ev(lit,t),0,1),np.clip(ev(lit,t),0,1)*1.2,sd]
    sc.add(lowstick(),stickM(),m,data=D); sc.add(lowhead(),headM(),hd,data=D)
    if flames:
        tip=hd[:,:3,3]; sz=size*H*q.uniform(.8,1.25,n)
        def xf(t): e=sc.cam(t)['eye']; a=np.arctan2(e[0]-tip[:,0],e[2]-tip[:,2]); l=np.clip(ev(lit,t),0,1.6); s=sz*(1e-4+l**.6); return inst(tip-[0,.01,0],a,np.c_[s*.6,s,np.ones(n)])
        sc.add(flameQ(),Mat(surface=FLAME,blend=2,shadow=False),xf,data=lambda t:np.c_[sd,ev(lit,t)*fl,np.zeros((n,2))])
    return hd
# ---------------------------------------------------------------- matchbox
KRAFT=dict(base=(.62,.50,.34),rough=.85); STRIKER="float n_=vn(uv*vec2(260.,90.)); vec2 h_=fract(uv*vec2(90.,26.))-.5; float dt=smoothstep(.42,.30,length(h_)); s.base=mix(vec3(.070,.030,.026),vec3(.16,.055,.040),dt)*(.7+.6*n_); s.rough=.9; s.N=normalize(s.N+(vn(uv*200.)-.5)*.5*vec3(1,1,0));"
def matchbox(sc,xf,open_=0.,label='label.jpg',nm=22,sz=(3.,2.02,.62),inside=True):
    """drawer slides along +x by open_(t) (fraction)"""
    w,d,h=sz; X=lambda t:ev(xf,t); sc.add(Mesh.join([box(w,.035,d,.008).xf(T(0,h/2,0)),box(w,.035,d,.008).xf(T(0,-h/2,0))]),Mat(**KRAFT),X)
    sc.add(Mesh.join([box(w,h,.035,.008).xf(T(0,0,d/2-.017)),box(w,h,.035,.008).xf(T(0,0,-d/2+.017))]),Mat(surface=STRIKER),X)
    sc.add(grid(w*.985,d*.98,24,16,'xz'),doc(label,rough=.42,bump=.45,trans=0.),lambda t:X(t)@T(0,h/2+.0185,0))
    if not inside: return
    Y=lambda t:X(t)@T(ev(open_,t)*w,0,0); a,b=w*.97,d*.93; blue=Mat(base=(.10,.13,.25),rough=.85)
    sc.add(Mesh.join([box(a,.03,b,.006).xf(T(0,-h/2+.04,0)),box(a,h*.82,.03,.006).xf(T(0,-.03,b/2)),box(a,h*.82,.03,.006).xf(T(0,-.03,-b/2)),box(.03,h*.82,b,.006).xf(T(a/2,-.03,0)),box(.03,h*.82,b,.006).xf(T(-a/2,-.03,0))]),blue,Y)
    q=rs_(4); L=a*.94; n=nm; z=np.linspace(-b/2+.08,b/2-.08,n)+q.normal(0,.008,n); y=q.uniform(-.02,.12,n); m=np.stack([T(q.normal(0,.02),y[i],z[i])@R('y',q.normal(0,1.2))@R('z',-90)@S(1.45,L,1.45) for i in range(n)]); H=m@T(0,.5,0)@S(1,1/L*1.45,1)
    sc.add(box(.05,1.,.05,.003),stickM(),lambda t:Y(t)@m); sc.add(match_head(),headM(),lambda t:Y(t)@H)
LAB=lambda c,r,X='idat.x':f"vec2 a_=vec2(mod({X},{c}.),floor({X}/{c}.)); s.base=srgb(texture(tBase,(clamp(uv,.012,.988)+a_)/vec2({c}.,{r}.),lodb).rgb)*uBase.rgb; "
def box_block(sc,xf,data,w,h,d,atlas='atlas_p.jpg',c=4,r=2,back=None,**k):
    """instanced standing matchboxes: label front (+z), optional second label on the back"""
    sc.add(box(w,h,d,.012),Mat(**KRAFT),xf); sc.add(Mesh.join([box(.004,h*.9,d*.9,.001).xf(T(w/2+.003,0,0)),box(.004,h*.9,d*.9,.001).xf(T(-w/2-.003,0,0))]),Mat(surface=STRIKER),xf)
    f=lambda D:(lambda t:ev(xf,t)@D); sc.add(grid(w*.98,h*.98),Mat(tex=A('photos',atlas),nrm=A('papers','fibre_nor.jpg'),rough=.55,bump=.5,surface=LAB(c,r),**k),f(T(0,0,d/2+.004)),data=data)
    if back: sc.add(grid(w*.98,h*.98),doc(back,rough=.45,bump=.5,trans=0.,**k),f(R('y',180)@T(0,0,d/2+.004)))
# ---------------------------------------------------------------- architecture / people
@functools.lru_cache(None)
def _column(): return lathe([(0,0),(.13,0),(.13,.05),(.11,.08),(.10,.10),(.085,1.36),(.10,1.40),(.13,1.45),(.13,1.5),(0,1.5)],14)
@functools.lru_cache(None)
def _parl(dome=True,nc=8):
    from shapely.geometry import Polygon
    w=nc*.42+.3; B=[box(w+.9-i*.2,.09,2.5-i*.2,.01).xf(T(0,.045+i*.09,0)) for i in range(4)]+[box(w,1.5,1.5,.01).xf(T(0,1.11,-.25)),box(w+.25,.22,2.1,.015).xf(T(0,1.97,0)),box(w+.40,.07,2.25,.015).xf(T(0,2.11,0))]
    tri=extrude(Polygon([(-w/2-.15,0),(w/2+.15,0),(0,.75)]),.12,.01).xf(T(0,2.14,1.0)); roof=extrude(Polygon([(-w/2-.12,0),(w/2+.12,0),(0,.70)]),2.0,.01).xf(T(0,2.14,0)); wings=[box(1.9,1.35,1.5,.01).xf(T(s*(w/2+.95),1.04,-.3)) for s in(-1,1)]+[box(2.0,.12,1.65,.01).xf(T(s*(w/2+.95),1.77,-.3)) for s in(-1,1)]
    M_=B+[tri,roof]+wings+[_column().xf(T((i-(nc-1)/2)*.42,.36,.82)) for i in range(nc)]
    if dome: M_+=[lathe([(.72,2.6),(.72,3.15),(.80,3.18),(.80,3.25),(.70,3.28),(.68,3.45),(.60,3.75),(.44,4.0),(.22,4.17),(.12,4.2),(.12,4.45),(.15,4.47),(.02,4.62),(.015,5.4),(0,5.4)],36)]
    return Mesh.join(M_)
WIN="float g_=step(.5,vn(floor(uv*vec2(24.,1.))*3.7+idat.x*9.)); s.emit=vec3(1.,.55,.20)*P0.x*(.5+g_)*(.85+.15*sin(time*9.+uv.x*40.));"
FLAG="float a_=uv.x; float w_=sin(a_*7.-time*7.+d.x*5.)*.10*a_+sin(a_*13.-time*11.)*.03*a_; p.z+=w_; p.y-=a_*a_*.12; n=normalize(vec3(-cos(a_*7.-time*7.+d.x*5.)*.5,0.,1.));"
def parliament(sc,xf,base=(.42,.40,.37),win=lambda t:1.,dome=True,nc=8,flag=(.5,.06,.05),seed=0.,stone=True):
    sc.add(_parl(dome,nc),Mat(base=base,rough=.85,surface="s.base*=.7+.5*vn(opos.xy*9.+opos.z*5.)*vn(opos.xz*3.+4.)*1.6;"),xf); w=nc*.42+.3
    W=[grid(.16,.62).xf(T((i-(nc-2)/2)*.42,1.05,.51)) for i in range(nc-1)]+[grid(.22,.45).xf(T(s*(w/2+.35+j*.42),y,.462)) for s in(-1,1) for j in range(4) for y in(.72,1.32)]
    sc.add(Mesh.join(W),Mat(base=(.02,.02,.03),surface=WIN,p0=lambda t:(win(t)*2.2,0,0,0)),xf,data=np.array([(seed,0,0,0)]))
    if flag is not None: sc.add(grid(1.0,.6,20,4).xf(T(.5,0,0)),Mat(base=flag,rough=.8,trans=.6,deform=FLAG),lambda t:ev(xf,t)@T(.02,5.05 if dome else 3.3,0),data=np.array([(seed,0,0,0)]))
@functools.lru_cache(None)
def figurine(hat='bowler'):
    """chess-piece man in a long coat"""
    b=[(0,0),(.21,0),(.215,.03),(.17,.06),(.175,.10),(.150,.35),(.120,.62),(.135,.80),(.165,.93),(.150,1.01),(.075,1.06),(.055,1.09),(.058,1.12),(.092,1.17),(.105,1.24),(.098,1.32)]
    h=dict(bowler=[(.17,1.325),(.175,1.34),(.108,1.35),(.110,1.43),(.085,1.49),(.03,1.515),(0,1.515)],top=[(.165,1.325),(.17,1.34),(.105,1.35),(.100,1.45),(.112,1.60),(.108,1.61),(0,1.61)],none=[(.07,1.38),(.03,1.405),(0,1.41)])[hat]
    return lathe(b+h,28)
def crowd(sc,P,rot=0.,scale=1.,mat=None,hat='bowler',**k): P=np.asarray(P,float); sc.add(figurine(hat),mat or black(rough=.35),inst(P,np.radians(rot) if np.ndim(rot)==0 else np.radians(rot),scale),**k)
# ---------------------------------------------------------------- money
@functools.lru_cache(None)
def notemesh(k=0,w=1.9,nx=14,ny=5): m=grid(w,w*.44,nx,ny,'xz'); m.uv=m.uv.copy(); m.uv[:,1]=(m.uv[:,1]*.985+.0075+k)/3; return m
CURL="float u_=uv.x*6.2831; float c_=d.x; p.y+=sin(uv.x*3.14159*1.3+d.y*6.+time*d.z)*c_*.16+sin(uv.x*7.+p.z*3.+d.y*9.+time*d.z*1.7)*c_*.05; n=normalize(vec3(-cos(uv.x*3.14159*1.3+d.y*6.+time*d.z)*c_*.42,1.,0.));"
noteM=lambda **k:Mat(tex=A('papers','notes.jpg'),nrm=A('papers','fibre_nor.jpg'),bump=.4,rough=.7,trans=.45,deform=CURL,**k)
def notes(sc,n,posf,seed=0,mat=None,w=1.9,**k):
    """posf(t,ids)->(m,4,4); split across three denominations; idat = curl, seed, flutter"""
    q=rs_(seed+5); D=np.c_[q.uniform(.5,1.3,n),q.rand(n),q.uniform(2,6,n),q.rand(n)]
    for j in range(3): ids=np.arange(j,n,3); sc.add(notemesh(j,w),mat or noteM(),(lambda t,ids=ids:posf(t,ids)),data=D[ids],**k)
@functools.lru_cache(None)
def _bundle(w=1.9): return box(w,.20,w*.44,.006)
EDGE="if(abs(s.N.y)<.6){ float l_=vn(vec2(opos.y*420.,(opos.x+opos.z)*3.)); s.base=vec3(.60,.62,.50)*(.45+.75*l_); s.rough=.9; if(abs(opos.x)<.16) s.base=vec3(.72,.60,.36); }"
def bundles(sc,P,rot=0.,k=0,w=1.9,data=None):
    X=P if callable(P) else inst(np.asarray(P,float),rot); sc.add(_bundle(w),Mat(base=(.6,.62,.5),surface=EDGE,rough=.9),X); sc.add(notemesh(k,w*.995,1,1),Mat(tex=A('papers','notes.jpg'),rough=.75,surface="if(abs(uv.x-.5)<.085){s.base=vec3(.66,.54,.32)*(.9+.2*vn(uv*300.));}"),lambda t:ev(X,t)@T(0,.1015,0))
coinM=lambda **k:gold(**{**dict(surface=COIN,p1=(.3,0,0,0),base=(1.,.66,.26)),**k})
def coin_stack(P,n,seed=0,h=.05,j=.012): q=rs_(seed); return np.concatenate([np.c_[p[0]+q.normal(0,j,m),p[1]+(np.arange(m)+.5)*h,p[2]+q.normal(0,j,m)] for p,m in zip(P,n)])
# ---------------------------------------------------------------- film
def filmtex(name,t0,n,rate=1.): return lambda t:A('film',name,'%03d.jpg'%(1+int(min(n-1,max(0,(t-t0)*30*rate)))))
GATE="s.base=vec3(dot(s.base,vec3(.3,.6,.1))); vec2 e_=smoothstep(vec2(0.),vec2(.03,.04),uv)*smoothstep(vec2(1.),vec2(.97,.96),uv); float sc_=step(.9965,vn(vec2(uv.x*240.,floor(time*24.)*7.3)))*.35+step(.994,vn(uv*vec2(90.,70.)+floor(time*24.)*13.7))*.5; s.emit=(s.base*P0.x*(.9+.2*h11(floor(time*24.)))+sc_*P0.x*.4)*e_.x*e_.y*uBase.rgb; s.base=vec3(0.02);"
def screen(sc,name,t0,n,w,h,xf,gain=2.,rate=1.,tint=(1,.95,.86),**k): return sc.add(grid(w,h),Mat(tex=filmtex(name,t0,n,rate),base=tint,surface=GATE,p0=(lambda t:(ev(gain,t),0,0,0)),rough=.5,**k),xf)
def letters(sc,txt,font,size,depth,mat,xf,at,drop=1.2,dur=.28,bev=.012,track=0.,spin=0.,kind='drop',data=None):
    """per-letter entrance; at = [impact time] per glyph (or start,step)"""
    L=letters3d(txt,font,size,depth,bev,track); at=[at[0]+i*at[1] for i in range(len(L))] if len(at)==2 and len(L)!=2 else at
    for i,(m,x) in enumerate(L):
        lo=float(m.pos[:,1].min()); m=m.xf(T(0,-lo,0)) if lo<-.05*size else m   # commas stand on the surface instead of sinking into it
        def f(t,x=x,a=at[i]):
            k=cl((t-(a-dur))/dur); y=drop*(1-k*k)+(.05*drop*math.sin(min(1,(t-a)/.16)*math.pi)*(t>a) if kind=='drop' else 0); return ev(xf,t)@T(x,y,0)@R('x',spin*(1-k))
        sc.add(m,mat,f,vis=lambda t,a=at[i]:t>a-dur,data=(lambda t,i=i:data(t,i)) if data else None)
    return at
def print_(sc,name,w,xf,crop=None,border=.06,cut=False,gray=0.,curl=.02,seed=0,gain=1.,tint=(1,1,1)):
    """photographic print with a white deckle border"""
    W,H=imsize(A('photos',name+'.jpg')); h=w*H/W; b=w*border; sc.add(sheet(w+2*b,h+2*b,curl,seed),Mat(base=(.80,.77,.70),rough=.6,nrm=A('papers','fibre_nor.jpg'),bump=.3),xf); sc.add(sheet(w,h,curl,seed),Mat(tex=A('photos',name+'.jpg'),rough=.38,surface=PHOTO,p0=(gray,1.,gain,0),base=tint),lambda t:ev(xf,t)@T(0,.006,0)); return h
def table(sc,name='dark_wood',w=16,d=12,tile=2.4,**k): sc.add(grid(w,d,plane='xz'),wood(name,tile,**k),T(0,0,0))
def rim(pos,at,col=(.40,.58,1.),p=8,size=.5,angle=70,ref=5.,**k): return Light(pos,at,col,p,size,angle,.6,ref=ref,**k)
