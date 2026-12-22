import sys,librosa,numpy as np
n,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); x,sr=librosa.load(f"assets/music/{n}.mp3",sr=22050,offset=a,duration=b-a); o=librosa.onset.onset_strength(y=x,sr=sr); bt,bk=librosa.beat.beat_track(onset_envelope=o,sr=sr); T=librosa.frames_to_time(bk,sr=sr)+a; s=o[bk]
r=librosa.feature.rms(y=x)[0]; db=20*np.log10(r+1e-6); t1=[f"{db[int(i*sr/512):int((i+1)*sr/512)].mean():.0f}" for i in range(int(b-a))]
ch=librosa.feature.chroma_stft(y=x,sr=sr).mean(1); print(n,a,b,"bpm",np.round(bt,1),"key",[ "C C# D D# E F F# G G# A A# B".split()[i] for i in np.argsort(-ch)[:4]]); print(" db/s"," ".join(t1)); print(" beats"," ".join(f"{t:.2f}{'*' if v>np.percentile(s,75) else ''}" for t,v in zip(T,s))[:900])
