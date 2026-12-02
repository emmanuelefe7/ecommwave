import numpy as np, wave
SR=44100
def env(n,a=0.005,d=0.2,s=0.0,r=0.05):
    t=np.arange(n)/SR; e=np.minimum(1,t/max(a,1e-4)); e*=np.where(t>a,s+(1-s)*np.exp(-(t-a)/max(d,1e-4)),1); return e
def note(f,dur,kind='saw',a=0.005,d=0.3,s=0.0):
    n=int(dur*SR); t=np.arange(n)/SR
    if kind=='saw':
        w=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,9))*0.6
    elif kind=='sq': w=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,10,2))*0.8
    elif kind=='piano':
        w=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.5+k*1.2))/k**1.3 for k in range(1,7))
    elif kind=='ep':
        w=np.sin(2*np.pi*f*t+1.2*np.sin(2*np.pi*f*2*t)*np.exp(-t*3))
    elif kind=='pad':
        w=sum(np.sin(2*np.pi*f*(1+dt)*t) for dt in (-0.004,0,0.005))/3
    else: w=np.sin(2*np.pi*f*t)
    return w*env(n,a,d,s)
def kick(n=0.35):
    N=int(n*SR); t=np.arange(N)/SR; f=50+110*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*9)
def snare(n=0.25):
    N=int(n*SR); t=np.arange(N)/SR; r=np.random.default_rng(1)
    return (r.normal(0,1,N)*np.exp(-t*18)*0.6+np.sin(2*np.pi*190*t)*np.exp(-t*25)*0.5)
def clap(n=0.2):
    N=int(n*SR); t=np.arange(N)/SR; r=np.random.default_rng(2); x=r.normal(0,1,N)
    e=np.exp(-t*30)+0.6*np.exp(-np.maximum(t-0.012,0)*30)*(t>0.012); return x*e*0.5
def hat(n=0.06,open_=False):
    N=int((0.25 if open_ else n)*SR); t=np.arange(N)/SR; r=np.random.default_rng(3); x=r.normal(0,1,N)
    x=np.diff(np.concatenate([[0],x])); return x*np.exp(-t*(12 if open_ else 70))*0.35
def whoosh(dur=0.4):
    N=int(dur*SR); t=np.arange(N)/SR; r=np.random.default_rng(4); x=r.normal(0,1,N)
    # simple lowpass sweep via moving average of varying length
    y=np.convolve(x,np.ones(8)/8,'same'); e=np.sin(np.pi*t/dur)**2; return y*e*0.5
def hit(dur=1.2):
    N=int(dur*SR); t=np.arange(N)/SR; return (np.sin(2*np.pi*55*t)*0.8+np.random.default_rng(5).normal(0,1,N)*0.3*np.exp(-t*20))*np.exp(-t*3)
def mtof(m): return 440*2**((m-69)/12)
def add(buf,x,t,g=1.0):
    i=int(t*SR); j=min(len(buf),i+len(x)); 
    if i<len(buf): buf[i:j]+=x[:j-i]*g
def lowpass(x,k=6): return np.convolve(x,np.ones(k)/k,'same')
def write(path,L,R=None):
    R=L if R is None else R; st=np.stack([L,R],1); st/=max(1e-9,np.abs(st).max())/0.89
    with wave.open(path,'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes())
