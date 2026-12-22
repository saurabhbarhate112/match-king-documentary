"""Search Wikimedia Commons for files and print title, size, licence, date, url."""
import json,sys,re,urllib.request,urllib.parse,time
from concurrent.futures import ThreadPoolExecutor
def api(**k):
    k.update(format="json"); u="https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(k)
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"documentary-research/1.0"}),timeout=40))
def q(term):
    if term.startswith("Category:"):
        k=dict(generator="categorymembers",gcmtitle=term,gcmtype="file",gcmlimit=60)
    else: k=dict(generator="search",gsrsearch=term,gsrnamespace=6,gsrlimit=25)
    try: d=api(action="query",prop="imageinfo",iiprop="url|size|extmetadata|mime",**k)
    except Exception as e: return f"### {term}: {e}\n"
    o=f"### {term}\n"
    for p in d.get("query",{}).get("pages",{}).values():
        i=p["imageinfo"][0]; m=i.get("extmetadata",{}); g=lambda a:re.sub("<[^>]+>","",m.get(a,{}).get("value",""))[:40].replace("\n"," ")
        o+=f'{p["title"][5:][:95]} | {i["width"]}x{i["height"]} | {i["mime"][-5:]} | {g("LicenseShortName")} | {g("DateTimeOriginal")}\n'
    return o
if 1:
    for t in sys.argv[1:]: print(q(t),flush=True); time.sleep(15)
