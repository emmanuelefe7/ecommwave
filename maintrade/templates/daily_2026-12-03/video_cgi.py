# P2: CGI-style motion ad, I Dig Canada hoodie Irish Green, 1080x1920, 15s
import sys, subprocess, numpy as np, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=sys.argv[1]; W,H=1080,1920; FPS=30; DUR=15.0
F='/usr/share/fonts/truetype/google-fonts/ofl/'; ANTON=F+'anton/Anton-Regular.ttf'; ARCH=F+'archivoblack/ArchivoBlack-Regular.ttf'
INTERB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; INTER='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
_fc={}
def fnt(p,s):
    if (p,s) not in _fc: _fc[(p,s)]=ImageFont.truetype(p,s)
    return _fc[(p,s)]
import glob; ARCH=glob.glob(F+'archivoblack/*.ttf')[0]
g0=Image.open(S+'/cut/idc_hoodie_irishgreen.png').convert('RGBA'); a=g0.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)); g0.putalpha(a)
g0=g0.crop(g0.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
GREEN=(18,140,66); DEEP=(8,52,28); LIME=(198,255,120); WHITE=(255,255,255); INK=(12,14,12)
lg=Image.open(S+'/logo.png').convert('RGBA'); bg=Image.new('RGBA',lg.size,(255,255,255,255)); bg.alpha_composite(lg)
ink=bg.convert('L').point(lambda v:255-v); ink=ink.crop(ink.point(lambda v:255 if v>40 else 0).getbbox())
def logo(size,col):
    a=ink.resize((size,round(size*ink.height/ink.width)),Image.LANCZOS); l=Image.new('RGBA',a.size,col+(255,)); l.putalpha(a); return l
_gc={}
def gs(s):
    k=round(s,3)
    if k not in _gc: _gc[k]=g0.resize((round(g0.width*k),round(g0.height*k)),Image.LANCZOS)
    return _gc[k]
def spring(x):
    if x<=0: return 0.0
    if x>=1: return 1.0
    return 1-math.exp(-6*x)*math.cos(10*x)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eo(x): x=min(1,max(0,x)); return 1-(1-x)**3
def shadow_for(g):
    a=g.getchannel('A').point(lambda v:120 if v>10 else 0); sh=Image.new('RGBA',g.size,(0,0,0,0)); sh.putalpha(a)
    p=Image.new('RGBA',(g.width+160,g.height+160),(0,0,0,0)); p.paste(sh,(80,80),sh); return p.filter(ImageFilter.GaussianBlur(30))
_sc={}
def put(im,s,cx,cy):
    g=gs(s); k=round(s,3)
    if k not in _sc: _sc[k]=shadow_for(g)
    im.alpha_composite(_sc[k],(int(cx-g.width/2-80),int(cy-g.height/2-80+30))); im.alpha_composite(g,(int(cx-g.width/2),int(cy-g.height/2)))
def radial(c1,c2):
    yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.sqrt(((xx-540)/700)**2+((yy-900)/900)**2),0,1)
    return Image.fromarray(np.dstack([(np.array(c1)*(1-r[...,None])+np.array(c2)*r[...,None]).astype(np.uint8),np.full((H,W),255,np.uint8)]),'RGBA')
BG=radial((44,52,46),(6,8,7)); BGD=radial((26,28,27),INK)
BASE=1.12
def scene_hook(t):  # 0-1.8
    im=BG.copy(); d=ImageDraw.Draw(im)
    s1=spring(t/0.5); f=fnt(ANTON,250)
    d.text((540,150-int((1-s1)*400)),'OPERATORS',font=f,fill=WHITE,anchor='mt')
    s2=spring((t-0.25)/0.5); d.text((540,1830+int((1-s2)*400)),'ONLY.',font=fnt(ANTON,300),fill=LIME,anchor='mb')
    sc=BASE*(0.80+0.20*spring(t/0.6)); put(im,sc,540,960+int(math.sin(t*3)*8))
    if t<0.12: im=Image.blend(im,Image.new('RGBA',(W,H),WHITE+(255,)),1-t/0.12)
    return im
WORDS=['BUILT','FOR','THE','CREW','THAT','MOVES','DIRT.']
def scene_words(t):  # 1.8-4.6 : giant word behind floating garment
    im=BG.copy(); d=ImageDraw.Draw(im); i=min(len(WORDS)-1,int(t/0.4)); lt=t-i*0.4
    s=0.7+0.3*spring(lt/0.3); f=fnt(ANTON,int(380*s))
    d.text((540,400),WORDS[i],font=f,fill=(LIME if i%2 else WHITE),anchor='mm')
    put(im,BASE,540,1200+int(math.sin(t*2.5)*14)); return im
def scene_push(t):  # 4.6-7.6 hero push-in on print, dark bg
    im=BGD.copy(); p=eo(t/3.0); sc=BASE+(1.15-BASE)*p
    put(im,sc,540,1080-int(p*60)); ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    a=int(255*ease((t-0.3)/0.4)); d.text((540,230),'THE PRINT',font=fnt(ANTON,150),fill=WHITE+(a,),anchor='mm')
    d.text((540,370),'bulldozer · maple leaf · I Dig Canada',font=fnt(INTERB,40),fill=LIME+(a,),anchor='mm'); im.alpha_composite(ov); return im
CARDS=[('I DIG CANADA HOODIE',WHITE,INK),('IRISH GREEN',LIME,INK),('FROM $54.95 CAD',WHITE,GREEN),('SHIPS IN 2 BUSINESS DAYS',INK,WHITE)]
def scene_cards(t):  # 7.6-11.0
    im=BG.copy(); d=ImageDraw.Draw(im); put(im,1.0,540,700+int(math.sin(t*2)*10))
    for k,(txt,bgc,fg) in enumerate(CARDS):
        p=spring((t-0.25-k*0.35)/0.5); side=-1 if k%2==0 else 1
        x=540+side*int((1-p)*1200); y=1280+k*130; f=fnt(ANTON,84); w=d.textlength(txt,font=f)+80
        d.rounded_rectangle([x-w/2,y-55,x+w/2,y+55],radius=18,fill=bgc); d.text((x,y),txt,font=f,fill=fg,anchor='mm')
    return im
def scene_split(t):  # 11.0-12.8 split screen trust
    im=Image.new('RGBA',(W,H),INK+(255,)); d=ImageDraw.Draw(im)
    p=eo(t/0.4); d.rectangle([0,0,W,int(H/2*p)],fill=GREEN); d.rectangle([0,H-int(H/2*p),W,H],fill=LIME)
    a=int(255*ease((t-0.3)/0.3)); ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.text((540,560),'4.8/5',font=fnt(ANTON,300),fill=WHITE+(a,),anchor='mm'); d.text((540,760),'AVERAGE ON REVIEWS.IO',font=fnt(INTERB,52),fill=WHITE+(a,),anchor='mm')
    d.text((540,1260),'QUALITY',font=fnt(ANTON,220),fill=INK+(a,),anchor='mm'); d.text((540,1440),'GUARANTEED ON DEFECTIVE OR DAMAGED ITEMS',font=fnt(INTERB,40),fill=INK+(a,),anchor='mm')
    im.alpha_composite(ov); return im
def scene_end(t):  # 12.8-15
    im=BG.copy(); d=ImageDraw.Draw(im); put(im,0.95,540,820)
    im.alpha_composite(logo(260,WHITE),(410,90))
    s=spring(t/0.5); f=fnt(ANTON,int(170*(0.6+0.4*s))); d.text((540,1420),'GET YOURS',font=f,fill=WHITE,anchor='mm')
    d.rounded_rectangle([170,1560,910,1680],radius=60,fill=LIME); d.text((540,1620),'maintradeapparel.ca',font=fnt(INTERB,54),fill=INK,anchor='mm')
    d.text((540,1760),'Ships across Canada & the continental USA',font=fnt(INTER,36),fill=WHITE,anchor='mm'); return im
SC=[(0,1.8,scene_hook),(1.8,4.6,scene_words),(4.6,7.6,scene_push),(7.6,11.0,scene_cards),(11.0,12.8,scene_split),(12.8,15.0,scene_end)]
def frame(t):
    for k,(a,b,fn) in enumerate(SC):
        if a<=t<b:
            cur=fn(t-a)
            if k>0 and t-a<0.2:  # whip transition, motion blur only these frames
                pa,pb,pf=SC[k-1]; prev=pf(pb-a-0.001+ (pb-pa) - (pb-pa)) if False else pf(pb-pa-0.01)
                p=ease((t-a)/0.2); off=int(H*p) if k%2 else int(W*p)
                im=Image.new('RGBA',(W,H))
                if k%2: im.alpha_composite(prev,(0,-off)); im.alpha_composite(cur,(0,H-off))
                else: im.alpha_composite(prev,(-off,0)); im.alpha_composite(cur,(W-off,0))
                return im.filter(ImageFilter.BoxBlur(6)) if 0.25<p<0.75 else im
            return cur
    return SC[-1][2](t-12.8)
out=S+'/out/P2_IDigCanadaHoodie_IrishGreen_Motion.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',S+'/music/trap.mp3',
 '-filter_complex','[1:a]atrim=0:15,afade=t=out:st=14.2:d=0.8,loudnorm=I=-14:TP=-2,alimiter=limit=0.82:level=false[a]','-map','0:v','-map','[a]',
 '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','15','-movflags','+faststart',out],stdin=subprocess.PIPE)
for fi in range(int(DUR*FPS)): p.stdin.write(frame(fi/FPS).convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok',out)
