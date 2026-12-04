import sys; sys.path.insert(0,'.')
from common import *
S=sys.argv[1]
CARDO='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf'
CARDOI='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Italic.ttf'
MONT='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'

# ---------- P1: bold streetwear poster — I Dig Canada (excavator) hoodie, Purple ----------
GROUND=(244,241,247,255); PU=(92,52,140,255); PUD=(44,24,70,255); WHITE=(255,255,255,255); YEL=(255,204,0,255)
c=Image.new('RGBA',(W,H),GROUND); d=ImageDraw.Draw(c)
d.text((540,28),'PURPLE',font=font(ANTON,330),fill=PU,anchor='mt')
g=garment(S+'/cut/idc_purple.png',1.1); gx=(W-g.width)//2; gy=318
c.alpha_composite(shadow(g,30,110,(0,26)),(gx-60,gy-60+26)); c.alpha_composite(g,(gx,gy)); print('P1 garment',g.size,gy+g.height)
d=ImageDraw.Draw(c)
d.rectangle([0,1010,W,H],fill=PUD)
d.text((60,1040),'Who said operators only wear grey?',font=font(INTERB,38),fill=WHITE)
d.text((60,1096),'I DIG CANADA HOODIE · PURPLE · EXCAVATOR + MAPLE LEAF',font=font(INTERB,22),fill=(208,192,232,255))
d.text((60,1160),'FROM',font=font(INTERB,24),fill=(208,192,232,255))
d.text((60,1188),'$54.95',font=font(ANTON,92),fill=WHITE)
d.text((60+d.textlength('$54.95',font=font(ANTON,92))+14,1238),'CAD',font=font(INTERB,28),fill=(208,192,232,255))
d.rounded_rectangle([620,1180,1020,1262],radius=41,fill=YEL); d.text((820,1221),'Get yours today →',font=font(INTERB,30),fill=PUD,anchor='mm')
d.text((1020,1302),'Ships in 2 business days · maintradeapparel.ca',font=font(INTER,20),fill=(208,192,232,255),anchor='rm')
c.convert('RGB').save(S+'/out/P1_IDigCanadaHoodie_Purple_Poster.jpg',quality=93)

# ---------- P3: dark premium — Mistakes tee, Antique Jade Dome ----------
BLK=(10,10,11,255); GOLD=(201,163,92,255); GOLDL=(232,205,150,255); SOFT=(170,166,158,255)
yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.sqrt(((xx-540)/620)**2+((yy-560)/560)**2),0,1)**1.4
base=np.array([10,10,11]); spot=np.array([58,58,60])
arr=(spot*(1-r[...,None])+base*r[...,None]).astype(np.uint8)
c=Image.fromarray(np.dstack([arr,np.full((H,W),255,np.uint8)]),'RGBA'); d=ImageDraw.Draw(c)
place_logo(c,540,52,120,white=True)
d=ImageDraw.Draw(c); tracked(d,(540,190),'THE JOBSITE HUMOUR COLLECTION',font(INTER,20),GOLD,track=8)
g=garment(S+'/cut/mist_jade.png',1.2); gx=(W-g.width)//2; gy=250
c.alpha_composite(shadow(g,36,160,(0,30)),(gx-60,gy-60+30)); c.alpha_composite(g,(gx,gy)); gb=gy+g.height; print('P3 garment',g.size,gb)
d=ImageDraw.Draw(c)
d.text((540,gb+40),'Lessons learned.',font=font(CARDO,78),fill=(245,240,230,255),anchor='mt')
d.text((540,gb+128),'More pending.',font=font(CARDOI,78),fill=GOLDL,anchor='mt')
d.line([(420,gb+240),(660,gb+240)],fill=GOLD,width=2)
tracked(d,(540,gb+262),"I'VE LEARNED SO MUCH FROM MY MISTAKES TEE · ANTIQUE JADE DOME",font(INTERB,17),(230,226,218,255),track=2)
tracked(d,(540,gb+300),'$29.95 CAD',font(INTERB,30),GOLD,track=5)
tracked(d,(540,H-70),'TAP THE LINK IN BIO  ·  MAINTRADEAPPAREL.CA',font(INTER,18),SOFT,track=4)
c.convert('RGB').save(S+'/out/P3_MistakesTee_AntiqueJadeDome_DarkPremium.jpg',quality=93)

# ---------- P6: colourway grid — Youth Heavy Blend Crewneck ----------
PAPER=(247,244,238,255); INK=(22,21,19,255); RED=(198,34,44,255)
c=Image.new('RGBA',(W,H),PAPER); d=ImageDraw.Draw(c)
d.text((60,40),'MINI CREW.',font=font(ANTON,104),fill=INK)
d.text((60,196),'The MainTrade excavator print, sized for kids.',font=font(INTER,30),fill=(90,84,76,255))
place_logo(c,W-140,58,150)
cols=[('Black','Black'),('Dark_Heather','Dark Heather'),('Navy','Navy'),('Red','Red'),('Royal','Royal'),('Sport_Grey','Sport Grey')]
cw,ch=320,380
for i,(k,name) in enumerate(cols):
    x0=60+(i%3)*(cw+20); y0=262+(i//3)*(ch+20)
    d.rounded_rectangle([x0,y0,x0+cw,y0+ch],radius=20,fill=(255,255,255,255))
    g=garment(S+f'/cut/youth_{k}.png',1.0); s=min(1.0,(cw-30)/g.width,(ch-80)/g.height); g=g.resize((round(g.width*s),round(g.height*s)),Image.LANCZOS)
    c.alpha_composite(g,(x0+(cw-g.width)//2,y0+14+(ch-80-g.height)//2))
    d=ImageDraw.Draw(c); d.text((x0+24,y0+ch-50),f'0{i+1}',font=font(ANTON,34),fill=RED); d.text((x0+70,y0+ch-44),name,font=font(INTERB,26),fill=INK)
d=ImageDraw.Draw(c)
d.text((60,1066),'YOUTH HEAVY BLEND CREWNECK · MAINTRADE APPAREL PRINT',font=font(INTERB,22),fill=INK)
d.text((60,1108),'$39.95 CAD  ·  Ships within 2 business days, tracked',font=font(INTER,26),fill=(90,84,76,255))
d.rounded_rectangle([60,1178,500,1262],radius=42,fill=RED); d.text((280,1220),'Shop now →',font=font(INTERB,32),fill=(255,255,255,255),anchor='mm')
d.text((1020,1220),'Which number for your kid?',font=font(INTERB,28),fill=INK,anchor='rm')
d.text((1020,1300),'maintradeapparel.ca',font=font(INTER,22),fill=(120,112,100,255),anchor='rm')
c.convert('RGB').save(S+'/out/P6_YouthCrewneck_6Colours_Grid.jpg',quality=93)

# ---------- P5: clean luxury editorial — CORE365 polo, True Royal (red plaid truck chest print) ----------
INK=(22,21,19,255); IVORY=(243,239,231,255); BRONZE=(110,85,38,255)
c=Image.new('RGBA',(W,H),IVORY); d=ImageDraw.Draw(c)
d.rectangle([36,36,W-36,H-36],outline=(205,195,175,255),width=2)
tracked(d,(540,84),'MAINTRADE APPAREL',font(INTERB,22),INK,track=10)
tracked(d,(540,124),'THE HOLIDAY PARTY EDIT',font(INTER,20),BRONZE,track=9)
d.text((540,188),'Festive, but make',font=font(CARDO,80),fill=INK,anchor='mt')
d.text((540,278),'it subtle.',font=font(CARDOI,80),fill=BRONZE,anchor='mt')
g=garment(S+'/cut/polo_royal.png',1.2); gx=(W-g.width)//2; gy=400
c.alpha_composite(shadow(g,34,80,(0,26)),(gx-60,gy-60+26)); c.alpha_composite(g,(gx,gy)); gb=gy+g.height; print('P5 garment',g.size,gb)
d=ImageDraw.Draw(c)
# callout to the chest print
px,py=612,585
d.line([(px+46,py),(860,py-36)],fill=BRONZE,width=2); d.ellipse([px+40,py-6,px+52,py+6],fill=BRONZE)
d.text((946,py-104),'red plaid truck',font=font(CARDOI,30),fill=INK,anchor='ra') if False else None
d.text((900,py-118),'Red plaid truck,',font=font(CARDOI,30),fill=INK,anchor='mt'); d.text((900,py-84),'tree in the back.',font=font(CARDOI,30),fill=INK,anchor='mt')
d.line([(440,gb+44),(640,gb+44)],fill=BRONZE,width=2)
tracked(d,(540,gb+68),"CORE365 MEN'S ORIGIN PERFORMANCE PIQUÉ POLO",font(INTERB,22),INK,track=3)
tracked(d,(540,gb+106),'TRUE ROYAL  ·  FROM $45.89 CAD',font(INTERB,26),BRONZE,track=5)
d.text((540,gb+170),'Order yours → maintradeapparel.ca',font=font(CARDOI,36),fill=INK,anchor='mt')
tracked(d,(540,H-80),'SHIPS WITHIN 2 BUSINESS DAYS, TRACKED  ·  4.8/5 ON REVIEWS.IO',font(INTER,17),(120,112,98,255),track=2)
c.convert('RGB').save(S+'/out/P5_CorePolo_TrueRoyal_Editorial.jpg',quality=93)
