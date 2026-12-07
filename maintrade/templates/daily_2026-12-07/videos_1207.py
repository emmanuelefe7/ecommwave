import sys; sys.path.insert(0,'.')
from vlib import *
import os; os.makedirs('out',exist_ok=True)
WHITE=(255,255,255); BLACK=(12,12,12)
CARDOR=F+'cardo/Cardo-Regular.ttf'

# =============== V1 15:00: phone-style UGC reel — I Dig Canada hoodie (bulldozer), Royal Blue ===============
def v1():
    hood=G('hood_royal'); DUR=15.0
    # cold-morning backdrop: soft grey-blue sky to concrete floor
    yy=np.linspace(0,1,H)[:,None]; top=np.array([196,206,216]); mid=np.array([226,228,228]); bot=np.array([168,166,160])
    col=np.where(yy<0.62,top+(mid-top)*(yy/0.62),mid+(bot-mid)*((yy-0.62)/0.38))
    base=np.repeat(col[:,None,:],W,1).reshape(H,W,3).astype(np.uint8)
    BG=Image.fromarray(np.dstack([base,np.full((H,W),255,np.uint8)]),'RGBA')
    d0=ImageDraw.Draw(BG); d0.rectangle([0,int(H*0.62),W,int(H*0.62)+3],fill=(150,148,142,255))
    caps=[(0.0,2.8,['things that just make','sense in December:']),
          (2.8,5.4,['1. coffee before the','machine warms up ☕'.replace(' ☕','')]),
          (5.4,8.2,['2. a hoodie that says','what you do']),
          (8.2,11.0,['I Dig Canada hoodie','in Royal Blue']),
          (11.0,15.0,['$56.95 CAD','ships in 2 business days, tracked'])]
    rng=np.random.default_rng(7)
    sx=np.cumsum(rng.normal(0,1,int(DUR*FPS)+5)); sy=np.cumsum(rng.normal(0,1,int(DUR*FPS)+5))
    sx=np.convolve(sx-np.linspace(0,sx[-1],len(sx)),np.ones(9)/9,'same'); sy=np.convolve(sy-np.linspace(0,sy[-1],len(sy)),np.ones(9)/9,'same')
    def frame(t):
        fi=int(t*FPS); im=BG.copy()
        # garment: gentle handheld drift; slow push toward the print 5.4-8.2
        if t<5.4: sc=1.0+0.03*t/5.4; cy=1000
        elif t<8.2: k=ease((t-5.4)/1.2); sc=1.03+0.12*k; cy=1000+90*k
        else: k=ease((t-8.2)/0.8); sc=1.15-0.13*k; cy=1090-90*k
        hood.put(im,sc,540+sx[fi]*1.6,cy+sy[fi]*1.6,sh=70,blur=36,dy=30)
        d=ImageDraw.Draw(im)
        for a,b,lines in caps:
            if a<=t<b:
                y=300; f=fnt(INTER,50)
                for ln in lines: y=caption_box(d,540,y,ln,f)
                if b==15.0 and t>11.6:
                    pill(d,540,1700,'link in bio → maintradeapparel.ca',fnt(INTERB,40),fg=WHITE,bg=(22,58,190))
                if a==8.2:
                    d.text((540,1640),'bulldozer · maple leaf · Strong Proud Free',font=fnt(INTER,34),fill=(40,40,44,255),anchor='mm')
        return im
    encode('out/P2_IDigCanadaHoodie_RoyalBlue_UGC.mp4',frame,DUR,'music/folk_morning.wav')

# =============== V2 21:00: gift-guide reel — 4 gifts under $50 ===============
def pill(d,cx,cy,text,f,fg=(0,0,0),bg=(255,255,255),padx=30,pady=18):
    bb=d.textbbox((cx,cy),text,font=f,anchor='mm')
    d.rounded_rectangle([bb[0]-padx,bb[1]-pady,bb[2]+padx,bb[3]+pady],radius=18,fill=bg+(255,))
    d.text((cx,cy),text,font=f,fill=fg+(255,),anchor='mm')
def v2():
    DUR=16.0
    GRN=(18,64,44); CRM=(247,240,226); GOLD=(222,184,104); RED=(200,36,44)
    BG=radial((30,92,64),(8,34,22),cy=860,rx=900,ry=1200,pw=1.1)
    items=[('soft_hnavy','01','I Dig Canada Softstyle Tee','Heather Navy','$32.95'),
           ('trucker_wr','02','Valucap Foam Trucker','White/Royal','$33.95'),
           ('zone_orange','03','Zone Performance Tee','Sport Burnt Orange','$39.95'),
           ('polo_white','04','CORE365 Piqué Polo','White','$45.89')]
    gs={k:G(k) for k,*_ in items}
    def intro(t):
        im=BG.copy(); d=ImageDraw.Draw(im)
        k=spring(t/0.5); d.text((540,560),'4 GIFTS.',font=fnt(ANTON,int(230*(0.6+0.4*k))),fill=CRM+(255,),anchor='mt')
        k2=spring((t-0.35)/0.5)
        if t>0.35: d.text((540,860),'ALL UNDER $50.',font=fnt(ANTON,int(150*(0.6+0.4*k2))),fill=GOLD+(255,),anchor='mt')
        if t>0.9: d.text((540,1100),'Zero guesswork.',font=fnt(CARDOI,84),fill=CRM+(int(255*eo((t-0.9)/0.4)),),anchor='mt')
        return im
    def card(t,i):
        k,num,name,colr,price=items[i]; im=BG.copy(); d=ImageDraw.Draw(im)
        e=eo(t/0.45); x=540+(1-e)*1100
        d.rounded_rectangle([x-450,250,x+450,1380],radius=40,fill=CRM+(255,))
        sc=1.0+0.06*ease(t/2.4)
        gs[k].put(im,sc,x,800,sh=80,blur=26,dy=20)
        d=ImageDraw.Draw(im)
        d.text((x-400,290),num,font=fnt(ANTON,110),fill=RED+(255,))
        d.text((540,1450),name,font=fnt(INTERB,52),fill=CRM+(255,),anchor='mt')
        d.text((540,1525),colr,font=fnt(INTER,40),fill=(200,214,204,255),anchor='mt')
        kp=spring((t-0.4)/0.5)
        if t>0.4: d.text((540,1600),price,font=fnt(ANTON,int(130*(0.6+0.4*kp))),fill=GOLD+(255,),anchor='mt')
        d.text((540,1790),'CAD',font=fnt(INTERB,30),fill=(200,214,204,255),anchor='mt')
        return im
    def grid(t):
        im=BG.copy(); d=ImageDraw.Draw(im)
        d.text((540,150),'Pick one. Or the whole list.',font=fnt(CARDOI,70),fill=CRM+(255,),anchor='mt')
        for i,(k,num,name,colr,price) in enumerate(items):
            cx=290+(i%2)*500; cy=560+(i//2)*560; e=spring((t-0.12*i)/0.5)
            if e<=0: continue
            d.rounded_rectangle([cx-225,cy-240,cx+225,cy+240],radius=28,fill=CRM+(255,))
            g=gs[k]; s=min(400/g.g.height,380/g.g.width)*(0.7+0.3*e)
            g.put(im,s,cx,cy-20,sh=60,blur=18,dy=12); d=ImageDraw.Draw(im)
            d.text((cx,cy+200),price,font=fnt(ANTON,44),fill=RED+(255,),anchor='mm')
        if t>0.8:
            d.text((540,1430),'Ships within 2 business days, tracked',font=fnt(INTERB,40),fill=CRM+(255,),anchor='mt')
            d.text((540,1490),'across Canada & the continental USA',font=fnt(INTER,36),fill=(200,214,204,255),anchor='mt')
        if t>1.3: pill(d,540,1680,'Shop the list → maintradeapparel.ca',fnt(INTERX,44),fg=GRN,bg=GOLD)
        return im
    def frame(t):
        if t<2.4: return intro(t)
        for i in range(4):
            a=2.4+i*2.4
            if t<a+2.4: return card(t-a,i)
        return grid(t-12.0)
    encode('out/P4_GiftGuide_Under50_Reel.mp4',frame,DUR,'music/holiday_pop.wav')

which=sys.argv[1] if len(sys.argv)>1 else 'all'
if which in ('1','all'): v1()
if which in ('2','all'): v2()
