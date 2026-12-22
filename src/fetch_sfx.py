"""list Mixkit sound effects by tag -> research/mixkit.json {id:{t,d,tags}}; fetch_sfx.py list tag... | get name=id ..."""
import sys,re,json,os,time,urllib.request,html
UA={"User-Agent":"Mozilla/5.0 (documentary asset fetch)"}; J="research/mixkit.json"; D=json.load(open(J,encoding="utf8")) if os.path.exists(J) else {}
get=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60).read()
if sys.argv[1]=="list":
    for tag in sys.argv[2:]:
        try: h=get(f"https://mixkit.co/free-sound-effects/{tag}/").decode("utf8","replace")
        except Exception as e: print(tag,e); continue
        n=0
        for m in re.finditer(r'data-audio-player-item-id-value="(\d+)"(.*?)(?=data-audio-player-item-id-value|\Z)',h,re.S):
            i,b=m.group(1),m.group(2); t=re.search(r'item-grid-card__title[^>]*>\s*(.*?)\s*<',b,re.S) or re.search(r'<h2[^>]*>\s*(.*?)\s*<',b,re.S); d=re.search(r'(\d+:\d\d)',b); n+=1
            e=D.setdefault(i,dict(t=html.unescape(t.group(1)) if t else "?",d=d.group(1) if d else "?",tags=[])); tag in e["tags"] or e["tags"].append(tag)
        print(tag,n,flush=True); time.sleep(1.5)
    json.dump(D,open(J,"w",encoding="utf8"),ensure_ascii=False,indent=0)
else:
    for a in sys.argv[2:]:
        n,i=a.split("="); p=f"assets/sfx/{n}.mp3"
        if os.path.exists(p): continue
        for u in (f"https://assets.mixkit.co/active_storage/sfx/{i}/{i}-preview.mp3",f"https://assets.mixkit.co/sfx/preview/mixkit-{i}.mp3"):
            try: open(p,"wb").write(get(u)); print(n,i,D.get(i,{}).get("t"),os.path.getsize(p)//1024,"KB",flush=True); break
            except Exception as e: print(n,i,e)
        time.sleep(.4)
