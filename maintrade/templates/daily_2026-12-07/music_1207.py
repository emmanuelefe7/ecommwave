import sys; sys.path.insert(0,'.')
from synth import *
import os
os.makedirs('music',exist_ok=True)
rng=np.random.default_rng(1207)
D=16.5
def pluck(f,dur,bright=0.6):
    # Karplus-Strong guitar pluck
    n=int(dur*SR); N=max(2,int(SR/f)); buf=rng.uniform(-1,1,N); out=np.zeros(n)
    for i in range(n):
        out[i]=buf[i%N]; buf[i%N]=0.5*(buf[i%N]+buf[(i+1)%N])*0.996
    return out*np.exp(-np.arange(n)/SR*1.2)
# ---- A: quiet acoustic folk + morning wind (UGC reel) ----
L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR)); beat=60/92
chords=[[50,57,62,66],[47,54,59,62],[43,50,55,59],[45,52,57,61]]  # D, Bm, G, A
for bar in range(int(D/(beat*4))+1):
    ch=chords[bar%4]; t0=bar*beat*4
    pat=[0,2,1,3,2,1,3,2]
    for i,k in enumerate(pat):
        tt=t0+i*beat/2; x=pluck(mtof(ch[k]),1.6)
        add(L,x,tt,0.32 if i%2==0 else 0.24); add(R,x,tt+0.006,0.24 if i%2==0 else 0.32)
    add(L,pluck(mtof(ch[0]-12),2.4),t0,0.35); add(R,pluck(mtof(ch[0]-12),2.4),t0,0.35)
    # soft brushed shaker
    for i in range(8): add(L,hat()*0.5,t0+i*beat/2+0.01,0.18); add(R,hat()*0.5,t0+i*beat/2+0.02,0.22)
wind=lowpass(rng.normal(0,1,len(L)),60); wind*=0.5+0.5*np.sin(2*np.pi*0.13*np.arange(len(L))/SR)
L+=wind*0.9; R+=np.roll(wind,3000)*0.9
write('music/folk_morning.wav',L,R)

# ---- B: bright holiday pop with sleigh bells + glockenspiel (gift guide), 124 bpm ----
L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR)); beat=60/124
prog=[[60,64,67],[57,60,64],[53,57,60],[55,59,62]]  # C Am F G
mel=[76,79,81,79,76,74,72,74, 72,76,77,76,74,72,71,74]
def sleigh(n=0.12):
    N=int(n*SR); t=np.arange(N)/SR; x=sum(np.sin(2*np.pi*f*t) for f in (5200,6100,7300,8600))*0.25+rng.normal(0,1,N)*0.3
    return x*np.exp(-t*30)
def glock(f,dur=0.8):
    n=int(dur*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+0.3*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*8))*np.exp(-t*4)
for bar in range(int(D/(beat*4))+1):
    t0=bar*beat*4; ch=prog[bar%4]
    for b in range(4):
        add(L,kick(),t0+b*beat,0.8); add(R,kick(),t0+b*beat,0.8)
        if b in (1,3): c=clap(); add(L,c,t0+b*beat,0.55); add(R,c,t0+b*beat+0.003,0.55)
    for i in range(16): s=sleigh(); add(L,s,t0+i*beat/4,0.22 if i%2 else 0.32); add(R,s,t0+i*beat/4+0.004,0.32 if i%2 else 0.22)
    for i in range(8):
        for m in ch: x=note(mtof(m),beat*0.45,'ep',a=0.004,d=0.25); add(L,x,t0+i*beat/2+beat/4,0.12); add(R,x,t0+i*beat/2+beat/4,0.12)
    bs=[ch[0]-24,ch[0]-24,ch[0]-12,ch[0]-24]
    for b in range(4): x=note(mtof(bs[b]),beat*0.8,'saw',a=0.005,d=0.25,s=0.3); add(L,lowpass(x,24),t0+b*beat,0.45); add(R,lowpass(x,24),t0+b*beat,0.45)
    if bar>=1:
        for i in range(8):
            m=mel[(bar%2)*8+i]; add(L,glock(mtof(m)),t0+i*beat/2,0.3); add(R,glock(mtof(m)),t0+i*beat/2+0.01,0.26)
write('music/holiday_pop.wav',L,R)
print('music ok')
