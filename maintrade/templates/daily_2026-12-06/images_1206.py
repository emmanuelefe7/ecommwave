import sys; sys.path.insert(0,'.')
from common import *
S=sys.argv[1]
import os; os.makedirs(S+'/out',exist_ok=True)
CARDO='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Bold.ttf'
CARDOI='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Italic.ttf'
CARDOR='/usr/share/fonts/truetype/google-fonts/ofl/cardo/Cardo-Regular.ttf'
INTERM='/usr/share/fonts/opentype/inter/Inter-Medium.otf'
INTERX='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
ARCH=glob.glob('/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/*.ttf')[0]
def put(c,g,x,y,sh=(28,90,(0,20))):
    c.alpha_composite(shadow(g,*sh),(x-60,y-60+sh[2][1])); c.alpha_composite(g,(x,y))
def fit(d,text,fontpath,maxw,start):
    s=start
    while d.textlength(text,font=font(fontpath,s))>maxw: s-=2
    return font(fontpath,s)

# ---------- P1: bold streetwear poster — Zone Performance Tee, Safety Yellow ----------
K=(17,17,17,255); SY=(226,232,20,255); WH=(255,255,255,255); GR=(150,150,140,255)
c=Image.new('RGBA',(W,H),K); d=ImageDraw.Draw(c)
# giant outlined type behind the garment
f=font(ANTON,330); tw=d.textlength('HO HO',font=f); f=font(ANTON,int(330*1000/tw))
d.text((540,40),'HO HO',font=f,fill=(0,0,0,0),stroke_width=4,stroke_fill=SY,anchor='mt')
f2=font(ANTON,330); tw=d.textlength('HAUL',font=f2); f2=font(ANTON,int(330*1000/tw))
d.text((540,420),'HAUL',font=f2,fill=SY,anchor='mt')
g=garment(S+'/cut/zone_yellow.png',1.18); print('P1 garment',g.size)
gx=(W-g.width)//2; gy=250
put(c,g,gx,gy,(30,160,(0,24)))
d=ImageDraw.Draw(c)
d.rectangle([0,1000,W,H],fill=K)
d.line([(60,1000),(1020,1000)],fill=SY,width=4)
d.text((60,1026),'The Christmas tee you can',font=font(INTERX,42),fill=WH)
d.text((60,1078),'spot from the cab.',font=font(INTERX,42),fill=SY)
d.text((60,1144),'ZONE PERFORMANCE TEE · SAFETY YELLOW · MOISTURE-WICKING',font=font(INTERB,20),fill=GR)
d.text((60,1186),'$39.95',font=font(ANTON,88),fill=WH)
d.text((60+d.textlength('$39.95',font=font(ANTON,88))+14,1232),'CAD',font=font(INTERB,26),fill=GR)
d.rounded_rectangle([640,1192,1020,1270],radius=39,fill=SY); d.text((830,1231),'Order yours →',font=font(INTERX,30),fill=K,anchor='mm')
d.text((1020,1306),'Ships within 2 business days · maintradeapparel.ca',font=font(INTER,20),fill=GR,anchor='rm')
c.convert('RGB').save(S+'/out/P1_ZoneTee_SafetyYellow_Poster.jpg',quality=93)

# ---------- P3: clean luxury editorial — I Dig Canada crewneck (bulldozer), Sapphire ----------
IV=(243,239,231,255); INK=(22,21,19,255); BR=(110,85,38,255); MUT=(98,92,84,255); LINE=(205,196,180,255)
c=Image.new('RGBA',(W,H),IV); d=ImageDraw.Draw(c)
tracked(d,(64,62),'THE I DIG CANADA CREWNECK',font(INTERB,20),BR,track=6,anchor='left')
place_logo(c,W-118,40,112)
d=ImageDraw.Draw(c)
d.text((64,120),'Pride,',font=font(CARDO,118),fill=INK)
d.text((64,240),'in Sapphire.',font=font(CARDOI,118),fill=BR)
g=garment(S+'/cut/crew_sapphire.png',1.15); print('P3 garment',g.size)
gx=W-g.width-30; gy=400
put(c,g,gx,gy,(30,85,(0,22)))
d=ImageDraw.Draw(c)
y=440
for a,b in (('Print','Bulldozer, red maple leaf,'),('','"Strong Proud Free"'),('Fabric','8 oz. heavy blend,'),('','50/50 cotton-poly'),('Fit','Classic, 1x1 rib cuffs')):
    if a: d.text((64,y),a.upper(),font=font(INTERB,18),fill=BR); y+=30
    d.text((64,y),b,font=font(CARDOR,30),fill=INK); y+=44
    if a=='' or a=='Fit': y+=18
d.line([(64,1110),(1016,1110)],fill=LINE,width=2)
d.text((64,1132),'HEAVY BLEND CREWNECK · SAPPHIRE',font=font(INTERB,20),fill=MUT)
d.text((64,1166),'From $42.95',font=font(CARDO,76),fill=INK)
d.text((64+d.textlength('From $42.95',font=font(CARDO,76))+12,1204),'CAD',font=font(INTERB,22),fill=MUT)
d.rectangle([700,1176,1016,1246],fill=INK); tracked(d,(858,1199),'GET YOURS',font(INTERB,24),IV,track=6)
d.text((64,1284),'Ships within 2 business days with tracking · Canada & continental USA',font=font(INTER,21),fill=MUT)
c.convert('RGB').save(S+'/out/P3_IDigCanadaCrew_Sapphire_Editorial.jpg',quality=93)

# ---------- P5: dark premium — Santa Excavator long-sleeve, Navy ----------
GOLD=(201,163,92,255); GOLDL=(234,208,152,255); CRM=(244,238,226,255); SOFT=(168,164,156,255)
yy,xx=np.mgrid[0:H,0:W]; r=np.clip(np.sqrt(((xx-540)/620)**2+((yy-460)/560)**2),0,1)**1.4
arr=(np.array([58,56,52])*(1-r[...,None])+np.array([9,9,10])*r[...,None]).astype(np.uint8)
c=Image.fromarray(np.dstack([arr,np.full((H,W),255,np.uint8)]),'RGBA'); d=ImageDraw.Draw(c)
tracked(d,(540,58),'THE HOLIDAY SHIFT',font(INTERB,20),GOLD,track=8)
g=garment(S+'/cut/ls_Navy.png',1.18); print('P5 garment',g.size)
gx=(W-g.width)//2; gy=150
put(c,g,gx,gy,(34,200,(0,30)))
d=ImageDraw.Draw(c)
d.line([(390,800),(690,800)],fill=GOLD,width=2)
d.text((540,826),'Santa clocked in',font=font(CARDO,78),fill=CRM,anchor='mt')
d.text((540,916),'on the excavator.',font=font(CARDOI,78),fill=GOLDL,anchor='mt')
tracked(d,(540,1040),'ULTRA COTTON LONG SLEEVE · NAVY',font(INTERB,20),SOFT,track=5)
d.text((540,1080),'$37.95 CAD',font=font(CARDO,64),fill=CRM,anchor='mt')
d.rounded_rectangle([370,1172,710,1238],radius=33,outline=GOLD,width=3); d.text((540,1205),'Shop now',font=font(INTERB,28),fill=GOLDL,anchor='mm')
d.text((540,1290),'Ships within 2 business days · maintradeapparel.ca',font=font(INTER,19),fill=SOFT,anchor='mm')
c.convert('RGB').save(S+'/out/P5_SantaExcavatorLS_Navy_DarkPremium.jpg',quality=93)

# ---------- P7: colourway grid — Devon & Jones Women's CrownLux polo, 9 colours ----------
BG=(236,233,228,255); CELL=(255,255,255,255); INK=(24,24,26,255); MUT=(110,106,100,255); ACC=(122,30,48,255)
c=Image.new('RGBA',(W,H),BG); d=ImageDraw.Draw(c)
tracked(d,(60,54),"GIFT IDEA FOR HER",font(INTERB,20),ACC,track=6,anchor='left')
place_logo(c,W-110,34,100)
d=ImageDraw.Draw(c)
d.text((60,92),'Her work polo,',font=font(ARCH,64),fill=INK)
d.text((60,166),'nine ways.',font=font(ARCH,64),fill=ACC)
cols=['Black','Burgundy','Forest','French Blue','Graphite','Navy','Red','True Royal','White']
x0,y0,cw,ch,gap=60,268,312,262,22
for i,cn in enumerate(cols):
    cx=x0+(i%3)*(cw+gap); cy=y0+(i//3)*(ch+gap)
    d.rounded_rectangle([cx,cy,cx+cw,cy+ch],radius=18,fill=CELL)
    g=garment(S+'/cut/polo_'+cn.replace(' ','')+'.png',1.0); s=min(196/g.height,250/g.width); g=g.resize((round(g.width*s),round(g.height*s)),Image.LANCZOS)
    c.alpha_composite(g,(cx+(cw-g.width)//2,cy+14)); d=ImageDraw.Draw(c)
    d.text((cx+16,cy+ch-38),f'{i+1:02d}',font=font(INTERX,20),fill=ACC); d.text((cx+52,cy+ch-38),cn,font=font(INTERB,20),fill=INK)
d.text((60,1146),"CrownLux Performance Plaited Polo · moisture-wicking · small MainTrade chest print",font=font(INTERM,20),fill=MUT)
d.text((60,1184),'$44.89',font=font(ARCH,74),fill=INK)
d.text((60+d.textlength('$44.89',font=font(ARCH,74))+12,1222),'CAD',font=font(INTERB,22),fill=MUT)
d.rounded_rectangle([660,1188,1020,1262],radius=37,fill=ACC); d.text((840,1225),'Pick her colour →',font=font(INTERB,28),fill=(255,255,255,255),anchor='mm')
d.text((60,1300),'Ships within 2 business days with tracking · maintradeapparel.ca',font=font(INTER,20),fill=MUT)
c.convert('RGB').save(S+'/out/P7_WomensCrownLuxPolo_9Colours_Grid.jpg',quality=93)
print('images ok')
