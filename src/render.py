"""render frames [a,b) of the film to H.264.  render.py out.mp4 a b [-w 3840 -n 48 -step 1 -crf 16 -sh 2048 -preset medium]"""
import sys,time,subprocess,os; from engine import *; from post import Post; import shots,edit,math
def main():
    a=sys.argv[1:]; o=dict(w=3840,n=48,step=1,crf=16,sh=2048,preset='medium',grain=.042)
    while any(x[0]=='-' and x[1:] in o for x in a): i=[x[0]=='-' and x[1:] in o for x in a].index(True); k=a[i][1:]; o[k]=type(o[k])(a[i+1]); a=a[:i]+a[i+2:]
    out,f0,f1=a[0],int(a[1]),int(a[2]); W,H=o['w'],o['w']*9//16; e=Engine(W,H,o['sh']); P=Post(e); print(e.rend,W,H,'N',o['n'],flush=True)
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(30//o['step']),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset',o['preset'],'-crf',str(o['crf']),'-profile:v','high','-maxrate','70M','-bufsize','140M','-g','30','-keyint_min','30','-sc_threshold','0','-bf','2','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-video_track_timescale','30000','-movflags','+faststart',out],stdin=subprocess.PIPE)
    live={}; T0=time.time(); last=None
    for f in range(f0,f1,o['step']):
        t=f/30.; A,B,kind,p,pr=edit.at(t); need={x for x in(A,B) if x}
        if set(live)-need and need-set(live): live={k:v for k,v in live.items() if k in need}; e.free()
        for x in need:
            if x not in live: live[x]=shots.S[x]()
        t0=time.time()
        for slot,x in enumerate((A,B)):
            if x: s=live[x]; P.grade(e.render(s,t,o['n']),slot,t,s.grade)
        j=(math.sin(t*3.1)+math.sin(t*7.7))*.00012; im=P.final(t,kind,p,q=(*pr.get('q',(.5,.5)),0,0),dir=pr.get('dir',(1.,0.)),grain=o['grain'],weave=(j,j*.7)); B_=np.ascontiguousarray(im); h=hash(B_[::7].tobytes())
        if h==last and B_.mean()>3: ff.kill(); sys.exit(f'FATAL frame {f} identical to the previous one: GL context lost?')
        last=h; ff.stdin.write(B_.tobytes())
        if f%10==0 or time.time()-t0>90: print(f'{f} {A}{"+"+B if B else ""} {time.time()-t0:.1f}s  total {time.time()-T0:.0f}s',flush=True)
    ff.stdin.close(); sys.exit(ff.wait())
if __name__=='__main__': main()
