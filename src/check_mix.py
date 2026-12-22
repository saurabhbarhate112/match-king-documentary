"""Is every narration block still understood over music and effects? Compares speech recognition on the final mix with the script (and with the dry voice)."""
import sys,json,re,difflib,torch,torchaudio,librosa,numpy as np; import timeline as TL
b=torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H; m=b.get_model().eval(); L=b.get_labels(); torch.set_num_threads(3)
def go(y):
    with torch.inference_mode(): e,_=m(torch.tensor(np.array(y))[None])
    i=torch.unique_consecutive(e[0].argmax(-1)); return "".join(L[k] for k in i if k!=0).replace("|"," ").lower()
mix,_=librosa.load(sys.argv[1],sr=16000); vo,_=librosa.load("work/stem_vo.wav",sr=16000); r=lambda a,c:difflib.SequenceMatcher(None,a,c,autojunk=False).ratio()
for k,l in TL.W.items():
    if len(sys.argv)>2 and k not in sys.argv[2:]: continue
    a,z=l[0][1]-.15,l[-1][2]+.2; s=slice(int(a*16000),int(z*16000)); d,x=go(vo[s]),go(mix[s]); print(f"{k} mix~dry {r(d,x):.2f} | {x}",flush=True)
