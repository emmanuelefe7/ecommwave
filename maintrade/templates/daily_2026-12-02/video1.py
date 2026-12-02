import sys, subprocess, numpy as np, math
sys.path.insert(0, sys.argv[2])
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import music as M
S=sys.argv[1]; W,H=1080,1920; FPS=30; DUR=15.0
F='/usr/share/fonts/truetype/google-fonts/ofl/'; ANTON=F+'anton/Anton-Regular.ttf'
INTERB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; INTER='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
def fnt(p,s,_c={}):
    k=(p,s)
    if k not in _c: _c[k]=ImageFont.truetype(p,s)
    return _c[k]
cols=[('01','CARDINAL RED','ls_cardinal'),('02','CHARCOAL','ls_charcoal'),('03','INDIGO','ls_indigo'),('04','ORANGE','ls_orange'),('05','ROYAL','ls_royal'),('06','SAND','ls_sand')]
G={}
for n,name,f in cols:
    g=Image.open(f'{S}/cut/{f}.png').convert('RGBA'); a=g.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)); g.putalpha(a)
    g=g.crop(g.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
    arr=np.array(g).astype(float); m=arr[...,3]>200
    # garment body colour: sample left sleeve/upper-left area to avoid print
    ys,xs=np.nonzero(m); sel=(xs<g.width*0.25)&(ys>g.height*0.2)&(ys<g.height*0.6)
    c=arr[ys[sel],xs[sel],:3].mean(0)
    G[f]=(g,c)
def mix(c,w,t): return tuple(int(c[i]*(1-t)+w[i]*t) for i in range(3))
def lum(c): return 0.299*c[0]+0.587*c[1]+0.114*c[2]
logo_src=Image.open(S+'/logo.png').convert('RGBA'); _bg=Image.new('RGBA',logo_src.size,(255,255,255,255)); _bg.alpha_composite(logo_src)
ink=_bg.convert('L').point(lambda v:255-v); ink=ink.crop(ink.point(lambda v:255 if v>40 else 0).getbbox())
def logo(size,col):
    a=ink.resize((size,round(size*ink.height/ink.width)),Image.LANCZOS); l=Image.new('RGBA',a.size,col+(255,)); l.putalpha(a); return l
def spring(x):  # 0..1 -> overshoot settle
    if x<=0: return 0.0
    if x>=1: return 1.0
    return 1-math.exp(-6*x)*math.cos(10*x)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def scaled(g,s): return g.resize((max(1,round(g.width*s)),max(1,round(g.height*s))),Image.LANCZOS)
def ctext(d,xy,txt,f,fill,anchor='mm'): d.text(xy,txt,font=f,fill=fill,anchor=anchor)

HOOK=1.5; SEG=1.5; GRID0=HOOK+SEG*6; END0=GRID0+2.5
def seg_frame(i,lt):
    n,name,f=cols[i]; g,c=G[f]
    bg=mix(c,(255,255,255),0.62) if lum(c)<150 else mix(c,(30,30,30),0.15)
    if f=='ls_sand': bg=(214,196,160)
    ink_c=mix(c,(0,0,0),0.35) if lum(c)>60 else (20,20,24)
    im=Image.new('RGBA',(W,H),bg+(255,)); d=ImageDraw.Draw(im)
    # big number behind
    ns=1.0+0.08*(1-ease(lt/0.5))
    ctext(d,(540,700),n,fnt(ANTON,int(560*ns)),mix(bg,ink_c,0.35))
    s=1.12*(0.9+0.1*spring(lt/0.6))  # <=1.12x source
    gg=scaled(g,s); x=(W-gg.width)//2; y=1010-gg.height//2+int(14*math.sin(lt*2.2))
    P=80; sa=Image.new('L',(gg.width+2*P,gg.height+2*P),0); sa.paste(gg.getchannel('A').point(lambda v:70 if v>10 else 0),(P,P)); sa=sa.filter(ImageFilter.GaussianBlur(22))
    sh=Image.new('RGBA',sa.size,(0,0,0,255)); sh.putalpha(sa)
    im.alpha_composite(sh,(x-P,y+28-P)); im.alpha_composite(gg,(x,y)); d=ImageDraw.Draw(im)
    ctext(d,(540,300),'WHICH ONE ARE YOU?',fnt(INTERB,44),ink_c)
    ctext(d,(540,1450),name,fnt(ANTON,120),ink_c)
    ctext(d,(540,1545),'I DIG CANADA LONG-SLEEVE TEE',fnt(INTER,34),ink_c)
    return im
def hook_frame(t):
    g,c=G['ls_cardinal']; im=Image.new('RGBA',(W,H),(22,20,20,255)); d=ImageDraw.Draw(im)
    words=[('WHICH',0.0),('ONE',0.22),('ARE',0.44),('YOU?',0.66)]
    for k,(w,t0) in enumerate(words):
        p=spring((t-t0)/0.45) if t>=t0 else (1.0 if k==0 else 0)
        if k==0 and t<t0+0.45: p=max(0.75,spring((t-t0)/0.45))
        if p<=0: continue
        sz=int(250*(1.6-0.6*p)); col=(255,255,255) if k<3 else (214,40,48)
        ctext(d,(540,470+k*300),w,fnt(ANTON,sz),col)
    ctext(d,(540,1620),'6 COLOURS · 1 DESIGN',fnt(INTERB,40),(200,190,180))
    return im
def grid_frame(lt):
    im=Image.new('RGBA',(W,H),(244,240,232,255)); d=ImageDraw.Draw(im)
    ctext(d,(540,290),'PICK YOUR NUMBER',fnt(ANTON,120),(22,22,22))
    for i,(n,name,f) in enumerate(cols):
        g,c=G[f]; p=spring((lt-i*0.08)/0.5)
        if p<=0: continue
        gg=scaled(g,0.62*(0.85+0.15*p)); cx=200+(i%3)*340; cy=640+(i//3)*480
        im.alpha_composite(gg,(cx-gg.width//2,cy-gg.height//2)); d=ImageDraw.Draw(im)
        ctext(d,(cx,cy+235),n+'  '+name,fnt(INTERB,26),(40,40,40))
    a=ease((lt-0.6)/0.4)
    if a>0:
        ctext(d,(540,1540),'Comment it below',fnt(INTERB,52),(22,22,22))
        ctext(d,(540,1615),'From $34.95 CAD',fnt(INTER,40),(110,85,38))
    return im
def end_frame(lt):
    im=Image.new('RGBA',(W,H),(18,18,18,255)); d=ImageDraw.Draw(im)
    p=spring(lt/0.6); l=logo(int(360*(0.9+0.1*p)),(255,255,255)); im.alpha_composite(l,((W-l.width)//2,560-l.height//2))
    ctext(d,(540,900),'Shop now →',fnt(ANTON,120),(255,255,255))
    ctext(d,(540,1010),'maintradeapparel.ca',fnt(INTERB,54),(214,190,130))
    ctext(d,(540,1120),'Ships in 2 business days with tracking',fnt(INTER,36),(190,190,190))
    ctext(d,(540,1170),'across Canada & the continental USA',fnt(INTER,36),(190,190,190))
    return im
def frame(t):
    if t<HOOK: return hook_frame(t)
    if t<GRID0:
        i=int((t-HOOK)//SEG); lt=(t-HOOK)-i*SEG
        cur=seg_frame(i,lt)
        TR=0.2
        if lt<TR:  # whip: previous slides out left, current slides in from right
            prev=hook_frame(HOOK-0.01) if i==0 else seg_frame(i-1,SEG-0.01)
            p=ease(lt/TR); off=int(W*p)
            im=Image.new('RGBA',(W,H)); im.alpha_composite(prev,(-off,0)); im.alpha_composite(cur,(W-off,0)); return im
        return cur
    if t<END0: return grid_frame(t-GRID0)
    lt=t-END0
    if lt<0.25:
        a=ease(lt/0.25); return Image.blend(grid_frame(t-GRID0),end_frame(lt),a)
    return end_frame(lt)

# ---- music: 120bpm pop, E major ----
SR=M.SR; N=int(DUR*SR); L=np.zeros(N); R=np.zeros(N); B=0.5
prog=[(52,[64,68,71]),(49,[64,68,73]),(45,[64,69,73]),(47,[66,71,75])]  # E C#m A B
for bar in range(8):
    t0=bar*4*B; root,ch=prog[bar%4]
    for b in range(4):
        tb=t0+b*B
        if tb>=DUR-1.2: break
        if bar>=0: M.add(L,M.kick()*0.9,tb); M.add(R,M.kick()*0.9,tb)
        if b in (1,3): M.add(L,M.clap()*0.7,tb); M.add(R,M.clap()*0.7,tb+0.004)
        for h in (0,0.25):
            M.add(L,M.hat()*0.5,tb+h); M.add(R,M.hat()*0.4,tb+h+0.003)
        bn=M.lowpass(M.note(M.mtof(root-12),B*0.9,'saw',d=0.25,s=0.3),10)*0.45
        M.add(L,bn,tb); M.add(R,bn,tb)
        for k in range(2):
            ts=tb+k*0.25
            for j,m in enumerate(ch):
                pl=M.lowpass(M.note(M.mtof(m+12),0.22,'sq',d=0.09),4)*0.09
                M.add(L,pl*(1.0 if j%2 else 0.6),ts); M.add(R,pl*(0.6 if j%2 else 1.0),ts)
# whooshes at transitions + hit at start and end
for i in range(6): M.add(L,M.whoosh(0.3)*0.5,HOOK+i*SEG-0.12); M.add(R,M.whoosh(0.3)*0.5,HOOK+i*SEG-0.1)
M.add(L,M.hit()*0.6,0); M.add(R,M.hit()*0.6,0); M.add(L,M.hit()*0.5,END0); M.add(R,M.hit()*0.5,END0)
# ending chord ring
for m in (52,64,68,71,76): x=M.note(M.mtof(m),2.0,'piano',d=1.2)*0.25; M.add(L,x,DUR-2.0); M.add(R,x,DUR-2.0)
fade=np.ones(N); fl=int(0.6*SR); fade[-fl:]=np.linspace(1,0,fl); L*=fade; R*=fade
M.write(S+'/out/v1.wav',L,R)

out=S+'/out/MainTrade_WhichColour_IDigCanadaLongSleeve.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',S+'/out/v1.wav',
 '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
for fi in range(int(DUR*FPS)):
    p.stdin.write(frame(fi/FPS).convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok',out)
