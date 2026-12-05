import sys; sys.path.insert(0,'.')
from synth import *
import os
os.makedirs('music',exist_ok=True)
rng=np.random.default_rng(7)
def ks(f,dur,damp=0.996,bright=0.5):
    # Karplus-Strong plucked string
    N=int(dur*SR); p=max(2,int(SR/f)); buf=rng.uniform(-1,1,p)*bright+rng.uniform(-1,1,p)*(1-bright)*0.3
    out=np.zeros(N);
    for i in range(N):
        out[i]=buf[i%p]; buf[i%p]=damp*0.5*(buf[i%p]+buf[(i+1)%p])
    return out*np.exp(-np.arange(N)/SR*1.2)
D=16.0
# ---- A: UGC folk — wind ambience + soft fingerpicked guitar, 92 bpm ----
L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR))
wind=lowpass(rng.normal(0,1,len(L)),60); wind*=0.5+0.5*np.sin(2*np.pi*np.arange(len(L))/SR*0.13)**2
L+=wind*0.35; R+=np.roll(wind,3000)*0.35
beat=60/92; prog=[(45,[57,64,69,72]),(41,[53,60,65,69]),(48,[55,60,64,67]),(43,[55,59,62,67])]
pat=[0,2,1,3,2,1,3,2]
t=0.0;k=0
while t<D-0.5:
    root,ch=prog[(k//8)%4]; i=k%8
    if i==0: n=ks(mtof(root),2.0,0.995,0.6); add(L,n,t,0.5); add(R,n,t,0.45)
    n=ks(mtof(ch[pat[i]]),1.2,0.994,0.4); add(L,n,t,0.32*(0.8 if i%2 else 1)); add(R,n,t+0.004,0.3)
    t+=beat/2; k+=1
write('music/ugc_folk.wav',L,R)

# ---- B: neo-classical — slow piano + string pad, 68 bpm ----
L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR))
beat=60/68; chords=[[50,57,62,66],[47,54,59,62],[43,50,55,59],[45,52,57,61]]
for b in range(int(D/(beat*4))+1):
    ch=chords[b%4]; t0=b*beat*4
    pad=sum(note(mtof(m),beat*4+1.0,'pad',a=0.8,d=4,s=0.8) for m in ch)*0.12
    add(L,pad,t0); add(R,pad,t0+0.01)
    for j,m in enumerate([ch[0]-12,ch[2],ch[3]+12,ch[1]+12]):
        p=note(mtof(m),3.0,'piano',a=0.004,d=2.0,s=0.0)*(0.55 if j==0 else 0.35)
        add(L,p,t0+j*beat,1.0 if j%2 else 0.8); add(R,p,t0+j*beat,0.8 if j%2 else 1.0)
mel=[74,76,78,76,74,71,73,74]
for i,m in enumerate(mel):
    add(L,note(mtof(m),2.4,'piano',d=1.6)*0.28,2*beat*4+i*beat*1.5 if i<4 else 8*beat+i*beat)
rev=np.convolve(L,np.exp(-np.arange(int(0.6*SR))/SR*5)*rng.normal(0,0.02,int(0.6*SR)),'same')
write('music/neoclassical.wav',L+rev,R+np.roll(rev,800))

# ---- C: festive funk — bells, slap-ish bass, shuffle drums, 116 bpm ----
L=np.zeros(int(D*SR)); R=np.zeros(int(D*SR))
beat=60/116
def bell(f,dur=1.2):
    n=int(dur*SR); tt=np.arange(n)/SR; return np.sin(2*np.pi*f*tt+2.0*np.sin(2*np.pi*f*3.5*tt)*np.exp(-tt*6))*np.exp(-tt*3.5)
def jingle(dur=0.12):
    n=int(dur*SR); tt=np.arange(n)/SR; x=rng.normal(0,1,n); x=np.diff(np.concatenate([[0],x]))
    return x*np.exp(-tt*35)*(1+0.5*np.sin(2*np.pi*90*tt))*0.25
bass=[38,38,45,43,41,41,43,45]
nb=int(D/beat)
for b in range(nb):
    t0=b*beat
    if b%2==0: add(L,kick(),t0,0.9); add(R,kick(),t0,0.9)
    else: c=clap(); add(L,c,t0,0.55); add(R,c,t0+0.003,0.55)
    for s in (0,0.66):
        j=jingle(); add(L,j,t0+s*beat,0.8); add(R,j,t0+s*beat+0.002,0.9)
    m=bass[(b//2)%8]; bn=note(mtof(m),beat*0.45,'sq',a=0.003,d=0.12,s=0.3); bn=lowpass(bn,10)
    add(L,bn,t0,0.42); add(R,bn,t0,0.42); add(L,bn*0.6,t0+beat*0.5,0.3); add(R,bn*0.6,t0+beat*0.5,0.3)
mel=[74,78,81,78,79,76,74,73]
for b in range(0,nb,1):
    if b%4 in (0,3):
        m=mel[(b//2)%8]; bl=bell(mtof(m)); add(L,bl,b*beat,0.16); add(R,bl,b*beat+0.01,0.2)
write('music/festive_funk.wav',L,R)
print('music ok')
