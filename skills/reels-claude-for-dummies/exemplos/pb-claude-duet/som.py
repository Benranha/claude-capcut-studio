import numpy as np, wave, json, subprocess
from scipy.signal import butter,lfilter
sr=48000; J=json.load(open('tempos.json')); D=J['total']; n=int(sr*D); t=np.arange(n)/sr; r=np.random.default_rng(4); bed=np.zeros(n); fx=np.zeros(n)
P=[p for f in J['falas'] for p in f['pal']]; K=lambda i:P[i][0]
def add(b,s,at,g):
    i=max(0,int(at*sr)); j=min(n,i+len(s)); b[i:j]+=s[:j-i]*g
def bp(x,lo,hi): b,a=butter(2,[lo/(sr/2),hi/(sr/2)],'band'); return lfilter(b,a,x)
def sopro(l=.5):
    m=int(l*sr); x=np.arange(m)/m; z=r.standard_normal(m); a=bp(z,300,1200); b=bp(z,1200,4200); return (a*(1-x)+b*x*.7)*np.sin(np.pi*x)**2
def bumbo():
    x=np.arange(int(.4*sr))/sr; return np.sin(2*np.pi*np.cumsum(42+80*np.exp(-x*30))/sr)*np.exp(-x*9)
def impacto():
    x=np.arange(int(1.2*sr))/sr; return np.sin(2*np.pi*np.cumsum(36+60*np.exp(-x*8))/sr)*np.exp(-x*3.2)
def clique():
    x=np.arange(int(.06*sr))/sr; return np.sin(2*np.pi*900*x)*np.exp(-x*90)+bp(r.standard_normal(len(x)),1500,6000)*np.exp(-x*160)*.5
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in ((55,0),(82.4,2),(110,3),(164.8,.5)))*.03*(.8+.2*np.sin(2*np.pi*.12*t)); bed+=pad; q=2.4
while q<D-1: add(bed,bumbo(),q,.22); q+=1.2
for i in (8,18,31,40,47,59,65,72,84,93,98,110): add(fx,sopro(.5),K(i)-.3,.16)
add(fx,impacto(),K(7),.4); add(fx,impacto(),K(92),.4)
for x in (K(43)+.4,K(46)+.4): add(fx,clique(),x,.25)
add(fx,clique(),K(109)+.5,.5)
for k in range(14): add(fx,clique(),K(4)+k*(K(7)-K(4))/14,.08)
bed*=np.minimum(t/1,1)*np.minimum((D-t)/.8,1); s=bed*.6+fx; w=wave.open('trilha.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.tanh(s)*30000).astype(np.int16).tobytes()); w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i','voz.wav','-i','trilha.wav','-filter_complex','[1:a]aformat=channel_layouts=stereo,volume=.55[b];[0:a]asplit[v][k];[b][k]sidechaincompress=threshold=.03:ratio=4:attack=20:release=300[c];[v][c]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[o]','-map','[o]','-ac','2','final.wav'],check=True)
