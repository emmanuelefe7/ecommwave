# Builds the "matching" product tiles: real photo cut-outs (rembg) on ONE backdrop, same size, same shadow.
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
W,H=600,750
def backdrop():
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(-1,1,W)[None,:]
    top=np.array([241,238,233]);bot=np.array([226,221,214])
    g=top+(bot-top)*(y[...,None]**1.2)
    v=1-0.05*(x[...,None]**2)
    return Image.fromarray(np.clip(g*v,0,255).astype('uint8'))
def tile(png,out,crop=None,wfrac=.64,base=.80,thr=None):
    m=Image.open(png).convert('RGBA')
    if thr:
        r,g,b,a=m.split(); a=a.point(lambda v:0 if v<thr else v).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1)); m.putalpha(a)
    if crop: m=m.crop(crop)
    m=m.crop(m.getbbox())
    s=min(W*wfrac/m.width, H*.55/m.height); m=m.resize((int(m.width*s),int(m.height*s)),Image.LANCZOS)
    bg=backdrop().convert('RGBA'); x=(W-m.width)//2; y=int(H*base)-m.height
    sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh)
    d.ellipse((x+m.width*.06,y+m.height-16,x+m.width*.94,y+m.height+22),fill=120)
    sh=sh.filter(ImageFilter.GaussianBlur(14))
    dark=Image.new('RGBA',(W,H),(60,50,40,0)); dark.putalpha(sh); bg=Image.alpha_composite(bg,dark)
    P=60; a=Image.new('L',(m.width+2*P,m.height+2*P),0); a.paste(m.split()[3].point(lambda v:int(v*.28)),(P,P))
    a=a.filter(ImageFilter.GaussianBlur(16)); ds=Image.new('RGBA',a.size,(60,50,40,255)); ds.putalpha(a)
    bg.alpha_composite(ds,(x-P+12,y-P+14))
    bg.alpha_composite(m,(x,y)); bg.convert('RGB').save(out,quality=92); print(out)
c='work_nln5/cut/'
tile(c+'mug_white_green_window.png','work_nln5/m_classic.jpg')
pe=Image.open(c+'mug_white_peach_fabric.png'); tile(c+'mug_white_peach_fabric.png','work_nln5/m_everyday.jpg',crop=(0,0,pe.width,int(pe.height*.765)))
tile(c+'mugs_pair_grey_studio.png','work_nln5/m_pair.jpg',wfrac=.84)
tile(c+'mugs_stacked_grey_scene.png','work_nln5/m_stack.jpg',wfrac=.6,thr=235)
