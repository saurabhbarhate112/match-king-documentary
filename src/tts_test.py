import json,urllib.request,base64,sys,concurrent.futures as cf,os
k=[l.split("=",1)[1].strip().strip('"') for l in open(".env") if l.startswith("SPEECHIFY")][0]
T="Ivar Kreuger was a Swedish engineer who cut his teeth on New York skyscrapers. Back home, his family's match factories were struggling. So he bought their rivals, one by one... until every match in Sweden was his."
def go(v,m="simba-3.5"):
    r=urllib.request.Request("https://api.sws.speechify.com/v1/audio/speech",data=json.dumps(dict(input=T,voice_id=v,model=m,audio_format="wav",language="en-GB")).encode(),headers={"Authorization":"Bearer "+k,"Content-Type":"application/json"})
    try: d=json.load(urllib.request.urlopen(r,timeout=120))
    except urllib.error.HTTPError as e: return v,m,e.code,e.read()[:200]
    open(f"work/tts_{v}_{m}.wav","wb").write(base64.b64decode(d["audio_data"])); json.dump(d.get("speech_marks"),open(f"work/tts_{v}_{m}.json","w"))
    return v,m,"ok",d.get("billable_characters_count")
with cf.ThreadPoolExecutor(2) as ex:
    for r in ex.map(lambda a:go(*a),[("alec",),("hamish",),("benjamin",),("hugh_32",),("alec","simba-3.2")]): print(r)
