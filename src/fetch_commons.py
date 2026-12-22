"""Download originals from Wikimedia Commons, with licence metadata recorded in credits.json.
usage: fetch_commons.py OUTDIR localname=File title.ext [...]   (sequential, polite)"""
import json,sys,re,os,time,urllib.request,urllib.parse
UA={"User-Agent":"documentary-asset-fetch/1.0 (educational film)"}
out=sys.argv[1]; cj=os.path.join(out,"credits.json"); cr=json.load(open(cj,encoding="utf8")) if os.path.exists(cj) else {}
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=120).read()
        except Exception as e:
            print("  retry",e,flush=True); time.sleep(60*(k+1))
    raise SystemExit("failed "+u)
for a in sys.argv[2:]:
    n,t=a.split("=",1); ext=os.path.splitext(t)[1].lower(); p=os.path.join(out,n+ext)
    if os.path.exists(p) and n in cr: continue
    w=""
    if "@" in t: t,w=t.split("@"); ext=os.path.splitext(t)[1].lower(); p=os.path.join(out,n+(".jpg" if ext in(".tif",".tiff") else ext))
    q=dict(action="query",format="json",titles="File:"+t,prop="imageinfo",iiprop="url|size|extmetadata")
    if w: q["iiurlwidth"]=w
    d=json.loads(get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(q)))
    pg=list(d["query"]["pages"].values())[0]
    if "imageinfo" not in pg: print("MISSING",t); continue
    i=pg["imageinfo"][0]; m=i["extmetadata"]; g=lambda k:re.sub("<[^>]+>","",m.get(k,{}).get("value","")).strip()
    u=i["url"]
    std=[x for x in (3840,1920,1280,960) if x<i["width"]]
    if not w and std: w=str(std[0])
    if w:
        time.sleep(3); q["iiurlwidth"]=w or "3840"; u=list(json.loads(get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(q)))["query"]["pages"].values())[0]["imageinfo"][0]["thumburl"]
    b=get(u); open(p,"wb").write(b)
    cr[n]=dict(file=os.path.basename(p),title=t,page=i["descriptionurl"],artist=g("Artist")[:200],date=g("DateTimeOriginal")[:60],licence=g("LicenseShortName"),credit=g("Credit")[:200],desc=g("ImageDescription")[:300])
    json.dump(cr,open(cj,"w",encoding="utf8"),ensure_ascii=False,indent=1); print(n,len(b)//1024,"KB",i["width"],i["height"],g("LicenseShortName"),flush=True); time.sleep(20)
