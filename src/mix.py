"""Narration + score + effects -> work/mix.wav (48 kHz stereo, exactly 120 s).  mix.py [out.wav] [--stems]"""
import sys,os,json,subprocess,functools,numpy as np,soundfile as sf,pyloudnorm as pyln; from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly; from scipy.ndimage import maximum_filter1d,uniform_filter1d
import timeline as TL; from edit import *
SR=48000; N=SR*120; ROOT=TL.ROOT; P=lambda *a:os.path.join(ROOT,*a); db=lambda x:10**(x/20)
def dec(f,ss=0,t=None,af=None):
    c=["ffmpeg","-v","error"]+(["-ss",str(ss)] if ss else [])+(["-t",str(t)] if t else [])+["-i",f]+(["-af",af] if af else [])+["-ac","2","-ar",str(SR),"-f","f32le","-"]; return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,"f4").reshape(-1,2).copy()
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,"high",fs=SR,output="sos"),x,axis=0)
    if hi: x=sosfilt(butter(o,hi,"low",fs=SR,output="sos"),x,axis=0)
    return x
def env(x,win=.01):
    n=max(1,int(win*SR)); m=uniform_filter1d((x**2).mean(1) if x.ndim>1 else x**2,n,mode="constant"); return np.sqrt(np.maximum(m,1e-12))
def put(b,x,t):
    i=int(round(t*SR)); a=max(0,-i); x=x[a:]; i=max(i,0); n=min(len(x),N-i)
    if n>0: b[i:i+n]+=x[:n]
def fade(x,a=.005,b=.03):
    n,m=int(a*SR),int(b*SR); x=x.copy()
    if n: x[:n]*=np.linspace(0,1,n)[:,None]**1.5
    if m: x[-m:]*=np.linspace(1,0,min(m,len(x)))[:,None]**1.5
    return x
def pts(L):
    """piecewise dB automation -> linear gain over the film"""
    t=np.arange(N)/SR; return db(np.interp(t,[a for a,_ in L],[b for _,b in L]))
rng=np.random.RandomState(5)
def room(sec,dark=5200,seed=1):
    q=np.random.RandomState(seed); n=int(sec*SR); t=np.arange(n)/SR; h=q.normal(0,1,(n,2))*np.exp(-6.9*t/sec)[:,None]; h=filt(h,180,dark); h[:int(.012*SR)]*=.2; return h/np.sqrt((h**2).sum(0)).mean()
HALL,ROOMY=room(2.8),room(.9,6500,2)
# ------------------------------------------------------------------ narration
vo=np.zeros((N,2))
for b,t in TL.STARTS.items():
    x=dec(P("assets","vo",b+".wav"),af=f"rubberband=tempo={TL.STRETCH}:pitchq=quality:transients=smooth"); put(vo,fade(x,.004,.02),t)
vo=filt(vo,75); vo+=.30*(filt(vo,2600,6800)) ; vo+=.16*filt(vo,None,190)
s_=filt(vo,5200,9500); e=env(s_,.004); vo-=s_*np.clip(1-db(-39)/np.maximum(e,1e-6),0,.72)[:,None]                       # de-ess
e=np.maximum(env(vo,.012),1e-6); g=np.minimum(1,(e/db(-24))**(1/2.6-1)); g=uniform_filter1d(uniform_filter1d(g,int(.015*SR)),int(.015*SR)); vo*=g[:,None]   # 2.6:1 levelling
vo*=db(-15.2-pyln.Meter(SR).integrated_loudness(vo))
ride=lambda P: 10**(np.interp(np.arange(N)/SR,[t for t,_ in P],[d for _,d in P])/20).astype('f4')[:,None]
vo*=ride([(0,0),(98.74,0),(98.80,5),(99.05,5),(99.12,0),(103.78,0),(103.84,3.5),(104.12,3.5),(104.2,0),(120,0)])   # lift two swallowed phrase ends
talk=env(vo,.05)
k=int(.32*SR); act=(talk>db(-42)).astype("f4"); act=uniform_filter1d(act,k); act=np.clip(act*2.2,0,1); act=sosfiltfilt(butter(1,3.2,fs=SR,output="sos"),act)
# ------------------------------------------------------------------ score: (film in, film out, track, source at film in, gain dB, fade in, fade out)
CUES=[(0.0,14.6,"juggernaut",19.55,-1.0,1.6,.7),(13.6,40.3,"catalyst",20.92-.35,-.5,.35,.12),(40.05,57.55,"catalyst",80.92,-2.0,.03,.30),(57.25,69.98,"black_waltz",66.05,.5,.05,.10),(71.0,84.7,"cobalt",4.0,1.5,1.2,1.0),
(87.0,97.2,"passage",41.0,6.0,1.4,1.0),(97.5,113.6,"juggernaut",202.0-14.40,-2.2,.05,1.4),(111.9,116.93,"omega",176.0,-2.8,1.5,.05),(116.7,120.0,"passage",300.0,-3.0,.8,1.0)]
mu=np.zeros((N,2)); met=pyln.Meter(SR)
for a,b,n,s0,g,fi,fo in CUES:
    x=fade(dec(P("assets","music",n+".mp3"),s0,b-a),fi,fo); y=x*db(-20-met.integrated_loudness(dec(P("assets","music",n+".mp3"),s0+(b-a)*.35,(b-a)*.6)))*db(g); put(mu,y,a)
tail=np.zeros((N,2)); put(tail,mu[int(116.0*SR):int(116.93*SR)].copy(),116.0); cut2=np.zeros((N,2)); put(cut2,mu[int(69.0*SR):int(69.98*SR)].copy(),69.0)
wet=lambda x,h:np.stack([fftconvolve(x[:,c],h[:,c])[:N] for c in(0,1)],1)
r=wet(tail+cut2,HALL); mask=np.zeros(N); mask[int(116.88*SR):]=1; mask[int(69.9*SR):int(74*SR)]=1; mu+=.55*r*mask[:,None]
AUTO=[(0,-3),(1.0,-1),(5.7,0),(12.0,1),(12.7,4.5),(13.9,3),(14.5,0),(28.2,1.5),(39.7,2.5),(40.1,3),(48.7,3),(57.2,2),(57.6,2.5),(64.1,3),(69.0,3.5),(70,3),(71,0),(81,1),(84.4,-1),(87,0),(97,0),(97.5,1.5),(99.5,2),(105,3),(111.9,4),(112.3,3),(115.5,4.5),(116.9,5),(117.2,-1),(120,-3)]
mu*=pts(AUTO)[:,None]; mid=filt(mu,900,4200); mu=mu-mid*(.42*act)[:,None]; mu*=db(-7.8*act)[:,None]
# ------------------------------------------------------------------ effects
@functools.lru_cache(None)
def raw(n): x=dec(P("assets","sfx",n+".mp3")); return x*min(db(22),db(-12)/env(x,.03).max())   # never lift a quiet recording so far that its noise floor shows
fx=np.zeros((N,2)); snd=np.zeros((N,2)); bed=np.zeros((N,2)); LOG=[]
def hit(t,n,g=0,rate=1.,pan=0.,rv=.15,al="pk",ss=0.,ln=None,lo=None,hi=None,fi=.003,fo=.08,rev=False,bus=None):
    """place effect n so its loudest moment (al=pk) or first sound (al=on) falls on film time t"""
    x=raw(n)[int(ss*SR):]; x=x[:int(ln*SR*rate)] if ln else x
    if rev: x=x[::-1]
    if rate!=1: m=int(len(x)/rate); i=np.linspace(0,len(x)-1,m); x=np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    e=env(x,.012); o=e.argmax() if al=="pk" else int(np.argmax(e>e.max()*.12)) if al=="on" else 0; x=filt(fade(x,fi,min(fo,len(x)/SR/2)),lo,hi)*db(g); l,r_=min(1,1-pan),min(1,1+pan); x=x*np.array([l,r_]); put(fx if bus is None else bus,x,t-o/SR); put(snd,x*rv,t-o/SR); LOG.append((round(t,2),n,g))
def bedd(a,b,n,g,ss=0,fi=.5,fo=.5,lo=None,hi=None,rate=1.):
    x=raw(n)[int(ss*SR):]; L=int((b-a)*SR); y=np.concatenate([x]*(L//max(1,len(x))+1))[:L]; put(bed,filt(fade(y,fi,fo),lo,hi)*db(g),a); LOG.append((a,n,g))
W=0
for (t,s,kd,ln,p) in EDIT[1:]:
    W+=1; r_=1+.10*((W*37)%7-3)/3; pn=.35*(-1)**W
    if kd==WHIP: hit(t,["wh_quick","wh_fast","wh_air","wh_movie"][W%4],-5,r_,pn,.12)
    elif kd==ZOOM: hit(t,["wh_deep","wh_movie"][W%2],-4,.92*r_,0,.2)
    elif kd==BURN: hit(t,["fire_woosh","fire_soft"][W%2],-5,r_,pn*.6,.15); hit(t+.1,"fire_big",-13,1.1,0,.1,ln=1.4,fo=.7)
    elif kd==FLASH: hit(t,"wh_fast",-7,1.05,0,.2); hit(t,"im_heart",-9,1.0,0,.25)
    elif kd==INK: hit(t,"wh_slow",-9,1.1,0,.3,hi=3200)
    elif kd==SMOKE: hit(t,"wh_windy",-8,.95,pn,.2)
    elif kd==DIP: hit(t+.02,"im_heart",-8,.85,0,.4,hi=900)
    elif kd==DIS and ln>.45: hit(t,"wh_long",-15,.8,pn,.3,hi=2600)
H=hit; B=bedd
B(0,2.2,"wind_deep",-15,4,.6,.6); H(.52,"match_light",0,1,.15,.12,al="on",ln=1.3,hi=6500); H(1.06,"fire_ign",1,1.05,.1,.15); H(1.06,"im_heart",-7,.9,0,.4)
for i,t in enumerate((2.11,2.27,2.42)): H(t+.05,"fire_wh",-9,1.05+.09*i,-.4+.4*i,.15)
H(2.98,"fire_soft",-5,.9,0,.2); B(1.8,8.0,"fire_camp",-13,1,.4,1.); H(4.96,"im_heart",-5,.8,0,.45); H(4.9,"fire_woosh",-12,.9,-.4)
B(5.9,8.0,"crowd_talk",-25,2,.6,.4,hi=1800); H(6.97,"door_ind",-22,.8,.3,.4)
for t,g in((8.22,-3),(8.74,-2),(9.10,-3)): H(t,"drum_deep",g-2,1.0,0,.25); H(t,"metal_bar",g-13,.7,.2,.2)
for i in range(7): H(8.35+i*.13,"bag_drop",-14,.9+.05*(i%3),(-1)**i*.5,.1)
H(11.16,"fire_ign",-3,.9,0,.25); H(11.20,"im_waves",-6,.9,0,.4); H(11.9,"rise_trailer",-9,1.15,0,.1,fo=.02)
H(12.62,"wood_scrap",-15,1.1,-.2,.1); H(12.72,"im_epic",-1,1.0,0,.35); H(12.72,"wood_hit",-3,.8,0,.2)
for t in(14.02,14.34): H(t,"pap_slide",-7,1.05,-.2 if t<14.1 else .3,.08)
H(15.0,"metal_plate",-13,.8,.4,.12); H(15.25,"metal_bar",-15,1.,.5,.12); H(16.35,"pen",-15,1,.2,.05); H(16.75,"pen",-16,1.1,.3,.05)
for i,t in enumerate((17.35,17.62,17.98,18.42,18.86,19.30,19.74,20.12)): H(t,["steel_hit","hammer","metal_plate"][i%3],-9 if i%3 else -11,.85+.06*(i%4),(-1)**i*.45,.35)
B(17.1,20.6,"wind_winter",-19,1,.3,.6); H(17.62,"im_heart",-9,1.1); H(19.1,"rise_trailer",-17,.8,0,.2)
B(20.6,23.3,"hum",-24,2,.5,.3,hi=1400); H(21.55,"wood_creak",-10,.8,-.3,.3); H(22.68,"pap_crumple",-12,1.1,.2,.1,ln=1.); H(23.2,"wood_hit",-1,.75,0,.2); H(23.2,"im_heart",-5,1.0,0,.3)
for i,t in enumerate((23.55,23.95,24.35,24.72,25.02,25.27)): H(t,"wood_domino",-7-(i%2)*2,.9+.05*i,-.5+.2*i,.18,ln=.9,ss=.4,fo=.3); H(t,"wood_hit",-12,.8+.05*i,-.4+.16*i,.2)
for i in range(9): H(26.25+i*.13,"pap_turn",-10,.9+.03*i,(-1)**i*.6,.08)
H(27.59,"im_big",-6,1.1,0,.3); H(27.59,"wood_hit",-6,.7,0,.3)
H(28.86,"gear2",-4,1.1,.25,.15); B(28.8,30.4,"hum",-26,6,.1,.4,lo=90); H(29.51,"im_heart",-8,.85,0,.4)
B(30.2,33.7,"wind_scary",-14,8,.5,.7); H(31.18,"war_far",-9,.9,.2,.5,hi=2400,fo=1.); H(31.42,"im_afar",-5,.9,0,.4); H(31.66,"war_dist",-15,.8,-.5,.5,hi=1800)
H(32.72,"door_prison",-7,.75,0,.3); H(32.74,"im_heart",-6,.8,0,.4); H(33.05,"coin_flut",-8,1,.2,.25)
H(34.86,"pap_slide",-10,.9,.2,.1); B(33.6,35.5,"clock_pend",-24,2,.2,.2); H(35.5,"pap_storm",-3,1.05,0,.12,ln=2.0,fo=.7); H(36.23,"drum_deep",-3,.9,0,.3); B(35.3,37.3,"pap_move",-9,0,.1,.3,)
H(37.5,"pap_big",-9,.9,-.2); H(37.75,"sign",-7,1.15,.2,.05,al="on",ln=1.0,fo=.2)
IGN=[40.61,42.02,43.02,44.19,46.72]
for i,t in enumerate(IGN): H(t+.05,"fire_wh",-3,.95+.07*i,(.2,.25,.1,-.35,-.1)[i],.2); H(t,"im_heart",-5,.8+.05*i,0,.35)
B(40.0,48.8,"fire_crack",-14,0,.5,.8,hi=5200)
for t in(44.79,45.40): H(t,"drum_deep",-3,.95,0,.3)
for t in(47.33,47.69): H(t,"drum_deep",-2,.85,0,.3)
H(45.72,"im_waves",-9,1.,0,.3); H(48.6,"rise_trailer",-12,1.,0,.2); B(48.8,51.2,"wind_int",-17,3,.4,.4); H(50.29,"im_waves",-6,.8,0,.5); H(49.77,"collapse",-20,.6,0,.5,hi=700)
B(51.0,54.9,"clock_pend",-19,10,.3,.2); H(52.2,"wood_hit",-13,.9,.1,.1); H(53.67,"gear2",-3,1.35,.2,.2); H(53.70,"pap_slice",-6,.7,.2,.2)
H(54.86,"ring_old",-6,1,0,.2,al="on",ln=1.9,fo=.25); H(56.21,"im_big",-7,.85,0,.4)
B(57.2,59.0,"clap_conf",-13,.6,.3,.4,hi=5200);
for i,t in enumerate((59.12,59.28,59.42,59.70,60.2,60.54,60.78,60.98,61.15,61.4)): H(t,["coin_clink","coin_bag","coins","coin_handle"][i%4],-9,.9+.05*(i%5),(-1)**i*.5,.12)
H(59.42,"im_epic",-7,1.05,0,.25); H(59.78,"drum_deep",-5,1.); H(61.9,"pap_storm",-7,1.1,0,.12,ln=2.3,fo=.8); H(63.28,"bag_drop",-4,.8,0,.2)
for i,t in enumerate((64.95,65.62,66.05,67.42,67.66,67.98,68.30)): H(t,["cam_vint","cam_old"][i%2],[-6,-8,-5,-15,-9,-7,-9][i],[1.,.92,1.06,.96,1.04,.9,1.][i],[-.5,.45,-.2,.3,-.4,.5,-.1][i],.18,al="on")   # one press camera per flash
H(64.37,"wood_hit",-8,.9,0,.2); B(64.3,66.6,"clock_close",-10,1.0,.1,.15); H(64.82,"im_heart",-7,.9,0,.35); H(67.40,"im_blow",-3,.85,0,.2); H(67.42,"im_whoosh",-6,1.);
H(68.62,"pap_crinkle",-9,1.2,.2,.08,al="on",ln=.5); H(69.12,"pap_slice",-1,.6,.2,.12); H(69.14,"pap_crumple",-8,1.3,.2,.1,ln=.8); H(69.55,"rise_trailer",-9,1.3,0,.1,fo=.01)
H(70.13,"im_big",3,.95,0,.35); H(70.16,"collapse",0,.95,0,.25,fo=1.2,ln=3.2); H(70.15,"glass_hit",-7,.9,0,.3); B(69.6,71.9,"riot",-10,6,.15,.8,hi=4200); H(70.3,"thun_mid",-12,.9,0,.3,ln=5,fo=2.)
H(71.7,"pap_storm",-10,.8,0,.25,rev=True,ln=2.2); H(72.62,"coin_flut",-3,.9,0,.35); B(71.4,73.4,"wind_winter",-14,3,.5,.6)
B(73.1,77.5,"clock_pend",-13,20,.5,.3); B(73.1,81.2,"wind_int",-20,8,.6,.6); H(76.3,"pap_slide",-13,.8,.3,.08); H(76.42,"metal_plate",-20,1.4,.3,.1)
for t,n,g in((77.66,"scribble",-4),(78.05,"sign",-5),(78.75,"scribble",-6)): H(t,n,g,1.,.15,.05,al="on",ln=.85,fo=.15)
q=np.random.RandomState(2)
for i,t in enumerate(np.sort(79.30+q.uniform(0,1.25,11))): H(t+.12,["pap_quick","pap_turn","pap_scroll","pap_big"][i%4],-9,.85+.04*(i%6),(-1)**i*.5,.08)
H(80.3,"im_epic",-7,.9,0,.35); H(80.95,"swell",-15,1.4,0,.2,ln=2.,rev=True,fo=.02)
H(81.62,"door_lock",-3,.8,.1,.35,al="on",ln=1.5); H(82.42,"gear",0,.6,0,.45); H(82.44,"im_echo",-3,.8,0,.5); H(83.0,"door_ind",-6,.5,.2,.5); H(83.2,"tunnel",-20,1,0,.3,al="s",ln=2.,fo=.8,fi=.4); H(84.1,"wh_tunnel",-9,.7,0,.4,ln=3.,fo=1.2)
B(84.2,87.0,"wind_int",-15,14,.6,.4); H(85.93,"im_heart",-9,.62,0,.8,hi=500); H(86.35,"wood_creak",-22,.7,.4,.6)
H(87.36,"im_heart",-3,.75,0,.6); B(88.3,95.2,"rain_loop",-7,4,.4,.8,hi=5000); B(88.4,89.9,"wind_int",-19,3,.3,.3); H(89.2,"thun_deep",-14,.8,.3,.4,hi=900,ln=7,fo=3)
for i,t in enumerate((90.0,90.5,91.0,91.5,92.0,92.5,93.0)): H(t,"tick",-1-i*.7,1.0-.03*(i%2),.1,.35,hi=4500)
H(90.52,"gong",-11,.8,.3,.5,al="on",fo=2.); H(92.3,"wood_creak",-12,.75,-.3,.5); H(93.76,"im_heart",-1,.62,0,.8); H(93.78,"im_waves",-10,.7,0,.6); H(94.35,"door_creak",-14,.8,.2,.5)
B(95.0,96.1,"fire_crack",-10,2,.2,.04,hi=5200); H(96.03,"wh_air",-13,1.7,.3,.2,hi=5000); H(96.05,"im_heart",-4,.55,0,.9)
H(98.0,"wood_creak",-10,.8,-.2,.2); H(98.70,"wood_hit",-6,.6,0,.3,hi=1800); H(98.70,"im_heart",-5,.8,0,.3)
for i,t in enumerate((98.80,99.20)): H(t,"pap_big",[-5,-7][i],[1.,.92][i],.2-.3*i,.08,hi=6500)   # one per page
for i in range(16): H(99.78+i*.072,["bag_drop","wood_hit","pap_slide"][i%3],-12+.25*i,.9+.03*i,(-1)**i*.4,.12)
H(100.90,"rise_trailer",-7,1.3,0,.1,fo=.02); H(100.92,"metal_plate",-5,.6,0,.35); H(101.02,"im_epic",1,.95,0,.35)
for t in(101.47,101.87): H(t,"drum_deep",-3,1.); 
B(101.5,103.4,"pap_move",-12,1,.3,.3); H(102.31,"coins",-6,1.,.2,.2); H(103.5,"wood_scrap",-6,.7,0,.3); H(104.05,"collapse",-6,1.0,0,.3,ln=2.4,fo=1.); H(104.1,"pap_storm",-8,1.,0,.15,ln=2.,fo=.8)
for i,t in enumerate((103.95,104.08,104.2,104.33,104.5)): H(t,"bag_drop",-6,.8+.05*i,(-1)**i*.5,.12)
H(104.85,"im_big",2,.9,0,.4); H(104.85,"im_bomb",-6,1.,0,.3,ln=3.,fo=1.4)
for i,t in enumerate((105.95,106.25,106.55)): H(t,"news_fall",-3,.95+.05*i,(-.4,0,.4)[i],.1); H(t,"drum_deep",-7,1.05)
B(106.3,108.1,"fire_big",-7,.2,.4,.3); H(107.2,"fire_soft",-8,.9,.3,.2)
H(108.35,"wood_scrap",-8,.8,0,.3); H(108.76,"im_big",1,.95,0,.4,hi=2500); H(108.78,"wood_pile",-4,.7,0,.35); H(108.76,"metal_plate",-9,.6,.2,.3)
B(109.4,111.1,"crowd_talk",-15,9,.3,.2,hi=3600); H(110.9,"pap_storm",-14,1.2,0,.1,ln=.8); H(111.04,"wood_hit",2,.62,.3,.35); H(111.04,"wood_pile",-9,.8,.3,.3); H(111.04,"im_epic",-1,.9,0,.4,hi=3000)
H(112.82,"fire_ign",-2,.95,0,.25); H(113.5,"fire_soft",-6,.85,-.4,.25); H(114.15,"fire_wh",-7,.8,.4,.3); H(114.9,"fire_big",-7,.8,0,.25,ln=2.2,fo=1.); B(112.7,116.0,"fire_big",-13,1,.8,.6)
B(115.5,116.93,"fire_crack",-7,3,.3,.03,hi=5200); H(116.93,"wh_air",-9,1.6,-.2,.25,hi=5200); H(116.95,"im_heart",-2,.55,0,1.); B(117.0,120,"wind_deep",-19,10,.8,1.2); H(118.66,"im_waves",-9,.72,0,.8,fo=1.)
fx+=.9*wet(snd,HALL)*.5+.35*wet(snd,ROOMY)*.5; fx*=db(-3.0*act)[:,None]; bed*=db(-3.5*act)[:,None]
m_=filt(fx,500,4500); fx=fx-m_*(.50*act)[:,None]; m_=filt(bed,500,4500); bed=bed-m_*(.40*act)[:,None]; fx=filt(fx,28);   # pocket for the voice
fx*=pts([(0,0),(12.6,0),(12.7,1.5),(13.9,0),(69.95,0),(70.08,5),(71.0,3),(72,0),(100.8,0),(100.98,3.5),(101.6,0),(104.7,0),(104.8,4.5),(105.6,0),(108.6,0),(108.72,4.5),(109.5,0),(110.95,0),(111.0,3),(111.8,0),(116.9,1.5),(120,1.5)])[:,None]   # the big moments
fxg=db(-4.5); bedg=db(-3.)
# short gaps of near silence make the reveals land
for a,b,d in((69.93,70.10,-9),(85.2,85.9,-6),(95.95,96.02,-6),(104.62,104.82,-10),(111.93,112.05,-4)): i,j=int(a*SR),int(b*SR); g=np.ones(N); g[i:j]=db(d); g=sosfiltfilt(butter(1,14,fs=SR,output="sos"),g); mu*=g[:,None]; bed*=g[:,None]
bed=.22*np.tanh(bed/.22); fx=.95*np.tanh(fx/.95)   # tame single crackles and stacked hits
fx*=ride([(0,0),(98.62,0),(98.68,-10),(99.04,-10),(99.12,0),(103.72,0),(103.78,-7),(104.10,-7),(104.22,0),(120,0)])   # and hold the effects until just after them
mix=vo+mu+fx*fxg+bed*bedg
# ------------------------------------------------------------------ master
low=filt(mix,None,120); side=(low[:,:1]-low[:,1:])/2; mix[:,0:1]-=side; mix[:,1:]+=side                                   # mono bass
e=np.maximum(env(mix,.03),1e-6); g=np.minimum(1,(e/db(-13))**(1/1.4-1)); g=sosfiltfilt(butter(1,6,fs=SR,output="sos"),g); mix*=g[:,None]                # glue
def limit(x,ceil=db(-1.4)):
    up=resample_poly(x,4,1,axis=0); pk=np.abs(up).max(1).reshape(-1,4).max(1); w=int(.004*SR);
    g=np.minimum(1,ceil/np.maximum(maximum_filter1d(pk,2*w+1),1e-9)); return x*uniform_filter1d(g,w)[:,None]
for _ in range(3): mix=limit(mix*db(-14.0-met.integrated_loudness(mix)))
mix[-int(.12*SR):]*=np.linspace(1,0,int(.12*SR))[:,None]
out=next((a for a in sys.argv[1:] if a.endswith(".wav")),P("work","mix.wav")); sf.write(out,mix.astype("f4"),SR,subtype="PCM_24")
if "--stems" in sys.argv: [sf.write(P("work",f"stem_{n}.wav"),x.astype("f4"),SR,subtype="PCM_24") for n,x in dict(vo=vo,music=mu,fx=fx*fxg+bed*bedg).items()]
tp=20*np.log10(np.abs(resample_poly(mix,4,1,axis=0)).max()); print(f"LUFS {met.integrated_loudness(mix):.2f}  true peak {tp:.2f} dBTP  length {len(mix)/SR:.3f}s  effects {len(LOG)}")
D=lambda x:[f"{20*np.log10(np.sqrt((x[i*2*SR:(i+1)*2*SR]**2).mean())+1e-6):.0f}" for i in range(60)]; print("t/2s  vo   ", *D(vo)); print("music ", *D(mu)); print("fx    ", *D(fx*fxg+bed*bedg)); print("mix   ", *D(mix))
