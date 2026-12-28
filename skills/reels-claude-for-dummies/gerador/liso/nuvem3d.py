"""Desenha o Reel 3D liso (three.js) no Modal. Na pasta do video: modal run motor3d/nuvem3d.py --quadros 10,60  |  --tudo   (precisa de tempos.json; a voz nao sobe)"""
import modal, os, time, base64
AQ = os.path.dirname(os.path.realpath(__file__)); ARQ = tuple(f for f in os.listdir(AQ) if f.endswith(('.js', '.html', '.woff2', '.jpg', '.png')))
img = (modal.Image.debian_slim(python_version='3.13').apt_install('ffmpeg', 'curl').pip_install('playwright').run_commands('playwright install --with-deps chromium',
  'mkdir -p /site /t && cd /t && curl -sL https://registry.npmjs.org/three/-/three-0.170.0.tgz | tar xz && cp package/build/three.module.js /site/ && cp package/examples/jsm/geometries/RoundedBoxGeometry.js /site/',
  'cd /t && rm -rf package && curl -sL https://registry.npmjs.org/@fontsource/inter/-/inter-5.1.0.tgz | tar xz && cp package/files/inter-latin-800-normal.woff2 /site/i800.woff2 && cp package/files/inter-latin-600-normal.woff2 /site/i600.woff2'))
app = modal.App('reel-3d-liso', image=img); disco = modal.Volume.from_name('reel-3d-liso', create_if_missing=True); _m = {}
def abre(arqs):
    if 'p' in _m: return _m['p']
    import subprocess; from playwright.sync_api import sync_playwright
    for n, b in arqs.items(): open('/site/'+n, 'wb').write(b)
    subprocess.Popen(['python', '-m', 'http.server', '8123', '-d', '/site'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1); erros = []
    b = sync_playwright().start().chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']); p = b.new_page(); p.set_default_timeout(240000)
    p.on('pageerror', lambda e: erros.append(str(e))); p.on('console', lambda m: m.type == 'error' and erros.append(m.text)); p.goto('http://localhost:8123/index.html')
    for _ in range(240):
        if p.evaluate('window.pronto||0'): break
        if any('favicon' not in e and '404' not in e for e in erros): raise RuntimeError(' | '.join(erros)[:1500])
        time.sleep(.5)
    else: raise RuntimeError('pagina nao abriu: '+' | '.join(erros)[:1500])
    _m['p'] = p; return p
@app.function(cpu=2.0, memory=3072, timeout=1500, max_containers=60, scaledown_window=2, volumes={'/d': disco})
def desenha(arqs, qs, pasta='', limpo=False):
    from concurrent.futures import ThreadPoolExecutor                    # o navegador vive numa linha separada, para a maquina poder receber outro lote
    if 'x' not in _m: _m['x'] = ThreadPoolExecutor(1)
    return _m['x'].submit(_lote, arqs, qs, pasta, limpo).result()
def _lote(arqs, qs, pasta, limpo):
    t0 = time.time(); p = abre(arqs); o = {}
    for q in qs:
        b = base64.b64decode(p.evaluate(f'window.quadro({q},{int(limpo)})'))
        if pasta: os.makedirs(f'/d/{pasta}', exist_ok=True); open(f'/d/{pasta}/{q:05d}.png', 'wb').write(b); o[q] = b''
        else: o[q] = b
    if pasta: disco.commit()
    return o, time.time()-t0
@app.function(cpu=8.0, memory=4096, timeout=900, volumes={'/d': disco})
def monta(pasta, n):
    import subprocess, shutil; disco.reload(); f = [q for q in range(n) if not os.path.exists(f'/d/{pasta}/{q:05d}.png')]
    if f: raise RuntimeError(f'faltam {len(f)} quadros')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '30', '-i', f'/d/{pasta}/%05d.png', '-c:v', 'libx264', '-crf', '16', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '/tmp/m.mp4'], check=True)
    b = open('/tmp/m.mp4', 'rb').read(); shutil.rmtree(f'/d/{pasta}'); disco.commit(); return b
@app.local_entrypoint()
def principal(quadros: str = '', tudo: bool = False, lote: int = 26, limpo: bool = False):
    import json; arqs = {n: open(f'{AQ}/{n}', 'rb').read() for n in ARQ}; arqs['tempos.json'] = open('tempos.json', 'rb').read(); t0 = time.time(); n = round(json.loads(arqs['tempos.json'])['total']*30)
    if tudo: m = -(-n//lote); L = [list(range(n))[k::m] for k in range(m)]; pasta = f'v{time.time_ns()}-{os.getpid()}-{os.path.basename(os.getcwd())}'
    else: qs = [int(q) for q in quadros.split(',')]; m = -(-len(qs)//6); L = [qs[k::m] for k in range(m)]; pasta = ''
    os.makedirs('quadros', exist_ok=True); s = k = 0
    for o, d in desenha.map([arqs]*len(L), L, [pasta]*len(L), [limpo]*len(L), order_outputs=False):
        s += d; k += len(o); [open(f'quadros/{q:05d}.png', 'wb').write(b) for q, b in o.items() if b]
    print(f'{k} de {n} quadros, {time.time()-t0:.0f} s de relogio, {s:.0f} s de maquina, {s/k:.1f} s por quadro, US$ {s*(2*.0000131+3*.00000222):.3f}')
    if tudo: open('mudo.mp4', 'wb').write(monta.remote(pasta, n)); print('mudo.mp4 pronto')
