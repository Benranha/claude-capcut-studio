import numpy as np, wave
from scipy.signal import butter, lfilter
sr=44100; D=30.0; n=int(sr*D); t=np.arange(n)/sr; rng=np.random.default_rng(4)
out=np.zeros(n); bed=np.zeros(n)
def add(buf,sig,at,g=1.0):
    i=int(at*sr)
    if i>=n or i<0: return
    j=min(n,i+len(sig)); buf[i:j]+=sig[:j-i]*g
def bp(x,lo,hi): b,a=butter(2,[lo/(sr/2),hi/(sr/2)],'band'); return lfilter(b,a,x)
def lp(x,f): b,a=butter(2,f/(sr/2)); return lfilter(b,a,x)
def kick(g=1.0):
    x=np.arange(int(.4*sr))/sr; return np.sin(2*np.pi*np.cumsum(42+90*np.exp(-x*30))/sr)*np.exp(-x*9)*g
def tick(f=1800):
    x=np.arange(int(.05*sr))/sr; return (np.sin(2*np.pi*f*x)*np.exp(-x*90)+bp(rng.standard_normal(len(x)),2500,9000)*np.exp(-x*160)*0.6)
def whoosh(l=0.5,up=True):
    m=int(l*sr); x=np.arange(m)/m; nz=rng.standard_normal(m); o=np.zeros(m)
    for k in range(6):
        a,b=int(k*m/6),int((k+1)*m/6); c=350+3200*((k if up else 5-k)/5); o[a:b]=bp(nz,c*0.6,c*1.6)[a:b]
    return o*np.sin(np.pi*x)**2
def impact():
    x=np.arange(int(1.6*sr))/sr; return np.sin(2*np.pi*np.cumsum(34+70*np.exp(-x*7))/sr)*np.exp(-x*2.6)+lp(rng.standard_normal(len(x)),800)*np.exp(-x*7)*0.4
def shot():
    x=np.arange(int(.9*sr))/sr
    return bp(rng.standard_normal(len(x)),300,7000)*np.exp(-x*22)*1.2+lp(rng.standard_normal(len(x)),1500)*np.exp(-x*6)*0.5+np.sin(2*np.pi*np.cumsum(50+160*np.exp(-x*30))/sr)*np.exp(-x*9)
def pop(f=520):
    x=np.arange(int(.12*sr))/sr; return np.sin(2*np.pi*np.cumsum(f*(1+0.8*np.exp(-x*40)))/sr)*np.exp(-x*35)
def chime(fs,l=2.5):
    x=np.arange(int(l*sr))/sr; return sum(np.sin(2*np.pi*f*x) for f in fs)*np.exp(-x*1.6)*np.minimum(x/.01,1)/len(fs)
# bed
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in ((55,0),(55.3,1),(82.4,2),(110,3),(164.8,.5)))*0.03
pad*=(0.75+0.25*np.sin(2*np.pi*0.12*t)); bed+=pad
beat=0.6; k=0; tt=0.0
while tt<D-0.5:
    mute=(14.9<tt<16.4)
    if not mute:
        add(bed,kick(),tt,.55 if tt>3.3 else .3)
        if tt>6.7: add(bed,bp(rng.standard_normal(int(.04*sr)),7000,12000)*np.exp(-np.arange(int(.04*sr))/sr*120),tt+beat/2,.05)
        if tt>8.3 and k%2==1: add(bed,bp(rng.standard_normal(int(.14*sr)),1500,5000)*np.exp(-np.arange(int(.14*sr))/sr*40),tt,.07)
    tt+=beat; k+=1
bed*=np.minimum(t/1.0,1)
out+=bed
S=[0,3.4,6.8,8.4,10.6,12.8,15.0,19.0,23.5]
for s in S[1:]: add(out,whoosh(.45),s-.2,.35)
add(out,whoosh(.9),0.1,.35); add(out,impact(),1.15,.5)
words=[(0.85,1),(1.15,2),(3.4+.7,2),(3.4+1.0,4),(6.8+.5,1),(8.4+.25,1),(8.4+.5,1),(10.6+.25,1),(10.6+.5,1),(12.8+.25,1),(12.8+.5,2),(15+.25,2),(15+.55,1),(15+3.08,1),(15+3.3,1),(19+.2,1),(19+.55,2),(19+2.53,1),(19+2.85,2),(23.5+.55,2),(23.5+.95,2)]
for t0,nw in words:
    for i in range(nw): add(out,tick(1500+rng.uniform(-150,250)),t0+i*.085+.05,.10)
for i,x in enumerate((6.8,6.96,7.12)): add(out,pop(400+140*i),x,.35)
for x in (16.5,17.3,17.7): add(out,shot(),x,.8)
add(out,whoosh(.3,False),19+1.75,.3); add(out,impact(),21.45,.8)
add(out,whoosh(.5,False),23.5,.3); add(out,impact(),24.0,.35)
add(out,pop(600),25.25,.3); add(out,tick(900),27.1,.5); add(out,pop(300),27.1,.4); add(out,chime((440,554.4,659.3,880)),27.15,.12)
out=np.tanh(out*1.4)*0.8; fo=int(.6*sr); out[-fo:]*=np.linspace(1,0,fo)
st=np.stack([out,np.roll(out,30)],1); w=wave.open('audio2.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
