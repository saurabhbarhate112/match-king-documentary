"""Accumulation-buffer renderer (OpenGL 3.3+).

Every output frame is the average of N full passes. Each pass jitters, together:
sub-pixel position, lens position (depth of field), shutter time (motion blur),
a point on every area light (soft shadows), a dome direction (ambient occlusion)
and the fog march offset (volumetric light). Transparency is stochastic, so it is
order-independent. Nothing is denoised, so nothing smears or flickers.
"""
import math, os, sys
import numpy as np
import moderngl

GA = math.pi * (3 - math.sqrt(5))


# ------------------------------------------------------------------ maths
def T(x=0, y=0, z=0):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m


def S(x=1, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return np.diag([x, y, z, 1.0])


def R(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); m = np.eye(4)
    if ax == 'x': m[1:3, 1:3] = [[c, -s], [s, c]]
    elif ax == 'y': m[0, 0], m[0, 2], m[2, 0], m[2, 2] = c, s, -s, c
    else: m[:2, :2] = [[c, -s], [s, c]]
    return m


def M(pos=(0, 0, 0), rot=(0, 0, 0), scale=1):
    """translate * Ry * Rx * Rz * scale (degrees)"""
    sc = S(*scale) if isinstance(scale, (tuple, list, np.ndarray)) else S(scale)
    return T(*pos) @ R('y', rot[1]) @ R('x', rot[0]) @ R('z', rot[2]) @ sc


def norm(v):
    v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)


def look(eye, at, up=(0, 1, 0), roll=0):
    f = norm(np.subtract(at, eye)); s = norm(np.cross(f, up)); u = np.cross(s, f)
    if roll:
        r = math.radians(roll); s, u = s * math.cos(r) + u * math.sin(r), u * math.cos(r) - s * math.sin(r)
    m = np.eye(4); m[0, :3], m[1, :3], m[2, :3] = s, u, -f
    m[:3, 3] = -m[:3, :3] @ np.asarray(eye, float); return m, s, u, f


def persp(fovy, asp, n, f):
    t = 1 / math.tan(math.radians(fovy) / 2); m = np.zeros((4, 4))
    m[0, 0], m[1, 1] = t / asp, t; m[2, 2], m[2, 3] = (f + n) / (n - f), 2 * f * n / (n - f); m[3, 2] = -1; return m


def ortho(r, n, f):
    m = np.eye(4); m[0, 0] = m[1, 1] = 1 / r; m[2, 2], m[2, 3] = -2 / (f - n), -(f + n) / (f - n); return m


def halton(i, b):
    f, r = 1.0, 0.0
    while i: f /= b; r += f * (i % b); i //= b
    return r


# ------------------------------------------------------------------ shaders
NOISE = """
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h31(vec3 q){q=fract(q*.1031);q+=dot(q,q.zyx+31.32);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float vn3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return s;}
float fbm3(vec3 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn3(p);p=p*2.03+7.3;a*=.5;}return s;}
"""

VERT = """#version 330
uniform mat4 VP; uniform float time; uniform vec4 P0,P1;
in vec3 in_pos; in vec3 in_nrm; in vec2 in_uv;
in vec4 i_a; in vec4 i_b; in vec4 i_c; in vec4 i_d;
out vec3 wpos; out vec3 wnrm; out vec2 uv; flat out vec4 idat; out vec3 opos;
""" + NOISE + """
void deform(inout vec3 p, inout vec3 n, vec2 uv, vec4 d){/*DEFORM*/}
void main(){
  vec3 p=in_pos,n=in_nrm; idat=i_d; uv=in_uv; deform(p,n,in_uv,i_d); opos=p;
  vec4 q=vec4(p,1.); wpos=vec3(dot(i_a,q),dot(i_b,q),dot(i_c,q));
  wnrm=vec3(dot(i_a.xyz,n),dot(i_b.xyz,n),dot(i_c.xyz,n));
  gl_Position=VP*vec4(wpos,1.);
}
"""

SURF = """
uniform sampler2D tBase,tNrm,tArm,tAux,tAux2;
uniform vec4 uBase; uniform vec4 uMat; /* rough, metal, trans, bump */
uniform vec3 uEmit; uniform vec4 uTile; uniform ivec4 uHas; /* base,nrm,arm,alphaFromBase */
uniform float time; uniform vec4 P0,P1; uniform float seed; uniform int smp; uniform float lodb;
in vec3 wpos; in vec3 wnrm; in vec2 uv; flat in vec4 idat; in vec3 opos;
""" + NOISE + """
float ign(vec2 p,float k){return fract(52.9829189*fract(dot(p+5.588238*k,vec2(.06711056,.00583715))));}
struct Surf{vec3 base;float alpha,rough,metal,trans;vec3 emit;vec3 N;float spec;};
vec3 srgb(vec3 c){return pow(max(c,0.),vec3(2.2));}
mat3 cotan(vec3 N,vec3 p,vec2 u){vec3 a=dFdx(p),b=dFdy(p);vec2 c=dFdx(u),d=dFdy(u);
 vec3 e=cross(b,N),f=cross(N,a);vec3 Tn=e*c.x+f*d.x,B=e*c.y+f*d.y;float m=inversesqrt(max(dot(Tn,Tn),dot(B,B))+1e-20);return mat3(Tn*m,B*m,N);}
void surface(inout Surf s,vec2 st,vec3 V){/*SURFACE*/}
Surf getSurf(vec3 V){
  Surf s; vec2 st=uv*uTile.xy+uTile.zw; s.base=uBase.rgb; s.alpha=uBase.a; s.rough=uMat.x; s.metal=uMat.y; s.trans=uMat.z; s.emit=uEmit; s.spec=1.;
  if(uHas.x>0){vec4 t=texture(tBase,st,lodb); s.base*=srgb(t.rgb); if(uHas.w>0) s.alpha*=t.a;}
  if(uHas.z>0){vec3 t=texture(tArm,st,lodb).rgb; s.base*=mix(1.,t.r,.7); s.rough*=t.g; s.metal=t.b*max(uMat.y,step(uMat.y,0.));}
  vec3 N=normalize(wnrm); if(dot(N,V)<0.) N=-N;
  if(uHas.y>0){vec3 t=texture(tNrm,st,lodb).xyz*2.-1.; t.xy*=uMat.w; N=normalize(cotan(N,wpos,st)*t);}
  s.N=N; surface(s,st,V); return s;}
"""

FRAG = """#version 330
#define NL 4
uniform vec3 camPos,camF; uniform vec4 uFocus; /* dist, K, -, - */
uniform int nL; uniform vec3 lPos[NL],lDir[NL],lCol[NL]; uniform vec4 lPar[NL]; /* cosIn,cosOut,shadow?,falloff ref dist */
uniform mat4 lVP[NL]; uniform sampler2DShadow sh0,sh1,sh2,sh3,shD; uniform sampler2D gobo; uniform int goboL;
uniform vec3 domeDir; uniform mat4 domeVP; uniform vec3 domeUp,domeDn; uniform float domeW;
uniform sampler2D env; uniform float envI, envRot;
uniform vec4 uFog; /* density,height,falloff,noise */ uniform vec3 fogCol; uniform float fogLit; uniform float gJit,bias; uniform int blendMode; uniform float fogScale;
""" + SURF + """
out vec4 frag;
float shadow(int i,vec3 p,vec2 o){
  vec4 q=lVP[i]*vec4(p,1.); if(q.w<=0.) return 0.; if(q.w<.004) return 1.; vec3 c=q.xyz/q.w*.5+.5; if(c.z>1.||c.z<0.) return 1.; c.xy=clamp(c.xy+o,-1.,2.); /* at a light's own centre the lookup overflows: software GL returns NaN there */
  float v=i==0?texture(sh0,c):i==1?texture(sh1,c):i==2?texture(sh2,c):texture(sh3,c); return (v>=0.&&v<=1.)?v:1.;}
vec3 lightAt(int i,vec3 p,vec2 o,out vec3 L){
  vec3 d=lPos[i]-p; float r2=dot(d,d); L=d/sqrt(r2); float c=dot(-L,lDir[i]);
  float a=smoothstep(lPar[i].y,lPar[i].x,c); if(a<=0.) return vec3(0.);
  float ref=lPar[i].w; a*=ref*ref/(r2+.02*ref*ref);
  if(lPar[i].z>.5) a*=shadow(i,p,o); vec3 col=lCol[i]*a;
  if(goboL==i){vec4 q=lVP[i]*vec4(p,1.); if(q.w>.004){vec2 g=clamp(q.xy/q.w*.5+.5,-8.,8.); col*=texture(gobo,g).rgb;}}
  return col;}
vec3 envS(vec3 d,float r){float a=atan(d.z,d.x)/6.2831853+envRot; return textureLod(env,vec2(a,acos(clamp(d.y,-1.,1.))/3.14159265),r*7.).rgb;}
void main(){
  vec3 V0=camPos-wpos; float dist=length(V0); vec3 V=V0/dist; Surf s=getSurf(V);
  float n0=ign(gl_FragCoord.xy,float(smp)),n1=ign(gl_FragCoord.yx+17.,float(smp)*1.7+3.);
  if(blendMode==0){ if(s.alpha<.999&&s.alpha<=fract(n0+float(smp)*.61803399)) discard; }
  vec3 col=s.emit; vec2 so=(vec2(n0,n1)-.5)*.0016;
  if(blendMode<2){
    vec3 F0=mix(vec3(.04)*s.spec,s.base,s.metal),dif=s.base*(1.-s.metal); float nv=max(dot(s.N,V),1e-3),a=max(s.rough*s.rough,.004);
    for(int i=0;i<nL;i++){ vec3 L; vec3 lc=lightAt(i,wpos+s.N*bias,so,L); if(lc.r+lc.g+lc.b<=1e-5) continue; float nl=dot(s.N,L);
      if(s.trans>0.) col+=lc*dif*s.trans*max(-nl,0.)*vec3(1.,.82,.6);
      if(nl<=0.) continue; vec3 H=normalize(L+V); float nh=max(dot(s.N,H),0.),vh=max(dot(V,H),0.);
      float d=nh*nh*(a*a-1.)+1.; float D=a*a/(d*d+1e-7); float k=(s.rough+1.)*(s.rough+1.)/8.; float G=1./((nv*(1.-k)+k)*(nl*(1.-k)+k)*4.);
      vec3 F=F0+(1.-F0)*pow(1.-vh,5.); col+=lc*nl*(dif*(1.-F)+min(D*G,40.)*F); }
    float nd=dot(s.N,domeDir); vec3 dl=mix(domeDn,domeUp,domeDir.y*.5+.5); float vis=1.;
    { vec3 c=(domeVP*vec4(wpos+s.N*bias*1.6,1.)).xyz*.5+.5; if(all(greaterThan(c,vec3(0.)))&&all(lessThan(c,vec3(1.)))) vis=texture(shD,c); }
    col+=dif*dl*(max(nd,0.)+s.trans*.5*max(-nd,0.))*4.*vis*domeW;
    if(envI>0.){ vec3 rd=reflect(-V,s.N); vec4 r=s.rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04); float a4=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y; vec2 ab=vec2(-1.04,1.04)*a4+r.zw;
      col+=envS(rd,s.rough)*envI*(F0*ab.x+ab.y*s.spec)*mix(vis,1.,.4); }
  }
  if(uFog.x>0.){
    float fl=min(dist,fogScale); vec3 rd=-V; float od=0.; vec3 ins=vec3(0.);
    for(int k=0;k<2;k++){ float tt=(float(k)+fract(n1+float(smp)*.75487767))/2.*fl; vec3 p=camPos+rd*tt;
      float dn=uFog.x*exp(-max(p.y-uFog.y,0.)*uFog.z); if(uFog.w>0.) dn*=mix(1.,smoothstep(.25,.75,vn3(p*vec3(.7,1.1,.7)+vec3(time*.12,-time*.03,0.)))*1.8,uFog.w);
      vec3 lsum=fogCol; for(int i=0;i<nL;i++){vec3 L;lsum+=lightAt(i,p,vec2(0.),L)*fogLit*(.35+.65*pow(max(dot(rd,L),0.)*.5+.5,3.));}
      ins+=lsum*dn*exp(-od)*fl/2.; od+=dn*fl/2.; }
    float tr=exp(-od); if(blendMode==2) col*=tr; else col=col*tr+ins; if(blendMode==1) col=mix(col,ins+s.base*tr,0.);
  }
  float coc=abs(1./max(dot(wpos-camPos,camF),.01)-1./uFocus.x)*uFocus.y;
  if(!(abs(col.r)+abs(col.g)+abs(col.b)<1e7)) col=vec3(0.); /* never let one bad sample into the average */
  if(blendMode==1) frag=vec4(min(col,60.)*s.alpha,s.alpha); else if(blendMode==2) frag=vec4(min(col,60.)*s.alpha,0.); else frag=vec4(min(col,60.),coc);
}
"""

SHADOWF = "#version 330\n" + SURF + """
void main(){ vec2 d_=vec2(0.); Surf s; float al=uBase.a; if(uHas.w>0) al*=texture(tBase,uv*uTile.xy+uTile.zw).a;
 #ifdef HOOK
 s=getSurf(vec3(0,1,0)); al=s.alpha;
 #endif
 if(al<.999&&al<=fract(ign(gl_FragCoord.xy,float(smp))+float(smp)*.61803399)) discard; }
"""

DUSTV = """#version 330
uniform mat4 VP; uniform vec3 camPos,camF,camR,camU; uniform vec4 uFocus; uniform float asp; uniform float lens;
#define NL 4
uniform int nL; uniform vec3 lPos[NL],lDir[NL],lCol[NL]; uniform vec4 lPar[NL]; uniform mat4 lVP[NL]; uniform sampler2DShadow sh0,sh1,sh2,sh3; uniform vec3 fogCol; uniform vec3 dustE;
in vec2 in_q; in vec4 p_s; in vec4 p_c; out vec2 q; out vec4 c; out float soft;
float shw(int i,vec3 p){vec4 k=lVP[i]*vec4(p,1.); if(k.w<=0.) return 0.; if(k.w<.004) return 1.; vec3 v=k.xyz/k.w*.5+.5; if(v.z>1.||v.z<0.) return 1.; v.xy=clamp(v.xy,-1.,2.); float s=i==0?textureLod(sh0,v,0.):i==1?textureLod(sh1,v,0.):i==2?textureLod(sh2,v,0.):textureLod(sh3,v,0.); return (s>=0.&&s<=1.)?s:1.;}
void main(){ vec3 p=p_s.xyz; float z=dot(p-camPos,camF); float coc=abs(1./max(z,.05)-1./uFocus.x)*uFocus.y*lens; /* fraction of height */
  float r=p_s.w/max(z,.05)*uFocus.z; float R2=max(r+coc*.5,.0006); soft=clamp(coc/(r+1e-5)*.3,0.,1.);
  vec3 L=dustE+fogCol; for(int i=0;i<nL;i++){vec3 d=lPos[i]-p; float r2=dot(d,d); vec3 n=d/sqrt(r2); float a=smoothstep(lPar[i].y,lPar[i].x,dot(-n,lDir[i]))*lPar[i].w*lPar[i].w/(r2+.02*lPar[i].w*lPar[i].w); if(a>0.&&lPar[i].z>.5) a*=shw(i,p); L+=lCol[i]*a*.5;}
  float e=(r*r)/(R2*R2); c=vec4(mix(L,vec3(1.),step(1.5,p_c.w))*p_c.rgb*e,1.)*smoothstep(.15,.6,z); if(p_c.w>.5&&p_c.w<1.5) c.rgb=p_c.rgb*e;
  q=in_q; vec4 cp=VP*vec4(p,1.); gl_Position=cp+vec4(in_q*vec2(R2*2./asp,R2*2.)*cp.w,0.,0.); }
"""
DUSTF = """#version 330
in vec2 q; in vec4 c; in float soft; out vec4 frag; void main(){float r=length(q); if(r>1.) discard; float g=exp(-r*r*4.),d=smoothstep(1.,.86,r)*(.75+.25*smoothstep(.5,.95,r)); vec3 k=c.rgb*mix(g*2.,d,soft); if(!(abs(k.r)+abs(k.g)+abs(k.b)<1e7)) k=vec3(0.); frag=vec4(min(k,30.),0.);}
"""
FSV = "#version 330\nin vec2 in_q; out vec2 uv; void main(){uv=in_q*.5+.5;gl_Position=vec4(in_q,0.,1.);}"


class Mesh:
    def __init__(s, pos, nrm, uv, idx):
        s.pos = np.asarray(pos, 'f4').reshape(-1, 3); s.nrm = np.asarray(nrm, 'f4').reshape(-1, 3)
        s.uv = np.asarray(uv, 'f4').reshape(-1, 2); s.idx = np.asarray(idx, 'i4').reshape(-1); s.gl = None

    def xf(s, m):
        m = np.asarray(m); n = np.linalg.inv(m[:3, :3]).T
        nn = s.nrm @ n.T; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9
        idx = s.idx if np.linalg.det(m[:3, :3]) > 0 else s.idx.reshape(-1, 3)[:, ::-1]
        return Mesh(s.pos @ m[:3, :3].T + m[:3, 3], nn, s.uv, idx)

    @staticmethod
    def join(ms):
        o, I = 0, []
        for m in ms: I.append(m.idx.reshape(-1) + o); o += len(m.pos)
        return Mesh(np.concatenate([m.pos for m in ms]), np.concatenate([m.nrm for m in ms]), np.concatenate([m.uv for m in ms]), np.concatenate(I))


class Mat:
    def __init__(s, base=(.8, .8, .8), alpha=1., rough=.6, metal=0., trans=0., bump=1., emit=(0, 0, 0), tex=None, nrm=None, arm=None, aux=None, aux2=None,
                 tile=(1, 1, 0, 0), use_alpha=False, surface='', deform='', blend=0, p0=None, p1=None, shadow=True, cull=False):
        s.__dict__.update(locals()); del s.__dict__['s']


class Node:
    """xf: 4x4 array, or f(t)->4x4, or f(t)->(n,3,4)/(n,4,4); data: (n,4) or f(t)"""
    def __init__(s, mesh, mat, xf=None, data=None, shadow=None, vis=None, name=''):
        s.mesh, s.mat, s.xf, s.data, s.vis, s.name = mesh, mat, np.eye(4) if xf is None else xf, data, vis, name
        s.shadow = mat.shadow if shadow is None else shadow; s.gl = {}


class Light:
    def __init__(s, pos, at, col=(1, 1, 1), power=1., size=.2, angle=60, blur=.35, ref=3., shadow=True, gobo=None, near=.05, far=60):
        s.__dict__.update(locals()); del s.__dict__['s']


class Scene:
    def __init__(s):
        s.nodes, s.lights, s.dust = [], [], []
        s.dome_up, s.dome_dn, s.dome_w = (.02, .025, .035), (.01, .008, .006), 1.
        s.env, s.env_i, s.env_rot = None, 0., 0.
        s.fog, s.fog_col, s.fog_lit, s.fog_far = (0, 0, .3, 0), (0, 0, 0), .5, 30.
        s.center, s.radius = (0, 0, 0), 8.
        s.cam = lambda t: dict(eye=(0, 1, 5), at=(0, 1, 0), fov=35, focus=5, fstop=0.)
        s.bg = (0, 0, 0); s.grade = {}; s.samples = 1.; s.near, s.far = .03, 200.

    def add(s, mesh, mat, xf=None, **k):
        n = Node(mesh, mat, xf, **k); s.nodes.append(n); return n


ev = lambda f, t: f(t) if callable(f) else f


class Engine:
    def __init__(s, w, h, shadow=2048):
        kw = dict(backend='egl') if sys.platform.startswith('linux') else {}
        s.ctx = moderngl.create_standalone_context(require=330, **kw); s.w, s.h = w, h; s.ctx.gc_mode = 'context_gc'; s.soft = 'llvmpipe' in s.ctx.info['GL_RENDERER'].lower()
        c = s.ctx; s.progs, s.tex = {}, {}
        s.col = c.texture((w, h), 4, dtype='f2'); s.fbo = c.framebuffer([s.col], c.depth_renderbuffer((w, h)))
        s.acc = c.texture((w, h), 4, dtype='f4'); s.afbo = c.framebuffer([s.acc])
        s.sh = []
        for i in range(5):
            d = c.depth_texture((shadow, shadow)); d.compare_func = '<='; d.repeat_x = d.repeat_y = False; d.filter = (moderngl.LINEAR, moderngl.LINEAR); s.sh.append((d, c.framebuffer(depth_attachment=d)))
        s.quad = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], 'f4'))
        s.white = c.texture((1, 1), 4, b'\xff' * 4)
        s.dustp = c.program(vertex_shader=DUSTV, fragment_shader=DUSTF)
        s.addp = c.program(vertex_shader=FSV, fragment_shader="#version 330\nuniform sampler2D t;uniform float w;in vec2 uv;out vec4 f;void main(){f=max(texture(t,uv),0.)*w;}")
        s.addv = c.vertex_array(s.addp, [(s.quad, '2f', 'in_q')])
        s.rend = c.info['GL_RENDERER']

    # -------------------------------------------------------------- resources
    def texture(s, img, srgb=True, mip=True, repeat=True, key=None):
        """img: path or HxWx(1..4) uint8/float32 array (top row first)"""
        k = key or (img if isinstance(img, str) else id(img))
        if k in s.tex: return s.tex[k]
        a = img
        if isinstance(img, str):
            import cv2
            a = cv2.imdecode(np.fromfile(img, np.uint8), cv2.IMREAD_UNCHANGED)
            if a is None: raise FileNotFoundError(img)
            if a.ndim == 2: a = a[..., None]
            if a.dtype == np.uint16: a = (a >> 8).astype('u1')
            if a.shape[2] >= 3: a = a[..., [2, 1, 0] + ([3] if a.shape[2] == 4 else [])]
        a = np.ascontiguousarray(a if a.ndim == 3 else a[..., None])
        if a.shape[2] == 1: a = np.repeat(a, 3, 2)
        t = s.ctx.texture((a.shape[1], a.shape[0]), a.shape[2], np.ascontiguousarray(a).tobytes(), dtype='f4' if a.dtype == np.float32 else 'f1', alignment=1)
        t.repeat_x = t.repeat_y = repeat
        if mip: t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        s.tex[k] = t; s.keep = getattr(s, 'keep', []); s.keep.append(img); return t

    def free(s):
        s.tex = {}; s.keep = []; import gc; gc.collect(); s.ctx.gc()

    def prog(s, mat, kind):
        k = (kind, mat.deform, mat.surface)
        if k not in s.progs:
            v = VERT.replace('/*DEFORM*/', mat.deform)
            f = (FRAG if kind == 'main' else SHADOWF).replace('/*SURFACE*/', mat.surface)
            if kind != 'main' and mat.surface: f = f.replace('#version 330', '#version 330\n#define HOOK')
            s.progs[k] = s.ctx.program(vertex_shader=v, fragment_shader=f)
        return s.progs[k]

    def _vao(s, n, kind):
        if kind in n.gl: return n.gl[kind]
        m = n.mesh; c = s.ctx
        if m.gl is None: m.gl = (c.buffer(np.hstack([m.pos, m.nrm, m.uv]).astype('f4').tobytes()), c.buffer(m.idx.tobytes()))
        if 'ib' not in n.gl: n.gl['ib'] = c.buffer(reserve=64 * max(1, n.count))
        p = s.prog(n.mat, kind)
        names = [a for a in ('in_pos', 'in_nrm', 'in_uv')]
        fmt = ' '.join(f if a in p else x for a, f, x in zip(names, ('3f', '3f', '2f'), ('12x', '12x', '8x')))
        inst = [a for a in ('i_a', 'i_b', 'i_c', 'i_d')]
        fi = ' '.join('4f' if a in p else '16x' for a in inst) + '/i'
        v = c.vertex_array(p, [(m.gl[0], fmt, *[a for a in names if a in p]), (n.gl['ib'], fi, *[a for a in inst if a in p])], m.gl[1])
        n.gl[kind] = v; return v

    def _inst(s, n, t):
        x = ev(n.xf, t); x = np.asarray(x, 'f4'); x = x[None] if x.ndim == 2 else x
        d = ev(n.data, t); N = len(x)
        d = np.zeros((N, 4), 'f4') if d is None else np.broadcast_to(np.asarray(d, 'f4'), (N, 4))
        n.count = N; return np.concatenate([x[:, :3, :4].reshape(N, 12), d], 1).astype('f4').tobytes()

    @staticmethod
    def setu(prg, **k):
        for a, v in k.items():
            if a in prg:
                u = prg[a]
                if isinstance(v, np.ndarray) and v.ndim == 2 and v.shape == (4, 4): u.write(v.T.astype('f4').tobytes())
                elif isinstance(v, np.ndarray): u.write(v.astype('f4').tobytes())
                else: u.value = v

    def _mat(s, p, m, t, smp):
        e = s.texture; w = s.white
        for i, (nm, x) in enumerate((('tBase', m.tex), ('tNrm', m.nrm), ('tArm', m.arm), ('tAux', m.aux), ('tAux2', m.aux2))):
            if nm in p:
                x = ev(x, t) if callable(x) else x
                (e(x, repeat=not (isinstance(x, str) and 'cut_' in x)) if x is not None else w).use(6 + i); p[nm].value = 6 + i
        s.setu(p, uBase=(*ev(m.base, t), float(ev(m.alpha, t))), uMat=(m.rough, m.metal, m.trans, m.bump), uEmit=tuple(map(float, ev(m.emit, t))), uTile=tuple(map(float, ev(m.tile, t))),
               uHas=(int(m.tex is not None), int(m.nrm is not None), int(m.arm is not None), int(m.use_alpha)), time=float(t), smp=smp, lodb=-.6)
        for nm in ('p0', 'p1'):
            v = getattr(m, nm)
            if v is not None: s.setu(p, **{nm.upper(): tuple(map(float, ev(v, t)))})

    # -------------------------------------------------------------- one frame
    def render(s, sc, t, N=32, shutter=.5, fps=30.):
        """returns the HDR linear accumulation texture (alpha = mean circle of confusion)"""
        c = s.ctx; N = max(4, int(round(N * sc.samples))); asp = s.w / s.h
        s.afbo.use(); s.afbo.clear(0, 0, 0, 0)
        order = np.random.RandomState(7).permutation(N)
        for i in range(N):
            tt = t + (((order[i] + .5) / N) - .5) * shutter / fps
            cam = sc.cam(tt); eye, at = np.array(cam['eye'], float), np.array(cam['at'], float)
            V, r, u, f = look(eye, at, roll=cam.get('roll', 0)); fov = cam.get('fov', 35); foc = cam.get('focus') or np.linalg.norm(at - eye)
            th = math.tan(math.radians(fov) / 2); fst = cam.get('fstop', 0.); lensR = (.5 * .05 / fst) if fst else 0.  # world units
            a, rr = i * GA, math.sqrt((i + .5) / N) * lensR; lx, ly = math.cos(a) * rr * .8, math.sin(a) * rr
            e2 = eye + r * lx + u * ly; V = V.copy(); V[:3, 3] = -V[:3, :3] @ e2
            P = persp(fov, asp, sc.near, sc.far); jx, jy = halton(i + 1, 2) - .5, halton(i + 1, 3) - .5
            P[0, 2] = -lx / (foc * th * asp) + 2 * jx / s.w; P[1, 2] = -ly / (foc * th) + 2 * jy / s.h
            P[0, 2] *= 1; VP = P @ V
            focu = (float(foc), float(lensR * 2 / (2 * th)), float(1 / (2 * th)), 0.)
            data = [s._inst(n, tt) for n in sc.nodes if n.vis is None or n.vis(tt)]
            nodes = [n for n in sc.nodes if n.vis is None or n.vis(tt)]
            for n, d in zip(nodes, data):
                n.gl.setdefault('ib', None)
                if n.gl['ib'] is None: del n.gl['ib']
                s._vao(n, 'main'); n.gl['ib'].write(d)
            casters = [n for n in nodes if n.shadow and n.mat.blend == 0]
            # lights
            U = dict(nL=min(4, len(sc.lights))); lp, ld, lc, la, lv = [], [], [], [], []; gob = -1
            for k, l in enumerate(sc.lights[:4]):
                p, q = np.array(ev(l.pos, tt), float), np.array(ev(l.at, tt), float); d = norm(q - p)
                sx = norm(np.cross(d, (0, 1, .01))); sy = np.cross(sx, d); h2, h3 = halton(i + 1, 2), halton(i + 1, 3); rad = math.sqrt(h2) * ev(l.size, tt)
                p = p + sx * math.cos(6.2832 * h3) * rad + sy * math.sin(6.2832 * h3) * rad; ang = ev(l.angle, tt)
                Lv, *_ = look(p, q, up=(0, 1, .01)); mv = persp(min(ang, 170), 1, l.near, l.far) @ Lv
                lp.append(p); ld.append(norm(q - p)); lc.append(np.array(ev(l.col, tt), float) * ev(l.power, tt)); co = math.cos(math.radians(ang / 2)); la.append((co + (1 - co) * l.blur, co, 1. if l.shadow else 0., l.ref)); lv.append(mv.T)
                if l.gobo is not None: gob = k; s.texture(l.gobo, repeat=False).use(12)
                if l.shadow: s._depth(k, mv, casters, tt, i)
            pad = lambda L, n: np.array(L + [np.zeros_like(L[0])] * (4 - len(L)), 'f4') if L else np.zeros((4, n), 'f4')
            U.update(lPos=pad(lp, 3).ravel(), lDir=pad(ld, 3).ravel(), lCol=pad(lc, 3).ravel(), lPar=pad([np.array(x) for x in la], 4).ravel(), lVP=(np.array(lv + [np.zeros((4, 4))] * (4 - len(lv)), 'f4')).ravel(), goboL=gob)
            # dome direction (sphere, golden spiral)
            z = 1 - 2 * (i + .5) / N; ph = i * GA; rh = math.sqrt(max(0, 1 - z * z)); dd = np.array([math.cos(ph) * rh, z, math.sin(ph) * rh])
            Dv, *_ = look(np.array(sc.center) + dd * sc.radius * 2, sc.center, up=(.01, 1, .02)); dm = ortho(sc.radius, .1, sc.radius * 4) @ Dv
            s._depth(4, dm, casters, tt, i)
            U.update(domeDir=dd, domeVP=dm, domeUp=tuple(ev(sc.dome_up, tt)), domeDn=tuple(ev(sc.dome_dn, tt)), domeW=float(ev(sc.dome_w, tt)))
            U.update(camPos=e2, camF=f, uFocus=focu, uFog=tuple(map(float, ev(sc.fog, tt))), fogCol=tuple(map(float, ev(sc.fog_col, tt))), fogLit=float(ev(sc.fog_lit, tt)), fogScale=float(sc.fog_far), bias=float(getattr(sc,'bias',max(.004,.0014*sc.radius))), envI=float(ev(sc.env_i, tt)) if sc.env is not None else 0., envRot=float(sc.env_rot), VP=VP)
            # main pass
            if not s.soft: s.ctx.finish()  # keep each GPU batch short (driver watchdog)
            s.fbo.use(); bg = ev(sc.bg, tt); s.fbo.clear(*bg, 0., depth=1.); c.enable(moderngl.DEPTH_TEST); c.disable(moderngl.BLEND)
            for k, nm in enumerate(('sh0', 'sh1', 'sh2', 'sh3', 'shD')): s.sh[k][0].use(k)
            if sc.env is not None: s.texture(sc.env).use(11)
            for n, d in zip(nodes, data):
                if n.mat.blend: continue
                s._draw(n, U, tt, i, 0)
            bl = [n for n in nodes if n.mat.blend]
            if bl or sc.dust:
                c.enable(moderngl.BLEND); s.fbo.depth_mask = False; c.blend_func = (moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA, moderngl.ZERO, moderngl.ONE)
                def key(n):
                    x = np.asarray(ev(n.xf, tt)); x = x if x.ndim == 2 else x[0]; return -np.dot(x[:3, 3] - e2, f)
                for n in sorted(bl, key=key): s._draw(n, U, tt, i, n.mat.blend)
                c.blend_func = (moderngl.ONE, moderngl.ONE, moderngl.ZERO, moderngl.ONE)
                for du in sc.dust: s._dust(du, U, tt, r, u, asp)
                s.fbo.depth_mask = True; c.disable(moderngl.BLEND)
            # accumulate
            s.afbo.use(); c.disable(moderngl.DEPTH_TEST); c.enable(moderngl.BLEND); c.blend_func = (moderngl.ONE, moderngl.ONE); s.col.use(0); s.addp['t'].value = 0; s.addp['w'].value = 1. / N
            s.addv.render(moderngl.TRIANGLE_STRIP); c.disable(moderngl.BLEND)
        return s.acc

    def _draw(s, n, U, t, i, bm):
        p = s.prog(n.mat, 'main'); s.setu(p, sh0=0, sh1=1, sh2=2, sh3=3, shD=4, env=11, gobo=12, blendMode=bm, **U); s._mat(p, n.mat, t, i)
        if n.mat.cull: s.ctx.enable(moderngl.CULL_FACE)
        s._vao(n, 'main').render(instances=n.count)
        if n.mat.cull: s.ctx.disable(moderngl.CULL_FACE)

    def _depth(s, k, vp, casters, t, i):
        fb = s.sh[k][1]; fb.use(); fb.clear(depth=1.); s.ctx.enable(moderngl.DEPTH_TEST); s.ctx.disable(moderngl.BLEND); s.ctx.polygon_offset = 1.5, 3.
        for n in casters:
            p = s.prog(n.mat, 'sh'); s.setu(p, VP=vp); s._mat(p, n.mat, t, i); s._vao(n, 'sh').render(instances=n.count)
        s.ctx.polygon_offset = 0, 0

    def _dust(s, d, U, t, r, u, asp):
        """d: dict(pos=f(t)->(n,4) xyz+radius, col=(n,4)|f(t); w=0 lit dust, 1 self-lit ember)"""
        p = s.dustp; P = np.asarray(ev(d['pos'], t), 'f4'); C = np.broadcast_to(np.asarray(ev(d['col'], t), 'f4'), (len(P), 4))
        a = np.hstack([P, C]).astype('f4').tobytes()
        if d.get('buf') is None or d['buf'].size < len(a):
            d['buf'] = s.ctx.buffer(a, dynamic=True); d['vao'] = s.ctx.vertex_array(p, [(s.quad, '2f', 'in_q'), (d['buf'], '4f 4f/i', 'p_s', 'p_c')])
        else: d['buf'].write(a)
        s.setu(p, sh0=0, sh1=1, sh2=2, sh3=3, asp=asp, lens=1., dustE=(0., 0., 0.), **U); d['vao'].render(moderngl.TRIANGLE_STRIP, instances=len(P))
