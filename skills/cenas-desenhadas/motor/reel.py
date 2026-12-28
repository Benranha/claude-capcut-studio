"""Monta um Reel 1080x1920 desenhado: titulo, cena 3D, legenda, voz e sons. Roda na pasta do video, que tem falas.json, tempos.json (do narrar.py) e cenas.py.
  prova [0.5 3.9 ...]  desenha so alguns quadros (cena.fracao) e avisa o que foi cortado -> saida/prova.png
  tudo                 desenha tudo e entrega saida/<slug>.mp4, legendas.srt e folha.png
  continua             segue um 'tudo' que foi interrompido, sem refazer os quadros prontos
  trecho A B           refaz so as cenas A ate B (contando de 0) e remonta o video
  som                  remonta so o audio"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from oficina import *
import json, re, time, unicodedata
from itertools import combinations
QPS, Y0, HC = 24, 445, 850                                   # a cena ocupa de y=445 a y=1295; titulo em cima, legenda em 1326-1428, resto livre para o Instagram
if not os.path.exists('tempos.json'): raise SystemExit('Rode o narrar.py nesta pasta antes: falta tempos.json')
SLUG, TE = next(iter(json.load(open('tempos.json')).items())); FALAS = json.load(open('falas.json'))[SLUG]
if [len(f.split()) for f in FALAS] != [len(t) for t in TE]: raise SystemExit('falas.json mudou depois da narracao: rode o narrar.py de novo')
_l = lambda s: re.sub(r'\W', '', unicodedata.normalize('NFC', s)).lower(); S = [0.]
for t in TE: S.append(S[-1]+t[-1][1]+.24)
S[-1] += 1.3; N = math.ceil(S[-1]*QPS); QI = [round(s*QPS) for s in S]; QI[-1] = N       # QI[i] = quadro em que a cena i comeca
def w(i, palavra, k=0):
    """quadro em que a voz diz a palavra na cena i (k = 1 para a segunda vez)"""
    a = [a for a, _, t in TE[i] if _l(t) == _l(palavra)]
    if len(a) <= k: raise SystemExit(f'cena {i}: a fala nao tem "{palavra}" ({k+1}a vez): {FALAS[i]}')
    return round((S[i]+a[k])*QPS)
def _legendas():
    o = []
    for i, t in enumerate(TE):
        fr = [[]]
        for a, _, p in t:
            fr[-1].append((a, p))
            if p[-1] in ',.:;!?': fr.append([])
        for g in filter(None, fr):
            tam = lambda x: len(' '.join(p for _, p in x)); k = min(len(g), math.ceil(tam(g)/25)); op = [[g[a:b] for a, b in zip((0,)+c, c+(len(g),))] for c in combinations(range(1, len(g)), k-1)]; o += [(round((S[i]+x[0][0])*QPS), ' '.join(p for _, p in x)) for x in min(op, key=lambda s: max(map(tam, s)))]
    return [(max(0, q-2) if k else 0, confere(re.sub(r'[,.:;"“”]', '', p).upper())) for k, (q, p) in enumerate(o)]
LEG = _legendas()
# ---------------------------------------------------------------- movimento
def mola(q, c): return 0 if q < c else 1-math.exp(-(q-c)*.42)*math.cos((q-c)*.62)          # entra com balanco: 0 antes de c, passa de 1 e assenta
def pula(q, c, a=.05, n=20): return a*abs(math.sin((q-c)/5*math.pi/2)) if c <= q < c+n else 0
def cena(L, cam, extra=None, depois=None): return dict(L=L, cam=cam, extra=extra, depois=depois)     # extra(f, c) desenha por cima; depois(im, c) mexe na imagem pronta
def mistura(A, B, t): return tuple(a*(1-t)+b*t for a, b in zip(A, B))                       # camera de A para B, t de 0 a 1
CAM_MESA = (V3(.20, 1.32, -2.12), V3(-.185, .47, 0)); CAM_PERTO = (V3(-.30, 1.24, -2.02), V3(-.37, .40, -.02)); CAM_BALAO = (V3(.20, 1.50, -2.42), V3(-.16, .615, 0)); CAM_ALTA = (V3(.45, 1.20, -2.55), V3(.02, .47, -.05)); CAM_CHAO = (V3(.05, .88, -2.05), V3(-.03, .24, 0)); CAM_CARTAO = (V3(.10, .92, -1.88), V3(0, .515, .05))
# ---------------------------------------------------------------- pecas prontas
def escrito(linhas, face=0, borrado=0):
    """letra pintada na peca, em perspectiva: pinta=escrito([(texto, x, y, altura, cor, centralizado)]) em metros. face 0 = frente, 4 = cima; borrado=1 esconde o texto"""
    tr = []
    for txt, x, y, alt, c_, ce in linhas:
        x -= larg(confere(txt), alt)/2 if ce else 0
        for c in txt:
            b = AC.get(c, c); l = LG.get(b[0], 1)*.66*alt
            for p in ([] if c == ' ' else LETRA[b[0]]+(ACENTO[b[1]] if len(b) > 1 else [])): P = np.array([(x+u*l, y+v*alt) for u, v in p]); P = curva(P*1000, 5)[:, :2]/1000 if len(P) > 2 else P; tr.append((P, alt*.075, c_))
            x += (.30 if c == ' ' else LG.get(b[0], 1)*.66+.19)*alt
    def pinta(q, f_):
        o = []; fc = np.abs(q[..., 2]-face) < .5; U, V_ = q[..., 0], q[..., 1]
        for P, r, c_ in tr:
            g = r*(16 if borrado else 2); cx = fc & (U > P[:, 0].min()-g) & (U < P[:, 0].max()+g) & (V_ > P[:, 1].min()-g) & (V_ < P[:, 1].max()+g)
            if not cx.any(): continue
            u, v = U[cx], V_[cx]; d = np.full(u.shape, 9.)
            for (ax, ay), (bx, by) in zip(P[:-1], P[1:]): dx, dy = bx-ax, by-ay; t = np.clip(((u-ax)*dx+(v-ay)*dy)/max(1e-12, dx*dx+dy*dy), 0, 1); d = np.minimum(d, np.hypot(u-ax-t*dx, v-ay-t*dy))
            m = np.zeros(U.shape, F); m[cx] = .17*np.exp(-(d/(r*7))**2) if borrado else np.clip((r-d)/.0012+.5, 0, 1); o.append((m, c_))
        return o
    return pinta
TAMPO = .505                                                  # altura em que os papeis pousam na mesa_posta
def mesa_posta(lampada=1, xicara=1): return mesa(1.12, .72, .50)+(leva(luminaria(), (-.42, .50, .22), e=1.1) if lampada else [])+(leva(caneca('azul'), (.47, .50, .16), rot('y', -30), 1.25) if xicara else [])
def bot(humor='feliz', x=.07, y=.50, z=.19, vira=0, tomba=0, e=1.45): return leva(robo(humor), (x, y, z), rot('y', vira)@rot('z', tomba), e)       # y=.50 em cima da mesa, y=0 no chao
def papel(x, y, z, R=I3, destaque=0, barriga=.004): return folha((x, y, z), R=R, curva_=barriga, cor_='laranja' if destaque else 'papel', destaque='papel' if destaque else None)
def voa(q, c, onde, giro=0, destaque=0):
    """papel que chega voando e pousa em onde=(x, y, z) no quadro c; use sempre L += voa(...)"""
    x, y, z = onde
    if q < c-12: return []
    if q < c: e = 1-(1-(q-c+12)/12)**2.2; s = 1-e; return [papel(x+.5*s, y+.55*s+.10*math.sin(math.pi*e), z-.3*s, rot('y', giro+50*s)@rot('x', -38*s)@rot('z', -22*s), destaque, .004+.05*s)]
    return [papel(x, y+.012*math.sin(max(0, 1-(q-c)/5)*math.pi), z, rot('y', giro), destaque)]
def cai(q, c, de, para=(-.79, -.36), giro=0, destaque=1):
    """papel que esta em de=(x, y, z), na beirada esquerda, escorrega no quadro c e pousa no chao em para=(x, z), 30 quadros depois"""
    x, y, z = de; t = min(1, (q-c)/30)
    if t <= 0: return [papel(x, y, z, rot('y', giro), destaque)]
    if t < .2: u = t/.2; return [papel(x-.07*u, y-.06*u*u, z, rot('y', giro)@rot('z', 62*u**1.6), destaque, .004+.03*u)]
    u = (t-.2)/.8; s = 1-u; return [papel(x-.07+(para[0]-x+.07)*sv(u)+.06*math.sin(u*9)*s, (y-.06)*(1-u**1.55)+.004, z+(para[1]-z)*u, rot('y', giro+16*u)@rot('z', 62*s*math.cos(u*8.5))@rot('x', 18*s*math.sin(u*7)), destaque, .006+.03*s)]
def placa(txt, c_='amarelo', t=(.32, .04, .22), tinta='grafite'): a = min(t[2]*.27, t[0]*.86/larg(txt)); return [caixa((0, t[1]/2, 0), t, c_, pinta=escrito([(txt, 0, -a/2, a, tinta, 1)], 4))]      # bloco deitado com nome em cima
def cartaz(linhas, t=(.50, .38), c_='papel', tinta='grafite', borrado=0):
    """cartao em pe, base em y=0. linhas = textos ou (texto, cor). borrado=1 para o item prometido"""
    ls = [(l, tinta) if isinstance(l, str) else l for l in linhas]; a = min(t[1]*.80/(len(ls)*1.75-.75), t[0]*.86/max(larg(l) for l, _ in ls)); topo = (len(ls)*1.75-.75)*a/2; return [caixa((0, t[1]/2, 0), (*t, .02), c_, pinta=escrito([(l, 0, topo-a-k*1.75*a, a, k_, 1) for k, (l, k_) in enumerate(ls)], 0, borrado))]
def duvida(f, c, x=.10, y=1.03, z=.19, q=0): X, Y, d = c.ver((x, y, z)); letras(f, '?', X+4*math.sin(q*.2), Y+6, 151/d, '#D86439', .17)     # interrogacao em cima do robo
def balao_fala(f, txt, e=1., riscado=0.):
    """fala da pessoa no alto da cena (use CAM_BALAO); riscado de 0 a 1 passa o risco laranja"""
    if e < .1: return
    X, Y, a = 540, 105, min(50, 720/larg(confere(txt))); m = larg(txt, a)/2+60; cs = [(sx*(m-28)+28*math.cos(g), sy*36+28*math.sin(g)) for sx, sy, s in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)) for g in np.radians(np.linspace(s, s+90, 7))]
    for Q in ([(m-150, 55), (m-70, 55), (m-50, 112)], cs): f._por(f.area([(X+x*e, Y+y*e) for x, y in Q], False), '#2A241D')
    letras(f, txt, X, Y+a*.44*e, a*e, '#FFFBF2', .15)
    if riscado > 0: f.traco([(X-m+25, Y+8), (X-m+25+(2*m-50)*riscado, Y-4)], 13, '#D86439', 1, 'pincel', .5, afina=False)
def cena_resposta(q, i, linhas):
    """fundo laranja, robo segurando o cartao para print. linhas = [(texto, quadro em que aparece, cor)]"""
    a = min(.070, .98/max(larg(confere(t)) for t, _, _ in linhas), .58/(len(linhas)*1.75-.75)); topo = (len(linhas)*1.75-.75)*a/2; ls = [(t, 0, topo-a-k*1.75*a, a, c_, 1) for k, (t, c, c_) in enumerate(linhas) if q >= c-1]
    return cena(leva([caixa((0, .36, 0), (1.12, .68, .025), 'papel', pinta=escrito(ls))], e=.86+.14*mola(q, QI[i]))+[caixa((0, .30, .22), (.4, .60, .2), 'grafite')]+bot('feliz', 0, .60+sum(pula(q, c, .03, 10) for _, c, _ in linhas), .22, 8*math.sin((q-QI[i])*.09)), CAM_CARTAO)
def cena_final(q, i, palavra, sub, q_palavra, q_sub):
    """COMENTA + palavra em bloco + o que a pessoa recebe"""
    L = bot('feliz', -.40, pula(q, q_palavra, .07, 30), .05, -12)
    if q >= q_palavra-3: a = min(.17, .60/larg(confere(palavra))); L += leva([caixa((0, .17, 0), (.72, .34, .06), 'laranja', pinta=escrito([(palavra, 0, -a/2, a, 'papel', 1)]))], (.22, 0, -.06), rot('y', 5), .7+.3*mola(q, q_palavra-3))
    def extra(f, c):
        letras(f, 'COMENTA', 540, 190, 104, '#2A241D', .15)
        if q >= q_sub-12: letras(f, confere(sub), 540, 772, min(46, 860/larg(sub)), '#2A241D', .15)
    return cena(L, CAM_CHAO, extra)
# ---------------------------------------------------------------- montagem
C = None
def _fundos():
    os.makedirs('quadros', exist_ok=True); os.makedirs('saida', exist_ok=True); t1, t2 = map(confere, C.TITULO); marca = confere(getattr(C, 'MARCA', 'CLAUDE FOR DUMMIES')); fd = C.FUNDO
    if len(fd) != len(TE) or len(C.CENAS) != len(TE): raise SystemExit(f'{len(TE)} falas, {len(C.CENAS)} cenas, {len(fd)} fundos: precisam ser iguais')
    for nome, c1_, c2_, c3_ in (('bege', '#2A241D', '#D86439', '#D86439'), ('laranja', '#FFFBF2', '#2A241D', '#FFFBF2')):
        f = Folha(1080, 1920, papel=hx(nome), S=2, semente=2); letras(f, t1, 540, 262, min(92, 890/larg(t1)), c1_); letras(f, t2, 540, 392, min(78, 890/larg(t2)), c2_); letras(f, marca, 540, 1500, 26, c3_, .13); base = f.img.copy(); np.save(f'quadros/_{nome}.npy', f.final().astype(F))
        for i, (q, t) in enumerate(LEG):
            if fd[max(k for k in range(len(TE)) if QI[k]-2 <= q)] != nome: continue
            f.img[:] = base; a = min(46, 880/larg(t)); l = larg(t, a)/2+44; x0, x1, y0, y1, r = 540-l, 540+l, 1326, 1428, 20; P = [(x+r*math.cos(g), y+r*math.sin(g)) for x, y, s in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)) for g in np.radians(np.linspace(s, s+90, 7))]; f._por(f.area(P, False), '#2A241D'); letras(f, t, 540, 1400, a, '#FFFBF2', .15); np.save(f'quadros/_leg{i}.npy', f.final()[1300:1450].astype(F))
def _desenho(q):
    i = max(k for k in range(len(TE)) if QI[k] <= q); d = C.CENAS[i](q, i); base = np.load(f'quadros/_{C.FUNDO[i]}.npy'); f = Folha(1080, HC, papel=hx(C.FUNDO[i]), S=2, semente=700+q//2); f.img[:] = np.repeat(np.repeat(base[Y0:Y0+HC], 2, 0), 2, 1)
    c = Cam3(d['cam'][0]+V3(.03*math.sin(q*.015), 0, 0), d['cam'][1], 1370, (540, HC/2+6)); Z = desenha(f, c, d['L']) < 1e8; av = [n for n, m in (('EM CIMA', Z[:3]), ('EMBAIXO', Z[-3:]), ('na esquerda', Z[:, :3]), ('na direita', Z[:, -3:])) if m.any()]
    if d['extra']: d['extra'](f, c)
    im = base.copy(); im[Y0:Y0+HC] = f.final()
    if d['depois']: d['depois'](im, c)
    k = max(j for j, (a, _) in enumerate(LEG) if a <= q); k = max(k, next(j for j, (a, _) in enumerate(LEG) if a >= QI[i]-2)); k = min(k, max(j for j, (a, _) in enumerate(LEG) if a < QI[i+1]-2)); im[1300:1450] = np.load(f'quadros/_leg{k}.npy'); salvar_png(im, f'quadros/{q:04d}.png'); return i, q, av
def _inteiro(q):
    a = f'quadros/{q:04d}.png'                               # quadro cortado no meio da gravacao nao conta
    return os.path.exists(a) and open(a, 'rb').read()[-8:-4] == b'IEND'
def _faz(qs):
    from multiprocessing import get_context
    t = time.time(); ruim = {}
    with get_context('fork').Pool(max(2, (os.cpu_count() or 4)-2)) as p:
        for i, q, av in p.imap_unordered(_desenho, qs, chunksize=1):
            for a in av: ruim.setdefault((i, a), []).append(q)
    for (i, a), v in sorted(ruim.items()): print(f'cena {i}: peca cortada {a} nos quadros {min(v)} a {max(v)}'+(' <- corrija a camera' if a.isupper() else ' (tudo bem se for de proposito)'))
    print(f'{len(qs)} quadros em {time.time()-t:.0f} s')
def _som():
    import sonoros as z; z.comeca(N, QPS); r = np.random.default_rng(4); eixo = lambda n: np.arange(n)/z.SR
    def folhear(d, a, b): n = int(d*z.SR); t = np.arange(n)/n; return z.norm(z.filtra(r.normal(size=n), a, b)*np.sin(math.pi*t)**1.4*(1+.6*np.sin(t*70+r.uniform(0, 6))))
    def toque(): t = eixo(int(.12*z.SR)); return z.norm(np.sin(2*np.pi*150*t)*np.exp(-t*48)+.5*z.norm(z.filtra(r.normal(size=len(t)), 700, 3800))*np.exp(-t*70))
    def nota(f_, d): t = eixo(int(d*z.SR)); return (np.sin(2*np.pi*f_*t)+.35*np.sin(4*np.pi*f_*t)*np.exp(-t*6))*np.exp(-t*4.2)*np.minimum(1, t*250)
    def toca(nome, q, v=1.):
        if nome == 'papel': z.poe(folhear(.4, 900, 5200), q-10, .10*v); z.poe(toque(), q, .20*v)
        elif nome == 'toque': z.poe(toque(), q, .26*v)
        elif nome == 'desliza': z.poe(folhear(.5, 500, 3500), q, .14*v)
        elif nome == 'cai': z.poe(folhear(1.1, 700, 3600), q, .12*v, 200); z.poe(toque(), q+30, .14*v, 160)
        elif nome == 'triste': z.poe(nota(311, .5), q, .08*v); z.poe(nota(233, .8), q+7, .08*v)
        elif nome == 'alegre': [z.poe(nota(n, .85), q+k*3, .075*v) for k, n in enumerate((523, 659, 784))]
        else: raise SystemExit(f'som desconhecido: {nome}. Use papel, toque, desliza, cai, triste ou alegre')
    for q in QI[1:-1]: z.poe(folhear(.32, 500, 3200), q-4, .10)
    for s in getattr(C, 'SONS', []): toca(*s)
    for i in range(len(TE)): v = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'audio/{SLUG}-{i}.mp3', '-f', 's16le', '-ac', '1', '-ar', str(z.SR), '-'], capture_output=True, check=True).stdout, '<i2')/32768.; j = int(S[i]*z.SR); v = v[:len(z.som)-j]; z.som[j:j+len(v)] += v[:, None]*1.5
    sai = f'saida/{SLUG}.mp4'; z.fecha('quadros/_mudo.mp4', 'quadros/_cru.mp4'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'quadros/_cru.mp4', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', sai], check=True)
    h = lambda q: (lambda m: f'{m//3600000:02d}:{m//60000%60:02d}:{m//1000%60:02d},{m%1000:03d}')(round(q/QPS*1000)); open('saida/legendas.srt', 'w').write('\n'.join(f'{k+1}\n{h(q)} --> {h(LEG[k+1][0] if k+1 < len(LEG) else N)}\n{t}\n' for k, (q, t) in enumerate(LEG)))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', sai, '-vf', f'select=not(mod(n\\,{math.ceil(N/24)})),scale=300:-1,tile=8x3:padding=6', '-frames:v', '1', 'saida/folha.png'], check=True); print('pronto:', os.path.abspath(sai), subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,nb_frames,duration', '-of', 'csv=p=0', sai], capture_output=True, text=True).stdout.replace('\n', '  '))
def principal(ar):
    global C; sys.path.insert(0, os.getcwd()); import cenas; C = cenas; modo = ar[0] if ar else 'prova'
    if modo not in ('prova', 'tudo', 'continua', 'trecho', 'som'): raise SystemExit(__doc__)
    print(f'{SLUG}: {N/QPS:.1f} s, {N} quadros, cenas comecam em {QI[:-1]}')
    if modo == 'som': return _som()
    _fundos()
    if modo == 'prova':
        P = [a.split('.') for a in ar[1:]] or [(i, f) for i in range(len(TE)) for f in ('1', '5', '95')]; qs = sorted({min(QI[int(i)+1]-1, QI[int(i)]+round(float('.'+f)*(QI[int(i)+1]-QI[int(i)]))) for i, f in P}); _faz(qs); col = min(6, len(qs)); en = sum((['-i', f'quadros/{q:04d}.png'] for q in qs), []); n = len(qs)
        lay = '|'.join(f'{k%col*408}_{k//col*719}' for k in range(n)); fl = ''.join(f'[{k}]scale=400:711[v{k}];' for k in range(n))+''.join(f'[v{k}]' for k in range(n))+(f'xstack=inputs={n}:layout={lay}:fill=black' if n > 1 else 'copy'); subprocess.run(['ffmpeg', '-y', '-v', 'error', *en, '-filter_complex', fl, '-frames:v', '1', 'saida/prova.png'], check=True); print('olhe:', os.path.abspath('saida/prova.png'), 'quadros', qs); return
    if modo == 'tudo': [os.remove('quadros/'+a) for a in os.listdir('quadros') if re.fullmatch(r'\d{4}\.png', a)]; qs = range(N)
    elif modo == 'continua': qs = [q for q in range(N) if not _inteiro(q)]
    else: a, b = int(ar[1]), int(ar[2]); qs = range(QI[a], QI[b+1])
    _faz(qs); falta = [q for q in range(N) if not os.path.exists(f'quadros/{q:04d}.png')]
    if falta: raise SystemExit(f'faltam {len(falta)} quadros: rode "tudo"')
    filme('quadros', 'quadros/_mudo.mp4', QPS); _som()
if __name__ == '__main__': import reel; reel.principal(sys.argv[1:])
