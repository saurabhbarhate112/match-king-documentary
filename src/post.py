"""Film finish: bloom/halation, AgX tone map, grade, aberration, leaks, transitions, grain."""
import numpy as np, moderngl
from engine import FSV, NOISE

DOWN = """#version 330
uniform sampler2D t; uniform vec2 px; uniform float first; in vec2 uv; out vec4 f;
vec3 g(vec2 o){vec3 c=texture(t,uv+o*px).rgb; if(first>.5) c=c/(1.+max(c.r,max(c.g,c.b))*.04); return c;}
void main(){vec3 a=g(vec2(-2,2))+g(vec2(2,2))+g(vec2(-2,-2))+g(vec2(2,-2));vec3 b=g(vec2(0,2))+g(vec2(-2,0))+g(vec2(2,0))+g(vec2(0,-2));
vec3 c=g(vec2(-1,1))+g(vec2(1,1))+g(vec2(-1,-1))+g(vec2(1,-1));f=vec4(a*.03125+b*.0625+c*.125+g(vec2(0))*.125,1.);}"""
UP = """#version 330
uniform sampler2D t; uniform vec2 px; uniform float w; in vec2 uv; out vec4 f;
void main(){vec3 c=texture(t,uv).rgb*4.;for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1:1,(i&1)==0?-1:1);c+=texture(t,uv+o*px).rgb;c+=2.*texture(t,uv+(i<2?vec2(o.x*(i==0?1.:-1.),0.):vec2(0.,o.y))*px).rgb;}f=vec4(c/16.*w,1.);}"""
GRADE = """#version 330
uniform sampler2D t,b0,b1; uniform vec2 res; uniform float expo,bloom,hal,ca,vig,sat,con,time,leak,smooth_,flash,fade; uniform vec3 lift,gam,gain,shT,hiT,leakC; uniform vec2 leakP; uniform float hazeB;
in vec2 uv; out vec4 f;
""" + NOISE + """
vec3 agx(vec3 v){const mat3 m=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104);
 v=m*max(v,1e-8); v=clamp((log2(v)+12.47393)/(4.026069+12.47393),0.,1.); vec3 x2=v*v,x4=x2*x2;
 v=15.5*x4*x2-40.14*x4*v+31.96*x4-6.868*x2*v+.4298*x2+.1191*v-.00232; return v;}
vec3 agxI(vec3 v){const mat3 m=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116); return m*v;}
vec3 smp(vec2 u){ if(smooth_<=0.) return texture(t,u).rgb; float c=texture(t,u).a; float r=clamp(c*smooth_,0.,.02); vec3 s=texture(t,u).rgb; if(r*res.y<.7) return s; float w=1.;
 for(int i=0;i<8;i++){float a=float(i)*2.39996,q=sqrt((float(i)+.5)/8.)*r; vec2 o=vec2(cos(a)*q*res.y/res.x,sin(a)*q); s+=texture(t,u+o).rgb; w+=1.;} return s/w;}
void main(){ vec2 d=uv-.5; float r2=dot(d*vec2(1.,.72),d*vec2(1.,.72));
 vec2 o=d*r2*ca; vec3 c=vec3(smp(uv+o).r,smp(uv).g,smp(uv-o).b);
 vec3 bl=texture(b0,uv).rgb; vec3 wide=texture(b1,uv).rgb; c+=bl*bloom+wide*vec3(1.,.32,.10)*hal+wide*hazeB;
 float lk=0.; if(leak>0.){vec2 q=(uv-leakP)*vec2(1.,.6); lk=exp(-dot(q,q)*5.)*(.6+.6*fbm(uv*2.+time*.15)); c+=leakC*lk*leak;}
 c*=.66*expo*(1.-vig*smoothstep(.05,.42,r2)); c=c+flash;
 c=agxI(agx(c)); c=clamp(c,0.,1.); c=pow(c,vec3(1.28))*1.05;
 c=pow(c,vec3(1.)/gam)*gain+lift*(1.-c); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,sat);
 c+=shT*(1.-smoothstep(0.,.5,l))+hiT*smoothstep(.45,1.,l); c=mix(c,c*c*(3.-2.*c),con); c=clamp(c*fade,0.,1.); f=vec4(c,1.);}"""
FINAL = """#version 330
uniform sampler2D A,B; uniform int kind; uniform float p,time,grain,asp,bars; uniform vec2 res,dir,weave; uniform vec4 q; in vec2 uv; out vec4 f;
""" + NOISE + """
vec3 a(vec2 u){return texture(A,clamp(u,.001,.999)).rgb;} vec3 b(vec2 u){return texture(B,clamp(u,.001,.999)).rgb;}
vec3 sc(vec3 x,vec3 y){return 1.-(1.-x)*(1.-y);}
void main(){ vec2 u=uv+weave; vec3 c; vec2 s=vec2(uv.x*asp,uv.y);
 if(kind==0) c=a(u);
 else if(kind==1) c=mix(a(u),b(u),smoothstep(0.,1.,p));                     /* dissolve */
 else if(kind==2){                                                          /* burn through from point q.xy */
  float n=fbm(s*3.1+3.)*.75+fbm(s*11.)*.25; float d=length(s-vec2(q.x*asp,q.y))/1.9; float e=mix(-.35,1.35,p)-(d*.9+n*.62-.22);
  vec2 wob=vec2(fbm(s*6.+time)-.5,fbm(s*6.-time+9.)-.5)*.012*smoothstep(-.25,0.,e);
  vec3 A0=a(u+wob); float ch=smoothstep(-.17,-.01,e); A0*=mix(vec3(1.),vec3(.10,.055,.03),ch); A0+=vec3(1.,.28,.04)*pow(smoothstep(-.10,-.005,e),5.)*.55;
  float em=smoothstep(.055,0.,abs(e-.004)); float fl=.6+.8*vn(s*26.+time*7.); vec3 glow=vec3(1.,.46,.10)*em*fl*1.5+vec3(1.,.9,.6)*pow(em,7.)*fl;
  c=mix(A0,b(u)*mix(.25,1.,smoothstep(0.,.12,e)),smoothstep(-.002,.006,e)); c=sc(c,clamp(glow,0.,1.)); }
 else if(kind==3){                                                          /* whip pan along dir */
  float k=p<.5?2.*p*p*p*4.*.5:1.-pow(-2.*p+2.,3.)/2.; float v=sin(p*3.14159)*.16; vec3 z=vec3(0.); float w=0.; for(int i=0;i<24;i++){float j=(float(i)+h21(uv*res+float(i)))/24.-.5; vec2 x=u+dir*(k+j*v*2.); vec2 m=x; bool two=(dir.x!=0.?(x.x>1.||x.x<0.):(x.y>1.||x.y<0.)); z+=two?b(fract(x)):a(x); w+=1.;} c=z/w; }
 else if(kind==4){                                                          /* ink bleed */
  float n=fbm(s*2.4+vec2(0.,time*.05))*.8+fbm(s*8.)*.28; float d=length(s-vec2(q.x*asp,q.y))/1.9; float e=mix(-.45,1.45,p)-(d+n*.75-.30); float m=smoothstep(-.02,.05,e); float edge=smoothstep(-.16,0.,e)*(1.-m);
  c=mix(a(u+vec2(n-.5)*.02*edge)*(1.-edge*.92),b(u),m*smoothstep(.0,.30,e)); }
 else if(kind==5){ float g=smoothstep(.0,.5,p)*(1.-smoothstep(.5,1.,p)); c=mix(a(u),b(u),step(.5,p)); c=sc(c,vec3(1.,.72,.38)*pow(g,1.3)); } /* light flash */
 else if(kind==6){ float z=p<.5?p*p*2.:1.-pow(-2.*p+2.,2.)/2.; vec3 w=vec3(0.); for(int i=0;i<18;i++){float j=(float(i)+h21(uv*res+float(i)))/18.; float k=j*.22*sin(p*3.14159); vec2 x=(uv-q.xy); w+=p<.5?a(q.xy+x*(1.-z*.9-k)):b(q.xy+x*(1.+(1.-z)*.7-k*.6));} c=w/18.; } /* zoom through */
 else if(kind==7){ c=mix(a(u)*(1.-smoothstep(0.,.45,p)),b(u)*smoothstep(.55,1.,p),step(.5,p)); }                                                   /* dip to black */
 else if(kind==8){                                                          /* smoke wipe */
  float n=fbm(vec2(s.x*1.8-time*.25,s.y*1.8-time*.5))*1.0+fbm(s*5.+time*.2)*.3; float e=mix(-.5,1.6,p)-(uv.x*dir.x+uv.y*dir.y)*.7-n*.55; float m=smoothstep(.15,.42,e),sm=smoothstep(0.,.18,e)*(1.-smoothstep(.22,.60,e));
  c=mix(a(u),b(u),m); c=mix(c,vec3(.10,.085,.075)*(.5+n),sm*.9); }
 float l=dot(c,vec3(.3,.6,.1)); vec2 gp=floor(uv*res/ (res.y/1620.)); float g1=h21(gp+fract(time*7.31)*911.),g2=h21(gp*1.7+fract(time*3.77)*577.); float g=(g1+g2-1.); vec2 gq=gp*.5; float gc=vn(gq+fract(time*5.1)*333.)-.5;
 c+=(g*.62+gc*.7)*grain*(.35+1.3*sqrt(clamp(l,0.,1.))*(1.-l*.75));
 if(bars>0.) c*=step(bars,uv.y)*step(uv.y,1.-bars);
 c+=(h21(uv*res+time*61.)-.5)/255.; f=vec4(clamp(c,0.,1.),1.); }"""

DEF = dict(expo=1., bloom=.045, hal=.035, ca=.010, vig=.62, sat=1.30, con=.45, leak=0., smooth_=.14, flash=0., fade=1., lift=(0., 0., 0.), gam=(1., 1., 1.), gain=(1., 1., 1.),
           shT=(-.004, .001, .010), hiT=(.018, .004, -.022), leakC=(1., .35, .08), leakP=(1.05, .7), hazeB=.004)


class Post:
    def __init__(s, eng):
        c = s.ctx = eng.ctx; s.e = eng; w, h = eng.w, eng.h; s.lv = []
        for i in range(1, 9):
            t = c.texture((max(2, w >> i), max(2, h >> i)), 4, dtype='f2'); t.repeat_x = t.repeat_y = False; s.lv.append((t, c.framebuffer([t])))
        s.bufs = []
        for i in range(2):
            t = c.texture((w, h), 4, dtype='f2'); t.repeat_x = t.repeat_y = False; s.bufs.append((t, c.framebuffer([t])))
        s.out = c.texture((w, h), 3, dtype='f1', alignment=1); s.ofb = c.framebuffer([s.out])
        mk = lambda f: (lambda p: (p, c.vertex_array(p, [(eng.quad, '2f', 'in_q')])))(c.program(vertex_shader=FSV, fragment_shader=f))
        s.down, s.up, s.gr, s.fin = mk(DOWN), mk(UP), mk(GRADE), mk(FINAL)

    def _go(s, pv, fbo, **u):
        fbo.use(); s.e.setu(pv[0], **u); pv[1].render(moderngl.TRIANGLE_STRIP)

    def grade(s, acc, slot, t, g):
        c = s.ctx; c.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE); c.disable(moderngl.BLEND); acc.filter = (moderngl.LINEAR, moderngl.LINEAR); acc.repeat_x = acc.repeat_y = False
        src = acc
        for i, (tx, fb) in enumerate(s.lv): src.use(0); s._go(s.down, fb, t=0, px=(1 / src.width, 1 / src.height), first=1. if i == 0 else 0.); src = tx
        c.enable(moderngl.BLEND); c.blend_func = (moderngl.ONE, moderngl.ONE)
        for i in range(len(s.lv) - 1, 0, -1): tx = s.lv[i][0]; tx.use(0); s._go(s.up, s.lv[i - 1][1], t=0, px=(1 / tx.width, 1 / tx.height), w=.9)
        c.disable(moderngl.BLEND); d = {**DEF, **{k: (v(t) if callable(v) else v) for k, v in g.items()}}
        acc.use(0); s.lv[0][0].use(1); s.lv[3][0].use(2); s._go(s.gr, s.bufs[slot][1], t=0, b0=1, b1=2, res=(s.e.w, s.e.h), time=float(t), **d)

    def final(s, t, kind=0, p=0., q=(.5, .5, 0, 0), dir=(1., 0.), grain=.075, bars=0., weave=(0., 0.)):
        s.bufs[0][0].use(0); s.bufs[1][0].use(1)
        s._go(s.fin, s.ofb, A=0, B=1, kind=kind, p=float(p), time=float(t), grain=grain, asp=s.e.w / s.e.h, bars=bars, res=(s.e.w, s.e.h), dir=dir, weave=weave, q=tuple(map(float, q)))
        return np.frombuffer(s.ofb.read(components=3, alignment=1), 'u1').reshape(s.e.h, s.e.w, 3)[::-1]
