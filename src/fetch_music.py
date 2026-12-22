"""fetch CC BY 4.0 music by Scott Buckley from the Internet Archive: fetch_music.py name=identifier ..."""
import sys,json,os,urllib.request,urllib.parse
G=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"documentary-asset-fetch/1.0"}),timeout=100).read()
J="assets/music/meta.json"
for a in sys.argv[1:]:
    n,i=a.split("="); p=f"assets/music/{n}.mp3"
    try:
        m=json.loads(G(f"https://archive.org/metadata/{i}")); F=[f for f in m["files"] if f["name"].lower().endswith(".mp3")]; f=sorted(F,key=lambda f:f.get("source")!="original")[0]
        if not os.path.exists(p): b=G(f"https://archive.org/download/{i}/"+urllib.parse.quote(f["name"])); open(p,"wb").write(b)
        md=m["metadata"]; print(n,md.get("title"),"|",md.get("creator"),"|",md.get("licenseurl"),"|",f.get("length"),os.path.getsize(p)//1024,"KB |",str(md.get("description"))[:260].replace("\n"," "),flush=True)
    except Exception as e: print(n,"ERR",e,flush=True)
