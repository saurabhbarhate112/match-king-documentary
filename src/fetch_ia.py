"""Download the best mid-size mp4 of Internet Archive items; metadata recorded in credits.json"""
import json,sys,urllib.request,urllib.parse,os
out=sys.argv[1]; cj=os.path.join(out,"credits.json"); cr=json.load(open(cj,encoding="utf8")) if os.path.exists(cj) else {}
for a in sys.argv[2:]:
    n,i=a.split("=")
    d=json.load(urllib.request.urlopen("https://archive.org/metadata/"+i,timeout=60)); m=d["metadata"]
    fs=sorted([f for f in d["files"] if f["name"].lower().endswith((".mp4",".mpeg",".mpg",".webm",".mkv"))],key=lambda f:int(f.get("size",0)))
    fs=[f for f in fs if int(f.get("size",0))<350e6] or fs[:1]; f=([x for x in fs if x["name"].endswith(".mp4")] or fs)[-1]
    p=os.path.join(out,n+os.path.splitext(f["name"])[1].lower())
    if not os.path.exists(p): urllib.request.urlretrieve("https://archive.org/download/"+i+"/"+urllib.parse.quote(f["name"]),p)
    cr[n]=dict(file=os.path.basename(p),page="https://archive.org/details/"+i,title=str(m.get("title")),date=str(m.get("date") or m.get("year")),licence=str(m.get("licenseurl") or m.get("rights") or ""),creator=str(m.get("creator","")))
    json.dump(cr,open(cj,"w",encoding="utf8"),ensure_ascii=False,indent=1); print(n,os.path.getsize(p)//2**20,"MB",f.get("height"),cr[n]["title"],cr[n]["licence"],flush=True)
