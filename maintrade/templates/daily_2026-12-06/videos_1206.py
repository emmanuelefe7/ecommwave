import sys; sys.path.insert(0,'.')
from vlib import *
import os; os.makedirs('out',exist_ok=True)
ARCH=glob.glob('/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/*.ttf')[0]
CARDOR=F+'cardo/Cardo-Regular.ttf'
WHITE=(255,255,255); BLACK=(12,12,12)

def text_fit(d,txt,fp,maxw,start):
    s=start
    while d.textlength(txt,font=fnt(fp,s))>maxw and s>20: s-=4
    return fnt(fp,s)
def solid(c): return Image.new('RGBA',(W,H),c+(255,))
def pill(d,cx,cy,text,f,fg=(0,0,0),bg=(255,255,255),padx=30,pady=18):
    bb=d.textbbox((cx,cy),text,font=f,anchor='mm')
    d.rounded_rectangle([bb[0]-padx,bb[1]-pady,bb[2]+padx,bb[3]+pady],radius=18,fill=bg+(255,))
    d.text((cx,cy),text,font=f,fill=fg+(255,),anchor='mm')

# =============== P2: CGI-style motion ad — I Dig Canada hoodie (excavator), Red ===============
def p2():
    hood=G('hood_red'); DUR=15.0
    RED=(196,22,34); DRED=(92,8,14); CH=(22,22,24); CREAM=(246,240,228)
    BG_CH=radial((46,44,46),(10,10,12),cy=860,rx=900,ry=1100,pw=1.2)
    BG_RED=radial((214,32,44),(110,10,18),cy=900,rx=900,ry=1200,pw=1.1)
    lg_w=logo(200,WHITE)
    def scene1(t):   # 0-1.8 hook: RED ALERT.
        im=BG_RED.copy(); d=ImageDraw.Draw(im)
        k=spring(t/0.5); f=fnt(ANTON,int(330*(0.6+0.4*k)))
        d.text((540,250),'RED',font=f,fill=WHITE+(255,),anchor='mt')
        k2=spring((t-0.25)/0.5)
        if t>0.25: d.text((540,620),'ALERT.',font=fnt(ANTON,int(230*(0.6+0.4*k2))),fill=(20,6,8,255),anchor='mt')
        ky=spring((t-0.35)/0.7); hood.put(im,0.92+0.08*ky,540,1900-(1900-1320)*ky,sh=120)
        return im
    def scene2(t):   # 1.8-4.4 giant I DIG / CANADA behind garment, push-in
        im=BG_CH.copy(); d=ImageDraw.Draw(im)
        s=eo(t/0.4); x=1400-860*s
        f=fnt(ANTON,300); d.text((x,170),'I DIG',font=f,fill=(0,0,0,0),stroke_width=5,stroke_fill=RED+(255,),anchor='mt')
        x2=-320+860*s; d.text((x2,1380),'CANADA',font=fnt(ANTON,250),fill=RED+(255,),anchor='mt')
        sc=1.02+0.14*ease(t/2.6)
        hood.put(im,sc,540,980,sh=150,blur=34)
        return im
    def scene3(t):   # 4.4-7.4 split: print callout
        im=solid(CH); d=ImageDraw.Draw(im)
        d.rectangle([0,0,W,980],fill=CREAM+(255,))
        hood.put(im,1.0+0.12*ease(t/3.0),540,520,sh=130)
        lines=[('EXCAVATOR',ANTON,120,WHITE),('MAPLE LEAF',ANTON,120,(232,40,52)),('STRONG, PROUD, FREE',ANTON,88,CREAM)]
        y=1060
        for i,(tx,fp,sz,col) in enumerate(lines):
            k=spring((t-0.2-0.35*i)/0.6)
            if k>0: d.text((540+(1-k)*900,y),tx,font=fnt(fp,sz),fill=col+(255,),anchor='mt')
            y+=sz+40
        return im
    def scene4(t):   # 7.4-10.2 features fly in, garment on the left
        im=BG_CH.copy(); d=ImageDraw.Draw(im)
        hood.put(im,0.8,290+int(24*ease(t/2.8)),880,sh=150)
        kh=spring(t/0.45); d.text((540,200+int((1-kh)*-200)),'WHAT YOU GET',font=fnt(ANTON,150),fill=WHITE+(255,),anchor='mt')
        feats=['8 oz. heavy blend','Double-lined hood','Pouch pocket','Pill-resistant yarn']
        for i,tx in enumerate(feats):
            k=spring((t-0.15-0.4*i)/0.6)
            if k<=0: continue
            y=560+i*170; x=620+(1-k)*500
            d.rounded_rectangle([x,y,x+400,y+120],radius=22,fill=RED+(255,))
            d.text((x+200,y+60),tx,font=text_fit(d,tx,INTERB,360,44),fill=WHITE+(255,),anchor='mm')
        d.text((540,1580),'Built for site mornings.',font=fnt(CARDOI,64),fill=CREAM+(255,),anchor='mt')
        return im
    def scene5(t):   # 10.2-12.4 trust
        im=BG_RED.copy(); d=ImageDraw.Draw(im)
        k=spring(t/0.5); d.text((540,560),'4.8/5',font=fnt(ANTON,int(300*(0.7+0.3*k))),fill=WHITE+(255,),anchor='mt')
        d.text((540,920),'AVERAGE ON REVIEWS.IO',font=fnt(INTERX,52),fill=CREAM+(255,),anchor='mt')
        k2=spring((t-0.6)/0.5)
        if k2>0:
            d.rounded_rectangle([140,1120,940,1260],radius=30,fill=(20,6,8,int(255*min(1,k2))))
            d.text((540,1190),'Quality guarantee',font=fnt(INTERX,56),fill=WHITE+(255,),anchor='mm')
        return im
    def scene6(t):   # 12.4-15 end card
        im=BG_CH.copy(); d=ImageDraw.Draw(im)
        ky=spring(t/0.6); hood.put(im,1.0,540,700+int((1-ky)*700),sh=150)
        d.text((540,1250),'I DIG CANADA HOODIE · RED',font=fnt(INTERX,44),fill=CREAM+(255,),anchor='mt')
        d.text((540,1320),'From $54.95 CAD',font=fnt(ANTON,120),fill=WHITE+(255,),anchor='mt')
        d.text((540,1480),'Ships within 2 business days, tracked',font=fnt(INTERB,40),fill=(200,196,190,255),anchor='mt')
        k=spring((t-0.4)/0.5)
        if k>0:
            d.rounded_rectangle([170,1580,910,1710],radius=65,fill=RED+(255,))
            d.text((540,1645),'ORDER YOURS →',font=fnt(INTERX,56),fill=WHITE+(255,),anchor='mm')
        d.text((540,1760),'maintradeapparel.ca',font=fnt(INTERB,40),fill=CREAM+(255,),anchor='mt')
        im.alpha_composite(lg_w,(440,90))
        return im
    cuts=[(0,1.8,scene1),(1.8,4.4,scene2),(4.4,7.4,scene3),(7.4,10.2,scene4),(10.2,12.4,scene5),(12.4,15.0,scene6)]
    def frame(t):
        for i,(a,b,fn) in enumerate(cuts):
            if a<=t<b: cur=fn(t-a); break
        else: cur=cuts[-1][2](t-cuts[-1][0])
        # whip transition: in the first 0.18s of a cut, slide the new scene in horizontally (direction alternates)
        for i,(a,b,fn) in enumerate(cuts[1:],1):
            if a<=t<a+0.18:
                p=eo((t-a)/0.18); prev=cuts[i-1][2](a-0.001-cuts[i-1][0]); sgn=1 if i%2 else -1
                out=Image.new('RGBA',(W,H)); out.alpha_composite(prev,(int(-sgn*W*p),0)); out.alpha_composite(cur,(int(sgn*W*(1-p)),0))
                # 2-frame directional blur only on the moving seam
                return out
        return cur
    encode('out/P2_IDigCanadaHoodie_Red_Motion.mp4',frame,DUR,'music/trap.wav')

# =============== P4: colour-choice reel — Sonic Heather tee (Santa), 8 colours ===============
def p4():
    DUR=15.0; beat=60/122
    cols=[('Athletic Heather',(150,150,150)),('Black Heather',(30,30,32)),('Dark Grey Heather',(96,96,98)),('Sport Dark Navy Heather',(24,32,64)),
          ('Sp Forest Heather',(22,92,60)),('Sp Maroon Heather',(110,40,60)),('Sp Red Heather',(180,24,36)),('Sp Royal Heather',(26,58,170))]
    cards={}
    for n,_ in cols:
        im=Image.open('src/sonic_'+n.replace(' ','')+'.png').convert('RGBA')
        bb=ImageOps_bbox(im); im=im.crop(bb); cards[n]=im
    def card(n,sc):
        im=cards[n]; key=(n,round(sc,3))
        if key not in _cc:
            g=im.resize((round(im.width*sc),round(im.height*sc)),Image.LANCZOS)
            pad=Image.new('RGBA',(g.width+60,g.height+60),(255,255,255,255)); pad.alpha_composite(g,(30,30))
            m=Image.new('L',pad.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,pad.width-1,pad.height-1],radius=34,fill=255); pad.putalpha(m)
            _cc[key]=pad
        return _cc[key]
    _cc={}
    def bgc(c,dark=0.55): return tuple(int(v*dark) for v in c)
    def hook(t):
        n,c=cols[7]; im=radial(bgc(c,0.9),bgc(c,0.35)); d=ImageDraw.Draw(im)
        k=spring(t/0.45); cd=card(n,1.15); im.alpha_composite(cd,(540-cd.width//2,int(480+(1-k)*900)))
        d.text((540,150),"Santa's pointing",font=fnt(ARCH,84),fill=WHITE+(255,),anchor='mt')
        d.text((540,260),'at you.',font=fnt(ARCH,84),fill=(255,214,90,255),anchor='mt')
        if t>1.0:
            k2=spring((t-1.0)/0.4); pill(d,540,int(1660+(1-k2)*300),'Pick his colour.',fnt(INTERX,64),fg=BLACK,bg=WHITE)
        return im
    seg=2*beat  # one colour per 2 beats
    def colour(i,t):
        n,c=cols[i]; im=radial(bgc(c,0.95),bgc(c,0.4)); d=ImageDraw.Draw(im)
        punch=1.0+0.04*(1-eo(t/0.25)); cd=card(n,1.14*punch)
        im.alpha_composite(cd,(540-cd.width//2,900-cd.height//2))
        d.text((540,150),f'{i+1:02d}',font=fnt(ANTON,170),fill=WHITE+(255,),anchor='mt')
        label=n.upper(); f=text_fit(d,label,INTERX,960,68)
        pill(d,540,1640,label,f,fg=BLACK,bg=WHITE)
        return im
    def grid(t):
        im=solid((18,18,20)); d=ImageDraw.Draw(im)
        d.text((540,120),'Which number',font=fnt(ARCH,80),fill=WHITE+(255,),anchor='mt')
        d.text((540,225),'is his?',font=fnt(ARCH,80),fill=(255,214,90,255),anchor='mt')
        for i,(n,c) in enumerate(cols):
            k=spring((t-0.08*i)/0.45)
            if k<=0: continue
            cx=150+(i%4)*260; cy=470+(i//4)*560
            cd=card(n,0.36); im.alpha_composite(cd,(cx-cd.width//2,int(cy+(1-k)*400)))
            d.text((cx,int(cy+(1-k)*400)+cd.height+14),f'{i+1:02d}',font=fnt(ANTON,64),fill=WHITE+(255,),anchor='mt')
        pill(d,540,1700,'Comment your number',fnt(INTERX,58),fg=BLACK,bg=WHITE)
        return im
    def end(t):
        n,c=cols[3]; im=radial(bgc(c,1.2),bgc(c,0.4)); d=ImageDraw.Draw(im)
        cd=card(n,1.0); k=spring(t/0.5); im.alpha_composite(cd,(540-cd.width//2,int(270+(1-k)*600)))
        im.alpha_composite(logo(170,WHITE),(455,70))
        d.text((540,1170),'SONIC HEATHER PERFORMANCE TEE',font=fnt(INTERX,40),fill=WHITE+(255,),anchor='mt')
        d.text((540,1235),'$37.95 CAD',font=fnt(ANTON,130),fill=WHITE+(255,),anchor='mt')
        d.text((540,1410),'Ships within 2 business days, tracked',font=fnt(INTERB,40),fill=(225,228,240,255),anchor='mt')
        k2=spring((t-0.4)/0.5)
        if k2>0:
            d.rounded_rectangle([190,1510,890,1640],radius=65,fill=(255,214,90,255)); d.text((540,1575),'GET YOURS TODAY',font=fnt(INTERX,54),fill=BLACK+(255,),anchor='mm')
        d.text((540,1690),'maintradeapparel.ca',font=fnt(INTERB,42),fill=WHITE+(255,),anchor='mt')
        return im
    T0=2.2; TG=T0+8*seg; TE=TG+2.4
    def frame(t):
        if t<T0: return hook(t)
        if t<TG: i=int((t-T0)/seg); return colour(i,t-T0-i*seg)
        if t<TE: return grid(t-TG)
        return end(t-TE)
    print('p4 timing',T0,TG,TE)
    encode('out/P4_SonicHeatherTee_8Colours_ColourPick.mp4',frame,DUR,'music/disco_house.wav')

def ImageOps_bbox(im):
    a=np.asarray(im.convert('RGB')).astype(int); m=(np.abs(a-255).sum(2)>30)
    ys,xs=np.where(m); pad=14
    return (max(0,xs.min()-pad),max(0,ys.min()-pad),min(im.width,xs.max()+pad),min(im.height,ys.max()+pad))

# =============== P6: luxury slow reel — Lake Ontario crewneck, Charcoal ===============
def p6():
    crew=G('lake_crew_charcoal'); DUR=16.0
    BG=radial((84,74,62),(14,12,11),cy=780,rx=700,ry=900,pw=1.2)
    CRM=(244,236,222); GOLD=(206,170,108); SOFT=(176,168,156)
    lg=logo(150,CRM)
    lines=[(0.15,3.4,[("The beaver",CARDO,96,CRM),("always wins.",CARDOI,96,GOLD)]),
           (3.6,6.8,[("Lake Ontario,",CARDO,84,CRM),("worn close to home.",CARDOI,80,GOLD)]),
           (7.0,10.2,[("The Lake Ontario crewneck",CARDO,66,CRM),("in Charcoal",CARDOI,72,GOLD)]),
           (10.4,13.0,[("8 oz. heavy blend · classic fit",INTERB,40,SOFT),("From $42.95 CAD",CARDO,92,CRM)]),
           (13.2,16.0,[("Ships within 2 business days",INTERB,40,SOFT),("Shop now",CARDOI,92,GOLD),("maintradeapparel.ca",INTERB,40,CRM)])]
    def frame(t):
        im=BG.copy()
        sc=1.05+0.13*ease(t/DUR)   # slow push-in (max 1.18)
        crew.put(im,sc,540,780-int(30*ease(t/DUR)),sh=150,blur=40,dy=30)
        d=ImageDraw.Draw(im)
        for a,b,ls in lines:
            if not (a<=t<b+0.4): continue
            fade_out=1-ease((t-b)/0.4) if t>b else 1
            words_total=sum(len(x[0].split()) for x in ls); wi=0
            y=1350
            for tx,fp,sz,col in ls:
                f=fnt(fp,sz); words=tx.split(); full=d.textlength(tx,font=f); x=540-full/2
                for w in words:
                    k=ease((t-a-wi*0.16)/0.5); wi+=1
                    if k>0:
                        al=int(255*k*fade_out); d.text((x,y+int((1-k)*18)),w,font=f,fill=col+(al,))
                    x+=d.textlength(w+' ',font=f)
                y+=int(sz*1.25)
        if t>13.2: im.alpha_composite(lg,(465,80)) if True else None
        d.line([(470,1305),(610,1305)],fill=GOLD+(200,),width=2)
        return im
    encode('out/P6_LakeOntarioCrew_Charcoal_Luxury.mp4',frame,DUR,'music/lofi_jazz.wav')

for name in sys.argv[1:]: globals()[name]()
