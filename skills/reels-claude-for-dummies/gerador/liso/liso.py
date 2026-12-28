"""Reel em 3D liso, do audio cortado ao MP4. Rode na pasta do lote, depois do narrar_eleven.py:
  python3 <skill>/gerador/liso/liso.py preparar <slug>   cria <slug>-3d/ com motor, tempos.json e voz.wav (nao mexe num cenas.js que ja existe)
  python3 <skill>/gerador/liso/liso.py prova <slug> [q1,q2]   poucos quadros no Modal, em folha.png
  python3 <skill>/gerador/liso/liso.py tudo <slug>       video inteiro no Modal: diga o custo e espere o ok antes
  python3 <skill>/gerador/liso/liso.py capa <slug> <quadro>   so a cena, sem texto, em <slug>-3d/capa3d.png, para o campo img da capa
  python3 <skill>/gerador/liso/liso.py fechar <slug>     junta a voz no Mac, grava o MP4 e final.png (um quadro por segundo)"""
import json, os, re, shutil, subprocess, sys
AQ = os.path.dirname(os.path.realpath(__file__)); acao, slug = sys.argv[1:3]; D = f'{slug}-3d'; M = D+'/motor3d'
roda = lambda *a, **k: subprocess.run(a, check=True, **k)
def modal(*a):   # um por vez: varios ao mesmo tempo batem no limite do Modal
    exe = shutil.which('modal') or os.path.expanduser('~/.local/bin/modal')
    with open(D+'/nuvem.log', 'w') as f: r = subprocess.run([exe, 'run', 'motor3d/nuvem3d.py', *a], cwd=D, stdout=f, stderr=subprocess.STDOUT)
    t = open(D+'/nuvem.log').read(); print('\n'.join(l for l in t.splitlines() if 'quadros,' in l or 'Error' in l or 'pronto' in l)[-1500:])
    if r.returncode: sys.exit(f'falhou: leia {D}/nuvem.log')
def folha(padrao, saida, vf, *a): roda('ffmpeg', '-v', 'error', '-y', *a, '-i', padrao, '-vf', vf, '-frames:v', '1', saida)
if acao == 'preparar':
    os.makedirs(M, exist_ok=True)
    for f in os.listdir(AQ):
        if f.endswith(('.js', '.html', '.woff2')) or f == 'nuvem3d.py': shutil.copy(f'{AQ}/{f}', M)
    if not os.path.exists(M+'/cenas.js'): shutil.copy(AQ+'/../../exemplos/liso-retrospectiva/cenas.js', M); print('cenas.js: copiei o exemplo, reescreva')
    T = json.load(open('tempos.json'))[slug]; t = 0; F = []
    for i, f in enumerate(T):
        d = f[-1][1]+(1.1 if i == len(T)-1 else .06); F.append({'ini': round(t, 3), 'fim': round(t+d, 3), 'pal': [[round(t+a, 3), round(t+b, 3), w] for a, b, w in f]}); t += d
    tot = round(t, 3); json.dump({'falas': F, 'total': tot}, open(D+'/tempos.json', 'w'), ensure_ascii=False); n = len(F)
    fc = ';'.join(f"[{i}]atrim=0:{f['fim']-f['ini']+.04:.3f},aresample=48000,adelay={round(f['ini']*1000)}:all=1[v{i}]" for i, f in enumerate(F))+';'+''.join(f'[v{i}]' for i in range(n))+f'amix=inputs={n}:normalize=0,loudnorm=I=-14:TP=-1.5,apad=whole_dur={tot}[o]'
    roda('ffmpeg', '-v', 'error', '-y', *[x for i in range(n) for x in ('-i', f'audio/{slug}-{i}.mp3')], '-filter_complex', fc, '-map', '[o]', '-ac', '2', '-ar', '48000', '-t', str(tot), D+'/voz.wav')
    print(f'{D}: {tot} s, {round(tot*30)} quadros, {n} cenas'); [print(i, f"{f['ini']:.2f}-{f['fim']:.2f}", ' '.join(p[2] for p in f['pal'])) for i, f in enumerate(F)]
elif acao == 'prova':
    T = json.load(open(D+'/tempos.json')); N = round(T['total']*30)
    qs = [int(q) for q in sys.argv[3].split(',')] if len(sys.argv) > 3 else sorted({0} | {min(N-1, round((f['ini']+(f['fim']-f['ini'])*k)*30)) for f in T['falas'] for k in (.03, .4, .8)})
    shutil.rmtree(D+'/quadros', ignore_errors=True); modal('--quadros', ','.join(map(str, qs))); folha(D+'/quadros/*.png', D+'/folha.png', f'scale=360:-1,tile=6x{-(-len(qs)//6)}', '-pattern_type', 'glob'); print(D+'/folha.png', 'quadros', qs)
elif acao == 'capa': modal('--quadros', sys.argv[3], '--limpo'); shutil.copy(f'{D}/quadros/{int(sys.argv[3]):05d}.png', D+'/capa3d.png'); print(D+'/capa3d.png')
elif acao == 'tudo': modal('--tudo')
elif acao == 'fechar':
    o = f'{D}/{D}.mp4'; roda('ffmpeg', '-v', 'error', '-y', '-i', D+'/mudo.mp4', '-i', D+'/voz.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', o)
    s = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', o], capture_output=True, text=True).stdout); folha(o, D+'/final.png', f'fps=1,scale=270:-1,tile=8x{-(-int(s+1)//8)}')
    v = subprocess.run(['ffmpeg', '-i', o, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(o, f'{s:.1f} s', re.findall(r'I:\s+\S+ LUFS', v)[-1])
else: sys.exit(__doc__)
