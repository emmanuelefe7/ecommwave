import sys; sys.path.insert(0,'.')
from common import *
S=sys.argv[1]
CARDO='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf'
CARDOI='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Italic.ttf'
CARDOR='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf'
INTERM='/usr/share/fonts/opentype/inter/Inter-Medium.otf'
INTERX='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'

def put(c,g,x,y,sh=(28,90,(0,20))):
    c.alpha_composite(shadow(g,*sh),(x-60,y-60+sh[2][1])); c.alpha_composite(g,(x,y))

# ---------- P1: magazine split front/back — Softstyle Pocket Sweatpants, Charcoal ----------
IV=(243,239,231,255); INK=(22,21,19,255); BR=(110,85,38,255); L=(228,224,216,255); D=(52,52,55,255); MUT=(98,92,84,255)
c=Image.new('RGBA',(W,H),IV); d=ImageDraw.Draw(c)
tracked(d,(60,48),'THE OFF-THE-CLOCK ISSUE',font(INTERB,20),BR,track=6,anchor='left')
place_logo(c,W-120,30,120)
d=ImageDraw.Draw(c)
d.text((60,86),"3 reasons he'll live",font=font(CARDO,72),fill=INK)
d.text((60,164),'in these all winter.',font=font(CARDOI,72),fill=BR)
d.rectangle([40,270,536,1010],fill=L); d.rectangle([544,270,1040,1010],fill=D)
for k,x0 in (('sweat_6',40),('sweat_7',544)):
    g=garment(S+f'/cut/{k}.png',1.08); gx=x0+(496-g.width)//2; gy=270+(740-g.height)//2+8
    put(c,g,gx,gy,(22,120 if x0==40 else 170,(0,16)))
d=ImageDraw.Draw(c)
tracked(d,(64,292),'FRONT',font(INTERB,20),INK,track=6,anchor='left')
tracked(d,(568,292),'BACK',font(INTERB,20),(235,232,226,255),track=6,anchor='left')
for i,(a,b) in enumerate((('01','Brushed fleece inside'),('02','Slanted side pockets'),('03','Tapered elastic cuffs'))):
    x=60+i*335; d.text((x,1036),a,font=font(ANTON,40),fill=BR); d.text((x+56,1046),b,font=font(INTERB,23),fill=INK)
d.line([(60,1110),(1020,1110)],fill=(200,192,178,255),width=2)
d.text((60,1132),'SOFTSTYLE POCKET SWEATPANTS · CHARCOAL',font=font(INTERB,21),fill=MUT)
d.text((60,1168),'$64.75',font=font(CARDO,84),fill=INK)
d.text((60+d.textlength('$64.75',font=font(CARDO,84))+12,1210),'CAD',font=font(INTERB,24),fill=MUT)
d.rounded_rectangle([640,1178,1020,1252],radius=37,fill=INK); d.text((830,1215),'Shop now →',font=font(INTERB,30),fill=IV,anchor='mm')
d.text((60,1290),'Ships within 2 business days, tracked · maintradeapparel.ca',font=font(INTER,22),fill=MUT)
c.convert('RGB').save(S+'/out/P1_PocketSweatpants_Charcoal_Split.jpg',quality=93)

# ---------- P3: bold streetwear poster — Women's CVC tee, Red (We The North) ----------
G=(246,244,240,255); DR=(140,14,22,255); RD=(206,32,41,255); K=(18,18,18,255)
c=Image.new('RGBA',(W,H),G); d=ImageDraw.Draw(c)
f=font(ANTON,400); tw=d.textlength('NORTH',font=f)
f=font(ANTON,int(400*1000/tw)); d.text((540,10),'NORTH',font=f,fill=DR,anchor='mt')
g=garment(S+'/cut/wcvc_6.png',1.2); gx=(W-g.width)//2; gy=290
put(c,g,gx,gy,(30,120,(0,24))); gb=gy+g.height; print('P3 garment',g.size,gb)
d=ImageDraw.Draw(c)
d.rectangle([0,1000,W,H],fill=K)
d.text((60,1030),"Who's the toughest Canadian",font=font(INTERX,40),fill=(255,255,255,255))
d.text((60,1080),'woman on your list?',font=font(INTERX,40),fill=(255,255,255,255))
d.text((60,1142),"WOMEN'S CVC TEE · RED · WE THE NORTH · STRONG. PROUD. FREE.",font=font(INTERB,20),fill=(235,150,150,255))
d.text((60,1186),'$34.95',font=font(ANTON,88),fill=(255,255,255,255))
d.text((60+d.textlength('$34.95',font=font(ANTON,88))+14,1232),'CAD',font=font(INTERB,26),fill=(235,150,150,255))
d.rounded_rectangle([600,1192,1020,1270],radius=39,fill=RD); d.text((810,1231),'Tap the link in bio',font=font(INTERB,30),fill=(255,255,255,255),anchor='mm')
d.text((1020,1304),'Ships within 2 business days · maintradeapparel.ca',font=font(INTER,20),fill=(190,186,180,255),anchor='rm')
c.convert('RGB').save(S+'/out/P3_WomensWeTheNorthTee_Red_Poster.jpg',quality=93)

# ---------- P5: dark premium — Next Level Unisex CVC tee, Bondi Blue (Christmas tractor) ----------
GOLD=(201,163,92,255); GOLDL=(234,208,152,255); CRM=(244,238,226,255); SOFT=(168,164,156,255)
yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.sqrt(((xx-600)/640)**2+((yy-700)/540)**2),0,1)**1.5
arr=(np.array([46,52,56])*(1-r[...,None])+np.array([8,9,10])*r[...,None]).astype(np.uint8)
c=Image.fromarray(np.dstack([arr,np.full((H,W),255,np.uint8)]),'RGBA'); d=ImageDraw.Draw(c)
d.text((64,64),'Holiday',font=font(CARDO,96),fill=CRM)
d.text((64,164),'horsepower.',font=font(CARDOI,96),fill=GOLDL)
d.line([(66,300),(250,300)],fill=GOLD,width=2)
tracked(d,(66,322),'THE MAINTRADE CHRISTMAS TRACTOR TEE',font(INTER,19),GOLD,track=6,anchor='left')
g=garment(S+'/cut/cvc_1.png',1.2); gx=W-g.width-70; gy=380
put(c,g,gx,gy,(40,170,(0,30))); print('P5 garment',g.size,gy+g.height)
d=ImageDraw.Draw(c)
d.text((64,1010),'NEXT LEVEL UNISEX CVC TEE',font=font(INTERB,22),fill=CRM)
d.text((64,1044),'Bondi Blue',font=font(CARDOI,40),fill=GOLDL)
d.text((64,1120),'$36.95 CAD',font=font(CARDO,64),fill=CRM)
d.text((64,1206),'Ships within 2 business days, tracked',font=font(INTER,22),fill=SOFT)
d.rounded_rectangle([660,1130,1016,1202],radius=36,outline=GOLD,width=2); d.text((838,1166),'Get yours today',font=font(INTERB,28),fill=GOLDL,anchor='mm')
tracked(d,(540,H-60),'MAINTRADEAPPAREL.CA',font(INTER,18),SOFT,track=8)
c.convert('RGB').save(S+'/out/P5_ChristmasTractorTee_BondiBlue_DarkPremium.jpg',quality=93)

# ---------- P7: clean luxury editorial — Leader Soft Shell Jacket, Sport Graphite ----------
c=Image.new('RGBA',(W,H),IV); d=ImageDraw.Draw(c)
place_logo(c,540,44,130)
d=ImageDraw.Draw(c)
tracked(d,(540,176),'THE GIFT EDIT · NO. 07',font(INTERB,19),BR,track=8)
d.text((540,212),'Under the tree.',font=font(CARDO,70),fill=INK,anchor='mt')
d.text((540,292),'Then on the site.',font=font(CARDOI,70),fill=BR,anchor='mt')
d.rounded_rectangle([210,400,870,1040],radius=330,fill=(233,228,218,255))
g=garment(S+'/cut/jacket_1.png',1.2); gx=(W-g.width)//2; gy=430
put(c,g,gx,gy,(30,100,(0,22))); print('P7 garment',g.size,gy+g.height)
d=ImageDraw.Draw(c)
tracked(d,(540,1064),'TEAM 365 LEADER SOFT SHELL JACKET · SPORT GRAPHITE',font(INTERB,19),INK,track=3)
d.text((540,1102),'Waterproof, windproof soft shell  ·  zippered front pockets',font=font(INTER,23),fill=MUT,anchor='mt')
d.line([(470,1150),(610,1150)],fill=BR,width=2)
d.text((540,1170),'$88.21 CAD',font=font(CARDO,58),fill=INK,anchor='mt')
tracked(d,(540,1256),'ORDER YOURS  —  MAINTRADEAPPAREL.CA',font(INTERB,19),BR,track=5)
d.text((540,1296),'Ships within 2 business days with tracking',font=font(INTER,20),fill=MUT,anchor='mt')
c.convert('RGB').save(S+'/out/P7_LeaderSoftShell_SportGraphite_Editorial.jpg',quality=93)
