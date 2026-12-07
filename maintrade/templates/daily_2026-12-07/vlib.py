import sys, subprocess, numpy as np, math, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='.'; W,H=1080,1920; FPS=30
F='/usr/share/fonts/truetype/google-fonts/ofl/'; ANTON=F+'anton/Anton-Regular.ttf'
CARDO=F+'cardo/Cardo-Bold.ttf'; CARDOI=F+'cardo/Cardo-Italic.ttf'
INTERB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; INTER='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
INTERX='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
_fc={}
def fnt(p,s):
    s=max(8,int(s))
    if (p,s) not in _fc: _fc[(p,s)]=ImageFont.truetype(p,s)
    return _fc[(p,s)]
def loadc(k):
    g=Image.open(S+f'/cut/{k}.png').convert('RGBA'); a=g.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)); g.putalpha(a)
    return g.crop(g.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
lg=Image.open(S+'/logo.png').convert('RGBA'); _b=Image.new('RGBA',lg.size,(255,255,255,255)); _b.alpha_composite(lg)
_ink=_b.convert('L').point(lambda v:255-v); _ink=_ink.crop(_ink.point(lambda v:255 if v>40 else 0).getbbox())
def logo(size,col):
    a=_ink.resize((size,round(size*_ink.height/_ink.width)),Image.LANCZOS); l=Image.new('RGBA',a.size,col+(255,)); l.putalpha(a); return l
def spring(x):
    if x<=0: return 0.0
    if x>=1: return 1.0
    return 1-math.exp(-6*x)*math.cos(10*x)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eo(x): x=min(1,max(0,x)); return 1-(1-x)**3
class G:
    def __init__(s,k): s.g=loadc(k); s.c={}; s.sc={}
    def get(s,sc):
        k=round(sc,3)
        if k not in s.c: s.c[k]=s.g.resize((round(s.g.width*k),round(s.g.height*k)),Image.LANCZOS)
        return s.c[k]
    def put(s,im,sc,cx,cy,sh=110,blur=30,dy=26):
        g=s.get(sc); k=(round(sc,3),sh)
        if k not in s.sc:
            a=g.getchannel('A').point(lambda v:sh if v>10 else 0); x=Image.new('RGBA',g.size,(0,0,0,0)); x.putalpha(a)
            p=Image.new('RGBA',(g.width+160,g.height+160),(0,0,0,0)); p.paste(x,(80,80),x); s.sc[k]=p.filter(ImageFilter.GaussianBlur(blur))
        im.alpha_composite(s.sc[k],(int(cx-g.width/2-80),int(cy-g.height/2-80+dy))); im.alpha_composite(g,(int(cx-g.width/2),int(cy-g.height/2)))
def radial(c1,c2,cx=540,cy=900,rx=760,ry=1000,pw=1.0):
    yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.sqrt(((xx-cx)/rx)**2+((yy-cy)/ry)**2),0,1)**pw
    return Image.fromarray(np.dstack([(np.array(c1)*(1-r[...,None])+np.array(c2)*r[...,None]).astype(np.uint8),np.full((H,W),255,np.uint8)]),'RGBA')
def encode(out,frames_fn,dur,music,afilter=''):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',music,
     '-filter_complex',f'[1:a]atrim=0:{dur},{afilter}afade=t=in:d=0.3,afade=t=out:st={dur-0.9}:d=0.9,loudnorm=I=-14:TP=-1[a]','-map','0:v','-map','[a]',
     '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t',str(dur),'-movflags','+faststart',out],stdin=subprocess.PIPE)
    for fi in range(int(dur*FPS)): p.stdin.write(frames_fn(fi/FPS).convert('RGB').tobytes())
    p.stdin.close(); p.wait(); print('ok',out)
def caption_box(d,cx,y,text,f,fg=(0,0,0),bg=(255,255,255),a=255,pad=(26,16)):
    w=d.textlength(text,font=f); bb=d.textbbox((0,0),text,font=f); h=bb[3]-bb[1]
    d.rounded_rectangle([cx-w/2-pad[0],y-pad[1],cx+w/2+pad[0],y+h+pad[1]+6],radius=16,fill=bg+(a,))
    d.text((cx,y-bb[1]),text,font=f,fill=fg+(a,),anchor='mt'); return y+h+pad[1]*2+14

