"""Shared props, materials, shaders and camera moves."""
import json
from kit import *
import timeline as TL
W_=TL.w
# ---------------------------------------------------------------- easing / camera
def cl(x): return min(1.,max(0.,x))
def ss(a,b,x): x=cl((x-a)/(b-a)); return x*x*(3-2*x)
def s5(a,b,x): x=cl((x-a)/(b-a)); return x*x*x*(x*(6*x-15)+10)
def eout(a,b,x,p=3): return 1-(1-cl((x-a)/(b-a)))**p
def ein(a,b,x,p=3): return cl((x-a)/(b-a))**p
def back(a,b,x,s=1.6): x=cl((x-a)/(b-a))-1; return 1+x*x*((s+1)*x+s)
def spring(x,f=3.,d=6.): return 0. if x<=0 else 1-math.exp(-d*x)*math.cos(2*math.pi*f*x)
def lerp(a,b,x): return np.asarray(a,float)*(1-x)+np.asarray(b,float)*x
def nz(t,s,f=1.): return sum(math.sin(t*f*a+s*b)*c for a,b,c in((1.7,1.3,.5),(2.9,2.1,.3),(5.3,3.7,.2)))
def cam(keys,shake=.0,hits=(),ease=s5,**k):
    """keys: [(t,eye,at,{fov,focus,roll,fstop})]; hits: [(time,amp)]"""
    def f(t):
        i=0
        while i<len(keys)-2 and t>keys[i+1][0]: i+=1
        a,b=keys[i],keys[min(i+1,len(keys)-1)]; x=ease(a[0],b[0],t) if b[0]>a[0] else 0.
        if ease is not None and len(keys)>2 and k.get('spline',True):   # catmull-rom through >2 keys
            x=cl((t-a[0])/(b[0]-a[0]+1e-9)); p0=keys[max(0,i-1)]; p3=keys[min(len(keys)-1,i+2)]
            def h(j):
                P0,P1,P2,P3=[np.asarray(q[j],float) for q in(p0,a,b,p3)]; d=b[0]-a[0]
                m1=(P2-P0)/max(1e-6,b[0]-p0[0])*d if p0 is not a else np.zeros(3); m2=(P3-P1)/max(1e-6,p3[0]-a[0])*d if p3 is not b else np.zeros(3)
                return (2*x**3-3*x*x+1)*P1+(x**3-2*x*x+x)*m1+(-2*x**3+3*x*x)*P2+(x**3-x*x)*m2
            e,at=h(1),h(2); x=x*x*(3-2*x)
        else: e,at=lerp(a[1],b[1],x),lerp(a[2],b[2],x)
        pa,pb={**k,**(a[3] if len(a)>3 else {})},{**k,**(b[3] if len(b)>3 else {})}; o={}
        for q in('fov','focus','roll','fstop'):
            if q in pa or q in pb: u,v=pa.get(q,pb.get(q)),pb.get(q,pa.get(q)); o[q]=None if u is None or v is None else u*(1-x)+v*x
        h_=sum(A*math.exp(-(t-T0)*7)*math.sin((t-T0)*48+T0*9) for T0,A in hits if t>=T0); h2=sum(A*math.exp(-(t-T0)*7)*math.cos((t-T0)*41+T0*5) for T0,A in hits if t>=T0)
        d=np.linalg.norm(at-e); n=np.array([nz(t,1.),nz(t,5.),nz(t,9.)*.4])*shake*d; at=at+n+np.array([h2*.6,h_,0])*d*.05; e=e+n*.35+np.array([h2*.3,h_*.5,0])*d*.05
        return dict(eye=e,at=at,**o)
    return f
# ---------------------------------------------------------------- shaders
FLAME="""
 vec2 q=vec2(uv.x*2.-1.,1.-uv.y); float sd=idat.x*17.3; float tt=time; float I=idat.y; float y=q.y;
 float sw=(vn(vec2(y*2.0-tt*2.7,sd))-.5)*.55*y*y+(vn(vec2(y*5.-tt*5.5,sd+9.))-.5)*.20*y*y; float x=q.x+sw+idat.z*y*y;
 float tip=.90+.14*(vn(vec2(tt*5.,sd+3.))-.5); float yy=clamp(y/tip,0.,1.); float w=.56*pow(yy+.004,.50)*pow(1.-yy,.72)+.012;
 float d=abs(x)/w; float body=(1.-smoothstep(.30,1.02,d))*step(y,tip); float core=1.-smoothstep(.0,.80,d); float hot=smoothstep(.03,.34,yy);
 vec3 c=mix(vec3(1.,.27,.035),vec3(1.,.66,.25),pow(core,.8))*body*(.10+1.25*hot)*mix(1.,.5,smoothstep(.62,1.,yy));
 c*=1.-.55*smoothstep(.16,.02,abs(yy-.15))*smoothstep(.5,0.,d);
 vec3 bl=vec3(.05,.16,1.)*exp(-yy*15.)*smoothstep(1.3,.7,d)*1.2; s.emit=(c*8.5+bl)*I; s.alpha=1.;"""
FLARE="""
 vec2 q=uv*2.-1.; q.y=-q.y; float a=idat.y; float r=length(q*vec2(1.,.82)-vec2(0.,.10*a)); float n=fbm(q*2.6*(1.4-a*.5)+vec2(sd(idat.x),-time*3.5)); float n2=fbm(q*7.+vec2(9.,-time*7.));
 float e=smoothstep(1.,.0,r/(a*(.62+.55*n)+.001)); float c=pow(e,1.6)*(.55+.9*n2); s.emit=mix(vec3(1.,.30,.05),vec3(1.,.83,.52),clamp(pow(e,1.3)*1.3,0.,1.))*c*idat.z*14.; s.alpha=1.;""".replace("sd(idat.x)","idat.x*7.")
SMOKE="""
 vec2 q=vec2(uv.x*2.-1.,1.-uv.y); float tt=time*idat.w+idat.x*9.; float y=q.y; float wd=.05+y*y*.55; 
 float cx=(vn(vec2(y*2.4-tt*1.1,3.+idat.x))-.5)*1.1*y+(vn(vec2(y*6.-tt*2.0,8.))-.5)*.30*y; float x=(q.x-cx)/wd;
 float wsp=0.; for(int i=0;i<3;i++){float f=float(i); float o=(vn(vec2(y*(3.5+f)-tt*1.6,f*7.+idat.x))-.5)*2.4; wsp+=exp(-pow((x-o)*(2.4+f*.8),2.))*(.55+.45*vn(vec2(y*9.-tt*3.,f*3.)));}
 float a=wsp*smoothstep(0.,.04,y)*smoothstep(1.,.45,y)*idat.y*.5; s.alpha=clamp(a,0.,.9); s.base=uBase.rgb; s.rough=1.; s.trans=1.; s.emit=uEmit*s.alpha;"""
FOGCARD="""
 vec2 q=uv*vec2(idat.z,1.)*2.; float n=fbm(q*1.6+vec2(time*idat.w,idat.x*5.+time*idat.w*.3)); float n2=fbm(q*3.7-vec2(time*idat.w*1.6,idat.x)); float m=smoothstep(.25,.80,n*.72+n2*.36);
 vec2 e=smoothstep(vec2(0.),vec2(.28),uv)*smoothstep(vec2(1.),vec2(.72),uv); s.alpha=m*e.x*e.y*idat.y; s.base=uBase.rgb; s.trans=1.; s.rough=1.;"""
SKY="""
 vec2 q=vec2((uv.x-.5)*2.4,1.-uv.y); float n=fbm(q*vec2(1.6,3.4)+vec2(time*.03,0.)+seed); n=fbm(q*vec2(2.2,4.8)+n*1.5+vec2(time*.05,3.)); float h=exp(-max(q.y-P0.w,0.)*P1.w);
 s.emit=P0.rgb*h*(.55+.9*n)+P1.rgb*(.25+1.1*smoothstep(.35,.8,n)); s.base=vec3(0.); s.rough=1.; s.spec=0.;"""
BURN="""
 { float n=fbm(uv*uTile.xy*vec2(5.,5.)*idat.w+3.1)*.62+vn(uv*34.*idat.w)*.12+(P0.w>.5?length(uv-P0.xy)*.62:(1.-uv.y)*.55+.1); float e=idat.x*1.32-.12-n*.9;
   float ch=smoothstep(-.14,-.015,e); s.base*=mix(vec3(1.),vec3(.05,.035,.03),ch); float em=smoothstep(-.055,-.004,e)*step(e,0.); float fl=.5+vn(uv*60.*idat.w+time*6.); s.emit+=vec3(1.,.24,.03)*em*fl*7.+vec3(1.,.75,.4)*pow(em,5.)*fl*8.; s.alpha*=step(e,0.); s.metal*=1.-ch; }"""
PHOTO="s.spec=.55; float g_=dot(s.base,vec3(.3,.6,.1)); s.base=mix(s.base,g_*uBase.rgb,P0.x); s.base=pow(s.base,vec3(max(P0.y,.01)))*P0.z;"
# ---------------------------------------------------------------- materials
tex=lambda n:dict(tex=A('tex',n+'_diff.jpg'),nrm=A('tex',n+'_nor.jpg'),arm=A('tex',n+'_arm.jpg'))
def wood(name='dark_wood',tile=2.,**k):
    d=dict(rough=.75,tile=(tile,tile,0,0),base=(.75,.68,.62)); d.update(k)
    if name.startswith('rosewood'): d['surface']='s.base=mix(vec3(dot(s.base,vec3(.45,.4,.15))),s.base,.52);'+d.get('surface','')   # brown it down: the scan is very red
    return Mat(**tex(name),**d)
def doc(name,**k): d=dict(tex=A('papers',name),nrm=A('papers','fibre_nor.jpg'),rough=.82,trans=.25,bump=.7); d.update(k); return Mat(**d)
brass=lambda **k:Mat(**{**dict(base=(.86,.60,.25),metal=1.,rough=.28),**k}); black=lambda **k:Mat(**{**dict(base=(.012,.012,.014),rough=.22),**k}); steel=lambda **k:Mat(**{**dict(base=(.52,.53,.55),metal=1.,rough=.36),**k}); gold=lambda **k:Mat(**{**dict(base=(1.,.68,.28),metal=1.,rough=.24),**k})
def photo(name,cut=True,gray=.0,gam=1.,gain=1.,tint=(1,1,1),extra='',**k): return Mat(tex=A('photos',('cut_' if cut else '')+name+('.png' if cut else '.jpg')),use_alpha=cut,surface=PHOTO+extra,p0=(gray,gam,gain,0),base=tint,**{**dict(rough=.62,trans=.0),**k})
@functools.lru_cache(None)
def depthmap(n):
    import cv2; d=cv2.imdecode(np.fromfile(A('photos','depth_'+n+'.png'),np.uint8),cv2.IMREAD_UNCHANGED).astype('f4')/65535; return cv2.GaussianBlur(d,(0,0),1.6)
def imsize(p): from PIL import Image; return Image.open(p).size
@functools.lru_cache(None)
def photo_mesh(name,h,amt,crop=None,nx=300): 
    W,H=imsize(A('photos',name+'.jpg')); d=depthmap(name)
    if crop is None: return relief(d,h*W/H,h,amt,nx)
    u0,v0,u1,v1=crop; y,x=d.shape; m=relief(d[int(v0*y):int(v1*y),int(u0*x):int(u1*x)],h*W/H*(u1-u0)/(v1-v0),h,amt,nx); m.uv=m.uv*np.array([u1-u0,v1-v0],'f4')+np.array([u0,v0],'f4'); return m
hdr_=lambda n:_hdr(n)
@functools.lru_cache(None)
def _hdr(n):
    import cv2; return np.ascontiguousarray(np.minimum(cv2.imdecode(np.fromfile(A('tex',n+'.hdr'),np.uint8),cv2.IMREAD_UNCHANGED)[...,::-1],16).astype('f4'))
# ---------------------------------------------------------------- props
@functools.lru_cache(None)
def gltf(name):
    """[(Mesh, material kwargs)] of a Poly Haven model, y-up, metres"""
    from pygltflib import GLTF2; g=GLTF2().load(A('models',name,name+'.gltf')); blob=[open(A('models',name,b.uri),'rb').read() for b in g.buffers]; CT={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}; NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4)
    def acc(i): a=g.accessors[i]; v=g.bufferViews[a.bufferView]; n=NC[a.type]; dt=np.dtype(CT[a.componentType]); st=v.byteStride or dt.itemsize*n; o=(v.byteOffset or 0)+(a.byteOffset or 0); b=blob[v.buffer]; return np.stack([np.frombuffer(b,dt,a.count,o+k*dt.itemsize) if st==dt.itemsize else np.ndarray((a.count,),dt,b,o+k*dt.itemsize,(st,)) for k in range(n)],1)
    out={}
    def walk(i,m):
        n=g.nodes[i]
        if n.matrix: L=np.array(n.matrix).reshape(4,4).T
        else:
            L=np.eye(4); 
            if n.rotation: x,y,z,w=n.rotation; L[:3,:3]=[[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
            if n.scale: L[:3,:3]=L[:3,:3]*np.array(n.scale)
            if n.translation: L[:3,3]=n.translation
        m=m@L
        if n.mesh is not None:
            for p in g.meshes[n.mesh].primitives: out.setdefault(p.material,[]).append(Mesh(acc(p.attributes.POSITION),acc(p.attributes.NORMAL),acc(p.attributes.TEXCOORD_0),acc(p.indices)).xf(m))
        for c in n.children or []: walk(c,m)
    for r in g.scenes[g.scene or 0].nodes: walk(r,np.eye(4))
    res=[]
    for mi,ms in out.items():
        M_=g.materials[mi]; b=M_.pbrMetallicRoughness; im=lambda t:A('models',name,g.images[g.textures[t.index].source].uri.replace('%20',' ')) if t else None
        kw=dict(tex=im(b.baseColorTexture),nrm=im(M_.normalTexture),arm=im(b.metallicRoughnessTexture),rough=1. if b.metallicRoughnessTexture else (b.roughnessFactor or .5),metal=1. if b.metallicRoughnessTexture else (b.metallicFactor or 0),base=tuple((b.baseColorFactor or [1,1,1,1])[:3]),use_alpha=M_.alphaMode in('BLEND','MASK')); res.append((Mesh.join(ms),kw,M_.name or ''))
    return res
def model(sc,name,xf,vis=None,skip=(),**k):
    for m,kw,nm in gltf(name):
        if any(q in nm.lower() for q in skip): continue
        sc.add(m,Mat(**{**kw,**k}),xf,vis=vis)
match_stick=functools.lru_cache(None)(lambda L=1.:box(.05,L,.05,.004)); match_head=functools.lru_cache(None)(lambda:lathe([(0,-.075),(.030,-.066),(.043,-.03),(.047,.01),(.040,.05),(.022,.076),(0,.084)],20))
STICK="float ch=smoothstep(.0,.10,opos.y-(.5-idat.x*1.02)+(vn(uv*vec2(3.,40.))-.5)*.05); s.base=mix(s.base*vec3(1.25,1.,.74),vec3(.018,.015,.014),ch); s.rough=mix(.75,.95,ch); float gl=smoothstep(.09,.0,abs(opos.y-(.5-idat.x*1.02)-.02))*idat.y; s.emit+=vec3(1.,.20,.03)*gl*(.4+vn(opos.xy*90.+time*4.))*3.; s.emit+=vec3(1.,.42,.12)*idat.z*exp(-(.52-opos.y)*3.2)*s.base*2.6;"
HEAD="float b=clamp(idat.x*30.,0.,1.); s.base=mix(vec3(.42,.035,.022)*(.75+.5*vn(opos.xz*60.+opos.y*50.)),vec3(.012),b); s.rough=.72; vec3 g=normalize(vec3(vn3(opos*70.)-.5,vn3(opos*70.+9.)-.5,vn3(opos*70.+5.)-.5)); s.N=normalize(s.N+g*.35); s.emit+=vec3(1.,.25,.04)*idat.y*(.3+vn3(opos*40.+time*3.))*2.+vec3(1.,.4,.1)*idat.z*.12;"
stickM=lambda:Mat(tex=A('tex','fine_grained_wood_diff.jpg'),nrm=A('tex','fine_grained_wood_nor.jpg'),tile=(.25,1.,.1,0),rough=.8,bump=.5,base=(1.35,1.2,1.),surface=STICK); headM=lambda:Mat(surface=HEAD)
def put_match(sc,xf,data,L=1.):
    """data(t)->(char 0..1, glow, lit)"""
    f=lambda t:(*data(t),0.); 
    if L!=1.: sc.add(match_stick(L),Mat(tex=A('tex','fine_grained_wood_diff.jpg'),nrm=A('tex','fine_grained_wood_nor.jpg'),tile=(.25,1.,.1,0),rough=.8,bump=.5,base=(1.35,1.2,1.),surface=STICK.replace('(.5-','(%.3f-'%(L/2)).replace('.52-','%.3f-'%(L/2+.02))),xf,data=lambda t:np.array([f(t)]))
    else: sc.add(match_stick(),stickM(),xf,data=lambda t:np.array([f(t)]))
    sc.add(match_head(),headM(),lambda t:ev(xf,t)@T(0,L/2+.03,0),data=lambda t:np.array([f(t)]))
flameQ=functools.lru_cache(None)(lambda:grid(1,1).xf(T(0,.5,0)))
def flame(sc,pos,size,inten,seed=1.,lean=0.,wide=.62):
    """camera-facing flame card: pos(t), size(t), inten(t)"""
    def xf(t):
        p=np.asarray(ev(pos,t),float); e=sc.cam(t)['eye']; a=math.degrees(math.atan2(e[0]-p[0],e[2]-p[2])); s=ev(size,t); return M(p,(0,a,0),(s*wide,s,1))
    sc.add(flameQ(),Mat(surface=FLAME,blend=2,shadow=False),xf,data=lambda t:np.array([(seed,ev(inten,t),ev(lean,t),0)]))
flick=lambda t,s=0.,a=.16:1+a*(nz(t,s,5.)+.5*nz(t,s+3.,13.))
def flame_light(pos,at,power,col=(1.,.50,.17),size=.12,angle=150,ref=2.,seed=0.,**k): return Light(pos,at,col,(lambda t:ev(power,t)*flick(t,seed)),size,angle,.6,ref=ref,**k)
def dust(n,lo,hi,r=(.0015,.005),col=(1,1,1),drift=(.05,.03,.02),seed=0,emb=False,rise=0.):
    rs=np.random.RandomState(seed); lo,hi=np.array(lo,float),np.array(hi,float); P=rs.rand(n,3); ph=rs.rand(n,3)*6.28; rr=rs.uniform(*r,n)*(1+2*(rs.rand(n)>.94)); v=np.array(drift)*rs.normal(1,.5,(n,3)); v[:,1]+=rise*rs.uniform(.5,1.4,n)
    C=np.ones((n,4),'f4'); C[:,:3]=np.array(col)*rs.uniform(.4,1.3,(n,1)); C[:,3]=1. if emb else 0.
    def pos(t): q=(P+(v*t+np.sin(t*.7+ph)*.06*(1+rise*2))/(hi-lo))%1.; return np.c_[lo+q*(hi-lo),rr]
    if emb: base=C.copy(); return dict(pos=pos,col=lambda t:np.c_[base[:,:3]*(.35+.65*np.sin(t*9+ph[:,:1]*7)**2),base[:,3:]])
    return dict(pos=pos,col=C)
def backdrop(sc,z=-14,w=60,h=30,y=6,p0=(.9,.30,.08,.0),p1=(.02,.02,.03,4.),seed=0.,**k): sc.add(grid(w,h),Mat(surface=SKY,p0=p0,p1=p1,shadow=False),M((0,y,z)),shadow=False)
def void(sc,c=(0,0,0),z=-16): sc.add(grid(90,60),Mat(base=(0,0,0),emit=c,rough=1.,surface="s.spec=0.;",shadow=False),M((0,4,z)),shadow=False)
def fogcard(sc,pos,w,h,a=.4,speed=.05,seed=1.,col=(.5,.5,.5),rot=(0,0,0)): sc.add(grid(w,h),Mat(base=col,surface=FOGCARD,blend=1,shadow=False),M(pos,rot),data=np.array([(seed,a,w/h,speed)]))
def smoke(sc,pos,w,h,a,seed=1.,speed=1.,col=(.55,.52,.5),emit=(0,0,0)):
    def xf(t): p=np.asarray(ev(pos,t),float); e=sc.cam(t)['eye']; return M(p,(0,math.degrees(math.atan2(e[0]-p[0],e[2]-p[2])),0),(w,h,1))
    sc.add(flameQ(),Mat(base=col,emit=emit,surface=SMOKE,blend=1,shadow=False),xf,data=lambda t:np.array([(seed,ev(a,t),0,speed)]))
@functools.lru_cache(None)
def sheet(w,h,curl=.03,seed=0,nx=36,ny=28,fold=0.):
    """slightly warped paper lying in xz, facing +y"""
    m=grid(w,h,nx,ny,'xz'); rs=np.random.RandomState(seed); p=m.pos.reshape(ny+1,nx+1,3).copy(); u,v=p[...,0]/w+.5,p[...,2]/h+.5; a=rs.rand(6)*6.28
    y=curl*(np.sin(u*3.1+a[0])*np.sin(v*2.7+a[1])*.5+np.sin(u*6.+v*4.+a[2])*.18)+curl*1.6*(np.abs(u*2-1)**5*(rs.rand()*.8)+np.abs(v*2-1)**6*rs.rand()*.8)
    if fold: y+=fold*np.maximum(0,.05-np.abs(v-.5))*2.
    y-=y.min(); p[...,1]=y; gx=np.gradient(y,axis=1)/(w/nx); gz=np.gradient(y,axis=0)/(-h/ny); n=np.stack([-gx,np.ones_like(y),-gz],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); return Mesh(p,n,m.uv,m.idx)
@functools.lru_cache(None)
def coin(r=.3,h=.05):
    m=lathe([(0,h/2-.006),(r*.80,h/2-.006),(r*.84,h/2),(r*.97,h/2),(r,h/2-.006),(r,-h/2+.006),(r*.97,-h/2),(r*.84,-h/2),(r*.8,-h/2+.006),(0,-h/2+.006)][::-1],40); return m
COIN="float a=atan(opos.z,opos.x); if(abs(s.N.y)<.5) s.N=normalize(s.N+.35*sin(a*90.)*vec3(-s.N.z,0,s.N.x)); else {float r=length(opos.xz); float rr=vn(opos.xz*38.+idat.x*9.)*.5+vn(opos.xz*90.)*.3; s.rough=.22+.25*rr; s.N=normalize(s.N+vec3(rr-.4,0,vn(opos.zx*38.+5.)-.5)*.18*step(r,P1.x*.8));} s.base*=.85+.3*fract(idat.x*7.7);"
def inst(pos,rotY=None,scale=None,rotX=None,rotZ=None):
    pos=np.asarray(pos,'f8'); n=len(pos); r=np.zeros(n) if rotY is None else np.broadcast_to(rotY,n); c,s=np.cos(r),np.sin(r); m=np.zeros((n,4,4)); m[:,0,0],m[:,0,2],m[:,1,1],m[:,2,0],m[:,2,2],m[:,3,3]=c,s,1,-s,c,1
    for ax,q in((0,rotX),(2,rotZ)):
        if q is not None:
            q=np.broadcast_to(q,n); a=np.zeros((n,4,4)); cc,s1=np.cos(q),np.sin(q); a[:,3,3]=1
            if ax==0: a[:,0,0]=1; a[:,1,1]=a[:,2,2]=cc; a[:,1,2]=-s1; a[:,2,1]=s1
            else: a[:,2,2]=1; a[:,0,0]=a[:,1,1]=cc; a[:,0,1]=-s1; a[:,1,0]=s1
            m=m@a
    if scale is not None: sc=np.broadcast_to(np.asarray(scale,float).reshape(-1,1) if np.ndim(scale)<2 else scale,(n,3)); m[:,:3,:3]*=sc[:,None,:]
    m[:,:3,3]=pos; return m
def phone(sc,xf,ring=lambda t:0.,lift=lambda t:0.,cord=None):
    """1920s candlestick telephone, ~1.9 units tall"""
    X=lambda t:ev(xf,t)@M((ring(t)*math.sin(t*97)*.012,abs(ring(t)*math.sin(t*83))*.010,0),(0,0,ring(t)*math.sin(t*91)*1.1)); bk,br=black(rough=.18),brass(rough=.3)
    sc.add(lathe([(0,0),(.50,0),(.52,.03),(.50,.09),(.42,.13),(.18,.17),(.095,.24),(.085,.40)]),bk,X); sc.add(lathe([(.087,.38),(.10,.40),(.10,.44),(.075,.46),(.068,1.25),(.09,1.28),(.09,1.34),(.06,1.38),(0,1.40)]),br,X)
    sc.add(lathe([(0,-.12),(.15,-.12),(.17,-.08),(.17,.06),(.13,.09),(.0,.09)]).xf(R('x',90)),bk,lambda t:X(t)@M((0,1.46,.02),(-8,0,0))); sc.add(lathe([(.05,0),(.06,.05),(.075,.12),(.12,.20),(.175,.25),(.185,.26),(.17,.255),(.11,.19),(.05,.10),(0,.09)]).xf(R('x',90)),bk,lambda t:X(t)@M((0,1.46,.10),(-8,0,0)))
    sc.add(tube([(.06,1.16,0),(.16,1.17,0),(.24,1.18,0),(.27,1.21,.03)],.018),br,X); sc.add(tube([(.24,1.18,0),(.27,1.21,-.05)],.016),br,X)
    rc=Mesh.join([lathe([(0,.0),(.10,.0),(.115,.03),(.10,.08),(.06,.13),(.048,.2),(.052,.48),(.06,.52),(.035,.56),(0,.57)])]); sc.add(rc,bk,lambda t:X(t)@M((.295+lift(t)*.35,.78+lift(t)*.62,.02+lift(t)*.2),(lift(t)*18,0,-3-lift(t)*32)))
    sc.add(lathe([(0,0),(.075,0),(.075,.012),(0,.012)]),br,lambda t:X(t)@M((0,.155,.32),(62,0,0)))
def nib_pen(sc,xf):
    sc.add(lathe([(0,2.3),(.05,2.28),(.075,2.15),(.085,1.2),(.09,.62),(.082,.5),(.07,.42),(0,.42)][::-1],40),black(rough=.12),xf); sc.add(lathe([(.088,.60),(.096,.62),(.096,.70),(.088,.72)],40),gold(),xf); sc.add(lathe([(.094,1.30),(.099,1.32),(.099,1.36),(.094,1.38)],40),gold(),xf)
    n=24; P,N,U,I=[],[],[],[]
    for i in range(n+1):
        y=i/n*.52; w=.004+.060*min(1,(y/.34))**.8*(1 if y<.36 else 1-.35*(y-.36)/.16)
        for j in range(9): a=(j/8-.5)*2; P.append((a*w,y,.052*(1-(a*.8)**2)-.03*(1-y/.52)-.022)); N.append((a*.8,.12,1)); U.append((j/8,i/n))
    for i in range(n):
        for j in range(8): q=i*9+j; I+=[q,q+1,q+10,q,q+10,q+9]
    sc.add(Mesh(P,norm_rows(N),U,I),gold(rough=.18,surface="float sl=smoothstep(.012,.0,abs(uv.x-.5))*step(uv.y,.62); float ho=smoothstep(.055,.045,length((uv-vec2(.5,.64))*vec2(.12,.52)*2.)); s.base*=1.-max(sl,ho)*.96; s.rough=.18+.1*vn(uv*50.);"),xf)
norm_rows=lambda n:np.asarray(n,float)/np.linalg.norm(np.asarray(n,float),axis=1,keepdims=True)
def lamp(sc,pos,rot=0,on=lambda t:1.,power=26.):
    """banker's lamp: green glass shade; adds its own light"""
    xf=M(pos,(0,rot,0)); br=brass(rough=.32); sc.add(lathe([(0,0),(.42,0),(.44,.03),(.40,.07),(.16,.11),(.05,.16),(.035,.3),(.035,1.25),(.05,1.28),(0,1.3)]),br,xf)
    a=np.linspace(-.15,np.pi+.15,28); P,N,U,I=[],[],[],[]
    for i,q in enumerate(a):
        for j in range(2): P.append(((j-.5)*1.5,1.22+.24*math.sin(q),.10+.30*math.cos(q))); N.append((0,math.sin(q),math.cos(q))); U.append((j,i/27))
    for i in range(27): k=i*2; I+=[k,k+2,k+1,k+1,k+2,k+3]
    sc.add(Mesh(P,N,U,I),Mat(base=(.02,.16,.075),rough=.10,emit=lambda t:np.array((1.,1.,1.))*on(t),surface='float b_=pow(1.-abs(uv.y*2.-1.),1.2); float e_=smoothstep(.0,.06,uv.x)*smoothstep(1.,.94,uv.x); float h_=exp(-pow((uv.x-.5)*2.6,2.)); s.emit*=vec3(.012,.20,.075)*(.25+1.1*h_)*(1.15-.85*b_)*(.35+.65*e_)*(.85+.3*vn(uv*vec2(40.,9.))); s.emit+=uEmit.r*vec3(.35,.5,.22)*smoothstep(.10,.0,min(uv.y,1.-uv.y))*.35;'),xf); sc.add(tube([(-.6,1.24,.10),(.6,1.24,.10)],.045),Mat(emit=lambda t:np.array((1.,.74,.42))*on(t)*22),xf,shadow=False)
    p=xf@np.array([0,1.18,.12,1.]); q=xf@np.array([0,-.2,.42,1.]); return Light(tuple(p[:3]),tuple(q[:3]),(1.,.66,.34),lambda t:power*on(t),.26,142,.5,ref=1.3)
def beamline(p,q,w): # beam between points
    p,q=np.array(p,float),np.array(q,float); d=q-p; L=np.linalg.norm(d); y=d/L; x=np.cross(y,(0,0,1)); x=x/np.linalg.norm(x) if np.linalg.norm(x)>1e-3 else np.array((1.,0,0)); z=np.cross(x,y); m=np.eye(4); m[:3,0],m[:3,1],m[:3,2],m[:3,3]=x*w,y*L,z*w,(p+q)/2; return m
def book_tower(n,seed,r=.12): rs=np.random.RandomState(seed); return inst(np.c_[rs.normal(0,r*.25,n),np.arange(n)*.05+.025,rs.normal(0,r*.25,n)],rs.uniform(0,6.28,n))
def new(t0,t1,dome=((.018,.022,.034),(.010,.008,.006)),env='combination_room',envI=.35,fog=(.0,0,.3,0),center=(0,1,0),radius=7.,**g):
    s=Scene(); s.dome_up,s.dome_dn=dome; s.env=_hdr(env); s.env_i=envI; s.fog=fog; s.center,s.radius=center,radius; s.grade=g; s.t0,s.t1=t0,t1; return s
