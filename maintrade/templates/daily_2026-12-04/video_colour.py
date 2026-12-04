# P2: colour-choice engagement reel — Comfort Colors Santa long-sleeve, 1080x1920, 15 s, beat cuts (124 bpm)
import sys, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]; W,H=1080,1920; FPS=30; DUR=15.0
F='/usr/share/fonts/truetype/google-fonts/ofl/'; ANTON=F+'anton/Anton-Regular.ttf'
INTERB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; INTER='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
_fc={}
def fnt(p,s):
    if (p,s) not in _fc: _fc[(p,s)]=ImageFont.truetype(p,s)
    return _fc[(p,s)]
def load(k):
    g=Image.open(S+f'/cut/cc_{k}.png').convert('RGBA'); a=g.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)); g.putalpha(a)
    return g.crop(g.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
# (file key, store colour name, background, text colour)
COLS=[('Berry','Berry',(120,52,72),(255,236,240)),('Graphite','Graphite',(58,58,60),(240,240,240)),
      ('Grey','Grey',(150,150,146),(20,20,20)),('True_Navy','True Navy',(24,34,64),(226,234,255)),('White','White',(226,30,46),(255,255,255))]
G={k:load(k) for k,_,_,_ in COLS}
_rc={}
def gscale(k,s):
    key=(k,round(s,3))
    if key not in _rc: g=G[k]; _rc[key]=g.resize((round(g.width*s),round(g.height*s)),Image.LANCZOS)
    return _rc[key]
def sh(g):
    a=g.getchannel('A').point(lambda v:110 if v>10 else 0); s=Image.new('RGBA',g.size,(0,0,0,0)); s.putalpha(a)
    p=Image.new('RGBA',(g.width+160,g.height+160),(0,0,0,0)); p.paste(s,(80,80),s); return p.filter(ImageFilter.GaussianBlur(28))
_sh={}
def put(im,k,s,cx,cy):
    g=gscale(k,s); key=(k,round(s,3))
    if key not in _sh: _sh[key]=sh(g)
    im.alpha_composite(_sh[key],(int(cx-g.width/2-80),int(cy-g.height/2-80+26))); im.alpha_composite(g,(int(cx-g.width/2),int(cy-g.height/2)))
def spring(x):
    if x<=0: return 0.0
    if x>=1: return 1.0
    return 1-math.exp(-6*x)*math.cos(10*x)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
b=60/124; SEG=4*b  # each colour lasts 4 beats ≈1.94 s
T0=2*SEG*0.5+0.0  # hook length ≈1.94 s
HOOK=SEG
def bg(c):
    im=Image.new('RGBA',(W,H),c+(255,)); return im
def scene_hook(t):
    im=bg((14,14,16)); d=ImageDraw.Draw(im)
    # rapid flicker of all colours on the beat (1 per half-beat)
    k=int(t/(b/2))%len(COLS); key,_,c,_=COLS[k]
    d.rectangle([0,560,W,1360],fill=c+(255,)); put(im,key,1.15,540,960)
    d=ImageDraw.Draw(im)
    s=spring(t/0.45); d.text((540,120+int((1-s)*-300)),'HIS SANTA',font=fnt(ANTON,190),fill=(255,255,255),anchor='mt')
    s2=spring((t-0.2)/0.45); d.text((540,1420+int((1-s2)*400)),'SHIRT. YOUR',font=fnt(ANTON,170),fill=(255,206,0),anchor='mt')
    d.text((540,1620+int((1-s2)*400)),'COLOUR CALL.',font=fnt(ANTON,170),fill=(255,206,0),anchor='mt')
    return im
def scene_col(i,t):
    key,name,c,tc=COLS[i]; im=bg(c); d=ImageDraw.Draw(im)
    # giant number behind
    d.text((540,300),f'0{i+1}',font=fnt(ANTON,560),fill=tuple(min(255,int(v*1.18+12)) for v in c),anchor='mm')
    s=0.9+0.25*spring(t/0.35)  # spring up to 1.15 (≤1.2 source)
    s=min(s,1.15); put(im,key,s,540,1010+int(math.sin(t*4)*6))
    d=ImageDraw.Draw(im)
    p=spring((t-0.1)/0.4); x=540+int((1-p)*900*(1 if i%2 else -1))
    d.text((x,1440),name.upper(),font=fnt(ANTON,150),fill=tc,anchor='mt')
    d.text((540,1640),'Comment the number you’d pick',font=fnt(INTERB,44),fill=tc,anchor='mt')
    # beat pulse flash on downbeat
    if t<0.06: im=Image.blend(im,Image.new('RGBA',(W,H),(255,255,255,255)),0.35)
    return im
def scene_grid(t):
    im=bg((246,242,234)); d=ImageDraw.Draw(im)
    d.text((540,90),'WHICH ONE?',font=fnt(ANTON,180),fill=(20,20,20),anchor='mt')
    pos=[(290,560),(790,560),(290,1040),(790,1040),(540,1520)]
    for i,(key,name,c,tc) in enumerate(COLS):
        p=spring((t-i*0.08)/0.4); cx,cy=pos[i]
        d.rounded_rectangle([cx-230,cy-230,cx+230,cy+230],radius=30,fill=c+(255,))
        g=gscale(key,0.74); im.alpha_composite(g,(int(cx-g.width/2),int(cy-g.height/2-20+(1-p)*120)))
        d=ImageDraw.Draw(im); d.text((cx-206,cy+158),f'0{i+1}',font=fnt(ANTON,56),fill=tc)
        d.text((cx-130,cy+174),name,font=fnt(INTERB,36),fill=tc)
    return im
def scene_end(t):
    im=bg((20,20,22)); d=ImageDraw.Draw(im)
    put(im,'Berry',1.0,330,700); put(im,'True_Navy',1.0,750,760)
    s=spring(t/0.5)
    d=ImageDraw.Draw(im)
    d.text((540,1130),'SANTA LONG-SLEEVE',font=fnt(ANTON,130),fill=(255,255,255),anchor='mt')
    d.text((540,1290),'Comfort Colors · From $44.95 CAD',font=fnt(INTERB,48),fill=(255,206,0),anchor='mt')
    d.text((540,1370),'Ships within 2 business days, tracked',font=fnt(INTER,40),fill=(220,220,220),anchor='mt')
    w=int(760*(0.6+0.4*s)); d.rounded_rectangle([540-w//2,1500,540+w//2,1630],radius=65,fill=(226,30,46))
    d.text((540,1565),'Tap the link in bio',font=fnt(INTERB,56),fill=(255,255,255),anchor='mm')
    d.text((540,1700),'maintradeapparel.ca',font=fnt(INTERB,44),fill=(255,255,255),anchor='mt')
    return im
# timeline
TL=[(0,HOOK,scene_hook)]
t=HOOK
for i in range(len(COLS)): TL.append((t,t+SEG*0.75,(lambda i: lambda tt: scene_col(i,tt))(i))); t+=SEG*0.75
TL.append((t,t+2.2,scene_grid)); t+=2.2
TL.append((t,DUR,scene_end))
print('timeline',[(round(a,2),round(b_,2)) for a,b_,_ in TL])
def frame(tt):
    for a,b_,fn in TL:
        if a<=tt<b_: return fn(tt-a)
    return TL[-1][2](tt-TL[-1][0])
out=S+'/out/P2_SantaLongSleeve_ColourPick.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',S+'/music/disco.wav',
 '-filter_complex','[1:a]atrim=0:15,afade=t=out:st=14.2:d=0.8,loudnorm=I=-14:TP=-1[a]','-map','0:v','-map','[a]',
 '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','15','-movflags','+faststart',out],stdin=subprocess.PIPE)
for fi in range(int(DUR*FPS)): p.stdin.write(frame(fi/FPS).convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok',out)
