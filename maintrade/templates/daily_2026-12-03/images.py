import sys; sys.path.insert(0,'.')
from common import *
S=sys.argv[1]
INK=(22,21,19,255); IVORY=(243,239,231,255); BRONZE=(110,85,38,255)
# ---------- P1: magazine split, Champion Silver Grey front/back ----------
c=Image.new('RGBA',(W,H),(236,236,233,255)); d=ImageDraw.Draw(c)
d.rectangle([540,0,W,H],fill=(196,32,44,255))  # right half red
tracked(d,(540,46),'MAINTRADE APPAREL  ·  HOLIDAY ISSUE',font(INTERB,22),INK,track=5)
d.text((270,110),'FRONT',font=font(ANTON,64),fill=INK,anchor='mt'); d.text((810,110),'BACK',font=font(ANTON,64),fill=(255,255,255,255),anchor='mt')
for side,f,cx in [(0,'champ_front',270),(1,'champ_back',810)]:
    g=garment(S+'/cut/'+f+'.png',1.0); g=g.resize((round(g.width*1.05),round(g.height*1.05)),Image.LANCZOS)
    gx=cx-g.width//2; gy=205
    c.alpha_composite(shadow(g,26,90),(gx-60,gy-60+18)); c.alpha_composite(g,(gx,gy))
print('P1 garment',g.size)
d=ImageDraw.Draw(c)
d.rectangle([0,880,W,H],fill=INK)
d.text((60,925),'Merry on the front.',font=font(CRB[0],70),fill=IVORY)
d.text((60,1005),'Cheer on the back.',font=font(CRB[0],70),fill=(232,190,120,255))
d.text((60,1110),'CHAMPION POWERBLEND HOODIE · SILVER GREY',font=font(INTERB,24),fill=IVORY)
d.text((60,1150),'From $79.95 CAD  ·  Ships within 2 business days',font=font(INTER,24),fill=(200,194,182,255))
d.rounded_rectangle([60,1218,420,1290],radius=36,fill=(196,32,44,255)); d.text((240,1254),'Shop now →',font=font(INTERB,28),fill=(255,255,255,255),anchor='mm')
d.text((W-60,1254),'maintradeapparel.ca',font=font(INTER,24),fill=(200,194,182,255),anchor='rm')
c.convert('RGB').save(S+'/out/P1_Champion_SilverGrey_Split.jpg',quality=93)

# ---------- P3: luxury editorial, Lake Ontario crewneck Sapphire ----------
c=Image.new('RGBA',(W,H),IVORY); d=ImageDraw.Draw(c)
d.rectangle([36,36,W-36,H-36],outline=(205,195,175,255),width=2)
place_logo(c,540,62,150)
tracked(d,(540,212),'THE GREAT LAKES EDIT',font(INTER,22),BRONZE,track=9)
g=garment(S+'/cut/lo_crew_sapphire.png',1.18); gx=(W-g.width)//2; gy=280
c.alpha_composite(shadow(g,34,80,(0,26)),(gx-60,gy-60+26)); c.alpha_composite(g,(gx,gy)); gb=gy+g.height
print('P3 garment',g.size,gb)
d=ImageDraw.Draw(c)
d.text((540,gb+40),'Lake Ontario, worn well.',font=font(CRB[0],76),fill=INK,anchor='mt')
d.line([(440,gb+150),(640,gb+150)],fill=BRONZE,width=2)
tracked(d,(540,gb+172),'LAKE ONTARIO CREWNECK  ·  SAPPHIRE',font(INTERB,22),INK,track=4)
tracked(d,(540,gb+212),'FROM $42.95 CAD',font(INTERB,26),BRONZE,track=5)
tracked(d,(540,H-92),'4.8/5 ON REVIEWS.IO  ·  SHIPS IN 2 BUSINESS DAYS  ·  MAINTRADEAPPAREL.CA',font(INTER,17),(120,112,98,255),track=2)
c.convert('RGB').save(S+'/out/P3_LakeOntarioCrew_Sapphire_Editorial.jpg',quality=93)

# ---------- P7: gift-guide card, under $35 ----------
NAVY=(20,34,58,255); CREAM=(246,240,228,255); RED=(200,40,46,255)
c=Image.new('RGBA',(W,H),NAVY); d=ImageDraw.Draw(c)
place_logo(c,540,30,120,white=True)
d.text((540,168),'UNDER $35.',font=font(ANTON,120),fill=CREAM,anchor='mt')
d.text((540,306),'Over-delivers.',font=font(CRI[0],64),fill=(232,190,120,255),anchor='mt')
items=[('beanie_black','Sportsman 8" Beanie','Black','$28.95'),('lo_tee_gold','Lake Ontario Tee','Gold','$28.95'),
       ('dadhat_khaki','Classic Dad Hat','Khaki','$29.95'),('trucker_whiteblack','Foam Trucker Cap','White/Black','$33.95')]
for i,(f,n,col,p) in enumerate(items):
    x0=60+(i%2)*490; y0=410+(i//2)*440
    d.rounded_rectangle([x0,y0,x0+470,y0+430],radius=24,fill=CREAM)
    g=garment(S+'/cut/'+f+'.png',1.0); s=min(1.0, 300/g.height, 400/g.width); g=g.resize((round(g.width*s),round(g.height*s)),Image.LANCZOS) if s<1 else g
    c.alpha_composite(g,(x0+235-g.width//2,y0+20+(300-g.height)//2))
    d=ImageDraw.Draw(c)
    d.text((x0+28,y0+335),n,font=font(INTERB,26),fill=NAVY); d.text((x0+28,y0+375),col,font=font(INTER,22),fill=(110,104,96,255))
    d.text((x0+442,y0+372),p,font=font(ANTON,40),fill=RED,anchor='rm')
d.text((540,1306),'All prices CAD  ·  Ships within 2 business days, tracked  ·  maintradeapparel.ca',font=font(INTER,20),fill=(200,200,210,255),anchor='mm')
c.convert('RGB').save(S+'/out/P7_GiftGuide_Under35.jpg',quality=93)
