import sys; sys.path.insert(0,'.')
from synth import *
import numpy as np
S=sys.argv[1]
def comp(m):
    return m
# ---- Track A: disco-house, 124 bpm, 16 s (colour reel) ----
bpm=124; b=60/bpm; D=16.0; L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR))
chords=[[57,60,64,67],[53,57,60,64],[50,53,57,60],[55,59,62,65]]  # Am7 Fmaj7 Dm7 G7
nb=int(D/b)
for i in range(nb):
    t=i*b
    add(L,kick()*0.9,t); add(R,kick()*0.9,t)
    if i%2==1: add(L,clap()*0.6,t); add(R,clap()*0.6,t)
    add(L,hat(open_=True)*0.35,t+b/2); add(R,hat(open_=True)*0.35,t+b/2)
    for k in range(4): add(R if k%2 else L,hat()*0.25,t+k*b/4)
    ch=chords[(i//4)%4]
    # offbeat bass octaves
    root=mtof(ch[0]-24); add(L,lowpass(note(root,b*0.45,'saw',d=0.15,s=0.3),5)*0.5,t+b/2); add(R,lowpass(note(root,b*0.45,'saw',d=0.15,s=0.3),5)*0.5,t+b/2)
    # chord stabs on 'and' of 2 & 4
    if i%2==1:
        for m in ch: st=lowpass(note(mtof(m),b*0.35,'saw',d=0.12),3)*0.12; add(L,st,t+b*0.5); add(R,st,t+b*0.52)
# string pad
for j in range(int(D/(4*b))+1):
    for m in chords[j%4]: p=note(mtof(m+12),4*b,'pad',a=0.4,d=4,s=0.8)*0.05; add(L,p,j*4*b); add(R,p,j*4*b+0.01)
fade=np.ones(len(L)); n=int(1.0*SR); fade[-n:]=np.linspace(1,0,n); write(S+'/music/disco.wav',L*fade,R*fade)
# ---- Track B: synthwave drive, 104 bpm, 16 s (motion ad) ----
bpm=104; b=60/bpm; L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR))
prog=[[50,57,62,65],[46,53,58,62],[48,55,60,64],[45,52,57,61]]  # Dm Bb C A
nb=int(D/b)
for i in range(nb):
    t=i*b; ch=prog[(i//4)%4]
    add(L,kick(0.4)*1.0,t); add(R,kick(0.4)*1.0,t)
    if i%2==1: s=snare(0.35)*0.8; add(L,s,t); add(R,s,t)
    for k in range(2): add(L if k else R,hat()*0.3,t+k*b/2)
    for k in range(4):  # 16th bass arp
        f=mtof(ch[0]-12+(12 if k==2 else 0)); bs=lowpass(note(f,b/4*0.9,'saw',d=0.08,s=0.4),4)*0.35; add(L,bs,t+k*b/4); add(R,bs,t+k*b/4)
    # arp lead
    for k in range(4):
        m=ch[(i*4+k)%4]+12; ld=note(mtof(m),b/4*0.8,'sq',d=0.1,s=0.2)*0.06; add(L,ld,t+k*b/4); add(R,ld,t+k*b/4+0.012)
for j in range(int(D/(4*b))+1):
    for m in prog[j%4]: p=note(mtof(m),4*b,'pad',a=0.6,d=4,s=0.85)*0.06; add(L,p,j*4*b); add(R,p,j*4*b+0.015)
# impacts at scene changes
for tt in [1.8,4.6,7.6,11.0]: h=hit(1.0)*0.5; add(L,h,tt); add(R,h,tt); w=whoosh(0.35)*0.6; add(L,w,tt-0.3); add(R,w,tt-0.28)
fade=np.ones(len(L)); n=int(1.0*SR); fade[-n:]=np.linspace(1,0,n); write(S+'/music/synthwave.wav',L*fade,R*fade)
print('ok')
