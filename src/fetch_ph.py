"""Poly Haven (CC0): textures -> assets/tex/<id>_{diff,nor,arm}.jpg ; models -> assets/models/<id>/"""
import json,sys,os,urllib.request
UA={"User-Agent":"documentary-asset-fetch/1.0"}
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
kind,res=sys.argv[1],sys.argv[2]
for i in sys.argv[3:]:
    try:
        f=json.loads(g("https://api.polyhaven.com/files/"+i))
        if kind=="tex":
            for a,b in (("Diffuse","diff"),("nor_gl","nor"),("arm","arm")):
                if a in f:
                    p=f"assets/tex/{i}_{b}.jpg"
                    if not os.path.exists(p): open(p,"wb").write(g(f[a][res]["jpg"]["url"]))
        elif kind=="hdri":
            p=f"assets/tex/{i}.hdr"; os.path.exists(p) or open(p,"wb").write(g(f["hdri"][res]["hdr"]["url"]))
        else:
            m=f["gltf"][res]["gltf"]; d=f"assets/models/{i}"; os.makedirs(d,exist_ok=True); open(f"{d}/{i}.gltf","wb").write(g(m["url"]))
            for n,v in m["include"].items():
                p=os.path.join(d,n); os.makedirs(os.path.dirname(p),exist_ok=True); os.path.exists(p) or open(p,"wb").write(g(v["url"]))
        print("ok",i,flush=True)
    except Exception as e: print("ERR",i,repr(e)[:100],flush=True)
