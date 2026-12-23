import json, math, random, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg
ROOT=Path(__file__).parent; OUT=ROOT/"out"; OUT.mkdir(exist_ok=True)
FF=imageio_ffmpeg.get_ffmpeg_exe()
W,H,K,FPS,SR=1920,1080,2,30,44100
INK,WHITE,CREAM=(27,28,48),(255,255,255),(255,246,224)
RED,YEL,BLUE,TEAL,PUR,GRN,ORG,PINK,NAVY=(240,79,69),(255,205,54),(56,108,240),(18,174,160),(124,82,224),(52,184,98),(255,138,48),(246,92,154),(34,40,82)
BRAND,SILVER=(6,10,20),(196,205,220)
FLOOR=(40,58,96)
LIGHT=False
SENT=["Chai","ke","saath","mujhe","pasand","hai"]
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def eo(x): x=clamp(x); return 1-(1-x)**3
def eio(x): x=clamp(x); return x*x*(3-2*x)
def back(x):
    x=clamp(x); c=2.2; return 1+(c+1)*(x-1)**3+c*(x-1)**2
def mix(a,b,t): return tuple(int(a[i]*(1-t)+b[i]*t) for i in range(3))
def lerp(a,b,t): return a+(b-a)*t
_F={}
def font(px):
    px=max(2,int(px))
    if px not in _F: _F[px]=ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf",px)
    return _F[px]

class C:
    def __init__(s,bg,seed,t,zoom=1.0,shake=(0,0)):
        s.bg=bg; s.t=t; s.z=.89*zoom; s.ox=960-960*s.z+shake[0]; s.oy=480-540*s.z+shake[1]
        s.im=Image.new("RGB",(W*K,H*K),bg); s.d=ImageDraw.Draw(s.im)
        if bg!=BRAND:
            r=random.Random(seed); c=mix(bg,WHITE,.13); d=s.d
            for i in range(30):
                x,y,z=r.random()*W,(r.random()*H - t*(14+20*r.random()))%H,14+r.random()*26; k=r.randrange(3)
                a=t*(r.random()-.5)*2
                if k==0: d.ellipse([(x-z*.6)*K,(y-z*.6)*K,(x+z*.6)*K,(y+z*.6)*K],outline=c,width=7*K)
                elif k==1:
                    for q in (a,a+1.571): d.line([(x-z*.6*math.cos(q))*K,(y-z*.6*math.sin(q))*K,(x+z*.6*math.cos(q))*K,(y+z*.6*math.sin(q))*K],fill=c,width=8*K)
                else:
                    p=[((x+z*.7*math.cos(a+j*2.094))*K,(y+z*.7*math.sin(a+j*2.094))*K) for j in range(4)]; d.line(p,fill=c,width=7*K)
    def X(s,x): return (s.ox+x*s.z)*K
    def Y(s,y): return (s.oy+y*s.z)*K
    def S(s,p): return [(s.X(x),s.Y(y)) for x,y in p]
    def W_(s,w): return max(1,int(w*s.z*K))
    def line(s,p,c=INK,w=8):
        if len(p)<2: return
        s.d.line(s.S(p),fill=c,width=s.W_(w),joint="curve"); h=s.W_(w)/2
        for x,y in s.S([p[0],p[-1]]): s.d.ellipse([x-h,y-h,x+h,y+h],fill=c)
    def poly(s,p,fill,edge=INK,w=7,sh=True):
        if sh: s.d.polygon(s.S([(x+14,y+16) for x,y in p]),fill=mix(s.bg,INK,.38))
        s.d.polygon(s.S(p),fill=fill)
        if edge: s.line(list(p)+[p[0]],edge,w)
    def rect(s,x0,y0,x1,y1,fill,r=24,edge=INK,w=7,sh=True):
        if x1-x0<4 or y1-y0<4: return
        r=min(r,(x1-x0)/2,(y1-y0)/2)
        if sh: s.d.rounded_rectangle([s.X(x0+14),s.Y(y0+16),s.X(x1+14),s.Y(y1+16)],s.W_(r),fill=mix(s.bg,INK,.38))
        s.d.rounded_rectangle([s.X(x0),s.Y(y0),s.X(x1),s.Y(y1)],s.W_(r),fill=fill,outline=edge,width=s.W_(w) if edge else 0)
    def box(s,x,y,w,h,fill,k=1.0,r=24,**kw):
        if k>.02: s.rect(x-w/2*k,y-h/2*k,x+w/2*k,y+h/2*k,fill,r,**kw)
    def circle(s,x,y,r,fill,edge=INK,w=7,sh=True):
        if r<2: return
        if sh: s.d.ellipse([s.X(x-r+14),s.Y(y-r+16),s.X(x+r+14),s.Y(y+r+16)],fill=mix(s.bg,INK,.38))
        s.d.ellipse([s.X(x-r),s.Y(y-r),s.X(x+r),s.Y(y+r)],fill=fill,outline=edge,width=s.W_(w) if edge else 0)
    def text(s,x,y,t,size,c=INK,k=1.0,anchor="mm",stroke=0,sc=INK):
        if k<=.05: return
        s.d.text((s.X(x),s.Y(y)),t,font=font(size*k*s.z*K),fill=c,anchor=anchor,stroke_width=s.W_(stroke) if stroke else 0,stroke_fill=sc,align="center")
    def tw(s,t,size): return font(size*4).getlength(t)/4
    def chip(s,x,y,t,fill=WHITE,size=56,k=1.0,c=INK):
        if k<=.05: return
        w=s.tw(t,size)+56; s.box(x,y,w,size*1.7,fill,k,18); s.text(x,y,t,size,c,k)
    def head(s,t,at=0.0):
        k=back((s.t-at)/.35); s.text(960,125,t,88,WHITE,k,stroke=8)
    def speed(s,x,y,n=3,L=120,c=WHITE):
        for i in range(n):
            o=(s.t*260+i*47)%60; s.line([(x-o-(i%2)*30,y+i*34),(x-o-L-(i%2)*40,y+i*34)],c,10)
    def arrow(s,a,b,c=INK,w=14,p=1.0):
        if p<=.02: return
        e=(lerp(a[0],b[0],p),lerp(a[1],b[1],p)); s.line([a,e],c,w); q=math.atan2(b[1]-a[1],b[0]-a[0]); r=w*1.6+22
        s.poly([(e[0]+r*math.cos(q),e[1]+r*math.sin(q)),(e[0]+r*.85*math.cos(q+2.4),e[1]+r*.85*math.sin(q+2.4)),(e[0]+r*.85*math.cos(q-2.4),e[1]+r*.85*math.sin(q-2.4))],c,None,sh=False)
    def burst(s,x,y,r,fill,n=14,rot=0.0):
        if r<10: return
        s.poly([(x+(r if i%2==0 else r*.72)*math.cos(i*math.pi/n+rot),y+(r if i%2==0 else r*.72)*math.sin(i*math.pi/n+rot)) for i in range(2*n)],fill)
    def gear(s,x,y,r,fill,rot,n=10):
        if r<10: return
        p=[]
        for i in range(n*4):
            a=i*2*math.pi/(n*4)+rot; q=r if i%4<2 else r*.78; p.append((x+q*math.cos(a),y+q*math.sin(a)))
        s.poly(p,fill); s.circle(x,y,r*.3,s.bg,sh=False)
    def pop(s,x,y,t0,r=150,c=WHITE):
        q=(s.t-t0)/.35
        if 0<q<1:
            for i in range(10):
                a=i*.628; s.line([(x+r*(.4+.6*eo(q))*math.cos(a),y+r*(.4+.6*eo(q))*math.sin(a)),(x+r*(.55+.6*eo(q))*math.cos(a),y+r*(.55+.6*eo(q))*math.sin(a))],c,12*(1-q)+2)
    def confetti(s,seed,t0,n=90,cx=960,cy=520):
        q=s.t-t0
        if q<0: return
        r=random.Random(seed)
        for _ in range(n):
            a,v=r.random()*6.283,350+r.random()*900; x=cx+math.cos(a)*v*(1-math.exp(-2.2*q))/1.4; y=cy+math.sin(a)*v*(1-math.exp(-2.2*q))/2+110*q*q
            b=a+q*7; c=r.choice([YEL,RED,TEAL,WHITE,PINK,BLUE])
            if y<1100: s.line([(x,y),(x+28*math.cos(b),y+28*math.sin(b))],c,11)

# ---------- brand logo ----------
LOGO=Image.open(ROOT.parent/"brand"/"logo.jpg").convert("RGB")
def avatar(px):
    im=LOGO.crop((110,110,790,790)).resize((px,px),Image.LANCZOS).convert("RGBA")
    m=Image.new("L",(px*4,px*4),0); ImageDraw.Draw(m).ellipse([0,0,px*4-1,px*4-1],fill=255)
    im.putalpha(m.resize((px,px),Image.LANCZOS)); return im
def put_avatar(s,x,y,r):
    px=int(r*2*s.z*K)
    if px<8: return
    s.circle(x,y,r+9,SILVER,INK,6)
    a=avatar(px); s.im.paste(a,(int(s.X(x)-px/2),int(s.Y(y)-px/2)),a)
# the TD monogram as pieces (coordinates from the 900px logo)
PIECES=[([(162,362),(217,305),(461,304),(426,365)],(214,222,236),(-700,-200)),
 ([(284,365),(370,365),(370,527),(286,624)],(160,170,190),(-500,500)),
 ([(437,364),(492,306),(612,307),(616,365)],(206,214,230),(0,-600)),
 ([(612,307),(707,413),(708,483),(640,420),(616,365)],(130,140,162),(700,-300)),
 ([(640,420),(708,483),(574,626),(520,626),(640,497)],(182,192,212),(700,300)),
 ([(392,626),(447,566),(578,566),(520,626)],(218,226,240),(0,600))]
def monogram(s,cx,cy,scale,t0):
    for i,(p,c,(dx,dy)) in enumerate(PIECES):
        q=eo((s.t-t0-i*.09)/.55)
        if q<=0: continue
        o=1-q; pts=[(cx+(x-435)*scale+dx*o,cy+(y-465)*scale+dy*o) for x,y in p]
        s.poly(pts,c,(240,244,252),3,sh=False)

# ---------- scenes: each gets canvas s, at(i)=time word i is spoken, dur ----------
def hook(s,at,D):
    t=s.t; s.head("AAP KYA BHAROGE?",.15)
    s.box(960,410,1620,220,WHITE,back(t/.35))
    words=SENT; x=200
    for i,w in enumerate(words):
        if t>=at(i): s.text(x,410+(1-back((t-at(i))/.25))*40,w,82,INK,1,"lm")
        x+=s.tw(w,82)+24
    k=back((t-at(5)-.3)/.3); wob=1+.08*math.sin(t*8)
    s.box(1610,410,210,110,YEL,k*wob); s.text(1610,410,"?",90,INK,k*wob)
    for i,(x,y,c,w) in enumerate([(420,720,RED,8),(960,780,TEAL,10),(1500,710,PUR,11)]):
        t0=at(w); k=back((t-t0)/.35); yy=y+28*math.sin(t*4+i*2)
        s.circle(x,yy,115*k,c); s.text(x,yy,"?",150,WHITE,k); s.pop(x,y,t0,210)
    for i in range(9):
        x=330+i*150; dn=14 if int(t*9)%9==i else 0
        s.box(x+60,995+dn,120,80,CREAM,back((t-.04*i)/.3),14)
def bigidea(s,at,D):
    t=s.t; s.head("ASLI RAAZ",at(0))
    s.gear(560,560,230*back(t/.4),YEL,t*1.6); s.gear(880,720,150*back((t-.15)/.4),RED,-t*2.4,8); s.gear(820,380,100*back((t-.3)/.4),TEAL,-t*3.4,8)
    s.arrow((1010,560),(1180,560),WHITE,30,eo((t-at(4))/.3))
    k=back((t-at(5))/.35); s.box(1510,560,540,260,WHITE,k); s.text(1510,510,"AGLA WORD",68,INK,k); s.text(1510,610,"ANDAAZA",68,RED,back((t-at(6))/.3))
    s.pop(1510,560,at(5),380); s.text(960,960,"next-word prediction machine",52,WHITE,back((t-at(7))/.4))
def onebyone(s,at,D):
    t=s.t; s.head("EK TUKDA... PHIR AGLA",.15)
    jig=6*math.sin(t*50) if any(0<t-x<.18 for x in [at(8),at(9),at(10),at(2)]) else 0
    s.box(340+jig,545,440,430,CREAM,back(t/.35),40); s.text(340+jig,420,"AI PRINTER",54); s.rect(180+jig,520,500+jig,590,INK,12)
    for i,c in enumerate([GRN,YEL,RED]): s.circle(230+i*100,690,30 if int(t*6)%3==i else 24,c)
    s.rect(500,800,1850,860,NAVY,30)
    for x in range(560,1850,140): s.circle(x,830,22,WHITE,sh=False); s.line([(x,830),(x+18*math.cos(t*7),830+18*math.sin(t*7))],INK,6)
    for i,(w,x,t0) in enumerate([("Mujhe",800,at(2)),("lagta",1150,at(5)),("hai",1450,at(8)),("ki",1700,at(10))]):
        q=eo((t-t0)/.5)
        if q>0:
            cx=lerp(400,x,q); s.chip(cx,lerp(560,730,q),w,[WHITE,YEL,WHITE,PINK][i],64)
            if q<1: s.speed(cx-150,690,3,70)
def tokens(s,at,D):
    t=s.t
    s.rect(100,760,1820,830,NAVY,30)
    cut=at(2)
    for i,(w,c) in enumerate(zip(SENT,[YEL,WHITE,PINK,CREAM,TEAL,WHITE])):
        q=eo((t-cut-.12*i)/.3); x=240+i*288; x0=960+(i-2.5)*205; y=640-(90 if i in(1,3) else 0)*back((t-cut-.6)/.4)
        cx=lerp(x0,x,q); s.rect(cx-lerp(102,115,q),y-70,cx+lerp(102,115,q),y+80,c if q>0 else WHITE,int(18*q),sh=q>0); s.text(cx,y+5,w,lerp(52,62,q))
    for i in range(5):
        t0=cut+.12*i; gx=240+i*288+144; q=clamp((t-t0+.12)/.12); up=eio((t-t0-.5)/.5)*.45
        yb=lerp(250,575,q*q)-up*240
        s.line([(gx,200),(gx,yb-170)],INK,18); s.poly([(gx-55,yb-185),(gx+55,yb-185),(gx+55,yb-55),(gx,yb),(gx-55,yb-55)],(205,212,226))
        s.pop(gx,600,t0,120,YEL)
    s.head("CHOP! CHOP! = TOKENS",.15)
    s.text(960,950,"har tukda = 1 token",56,WHITE,back((t-at(10))/.35))
def numbers(s,at,D):
    t=s.t; s.head("WORDS = NUMBERS",.15)
    hits=[at(2),at(4),at(5),at(8)]
    y=0
    for h in hits:
        q=t-h
        if -.18<q<.3: y=max(y,130*(clamp((q+.18)/.18) if q<0 else 1-clamp(q/.3)))
    idx=sum(t>=h-.2 for h in hits); idx=max(0,idx-1)
    sx=lerp(290+max(0,idx-1)*445,290+idx*445,eo((t-hits[idx]+.3)/.2)) if idx else 290
    s.rect(sx-200,230+y,sx+200,400+y,CREAM,30); s.text(sx,315+y,"STAMP!",70,RED); s.rect(sx-60,400+y,sx+60,480+y,INK,10); s.rect(sx-180,480+y,sx+180,540+y,INK,10)
    for i,(w,n,c) in enumerate([("Chai","[0.8, 0.1]",YEL),("ke","[0.2, 0.5]",WHITE),("saath","[0.4, 0.9]",PINK),("mujhe","[0.6, 0.3]",CREAM)]):
        x=290+i*445; done=t>=hits[i]; sq=12 if 0<t-hits[i]<.12 else 0
        k=back((t-.1*i)/.35); s.box(x,830+sq,360+sq*3,200-sq,c,k); s.text(x,780+sq,w,60,INK,k)
        s.text(x,865+sq,n if done else "?",48,BLUE,back((t-hits[i])/.25) if done else k)
        s.pop(x,720,hits[i],170,YEL)
    s.text(960,1010,"(example numbers)",36,WHITE)
def wmap(s,at,D):
    t=s.t; s.head("WORD MAP",0)
    s.box(960,605,1660,750,CREAM,back(t/.4),40)
    if t<.3: return
    for x in range(250,1790,140): s.line([(x,250),(x,960)],(232,220,190),4)
    for y in range(330,980,140): s.line([(150,y),(1770,y)],(232,220,190),4)
    for i,(w,x,y,c,t0) in enumerate([("chai",520,480,ORG,at(5)),("coffee",760,620,ORG,at(7)),("doodh",420,720,ORG,at(3)),("cricket",1450,420,BLUE,at(9)),("bat",1620,600,BLUE,at(9)+.25),("match",1280,560,BLUE,at(9)+.45)]):
        q=eo((t-t0+.2)/.5)
        if q<=0: continue
        sx,sy=[(1900,100),(0,1100),(0,200),(100,1000),(1900,900),(900,0)][i]
        cx,cy=lerp(sx,x,q),lerp(sy,y,q)+6*math.sin(t*3+i)
        s.circle(cx,cy,46,c); s.text(cx,cy-90,w,56)
    s.arrow((590,520),(700,590),ORG,14,eo((t-at(8))/.3)); s.text(610,850,"PADOSI!",72,ORG,back((t-at(8))/.35))
    s.arrow((850,620),(1180,520),RED,14,eo((t-at(10))/.4)); s.text(1060,720,"bahut door",54,RED,back((t-at(10)-.2)/.35))
def attention(s,at,D):
    t=s.t; s.head("ATTENTION!",at(1))
    xs=[280,480,680,930,1200,1420,1650]
    tg=xs[int(t*2.4)%6] if t<at(7) else 280
    tg=lerp(tg,280,eo((t-at(7))/.3)) if t>=at(7) else tg
    if t>at(1): s.poly([(960,200),(1060,200),(tg+120,740),(tg-130,740)],YEL,None,sh=False)
    hot=t>=at(7)
    for i,wd in [(1,6),(3,6),(4,13),(2,18),(0,34)]:
        p=eo((t-at(9)-.1*i)/.5) if i else eo((t-at(7))/.45)
        if p<=0: continue
        a,b=xs[i],1650; h=120+(b-a)*.27
        s.line([(b-(b-a)*u/30,700-h*math.sin(math.pi*u/30)) for u in range(int(30*p)+1)],RED if i==0 else INK,wd+(4*math.sin(t*10) if i==0 else 0))
    for i,(x,w) in enumerate(zip(xs,SENT+["?"])):
        k=back((t-.07*i)/.3)*(1.3 if i==0 and hot else 1)
        s.chip(x,780,w,RED if i==0 and hot else YEL if i==6 else WHITE,58,k)
    s.pop(280,780,at(7),200,YEL); s.text(960,950,"moti line = zyada dhyan",60,WHITE,back((t-at(9))/.35))
def sub_button(s,x,y,t0click,k=1.0):
    done=s.t>=t0click; sq=1-.12*math.sin(math.pi*clamp((s.t-t0click+.08)/.22))
    s.box(x,y,620,170,(200,204,214) if done else (230,33,23),k*sq,85)
    s.text(x,y,"SUBSCRIBED" if done else "SUBSCRIBE",84,INK if done else WHITE,k*sq)
def bell(s,x,y,k,ring):
    if k<=.05: return
    a=.45*math.sin(ring*22)*math.exp(-ring*2.2) if ring>0 else 0
    def R(px,py): return (x+(px*math.cos(a)-py*math.sin(a))*k,y+(px*math.sin(a)+py*math.cos(a))*k)
    s.poly([R(*p) for p in [(-90,70),(-55,20),(-55,-45),(-30,-90),(30,-90),(55,-45),(55,20),(90,70)]],YEL)
    c=R(0,105); s.circle(c[0],c[1],28*k,YEL)
    if 0<ring<1.4:
        for sg in (-1,1): s.line([R(sg*120,-60),R(sg*165,0),R(sg*135,60)],WHITE,12)
def cursor(s,x,y,press=0):
    k=1-.18*press
    s.poly([(x+a*k,y+b*k) for a,b in [(0,0),(0,190),(50,145),(90,230),(140,208),(100,125),(170,120)]],WHITE)
def subscribe(s,at,D):
    t=s.t
    s.text(960,190,"RUKO!",170,WHITE,back(t/.3)*(1+.05*math.sin(t*14)),stroke=12)
    q=eo((t-at(1)+.3)/.5); cx=lerp(-900,960,q)
    s.rect(cx-760,320,cx+760,800,WHITE,60)
    put_avatar(s,cx-520,480,150); s.text(cx-300,440,"TechyDoseHub",112,INK,1,"lm"); s.text(cx-300,550,"tech, aasaan bhasha mein",52,(110,115,140),1,"lm")
    click=at(10)+.35
    sub_button(s,cx-90,690,click)
    bk=back((t-click-.25)/.35); bell(s,cx+380,680,.9*bk,t-click-.5)
    like=back((t-click-.6)/.35); s.circle(cx+620,690,78*like,BLUE)
    if like>.3: s.line([(cx+585,690),(cx+612,718),(cx+660,662)],WHITE,18)
    m=eio((t-at(9))/max(.3,click-at(9)))
    if t>at(9) and t<click+.9: cursor(s,lerp(1800,cx-20,m),lerp(1100,700,m),1 if 0<t-click<.15 else 0)
    s.pop(cx-90,690,click,420,YEL); s.confetti(3,click,110,cx-90,690)
def layers(s,at,D):
    t=s.t; s.head("LAYER ELEVATOR",0)
    s.box(960,620,880,790,CREAM,back(t/.4),20)
    lv=clamp((t-at(2))/(D-at(2)-.4))*5
    for i,c in enumerate([TEAL,BLUE,PUR,PINK,RED]):
        y=260+i*148; q=eo((t-.2-.1*i)/.35)
        if q<=0: continue
        lit=lv>=i
        s.rect(560,y,560+800*q,y+120,c if lit else mix(c,CREAM,.55),14,sh=False); s.text(680,y+60,"FLOOR %d"%(i+1),44,WHITE,q)
        for j in range(5):
            r=24+(10*abs(math.sin(t*9+j+i)) if int(lv)==i else 0); s.circle(880+j*100,y+60,r*q,YEL if lit and int(lv)==i else WHITE,sh=False)
    yy=260+min(lv,4)*148+60; s.box(1540,yy,200,130,YEL,1); s.text(1540,yy,"signal",48); s.line([(1360,yy),(1435,yy)],INK,10)
    s.text(270,620,"har floor:\nsamajh ++",60,WHITE,back((t-at(8))/.35))
def race(s,at,D):
    t=s.t; s.head("THE WORD RACE",0)
    go=at(3)
    for i,(w,x,c,p,sp) in enumerate([("biscuit",1420,GRN,"42%",1.0),("pakora",1100,BLUE,"31%",.85),("samosa",760,PUR,"18%",.7),("cement",330,RED,"<1%",.4)]):
        y=300+i*180; s.rect(80,y-65,1840,y+65,(90,96,120),20)
        mv=(t*500)%150 if t>go else 0
        for q in range(130,1750,150): s.line([(q-mv*.4,y),(q+70-mv*.4,y)],WHITE,7)
        pr=eio((t-go)/(2.2)); cx=lerp(240,x,pr)+(8*math.sin(t*12+i) if pr<1 else 0)
        bnc=4*math.sin(t*30+i) if 0<pr<1 else 0
        s.box(cx,y-5+bnc,280,100,c,back((t-.08*i)/.3),22); s.text(cx,y-5+bnc,w,56,WHITE)
        for wx in (cx-85,cx+85):
            s.circle(wx,y+55,34,INK,WHITE,6,False); a=cx/20; s.line([(wx,y+55),(wx+22*math.cos(a),y+55+22*math.sin(a))],WHITE,6)
        if 0<pr<1: s.speed(cx-160,y-45,3,90)
        s.text(cx+230,y,p,54,YEL,back((t-go-2.2)/.3),stroke=5)
    for r in range(14):
        for q in range(2): s.rect(1760+q*34,235+r*55,1794+q*34,289+r*55,INK if (r+q)%2 else WHITE,0,None,sh=False)
    s.confetti(8,at(7),60,1500,300); s.text(960,1000,"example numbers",36,WHITE)
def spin(s,at,D):
    t=s.t; s.head("LUCKY SPIN",0)
    seg=[("biscuit",GRN,0,151),("pakora",BLUE,151,263),("samosa",PUR,263,328),("other",ORG,328,360)]
    stop=at(9)+.2; final=360*5-205
    ang=final*eo(t/stop) if t<stop else final
    k=back(t/.4); cx,cy=720,625
    s.circle(cx,cy,350*k,WHITE)
    def pt(a,r): m=math.radians(a-90+ang); return (cx+r*k*math.cos(m),cy+r*k*math.sin(m))
    for w,c,a,b in seg:
        s.poly([(cx,cy)]+[pt(u,322) for u in range(a,b,4)]+[pt(b,322)],c,INK,6,False)
    for w,c,a,b in seg:
        p=pt((a+b)/2,220); s.text(p[0],p[1],w,44,WHITE,k,stroke=3)
    s.circle(cx,cy,60*k,YEL); wob=14*math.sin(t*34)*(1-clamp(t/stop)); s.poly([(680+wob,240),(760+wob,240),(720-wob,335)],RED)
    s.chip(1500,520,"aaj: biscuit",WHITE,62,back((t-at(3))/.35)); s.chip(1500,720,"kal: pakora",YEL,62,back((t-stop)/.35))
    s.pop(1500,720,stop,300,YEL); s.text(1500,900,"same sawaal,\nalag jawab",56,WHITE,back((t-stop-.3)/.35))
def training(s,at,D):
    t=s.t; 
    r=random.Random(9)
    for i in range(22):
        x,c=180+r.random()*1000,r.choice([RED,YEL,TEAL,PINK,WHITE]); t0=.15+i*.16
        q=(t-t0)/.9
        if 0<=q<1:
            e=q*q; cx=lerp(x,880,e); cy=lerp(150,690,e); w=150*(1-.5*e)
            a=math.sin(t*6+i)*.3
            def R(px,py): return (cx+px*math.cos(a)-py*math.sin(a),cy+px*math.sin(a)+py*math.cos(a))
            s.poly([R(-w/2,-w*.36),R(w/2,-w*.36),R(w/2,w*.36),R(-w/2,w*.36)],c); s.line([R(0,-w*.3),R(0,w*.3)],INK,6)
    s.head("SEEKHA KAHAN SE?",0)
    sh=8*math.sin(t*40) if t>1.0 else 0
    s.poly([(700+sh,650),(1220+sh,650),(1030,850),(890,850)],CREAM); s.arrow((960,860),(960,915),WHITE,30,eo((t-at(5))/.3))
    s.box(960,965,300,100,NAVY,back((t-at(5))/.35)); s.text(960,965,"MODEL",52,WHITE,back((t-at(5))/.35))
    k=back((t-at(8))/.4); s.box(1555,545,490,430,WHITE,k)
    if k>.6:
        s.text(1555,400,"andaaza",56)
        for i,h in enumerate([270,210,150,100,55]):
            g=eo((t-at(8)-.2-.18*i)/.3); s.rect(1350+i*85,720-h*g,1415+i*85,720,RED if i<2 else GRN,8,sh=False)
        s.text(1555,830,"galti kam hoti gayi",48,WHITE,back((t-at(10))/.3))
def human(s,at,D):
    t=s.t; s.head("INSAANON KA FEEDBACK",0)
    for x,lab,c,up,t0 in [(520,"Jawab A",WHITE,True,at(7)),(1400,"Jawab B",CREAM,False,at(9))]:
        sl=eo((t-.1)/.45); cx=lerp(-500 if up else 2400,x,sl)
        shk=10*math.sin(t*50)*(1-clamp((t-t0)/.4)) if t>t0 and not up else 0
        lift=30*back((t-t0)/.4) if up and t>t0 else 0
        s.rect(cx-320+shk,280-lift,cx+320+shk,640-lift,c,30); s.text(cx+shk,350-lift,lab,66)
        for i,w in enumerate([480,430,500]): s.rect(cx-250+shk,430+i*65-lift,cx-250+shk+w*eo((t-.4-.15*i)/.4),465+i*65-lift,(190,196,214),14,None,sh=False)
        k=back((t-t0)/.3); cy=830
        s.circle(x,cy,130*k,GRN if up else RED)
        if k>.3:
            if up: s.line([(x-60,cy),(x-15,cy+48),(x+65,cy-45)],WHITE,30)
            else: s.line([(x-48,cy-48),(x+48,cy+48)],WHITE,30); s.line([(x+48,cy-48),(x-48,cy+48)],WHITE,30)
        s.pop(x,cy,t0,230,YEL)
    s.text(960,460,"VS",110,WHITE,back((t-.5)/.3),stroke=9)
def loop(s,at,D):
    t=s.t; s.head("LOOP!",0)
    p=[(960+660*math.cos(i/50),600+320*math.sin(i/50)) for i in range(0,315)]
    s.line(p+[p[0]],NAVY,90); s.line(p+[p[0]],WHITE,8)
    a0=t*3.2; s.arrow((960+660*math.cos(a0-.12),600+320*math.sin(a0-.12)),(960+660*math.cos(a0),600+320*math.sin(a0)),YEL,44)
    for i,w in enumerate(["padho","gino","chuno","jodo","phir!"]):
        a=i*1.257+t*.9; s.chip(960+660*math.cos(a),600+320*math.sin(a),w,[YEL,WHITE,PINK,TEAL,CREAM][i],54,back((t-.1*i)/.3))
    s.chip(960,540,"...pasand hai",WHITE,70,back(t/.35))
    t0=at(3); q=eo((t-t0)/.45)
    if q>0: s.chip(lerp(1700,960,q),lerp(300,690,q),"biscuit!",YEL,80)
    s.pop(960,690,at(4),300,YEL); s.text(960,840,"JAWAB TAIYAAR!",70,WHITE,back((t-at(10))/.35),stroke=6); s.confetti(5,at(10),70,960,700)
def fast(s,at,D):
    t=s.t; s.head("SUPER FAST!",0)
    k=back(t/.4); s.circle(560,600,300*k,WHITE)
    for i in range(12): a=i*math.pi/6; s.line([(560+240*k*math.cos(a),600+240*k*math.sin(a)),(560+270*k*math.cos(a),600+270*k*math.sin(a))],INK,12)
    a=-1.571+t*9; s.line([(560,600),(560+215*k*math.cos(a),600+215*k*math.sin(a))],RED,24); s.circle(560,600,30,INK); s.rect(520,240,600,300,INK)
    for i,w in enumerate(["Mujhe","chai","ke","saath","biscuit","pasand","hai","aur"]):
        ph=(t*1.25+i*.37)%1.6
        x=-200+ph*1700+900; y=320+(i%6)*125
        if 900<x<2100: s.chip(x,y,w,[WHITE,YEL][i%2],56); s.speed(x-150,y-35,3,130)
def twist(s,at,D):
    t=s.t; s.head("RUKO... SAHI HAI?",0)
    k=back(t/.4); s.box(705,535,890,530,WHITE,k,36)
    if k>.7: s.poly([(420,795),(420,910),(560,795)],WHITE,INK,7,False)
    s.text(705,370,"2 + 2 = 5",130,INK,k); s.text(705,540,"100% pakka!",90,RED,back((t-at(3))/.3)); s.text(705,690,"(AI, poore confidence se)",44,INK,k)
    p=eo((t-at(6))/.25)
    if p>0: s.line([(330,320),(lerp(330,1080,p),lerp(320,460,p))],RED,26)
    q=back((t-at(9))/.35); s.burst(1490,520,290*q,YEL,14,t*.6); s.text(1490,520,"CHECK\nKARO!",92,INK,q); s.pop(1490,520,at(9),420,WHITE)
def tagline(s,at,D):
    t=s.t
    # brand set: soft floor light, then the TD assembles
    for i in range(14): s.d.ellipse([s.X(960-700+i*40),s.Y(900-90+i*5),s.X(960+700-i*40),s.Y(900+90-i*5)],fill=mix(BRAND,FLOOR,i/14))
    lift=eio((t-(1.55 if LIGHT else 1.0))/.55); monogram(s,960,lerp(520,255,lift),lerp(1.15,.78,lift),.8 if LIGHT else .05)
    al=eo((t-.62)/.3)*(1-eio((t-1.05)/.3)) if not LIGHT else back((t-.1)/.35)*(1-eio((t-.72)/.22))
    if al>.02 and LIGHT: put_avatar(s,960,520,190*al)
    elif al>.02:
        px=int(900*1.15*s.z*K); im=LOGO.resize((px,px),Image.BILINEAR)
        m=Image.new("L",(225,225),0); ImageDraw.Draw(m).ellipse([22,30,203,200],fill=255)
        from PIL import ImageFilter
        m=m.filter(ImageFilter.GaussianBlur(16)).point(lambda v:int(v*al)).resize((px,px),Image.BILINEAR)
        s.im.paste(im,(int(s.X(960-435*1.15)),int(s.Y(520-465*1.15))),m)
    rows=[(["STAY","TUNED","FOR","ONE","TECH","DOSE"],520,96,0),(["which","makes","you"],645,72,6),(["SMARTER","every","day!"],775,120,9)]
    for words,y,size,base in rows:
        gap=28; tot=sum(s.tw(w,size) for w in words)+gap*(len(words)-1); x=960-tot/2
        for j,w in enumerate(words):
            i=base+j; ww=s.tw(w,size); t0=max(at(i),(1.7 if LIGHT else 1.25)+i*.02); q=(t-t0)/.28
            if q>0:
                c=YEL if w=="SMARTER" else (SILVER if base==6 else WHITE)
                k=1+(1-eo(q))*1.4
                s.text(x+ww/2,y+(1-back(q))*50,w,size,mix(BRAND,c,clamp(q*2)),k)
            x+=ww+gap
    sm=max(at(9),1.3)
    if t>sm+.2:
        p=eo((t-sm-.2)/.45); tot=sum(s.tw(w,120) for w in ["SMARTER","every","day!"])+56; x0=960-tot/2
        s.line([(x0,850),(x0+s.tw("SMARTER",120)*p,850)],YEL,14); s.pop(x0+s.tw("SMARTER",120)/2,775,sm,330,YEL)
    end=at(11)+.9
    k=back((t-end)/.4)
    if k>.05:
        put_avatar(s,520,985,72*k); s.text(625,985,"TechyDoseHub",62,WHITE,k,"lm")
        click=end+1.3; sub_button(s,1330,985,click,.78*k); bell(s,1660,975,.6*k,t-click-.2)
        m=eio((t-end-.5)/.8)
        if t>end+.5 and t<click+1.2: cursor(s,lerp(1900,1390,m),lerp(1200,995,m),1 if 0<t-click<.15 else 0)
        s.pop(1330,985,click,330,YEL)
    sw=(t-1.9)/.7
    if 0<sw<1:
        x=lerp(-200,2100,sw); s.line([(x,160),(x-90,340)],mix(BRAND,WHITE,.55),14)

SCENES=[(hook,BLUE),(bigidea,PUR),(onebyone,TEAL),(tokens,RED),(numbers,NAVY),(wmap,GRN),(attention,PUR),(subscribe,RED),(layers,BLUE),
 (race,GRN),(spin,PUR),(training,ORG),(human,TEAL),(loop,BLUE),(fast,ORG),(twist,NAVY),(tagline,BRAND)]
NAMES=[f.__name__ for f,_ in SCENES]

def plan():
    sc=json.load(open(ROOT/"scenes.json",encoding="utf-8")); plans=[]; start=0.0; voiced=True
    for i,q in enumerate(sc):
        mp3=ROOT/"audio"/f"scene{q['id']}.mp3"; words=q["text"].split(); lead=.25
        if mp3.exists():
            a=np.frombuffer(subprocess.run([FF,"-v","error","-i",str(mp3),"-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True,check=True).stdout,np.float32)
            al=json.loads((ROOT/"audio"/f"scene{q['id']}.json").read_text(encoding="utf-8"))
            assert len(al)==len(words),(q["id"],len(al),len(words))
            ws=[lead+w["start"] for w in al]; we=[lead+w["end"] for w in al]; alen=we[-1]+.1
            alen=max(alen,lead+len(a)/SR-.35)
        else:
            voiced=False; a=None; L=len(q["tts"])/11.6; acc=0; ws=[];we=[]; tot=sum(len(w)+1 for w in words)
            for w in words: ws.append(lead+L*acc/tot); acc+=len(w)+1; we.append(lead+L*acc/tot)
            alen=lead+L
        extra={"subscribe":1.6,"tagline":4.2}.get(NAMES[i],.45)
        n=round((alen+extra)*FPS); plans.append(dict(i=i,words=words,ws=ws,we=we,dur=n/FPS,n=n,start=start,audio=a,lead=lead)); start+=n/FPS
    return plans,start,voiced

def captions(im,pl,t):
    if NAMES[pl["i"]]=="tagline": return
    words=pl["words"]; groups=[]; g=[]
    for j,w in enumerate(words):
        g.append(j)
        if len(g)>=6 or w[-1] in ".!?:" and len(g)>=2 or len(" ".join(words[k] for k in g))>34: groups.append(g); g=[]
    if g: groups.append(g)
    cur=None
    for g in groups:
        if pl["ws"][g[0]]-.1<=t: cur=g
    if cur is None or t>pl["we"][cur[-1]]+.5: return
    d=ImageDraw.Draw(im); f=font(50); sp=16
    tot=sum(f.getlength(words[j]) for j in cur)+sp*(len(cur)-1); x=960-tot/2
    d.rounded_rectangle([x-36,978,x+tot+36,1054],38,fill=(14,16,30))
    for j in cur:
        w=words[j]; ww=f.getlength(w); on=pl["ws"][j]<=t<(pl["ws"][j+1] if j+1<len(words) else 1e9)
        if on: d.rounded_rectangle([x-8,985,x+ww+8,1047],14,fill=YEL)
        d.text((x,1016),w,font=f,fill=INK if on else WHITE,anchor="lm"); x+=ww+sp

WM=None
def frame(plans,pi,t):
    global WM
    pl=plans[pi]; fn,bg=SCENES[pi]; D=pl["dur"]
    at=lambda i: pl["ws"][min(i,len(pl["ws"])-1)]
    zoom=1+.035*clamp(t/D)+.05*(1-eo(t/.4))
    shake=(0,0)
    hits={"tokens":[at(2)],"numbers":[at(2),at(4),at(5),at(8)],"twist":[at(6),at(9)],"human":[at(9)],"tagline":[at(9)]}.get(NAMES[pi],[])
    for h in hits:
        if 0<t-h<.3:
            a=14*(1-(t-h)/.3); shake=(a*math.sin(t*90),a*math.cos(t*77))
    s=C(bg,pi,t,zoom,shake); fn(s,at,D)
    im=s.im.reduce(K); captions(im,pl,t)
    if NAMES[pi] not in ("subscribe","tagline"):
        if WM is None: WM=avatar(96)
        im.paste(WM,(1792,34),WM)
    # transition: slanted bars sweep in at the end of a scene and out at the start of the next
    def bars(p,out,col):
        d=ImageDraw.Draw(im)
        for j,c in enumerate([WHITE,YEL,col]):
            q=clamp(p*1.35-j*.17)
            if q<=0: continue
            e=eio(q)
            if not out: x0,x1=-300,lerp(-300,2250,e)
            else: x0,x1=lerp(-300,2250,e),2250
            d.polygon([(x0,0),(x1,0),(x1-240,1080),(x0-240,1080)],fill=c)
    T=.22
    if pi<len(plans)-1 and t>D-T: bars((t-(D-T))/T,False,SCENES[pi+1][1])
    if pi>0 and t<T:
        d=ImageDraw.Draw(im); e=eio(t/T)
        for j,c in enumerate([bg,YEL,WHITE]):
            x0=lerp(-300,2250,clamp(e*1.3-(2-j)*.0-j*.14)) 
            if x0<2240: d.polygon([(x0,0),(lerp(-300,2250,clamp(e*1.3-(j-1)*.14)) if j else 2250,0),((lerp(-300,2250,clamp(e*1.3-(j-1)*.14)) if j else 2250)-240,1080),(x0-240,1080)],fill=c)
    return im

def audio_mix(plans,total,path):
    n=int(total*SR)+SR; rng=np.random.default_rng(1); vo=np.zeros(n,np.float32); fx=np.zeros(n,np.float32)
    def add(buf,t,x,g=1.0):
        i=int(t*SR)
        if i<0: x=x[-i:]; i=0
        m=min(len(x),n-i)
        if m>0: buf[i:i+m]+=x[:m]*g
    tt=lambda L:np.arange(int(L*SR))/SR
    def whoosh():
        x=tt(.45); no=rng.standard_normal(len(x)).astype(np.float32); k=np.ones(24)/24; no=np.convolve(no,k,"same"); return (no*np.sin(np.pi*x/.45)**2).astype(np.float32)
    def pop(f=520):
        x=tt(.12); return (np.sin(2*np.pi*(f+900*x)*x)*np.exp(-x*38)).astype(np.float32)
    def boom():
        x=tt(.4); return (np.sin(2*np.pi*(90-70*x)*x)*np.exp(-x*9)).astype(np.float32)
    def click():
        x=tt(.05); return (rng.standard_normal(len(x))*np.exp(-x*160)).astype(np.float32)
    def ding():
        x=tt(1.1); return ((np.sin(2*np.pi*1320*x)+.5*np.sin(2*np.pi*1980*x))*np.exp(-x*4)).astype(np.float32)
    for pl in plans:
        st=pl["start"]; nm=NAMES[pl["i"]]; at=lambda i: pl["ws"][min(i,len(pl["ws"])-1)]
        if pl["audio"] is not None: add(vo,st+pl["lead"],pl["audio"])
        add(fx,st-.22,whoosh(),.55); add(fx,st+.05,pop(380),.18)
        ev={"hook":[at(8),at(10),at(11)],"bigidea":[at(5),at(6)],"onebyone":[at(2),at(5),at(8),at(10)],"wmap":[at(5),at(7),at(9),at(8)],
            "attention":[at(7),at(9)],"layers":[at(3),at(5),at(8)],"race":[at(3),at(7)],"human":[at(7),at(9)],"loop":[at(3),at(10)],"training":[at(5),at(8)],"spin":[at(9)+.2]}.get(nm,[])
        for j,e in enumerate(ev): add(fx,st+e,pop(480+90*j),.3)
        if nm=="tokens":
            for i in range(5): add(fx,st+at(2)+.12*i,click(),.5); add(fx,st+at(2)+.12*i,boom(),.25)
        if nm=="numbers":
            for e in [at(2),at(4),at(5),at(8)]: add(fx,st+e,boom(),.5)
        if nm=="twist": add(fx,st+at(6),whoosh(),.6); add(fx,st+at(9),boom(),.6)
        if nm=="spin":
            tk=0.0; stop=at(9)+.2
            while tk<stop: add(fx,st+tk,click(),.18); tk+=.05+.22*(tk/stop)**3
        if nm=="subscribe":
            c=at(10)+.35; add(fx,st+c,click(),.9); add(fx,st+c,pop(700),.4); add(fx,st+c+.5,ding(),.35)
        if nm=="tagline":
            for i in range(6): add(fx,st+.05+i*.09+.4,click(),.35)
            add(fx,st+1.0,whoosh(),.6); add(fx,st+at(9),boom(),.7); c=at(11)+.9+1.3; add(fx,st+c,click(),.9); add(fx,st+c+.2,ding(),.4)
    # light original background beat
    mu=np.zeros(n,np.float32); beat=60/104; t=0.0; b=0
    bass=[55,55,65.4,49]
    def kick():
        x=tt(.18); return (np.sin(2*np.pi*(110-260*x)*x)*np.exp(-x*22)).astype(np.float32)
    def hat():
        x=tt(.05); no=rng.standard_normal(len(x)); return (np.diff(no,prepend=0)*np.exp(-x*110)).astype(np.float32)
    def pluck(f,L=.28):
        x=tt(L); return ((np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x))*np.exp(-x*9)).astype(np.float32)
    while t<total:
        add(mu,t,kick(),.55); add(mu,t+beat/2,hat(),.25)
        r=bass[(b//8)%4]; add(mu,t,pluck(r*2),.5)
        if b%2: add(mu,t+beat/2,pluck(r*[6,8,9,12][(b//2)%4]),.14)
        t+=beat; b+=1
    peak=np.abs(vo).max()
    if peak>0: vo*=.85/peak
    mix_=vo+fx*.32+mu*(.085 if peak>0 else .2)
    fade=np.ones(n,np.float32); e=int(total*SR); fade[e-SR:e]=np.linspace(1,0,SR); fade[e:]=0
    mix_=np.clip(mix_*fade,-.98,.98)[:e]
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix_*32767).astype(np.int16).tobytes())

def render_part(args):
    pi,path=args; plans,_,_=plan()
    p=subprocess.Popen([FF,"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",str(path)],stdin=subprocess.PIPE)
    for f in range(plans[pi]["n"]): p.stdin.write(frame(plans,pi,f/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0
    return pi

if __name__=="__main__":
    plans,total,voiced=plan(); print("length %.1f voiced %s"%(total,voiced))
    if "--stills" in sys.argv:
        dest=Path(sys.argv[sys.argv.index("--stills")+1]); fr=float(sys.argv[sys.argv.index("--stills")+2])
        cols=3; sh=Image.new("RGB",(640*cols,360*6),(255,0,255))
        for i,pl in enumerate(plans): sh.paste(frame(plans,i,pl["dur"]*fr).resize((640,360)),((i%cols)*640,(i//cols)*360))
        sh.save(dest); sys.exit()
    from multiprocessing import Pool
    parts=[OUT/f"part{i:02d}.mp4" for i in range(len(plans))]
    with Pool(4) as pool:
        for i in pool.imap_unordered(render_part,[(i,parts[i]) for i in range(len(plans))]): print("scene",i+1,flush=True)
    (OUT/"list.txt").write_text("".join(f"file '{p.name}'\n" for p in parts))
    audio_mix(plans,total,OUT/"mix.wav")
    name="techydosehub_next_word"+("" if voiced else "_PREVIEW_no_voice")+".mp4"
    subprocess.run([FF,"-y","-v","error","-f","concat","-safe","0","-i",str(OUT/"list.txt"),"-i",str(OUT/"mix.wav"),"-c:v","copy","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","44100","-c:a","aac","-b:a","192k","-shortest",str(OUT/name)],check=True)
    for p in parts: p.unlink()
    (OUT/"list.txt").unlink(); (OUT/"mix.wav").unlink(); print("done",OUT/name)
