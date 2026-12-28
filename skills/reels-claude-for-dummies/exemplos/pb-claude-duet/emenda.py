"""Troca trechos de um video ja renderizado, sem refazer o resto.
1) modal run nuvem_pb.py --quadros 265,266,...   (os quadros caem em quadros/)
2) python3 emenda.py 265:357,940:1053 saida/<slug>.mp4
Cada trecho e inicio:fim, com o fim fora. Usa mudo.mp4 e final.wav desta pasta."""
import sys, os, subprocess as sp
T=sorted(tuple(map(int,x.split(':'))) for x in sys.argv[1].split(',')); saida=sys.argv[2]
n=int(sp.run('ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 mudo.mp4'.split(),capture_output=True,text=True,check=True).stdout.strip().strip(','))
falta=[q for a,b in T for q in range(a,b) if not os.path.exists(f'quadros/{q:05d}.png')]
if falta: sys.exit(f'faltam {len(falta)} quadros, o primeiro e {falta[0]}')
if any(a>=b or b>n for a,b in T) or any(x[1]>y[0] for x,y in zip(T,T[1:])): sys.exit('trecho invalido ou sobreposto')
ent=['-i','mudo.mp4']; fc=[]; ordem=[]; p=0
def velho(a,b):
    if b>a: k=f'v{a}'; fc.append(f'[0:v]trim=start_frame={a}:end_frame={b},setpts=PTS-STARTPTS,setsar=1[{k}]'); ordem.append(f'[{k}]')
for i,(a,b) in enumerate(T,1):
    velho(p,a); ent+=['-framerate','30','-start_number',str(a),'-i','quadros/%05d.png']
    fc.append(f'[{i}:v]trim=end_frame={b-a},format=yuv420p,setsar=1,setpts=PTS-STARTPTS[n{a}]'); ordem.append(f'[n{a}]'); p=b
velho(p,n); fc.append(''.join(ordem)+f'concat=n={len(ordem)}:v=1[o]')
ff=['ffmpeg','-y','-v','error']
sp.run(ff+ent+['-filter_complex',';'.join(fc),'-map','[o]','-r','30','-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','mestre.mp4'],check=True)
v=['-c:v','libx264','-b:v','5200k','-preset','slow','-pix_fmt','yuv420p']; os.makedirs(os.path.dirname(saida) or '.',exist_ok=True)
sp.run(ff+['-i','mestre.mp4']+v+['-pass','1','-an','-f','null','/dev/null'],check=True)
sp.run(ff+['-i','mestre.mp4','-i','final.wav','-map','0:v','-map','1:a']+v+['-maxrate','9000k','-bufsize','14000k','-pass','2','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',saida],check=True)
for x in ('ffmpeg2pass-0.log','ffmpeg2pass-0.log.mbtree'):
    if os.path.exists(x): os.remove(x)
print('ok',saida)
