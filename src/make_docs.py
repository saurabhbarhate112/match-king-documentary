"""Writes docs/NARRATION.md and docs/STORYBOARD.md from the real timeline and edit list; with a video path it also makes docs/storyboard.jpg."""
import json,os,sys; import timeline as TL; from edit import *
R=TL.ROOT; TN=["cut","dissolve","burn-through","whip pan","ink bleed","light flash","zoom-through","dip to black","smoke wipe"]; f=lambda t:f"{int(t//60)}:{t%60:05.2f}"
D=dict(
s01=("A match is dragged along the striker and explodes into flame","macro, tracking with the match head","strike scrape, ignition"),
s02=("A field of matches in the dark; three out of every four catch fire","low push between the matches","fire swells on “three out of every four”"),
s03=("Kreuger's face appears out of the dark, lit by a single match","slow push, relief portrait lit by a real moving light","low boom on “one man”"),
s04=("Kreuger towers over two parliaments; ministers queue at his feet","slow rise against a burning sky","crowd murmur"),
s05=("$250,000,000 slams down in gold in front of walls of cash","whip in, then drift","three hits on “quarter / billion / dollars”"),
s06=("The number burns away to nothing","hold with drift","ignition on “never existed”"),
s07=("Title: a matchbox labelled THE MATCH KING slides shut","top-light, settle","title hit, score opens"),
s08=("His studio portrait on steel-frame blueprints; name in brass type","crane from photo to name","prints slap down"),
s09a=("1906 film of New York steelworkers, running through a projector gate","film rolls into frame","steel hammering"),
s09b=("A skyscraper frame assembles itself beam by beam","orbit and climb","riveting rhythm"),
s10=("A real 1912 match-company share; the engraved chimneys smoke, then stop; Kreuger's signature, wax seal","macro tracking over the engraving, whip to the signature","hum dies, stamp"),
s11=("Rival brands topple like dominoes (original period labels)","tracking beside the fall","dominoes"),
s12=("A wall of rival labels flips to one brand behind Kreuger","pull-back","flutter, final hit"),
s13=("Europe on a table; a lamp snaps on over it","high drift","lamp click"),
s14=("1918: the ruins of Ypres in layers, barbed wire, ash","lateral multiplane move","far artillery"),
s15=("A parliament's lights go out; one coin spins down and falls","low locked drift, rack focus","breaker, coin"),
s16=("Kreuger at his desk, lamp, smoke and cash","slow push","room tone"),
s17=("A storm of banknotes builds into stacks","camera pushed back by the notes","paper storm, four hits"),
s18=("The monopoly contract; the key clause is underlined, wax seal stamped","macro along the lines of type","pen, seal impact"),
s19=("Poland, Greece, Hungary: a match is struck on each country","one continuous flight over the map","one ignition per country"),
s20=("France ignites: $75,000,000","low over the map","ignition, number hits"),
s21=("Germany ignites: $125,000,000; Europe is glowing","pull up","ignition, number hits"),
s22=("The Match Palace in Stockholm, through its own columns","multiplane tracking","wind, deep hit"),
s23=("The telephone. The camera follows its cord to a cut end","one unbroken move from phone to frayed wire","clock, snip"),
s24=("The phone rings anyway; Mussolini looms in red","slow push","vintage ring, dark hit"),
s25=("Investors in a cinema, watching 1924 Stockholm high life","wide, projector flicker","applause"),
s26=("20% in gold among growing towers of coin","rise with the coins","coins on every word"),
s27=("New investors' money whirls round the table and back to Kreuger","orbit","paper whirl"),
s28=("Wall calendar: Monday 28 October; later the page is torn to Tuesday 29","push; tear past the lens","ticking; page tear"),
s29=("The real TIME cover, 28 October 1929","slam and push","press hit"),
s30=("The market line crashes through Wall Street's crowd (Oct 1929 photograph)","shake on impact","biggest hit, crowd panic"),
s31=("The money is sucked away; one coin is left on the table","drop to table level","wind, coin"),
s32=("Night in the palace; window shadows, one lamp","slow push","clock, cold air"),
s33=("A pen is lifted from the desk","macro, focus on the nib","small metal touch"),
s34=("A minister's signature is forged; bonds rain down: $100,000,000","macro on the nib, then crane up","scratching pen, paper, hit"),
s35=("The vault door turns, opens; three auditors in silhouette","locked symmetrical push","lock, bolt, door"),
s36=("The vault is empty: one burnt match on the floor","crane down with the light","near silence"),
s37=("12 March 1932 on a French calendar, blind shadows","slow push","one heartbeat"),
s38=("Paris in the rain (press photograph, March 1932)","dolly past the street lamp","rain, far thunder"),
s39=("The bankers' table: a pocket watch","over the watch, up to the waiting figures","ticks"),
s40=("An empty armchair in a shaft of light","slow arc","floor creak"),
s41=("The door of No. 5 (press photograph, March 1932)","accelerating push into the dark","very low hit on “dead”"),
s42=("His farewell letter; the match burns out","drift from letter to flame","breath, then silence"),
s43=("The ledgers are opened","crane into turning pages","cover, pages"),
s44=("A tower of cash rises: $300,000,000","climb with the tower","stacking, title hit"),
s45=("The tower collapses: $40,000,000","fall with the debris","collapse, pause, hit"),
s46=("The world's front pages arrive and burn","drift","papers land, fire"),
s47=("Prime Minister Ekman, a cut-out, falls flat before parliament","low lateral move, impact shake","slam"),
s48=("Congress; the Securities Act of 1933 lands and the gavel falls","crane down from chamber to desk","gavel"),
s49=("From one match in Sweden, all Europe is drawn in flame","long pull-up","fire spreading, score swells"),
s50=("Kreuger by the last match. On “dark” it goes out","almost still","music cut dead; smoke in silence"),
s51=("THE MATCH KING, 1880 – 1932","drift","last low note"))
PICK=dict(s34=78.93,s42=95.60,s43=99.07,s45=105.40,s47=108.40)   # more telling moments for the picture sheet
SCR=json.load(open(os.path.join(R,"src","script.json"),encoding="utf8")); txt=lambda b:" ".join(w for w,_,_ in TL.W[b])
SEC=[("Hook",0,13.95),("Protagonist and stakes",13.95,40.02),("Escalation",40.02,81.18),("Climax and revelation",81.18,112.14),("Conclusion",112.14,120)]
def narr():
    o=["# Narration script","","Voice: Speechify, English (UK), 1.06× speed. Times are where each block starts and ends in the finished film.",""]
    for n,a,b in SEC:
        o+=[f"## {n} ({f(a)}–{f(b)})",""]
        for k,t in TL.STARTS.items():
            if a-.01<=t<b: o+=[f"**{f(t)} – {f(TL.W[k][-1][2])}**  {txt(k)}",""]
    return "\n".join(o)
def board():
    o=["# Storyboard","",f"{len(EDIT)} edits, {len({e[1] for e in EDIT})} separate sets. Frames: [storyboard.jpg](storyboard.jpg).","","| # | Time | Shot | On screen | Camera | Sound | In via | Narration |","|--|--|--|--|--|--|--|--|"]
    for i,(t,s,k,l,p) in enumerate(EDIT):
        z=EDIT[i+1][0] if i+1<len(EDIT) else 120; w=" ".join(a for L in TL.W.values() for a,b,e in L if t<=b<z); d=D[s]; o.append(f"| {i+1} | {f(t)}–{f(z)} | {s} | {d[0]} | {d[1]} | {d[2]} | {TN[k] if i else 'black'} | {w or '—'} |")
    return "\n".join(o)+"\n"
open(os.path.join(R,"docs","NARRATION.md"),"w",encoding="utf8").write(narr()); open(os.path.join(R,"docs","STORYBOARD.md"),"w",encoding="utf8").write(board()); print("docs written",len(EDIT),"edits")
if len(sys.argv)>1:
    import cv2,numpy as np; c=cv2.VideoCapture(sys.argv[1]); fps=c.get(5); T=[]
    for i,(t,s,k,l,p) in enumerate(EDIT):
        z=EDIT[i+1][0] if i+1<len(EDIT) else 120; q=PICK.get(s,t+.62*(z-t)); c.set(1,int(q*fps)); ok,im=c.read(); im=cv2.resize(im,(640,360),interpolation=cv2.INTER_AREA); cv2.rectangle(im,(0,332),(640,360),(0,0,0),-1); cv2.putText(im,f"{i+1:02d}  {f(q)}  {s}",(8,352),0,.55,(235,235,235),1,cv2.LINE_AA); T.append(im)
    while len(T)%5: T.append(np.zeros_like(T[0]))
    cv2.imwrite(os.path.join(R,"docs","storyboard.jpg"),np.vstack([np.hstack(T[i:i+5]) for i in range(0,len(T),5)]),[1,86])
