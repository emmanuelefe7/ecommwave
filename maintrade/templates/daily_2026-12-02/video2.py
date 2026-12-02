import sys, subprocess, numpy as np, math, glob
sys.path.insert(0, sys.argv[2])
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import music as M
S=sys.argv[1]; W,H=1080,1920; FPS=30; DUR=16.0
F='/usr/share/fonts/truetype/google-fonts/ofl/'
CR=glob.glob(F+'crimsontext/*'); CRB=[f for f in CR if 'Bold' in f and 'Italic' not in f][0]; CRI=([f for f in CR if f.endswith('Italic.ttf') and 'Bold' not in f and 'Semi' not in f] or CR)[0]
INTERB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; INTER='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
_fc={}
def fnt(p,s):
    if (p,s) not in _fc: _fc[(p,s)]=ImageFont.truetype(p,s)
    return _fc[(p,s)]
IVORY=(243,239,231); INK=(22,21,19); BRONZE=(110,85,38); RED=(150,32,38)
items=[('beanie_hcharcoal','Sportsman 8" Beanie','Heather Charcoal','$28.95',1.2,(222,214,200)),
       ('cc_grey','Santa Long-Sleeve Tee','Grey','$44.95',1.05,(226,206,200)),
       ('snap_red','Flat Bill Snapback Cap','Red','$45.12',1.2,(214,222,214)),
       ('sweat_sand','Pocket Sweatpants','Sand','$64.75',1.0,(214,220,228)),
       ('jacket_royal','Leader Soft Shell Jacket','Sport Royal','$88.21',1.08,(230,220,204))]
G={}
for f,*_ in items:
    g=Image.open(f'{S}/cut/{f}.png').convert('RGBA'); a=g.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7)); g.putalpha(a)
    G[f]=g.crop(g.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox())
_lg=Image.open(S+'/logo.png').convert('RGBA'); _b=Image.new('RGBA',_lg.size,(255,255,255,255)); _b.alpha_composite(_lg)
ink=_b.convert('L').point(lambda v:255-v); ink=ink.crop(ink.point(lambda v:255 if v>40 else 0).getbbox())
def logo(size,col):
    a=ink.resize((size,round(size*ink.height/ink.width)),Image.LANCZOS); l=Image.new('RGBA',a.size,col+(255,)); l.putalpha(a); return l
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def eo(x): x=min(1,max(0,x)); return 1-(1-x)**3
def alpha_text(im,xy,txt,f,col,a,anchor='mm'):
    if a<=0: return
    lay=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(lay).text(xy,txt,font=f,fill=col+(int(255*a),),anchor=anchor); im.alpha_composite(lay)
def grain_bg(col):
    return Image.new('RGBA',(W,H),col+(255,))
BG=grain_bg(IVORY)
HOOK=2.2; SEG=2.4; END0=HOOK+SEG*5
def hook(t):
    im=BG.copy(); d=ImageDraw.Draw(im)
    alpha_text(im,(540,250),'THE MAINTRADE GIFT GUIDE',fnt(INTER,30),BRONZE,ease(t/0.4))
    p=eo(t/0.6); alpha_text(im,(540,760-int(40*(1-p))),'5 gifts',fnt(CRB,250),INK,p)
    words=['he’ll','actually','wear.']
    for k,w in enumerate(words):
        a=ease((t-0.5-k*0.25)/0.35); alpha_text(im,(540,1000+k*120),w,fnt(CRI,110),INK if k<2 else RED,a)
    a=ease((t-1.3)/0.4)
    if a>0: d.line([(440,1420),(440+int(200*a),1420)],fill=BRONZE,width=3)
    alpha_text(im,(540,1480),'For the operators, the builders & the crew',fnt(INTER,32),(90,80,66),a)
    return im
def seg(i,lt):
    f,name,colr,price,sc,blob=items[i]; g=G[f]; im=BG.copy(); d=ImageDraw.Draw(im)
    # colour block circle
    R=400; cx,cy=540,860
    d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=blob)
    z=sc*(0.97+0.03*lt/SEG)   # slow push, max 1.2x of source
    gg=g.resize((round(g.width*z),round(g.height*z)),Image.LANCZOS)
    x=cx-gg.width//2; y=cy-gg.height//2-int(6*math.sin(lt*1.6))
    P=80; sa=Image.new('L',(gg.width+2*P,gg.height+2*P),0); sa.paste(gg.getchannel('A').point(lambda v:60 if v>10 else 0),(P,P)); sa=sa.filter(ImageFilter.GaussianBlur(20))
    sh=Image.new('RGBA',sa.size,(40,30,20,255)); sh.putalpha(sa); im.alpha_composite(sh,(x-P,y+24-P)); im.alpha_composite(gg,(x,y))
    a=ease((lt-0.15)/0.4)
    alpha_text(im,(540,250),f'No. {i+1}',fnt(CRI,84),BRONZE,1)
    alpha_text(im,(540,1350+int(20*(1-a))),name,fnt(CRB,80),INK,a)
    alpha_text(im,(540,1445+int(20*(1-a))),colr.upper(),fnt(INTER,32),(90,80,66),a)
    b=ease((lt-0.35)/0.4)
    if b>0:
        lay=Image.new('RGBA',im.size,(0,0,0,0)); ld=ImageDraw.Draw(lay)
        tw=ld.textlength(price+' CAD',font=fnt(INTERB,40))+70
        ld.rounded_rectangle([540-tw/2,1505,540+tw/2,1585],radius=40,fill=RED+(int(255*b),))
        ld.text((540,1545),price+' CAD',font=fnt(INTERB,40),fill=(255,255,255,int(255*b)),anchor='mm'); im.alpha_composite(lay)
    return im
def end(lt):
    im=Image.new('RGBA',(W,H),INK+(255,)); 
    l=logo(330,IVORY); a=ease(lt/0.5); lay=Image.new('RGBA',im.size,(0,0,0,0)); lay.alpha_composite(l,((W-l.width)//2,430)); 
    if a<1: lay.putalpha(lay.getchannel('A').point(lambda v:int(v*a)))
    im.alpha_composite(lay)
    alpha_text(im,(540,900),'Wrap something',fnt(CRI,96),IVORY,ease((lt-0.2)/0.4))
    alpha_text(im,(540,1010),'he’ll actually wear.',fnt(CRI,96),IVORY,ease((lt-0.4)/0.4))
    alpha_text(im,(540,1160),'Shop now → maintradeapparel.ca',fnt(INTERB,44),(214,190,130),ease((lt-0.6)/0.4))
    alpha_text(im,(540,1240),'Ships in 2 business days with tracking',fnt(INTER,32),(190,184,172),ease((lt-0.8)/0.4))
    alpha_text(im,(540,1288),'across Canada & the continental USA',fnt(INTER,32),(190,184,172),ease((lt-0.8)/0.4))
    return im
def frame(t):
    if t<HOOK: cur=hook(t); prev=None
    elif t<END0:
        i=int((t-HOOK)//SEG); lt=t-HOOK-i*SEG; cur=seg(i,lt)
        TR=0.4
        if lt<TR:
            prev=hook(HOOK-0.01) if i==0 else seg(i-1,SEG-0.01); p=ease(lt/TR)
            bg=BG.copy()
            if p<0.5:
                q=p*2; lay=prev.copy(); lay.putalpha(int(255*(1-q))); bg.alpha_composite(lay,(0,-int(140*q)))
            else:
                q=(p-0.5)*2; lay=cur.copy(); lay.putalpha(int(255*q)); bg.alpha_composite(lay,(0,int(140*(1-q))))
            return bg
        return cur
    else:
        lt=t-END0
        if lt<0.4: return Image.blend(seg(4,SEG-0.01),end(lt),ease(lt/0.4))
        return end(lt)
    return cur
# --- music: lo-fi piano 84bpm, F major, swing ---
SR=M.SR; N=int(DUR*SR); L=np.zeros(N); R=np.zeros(N); B=60/84
chords=[[53,57,60,64],[50,53,57,60],[46,50,53,57],[48,52,55,58]]  # Fmaj7 Dm7 Bbmaj7 C7
bars=int(DUR/(4*B))+1
for bar in range(bars):
    t0=bar*4*B; ch=chords[bar%4]
    for j,m in enumerate(ch):
        x=M.note(M.mtof(m),4*B,'piano',a=0.01,d=1.8)*0.22; M.add(L,x*(1.1 if j<2 else 0.8),t0+j*0.012); M.add(R,x*(0.8 if j<2 else 1.1),t0+j*0.012)
    pad=M.lowpass(M.note(M.mtof(ch[0]-12),4*B,'pad',a=0.4,d=3,s=0.6),12)*0.25; M.add(L,pad,t0); M.add(R,pad,t0)
    if t0>=HOOK-0.1 and t0<DUR-2.5:
        for b in range(4):
            tb=t0+b*B
            if b in (0,2): k=M.lowpass(M.kick(),4)*0.55; M.add(L,k,tb); M.add(R,k,tb)
            if b in (1,3): s_=M.lowpass(M.snare(),5)*0.28; M.add(L,s_,tb); M.add(R,s_,tb+0.003)
            for h,sw in ((0,0),(0.5,0.08)):
                hh=M.hat()*0.22; M.add(L,hh,tb+(h+sw)*B); M.add(R,hh*0.8,tb+(h+sw)*B+0.002)
    # melody sparkle
    mel=[72,69,67,65] if bar%2==0 else [69,72,74,72]
    for k,m in enumerate(mel):
        x=M.note(M.mtof(m),B*0.9,'ep',a=0.005,d=0.5)*0.10; M.add(L,x*0.7,t0+k*B+0.5*B); M.add(R,x,t0+k*B+0.5*B)
# chime on each item
for i in range(5):
    t=HOOK+i*SEG
    for m,dl in ((84,0),(88,0.06),(91,0.12)):
        x=M.note(M.mtof(m),1.2,'sine',a=0.002,d=0.5)*0.07; M.add(L,x,t+dl); M.add(R,x,t+dl+0.01)
rng=np.random.default_rng(7); vin=M.lowpass(rng.normal(0,1,N),30)*0.02; L+=vin; R+=vin
fade=np.ones(N); fl=int(1.0*SR); fade[-fl:]=np.linspace(1,0,fl); fi=int(0.08*SR); fade[:fi]=np.linspace(0,1,fi); L*=fade; R*=fade
M.write(S+'/out/v2.wav',L,R)
out=S+'/out/MainTrade_GiftGuide_5Gifts.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',S+'/out/v2.wav',
 '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
for k in range(int(DUR*FPS)): p.stdin.write(frame(k/FPS).convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok')
