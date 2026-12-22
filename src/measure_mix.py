import soundfile as sf,numpy as np,sys
x,sr=sf.read(sys.argv[1]); m=x.mean(1); f=lambda t,d=.25:float(round(20*np.log10(np.sqrt((x[int(t*sr):int((t+d)*sr)]**2).mean())+1e-9),1))
print("hits",{t:f(t) for t in(12.72,27.6,59.42,70.13,101.02,104.86,108.76,111.05,116.95)}); print("quiet",{t:f(t) for t in(85.0,86.8,96.8,111.9,117.9,119.8)})
for a in(57.4,59.0,67.3,90.0): S=np.abs(np.fft.rfft(m[int(a*sr):int((a+1.4)*sr)]*np.hanning(int(1.4*sr)))); fr=np.fft.rfftfreq(int(1.4*sr),1/sr); b=(fr>2500)&(fr<9000); print("tone",a,round(20*np.log10(S[b].max()/np.median(S[b])),1),"dB at",round(fr[b][S[b].argmax()]),"Hz")
d=np.abs(np.diff(m)); k=np.argsort(-d)[:400]; T=[]; [T.append(round(i/sr,2)) for i in k if all(abs(i/sr-t)>.1 for t in T)]; print("largest jumps",round(float(d.max()),3),T[:8])
