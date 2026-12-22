import json,sys,urllib.request,urllib.parse
for t in sys.argv[1:]:
    u="https://en.wikipedia.org/w/api.php?action=query&prop=extracts&explaintext=1&format=json&redirects=1&titles="+urllib.parse.quote(t)
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 documentary-research"})))
    for p in d['query']['pages'].values():
        open("wiki_"+t.replace(' ','_')+".txt","w",encoding="utf8").write(p['title']+"\n"+p.get('extract','MISSING'))
