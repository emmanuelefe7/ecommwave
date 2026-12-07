import sys; sys.path.insert(0,'.')
from common import *
S=sys.argv[1]
import os; os.makedirs(S+'/out',exist_ok=True)
FO='/usr/share/fonts/truetype/google-fonts/ofl/'
CARDO=FO+'cardo/Cardo-Bold.ttf'; CARDOI=FO+'cardo/Cardo-Italic.ttf'; CARDOR=FO+'cardo/Cardo-Regular.ttf'
INTERM='/usr/share/fonts/opentype/inter/Inter-Medium.otf'; INTERX='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
ARCH=glob.glob(FO+'archivoblack/*.ttf')[0]
def put(c,g,x,y,sh=(28,90,(0,20))):
    c.alpha_composite(shadow(g,*sh),(x-60,y-60+sh[2][1])); c.alpha_composite(g,(x,y))

# ---------- P1 13:00: magazine split, front/back — BELLA+CANVAS 3/4 Sleeve Baseball Tee ----------
PAP=(247,244,238,255); INK=(20,20,22,255); RED=(190,28,36,255); MUT=(105,100,94,255); LINE=(214,206,194,255)
c=Image.new('RGBA',(W,H),PAP); d=ImageDraw.Draw(c)
d.rectangle([0,0,W,96],fill=INK)
tracked(d,(60,34),'MAINTRADE · THE HOLIDAY ISSUE',font(INTERB,22),(255,255,255,255),track=5,anchor='left')
tracked(d,(1020-tracked(ImageDraw.Draw(Image.new('L',(1,1))),(0,0),'FRONT / BACK',font(INTERB,22),0,track=5,anchor='left'),34),'FRONT / BACK',font(INTERB,22),(232,190,120,255),track=5,anchor='left')
d.text((60,124),'Santa up front.',font=font(CARDO,84),fill=INK)
d.text((60,214),'The crew on the back.',font=font(CARDOI,84),fill=RED)
# two panels
for i,(k,lab) in enumerate((('bella_front','FRONT'),('bella_back','BACK'))):
    px=60+i*490; py=340; pw,ph=470,640
    d.rectangle([px,py,px+pw,py+ph],fill=(236,231,222,255))
    g=garment(S+'/cut/'+k+'.png',1.0); s=min((pw-40)/g.width,(ph-70)/g.height,1.15); g=g.resize((round(g.width*s),round(g.height*s)),Image.LANCZOS)
    print('P1',k,g.size,round(s,3))
    put(c,g,px+(pw-g.width)//2,py+20,(24,70,(0,14)))
    d=ImageDraw.Draw(c)
    tracked(d,(px+pw/2,py+ph-44),lab,font(INTERB,22),INK,track=8)
d.line([(60,1010),(1020,1010)],fill=LINE,width=2)
d.text((60,1030),'BELLA+CANVAS 3/4-sleeve baseball tee: Santa on an excavator up front,',font=font(INTERM,23),fill=MUT)
d.text((60,1062),'"Santa\'s Heavy Duty Delivery Crew" across the back.',font=font(INTERM,23),fill=MUT)
d.text((60,1120),'$50.34',font=font(CARDO,92),fill=INK)
d.text((60+d.textlength('$50.34',font=font(CARDO,92))+12,1166),'CAD',font=font(INTERB,24),fill=MUT)
d.rectangle([660,1132,1020,1214],fill=RED); tracked(d,(840,1160),'ORDER YOURS',font(INTERB,26),(255,255,255,255),track=5)
d.text((60,1262),'Ships within 2 business days with tracking · maintradeapparel.ca',font=font(INTER,22),fill=MUT)
c.convert('RGB').save(S+'/out/P1_BaseballTee_SantaCrew_FrontBack_Split.jpg',quality=93)

# ---------- P3 19:00: clean luxury editorial — I Dig Canada crewneck (excavator), Cardinal Red ----------
IV=(243,239,231,255); INK=(22,21,19,255); BR=(110,85,38,255); MUT=(98,92,84,255); LINE=(205,196,180,255)
c=Image.new('RGBA',(W,H),IV); d=ImageDraw.Draw(c)
place_logo(c,540,48,120); d=ImageDraw.Draw(c)
tracked(d,(540,150),'THE OPERATOR\'S RED',font(INTERB,20),BR,track=8)
d.text((540,186),'Warm enough for',font=font(CARDO,80),fill=INK,anchor='mt')
d.text((540,272),'the 6 a.m. walk-around.',font=font(CARDOI,80),fill=BR,anchor='mt')
g=garment(S+'/cut/crew_cardinal.png',1.12); print('P3',g.size)
gx=(W-g.width)//2; gy=392
put(c,g,gx,gy,(30,85,(0,22)))
d=ImageDraw.Draw(c)
d.line([(64,1108),(1016,1108)],fill=LINE,width=2)
cols=[('PRINT','Excavator · maple leaf'),('FABRIC','8 oz. heavy blend'),('COLOUR','Cardinal Red')]
for i,(a,b) in enumerate(cols):
    x=64+i*330
    d.text((x,1126),a,font=font(INTERB,17),fill=BR); d.text((x,1152),b,font=font(CARDOR,27),fill=INK)
d.text((64,1206),'From $42.95',font=font(CARDO,64),fill=INK)
d.text((64+d.textlength('From $42.95',font=font(CARDO,64))+10,1238),'CAD',font=font(INTERB,20),fill=MUT)
d.rectangle([716,1212,1016,1272],fill=INK); tracked(d,(866,1231),'SHOP NOW',font(INTERB,22),IV,track=6)
d.text((64,1296),'I Dig Canada crewneck · ships in 2 business days, tracked · maintradeapparel.ca',font=font(INTER,19),fill=MUT)
c.convert('RGB').save(S+'/out/P3_IDigCanadaCrew_CardinalRed_Editorial.jpg',quality=93)

# ---------- P5 23:00: bold streetwear poster — Next Level CVC tee (MainTrade Santa trucks), Royal ----------
RB=(22,58,190,255); WH=(255,255,255,255); IC=(208,226,255,255); RD=(226,36,44,255)
c=Image.new('RGBA',(W,H),WH); d=ImageDraw.Draw(c)
d.rectangle([0,0,W,980],fill=RB)
f=font(ANTON,300); s=300*1000/d.textlength('HEAVY',font=f); f=font(ANTON,int(s))
d.text((540,30),'HEAVY',font=f,fill=RB,stroke_width=5,stroke_fill=WH,anchor='mt')
f2=font(ANTON,300); s2=300*1000/d.textlength('MERRY',font=f2); f2=font(ANTON,int(s2))
d.text((540,560),'MERRY',font=f2,fill=WH,anchor='mt')
g=garment(S+'/cut/cvc_royal.png',1.12); print('P5',g.size)
put(c,g,(W-g.width)//2,190,(30,150,(0,24)))
d=ImageDraw.Draw(c)
d.text((60,1012),'Big tires. Santa hat.',font=font(ANTON,64),fill=(18,18,20,255))
d.text((60,1090),'Zero chill.',font=font(ANTON,64),fill=RD)
d.text((60,1178),'NEXT LEVEL CVC TEE · ROYAL',font=font(INTERB,22),fill=(110,110,116,255))
d.text((60,1212),'$36.95 CAD',font=font(ANTON,70),fill=(18,18,20,255))
d.rounded_rectangle([640,1186,1020,1266],radius=40,fill=RB); d.text((830,1226),'Get yours →',font=font(INTERX,32),fill=WH,anchor='mm')
d.text((1020,1306),'Ships within 2 business days · maintradeapparel.ca',font=font(INTER,20),fill=(110,110,116,255),anchor='rm')
c.convert('RGB').save(S+'/out/P5_CVCTee_SantaTractor_Royal_Poster.jpg',quality=93)

# ---------- P6 01:00: dark premium — Lake Ontario women's V-neck, Raspberry ----------
GOLD=(214,176,104,255); CRM=(246,238,232,255); SOFT=(170,160,160,255); RAS=(236,92,150,255)
yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.sqrt(((xx-540)/600)**2+((yy-470)/560)**2),0,1)**1.3
arr=(np.array([70,36,52])*(1-r[...,None])+np.array([10,8,10])*r[...,None]).astype(np.uint8)
c=Image.fromarray(np.dstack([arr,np.full((H,W),255,np.uint8)]),'RGBA'); d=ImageDraw.Draw(c)
tracked(d,(540,56),'FOR THE ONTARIO GIRL',font(INTERB,20),GOLD,track=8)
g=garment(S+'/cut/wv_rasp.png',1.15); print('P6',g.size)
put(c,g,(W-g.width)//2,130,(34,200,(0,30)))
d=ImageDraw.Draw(c)
d.line([(400,828),(680,828)],fill=GOLD,width=2)
d.text((540,850),'Raspberry,',font=font(CARDO,84),fill=CRM,anchor='mt')
d.text((540,944),'with a beaver on it.',font=font(CARDOI,76),fill=RAS,anchor='mt')
tracked(d,(540,1062),"LAKE ONTARIO WOMEN'S V-NECK · RASPBERRY",font(INTERB,19),SOFT,track=4)
d.text((540,1098),'$32.95 CAD',font=font(CARDO,62),fill=CRM,anchor='mt')
d.rounded_rectangle([380,1184,700,1248],radius=32,outline=GOLD,width=3); d.text((540,1216),'Order hers',font=font(INTERB,28),fill=GOLD,anchor='mm')
d.text((540,1296),'Ships within 2 business days · maintradeapparel.ca',font=font(INTER,19),fill=SOFT,anchor='mm')
c.convert('RGB').save(S+'/out/P6_LakeOntarioWomensVneck_Raspberry_DarkPremium.jpg',quality=93)
print('images ok')
