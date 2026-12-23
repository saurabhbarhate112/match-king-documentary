"""Period documents drawn from scratch (PIL/OpenCV). Headlines and figures follow the sources in docs/SOURCES.md.
Newspapers, bonds and contracts are RECREATIONS, not scans."""
import sys,os,math,random,json,numpy as np,cv2
from PIL import Image,ImageChops,ImageDraw,ImageFont,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F=lambda n,s:ImageFont.truetype(os.path.join(R,"assets/fonts",n),int(s)); O=lambda n:os.path.join(R,"assets/papers",n)
OS,OB,OI="OldStandard-Regular.ttf","OldStandard-Bold.ttf","OldStandard-Italic.ttf"
def noise(w,h,s,seed,oct=4):
    r=np.random.RandomState(seed); o=np.zeros((h,w),'f4'); a=1.
    for k in range(oct): g=r.rand(max(2,int(h/s*2**k)+2),max(2,int(w/s*2**k)+2)).astype('f4'); o+=a*cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC); a*=.5
    o-=o.min(); return o/o.max()
def paper(w,h,col=(226,212,180),seed=0,stain=.18,fiber=.05):
    c=np.ones((h,w,3),'f4')*np.array(col,'f4'); n=noise(w,h,700,seed); f=np.random.RandomState(seed+1).normal(0,1,(h,w)).astype('f4'); f=cv2.GaussianBlur(f,(0,0),1.1)*2.2+cv2.GaussianBlur(f,(0,0),3)*3
    yy,xx=np.mgrid[0:h,0:w].astype('f4'); e=np.minimum(np.minimum(xx,w-xx),np.minimum(yy,h-yy))/min(w,h); ed=np.exp(-e*16)*.30
    m=1-stain*(n**2)-ed*(.4+n)+f*fiber*.35; c*=m[...,None]; c[...,1]*=(1-.16*ed-.05*n); c[...,2]*=(1-.42*ed-.12*n); return Image.fromarray(c.clip(0,255).astype('u1'))
def ink(im,layer,col=(28,24,22),wear=.35,seed=3):
    """print a greyscale layer (255 = ink) with letterpress wear"""
    a=np.asarray(layer).astype('f4')/255; h,w=a.shape; n=noise(w,h,9,seed,2); a*=1-wear*(n>.72)*.6-wear*.22*n; b=np.asarray(im).astype('f4'); return Image.fromarray((b*(1-a[...,None])+np.array(col,'f4')*a[...,None]).clip(0,255).astype('u1'))
def fit(d,t,f,W,s):
    while d.textlength(t,font=F(f,s))>W: s-=2
    return F(f,s)
def ctext(d,y,t,f,s,W,x0=0,fill=255,maxw=None,track=0):
    ft=fit(d,t,f,maxw or W*.94,s) if not track else F(f,s)
    if track: tw=sum(d.textlength(c,font=ft)+track for c in t)-track; x=x0+(W-tw)/2; [ (d.text((x+sum(d.textlength(q,font=ft)+track for q in t[:i]),y),c,font=ft,fill=fill)) for i,c in enumerate(t)]
    else: d.text((x0+(W-d.textlength(t,font=ft))/2,y),t,font=ft,fill=fill)
    return y+max(ft.size*1.14,ft.getbbox(t)[3]+ft.size*.10)
def column(d,x,y,w,h,txt,s=26,seed=0,f=OS,lead=1.17,start=0):
    ft=F(f,s); ws=txt.split(); i=start%len(ws); Y=y; first=True
    while Y+s*lead<y+h:
        l=[]; ind=s*1.2 if first else 0; first=False; end=False
        while d.textlength(" ".join(l+[ws[i%len(ws)]]),font=ft)<w-ind:
            q=ws[i%len(ws)]; i+=1; l.append(q.replace("¶",""));
            if "¶" in q: end=True; break
        if not l: i+=1; continue
        tw=sum(d.textlength(q,font=ft) for q in l); gap=(w-ind-tw)/max(1,len(l)-1) if not end else s*.28; X=x+ind
        for q in l: d.text((X,Y),q,font=ft,fill=235); X+=d.textlength(q,font=ft)+gap
        Y+=s*lead; first=end
    return i
EN="PARIS.—Ivar Kreuger, the Swedish industrialist known around the world as the Match King, was found dead to-day in his apartment in the Avenue Victor Emmanuel III.¶ He had arrived from New York the day before aboard the liner Ile de France and was expected at a conference of bankers at the Hôtel du Rhin at eleven o'clock. When he failed to appear, his associates telephoned the apartment.¶ Mr. Kreuger was fifty-two years of age. The companies under his control produce as many as three-quarters of the world's matches, and hold monopolies granted by governments in return for loans.¶ News of the death was withheld until the exchanges had closed for the week. Stockholm received the report with disbelief, and crowds gathered before the bulletin boards.¶ His enterprises include iron ore, wood pulp, telephones and banks.¶"
CR="NEW YORK.—Stock prices virtually collapsed yesterday, swept downward with gigantic losses in the most disastrous trading day in the market's history.¶ Sales on the New York Stock Exchange reached 16,410,030 shares, a total never before approached. The ticker ran hours behind the trading on the floor, and thousands waited in the streets without knowing whether they were ruined.¶ Bankers conferred through the afternoon in an effort to steady the market, but offerings came in blocks for which there were no buyers at any price.¶ Crowds filled Broad Street and Wall Street until long after the closing gong.¶"
FR="PARIS.—M. Ivar Kreuger, le financier suédois que le monde entier appelait le roi des allumettes, a été trouvé mort hier dans son appartement de l'avenue Victor-Emmanuel III.¶ Il était arrivé la veille de New-York à bord du paquebot Ile de France. Ses collaborateurs l'attendaient à onze heures à l'hôtel du Rhin, place Vendôme.¶ M. Kreuger était âgé de cinquante-deux ans. Il avait prêté en 1927 soixante-quinze millions de dollars à l'État français.¶ La nouvelle ne fut rendue publique qu'après la clôture des Bourses.¶"
SV="PARIS.—Ingenjör Ivar Kreuger har avlidit i sin bostad i Paris vid femtiotvå års ålder. Dödsbudet nådde Stockholm på lördagens eftermiddag och väckte den största bestörtning.¶ Kreuger hade dagen förut anlänt från New York och väntades till en konferens på Hôtel du Rhin klockan elva på förmiddagen.¶ Han var född i Kalmar den 2 mars 1880. Under hans ledning blev Svenska Tändsticksaktiebolaget världens ledande tillverkare av tändstickor.¶ Riksdagen sammankallades under natten.¶"
def news(name,mast,sub,heads,photo,txt,seed,mfont="UnifrakturCook-Bold.ttf",cap="",col=(224,210,178)):
    W,H=2000,2700; L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L); m=70; y=ctext(d,46,mast,mfont,210,W,maxw=W*.86)+6
    d.line((m,y,W-m,y),fill=255,width=5); y+=12; ft=F(OS,34); d.text((m,y),sub[0],font=ft,fill=235); d.text(((W-d.textlength(sub[1],font=ft))/2,y),sub[1],font=ft,fill=235); d.text((W-m-d.textlength(sub[2],font=ft),y),sub[2],font=ft,fill=235); y+=50; d.line((m,y,W-m,y),fill=255,width=3); d.line((m,y+7,W-m,y+7),fill=255,width=2); y+=26
    for t,f,s in heads: y=ctext(d,y,t,f,s,W,maxw=W-2*m)+4
    d.line((W/2-160,y+8,W/2+160,y+8),fill=255,width=3); y+=34; nc=5; g=26; cw=(W-2*m-(nc-1)*g)/nc; im=paper(W,H,col,seed)
    pi=None; ph=0
    if photo:
        p=Image.open(os.path.join(R,photo[0])).convert("L"); b=photo[1]; p=p.crop((int(b[0]*p.width),int(b[1]*p.height),int(b[2]*p.width),int(b[3]*p.height))); pw=int(cw*3+g*2); ph=int(pw*p.height/p.width); p=p.resize((pw,ph),Image.LANCZOS)
        a=np.asarray(p).astype('f4')/255; a=np.clip((a-a.mean())*1.25+.52,0,1); yy,xx=np.mgrid[0:ph,0:pw]; u,v=(xx+yy)*.7071/6.2,(xx-yy)*.7071/6.2; sc=(np.cos(u*6.2832)*np.cos(v*6.2832)+1)/2; ht=1/(1+np.exp(-((1-a)-sc*.86-.04)*7)); pi=Image.fromarray((ht*235).astype('u1')); L.paste(pi,(int(m+cw+g),int(y)))
        d.text((m+cw+g+8,y+ph+8),cap,font=F(OI,30),fill=235); ph+=62
    i=seed*7
    for c in range(nc):
        x=m+c*(cw+g); yy=y+(ph if pi is not None and 1<=c<=3 else 0); i=column(d,x,yy,cw,H-m-yy,txt,27,start=i)
        if c<nc-1 and not(pi is not None and c in(1,2)): d.line((x+cw+g/2,yy,x+cw+g/2,H-m),fill=190,width=2)
        elif c<nc-1: d.line((x+cw+g/2,yy+6,x+cw+g/2,H-m),fill=190,width=2)
    ink(im,L,(30,26,24),.42,seed).save(O(name),quality=93)
def guil(L,cx,cy,rx,ry,n,k,amp,rot=0,th=1,v=200,turns=1,lob=1.):
    t=np.linspace(0,2*np.pi*turns,2400)
    for i in range(n):
        r=1-amp*(.5+.5*np.sin(k*t+2*np.pi*i/n)); r2=1-amp*lob*(.5+.5*np.cos(k*t*.5+2*np.pi*i/n)); p=np.stack([cx+rx*r*np.cos(t+rot),cy+ry*r2*np.sin(t+rot)],1); cv2.polylines(L,[(p*16).astype('i4')],True,int(v),th,cv2.LINE_AA,4)
def wave(L,x0,y0,x1,y1,w,n,per,v=200,th=1):
    ln=math.hypot(x1-x0,y1-y0); t=np.linspace(0,1,int(ln/2)); dx,dy=(x1-x0)/ln,(y1-y0)/ln; k=round(ln/per)
    for i in range(n):
        for s in(1,-1): o=w*.5*np.sin(t*k*2*np.pi*(1+(i%3)*.5)+i*2*np.pi/n)*s*(.55+.45*np.cos(t*k*np.pi+i)); p=np.stack([x0+dx*ln*t-dy*o,y0+dy*ln*t+dx*o],1); cv2.polylines(L,[(p*16).astype('i4')],False,int(v),th,cv2.LINE_AA,4)
def frame(L,W,H,m,w,n=7,per=150,v=205):
    a=m+w/2
    for p in((a,a,W-a,a),(a,H-a,W-a,H-a),(a,a,a,H-a),(W-a,a,W-a,H-a)): wave(L,*p,w,n,per,v)
    for q in(m,m+w): cv2.rectangle(L,(int(q),int(q)),(int(W-q),int(H-q)),225,3,cv2.LINE_AA)
    for x in(a,W-a):
        for y in(a,H-a): cv2.circle(L,(int(x),int(y)),int(w*.82),0,-1); guil(L,x,y,w*.8,w*.8,9,12,.42,v=220); cv2.circle(L,(int(x),int(y)),int(w*.82),230,3,cv2.LINE_AA)
def bond():
    W,H=2600,1840; G=np.zeros((H,W),'u1'); frame(G,W,H,60,150,8,170); guil(G,W/2,H*.52,760,560,26,10,.55,v=62); guil(G,W/2,H*.52,520,380,18,14,.6,v=70); guil(G,W/2,300,300,150,14,18,.35,v=120)
    im=ink(paper(W,H,(232,224,200),21,.12),Image.fromarray(G),(38,84,66),.12,4); L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L)
    ctext(d,215,"KINGDOM OF ITALY","AbrilFatface-Regular.ttf",168,W); ctext(d,425,"MONOPOLIO DEI FIAMMIFERI  ·  GOVERNMENT GUARANTEED BOND",OB,50,W); ctext(d,520,"£500,000","AbrilFatface-Regular.ttf",330,W)
    ctext(d,905,"FIVE HUNDRED THOUSAND POUNDS STERLING",OB,70,W); y=1030
    for t in("The Royal Italian Government hereby promises to pay to the bearer of this bond the sum of","Five Hundred Thousand Pounds Sterling, together with interest thereon, in accordance with","the terms and conditions printed on the reverse hereof, at Rome, London and Stockholm."): y=ctext(d,y,t,OI,50,W)+4
    for x,t in((560,"Il Ministro delle Finanze"),(1640,"Il Direttore Generale")): d.line((x-80,1500,x+500,1500),fill=230,width=3); d.text((x+20,1512),t,font=F(OI,46),fill=230)
    im=ink(im,L,(26,34,32),.15,5); S=Image.new("L",(W,H),0); d=ImageDraw.Draw(S)
    for x,t in((1040,"No. 0017"),): d.text((x,1235),t,font=F("SpecialElite-Regular.ttf",70),fill=240)
    im=ink(im,S,(150,30,24),.2,6); im.save(O("bond.jpg"),quality=94)
    for n,t,f,s in(("sig_boselli","G. Boselli","HerrVonMuellerhoff-Regular.ttf",330),("sig_mosconi","A. Mosconi","HerrVonMuellerhoff-Regular.ttf",330)):
        q=Image.new("L",(1100,420),0); ImageDraw.Draw(q).text((70,20),t,font=F(f,s),fill=255); q.save(O(n+".png"))
def note():
    W,H=1800,820; out=[]
    for k,(c1,c2,t,s) in enumerate((((40,70,52),(228,226,204),"100","ONE HUNDRED"),((92,44,30),(232,220,194),"1000","ONE THOUSAND"),((36,52,92),(224,224,214),"500","FIVE HUNDRED"))):
        G=np.zeros((H,W),'u1'); frame(G,W,H,26,84,7,110); guil(G,W*.5,H*.5,300,270,22,9,.5,v=150); guil(G,W*.2,H*.5,170,170,14,16,.4,v=170); guil(G,W*.8,H*.5,170,170,14,16,.4,v=170); guil(G,W/2,H/2,820,360,16,7,.3,v=46)
        im=ink(paper(W,H,c2,40+k,.12),Image.fromarray(G),c1,.1,8); L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L); ctext(d,118,"GOLD CERTIFICATE" if k==1 else "TREASURY CREDIT NOTE","AbrilFatface-Regular.ttf",84,W)
        for x in(.2,.8): ft=F("AbrilFatface-Regular.ttf",150 if k!=1 else 118); d.text((W*x-d.textlength(t,font=ft)/2,H*.5-90),t,font=ft,fill=250)
        ctext(d,630,s+" DOLLARS",OB,66,W); im=ink(im,L,tuple(int(v*.45) for v in c1),.1,9)
        p=Image.open(os.path.join(R,"assets/photos/ivar_1920.jpg")).convert("L").crop((330,60,1330,1360)).resize((300,390)); a=np.asarray(p).astype('f4')/255; yy,xx=np.mgrid[0:390,0:300]; ln=(np.sin(yy*1.9+np.sin(xx*.05)*2)+1)/2; e=1/(1+np.exp(-((1-a)*1.2-ln*.8-.02)*7)); r=((xx-150)/145.)**2+((yy-195)/190.)**2; e*=(r<1); La=Image.new("L",(W,H),0); La.paste(Image.fromarray((e*240).astype('u1')),(W//2-150,H//2-190)); b=np.asarray(im).copy(); q=b[H//2-190:H//2+200,W//2-150:W//2+150]; q[r<1]=np.array(c2)*.97; im=ink(Image.fromarray(b),La,tuple(int(v*.5) for v in c1),.05,10); out.append(im)
    A=Image.new("RGB",(W,H*3)); [A.paste(o,(0,H*i)) for i,o in enumerate(out)]; A.save(O("notes.jpg"),quality=93)
def contract():
    W,H=2000,2700; im=paper(W,H,(236,228,206),51,.14); L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L); ctext(d,190,"LOAN AGREEMENT","AbrilFatface-Regular.ttf",190,W); ctext(d,420,"and Grant of Monopoly",OI,92,W); d.line((300,560,W-300,560),fill=255,width=4); d.line((300,572,W-300,572),fill=255,width=2); im=ink(im,L,(24,22,22),.2,11)
    T=Image.new("L",(W,H),0); d=ImageDraw.Draw(T); ft=F("SpecialElite-Regular.ttf",56); y=660; r=random.Random(3)
    for l in("BETWEEN  the Government of the Republic,","hereinafter called the STATE,","AND  Kreuger & Toll, of Stockholm, Sweden,","hereinafter called the LENDER.","","1.  The LENDER shall advance to the STATE","    a loan of SEVENTY-FIVE MILLION DOLLARS","    ( $75,000,000 ), in gold.","","2.  In consideration of this loan the STATE","    grants to the LENDER the sole and","    EXCLUSIVE RIGHT to manufacture and sell","    every match within its territory.","","3.  This monopoly shall remain in force","    until the loan has been repaid in full."):
        x=230
        for c in l: d.text((x,y+r.uniform(-1.6,1.6)),c,font=ft,fill=int(r.uniform(175,250))); x+=d.textlength("0",font=ft)*1.0
        y+=84
    d2=ImageDraw.Draw(L2:=Image.new("L",(W,H),0))
    for x,t in((240,"For the State"),(1160,"For the Lender")): d2.line((x,2330,x+600,2330),fill=230,width=3); d2.text((x+10,2345),t,font=F(OI,52),fill=230)
    im=ink(ink(im,T,(34,30,44),.25,12),L2,(24,22,22),.2,13); im.save(O("contract.jpg"),quality=94)
def ledger():
    W,H=2000,2700
    for k in range(2):
        im=paper(W,H,(230,222,196),61+k,.16); L=np.zeros((H,W),'u1')
        for y in range(330,H-120,74): cv2.line(L,(90,y),(W-90,y),120,2,cv2.LINE_AA)
        im=ink(im,Image.fromarray(L),(70,110,150),.1,14); L=np.zeros((H,W),'u1')
        for x in(250,1130,1475,1820): cv2.line(L,(x,190),(x,H-120),190,3,cv2.LINE_AA)
        cv2.line(L,(90,300),(W-90,300),230,5); cv2.line(L,(90,312),(W-90,312),200,2); im=ink(im,Image.fromarray(L),(170,50,44),.1,15); T=Image.new("L",(W,H),0); d=ImageDraw.Draw(T); d.text((270,120),("Kassakonto  —  Cash" if k==0 else "Tillgångar  —  Assets"),font=F("Italianno-Regular.ttf",170),fill=240); r=random.Random(5+k); ft=F("Italianno-Regular.ttf",104)
        items=["Continental Investment","Garanta, Amsterdam","International Match","Svenska Tändsticks","Italian Govt. bonds","Deposits, Berlin","Union de Banques","Kreuger & Toll","L. M. Ericsson","Boliden Gruv","Transfer to Paris","Dividend account"]
        for i,y in enumerate(range(330,H-200,74)):
            d.text((110,y-22),str(1+i),font=ft,fill=200); d.text((275,y-22),items[(i*5+k*3)%12],font=ft,fill=235)
            for x in(1455,1800): d.text((x,y-16),f"{r.randint(1,99)} {r.randint(0,999):03d} {r.randint(0,999):03d}",font=F("Italianno-Regular.ttf",88),fill=235,anchor="ra")
        ink(im,T,(26,30,66),.15,16).save(O(f"ledger{k}.jpg"),quality=93)
def pen_I(T,x,y,h):
    """a handwritten capital I with a bar at the top and the foot: the script font's own I reads as a J"""
    k=4; L=Image.new("L",(int(h*1.3)*k,int(h*1.3)*k),0); d=ImageDraw.Draw(L); o=h*.15
    def stroke(P,w0,w1):   # cubic stroke whose width swells from w0 to w1 and back
        for i in range(401):
            a=i/400; c=[(1-a)**3*P[0][j]+3*(1-a)**2*a*P[1][j]+3*(1-a)*a*a*P[2][j]+a**3*P[3][j] for j in(0,1)]; r=h*(w0+(w1-w0)*math.sin(math.pi*a)**1.2)*k/2; X,Y=(c[0]*h+o)*k,(c[1]*h+o)*k; d.ellipse((X-r,Y-r,X+r,Y+r),fill=240)
    stroke([(.52,.05),(.44,.36),(.33,.66),(.24,.97)],.030,.075); stroke([(.24,.12),(.38,.02),(.62,.09),(.84,.00)],.022,.045); stroke([(-.04,1.01),(.12,.92),(.32,1.03),(.56,.93)],.022,.045)
    L=L.resize((L.width//k,L.height//k),Image.LANCZOS); T.paste(ImageChops.lighter(T.crop((x,y,x+L.width,y+L.height)),L),(x,y))
def letter():
    W,H=1900,2400; im=paper(W,H,(234,226,206),71,.12); L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L); ctext(d,150,"5, AVENUE VICTOR EMMANUEL III",OS,52,W,track=9); ctext(d,225,"PARIS",OS,44,W,track=14); im=ink(im,L,(60,52,50),.2,17); T=Image.new("L",(W,H),0); d=ImageDraw.Draw(T); y=520
    for l in("I have made such a mess of things","that I believe this to be the most","satisfactory solution for everybody","concerned."): d.text((180,y),l,font=F("Italianno-Regular.ttf",170),fill=240); y+=220
    d.text((1050,y+240),"Goodbye now and thanks.",font=F("Italianno-Regular.ttf",120),fill=230); pen_I(T,1306,y+433,113); d.text((1395,y+400),". K.",font=F("Italianno-Regular.ttf",200),fill=240); ink(im,T,(24,28,62),.12,18).save(O("letter.jpg"),quality=94)
def act():
    W,H=2000,2700; im=paper(W,H,(234,228,210),81,.10); L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L); ctext(d,150,"[PUBLIC—No. 22—73d CONGRESS]",OS,60,W); ctext(d,300,"SECURITIES ACT","AbrilFatface-Regular.ttf",220,W); ctext(d,540,"OF 1933","AbrilFatface-Regular.ttf",220,W); ctext(d,830,"AN ACT",OB,110,W); d.line((800,985,1200,985),fill=255,width=4)
    column(d,190,1060,W-380,1500,"To provide full and fair disclosure of the character of securities sold in interstate and foreign commerce and through the mails, and to prevent frauds in the sale thereof, and for other purposes.¶ Be it enacted by the Senate and House of Representatives of the United States of America in Congress assembled, That this title may be cited as the Securities Act of 1933.¶ It shall be unlawful for any person, directly or indirectly, to make use of any means or instruments of transportation or communication in interstate commerce or of the mails to sell such security unless a registration statement is in effect.¶",62,lead=1.24); ink(im,L,(26,24,24),.2,19).save(O("act.jpg"),quality=94)
def label():
    W,H=2200,1480; im=paper(W,H,(238,216,160),91,.16); G=np.zeros((H,W),'u1'); cv2.rectangle(G,(50,50),(W-50,H-50),255,-1); cv2.rectangle(G,(92,92),(W-92,H-92),0,16); cv2.rectangle(G,(130,130),(W-130,H-130),0,5); cv2.ellipse(G,(W//2,H//2+40),(890,500),0,0,360,0,-1); im=ink(im,Image.fromarray(G),(168,30,20),.3,20)
    K=Image.new("L",(W,H),0); d=ImageDraw.Draw(K); a=np.zeros((H,W),'u1'); cv2.ellipse(a,(W//2,H//2+40),(872,482),0,0,360,255,7,cv2.LINE_AA); cv2.ellipse(a,(W//2,H//2+40),(850,460),0,0,360,255,3,cv2.LINE_AA)
    for i in range(72):
        t=i/72*2*np.pi; c,s=np.cos(t),np.sin(t); p=(W/2+c*620,H/2+40+s*330); q=(W/2+c*838,H/2+40+s*448)
        if abs(s)<.42 and abs(c)>.5: continue
        cv2.line(a,tuple(int(v*16) for v in p),tuple(int(v*16) for v in q),150,3,cv2.LINE_AA,4)
    K=Image.fromarray(np.maximum(np.asarray(K),a)); d=ImageDraw.Draw(K); cx=W/2
    d.polygon([(cx-170,470),(cx-205,300),(cx-105,385),(cx-52,268),(cx,372),(cx+52,268),(cx+105,385),(cx+205,300),(cx+170,470)],fill=255); d.rectangle((cx-170,486,cx+170,512),fill=255); [d.ellipse((x-15,y-15,x+15,y+15),fill=255) for x,y in((cx-205,292),(cx-52,258),(cx+52,258),(cx+205,292))]
    ctext(d,520,"THE",OB,92,W,track=30); ctext(d,600,"MATCH KING","AbrilFatface-Regular.ttf",290,W,maxw=1420); ctext(d,945,"SAFETY MATCHES · SWEDEN",OB,74,W,track=8); ctext(d,1055,"1917 – 1932",OB,70,W,track=8); im=ink(im,K,(26,20,20),.25,21); im.save(O("label.jpg"),quality=95)
def tape():
    W,H=4096,150; im=paper(W,H,(236,226,196),95,.1); L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L); x=20; r=random.Random(9)
    while x<W-300: t=r.choice(["KT","IMC","GM","RCA","X","T","AC","GE","UAL","CN"]); d.text((x,8),t,font=F("SpecialElite-Regular.ttf",58),fill=240); x+=90+30*len(t); q=f"{r.randint(2,99)}.{r.randint(5,250)}"; d.text((x,76),q,font=F("SpecialElite-Regular.ttf",58),fill=240); x+=40+34*len(q)
    ink(im,L,(26,24,30),.3,22).save(O("tape.jpg"),quality=93)
def blueprint():
    W,H=2600,1800; n=noise(W,H,500,5); im=Image.fromarray((np.array([28,58,104],'f4')*(.8+.35*n[...,None])).clip(0,255).astype('u1')); L=np.zeros((H,W),'u1')
    for x in range(0,W,52): cv2.line(L,(x,0),(x,H),26 if x%260 else 48,1)
    for y in range(0,H,52): cv2.line(L,(0,y),(W,y),26 if y%260 else 48,1)
    for bx,bw,fl,h in((280,520,15,92),(1010,430,17,81),(1660,620,12,112)):
        y0=H-150
        for f in range(fl+1): y=y0-f*h; cv2.line(L,(bx,y),(bx+bw,y),215,4,cv2.LINE_AA); cv2.line(L,(bx,y-9),(bx+bw,y-9),150,1,cv2.LINE_AA)
        for c in range(5):
            x=int(bx+bw*c/4); cv2.line(L,(x,y0),(x,y0-fl*h),225,5,cv2.LINE_AA)
            for f in range(fl):
                if c<4 and (c+f)%3==0: cv2.line(L,(x,y0-f*h),(int(x+bw/4),y0-(f+1)*h),130,2,cv2.LINE_AA)
        cv2.arrowedLine(L,(bx-60,y0),(bx-60,y0-fl*h),190,2,cv2.LINE_AA,0,.01); cv2.arrowedLine(L,(bx-60,y0-fl*h),(bx-60,y0),190,2,cv2.LINE_AA,0,.01)
    K=Image.fromarray(L); d=ImageDraw.Draw(K); d.text((280,34),"STEEL FRAME — ELEVATIONS",font=F("BebasNeue-Regular.ttf",84),fill=225); d.text((1660,60),"NEW YORK  1902",font=F("BebasNeue-Regular.ttf",64),fill=205); ink(im,K,(214,226,240),.2,23).save(O("blueprint.jpg"),quality=93)
def cal():
    for n,(a,b,c) in dict(cal_mar=("MARS 1932","12","SAMEDI"),cal_oct=("OCTOBER 1929","28","MONDAY"),cal_oct2=("OCTOBER 1929","29","TUESDAY")).items():
        W,H=1000,1200; im=paper(W,H,(238,232,214),99,.08); G=np.zeros((H,W),'u1'); cv2.rectangle(G,(0,0),(W,250),255,-1); im=ink(im,Image.fromarray(G),(150,26,20),.2,24); L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L); ctext(d,270,b,"AbrilFatface-Regular.ttf",640,W); ctext(d,1020,c,OB,110,W,track=10); im=ink(im,L,(24,22,22),.15,25); L=Image.new("L",(W,H),0); ctext(ImageDraw.Draw(L),66,a,OB,110,W,track=6); ink(im,L,(240,230,208),.1,26).save(O(n+".jpg"),quality=93)
def emap():
    """Europe c.1930, Lambert conformal conic; writes map.jpg, map_id.png (country ids), map_meta.json (uv of capitals)"""
    W,H=4096,3072; J=json.load(open(os.path.join(R,"assets/geo/world_1930.geojson"),encoding="utf8")); f0,l0,f1,f2=[math.radians(v) for v in(50,14,40,60)]
    n=math.log(math.cos(f1)/math.cos(f2))/math.log(math.tan(math.pi/4+f2/2)/math.tan(math.pi/4+f1/2)); FF=math.cos(f1)*math.tan(math.pi/4+f1/2)**n/n; r0=FF/math.tan(math.pi/4+f0/2)**n
    def pj(lon,lat): la=np.radians(np.clip(lat,-60,88)); r=FF/np.tan(np.pi/4+la/2)**n; t=n*(np.radians(lon)-l0); return np.stack([W*.47+r*np.sin(t)*5300,H*.52-(r0-r*np.cos(t))*5300],-1)
    ids=np.zeros((H,W),'u1'); land=np.zeros((H,W),'u1'); bord=np.zeros((H,W),'u1'); N=["Poland","Greece","Hungary","France","Germany","Sweden","Yugoslavia","Kingdom of Yugoslavia","Romania","Latvia","Lithuania","Estonia","Italy"]; rs=np.random.RandomState(4); tint=np.zeros((H,W),'f4'); hit={}
    for f in J["features"]:
        nm=str(f["properties"].get("NAME")); g=f["geometry"]; ps=[] if not g else ([g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]); k=rs.rand()
        for p in ps:
            q=[np.array(r)[:,:2] for r in p]
            if q[0][:,0].max()<-40 or q[0][:,0].min()>75 or q[0][:,1].max()<15: continue
            q=[(pj(r[:,0],r[:,1])).astype('i4') for r in q]; cv2.fillPoly(land,q,255); cv2.fillPoly(tint,q,float(k)); cv2.polylines(bord,q,True,255,5,cv2.LINE_AA)
            for i,x in enumerate(N):
                if x==nm: cv2.fillPoly(ids,q,int((i+1)*18)); hit[x]=1
    cv2.imwrite(O("map_land.png"),cv2.resize(land,(1024,768),interpolation=cv2.INTER_AREA)); print("map ids",sorted(hit)); b=np.asarray(paper(W,H,(218,200,160),31,.25)).astype('f4'); sea=land<128; ds=cv2.distanceTransform((~land.astype(bool)).astype('u1')*255,cv2.DIST_L2,5); n1=noise(W,H,900,8)
    b[sea]*=np.array([.60,.68,.66]); rip=(np.sin(ds*.42)>.55)&(ds<95)&sea; b[rip]*=.82; b[sea]*=(1-.22*np.exp(-ds[sea]/60.))[:,None]
    pal=np.array([[1.0,.93,.80],[.93,.96,.82],[1.02,.88,.74],[.96,.92,.90],[.90,.92,.80]]); t=pal[(tint*4.99).astype(int)]; b=np.where(land[...,None]>128,b*t,b); hl=noise(W,H,120,12,5); hs=np.clip((cv2.Sobel(hl,cv2.CV_32F,1,0,ksize=5)+cv2.Sobel(hl,cv2.CV_32F,0,1,ksize=5))*.35,-.16,.16); b*=np.where(land>128,1+hs,1)[...,None]
    inner=cv2.GaussianBlur(bord,(0,0),9).astype('f4')/255; b*=(1-.55*np.clip(inner*2.2,0,1)*(land>128))[...,None]*np.array([1.,1.,1.]); bd=cv2.GaussianBlur(bord,(0,0),1).astype('f4')/255; b=b*(1-bd[...,None]*.85)+np.array([70,38,26])*bd[...,None]*.85
    riv=json.load(open(os.path.join(R,"assets/geo/ne_rivers.geojson"),encoding="utf8")); rv=np.zeros((H,W),'u1')
    for f in riv["features"]:
        g=f["geometry"]; 
        for l in([] if not g else [g["coordinates"]] if g["type"]=="LineString" else g["coordinates"]):
            a=np.array(l)[:,:2]
            if a[:,0].min()<-15 or a[:,0].max()>60 or a[:,1].min()<30: continue
            cv2.polylines(rv,[pj(a[:,0],a[:,1]).astype('i4')],False,255,3,cv2.LINE_AA)
    rv=rv.astype('f4')[...,None]/255*(land[...,None]>128)*.6; b=b*(1-rv)+np.array([70,100,110])*rv; L=Image.new("L",(W,H),0); d=ImageDraw.Draw(L)
    for lon in range(-30,70,10): p=pj(np.full(120,float(lon)),np.linspace(25,75,120)); d.line([tuple(q) for q in p],fill=60,width=2)
    for lat in range(30,75,10): p=pj(np.linspace(-40,75,200),np.full(200,float(lat))); d.line([tuple(q) for q in p],fill=60,width=2)
    labs=[("POLAND",20,52.7,82,5),("GREECE",22.0,39.4,50,2),("HUNGARY",19.3,47.4,56,2),("FRANCE",2.4,46.6,104,16),("GERMANY",10.6,51.2,92,8),("SWEDEN",15.2,61.6,82,8),("NORWAY",9.0,61.3,54,4),("SPAIN",-3.8,39.9,92,14),("ITALY",12.2,43.4,58,4),("YUGOSLAVIA",18.6,44.1,48,2),("ROMANIA",25,46.0,60,4),("U. S. S. R.",36,53.5,140,20),("FINLAND",26,63.3,66,6),("TURKEY",32,39.2,80,10),("GREAT BRITAIN",-1.4,52.6,44,1),("LATVIA",25.2,57.0,36,2),("LITHUANIA",23.8,55.5,34,1),("ESTONIA",25.7,58.8,34,1),("BULGARIA",25,42.7,44,2),("AUSTRIA",14.2,47.5,38,2),("CZECHOSLOVAKIA",16.8,49.4,38,1),("IRISH FREE STATE",-8,53,32,0)]
    for t,lo,la,s,tr in labs: x,y=pj(np.array(float(lo)),np.array(float(la))); ft=F(OB,s*1.15); tw=sum(d.textlength(c,font=ft)+tr for c in t); X=x-tw/2; [ (d.text((X+sum(d.textlength(q,font=ft)+tr for q in t[:i]),y-s*.6),c,font=ft,fill=235)) for i,c in enumerate(t)]
    for t,lo,la,s in(("Atlantic Ocean",-16,47,120),("Mediterranean Sea",6.5,38.3,70),("North Sea",3.4,56.4,76),("Baltic Sea",19.6,58.2,44),("Black Sea",34,43.4,76)): x,y=pj(np.array(float(lo)),np.array(float(la))); ft=F(OI,s); d.text((x-d.textlength(t,font=ft)/2,y-s/2),t,font=ft,fill=170)
    caps=dict(Poland=(21,52.2),Greece=(23.7,38.0),Hungary=(19.05,47.5),France=(2.35,48.85),Germany=(13.4,52.5),Sweden=(18.07,59.33),Yugoslavia=(20.5,44.8),Romania=(26.1,44.4),Latvia=(24.1,56.95),Lithuania=(23.9,54.9),Estonia=(24.75,59.44),Italy=(12.5,41.9),Danzig=(18.65,54.35),Turkey=(32.8,39.9)); meta={}
    for k,(lo,la) in caps.items(): x,y=pj(np.array(float(lo)),np.array(float(la))); meta[k]=[float(x/W),float(y/H)]; d.ellipse((x-9,y-9,x+9,y+9),fill=255); d.ellipse((x-17,y-17,x+17,y+17),outline=255,width=3)
    im=ink(Image.fromarray(b.clip(0,255).astype('u1')),L,(48,28,22),.2,27); C=Image.new("L",(W,H),0); d=ImageDraw.Draw(C); d.rectangle((40,40,W-40,H-40),outline=255,width=10); d.rectangle((64,64,W-64,H-64),outline=255,width=3); ink(im,C,(60,32,24),.1,28).save(O("map.jpg"),quality=92); cv2.imwrite(O("map_id.png"),ids); json.dump(meta,open(O("map_meta.json"),"w"))
def spfx():
    "tiny tileable helpers: paper fibre bump, embossed seal"
    n=np.tile(np.random.RandomState(3).normal(0,1,(1024,1024)).astype("f4"),(3,3))[960:2112,960:2112]; n=cv2.GaussianBlur(n,(0,0),1.2)*2+cv2.GaussianBlur(n,(0,0),5)*8; gx,gy=[cv2.Sobel(n,cv2.CV_32F,a,1-a)[64:1088,64:1088] for a in(1,0)]; n=n[64:1088,64:1088]; v=np.dstack([-gx*.05,gy*.05,np.ones_like(n)]); v/=np.linalg.norm(v,axis=2,keepdims=True); cv2.imwrite(O("fibre_nor.jpg"),((v[...,::-1]*.5+.5)*255).astype('u1'),[1,95])
J1=("assets/photos/ivar_1920.jpg",(.12,.02,.92,.72))
def allnews():
    news("np_sv.jpg","Extra Upplaga",("N:o 61","SÖNDAGEN DEN 13 MARS 1932","10 ÖRE"),[("IVAR KREUGER DÖD","AbrilFatface-Regular.ttf",330),("Tändstickskungen funnen död i sin bostad i Paris",OB,92)],J1,SV,1,cap="Ingenjör Ivar Kreuger.")
    news("np_fr.jpg","Édition du Soir",("72e ANNÉE","DIMANCHE 13 MARS 1932","25 CENTIMES"),[("MORT DE M. IVAR KREUGER","AbrilFatface-Regular.ttf",250),("LE ROI DES ALLUMETTES",OB,150)],("assets/photos/paris_crowd_b.jpg",(.03,.03,.97,.94)),FR,2,"Limelight-Regular.ttf",cap="Avenue Victor-Emmanuel III, Paris.")
    news("np_en.jpg","The Sunday Record",("VOL. XCI","SUNDAY, MARCH 13, 1932","TEN CENTS"),[("MATCH KING DEAD","Anton-Regular.ttf",420),("IVAR KREUGER FOUND IN PARIS FLAT; BANKERS WAITED IN VAIN",OB,84)],("assets/photos/ivar_office.jpg",(.0,.0,.75,.72)),EN,3,cap="Ivar Kreuger at his desk in Stockholm.")
    news("np_crash.jpg","The Morning Record",("VOL. LXXIX","WEDNESDAY, OCTOBER 30, 1929","TWO CENTS"),[("STOCKS COLLAPSE","Anton-Regular.ttf",440),("16,410,030 SHARES SOLD IN ONE DAY; BILLIONS LOST",OB,92)],None,CR,4)
ALL=dict(news=allnews,bond=bond,note=note,contract=contract,ledger=ledger,letter=letter,act=act,label=label,tape=tape,blueprint=blueprint,cal=cal,map=emap,fx=spfx)
if __name__=="__main__":
    for k in(sys.argv[1:] or ALL): ALL[k](); print("ok",k,flush=True)
