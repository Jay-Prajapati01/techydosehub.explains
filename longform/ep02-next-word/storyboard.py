import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,K=1920,1080,2
CYAN,VIO,PINK,AMB,GRN,WHITE,DIM=(56,214,255),(146,110,255),(255,86,160),(255,190,60),(72,230,150),(240,246,255),(130,146,180)
def font(s,n="bahnschrift.ttf"): return ImageFont.truetype("C:/Windows/Fonts/"+n,int(s*K))
def mix(a,b,t): return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))

class C:
    def __init__(s,seed):
        g=Image.new("RGB",(1,256))
        for y in range(256): g.putpixel((0,y),mix((10,12,30),(3,4,12),y/255))
        s.img=g.resize((W*K,H*K)); s.d=ImageDraw.Draw(s.img)
        s.glow=Image.new("RGB",(W//4,H//4)); s.g=ImageDraw.Draw(s.glow)
        r=random.Random(seed)
        for i in range(-14,15): s.line([(960+i*50,700),(960+i*330,1080)],(30,38,78),2)
        for i in range(9): y=700+380*(i/8)**1.8; s.line([(0,y),(1920,y)],(30,38,78),2)
        for _ in range(160):
            x,y,q=r.random()*1920,r.random()*1080,r.random()
            s.d.ellipse([x*K,y*K,(x+1+2*q)*K,(y+1+2*q)*K],fill=mix((20,26,50),CYAN,q*.5))
    def P(s,p,k): return [(x*k,y*k) for x,y in p]
    def line(s,p,c,w=4,glow=False):
        s.d.line(s.P(p,K),fill=c,width=int(w*K),joint="curve")
        if glow: s.g.line(s.P(p,.25),fill=c,width=max(2,int(w*.7)))
    def poly(s,p,fill=None,edge=None,w=3,glow=False):
        if fill: s.d.polygon(s.P(p,K),fill=fill)
        if edge: s.line(list(p)+[p[0]],edge,w,glow)
    def dot(s,x,y,r,c,glow=True):
        s.d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],fill=c)
        if glow: s.g.ellipse([(x-r*2)/4,(y-r*2)/4,(x+r*2)/4,(y+r*2)/4],fill=c)
    def ring(s,x,y,r,c,w=4): s.line([(x+r*math.cos(a/60*6.2832),y+r*math.sin(a/60*6.2832)) for a in range(61)],c,w,True)
    def box(s,x0,y0,x1,y1,edge,fill=(17,22,48),w=3,r=18):
        s.d.rounded_rectangle([x0*K,y0*K,x1*K,y1*K],r*K,fill=fill,outline=edge,width=int(w*K))
        s.g.rounded_rectangle([x0/4,y0/4,x1/4,y1/4],r/4,outline=edge,width=2)
    def text(s,x,y,t,size,c=WHITE,anchor="mm",n="bahnschrift.ttf"):
        s.d.text((x*K,y*K),t,font=font(size,n),fill=c,anchor=anchor)
    def width(s,t,size): return font(size).getlength(t)/K
    def prism(s,x,y,w,h,c):
        dx,dy=w*.5,w*.28
        s.poly([(x,y),(x,y-h),(x+dx,y-h+dy),(x+dx,y+dy)],mix(c,(0,0,0),.45))
        s.poly([(x+dx,y+dy),(x+dx,y-h+dy),(x+2*dx,y-h),(x+2*dx,y)],mix(c,(0,0,0),.68))
        top=[(x,y-h),(x+dx,y-h-dy),(x+2*dx,y-h),(x+dx,y-h+dy)]
        s.poly(top,mix(c,(255,255,255),.15),c,3,True)
        for a,b in [((x,y),(x,y-h)),((x+dx,y+dy),(x+dx,y-h+dy)),((x+2*dx,y),(x+2*dx,y-h)),((x,y),(x+dx,y+dy)),((x+dx,y+dy),(x+2*dx,y))]: s.line([a,b],c,3,True)
    def done(s):
        g=s.glow.filter(ImageFilter.GaussianBlur(7)).resize((W,H))
        return ImageChops.screen(s.img.reduce(K),g)

def chip(s,x,y,t,c=CYAN,size=54):
    w=s.width(t,size)+56; s.box(x-w/2,y-size*.85,x+w/2,y+size*.85,c); s.text(x,y,t,size); return w
def row(s,words,y,size=62,gap=22,cols=None,x=960):
    ws=[s.width(w,size)+56 for w in words]; cx=x-(sum(ws)+gap*(len(ws)-1))/2; pos=[]
    for i,(w,q) in enumerate(zip(words,ws)):
        chip(s,cx+q/2,y,w,(cols or [CYAN]*len(words))[i],size); pos.append(cx+q/2); cx+=q+gap
    return pos
def head(s,t,c=CYAN): s.text(960,120,t,68,c)
SENT=["Chai","ke","saath","mujhe","pasand","hai"]

def f1(s):
    head(s,"Aap kya bharoge? AI kya bharega?",WHITE)
    s.text(905,440,"Chai ke saath mujhe pasand hai",82)
    s.line([(1555,475),(1760,475)],AMB,10,True); s.line([(1575,400),(1575,462)],AMB,8,True)
    for x,c in zip((560,960,1360),(CYAN,VIO,PINK)):
        s.box(x-150,650,x+150,850,c); s.text(x,750,"?",130,c)
def f2(s):
    head(s,"Poora jawab ek saath nahi likhta",AMB)
    for r in (200,160,120): s.ring(430,560,r,mix(VIO,(0,0,0),(r-120)/130),4)
    s.dot(430,560,80,VIO); s.text(430,560,"AI",76)
    for i,(w,x) in enumerate([("Mujhe",830),("lagta",1090),("hai",1300)]):
        chip(s,x,560,w,mix(CYAN,(0,0,0),.1),56)
    s.line([(650,560),(700,560)],CYAN,6,True)
    s.box(1430,495,1640,625,AMB); s.text(1535,560,"...",80,AMB)
    s.text(960,820,"ek tukda  →  phir agla  →  phir agla",52,DIM,n="segoeuib.ttf")
def f3(s):
    head(s,"Step 1: sentence ke tukde (tokens)")
    s.text(960,280,"Chai ke saath mujhe pasand hai",56,DIM)
    for i,(w,c) in enumerate(zip(SENT,[CYAN,VIO,PINK,AMB,GRN,CYAN])):
        x=190+i*262; y=680+(i%2)*50
        s.line([(960,320),(x+95,y-190)],mix(c,(0,0,0),.6),3)
        s.prism(x,y,190,110,c); s.text(x+95,y-110,w,46)
        s.text(x+95,y+100,"token %d"%(i+1),30,DIM)
def f4(s):
    head(s,"Step 2: har shabd = numbers, ek map par",VIO)
    r=random.Random(4)
    for cx,cy,c,items,lab in [(560,520,AMB,[("chai",0,0),("coffee",190,-90),("doodh",-160,100)],"peene wali"),
        (1010,760,PINK,[("biscuit",0,0),("pakora",200,40),("samosa",-190,30)],"snacks"),
        (1490,400,CYAN,[("cricket",0,0),("bat",-170,110),("match",150,100)],"khel")]:
        pts=[(cx+a,cy+b) for _,a,b in items]
        for a in pts:
            for b in pts: s.line([a,b],mix(c,(0,0,0),.6),2)
        for (w,a,b) in items: s.dot(cx+a,cy+b,13,c); s.text(cx+a,cy+b-42,w,42)
        s.text(cx,cy-175,lab,34,c)
    s.text(960,1010,"milte-julte shabd paas-paas  (samjhane wala sketch)",34,DIM)
def f5(s):
    head(s,"Step 3: attention, kis shabd par dhyan?",PINK)
    pos=row(s,SENT+["___"],740,58,cols=[CYAN]*6+[AMB])
    for i,wt in [(0,1.0),(2,.6),(4,.45),(1,.12),(3,.15)]:
        a,b=pos[i],pos[6]; h=130+(b-a)*.28
        p=[(a+(b-a)*t/40,690-h*math.sin(math.pi*t/40)) for t in range(41)]
        s.line(p,mix((30,34,70),PINK,.25+.75*wt),2+wt*16,wt>.3)
    s.text(960,900,"moti roshni = zyada dhyan",44,DIM,n="segoeuib.ttf")
def f6(s):
    head(s,"Step 4: layer ke andar layer")
    for i,c in enumerate([CYAN,(90,170,255),VIO,(200,100,220),PINK]):
        y=320+i*135
        s.poly([(960,y-95),(1500,y),(960,y+95),(420,y)],mix(c,(5,6,18),.86),c,4,True)
        r=random.Random(i)
        for _ in range(16):
            u,v=r.random(),r.random(); s.dot(420+540*u+540*v,y+95*u-95*v,6,c,False)
        s.text(1580,y,"layer %s"%("N" if i==4 else i+1),38,c,"lm")
    s.line([(960,200),(960,900)],WHITE,7,True)
    for i in range(5): s.dot(960,320+i*135,15,WHITE)
def f7(s):
    head(s,"Step 5: har agle shabd ka chance",GRN)
    for i,(w,p,c) in enumerate([("biscuit",42,GRN),("pakora",31,CYAN),("samosa",18,VIO),("cement",0.1,PINK)]):
        x=380+i*330; h=max(8,p*11.5)
        s.prism(x,850,170,h,c); s.text(x+85,850-h-100,("<1%" if p<1 else "%d%%"%p),64,c); s.text(x+85,950,w,54)
    s.text(960,1030,"example numbers",30,DIM)
def f8(s):
    head(s,"Step 6: thoda sa dice",AMB)
    top=[(520,330),(700,430),(520,530),(340,430)]; left=[(340,430),(520,530),(520,750),(340,650)]; right=[(520,530),(700,430),(700,650),(520,750)]
    for p,sh in ((top,.55),(left,.75),(right,.85)): s.poly(p,mix(AMB,(10,8,20),sh),AMB,6,True)
    for x,y in [(520,430),(385,500),(475,635),(565,560),(610,590),(655,620)]: s.dot(x,y,17,WHITE)
    for y,w,c,t in [(370,"biscuit",GRN,"aksar"),(580,"pakora",CYAN,"kabhi-kabhi"),(790,"samosa",VIO,"kam baar")]:
        s.line([(740,540),(1050,y)],c,6,True); s.dot(1050,y,12,c)
        chip(s,1260,y,w,c,60); s.text(1470,y,t,42,DIM,"lm",n="segoeuib.ttf")
    s.text(960,980,"isliye same sawaal, alag jawab ho sakta hai",48,WHITE,n="segoeuib.ttf")
def f9(s):
    head(s,"Step 7: phir se, loop mein",CYAN)
    p=[(960+620*math.cos(a),560+300*math.sin(a)) for a in [i/50 for i in range(20,296)]]
    s.line(p,CYAN,9,True)
    x,y=p[-1]; px,py=p[-9]; a=math.atan2(y-py,x-px)
    s.poly([(x+45*math.cos(a),y+45*math.sin(a)),(x+38*math.cos(a+2.4),y+38*math.sin(a+2.4)),(x+38*math.cos(a-2.4),y+38*math.sin(a-2.4))],CYAN)
    row(s,["...pasand","hai","biscuit"],520,60,cols=[CYAN,CYAN,GRN])
    s.text(960,650,"naya shabd juda, ab agla chuno",44,DIM,n="segoeuib.ttf")
    for t,x,y in [("padho",960,260),("chance nikalo",340,560),("ek chuno",960,860),("jodo",1580,560)]: chip(s,x,y,t,VIO,42)
def f10(s):
    head(s,"Twist: confident hai, par sahi?",PINK)
    s.box(330,300,1230,760,CYAN); s.text(390,370,"AI ka jawab",40,CYAN,"lm")
    for i,q in enumerate([760,690,720,420]): s.d.rounded_rectangle([390*K,(440+i*70)*K,(390+q)*K,(468+i*70)*K],14*K,fill=(70,82,130))
    s.text(390,725,"100% pakke andaaz mein!",40,AMB,"lm",n="segoeuib.ttf")
    s.ring(1390,520,170,AMB,18); s.line([(1510,645),(1660,800)],AMB,34,True); s.text(1390,520,"?",200,AMB)
    s.text(960,900,"Zaroori baat hamesha check karo",66,WHITE)

PANELS=[(f1,"1  HOOK","0:00  sentence types, then stops"),(f2,"2  THE SECRET","0:12  one piece at a time"),
 (f3,"3  TOKENS","0:22  sentence breaks into blocks"),(f4,"4  WORDS AS NUMBERS","0:35  camera flies over a word map"),
 (f5,"5  ATTENTION","0:50  light beams to important words"),(f6,"6  LAYERS","1:05  dive through glass floors"),
 (f7,"7  THE CHOICE","1:18  probability towers rise"),(f8,"8  THE DICE","1:30  dice rolls, word picked"),
 (f9,"9  THE LOOP","1:40  repeat for the next word"),(f10,"10  TWIST + END","1:50  confident can still be wrong")]
if __name__=="__main__":
    sheet=Image.new("RGB",(1960,120+5*640),(236,238,244)); d=ImageDraw.Draw(sheet)
    ft=lambda s:ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf",s)
    d.text((980,60),"ChatGPT agla word kaise chunta hai?   |   Style A: Inside the Machine",font=ft(46),fill=(14,18,40),anchor="mm")
    for i,(fn,title,note) in enumerate(PANELS):
        s=C(i); fn(s); x=13+(i%2)*974; y=120+(i//2)*640
        sheet.paste(s.done().resize((960,540),Image.LANCZOS),(x,y))
        d.text((x+4,y+570),title,font=ft(34),fill=(14,18,40),anchor="lm")
        d.text((x+4,y+610),note,font=ft(26),fill=(80,90,120),anchor="lm")
    sheet.save("storyboard.png"); print("ok",sheet.size)
