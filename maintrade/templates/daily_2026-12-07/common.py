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

