"""Approved look C (warm cream) with the upgraded motion: virtual camera, kinetic titles,
squash and stretch, shockwaves, camera transitions with motion blur, 60 fps."""
import math, os, random, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
import video as V
import numpy as np
import themes

BG=(250,243,228)
V.FPS=60; FPS=60; W,H,K=V.W,V.H,V.K
V.LIGHT=True; V.BRAND=BG; V.FLOOR=(226,214,190)
V.PIECES=[(p,(int(c[0]*.25),int(c[1]*.27),int(c[2]*.34)),d) for p,c,d in V.PIECES]
Base=themes.make(BG,True)
CAM=(960,540,1.0); SHAKE=(0,0); HEADS=[]

class Pro(Base):
    def __init__(s,_,seed,t,zoom=1.0,shake=(0,0)):
        super().__init__(BG,seed,t)
        V.BRAND=BG
        # drifting dot grid: moves against the camera for depth
        fx,fy,z=CAM; d=s.d; step=90
        ox=(-(fx-960)*.25-t*9)%step; oy=(-(fy-540)*.25-t*6)%step
        for i in range(-1,23):
            for j in range(-1,14):
                x,y=(i*step+ox)*K,(j*step+oy)*K; d.ellipse([x-5,y-5,x+5,y+5],fill=(237,229,211))
        s.z=.89*z; s.ox=960-fx*s.z+SHAKE[0]; s.oy=506-fy*s.z+SHAKE[1]
    def onbg(s,x,y):
        X,Y=int(s.X(x)),int(s.Y(y))
        if not (0<=X<s.im.width and 0<=Y<s.im.height): return False
        return sum(abs(a-b) for a,b in zip(s.im.getpixel((X,Y)),BG))<60
    def head(s,t,at=0.0): HEADS.append((t,at))
    # squash and stretch on every pop-in
    def box(s,x,y,w,h,fill,k=1.0,r=24,**kw):
        if k<=.02: return
        kx,ky=k**.6,k**1.5
        s.rect(x-w/2*kx,y-h/2*ky,x+w/2*kx,y+h/2*ky,fill,r,**kw)
    def pop(s,x,y,t0,r=150,c=V.WHITE):
        q=(s.t-t0)/.55
        if not 0<q<1: return
        e=V.eo(q); col=(240,79,69) if c in (V.WHITE,V.YEL) else c
        ring=[(x+r*e*math.cos(a/40*6.2832),y+r*e*math.sin(a/40*6.2832)) for a in range(41)]
        V.C.__mro__[0]; V_line=V_BASE.line
        V_line(s,ring,V.mix(col,BG,q),18*(1-q)+1)
        for i in range(12):
            a=i*.5236+.2; p0,p1=r*(.5+.8*e),r*(.75+.85*e)
            V_line(s,[(x+p0*math.cos(a),y+p0*math.sin(a)),(x+p1*math.cos(a),y+p1*math.sin(a))],[V.YEL,(240,79,69),V.TEAL][i%3],14*(1-q)+1)
            s.circle(x+r*1.15*e*math.cos(a+.26),y+r*1.15*e*math.sin(a+.26),11*(1-q),V.BLUE,None,sh=False)

V_BASE=V.C          # plain drawing class, without theme colour swaps
V.C=Pro
V.SCENES=[(f,BG) for f,_ in V.SCENES]

# ---------- camera: (word index or seconds, focus x, focus y, zoom) ----------
def W_(i): return ("w",i)
CAMS={
 "hook":[(0,960,430,1.22),(W_(7),960,560,1.0),(W_(10),960,650,1.12)],
 "bigidea":[(0,720,600,1.22),(W_(4),1320,570,1.2),(W_(7),960,570,1.02)],
 "onebyone":[(0,520,590,1.3),(W_(5),1000,640,1.18),(W_(8),1300,650,1.18),(W_(11),960,560,1.0)],
 "tokens":[(0,960,600,1.04),(W_(2),960,620,1.14),(W_(9),960,560,1.0)],
 "numbers":[(0,960,560,1.0),(W_(2),520,640,1.25),(W_(4),880,640,1.25),(W_(5),1260,640,1.25),(W_(8),1500,640,1.25),(W_(10),960,570,1.0)],
 "wmap":[(0,960,570,1.0),(W_(3),620,600,1.3),(W_(9),1340,540,1.3),(W_(10),960,600,1.0)],
 "attention":[(0,960,560,1.0),(W_(7),560,700,1.28),(W_(9),960,590,1.02)],
 "subscribe":[(0,960,520,1.0),(W_(8),900,600,1.18),(("w+",10,1.2),960,540,1.02)],
 "layers":[(0,960,470,1.16),(W_(5),960,640,1.2),(W_(8),900,760,1.14),(W_(11),960,590,1.0)],
 "race":[(0,640,600,1.2),(W_(3),960,600,1.1),(W_(7),1300,480,1.25),(W_(9),960,580,1.0)],
 "spin":[(0,780,610,1.2),(W_(6),720,560,1.3),(W_(9),1320,640,1.18),(("w+",9,1.6),960,580,1.0)],
 "training":[(0,760,520,1.18),(W_(5),900,780,1.22),(W_(8),1420,560,1.22),(W_(11),960,570,1.0)],
 "human":[(0,960,560,1.0),(W_(7),640,610,1.2),(W_(9),1280,610,1.2),(("w+",11,.3),960,570,1.0)],
 "loop":[(0,960,600,.98),(W_(3),960,640,1.24),(W_(8),960,600,1.0),(W_(10),960,720,1.14)],
 "fast":[(0,620,600,1.24),(W_(5),1080,600,1.08),(W_(10),1300,600,1.18)],
 "twist":[(0,720,520,1.2),(W_(6),720,480,1.3),(W_(9),1420,530,1.24),(("w+",11,.4),960,540,1.0)],
 "tagline":[(0,960,540,1.02)],
}
def camera(name,pl,t):
    at=lambda i: pl["ws"][min(i,len(pl["ws"])-1)]
    keys=[]
    for k,x,y,z in CAMS[name]:
        if isinstance(k,tuple): k=at(k[1])+(k[2] if k[0]=="w+" else -.15)
        keys.append((k,x,y,z))
    cur=list(keys[0][1:])
    for k,x,y,z in keys[1:]:
        q=V.eio(V.eio((t-k)/.75))
        cur=[a+(b-a)*q for a,b in zip(cur,(x,y,z))]
    fx=960+(cur[0]-960)*.3; fy=540+(cur[1]-540)*.12
    z=1+(cur[2]-1)*.4; z*=1+.012*V.clamp(t/pl["dur"])
    return (fx,fy,z)

def title(im,t):
    """Headline drawn over the camera: marker swipe, then letters drop in one by one."""
    for text,at in HEADS:
        q=t-at
        if q<0: continue
        d=ImageDraw.Draw(im); size=84; f=V.font(size); w=f.getlength(text); x=960-w/2
        bar=V.eo((q-.05)/.4)
        d.rounded_rectangle([x-34,62,x-34+(w+68)*bar,178],28,fill=(255,205,54))
        d.rounded_rectangle([x-34,166,x-34+(w+68)*V.eo((q-.2)/.45),178],6,fill=(240,79,69))
        for i,ch in enumerate(text):
            p=(q-.1-i*.022)/.32
            if p>0:
                d.text((x+f.getlength(text[:i]),120-(1-V.back(p))*70),ch,font=V.font(size*(.6+.4*V.back(p))),fill=V.INK,anchor="lm")

WM=None
def scene(plans,pi,t):
    """One scene's picture (no captions), plus its title."""
    global CAM,SHAKE
    pl=plans[pi]; fn,_=V.SCENES[pi]; name=V.NAMES[pi]
    at=lambda i: pl["ws"][min(i,len(pl["ws"])-1)]
    CAM=camera(name,pl,t); SHAKE=(0,0)
    hits={"tokens":[at(2),at(2)+.24,at(2)+.48],"numbers":[at(2),at(4),at(5),at(8)],"twist":[at(6),at(9)],"human":[at(9)],"tagline":[at(9)],"hook":[at(10)],"subscribe":[at(10)+.35]}.get(name,[])
    for h in hits:
        if 0<t-h<.35:
            a=18*(1-(t-h)/.35)**2; SHAKE=(a*math.sin(t*95),a*math.cos(t*81))
    HEADS.clear(); s=V.C(BG,pi,t); fn(s,at,pl["dur"])
    im=s.im.reduce(K); title(im,t); return im

def whole(x): return int(round(x))
def transition(a,b,u,kind):
    e=V.eio(V.eio(u)) ; out=Image.new("RGB",(W,H),BG)
    if kind==0:      # whip pan left
        out.paste(a,(whole(-W*e),0)); out.paste(b,(whole(W*(1-e)),0))
    elif kind==1:    # whip pan up
        out.paste(a,(0,whole(-H*e))); out.paste(b,(0,whole(H*(1-e))))
    else:            # zoom through
        def scaled(im,z):
            w,h=whole(W*z),whole(H*z); c=Image.new("RGB",(W,H),BG); c.paste(im.resize((w,h),Image.BILINEAR),((W-w)//2,(H-h)//2)); return c
        out=Image.blend(scaled(a,1+1.6*e),scaled(b,.55+.45*e),V.clamp((u-.3)/.4))
    return out

def smear(im,L,axis):
    a=np.asarray(im,np.float32); n=a.shape[axis]
    pad=[(0,0)]*3; pad[axis]=(L//2+1,L-L//2)
    c=np.cumsum(np.pad(a,pad,mode="edge"),axis=axis,dtype=np.float64)
    hi=np.take(c,range(L,L+n),axis=axis); lo=np.take(c,range(0,n),axis=axis)
    return Image.fromarray(((hi-lo)/L).clip(0,255).astype(np.uint8))

def overlay(im,plans,pi,t,total):
    global WM
    V.captions(im,plans[pi],t)
    d=ImageDraw.Draw(im); g=plans[pi]["start"]+t
    d.rectangle([0,1070,W,1080],fill=(232,222,200)); d.rectangle([0,1070,W*g/total,1080],fill=(240,79,69))
    if V.NAMES[pi] not in ("subscribe","tagline"):
        if WM is None: WM=V.avatar(92)
        im.paste(WM,(1796,36),WM)
    return im

TD=.5
def frame(plans,pi,t,total,prev=None):
    if pi>0 and t<TD:
        if prev is None: prev=scene(plans,pi-1,plans[pi-1]["dur"]-1/FPS)
        b=scene(plans,pi,t); kind=(pi-1)%3; u=t/TD
        im=transition(prev,b,u,kind)
        if kind<2:
            ease=lambda v: V.eio(V.eio(v))
            L=int(abs(ease(u+.5/FPS/TD)-ease(u-.5/FPS/TD))*(W if kind==0 else H)*.8)
            if L>3: im=smear(im,L,1 if kind==0 else 0)
    else: im=scene(plans,pi,t)
    return overlay(im,plans,pi,t,total)

def render_part(args):
    pi,path=args; plans,total,_=V.plan()
    p=subprocess.Popen([V.FF,"-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","medium","-crf","19","-pix_fmt","yuv420p",str(path)],stdin=subprocess.PIPE)
    prev=scene(plans,pi-1,plans[pi-1]["dur"]-1/FPS) if pi else None
    for f in range(plans[pi]["n"]): p.stdin.write(frame(plans,pi,f/FPS,total,prev).tobytes())
    p.stdin.close(); assert p.wait()==0
    return pi

if __name__=="__main__":
    plans,total,voiced=V.plan(); assert voiced; OUT=V.OUT
    print("length %.1f cpus %s"%(total,os.cpu_count()))
    if "--stills" in sys.argv:
        dest=sys.argv[sys.argv.index("--stills")+1]; fracs=[.12,.45,.82]
        sh=Image.new("RGB",(1440,270*len(plans)))
        for i,pl in enumerate(plans):
            for j,fr in enumerate(fracs): sh.paste(frame(plans,i,pl["dur"]*fr,total).resize((480,270)),(j*480,i*270))
        sh.crop((0,0,1440,270*9)).save(dest+"/h1.png"); sh.crop((0,270*9,1440,270*17)).save(dest+"/h2.png")
        tr=Image.new("RGB",(1440,540))
        for i,(pi,t) in enumerate([(1,.12),(1,.25),(2,.18),(2,.3),(3,.2),(3,.3)]): tr.paste(frame(plans,pi,t,total).resize((480,270)),((i%3)*480,(i//3)*270))
        tr.save(dest+"/h3.png"); sys.exit()
    from multiprocessing import Pool
    parts=[OUT/f"part{i:02d}.mp4" for i in range(len(plans))]
    with Pool(max(2,min(8,(os.cpu_count() or 4)-2))) as pool:
        for i in pool.imap_unordered(render_part,[(i,parts[i]) for i in range(len(plans))]): print("scene",i+1,flush=True)
    (OUT/"list.txt").write_text("".join(f"file '{p.name}'\n" for p in parts))
    V.audio_mix(plans,total,OUT/"mix.wav")
    name=OUT/"techydosehub_next_word_C.mp4"
    subprocess.run([V.FF,"-y","-v","error","-f","concat","-safe","0","-i",str(OUT/"list.txt"),"-i",str(OUT/"mix.wav"),"-c:v","copy","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar","44100","-c:a","aac","-b:a","192k","-shortest",str(name)],check=True)
    for p in parts: p.unlink()
    (OUT/"list.txt").unlink(); (OUT/"mix.wav").unlink(); print("done",name)
