import json,urllib.request
k=[l.split("=",1)[1].strip().strip('"') for l in open(".env") if l.startswith("SPEECHIFY")][0]
d=json.load(urllib.request.urlopen(urllib.request.Request("https://api.sws.speechify.com/v1/voices",headers={"Authorization":"Bearer "+k}),timeout=60))
json.dump(d,open("research/voices.json","w"),indent=1); print(len(d))
for v in d:
    if v.get("gender")=="male" and str(v.get("locale","")).startswith("en"):
        ms=[m["name"] for m in v.get("models",[])]; print(v["id"],"|",v.get("locale"),"|",",".join(ms),"|",",".join(v.get("tags") or [])[:190])
