import math, random, json
from PIL import Image, ImageDraw, ImageFont
W,H,K=1920,1080,2
INK,WHITE,CREAM=(27,28,48),(255,255,255),(255,246,224)
RED,YEL,BLUE,TEAL,PUR,GRN,ORG,PINK,NAVY=(240,79,69),(255,205,54),(56,108,240),(18,174,160),(124,82,224),(52,184,98),(255,138,48),(246,92,154),(34,40,82)
def font(s,n="bahnschrift.ttf"): return ImageFont.truetype("C:/Windows/Fonts/"+n,int(s*K))
def mix(a,b,t): return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))
class C:
    def __init__(s,bg,seed=0):
        s.bg=bg; s.im=Image.new("RGB",(W*K,H*K),bg); s.d=ImageDraw.Draw(s.im)
        r=random.Random(seed); c=mix(bg,WHITE,.13)
        for _ in range(26):
            x,y,z=r.random()*W,r.random()*H,14+r.random()*26; kind=r.randrange(3)
            if kind==0: s.circle(x,y,z*.6,None,c,7,sh=False)
            elif kind==1: s.line([(x-z/2,y),(x+z/2,y)],c,8); s.line([(x,y-z/2),(x,y+z/2)],c,8)
            else: s.line([(x,y+z/2),(x+z/2,y-z/2),(x+z,y+z/2),(x,y+z/2)],c,7)
    def S(s,p): return [(x*K,y*K) for x,y in p]
    def line(s,p,c=INK,w=8):
        s.d.line(s.S(p),fill=c,width=int(w*K),joint="curve")
        for x,y in (p[0],p[-1]): s.d.ellipse([(x-w/2)*K,(y-w/2)*K,(x+w/2)*K,(y+w/2)*K],fill=c)
    def poly(s,p,fill,edge=INK,w=7,sh=True):
        if sh: s.d.polygon(s.S([(x+14,y+16) for x,y in p]),fill=mix(s.bg,INK,.38))
        s.d.polygon(s.S(p),fill=fill)
        if edge: s.line(list(p)+[p[0]],edge,w)
    def rect(s,x0,y0,x1,y1,fill,r=24,edge=INK,w=7,sh=True):
        if sh: s.d.rounded_rectangle([(x0+14)*K,(y0+16)*K,(x1+14)*K,(y1+16)*K],r*K,fill=mix(s.bg,INK,.38))
        s.d.rounded_rectangle([x0*K,y0*K,x1*K,y1*K],r*K,fill=fill,outline=edge,width=int(w*K) if edge else 0)
    def circle(s,x,y,r,fill,edge=INK,w=7,sh=True):
        if sh: s.d.ellipse([(x-r+14)*K,(y-r+16)*K,(x+r+14)*K,(y+r+16)*K],fill=mix(s.bg,INK,.38))
        s.d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],fill=fill,outline=edge,width=int(w*K) if edge else 0)
    def text(s,x,y,t,size,c=INK,anchor="mm",stroke=0,sc=INK):
        s.d.text((x*K,y*K),t,font=font(size),fill=c,anchor=anchor,stroke_width=int(stroke*K),stroke_fill=sc)
    def tw(s,t,size): return font(size).getlength(t)/K
    def chip(s,x,y,t,fill=WHITE,size=56,c=INK):
        w=s.tw(t,size)+56; s.rect(x-w/2,y-size*.85,x+w/2,y+size*.85,fill,18); s.text(x,y,t,size,c); return w
    def head(s,t): s.text(960,125,t,88,WHITE,stroke=8)
    def speed(s,x,y,n=4,L=120,c=WHITE,dx=-1):
        for i in range(n): s.line([(x+dx*(i%2)*30,y+i*34),(x+dx*(L+(i%2)*40),y+i*34)],c,10)
    def arrow(s,a,b,c=INK,w=14):
        s.line([a,b],c,w); q=math.atan2(b[1]-a[1],b[0]-a[0])
        s.poly([(b[0]+40*math.cos(q),b[1]+40*math.sin(q)),(b[0]+34*math.cos(q+2.4),b[1]+34*math.sin(q+2.4)),(b[0]+34*math.cos(q-2.4),b[1]+34*math.sin(q-2.4))],c,None,sh=False)
    def burst(s,x,y,r,fill,n=14):
        s.poly([(x+(r if i%2==0 else r*.72)*math.cos(i*math.pi/n),y+(r if i%2==0 else r*.72)*math.sin(i*math.pi/n)) for i in range(2*n)],fill)
    def gear(s,x,y,r,fill,t=10):
        p=[]
        for i in range(t*4):
            a=i*2*math.pi/(t*4); q=r if i%4<2 else r*.78; p.append((x+q*math.cos(a),y+q*math.sin(a)))
        s.poly(p,fill); s.circle(x,y,r*.3,s.bg,sh=False)
    def confetti(s,seed,n=70):
        r=random.Random(seed)
        for _ in range(n):
            x,y,a=r.random()*W,200+r.random()*700,r.random()*3.14
            s.line([(x,y),(x+30*math.cos(a),y+30*math.sin(a))],r.choice([YEL,RED,TEAL,WHITE,PINK]),11)
    def done(s): return s.im.resize((W,H),Image.LANCZOS)
SENT=["Chai","ke","saath","mujhe","pasand","hai"]

def hook(s):
    s.head("AAP KYA BHAROGE?")
    s.rect(150,300,1770,520,WHITE); s.text(860,410,"Chai ke saath mujhe pasand hai",82)
    s.rect(1505,355,1715,465,YEL); s.text(1610,410,"?",90)
    for i,(x,y,c) in enumerate([(420,720,RED),(960,780,TEAL),(1500,710,PUR)]):
        s.circle(x,y,115,c); s.text(x,y,"?",150,WHITE); s.line([(x-60,y+150),(x+60,y+150)],INK,8)
    for x in range(330,1620,150): s.rect(x,950,x+120,1040,CREAM,14)
def big(s):
    s.head("ASLI RAAZ")
    s.gear(560,560,230,YEL); s.gear(880,720,150,RED,8); s.gear(820,380,100,TEAL,8)
    s.arrow((1010,560),(1180,560),WHITE,30)
    s.rect(1240,430,1780,690,WHITE); s.text(1510,510,"AGLA WORD",68); s.text(1510,610,"ANDAAZA",68,RED)
    s.text(960,960,"next-word prediction machine",52,WHITE)
def one(s):
    s.head("EK TUKDA... PHIR AGLA")
    s.rect(120,330,560,760,CREAM,40); s.text(340,420,"AI PRINTER",54); s.rect(180,520,500,590,INK,12)
    s.circle(230,690,30,GRN); s.circle(330,690,30,YEL); s.circle(430,690,30,RED)
    s.rect(500,800,1850,860,NAVY,30)
    for x in range(560,1850,140): s.circle(x,830,22,WHITE,sh=False)
    for i,(w,x) in enumerate([("Mujhe",800),("lagta",1150),("hai",1450),("ki",1700)]):
        s.chip(x,730,w,[WHITE,YEL,WHITE,PINK][i],64); s.speed(x-150,690,3,70)
def tokens(s):
    s.head("CHOP! CHOP! = TOKENS")
    s.rect(100,760,1820,830,NAVY,30)
    for i,(w,c) in enumerate(zip(SENT,[YEL,WHITE,PINK,CREAM,TEAL,WHITE])):
        x=240+i*288; y=640-(90 if i in(1,3) else 0); s.rect(x-115,y-70,x+115,y+80,c,18); s.text(x,y+5,w,62)
        if i<5:
            gx=x+144; s.line([(gx,240),(gx,400)],INK,18)
            s.poly([(gx-55,390),(gx+55,390),(gx+55,520),(gx,575),(gx-55,520)],(205,212,226))
    s.speed(300,880,3,200); s.text(960,950,"har tukda = 1 token",56,WHITE)
def numbers(s):
    s.head("WORDS = NUMBERS")
    s.rect(720,230,1200,430,CREAM,30); s.text(960,330,"STAMP!",80,RED); s.rect(900,430,1020,540,INK,10); s.rect(780,540,1140,590,INK,10)
    s.burst(960,640,110,YEL)
    for i,(w,n,c) in enumerate([("Chai","[0.8, 0.1]",YEL),("ke","[0.2, 0.5]",WHITE),("saath","[0.4, 0.9]",PINK),("mujhe","[0.6, 0.3]",CREAM)]):
        x=290+i*445; s.rect(x-180,720,x+180,920,c); s.text(x,780,w,60); s.text(x,865,n,48,BLUE)
    s.text(960,1010,"(example numbers)",36,WHITE)
def wmap(s):
    s.head("WORD MAP")
    s.rect(130,230,1790,980,CREAM,40)
    for x in range(250,1790,140): s.line([(x,250),(x,960)],(232,220,190),4)
    for y in range(330,980,140): s.line([(150,y),(1770,y)],(232,220,190),4)
    for w,x,y,c in [("chai",520,480,ORG),("coffee",760,620,ORG),("doodh",420,720,ORG),("cricket",1450,420,BLUE),("bat",1620,600,BLUE),("match",1280,560,BLUE)]:
        s.circle(x,y,46,c); s.text(x,y-90,w,56)
    s.arrow((590,520),(700,590),ORG); s.text(610,850,"PADOSI!",72,ORG); s.arrow((850,620),(1180,520),RED); s.text(1060,720,"bahut door",54,RED)
def attention(s):
    s.head("ATTENTION!")
    s.poly([(960,200),(1060,200),(400,740),(150,740)],YEL,None,sh=False)
    xs=[280,480,680,930,1200,1420,1650]
    for x,w,c in zip(xs,SENT+["?"],[RED,WHITE,WHITE,WHITE,WHITE,WHITE,YEL]): s.chip(x,780,w,c,58)
    for i,wd in [(0,34),(2,18),(4,13),(1,6)]:
        a,b=xs[i],1650; h=120+(b-a)*.27
        s.line([(a+(b-a)*t/30,700-h*math.sin(math.pi*t/30)) for t in range(31)],RED if i==0 else INK,wd)
    s.text(960,950,"moti line = zyada dhyan",60,WHITE)
def subscribe(s):
    s.confetti(3); s.text(960,200,"RUKO!",170,WHITE,stroke=12)
    s.circle(560,540,170,WHITE); s.text(560,540,"TD",150,RED)
    s.text(1180,440,"techydosehub",120,WHITE,stroke=8)
    s.rect(880,560,1480,720,YEL,80); s.text(1180,640,"SUBSCRIBE",88)
    s.poly([(1400,670),(1400,860),(1450,815),(1490,900),(1540,878),(1500,795),(1570,790)],WHITE)
    x,y=1660,560; s.poly([(x-90,y+80),(x-55,y+30),(x-55,y-40),(x-25,y-85),(x+25,y-85),(x+55,y-40),(x+55,y+30),(x+90,y+80)],YEL); s.circle(x,y+115,28,YEL)
    for dx in (-140,140): s.line([(x+dx,y-60),(x+dx*1.2,y+20)],WHITE,12)
    s.text(960,990,"aisi tech, aasaan bhasha mein",56,WHITE)
def layers(s):
    s.head("LAYER ELEVATOR")
    s.rect(520,230,1400,1010,CREAM,20)
    for i,c in enumerate([TEAL,BLUE,PUR,PINK,RED]):
        y=260+i*148; s.rect(560,y,1360,y+120,c,14,sh=False); s.text(660,y+60,"FLOOR %d"%(i+1),44,WHITE)
        for j in range(5): s.circle(860+j*100,y+60,24,WHITE,sh=False)
    s.rect(1440,240,1640,400,YEL); s.text(1540,320,"signal",48); s.arrow((1540,430),(1540,900),WHITE,40)
    s.text(270,620,"har floor:\nsamajh ++",60,WHITE)
def race(s):
    s.head("THE WORD RACE")
    for i,(w,x,c,p) in enumerate([("biscuit",1420,GRN,"42%"),("pakora",1100,BLUE,"31%"),("samosa",760,PUR,"18%"),("cement",330,RED,"<1%")]):
        y=300+i*180; s.rect(80,y-65,1840,y+65,(90,96,120),20)
        for q in range(130,1750,150): s.line([(q,y),(q+70,y)],WHITE,7)
        s.rect(x-140,y-55,x+140,y+45,c,22); s.text(x,y-5,w,56,WHITE)
        for wx in (x-85,x+85): s.circle(wx,y+55,34,INK,WHITE,6,False)
        s.text(x+230,y,p,54,YEL,stroke=5); s.speed(x-160,y-45,3,90)
    for r in range(14):
        for q in range(2): s.rect(1760+q*34,235+r*55,1794+q*34,262+r*55,INK if (r+q)%2 else WHITE,0,None,sh=False)
    s.text(960,1020,"example numbers",36,WHITE)
def spin(s):
    s.head("LUCKY SPIN")
    seg=[("biscuit",GRN,0,151),("pakora",BLUE,151,263),("samosa",PUR,263,328),("other",ORG,328,360)]
    s.circle(720,610,370,WHITE)
    for w,c,a,b in seg:
        s.poly([(720,610)]+[(720+340*math.cos(math.radians(t-90)),610+340*math.sin(math.radians(t-90))) for t in range(a,b+1,4)]+[(720+340*math.cos(math.radians(b-90)),610+340*math.sin(math.radians(b-90)))],c,INK,6,False)
        m=math.radians((a+b)/2-90); s.text(720+220*math.cos(m),610+220*math.sin(m),w,44,WHITE,stroke=3)
    s.circle(720,610,60,YEL); s.poly([(680,200),(760,200),(720,300)],RED)
    s.line([(1100+i*4,420+60*math.sin(i/6)) for i in range(0,40)],WHITE,12)
    s.chip(1500,520,"aaj: biscuit",WHITE,62); s.chip(1500,720,"kal: pakora",YEL,62); s.text(1500,900,"same sawaal,\nalag jawab",56,WHITE)
def training(s):
    s.head("SEEKHA KAHAN SE?")
    r=random.Random(9)
    for i in range(14):
        x,y=180+r.random()*620,240+r.random()*430; c=r.choice([RED,YEL,TEAL,PINK,WHITE])
        s.rect(x,y,x+180,y+130,c,12); s.line([(x+90,y+10),(x+90,y+120)],INK,6)
    s.poly([(700,650),(1220,650),(1030,850),(890,850)],CREAM); s.arrow((960,860),(960,930),WHITE,30)
    s.rect(820,960,1100,1060,NAVY); s.text(960,1010,"MODEL",52,WHITE)
    s.rect(1310,330,1800,760,WHITE); s.text(1555,400,"andaaza",56)
    for i,h in enumerate([270,210,150,100,55]): s.rect(1350+i*85,720-h,1415+i*85,720,RED if i<2 else GRN,8,sh=False)
    s.text(1555,830,"galti kam hoti gayi",48,WHITE)
def human(s):
    s.head("INSAANON KA FEEDBACK")
    for x,t,c,up in [(520,"Jawab A",WHITE,True),(1400,"Jawab B",CREAM,False)]:
        s.rect(x-320,280,x+320,640,c,30); s.text(x,350,t,66)
        for i,w in enumerate([480,430,500]): s.rect(x-250,430+i*65,x-250+w,465+i*65,(190,196,214),14,None,sh=False)
        cy=830; col=GRN if up else RED; s.circle(x,cy,130,col)
        if up: s.line([(x-60,cy),(x-15,cy+48),(x+65,cy-45)],WHITE,30)
        else: s.line([(x-48,cy-48),(x+48,cy+48)],WHITE,30); s.line([(x+48,cy-48),(x-48,cy+48)],WHITE,30)
    s.text(960,460,"VS",110,WHITE,stroke=9)
def loop(s):
    s.head("LOOP!")
    p=[(960+660*math.cos(i/50),600+320*math.sin(i/50)) for i in range(15,300)]
    s.line(p,NAVY,90); s.line(p,WHITE,8); s.arrow(p[-8],p[-1],YEL,50)
    for i,a in enumerate([.6,1.6,2.6,3.6,4.6]):
        s.chip(960+660*math.cos(a),600+320*math.sin(a),["padho","gino","chuno","jodo","phir!"][i],[YEL,WHITE,PINK,TEAL,CREAM][i],54)
    s.chip(960,540,"...pasand hai",WHITE,70); s.chip(960,690,"biscuit!",YEL,80)
def fast(s):
    s.head("SUPER FAST!")
    s.circle(560,600,300,WHITE)
    for i in range(12): a=i*math.pi/6; s.line([(560+240*math.cos(a),600+240*math.sin(a)),(560+270*math.cos(a),600+270*math.sin(a))],INK,12)
    s.line([(560,600),(740,450)],RED,24); s.circle(560,600,30,INK); s.rect(520,240,600,300,INK)
    for i,w in enumerate(["Mujhe","chai","ke","saath","biscuit","pasand"]):
        x,y=1120+(i%2)*390,330+i*120; s.chip(x,y,w,[WHITE,YEL][i%2],56); s.speed(x-150,y-35,3,130)
def twist(s):
    s.head("RUKO... SAHI HAI?")
    s.rect(260,270,1150,800,WHITE,36); s.poly([(420,795),(420,910),(560,795)],WHITE,INK,7,False)
    s.text(705,370,"2 + 2 = 5",130); s.text(705,540,"100% pakka!",90,RED); s.text(705,690,"(AI, poore confidence se)",44)
    s.burst(1490,520,290,YEL); s.text(1490,520,"CHECK\nKARO!",92)
    s.line([(330,320),(1080,460)],RED,26)
def tagline(s):
    s.confetti(11,110)
    s.text(960,270,"STAY TUNED FOR ONE TECH DOSE",92,WHITE,stroke=8)
    s.text(960,400,"which makes you SMARTER every day!",80,YEL,stroke=8)
    s.rect(640,540,1280,700,WHITE,80); s.text(960,620,"techydosehub",92,RED)
    s.rect(720,760,1200,890,YEL,66); s.text(960,825,"SUBSCRIBE",76)

FNS=[(hook,BLUE,"words type in, question marks bounce"),(big,PUR,"gears spin, arrow shoots out"),
 (one,TEAL,"printer spits tiles onto a belt"),(tokens,RED,"blades slam down and slice the line"),
 (numbers,NAVY,"giant stamp turns words into numbers"),(wmap,GRN,"words fly to their places on a map"),
 (attention,PUR,"spotlight swings, lines whip across"),(subscribe,RED,"cursor clicks, bell rings, confetti"),
 (layers,BLUE,"elevator drops floor by floor"),(race,GRN,"word cars race to the finish line"),
 (spin,PUR,"wheel spins and slows to a stop"),(training,ORG,"books rain into a funnel"),
 (human,TEAL,"two answers clash, tick and cross stamp"),(loop,BLUE,"belt loops, camera whips around"),
 (fast,ORG,"stopwatch races, words zoom past"),(twist,NAVY,"wrong answer gets slashed"),
 (tagline,RED,"tagline slams in, word by word")]
def wrap(d,t,f,w):
    out=[""]
    for q in t.split():
        a=(out[-1]+" "+q).strip()
        if d.textlength(a,font=f)<=w: out[-1]=a
        else: out.append(q)
    return out
if __name__=="__main__":
    sc=json.load(open("scenes.json",encoding="utf-8")); assert len(sc)==len(FNS)
    CW,CH=660,590; sheet=Image.new("RGB",(CW*3+20,130+CH*6),(245,245,248)); d=ImageDraw.Draw(sheet)
    F=lambda n:ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf",n)
    d.text((sheet.width/2,65),"ChatGPT agla word kaise chunta hai?   |   Flat motion graphics storyboard",font=F(52),fill=INK,anchor="mm")
    t=0.0
    for i,((fn,bg,note),q) in enumerate(zip(FNS,sc)):
        s=C(bg,i); fn(s); x=20+(i%3)*CW; y=130+(i//3)*CH
        sheet.paste(s.done().resize((640,360),Image.LANCZOS),(x,y))
        d.text((x,y+388),"%d  %s"%(i+1,q["name"]),font=F(30),fill=INK,anchor="lm")
        d.text((x+640,y+388),"%d:%02d"%(t//60,t%60),font=F(28),fill=(110,115,140),anchor="rm")
        yy=y+425
        for ln in wrap(d,'"'+q["text"]+'"',F(23),630): d.text((x,yy),ln,font=F(23),fill=(30,32,55),anchor="lm"); yy+=30
        d.text((x,yy+6),"Motion: "+note,font=F(21),fill=(210,70,60),anchor="lm")
        t+=len(q["tts"])/11.6+.5
    sheet.save("storyboard_v2.png"); print("ok",sheet.size,"approx length",round(t))
