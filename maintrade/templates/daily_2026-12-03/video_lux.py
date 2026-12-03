# P6: luxury slow reel, Team 365 Zone Performance Tee (Christmas truck) Sport Dark Navy, 1080x1920, 16s
import sys, subprocess, numpy as np, math, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]; W,H=1080,1920; FPS=30; DUR=16.0
F='/usr/share/fonts/truetype/google-fonts/ofl/'; CR=F+'crimsontext/'
CRB=[f for f in glob.glob(CR+'*') if 'Bold' in f and 'Italic' not in f][0]; CRI=[f for f in glob.glob(CR+'*') if 'Italic' in f and 'Bold' not in f][0]
INTER='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'; INTERB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
def fnt(p,s,_c={}):
    if (p,s) not in _c: _c[(p,s)]=ImageFont.truetype(p,s)
    return _c[(p,s)]
IVORY=(243,239,231); INK=(22,21,19); BRONZE=(110,85,38)
g0=Image.open(S+'/cut/zone_navy.png').convert('RGBA'); a=g0.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)); g0.putalpha(a)
g0=g0.crop(g0.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.sqrt(((xx-540)/760)**2+((yy-1000)/1100)**2),0,1)
bgarr=np.array(IVORY)*(1-0.10*r[...,None]); BG=Image.fromarray(np.dstack([bgarr.astype(np.uint8),np.full((H,W),255,np.uint8)]),'RGBA')
lg=Image.open(S+'/logo.png').convert('RGBA'); b=Image.new('RGBA',lg.size,(255,255,255,255)); b.alpha_composite(lg)
ink=b.convert('L').point(lambda v:255-v); ink=ink.crop(ink.point(lambda v:255 if v>40 else 0).getbbox())
LOGO=ink.resize((150,round(150*ink.height/ink.width)),Image.LANCZOS); LG=Image.new('RGBA',LOGO.size,INK+(255,)); LG.putalpha(LOGO)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
SH={}
def garment(s):
    g=g0.transform((round(g0.width*s),round(g0.height*s)),Image.AFFINE,(1/s,0,0,0,1/s,0),Image.BICUBIC)
    return g
LINES=[(0.3,'Some traditions'),(1.3,'ride home'),(2.3,'in the back'),(3.3,'of a red truck.')]
def frame(t):
    im=BG.copy(); d=ImageDraw.Draw(im)
    im.alpha_composite(LG,(465,80))
    s=1.02+0.13*ease(t/DUR)   # slow push, max 1.15x source
    g=garment(s); gx=540-g.width//2; gy=1180-g.height//2
    sh=Image.new('RGBA',g.size,(0,0,0,0)); sh.putalpha(g.getchannel('A').point(lambda v:70 if v>10 else 0)); sh=sh.filter(ImageFilter.GaussianBlur(26))
    im.alpha_composite(sh,(gx,gy+24)); im.alpha_composite(g,(gx,gy))
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    if t<6.5:
        fa=1-ease((t-5.8)/0.7)
        for k,(t0,txt) in enumerate(LINES):
            a=ease((t-t0)/0.8)*fa
            d.text((540,400+k*92+int((1-ease((t-t0)/0.8))*20)),txt,font=fnt(CRB if k==3 else CRI,76),fill=INK+(int(255*a),),anchor='mm')
    elif t<11.5:
        items=[(6.7,'TEAM 365 ZONE PERFORMANCE TEE',fnt(INTERB,34),INK),(7.4,'Sport Dark Navy',fnt(CRI,70),INK),(8.4,'From $37.95 CAD',fnt(CRB,84),BRONZE)]
        for k,(t0,txt,f,c) in enumerate(items):
            a=ease((t-t0)/0.8)*(1-ease((t-10.9)/0.6)); d.text((540,420+k*105),txt,font=f,fill=c+(int(255*a),),anchor='mm')
    else:
        items=[(11.6,'A gift that ships within',fnt(CRI,64),INK),(11.9,'2 business days, tracked.',fnt(CRI,64),INK),(12.8,'ORDER YOURS  ·  MAINTRADEAPPAREL.CA',fnt(INTERB,34),BRONZE)]
        for k,(t0,txt,f,c) in enumerate(items):
            a=ease((t-t0)/0.8); d.text((540,420+k*95),txt,font=f,fill=c+(int(255*a),),anchor='mm')
    im.alpha_composite(ov); d=ImageDraw.Draw(im)
    d.text((540,1830),'Ships across Canada & the continental USA',font=fnt(INTER,30),fill=(120,112,98,255),anchor='mm')
    if t<0.4: im=Image.blend(Image.new('RGBA',(W,H),IVORY+(255,)),im,t/0.4)
    return im
out=S+'/out/P6_ZoneTee_SportDarkNavy_Luxury.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',S+'/music/jazz.mp3',
 '-filter_complex','[1:a]atrim=0:16,afade=t=in:d=0.4,afade=t=out:st=14.6:d=1.4,loudnorm=I=-14:TP=-1[a]','-map','0:v','-map','[a]',
 '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','16','-movflags','+faststart',out],stdin=subprocess.PIPE)
for fi in range(int(DUR*FPS)): p.stdin.write(frame(fi/FPS).convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok',out)
