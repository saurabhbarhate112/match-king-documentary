"""Narration: one Speechify request per script block -> assets/vo/<id>.wav + word marks."""
import json,urllib.request,base64,sys,concurrent.futures as cf
k=[l.split("=",1)[1].strip().strip('"') for l in open(".env") if l.startswith("SPEECHIFY")][0]
S=json.load(open("src/script.json",encoding="utf8")); only=sys.argv[1:]
def leaves(n):
    if not n: return []
    ch=n.get("chunks"); return [w for c in ch for w in leaves(c)] if ch else [n]
def go(b):
    i,t=b; t=t.replace('Kreuger','Krooger')  # phonetic respelling: KROO-ger
    r=urllib.request.Request("https://api.sws.speechify.com/v1/audio/speech",data=json.dumps(dict(input=t,voice_id=S["voice"],model=S["model"],audio_format="wav",language="en-GB")).encode(),headers={"Authorization":"Bearer "+k,"Content-Type":"application/json"})
    d=json.load(urllib.request.urlopen(r,timeout=120)); open(f"assets/vo/{i}.wav","wb").write(base64.b64decode(d["audio_data"]))
    w=[dict(w=x.get("value").replace("Krooger","Kreuger"),s=x["start_time"]/1000,e=x["end_time"]/1000) for x in leaves(d["speech_marks"]) if x.get("value")]
    json.dump(w,open(f"assets/vo/{i}.json","w",encoding="utf8"),ensure_ascii=False,indent=0); return i,round(w[-1]["e"],2),len(w)
with cf.ThreadPoolExecutor(2) as ex:
    for r in ex.map(go,[b for b in S["blocks"] if not only or b[0] in only]): print(*r)
