"""Reel 3D Premium (preto e branco) no Modal. modal run nuvem_pb.py --quadros 10,60 | --tudo"""
import modal, os, time
img=(modal.Image.debian_slim(python_version='3.13').apt_install('ffmpeg','curl','unzip','libx11-6','libxi6','libxxf86vm1','libxfixes3','libxrender1','libgl1','libegl1','libxkbcommon0','libsm6','libice6','libgomp1')
 .pip_install('bpy==5.3.1','opencv-python-headless','pillow','numpy').run_commands('mkdir -p /f /w /t && cd /t && curl -sL -o i.zip https://github.com/rsms/inter/releases/download/v4.0/Inter-4.0.zip && unzip -q i.zip && for p in Bold Regular SemiBold; do cp "$(find /t -name InterDisplay-$p.otf | head -1)" /f/; done'))
app=modal.App('reel-pb',image=img); disco=modal.Volume.from_name('reel-pb',create_if_missing=True)
@app.function(gpu='A10G',cpu=4.0,memory=8192,timeout=3000,max_containers=8,scaledown_window=2,volumes={'/d':disco})
def desenha(py,tj,qs,pasta='',limpo=False):
    import sys; t0=time.time(); open('/w/cena.py','w').write(py); open('/w/tempos.json','w').write(tj); sys.path.insert(0,'/w'); import cena; o={}
    for q in qs:
        b=cena.quadro(q,limpo)
        if pasta: os.makedirs('/d/'+pasta,exist_ok=True); open(f'/d/{pasta}/{q:05d}.png','wb').write(b); o[q]=b''
        else: o[q]=b
    if pasta: disco.commit()
    return o,time.time()-t0
@app.function(cpu=8.0,memory=4096,timeout=900,volumes={'/d':disco})
def monta(pasta,n):
    import subprocess,shutil; disco.reload(); f=[q for q in range(n) if not os.path.exists(f'/d/{pasta}/{q:05d}.png')]
    if f: raise RuntimeError(f'faltam {len(f)} quadros')
    subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-i',f'/d/{pasta}/%05d.png','-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart','/tmp/m.mp4'],check=True); b=open('/tmp/m.mp4','rb').read(); shutil.rmtree('/d/'+pasta); disco.commit(); return b
@app.local_entrypoint()
def principal(quadros:str='',tudo:bool=False,limpo:bool=False):
    import json; py=open('cena.py').read(); tj=open('tempos.json').read(); n=round(json.loads(tj)['total']*30); t0=time.time(); pasta=f'v{time.time_ns()}' if tudo else ''
    qs=list(range(n)) if tudo else [int(q) for q in quadros.split(',')]; m=8 if tudo else min(4,len(qs)); z=-(-len(qs)//m); L=[qs[k:k+z] for k in range(0,len(qs),z)]; os.makedirs('quadros',exist_ok=True); s=k=0
    for o,d in desenha.map([py]*len(L),[tj]*len(L),L,[pasta]*len(L),[limpo]*len(L),order_outputs=False): s+=d; k+=len(o); [open(f'quadros/{q:05d}.png','wb').write(b) for q,b in o.items() if b]
    print(f'{k} de {n} quadros, {time.time()-t0:.0f} s de relogio, {s:.0f} s de maquina, {s/k:.1f} s por quadro')
    if tudo: open('mudo.mp4','wb').write(monta.remote(pasta,n)); print('mudo.mp4 pronto')
