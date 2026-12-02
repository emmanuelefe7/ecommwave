import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
S=sys.argv[1]; F='/usr/share/fonts/truetype/google-fonts/ofl/'
ANTON=F+'anton/Anton-Regular.ttf'; CRIM=F+'crimsontext/'
import glob
CRB=[f for f in glob.glob(CRIM+'*') if 'Bold' in f and 'Italic' not in f] or glob.glob(CRIM+'*.ttf')
CRI=[f for f in glob.glob(CRIM+'*') if 'Italic' in f and 'Bold' not in f] or CRB
INTER='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; INTERB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
W,H=1080,1350
def font(p,s): return ImageFont.truetype(p,s)
def tracked(d,xy,text,f,fill,track=0,anchor='center'):
    widths=[d.textlength(c,font=f) for c in text]; tw=sum(widths)+track*(len(text)-1)
    x,y=xy; x = x-tw/2 if anchor=='center' else x
    for c,w in zip(text,widths): d.text((x,y),c,font=f,fill=fill); x+=w+track
    return tw
def garment(path,scale):
    g=Image.open(path).convert('RGBA'); a=g.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)); g.putalpha(a); bb=g.getchannel('A').point(lambda a:255 if a>20 else 0).getbbox(); g=g.crop(bb)
    if scale!=1: g=g.resize((round(g.width*scale),round(g.height*scale)),Image.LANCZOS)
    return g
def shadow(g,blur=28,op=110,off=(0,22)):
    a=g.getchannel('A').point(lambda v:op if v>10 else 0); sh=Image.new('RGBA',g.size,(0,0,0,0)); sh.putalpha(a)
    pad=Image.new('RGBA',(g.width+120,g.height+120),(0,0,0,0)); pad.paste(sh,(60,60),sh); return pad.filter(ImageFilter.GaussianBlur(blur))
_lg=Image.open(S+'/logo.png').convert('RGBA'); _bg=Image.new('RGBA',_lg.size,(255,255,255,255)); _bg.alpha_composite(_lg)
_ink=_bg.convert('L').point(lambda v:255-v); _ink=_ink.crop(_ink.point(lambda v:255 if v>40 else 0).getbbox())
def place_logo(c,cx,y,size,white=False):
    a=_ink.resize((size,round(size*_ink.height/_ink.width)),Image.LANCZOS)
    l=Image.new('RGBA',a.size,(255,255,255,255) if white else (18,18,18,255)); l.putalpha(a)
    c.alpha_composite(l,(int(cx-size/2),y))

# ---------- A: dark premium jacket ----------
c=Image.new('RGBA',(W,H),(10,10,10,255))
yy,xx=np.mgrid[0:H,0:W]; r=np.sqrt(((xx-540)/620)**2+((yy-640)/560)**2)
v=np.clip(1-r,0,1)**1.6; base=np.stack([10+52*v,10+44*v,10+34*v,np.full_like(v,255)],-1).astype(np.uint8)
c=Image.fromarray(base,'RGBA'); d=ImageDraw.Draw(c)
GOLD=(201,164,90,255)
place_logo(c,540,60,150,white=True)
tracked(d,(540,210),'NEW SEASON · OUTERWEAR',font(INTER,22),GOLD,track=6)
g=garment(S+'/cut/jacket_red.png',1.15)  # <=1.2x
gx=(W-g.width)//2; gy=300
sh=shadow(g,40,150,(0,30)); c.alpha_composite(sh,(gx-60,gy-60+30)); c.alpha_composite(g,(gx,gy))
gb=gy+g.height
d.line([(380,gb+34),(700,gb+34)],fill=GOLD,width=2)
fh=font(CRB[0],78); d.text((540,gb+60),'Lead the crew.',font=fh,fill=(244,238,226,255),anchor='mt')
tracked(d,(540,gb+160),"TEAM 365 MEN'S LEADER SOFT SHELL JACKET",font(INTER,20),(214,206,190,255),track=3)
tracked(d,(540,gb+194),'SPORT RED  ·  FROM $88.21 CAD',font(INTERB,22),GOLD,track=4)
tracked(d,(540,H-58),'SHIPS IN 2 BUSINESS DAYS · TRACKED · MAINTRADEAPPAREL.CA',font(INTER,17),(150,142,128,255),track=3)
print('A garment',g.size,'bottom',gb+194)
c.convert('RGB').save(S+'/out/MainTrade_SoftShell_SportRed_DarkPremium.jpg',quality=93)

# ---------- B: streetwear poster crewneck ----------
GREEN=(52,79,58,255); c=Image.new('RGBA',(W,H),(242,241,236,255)); d=ImageDraw.Draw(c)
fa=font(ANTON,330)
d.text((540,128),'DIG',font=fa,fill=GREEN,anchor='mt')
d.text((540,1185),'DEEP',font=fa,fill=GREEN,anchor='ms')
g=garment(S+'/cut/crew_hdgreen.png',1.18)
gx=(W-g.width)//2; gy=345
c.alpha_composite(shadow(g,30,90),(gx-60,gy-60+24)); c.alpha_composite(g,(gx,gy))
d=ImageDraw.Draw(c)
tracked(d,(540,60),'MAINTRADE APPAREL  ·  I DIG CANADA',font(INTERB,24),(22,22,22,255),track=6)
d.rectangle([0,H-150,W,H],fill=(22,22,22,255))
d.text((60,H-122),'I DIG CANADA CREWNECK',font=font(ANTON,46),fill=(242,241,236,255))
d.text((60,H-62),'HEATHER DARK GREEN  ·  FROM $42.95 CAD',font=font(INTERB,22),fill=(170,196,170,255))
d.text((W-60,H-108),'SHOP NOW →',font=font(INTERB,26),fill=(242,241,236,255),anchor='rt')
d.text((W-60,H-62),'maintradeapparel.ca',font=font(INTER,22),fill=(200,200,195,255),anchor='rt')
print('B garment',g.size,gy+g.height)
c.convert('RGB').save(S+'/out/MainTrade_Crewneck_HeatherDarkGreen_Poster.jpg',quality=93)

# ---------- C: lifestyle AI ----------
m=Image.open(S+'/ai/man.png').convert('RGB')  # 2048x1152
cw=round(1152*4/5); x0=1075-cw//2; m=m.crop((x0,0,x0+cw,1152)).resize((W,H),Image.LANCZOS)  # 1.17x
c=m.convert('RGBA')
grad=Image.new('L',(1,H)); 
for y in range(H): grad.putpixel((0,y),int(max(0,(y-H+360))/360*215) if y>H-360 else 0)
dark=Image.new('RGBA',(W,H),(12,10,10,255)); dark.putalpha(grad.resize((W,H))); c.alpha_composite(dark)
d=ImageDraw.Draw(c)
place_logo(c,W-110,40,150,white=True)
d.text((60,H-230),'Santa’s on the crew.',font=font(CRB[0],70),fill=(255,250,240,255))
d.text((60,H-140),'MAINTRADE SANTA LONG-SLEEVE · BLUE JEAN',font=font(INTERB,24),fill=(255,255,255,255))
d.text((60,H-96),'From $44.95 CAD  ·  maintradeapparel.ca',font=font(INTER,24),fill=(230,222,210,255))
d.text((W-40,H-36),'AI-generated image',font=font(INTER,16),fill=(200,200,200,255),anchor='rs')
c.convert('RGB').save(S+'/out/MainTrade_SantaLongSleeve_BlueJean_Lifestyle.jpg',quality=93)
print('done')
