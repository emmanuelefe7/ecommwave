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

# =============== P2: phone-style UGC — I Dig Canada crewneck, Heather Dark Maroon ===============
def p2():
    crew=G('crew_0'); DUR=15.0
    BGW=radial((236,229,219),(176,164,150),cy=820,rx=900,ry=1200,pw=1.3)
    # subtle wood-ish table texture lines (procedural, soft)
    tex=np.asarray(BGW).copy().astype(float); yy=np.arange(H)[:,None]
    tex[...,:3]*=(1+0.008*np.sin(yy/9.0+np.sin(np.arange(W)[None,:]/140.0)*3))[...,None]
    BGW=Image.fromarray(np.clip(tex,0,255).astype(np.uint8),'RGBA')
    rng=np.random.default_rng(11); nx=np.cumsum(rng.normal(0,1,600)); ny=np.cumsum(rng.normal(0,1,600)); nr=np.cumsum(rng.normal(0,1,600))
    sm=lambda a: np.convolve(a-np.linspace(a[0],a[-1],len(a)),np.ones(15)/15,'same')
    nx,ny,nr=sm(nx)*1.4,sm(ny)*1.4,sm(nr)*0.05
    CAPS=[(0.2,2.6,["tell me you run an excavator","without telling me","you run an excavator"]),
          (2.8,5.2,["the crewneck does","the talking"]),
          (5.4,8.2,["excavator · maple leaf","Strong, Proud, Free"]),
          (8.4,11.0,["I Dig Canada crewneck","Heather Dark Maroon","(15 colours in store)"]),
          (11.2,13.4,["$42.95 CAD","ships in 2 business days, tracked"]),
          (13.6,15.0,["link in bio → maintradeapparel.ca"])]
    def frame(t):
        fi=min(599,int(t*FPS))
        # camera: slow push 1.0 -> 1.2 on the garment, with handheld drift
        if t<2.8: sc=1.02+0.06*ease(t/2.8); cy=880
        elif t<8.2: sc=1.08+0.12*ease((t-2.8)/2.0); cy=880+int(150*ease((t-2.8)/2.0))
        elif t<11.2: sc=1.2-0.12*ease((t-8.2)/1.0); cy=1030-int(150*ease((t-8.2)/1.0))
        else: sc=1.08; cy=880
        im=BGW.copy(); crew.put(im,sc,540+nx[fi],cy+ny[fi],sh=90,blur=24,dy=18)
        im=im.rotate(nr[fi],resample=Image.BICUBIC,center=(540,960),fillcolor=(176,164,150))
        d=ImageDraw.Draw(im)
        # phone UI hint: small top-left handle text
        d.text((60,96),'@andydeman59',font=fnt(INTERB,30),fill=(255,255,255,230),stroke_width=2,stroke_fill=(0,0,0,120))
        for a,b,lines in CAPS:
            if a<=t<b:
                al=int(255*min(1,(t-a)/0.12,(b-t)/0.12)); y=1360 if a>2.7 else 300
                for k,ln in enumerate(lines):
                    if t-a>=k*0.35: y=caption_box(d,540,y,ln,fnt(INTERB,46 if k==0 else 42),a=al)
        return im
    encode(S+'/out/P2_IDigCanadaCrew_HeatherDarkMaroon_UGC.mp4',frame,DUR,S+'/music/ugc_folk_f.wav')

# =============== P4: luxury slow reel — I Dig Canada hoodie, Sport Grey ===============
def p4():
    hood=G('hood_0'); DUR=15.0
    BG=radial((92,86,78),(22,20,18),cy=860,rx=820,ry=1100,pw=1.4)
    CRM=(244,238,226); GOLD=(206,170,104); SOFT=(186,178,166)
    LINES=[(0.4,'Grey sky.',CARDO),(1.5,'Grey hoodie.',CARDO),(2.7,'Loud print.',CARDOI)]
    def frame(t):
        im=BG.copy()
        sc=1.0+0.16*ease(t/11.0) if t<11 else 1.16-0.2*ease((t-11)/1.2)
        sc=min(sc,1.2); cy=900 if t<11 else 900-int(120*ease((t-11)/1.2))
        hood.put(im,sc,540,cy,sh=150,blur=40,dy=34)
        ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
        if t<5.6:
            for k,(a,txt,f) in enumerate(LINES):
                al=int(255*ease((t-a)/0.8)*(1-ease((t-5.0)/0.6)))
                if al>0: d.text((540,150+k*120+int((1-ease((t-a)/0.8))*20)),txt,font=fnt(f,96),fill=(GOLD if f==CARDOI else CRM)+(al,),anchor='mt')
        if 5.6<=t<11.2:
            al=int(255*ease((t-5.8)/0.8)*(1-ease((t-10.6)/0.6)))
            d.text((540,170),'THE I DIG CANADA HOODIE',font=fnt(INTERB,38),fill=CRM+(al,),anchor='mt')
            d.text((540,230),'Sport Grey',font=fnt(CARDOI,72),fill=GOLD+(al,),anchor='mt')
            a2=int(255*ease((t-7.4)/0.8)*(1-ease((t-10.6)/0.6)))
            d.text((540,1660),'bulldozer · maple leaf · Strong Proud Free',font=fnt(INTER,38),fill=SOFT+(a2,),anchor='mt')
            d.text((540,1720),'double-lined hood · ribbed cuffs',font=fnt(INTER,38),fill=SOFT+(a2,),anchor='mt')
        if t>=11.2:
            al=int(255*ease((t-11.3)/0.8))
            ov.alpha_composite(logo(200,CRM),(440,120)) if al>200 else None
            d.text((540,1420),'$56.95 CAD',font=fnt(CARDO,110),fill=CRM+(al,),anchor='mt')
            d.line([(440,1570),(640,1570)],fill=GOLD+(al,),width=2)
            d.text((540,1600),'Ships within 2 business days, tracked',font=fnt(INTER,38),fill=SOFT+(al,),anchor='mt')
            a3=int(255*ease((t-12.2)/0.8))
            d.text((540,1700),'Order yours  ·  maintradeapparel.ca',font=fnt(INTERB,44),fill=GOLD+(a3,),anchor='mt')
        im.alpha_composite(ov); return im
    encode(S+'/out/P4_IDigCanadaHoodie_SportGrey_Luxury.mp4',frame,DUR,S+'/music/neoclassical_f.wav')

# =============== P6: gift-guide reel — 4 hats ===============
def p6():
    DUR=15.0
    HATS=[('snap_8','Flat Bill Snapback','Navy','$45.12'),('truck_2','Foam Trucker','Navy/Navy','$33.95'),
          ('dad_7','Classic Dad Hat','Stone','$29.95'),('beanie_5','Sportsman 8" Beanie','Heather Royal','$28.95')]
    GS=[G(k) for k,_,_,_ in HATS]
    GR=(14,58,44); GRD=(6,30,22); CR=(246,240,226); RED=(196,38,44); GOLD=(226,186,96)
    BG=radial((26,88,66),GRD,cy=900,rx=820,ry=1100,pw=1.2)
    def hook(t):
        im=BG.copy(); d=ImageDraw.Draw(im)
        s1=spring(t/0.45); d.text((540-int((1-s1)*1100),420),'HARD TO',font=fnt(ANTON,210),fill=CR,anchor='mt')
        s2=spring((t-0.15)/0.45); d.text((540+int((1-s2)*1100),650),'SHOP FOR?',font=fnt(ANTON,210),fill=CR,anchor='mt')
        s3=spring((t-0.9)/0.45);
        if t>0.9: d.text((540,1000+int((1-s3)*500)),'Check his head.',font=fnt(CARDOI,110),fill=GOLD,anchor='mt')
        return im
    def hat(i,t):
        k,name,col,price=HATS[i]; im=BG.copy(); d=ImageDraw.Draw(im)
        d.text((540,190),f'0{i+1}',font=fnt(ANTON,160),fill=RED,anchor='mt')
        sp=spring(t/0.5); sc=1.05+0.1*ease(t/2.2)
        GS[i].put(im,sc,540+int((1-sp)*(900 if i%2 else -900)),860,sh=130,blur=34,dy=40)
        al=int(255*ease((t-0.35)/0.35)); ov=Image.new('RGBA',(W,H),(0,0,0,0)); o=ImageDraw.Draw(ov)
        o.text((540,1250),name,font=fnt(ANTON,104),fill=CR+(al,),anchor='mt')
        o.text((540,1390),col,font=fnt(CARDOI,64),fill=GOLD+(al,),anchor='mt')
        o.rounded_rectangle([340,1510,740,1620],radius=55,fill=CR+(al,)); o.text((540,1565),price+' CAD',font=fnt(INTERX,48),fill=GRD+(al,),anchor='mm')
        im.alpha_composite(ov); return im
    def grid(t):
        im=BG.copy(); d=ImageDraw.Draw(im)
        d.text((540,150),'Pick one.',font=fnt(ANTON,150),fill=CR,anchor='mt')
        d.text((540,320),'Or all four.',font=fnt(CARDOI,96),fill=GOLD,anchor='mt')
        for i in range(4):
            p=spring((t-i*0.12)/0.45); cx=290+(i%2)*500; cy=760+(i//2)*520
            d.rounded_rectangle([cx-230,cy-230+int((1-p)*1400),cx+230,cy+230+int((1-p)*1400)],radius=30,fill=(255,255,255,255))
            g=GS[i]; sc=min(0.95,400/g.g.width,330/g.g.height); g.put(im,sc,cx,cy-30+int((1-p)*1400),sh=60,blur=16,dy=12)
            d=ImageDraw.Draw(im); d.text((cx,cy+150+int((1-p)*1400)),HATS[i][3]+' CAD',font=fnt(INTERX,40),fill=GRD,anchor='mt')
        return im
    def end(t):
        im=BG.copy(); d=ImageDraw.Draw(im); im.alpha_composite(logo(300,CR),(390,260)); d=ImageDraw.Draw(im)
        s=spring(t/0.5); d.text((540,760),'SHIPS IN',font=fnt(ANTON,int(170*(0.6+0.4*s))),fill=CR,anchor='mt')
        d.text((540,960),'2 BUSINESS DAYS',font=fnt(ANTON,int(130*(0.6+0.4*s))),fill=GOLD,anchor='mt')
        d.text((540,1150),'with tracking, across Canada & the continental USA',font=fnt(INTER,36),fill=CR,anchor='mt')
        d.rounded_rectangle([140,1330,940,1460],radius=65,fill=RED); d.text((540,1395),'Shop the hats → maintradeapparel.ca',font=fnt(INTERB,42),fill=CR,anchor='mm')
        return im
    SC=[(0,2.2,hook),(2.2,4.3,lambda t:hat(0,t)),(4.3,6.4,lambda t:hat(1,t)),(6.4,8.5,lambda t:hat(2,t)),(8.5,10.6,lambda t:hat(3,t)),(10.6,12.9,grid),(12.9,15.0,end)]
    def frame(t):
        for k,(a,b,fn) in enumerate(SC):
            if a<=t<b or k==len(SC)-1:
                cur=fn(t-a)
                if k>0 and t-a<0.18:
                    pa,pb,pf=SC[k-1]; prev=pf(pb-pa-0.01); p=ease((t-a)/0.18); off=int(W*p)
                    im=Image.new('RGBA',(W,H)); im.alpha_composite(prev,(-off,0)); im.alpha_composite(cur,(W-off,0)); return im
                return cur
    encode(S+'/out/P6_GiftGuide_4Hats_Reel.mp4',frame,DUR,S+'/music/festive_funk_f.wav')

for name in sys.argv[1:]: globals()[name]()
