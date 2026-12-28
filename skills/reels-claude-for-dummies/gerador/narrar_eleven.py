"""Corta a narração do ElevenLabs em uma fala por cena e acha o tempo de cada palavra do roteiro.
Uso, na pasta do vídeo (falas.json e <slug>.mp3, o texto inteiro narrado de uma vez):
  uvx --with faster-whisper --with numpy python <skill>/gerador/narrar_eleven.py <slug> [velocidade, ex.: 1.07]
Gera audio/<slug>-N.mp3 e tempos.json, no mesmo formato do narrar.py. "FALTOU" ou "SOBROU" quer dizer que a voz errou o texto."""
import json,os,re,sys,difflib,unicodedata,subprocess,numpy as np
from faster_whisper import WhisperModel
SL=sys.argv[1]; VEL=float(sys.argv[2]) if len(sys.argv)>2 else 1.; os.makedirs('audio',exist_ok=True); ENT=f'audio/{SL}-inteira.wav'; subprocess.run(['ffmpeg','-y','-v','error','-i',SL+'.mp3','-af',f'atempo={VEL}',ENT],check=True)
F=json.load(open('falas.json'))[SL]; nn=lambda s:re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode())
m=WhisperModel('small',device='cpu',compute_type='int8'); seg,_=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',ENT,'-f','f32le','-ac','1','-ar','16000','-'],capture_output=True).stdout,np.float32),language='pt',word_timestamps=True,initial_prompt='Claude, GitHub, direct, prompt.',condition_on_previous_text=False)
W=[(w.start,w.end,w.word.strip()) for s in seg for w in s.words]; print(' '.join(w[2] for w in W))
R=[(i,w) for i,f in enumerate(F) for w in f.split()]; a=[nn(w) for _,w in R]; b=[nn(w[2]) for w in W]; T=[None]*len(R)
for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if t=='equal':
        for k in range(i2-i1): T[i1+k]=list(W[j1+k][:2])
    elif t=='replace':
        s,e=W[j1][0],W[j2-1][1]; n=i2-i1
        for k in range(n): T[i1+k]=[s+(e-s)*k/n,s+(e-s)*(k+1)/n]
        print('dif:',[R[x][1] for x in range(i1,i2)],'<-',[W[x][2] for x in range(j1,j2)])
    elif t=='delete': print('FALTOU',[R[x][1] for x in range(i1,i2)])
    else: print('SOBROU',[W[x][2] for x in range(j1,j2)])
for k in range(len(T)):
    if T[k] is None: T[k]=[T[k-1][1],T[k-1][1]+.05]
SR=48000; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',ENT,'-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32); h=480; e=np.array([np.sqrt((x[j:j+h]**2).mean()) for j in range(0,len(x)-h,h)]); cort=[0.]; 
for i in range(1,len(F)):
    k=next(j for j,(q,_) in enumerate(R) if q==i); p,q=T[k-1][1],T[k][0]; c0,c1=int(max(T[k-1][0],p-.3)*100),int(min(T[k][1],q+.2)*100)+1; z=e[c0:c1]; lim=max(z.min()*2,e.max()*.012); B=[];s=None
    for u,v in enumerate(list(z<=lim)+[False]):
        if v and s is None: s=u
        if not v and s is not None: B.append((u-s,s,u)); s=None
    _,s,u=max(B); cort.append((c0+(s+u)/2)/100); print(i,'pausa',round((u-s)/100,2),'corte',round(cort[-1],2))
cort.append(len(x)/SR); O=[]
for i in range(len(F)):
    c,d=cort[i],cort[i+1]; subprocess.run(['ffmpeg','-y','-v','error','-ss',f'{c:.3f}','-t',f'{d-c:.3f}','-i',ENT,'-b:a','192k',f'audio/{SL}-{i}.mp3'],check=True); O.append([[round(max(0,T[k][0]-c),3),round(T[k][1]-c,3),w] for k,(q,w) in enumerate(R) if q==i])
J=json.load(open('tempos.json')) if os.path.exists('tempos.json') else {}
J[SL]=O; json.dump(J,open('tempos.json','w'),ensure_ascii=False); print(SL,round(len(x)/SR,1),'s,',round(len(R)/(len(x)/SR),2),'palavras por segundo')