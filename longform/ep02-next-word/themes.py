import random, math
from PIL import Image, ImageDraw, ImageFont
import video as V
THEMES=[("A","Brand Black (matches your TD logo)",(9,13,24),False),
        ("B","Deep Navy",(27,36,70),False),
        ("C","Warm Cream",(250,243,228),True),
        ("D","Clean Light Grey",(235,238,244),True)]
BASE=V.C
def make(bg,light):
    class T(BASE):
        def __init__(s,_,seed,t,zoom=1.0,shake=(0,0)):
            V.BRAND=(1,2,3); super().__init__(bg,seed,t,zoom,shake)   # one background for every scene
            V.BRAND=bg
            if light:   # redraw faint decorations darker on light paper
                s.d.rectangle([0,0,V.W*V.K,V.H*V.K],fill=bg)
        def onbg(s,x,y):
            X,Y=int(s.X(x)),int(s.Y(y))
            return 0<=X<s.im.width and 0<=Y<s.im.height and s.im.getpixel((X,Y))==bg
        def fix(s,c,x,y):
            if not s.onbg(x,y): return c
            if light and c in (V.WHITE,V.SILVER): return V.INK
            if light and c==V.YEL: return (214,120,0)
            if not light and c in (V.INK,V.NAVY): return V.SILVER
            return c
        def text(s,x,y,t,size,c=V.INK,k=1.0,anchor="mm",stroke=0,sc=V.INK):
            if stroke and light and s.onbg(x,y): c,stroke=(V.INK if c==V.WHITE else (214,120,0) if c==V.YEL else c),0
            else:
                px=x+(4 if anchor=="lm" else 0); c=s.fix(c,px,y)
            super().text(x,y,t,size,c,k,anchor,stroke,sc)
        def line(s,p,c=V.INK,w=8):
            if len(p)>1:
                m=len(p)//2; q=((p[0][0]+p[1][0])/2,(p[0][1]+p[1][1])/2) if len(p)==2 else p[m]
                c=s.fix(c,*q)
            super().line(p,c,w)
        def poly(s,p,fill,edge=V.INK,w=7,sh=True):
            if edge is None: fill=s.fix(fill,sum(a for a,_ in p)/len(p),sum(b for _,b in p)/len(p))
            super().poly(p,fill,edge,w,sh)
    return T
if __name__=="__main__":
    plans,_,_=V.plan(); import json; titles=[q["name"] for q in json.load(open("scenes.json",encoding="utf-8"))]; F=lambda n:ImageFont.truetype("C:/Windows/Fonts/bahnschrift.ttf",n)
    pieces=list(V.PIECES)
    for key,name,bg,light in THEMES:
        V.C=make(bg,light); V.SCENES=[(f,bg) for f,_ in V.SCENES]; V.BRAND=bg
        V.FLOOR=(214,218,228) if light else (40,58,96)
        V.PIECES=[(p,(int(c[0]*.25),int(c[1]*.27),int(c[2]*.34)) if light else c,d) for p,c,d in pieces]
        sheet=Image.new("RGB",(1960,110+6*400),(255,255,255) if not light else (60,64,80)); d=ImageDraw.Draw(sheet)
        ink=(20,24,44) if not light else (255,255,255)
        d.text((980,55),"STORYBOARD %s:  %s"%(key,name),font=F(52),fill=ink,anchor="mm")
        for i,pl in enumerate(plans):
            x=13+(i%3)*649; y=110+(i//3)*400
            sheet.paste(V.frame(plans,i,pl["dur"]*.85).resize((636,358),Image.LANCZOS),(x,y))
            d.text((x+2,y+378),"%d  %s"%(i+1,titles[i]),font=F(24),fill=ink,anchor="lm")
        # spare cell: background swatch
        x=13+2*649; y=110+5*400
        d.rectangle([x,y,x+636,y+358],fill=bg,outline=(140,146,165),width=4)
        d.text((x+318,y+179),"ONE BACKGROUND\n#%02X%02X%02X"%bg,font=F(40),fill=(20,24,44) if light else (255,255,255),anchor="mm",align="center")
        sheet.save("storyboard_%s.png"%key); print("saved",key)
