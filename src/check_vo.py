import torch,torchaudio,glob,librosa
b=torchaudio.pipelines.WAV2VEC2_ASR_BASE_960H; m=b.get_model().eval(); L=b.get_labels()
for f in sorted(glob.glob("assets/vo/*.wav")):
    y,_=librosa.load(f,sr=16000)
    with torch.inference_mode(): e,_=m(torch.tensor(y)[None])
    i=torch.unique_consecutive(e[0].argmax(-1)); print(f[10:-4],"".join(L[k] for k in i if k!=0).replace("|"," "))
