import sys; sys.path.insert(0,'.')
from common import *
S=sys.argv[1]
m=Image.open(S+'/ai/woman.png').convert('RGB'); cw=round(1152*4/5); x0=1105-cw//2
m=m.crop((x0,0,x0+cw,1152)).resize((W,H),Image.LANCZOS)  # 1.17x
c=m.convert('RGBA')
grad=Image.new('L',(1,H))
for y in range(H): grad.putpixel((0,y),int(min(1,max(0,(y-(H-430))/430))*225))
dark=Image.new('RGBA',(W,H),(14,10,10,255)); dark.putalpha(grad.resize((W,H))); c.alpha_composite(dark)
d=ImageDraw.Draw(c)
d.rounded_rectangle([44,44,330,96],radius=26,fill=(255,255,255,235)); d.text((187,70),'FOR TRADESWOMEN',font=font(INTERB,22),fill=(150,24,36,255),anchor='mm')
d.text((60,H-300),'She runs the site, too.',font=font(CRB[0],72),fill=(255,250,242,255))
d.text((60,H-196),"I DIG CANADA WOMEN'S V-NECK TEE · CARDINAL",font=font(INTERB,24),fill=(255,255,255,255))
d.text((60,H-152),'From $31.95 CAD  ·  Ships within 2 business days',font=font(INTER,24),fill=(232,222,210,255))
d.text((60,H-96),'Get yours → maintradeapparel.ca',font=font(INTERB,26),fill=(255,214,140,255))
c.convert('RGB').save(S+'/out/P5_IDigCanadaVneck_Cardinal_Lifestyle.jpg',quality=93)
