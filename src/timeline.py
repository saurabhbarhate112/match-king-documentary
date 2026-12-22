"""Places narration blocks on the 120 s timeline (after a 1.06x stretch) and exposes word times."""
import json,os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); STRETCH=1.06; FPS=30; DUR=120.0
STARTS=dict(H1=1.55,H2=5.85,A1=13.95,A2=28.35,B1=40.05,B2=48.85,B3=57.45,B4=64.30,B5=71.45,C1=81.35,C2=87.00,C3=97.45,C4=105.85,D1=112.45,D2=116.0)
W={}
for b in STARTS:
    p=os.path.join(ROOT,"assets","vo",b+".json")
    if os.path.exists(p): W[b]=[(w["w"],STARTS[b]+w["s"]/STRETCH,STARTS[b]+w["e"]/STRETCH) for w in json.load(open(p,encoding="utf8"))]
def w(block,word,n=0,end=False):
    k=[x for x in W[block] if x[0].lower().strip(".,:'\"").startswith(word.lower())]; return k[n][2 if end else 1]
if __name__=="__main__":
    for b,l in W.items(): print(b," ".join(f"{a}@{s:.2f}" for a,s,e in l),f"|end {l[-1][2]:.2f}")
