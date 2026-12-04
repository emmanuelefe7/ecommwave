# P4: CGI-style motion ad, Lake Ontario hoodie Royal Blue, 1080x1920, 15s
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
g0=Image.open(S+'/cut/lo_royal.png').convert('RGBA'); a=g0.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)); g0.putalpha(a)
g0=g0.crop(g0.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())

def loadc(k):
    g=Image.open(S+f'/cut/{k}.png').convert('RGBA'); a=g.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)); g.putalpha(a)
    return g.crop(g.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
GOLDH=loadc('lo_gold'); WHITEH=loadc('lo_white')
ROY=(32,56,170); NAVY=(10,18,52); ICE=(150,210,255); WHITE=(255,255,255); INK=(8,10,20); YEL=(255,206,0)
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
def radial(c1,c2,cy=900):
    yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.sqrt(((xx-540)/700)**2+((yy-cy)/900)**2),0,1)
    return Image.fromarray(np.dstack([(np.array(c1)*(1-r[...,None])+np.array(c2)*r[...,None]).astype(np.uint8),np.full((H,W),255,np.uint8)]),'RGBA')
BG=radial((74,78,92),(10,12,20)); BGD=radial((40,48,80),INK)
BASE=1.1
def scene_hook(t):  # 0-1.8
    im=BG.copy(); d=ImageDraw.Draw(im)
    s1=spring(t/0.45); d.text((540-int((1-s1)*1100),110),'THE LAKE',font=fnt(ANTON,230),fill=WHITE,anchor='mt')
    s2=spring((t-0.2)/0.45); d.text((540+int((1-s2)*1100),1500),'HAS A',font=fnt(ANTON,170),fill=ICE,anchor='mt')
    s3=spring((t-0.35)/0.45); d.text((540,1680+int((1-s3)*400)),'MASCOT.',font=fnt(ANTON,200),fill=YEL,anchor='mt')
    sc=BASE*(0.82+0.18*spring(t/0.6)); put(im,sc,540,930+int(math.sin(t*3)*8))
    if t<0.1: im=Image.blend(im,Image.new('RGBA',(W,H),WHITE+(255,)),1-t/0.1)
    return im
WORDS=['WEAR','THE','LAKE','ON','YOUR','BACK.']
def scene_words(t):  # 1.8-4.6
    im=BG.copy(); d=ImageDraw.Draw(im); i=min(len(WORDS)-1,int(t/0.46)); lt=t-i*0.46
    s=0.7+0.3*spring(lt/0.3); d.text((540,1580),WORDS[i],font=fnt(ANTON,int(360*s)),fill=(YEL if i%2 else WHITE),anchor='mm')
    put(im,BASE,540,760+int(math.sin(t*2.5)*14)); return im
def scene_push(t):  # 4.6-7.6 hero push-in with speed ramp
    im=BGD.copy(); x=t/3.0; p=eo(x*1.6) if x<0.5 else 0.8+0.2*ease((x-0.5)/0.5)  # fast then slow
    sc=BASE+(1.18-BASE)*min(1,p); put(im,sc,540,1060-int(p*40)); ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    a=int(255*ease((t-0.3)/0.4)); d.text((540,200),'THE PRINT',font=fnt(ANTON,140),fill=WHITE+(a,),anchor='mm')
    d.text((540,330),'beaver · Toronto skyline · Lake Ontario',font=fnt(INTERB,40),fill=ICE+(a,),anchor='mm'); im.alpha_composite(ov); return im
def scene_split(t):  # 7.6-10.4 three colours split screen
    im=Image.new('RGBA',(W,H),INK+(255,)); d=ImageDraw.Draw(im)
    panels=[((32,56,170),g0,'ROYAL BLUE',WHITE),((235,190,20),GOLDH,'GOLD',INK),((236,236,240),WHITEH,'WHITE',INK)]
    for k,(c,g,name,tc) in enumerate(panels):
        p=spring((t-k*0.18)/0.45); y0=k*640; xoff=int((1-p)*W*(1 if k%2 else -1))
        d.rectangle([xoff,y0,xoff+W,y0+640],fill=c+(255,))
        gg=g.resize((round(g.width*0.85),round(g.height*0.85)),Image.LANCZOS); gg=gg.crop((0,0,gg.width,min(gg.height,600)))
        im.alpha_composite(gg,(xoff+620-gg.width//2+120,y0+20)); d=ImageDraw.Draw(im)
        d.text((xoff+60,y0+250),name,font=fnt(ANTON,110),fill=tc)
    a=int(255*ease((t-1.0)/0.3)); ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
    od.rounded_rectangle([60,1810,620,1900],radius=45,fill=INK+(a,)); od.text((340,1855),'9 colours in store',font=fnt(INTERB,44),fill=WHITE+(a,),anchor='mm')
    im.alpha_composite(ov); return im
CARDS=[('LAKE ONTARIO HOODIE',WHITE,INK),('ROYAL BLUE',ICE,INK),('FROM $54.95 CAD',YEL,INK),('SHIPS IN 2 BUSINESS DAYS',INK,WHITE)]
def scene_cards(t):  # 10.4-12.8
    im=BG.copy(); d=ImageDraw.Draw(im); put(im,0.95,540,680+int(math.sin(t*2)*10))
    for k,(txt,bgc,fg) in enumerate(CARDS):
        p=spring((t-0.15-k*0.3)/0.45); side=-1 if k%2==0 else 1
        x=540+side*int((1-p)*1200); y=1270+k*130; f=fnt(ANTON,80); w=d.textlength(txt,font=f)+80
        d.rounded_rectangle([x-w/2,y-55,x+w/2,y+55],radius=18,fill=bgc); d.text((x,y),txt,font=f,fill=fg,anchor='mm')
    return im
def scene_end(t):  # 12.8-15
    im=BG.copy(); d=ImageDraw.Draw(im); put(im,0.92,540,800)
    im.alpha_composite(logo(240,WHITE),(420,70))
    s=spring(t/0.5); d.text((540,1400),'ORDER YOURS',font=fnt(ANTON,int(160*(0.6+0.4*s))),fill=WHITE,anchor='mm')
    d.rounded_rectangle([170,1540,910,1660],radius=60,fill=YEL); d.text((540,1600),'maintradeapparel.ca',font=fnt(INTERB,54),fill=INK,anchor='mm')
    d.text((540,1740),'Ships across Canada & the continental USA',font=fnt(INTER,36),fill=WHITE,anchor='mm'); return im
SC=[(0,1.8,scene_hook),(1.8,4.6,scene_words),(4.6,7.6,scene_push),(7.6,10.4,scene_split),(10.4,12.8,scene_cards),(12.8,15.0,scene_end)]
def frame(t):
    for k,(a,b,fn) in enumerate(SC):
        if a<=t<b:
            cur=fn(t-a)
            if k>0 and t-a<0.2:
                pa,pb,pf=SC[k-1]; prev=pf(pb-pa-0.01)
                p=ease((t-a)/0.2); off=int(H*p) if k%2 else int(W*p)
                im=Image.new('RGBA',(W,H))
                if k%2: im.alpha_composite(prev,(0,-off)); im.alpha_composite(cur,(0,H-off))
                else: im.alpha_composite(prev,(-off,0)); im.alpha_composite(cur,(W-off,0))
                return im.filter(ImageFilter.BoxBlur(6)) if 0.3<p<0.7 else im
            return cur
    return SC[-1][2](t-12.8)
out=S+'/out/P4_LakeOntarioHoodie_RoyalBlue_Motion.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',S+'/music/synthwave.wav',
 '-filter_complex','[1:a]atrim=0:15,afade=t=out:st=14.2:d=0.8,loudnorm=I=-14:TP=-1[a]','-map','0:v','-map','[a]',
 '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','15','-movflags','+faststart',out],stdin=subprocess.PIPE)
for fi in range(int(DUR*FPS)): p.stdin.write(frame(fi/FPS).convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok',out)
