"""Desenha os quadros no Modal (CPU, varias maquinas ao mesmo tempo), sem ocupar o Mac. A voz nao sobe: som e montagem ficam no Mac.
Na pasta do video:  modal run <skill>/motor/nuvem.py --quadros "10,200,310"    teste: so esses quadros, em quadros-nuvem/
                    modal run <skill>/motor/nuvem.py --tudo                    o video inteiro: volta so quadros/_mudo.mp4; depois: desenhar.sh som (segundos, no Mac)
                    ... --tudo --ate 12                                        so os primeiros quadros, para testar esse caminho"""
import modal, os, time
AQUI = os.path.dirname(os.path.realpath(__file__)); PRECO_CPU, PRECO_GB = .0000131, .00000222          # US$ por nucleo e por GiB, por segundo (modal.com/pricing, 24/12/2026)
NUCLEOS, GB = 1.0, 2.0
img = modal.Image.debian_slim(python_version='3.13').apt_install('ffmpeg').pip_install('numpy==2.5.5')
if modal.is_local():
    for a in ('reel.py', 'oficina.py', 'lapis.py', 'formas.py', 'sonoros.py'): img = img.add_local_file(f'{AQUI}/{a}', f'/motor/{a}')
app = modal.App('cenas-desenhadas', image=img); disco = modal.Volume.from_name('cenas-desenhadas', create_if_missing=True)
_m = {}
@app.function(cpu=NUCLEOS, memory=int(GB*1024), timeout=1200, max_containers=60, scaledown_window=2, volumes={'/d': disco})
def desenha(arqs, qs, pasta=''):
    import sys, resource; t0 = time.time()
    if 'r' not in _m:
        os.makedirs('/tmp/p', exist_ok=True); os.chdir('/tmp/p'); sys.path[:0] = ['/motor', '/tmp/p']
        for n, b in arqs.items(): open(n, 'wb').write(b)
        import reel, cenas; reel.C = cenas; reel._fundos(); _m['r'] = reel
    pre = time.time()-t0; o, ts, av = {}, [], []
    for q in qs:
        t = time.time(); i, _, a = _m['r']._desenho(q); ts.append(time.time()-t); av += [(i, x, q) for x in a]; b = open(f'quadros/{q:04d}.png', 'rb').read(); o[q] = b if not pasta else b''
        if pasta: os.makedirs(f'/d/{pasta}', exist_ok=True); open(f'/d/{pasta}/{q:04d}.png', 'wb').write(b)
    if pasta: disco.commit()
    return o, pre, ts, av, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1048576
@app.function(cpu=.25, timeout=120)
def conta(arqs):
    import sys; os.makedirs('/tmp/p', exist_ok=True); os.chdir('/tmp/p'); sys.path[:0] = ['/motor', '/tmp/p']
    for n, b in arqs.items(): open(n, 'wb').write(b)
    import reel; return reel.N
@app.function(cpu=8.0, memory=4096, timeout=900, volumes={'/d': disco})
def monta(pasta, n):
    """confere se todos os quadros chegaram, junta no video mudo e limpa a pasta da nuvem"""
    import sys, shutil; t = time.time(); sys.path.insert(0, '/motor'); from lapis import filme
    disco.reload(); falta = [q for q in range(n) if not os.path.exists(f'/d/{pasta}/{q:04d}.png')]
    if falta: raise RuntimeError(f'faltam {len(falta)} quadros: {falta[:8]}')
    filme(f'/d/{pasta}', '/tmp/m.mp4', 24); b = open('/tmp/m.mp4', 'rb').read(); shutil.rmtree(f'/d/{pasta}'); disco.commit(); return b, time.time()-t
@app.local_entrypoint()
def principal(quadros: str = '', tudo: bool = False, ate: int = 0, lote: int = 10):
    arqs = {n: open(n, 'rb').read() for n in ('falas.json', 'tempos.json', 'cenas.py')}; t0 = time.time(); pasta = ''
    if tudo: n = min(conta.remote(arqs), ate or 10**6); m = max(1, -(-n//lote)); L = [list(range(n))[k::m] for k in range(m)]; pasta = f'v{int(t0)}'
    elif quadros: L = [[int(q) for q in p.split(',')] for p in quadros.split('/')]; os.makedirs('quadros-nuvem', exist_ok=True)
    else: raise SystemExit(__doc__)
    seg = c = feitos = 0; avisos = {}
    for o, pre, ts, av, mem in desenha.map([arqs]*len(L), L, [pasta]*len(L), order_outputs=False):
        for q, b in o.items():
            feitos += 1
            if b: open(f'quadros-nuvem/{q:04d}.png', 'wb').write(b)
        seg += pre+sum(ts); [avisos.setdefault((i, x), []).append(q) for i, x, q in av]
    for (i, x), v in sorted(avisos.items()): print(f'cena {i}: peca cortada {x} nos quadros {min(v)} a {max(v)}')
    c = seg*(NUCLEOS*PRECO_CPU+GB*PRECO_GB); print(f'{feitos} quadros em {len(L)} maquinas, {time.time()-t0:.0f} s de relogio, {seg:.0f} s de maquina')
    if tudo:
        b, s = monta.remote(pasta, n); c += s*(8*PRECO_CPU+4*PRECO_GB); os.makedirs('quadros', exist_ok=True); sai = 'quadros/_mudo.mp4' if not ate else 'quadros/_teste.mp4'; open(sai, 'wb').write(b); print(f'video mudo montado em {s:.0f} s: {sai}, {len(b)/1e6:.1f} MB')
    print(f'total {time.time()-t0:.0f} s, cerca de US$ {c:.4f} (sem contar a partida das maquinas)')
