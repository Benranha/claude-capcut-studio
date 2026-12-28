"""Renderiza no Modal (CPU) os videos do estilo motion, sem ocupar o Mac. Sobe so o index.html: a voz fica no Mac.
Na pasta do video, depois do gerar-motion.mjs:
  modal run <skill>/gerador/nuvem-motion.py --slugs a,b --teste "1.2,3.4"   poucos quadros, em nuvem-teste/<slug>/
  modal run <skill>/gerador/nuvem-motion.py --slugs a,b                      videos inteiros: junta a voz aqui e salva saida/<slug>/<slug>.mp4"""
import modal, os, re, subprocess, time
CPU, GB, FPS = 2.0, 2.0, 30; PRECO = CPU*.0000131+GB*.00000222   # US$ por segundo (modal.com/pricing, 24/12/2026)
img = modal.Image.from_registry('mcr.microsoft.com/playwright/python:v1.49.1-noble').apt_install('ffmpeg', 'fonts-noto-color-emoji').pip_install('playwright==1.49.1')
app = modal.App('reels-motion', image=img)
@app.function(cpu=CPU, memory=int(GB*1024), timeout=900, max_containers=40, scaledown_window=2)
def quadros(html, ts, fotos):
    """desenha os instantes ts; devolve as fotos ou um pedaco de video"""
    from playwright.sync_api import sync_playwright
    import tempfile; t0 = time.time(); d = tempfile.mkdtemp(); open(d+'/i.html', 'w').write(html)
    with sync_playwright() as p:
        b = p.chromium.launch(args=['--force-color-profile=srgb', '--font-render-hinting=none']); g = b.new_page(viewport={'width': 1080, 'height': 1920}); g.goto('file://'+d+'/i.html', wait_until='networkidle')
        g.evaluate('document.fonts.ready'); ok = g.evaluate("document.fonts.check('700 40px Inter') && document.fonts.check('500 40px Inter') && !!window.__timelines.main")
        if not ok: raise RuntimeError('fonte Inter ou animacao nao carregou')
        pre = time.time()-t0; o = []
        for i, t in enumerate(ts):
            g.evaluate('t=>new Promise(r=>{window.__timelines.main.seek(Math.max(t,.001),false);requestAnimationFrame(()=>r())})', t)
            x = g.screenshot(type='png' if fotos else 'jpeg', **({} if fotos else {'quality': 97}))
            if fotos: o.append(x)
            else: open(f'{d}/{i:05d}.jpg', 'wb').write(x)
        b.close()
    if not fotos:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', d+'/%05d.jpg', '-vf', 'scale=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', d+'/p.ts'], check=True); o = open(d+'/p.ts', 'rb').read()
    return o, time.time()-t0, pre
@app.local_entrypoint()
def principal(slugs: str, teste: str = '', lote: int = 75):
    t0 = time.time(); seg = 0; J = []
    for s in slugs.split(','):
        h = open(f'src-{s}/index.html').read(); n = round(float(re.search(r'data-duration="([\d.]+)"', h).group(1))*FPS)
        if teste: J.append((s, 0, h, [float(x) for x in teste.split(',')]))
        else: J += [(s, k, h, [q/FPS for q in range(k, min(n, k+lote))]) for k in range(0, n, lote)]
    P = {}
    for (s, k, _, ts), (o, dt, pre) in zip(J, quadros.map([j[2] for j in J], [j[3] for j in J], [bool(teste)]*len(J))):
        seg += dt; P.setdefault(s, []).append(o); print(s, k, f'{len(ts)} quadros, {dt:.1f} s de maquina, {pre:.1f} s para abrir')
        if teste:
            os.makedirs(f'nuvem-teste/{s}', exist_ok=True); [open(f'nuvem-teste/{s}/{i:02d}.png', 'wb').write(x) for i, x in enumerate(o)]
    if not teste:
        for s, l in P.items():
            os.makedirs(f'saida/{s}', exist_ok=True); m = f'saida/{s}/_mudo.ts'; open(m, 'wb').write(b''.join(l))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-fflags', '+genpts', '-r', str(FPS), '-i', m, '-i', f'src-{s}/voz.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'saida/{s}/{s}.mp4'], check=True); os.remove(m)
    print(f'total {time.time()-t0:.0f} s de relogio, {seg:.0f} s de maquina, cerca de US$ {seg*PRECO:.4f} (sem contar a partida das maquinas)')
