"""verify.py film.mp4 [frames] [t0]: format, timestamps, black/frozen/flashing frames, chunk joins, edit points, loudness"""
import sys,os,json,subprocess,re,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from edit import EDIT
f=sys.argv[1]; want=int(sys.argv[2]) if len(sys.argv)>2 else 3600; t0=float(sys.argv[3]) if len(sys.argv)>3 else 0; bad=[]
def ok(c,m): print(("ok    " if c else "FAIL  ")+m); c or bad.append(m)
P=json.loads(subprocess.run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",f],capture_output=True,text=True,encoding="utf8").stdout); v=[s for s in P["streams"] if s["codec_type"]=="video"][0]; a=[s for s in P["streams"] if s["codec_type"]=="audio"]
print(v["codec_name"],v.get("profile"),v["width"],"x",v["height"],v["r_frame_rate"],v["pix_fmt"],v.get("color_space"),"|",[(s["codec_name"],s["sample_rate"],s["channels"],s.get("duration")) for s in a],"|",round(int(P["format"]["size"])/1e6),"MB",round(int(P["format"]["bit_rate"])/1e6,1),"Mb/s")
if want==3600: ok(v["width"]==3840 and v["height"]==2160,"3840 x 2160"); ok(abs(float(P["format"]["duration"])-120)<.03,f"length {P['format']['duration']} s")
R=float(v["r_frame_rate"].split("/")[0])/float(v["r_frame_rate"].split("/")[1]); ok(R==30,f"{R:g} fps")
T=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","packet=pts_time","-of","csv=p=0",f],capture_output=True,text=True).stdout.replace(",","").split(); T=np.sort(np.array(T,float)); ok(len(T)==want,f"{len(T)} frames"); ok(np.abs(np.diff(T)-1/R).max()<.002,f"even timestamps (largest error {np.abs(np.diff(T)-1/R).max()*1000:.2f} ms)")
w,h=320,180; p=subprocess.Popen(["ffmpeg","-v","error","-i",f,"-vf",f"scale={w}:{h}:flags=area,format=gray","-f","rawvideo","-"],stdout=subprocess.PIPE); F=np.frombuffer(p.stdout.read(),np.uint8).reshape(-1,h,w).astype("f4"); ok(p.wait()==0 and len(F)==want,f"decodes fully ({len(F)} frames)")
L=F.mean((1,2)); D=np.abs(np.diff(F,axis=0)).mean((1,2)); t=lambda i:round(t0+i/R,2); cuts=[e[0]-t0 for e in EDIT]; near=lambda i,d=.5:any(abs(i/R-c)<d for c in cuts)
fr=[t(i+1) for i in np.where((D<.02)&(L[1:]>2.5))[0]]; ok(not fr,f"no frozen frames {fr[:8]}")
bl=[t(i) for i in np.where(L<2.5)[0]]; print("      dark frames (mean < 2.5):",len(bl),(bl[0],bl[-1]) if bl else "")
PLAN=[1.05,64.95,65.62,66.05,67.30,67.42,67.66,67.98,68.30]   # the match strike and the press cameras
PLAN+=[79.98,104.70,104.80,104.87,108.80]   # looked at frame by frame: a bond falls past the lens, rubble crosses it, the camera jolts on the slam
sp=[t(i) for i in range(1,len(F)-1) if not any(-.06<t0+i/R-c<.10 for c in PLAN) and abs(L[i]-(L[i-1]+L[i+1])/2)>9 and (L[i]-L[i-1])*(L[i]-L[i+1])>0 and not near(i)]; ok(not sp,f"no unplanned single-frame flashes {sp}")
j=[(t(k),round(float(D[k-1]/max(np.median(np.r_[D[k-5:k-1],D[k:k+4]]),.3)),1)) for k in range(90,len(F)-5,90) if not near(k,.35)]; b=[x for x in j if x[1]>2.6]; ok(not b,f"chunk joins are seamless ({len(j)} checked) {b}")
if a and want==3600:
    e=subprocess.run(["ffmpeg","-nostats","-i",f,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True,encoding="utf8",errors="replace").stderr; I=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",e)[-1]); K=float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS",e)[-1]); ok(abs(I+14)<.5,f"loudness {I} LUFS"); ok(K<=-.9,f"true peak {K} dBTP")
print("RESULT:","all checks passed" if not bad else bad)
