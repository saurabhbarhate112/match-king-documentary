"""join.py <chunk folder> out.mp4 [audio.wav]: joins c00…c39 without re-encoding, adds the mix, checks the result"""
import sys,os,subprocess,json; d,o=sys.argv[1],sys.argv[2]; a=sys.argv[3] if len(sys.argv)>3 else "work/mix.wav"
L=[os.path.abspath(os.path.join(d,f"c{i:02d}.mp4")).replace("\\","/") for i in range(40)]; m=[x for x in L if not os.path.exists(x)]; assert not m,("missing",m)
q=lambda f,*k:json.loads(subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=nb_frames,width,height,r_frame_rate,pix_fmt,profile,level,color_space","-of","json",f],capture_output=True,text=True).stdout)["streams"][0]
for x in L: n=int(q(x)["nb_frames"]); assert n==90,(x,n)
t=os.path.join(d,"list.txt"); open(t,"w").write("".join(f"file '{x}'\n" for x in L))
subprocess.run(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",t,"-i",a,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","320k","-ar","48000","-t","120","-metadata","title=The Match King","-movflags","+faststart",o],check=True); print(q(o),os.path.getsize(o)//2**20,"MB")
