import sys; sys.path.insert(0,'.')
from synth import *
import os
os.makedirs('music',exist_ok=True)
rng=np.random.default_rng(1206)
D=17.0
def sub808(f,dur):
    n=int(dur*SR); t=np.arange(n)/SR; fr=f*(1+1.5*np.exp(-t*40)); ph=2*np.pi*np.cumsum(fr)/SR
    x=np.sin(ph)+0.25*np.sin(2*ph); x=np.tanh(1.8*x); return x*np.exp(-t*1.6)
def rimshot(n=0.12):
    N=int(n*SR); t=np.arange(N)/SR; return (np.sin(2*np.pi*820*t)*0.6+rng.normal(0,1,N)*0.4)*np.exp(-t*60)

# ---- A: dark trap, 140 bpm (half-time feel) ----
L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR)); beat=60/140
roots=[37,37,40,35]  # C#, E, B
for bar in range(int(D/(beat*4))+1):
    t0=bar*beat*4; root=roots[bar%4]
    for s in (0,1.5,2.75):
        add(L,kick(),t0+s*beat,0.9); add(R,kick(),t0+s*beat,0.9)
    add(L,sub808(mtof(root-12+12),beat*2.6),t0,0.55); add(R,sub808(mtof(root),beat*2.6),t0,0.55)
    add(L,sub808(mtof(root+3),beat*1.2),t0+2.75*beat,0.45); add(R,sub808(mtof(root+3),beat*1.2),t0+2.75*beat,0.45)
    sn=snare().copy(); sn[:len(clap())]+=clap(); add(L,sn,t0+2*beat,0.6); add(R,sn,t0+2*beat+0.004,0.6)
    # hats: 8ths with 32nd rolls
    for i in range(8):
        tt=t0+i*beat/2
        if bar%2==1 and i in (6,7):
            for k in range(4): add(L,hat(),tt+k*beat/8,0.35); add(R,hat(),tt+k*beat/8,0.42)
        else: add(L,hat(),tt,0.45); add(R,hat(),tt+0.003,0.5)
    # dark bell/pluck melody
    mel=[73,76,80,78] if bar%2==0 else [73,76,75,71]
    for j,m in enumerate(mel):
        p=note(mtof(m),0.9,'ep',a=0.002,d=0.5); add(L,p,t0+j*beat,0.16); add(R,p,t0+j*beat+0.012,0.12)
    pad=sum(note(mtof(m),beat*4+0.5,'pad',a=0.6,d=3,s=0.7) for m in (root+24,root+27,root+31))*0.05
    add(L,pad,t0); add(R,pad,t0+0.015)
# riser + impact at the very start
add(L,hit(1.4),0,0.5); add(R,hit(1.4),0,0.5)
write('music/trap.wav',L,R)

# ---- B: disco house, 122 bpm ----
L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR)); beat=60/122
chords=[[57,61,64,68],[54,57,61,64],[59,62,66,69],[52,56,59,64]]
nb=int(D/beat)+1
for b in range(nb):
    t0=b*beat
    add(L,kick(0.3),t0,0.85); add(R,kick(0.3),t0,0.85)
    oh=hat(open_=True); add(L,oh,t0+beat/2,0.22); add(R,oh,t0+beat/2+0.003,0.26)
    for q in (0.25,0.75): add(L,hat(),t0+q*beat,0.2); add(R,hat(),t0+q*beat,0.25)
    if b%2==1: c=clap(); add(L,c,t0,0.5); add(R,c,t0+0.004,0.5)
    ch=chords[(b//4)%4]
    # octave bass
    bn=lowpass(note(mtof(ch[0]-24),beat*0.22,'saw',a=0.003,d=0.1,s=0.4),8); add(L,bn,t0,0.4); add(R,bn,t0,0.4)
    bn2=lowpass(note(mtof(ch[0]-12),beat*0.22,'saw',a=0.003,d=0.1,s=0.4),8); add(L,bn2,t0+beat/2,0.3); add(R,bn2,t0+beat/2,0.3)
    # stab chords on the off-beats
    if b%4 in (1,3):
        st=sum(lowpass(note(mtof(m),beat*0.35,'saw',a=0.004,d=0.15,s=0.2),4) for m in ch)*0.12
        add(L,st,t0+beat/2,1.0); add(R,st,t0+beat/2+0.008,1.0)
# sparkle-free bright arp lead
arp=[76,80,83,88,83,80]
for i in range(int(D/(beat/2))):
    if (i//16)%2==1:
        m=arp[i%6]; p=note(mtof(m),beat*0.4,'sq',a=0.002,d=0.12,s=0.1)
        add(L,lowpass(p,3),i*beat/2,0.07); add(R,lowpass(p,3),i*beat/2+0.01,0.09)
write('music/disco_house.wav',L,R)

# ---- C: lo-fi jazz, 78 bpm, Rhodes + brushes + vinyl ----
L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR)); beat=60/78
prog=[[50,53,57,60,64],[55,59,62,65,69],[48,52,55,59,62],[45,49,52,55,59]]  # Dm9 G13 Cmaj9 A7
for bar in range(int(D/(beat*4))+1):
    t0=bar*beat*4; ch=prog[bar%4]
    for j,m in enumerate(ch):
        p=note(mtof(m),beat*3.8,'ep',a=0.01,d=2.2,s=0.15)*0.13
        add(L,p,t0+0.02*j+(0.03 if bar%2 else 0),1.0); add(R,p,t0+0.02*j+0.01,0.9)
    bn=note(mtof(ch[0]-12),beat*1.8,'sin',a=0.01,d=1.2,s=0.3)
    add(L,bn,t0,0.35); add(R,bn,t0,0.35); add(L,bn*0.8,t0+beat*2.5,0.3); add(R,bn*0.8,t0+beat*2.5,0.3)
    for i in range(4):
        k=lowpass(kick(0.3),6);
        if i in (0,2): add(L,k,t0+i*beat+(0.04 if i==2 else 0),0.45); add(R,k,t0+i*beat,0.45)
        if i in (1,3):
            br=lowpass(rng.normal(0,1,int(0.25*SR)),4)*np.exp(-np.arange(int(0.25*SR))/SR*14)*0.3; add(L,br,t0+i*beat,0.6); add(R,br,t0+i*beat+0.003,0.6)
        sw=beat*0.66
        for s in (0,sw):
            h=hat()*0.6; add(L,h,t0+i*beat+s,0.25); add(R,h,t0+i*beat+s+0.002,0.3)
    mel=[74,72,69,67] if bar%2==0 else [76,74,72,71]
    for j,m in enumerate(mel):
        if (bar+j)%3!=2:
            p=note(mtof(m),beat*1.2,'piano',a=0.004,d=0.9)*0.16; add(L,p,t0+j*beat+beat*0.5,0.9); add(R,p,t0+j*beat+beat*0.5,1.0)
crack=(rng.random(len(L))<0.0006)*rng.normal(0,1,len(L))*0.35+lowpass(rng.normal(0,0.012,len(L)),30)
L+=crack; R+=np.roll(crack,500)
write('music/lofi_jazz.wav',lowpass(L,3),lowpass(R,3))
print('music ok')
