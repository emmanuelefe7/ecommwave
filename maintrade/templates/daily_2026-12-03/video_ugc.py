# P4: phone-style UGC reel from an AI-generated photo (Santa excavator long-sleeve, Charcoal), 1080x1350, 15s
import sys, subprocess, numpy as np, math
sys.path.insert(0,'.')
from PIL import Image, ImageDraw, ImageFont
import music as M
S=sys.argv[1]; W,H=1080,1350; FPS=30; DUR=15.0
INTERB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; INTER='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
src=Image.open(S+'/ai/man.png').convert('RGB')   # 2048x1152
CX,CY=1160,576
def fnt(p,s,_c={}):
    if (p,s) not in _c: _c[(p,s)]=ImageFont.truetype(p,s)
    return _c[(p,s)]
CAPS=[(0.0,2.7,['when the crew says','"ugly sweater day"...']),(2.7,5.2,['...and you show up','in this instead']),
      (5.2,7.8,['Santa. In shades.','On an excavator.']),(7.8,10.6,['Santa Excavator long-sleeve','Charcoal · $37.95 CAD']),
      (10.6,12.9,['ships within 2 business days','tracked, across Canada']),(12.9,15.0,['link in bio','maintradeapparel.ca'])]
def frame(t):
    z=1.17+0.03*(t/DUR)                       # output px per source px (<=1.2)
    cw,ch=W/z,H/z
    dx=6*math.sin(t*1.7)+3*math.sin(t*4.3); dy=5*math.sin(t*1.3+1)+2*math.sin(t*5.1)  # handheld drift (source px)
    x0=CX-cw/2+dx; y0=max(0,min(1152-ch,CY-ch/2+dy))
    im=src.transform((W,H),Image.EXTENT,(x0,y0,x0+cw,y0+ch),Image.BICUBIC).convert('RGBA')
    d=ImageDraw.Draw(im)
    for a,b,lines in CAPS:
        if a<=t<b:
            pop=min(1,(t-a)/0.12); f=fnt(INTERB,46)
            y=1178
            for k,ln in enumerate(lines):
                w=d.textlength(ln,font=f); x=540-w/2; yy=y+k*78
                d.rounded_rectangle([x-22,yy-8,x+w+22,yy+62],radius=14,fill=(255,255,255,int(245*pop)))
                d.text((x,yy),ln,font=f,fill=(10,10,10,int(255*pop)))
    return im
# audio: outdoor wind + quiet lo-fi keys
SR=M.SR; N=int(DUR*SR); rng=np.random.default_rng(7)
wind=np.convolve(rng.normal(0,1,N),np.ones(400)/400,'same'); wind*= (0.6+0.4*np.sin(np.arange(N)/SR*0.7))*0.5
L=wind.copy(); R=np.roll(wind,300)
B=60/80; chords=[[57,60,64,67],[53,57,60,64],[50,53,57,60],[52,56,59,62]]
for bar in range(5):
    t0=bar*4*B; ch=chords[bar%4]
    for j,m in enumerate(ch):
        x=M.note(M.mtof(m),4*B,'ep',a=0.02,d=1.5,s=0.15)*0.10; M.add(L,x,t0+j*0.02); M.add(R,x,t0+j*0.025)
    for b in range(4):
        tb=t0+b*B
        if tb<DUR-1: M.add(L,M.kick(0.3)*0.18,tb if b%2==0 else tb); M.add(R,M.kick(0.3)*0.18,tb)
        if b%2: M.add(L,M.snare()*0.06,tb); M.add(R,M.snare()*0.06,tb)
fade=np.ones(N); fl=int(1.0*SR); fade[-fl:]=np.linspace(1,0,fl); L*=fade; R*=fade
M.write(S+'/out/ugc.wav',L,R)
out=S+'/out/P4_SantaExcavatorLS_Charcoal_UGC.mp4'
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',S+'/out/ugc.wav',
 '-filter_complex','[1:a]loudnorm=I=-14:TP=-1[a]','-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-t','15','-movflags','+faststart',out],stdin=subprocess.PIPE)
for fi in range(int(DUR*FPS)): p.stdin.write(frame(fi/FPS).convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok',out)
