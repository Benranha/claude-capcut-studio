"""Trilha do 3D Premium: base discreta + um som para cada objeto, no instante do movimento.
Os tempos vem do cena.py: K(i) e a palavra i; INI e o comeco de cada cena. Rode: uv run --no-project --with numpy --with scipy python som.py"""
import numpy as np, wave, json, subprocess
from scipy.signal import butter, sosfilt, fftconvolve
sr=48000; J=json.load(open('tempos.json')); D=J['total']; n=int(sr*D); t=np.arange(n)/sr; r=np.random.default_rng(4); bed=np.zeros((n,2)); fx=np.zeros((n,2)); LOG=[]
P=[p for f in J['falas'] for p in f['pal']]; K=lambda i:P[i][0]
INI=[0]+[K(i)-.08 for i in (8,18,31,41,48,60,65,73,85,94,99,111)]      # primeira palavra de cada cena
X=lambda l:np.arange(int(l*sr))/sr
def bp(x,lo,hi): return sosfilt(butter(2,[lo,min(hi,sr*.45)],'band',fs=sr,output='sos'),x)
def lp(x,f): return sosfilt(butter(2,f,'low',fs=sr,output='sos'),x)
nz=lambda l:r.standard_normal(int(l*sr))
def nrm(s):
    m=min(96,len(s)//4); s=s.copy(); s[:m//4]*=np.linspace(0,1,m//4); s[-m:]*=np.linspace(1,0,m); return s/max(1e-9,np.abs(s).max())
def modos(l,fs,decs,gs=None): x=X(l); return sum((1 if gs is None else gs[i])*np.sin(2*np.pi*f*x+i)*np.exp(-x*d) for i,(f,d) in enumerate(zip(fs,decs)))
def por(b,s,at,g,pan=0):
    i=int(at*sr); s=s[max(0,-i):]; i=max(0,i); s=s[:n-i]; b[i:i+len(s),0]+=s*g*np.sqrt((1-pan)/2)*1.414; b[i:i+len(s),1]+=s*g*np.sqrt((1+pan)/2)*1.414
def ev(nome,s,at,g,pan=0): por(fx,nrm(s),at,g,pan); LOG.append([nome,round(at,2),round(len(s)/sr,2)])
# ---------------- sons
def sopro(l=.45,lo=250,hi=3800):
    x=np.linspace(0,1,int(l*sr)); z=nz(l); return (bp(z,lo,lo*4)*(1-x)+bp(z,lo*4,hi)*x*.8)*np.sin(np.pi*x**.8)**2
def tique(agudo=1): return modos(.07,[2300*agudo,3900*agudo,6100*agudo],[95,130,190],[1,.6,.35])+.5*bp(nz(.07),2500,9000)*np.exp(-X(.07)*420)
def sino(l=1.2): return modos(l,[1180,1187,2760,4310,5930],[3.2,3.4,5,8,13],[1,.7,.55,.3,.15])
def campainha(l):                                                   # martelo batendo nos dois sinos
    s=np.zeros(int((l+.5)*sr)); a=sino(.6); b=modos(.6,[1395,1403,3230,5010],[5,5.2,7,11],[1,.7,.5,.3])
    for k in range(int(l*24)): i=int(k/24*sr); q=(a if k%2 else b); m=min(len(q),len(s)-i); s[i:i+m]+=q[:m]*np.exp(-X(.6)[:m]*7)*(.85+.15*r.random())
    return s
def papel(l=.16): x=X(l); z=bp(nz(l),900,7500); g=np.abs(lp(nz(l),70)); return z*(.35+g/g.max())*np.exp(-x*17)+1.1*modos(l,[165,240],[38,50])
def desliza(l=.6): x=np.linspace(0,1,int(l*sr)); return bp(nz(l),1100,5200)*np.sin(np.pi*x)**1.3*(.75+.25*np.sin(2*np.pi*x*9))
def pop(f=520,l=.16): x=X(l); return np.sin(2*np.pi*np.cumsum(f*(1+.9*(1-np.exp(-x*45))))/sr)*np.exp(-x*26)+.12*bp(nz(l),2000,7000)*np.exp(-x*300)
def nota(f,l=.6,d=7): return modos(l,[f,2*f,3.01*f,4.2*f],[d,d*1.7,d*3,d*5],[1,.35,.16,.08])
def junta(*ps):
    s=np.zeros(int(max(a*sr+len(x) for a,x in ps))+1)
    for a,x in ps: i=int(a*sr); s[i:i+len(x)]+=x
    return s
def vibra(l=.55): x=X(l); return (np.sin(2*np.pi*158*x)+.55*np.sin(2*np.pi*316*x)+.35*np.sin(2*np.pi*474*x))*(.65+.35*np.sign(np.sin(2*np.pi*22*x)))*np.minimum(x/.03,1)*np.minimum((l-x)/.09,1)
def risco(l=.32): x=np.linspace(0,1,int(l*sr)); g=np.abs(lp(nz(l),90)); return bp(nz(l),1800,6800)*(.4+g/g.max())*np.sin(np.pi*np.clip(x*1.05,0,1))**.5
def suga(l=.34): x=np.linspace(0,1,int(l*sr)); return bp(nz(l),500,5000)*x**2.2+.5*np.sin(2*np.pi*np.cumsum(220+700*x**2)/sr)*x**2
def encaixe(): return modos(.22,[190,410,1250,2700],[24,34,60,90],[1,.6,.35,.2])+.4*bp(nz(.22),1500,7000)*np.exp(-X(.22)*230)
def trinco(grave=1): return junta((0,tique(.62)*.6),(.055,modos(.3,[310*grave,870*grave,1730,3350],[20,30,42,60],[1,.8,.5,.3])+.5*bp(nz(.3),1200,8000)*np.exp(-X(.3)*160)))
def baque(): return modos(.5,[88,176,405,930],[13,17,24,36],[1,.7,.45,.2])+.3*bp(nz(.5),400,3500)*np.exp(-X(.5)*75)
def toque(): return junta((0,encaixe()*.35),(0,tique(.45)),(.075,tique(.62)*.55))
def corrida(t0,t1,m,g):                                             # ponteiro correndo: devagar, rapido, devagar
    for k in range(m): u=(k+.5)/m; u=.5-np.sin(np.arcsin(1-2*u)/3); ev('ponteiro',tique(.92+.16*(k%2)),t0+u*(t1-t0),g*(.8+.2*r.random()),.12*(-1)**k)
# ---------------- base
pad=sum(np.sin(2*np.pi*f*t+p) for f,p in ((55,0),(82.4,2),(110,3),(164.8,.5)))*.03*(.8+.2*np.sin(2*np.pi*.12*t)); bed+=pad[:,None]; q=2.4
while q<D-1: x=X(.4); por(bed,np.sin(2*np.pi*np.cumsum(42+80*np.exp(-x*30))/sr)*np.exp(-x*9),q,.22); q+=1.2
bed*=(np.minimum(t/1,1)*np.minimum((D-t)/.8,1))[:,None]
# ---------------- eventos, cena por cena
for i,a in enumerate(INI[1:],1): ev('troca de cena',sopro(.42),a-.06,.2,.25*(-1)**i)
for a in (.1,.55): ev('relogio',tique(),a,.3)                       # 0 despertador: das 3 para as 10
corrida(K(4),K(7)+.1,16,.34); ev('campainha',campainha(.32),K(7)+.02,.34)
for k in range(6): ev('envelope cai',papel(),K(8)-.1+k*.07+.05,.36-.02*k,[-.3,.25,-.15,.3,-.25,.1][k])   # 1 pilha
ev('carta escura desliza',desliza(.62),K(10)+.02,.26,.4); ev('carta escura pousa',papel(.2),K(10)+.72,.42,.2)
ev('interrogacao',junta((0,pop(430)),(.06,nota(660,.4,10)*.4)),K(23),.36); ev('risca',risco(.32),K(30)+.1,.32)                # 2
ev('logo Claude',junta((0,pop(470)),(.03,nota(587,.5)*.45)),K(32)-.03,.36,-.1); ev('logo Duet',junta((0,pop(590)),(.03,nota(880,.6)*.45)),K(33)-.03,.36,.1)   # 3
ev('vibra',vibra(.55),K(38)-.03,.2); ev('aviso',junta((0,nota(988,.5)),(.11,nota(1319,.8,6))),K(38)+.03,.34,.25)
for a,f,nm in ((K(43),1,'e-mail'),(K(46),1.2,'agenda')): ev(nm+' aparece',papel(.12) if f==1 else pop(560),a-.33,.28,.4); ev(nm+' entra',suga(.32),a+.1,.24,.2); ev(nm+' encaixa',encaixe(),a+.42,.44)   # 4
ev('sol nasce',junta(*[(k*.17,nota(f,1.3,3.2)*np.minimum(X(1.3)/.06,1)) for k,f in enumerate((392,494,587,784))]),INI[5]+.12,.2)     # 5
ev('resumo',junta((0,papel(.2)),(.05,nota(784,.5)*.5)),K(53)-.02,.38)
ev('tela apaga',junta((0,encaixe()),(.04,modos(.3,[620,410],[16,14])*.35)),K(62)+.03,.44); ev('luzinha',nota(1568,.5,8),K(62)+.42,.16,.3)       # 6
ev('envelope vem',desliza(.5),K(65)+.18,.24,-.4); ev('bate na cancela',baque(),K(65)+.7,.52); [ev('cancela treme',modos(.12,[520,1130],[45,60]),K(65)+.84+k*.12,.2-.05*k,.3) for k in range(3)]    # 7
ev('pergunta',junta((0,pop(430)),(.05,nota(659,.4,9)*.5),(.17,nota(880,.6,7)*.5)),K(77)+.02,.38,-.3)                     # 8
ev('cadeado abre',trinco(1.25),K(87)-.02,.44); ev('cadeado fecha',junta((0,trinco(.8)),(.06,baque()*.5)),K(92)+.12,.56); ev('sublinha',risco(.32),K(93)+.17,.2)    # 9
corrida(INI[10]+.05,K(95)-.02,6,.3); ev('despertador',campainha(INI[11]-K(95)-.2),K(95),.24)                                   # 10
ev('mensagem chega',junta((0,pop(520)),(.04,nota(988,.4)*.6),(.14,nota(1319,.7,6)*.6)),INI[11]+.12,.34)                    # 11
ck=K(109)+.5; ev('botao aparece',pop(480),ck-.58,.28); ev('toque no Pode',toque(),ck,.6); ev('carta enviada',junta((0,sopro(.5,500,7000)),(.05,papel(.12)*.35)),ck+.1,.42,.25)
ev('logos no final',junta((0,nota(587,.6)),(.09,nota(880,.8))),INI[12]+.42,.16); corrida(K(117),K(117)+.46,7,.28); ev('hora passou',sino(1.0),K(117)+.5,.22)   # 12
# ---------------- sala curta e mistura
x=X(.35); ir=np.stack([lp(r.standard_normal(len(x)),5200)*np.exp(-x*17) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0)); fx+=.11*np.stack([fftconvolve(fx[:,c],ir[:,c])[:n] for c in (0,1)],1)
def grava(nome,s): w=wave.open(nome,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((np.clip(s,-1,1)*32000).astype(np.int16).tobytes()); w.close()
grava('base.wav',np.tanh(bed*.6)); grava('efeitos.wav',np.tanh(fx)); json.dump(LOG,open('efeitos.json','w'),ensure_ascii=False)
# a base abaixa bastante com a voz; os efeitos abaixam so um pouco, senao somem
subprocess.run(['ffmpeg','-v','error','-y','-i','voz.wav','-i','base.wav','-i','efeitos.wav','-filter_complex','[0:a]aformat=channel_layouts=stereo,asplit=3[v][k][k2];[1:a]volume=.55[b];[b][k]sidechaincompress=threshold=.03:ratio=4:attack=20:release=300[c];[2:a][k2]sidechaincompress=threshold=.12:ratio=1.6:attack=15:release=160[e];[v][c][e]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[o]','-map','[o]','-ac','2','final.wav'],check=True)
