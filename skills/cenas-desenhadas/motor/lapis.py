"""Meu lapis: motor de desenho feito do zero, so com contas (numpy). Sem app, sem IA de imagem.
Cada traco e uma linha com pressao que deixa grafite no grao do papel. Coordenadas em pontos da folha, y para baixo."""
import numpy as np, zlib, struct, math, subprocess, os
F = np.float32
def cor(h):
    if not isinstance(h, str): return np.array(h, F)
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)], F)

def ruido(h, w, celula, rng, oitavas=3):
    """ruido suave: grades de numeros sorteados, ampliadas e somadas"""
    tot = np.zeros((h, w), F); peso = 1; soma = 0
    for _ in range(oitavas):
        c = max(1.0, celula); gh, gw = int(h/c)+3, int(w/c)+3; g = rng.random((gh, gw)).astype(F)
        y = np.arange(h, dtype=F)/c; x = np.arange(w, dtype=F)/c; yi = y.astype(int); xi = x.astype(int)
        fy = y-yi; fx = x-xi; fy = (fy*fy*(3-2*fy))[:, None]; fx = (fx*fx*(3-2*fx))[None]
        a = g[yi][:, xi]; b = g[yi][:, xi+1]; d = g[yi+1][:, xi]; e = g[yi+1][:, xi+1]
        tot += peso*((a*(1-fx)+b*fx)*(1-fy)+(d*(1-fx)+e*fx)*fy); soma += peso; peso *= .5; celula /= 2
    return tot/soma
def borrar(m, r):
    """media movel feita duas vezes: borrao suave"""
    r = int(r)
    if r < 1: return m
    for _ in range(2):
        for ax in (0, 1):
            p = np.pad(m, [(r+1, r) if a == ax else (0, 0) for a in (0, 1)], mode='edge'); c = np.cumsum(p, ax, dtype=np.float64)
            n = m.shape[ax]; m = ((np.take(c, range(2*r+1, 2*r+1+n), ax)-np.take(c, range(0, n), ax))/(2*r+1)).astype(F)
    return m

def curva(pts, passo=5.0, fechada=False):
    """curva suave que passa por todos os pontos (Catmull-Rom); aceita (x, y) ou (x, y, pressao)"""
    p = np.array([(*q, 1.0) if len(q) == 2 else q for q in pts], float)
    if len(p) == 2 and not fechada: ext = np.vstack([p[0], p, p[-1]])
    elif fechada: ext = np.vstack([p[-1], p, p[0], p[1]])
    else: ext = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); ext[[0, -1], 2] = p[[0, -1], 2]
    saida = []
    for i in range(1, len(ext)-2):
        a, b, c, d = ext[i-1:i+3]; n = max(2, int(np.hypot(*(c-b)[:2])/passo)+1); t = np.linspace(0, 1, n, endpoint=False)[:, None]
        saida.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    if not fechada: saida.append(ext[-2][None])
    return np.vstack(saida)
def elipse(cx, cy, rx, ry, rot=0, a0=0, a1=360, n=28):
    a = np.radians(np.linspace(a0, a1, n, endpoint=(a1-a0) % 360 != 0)); x, y = rx*np.cos(a), ry*np.sin(a); r = math.radians(rot)
    return [(cx+u*math.cos(r)-v*math.sin(r), cy+u*math.sin(r)+v*math.cos(r)) for u, v in zip(x, y)]

_papeis = {}
class Folha:
    def __init__(s, larg, alt, papel='#F6EFE0', S=2, semente=1):
        s.L, s.A, s.S = larg, alt, S; s.w, s.h = larg*S, alt*S
        if (s.w, s.h) not in _papeis:                      # o papel e sempre o mesmo, so a mao muda de quadro para quadro
            fixo = np.random.default_rng(99); g = ruido(s.h, s.w, 1.5*S, fixo, 2); _papeis[s.w, s.h] = (np.clip((g-.2)/.6, 0, 1), ruido(s.h+70*S, s.w+70*S, 90*S, fixo, 4))
        s.grao, s.nuvemG = _papeis[s.w, s.h]; s.nuvem = s.nuvemG[:s.h, :s.w]; s.n = 0
        s.papel = cor(papel); s.img = np.ones((s.h, s.w, 3), F)*s.papel*(1-.035*(s.grao[..., None]-.5)-.03*(s.nuvem[..., None]-.5))
        s.mao = np.random.default_rng(semente); s.dentro = None            # a mao treme; "dentro" e a mascara que segura o lapis
    def janela(s, x, y, larg, alt):
        """pedaco da mesma folha, para desenhar rapido so onde o personagem esta. Coordenadas locais: subtraia (x, y) devolvido."""
        x, y = int(max(0, min(x, s.L-20))), int(max(0, min(y, s.A-20))); X, Y = min(s.L, x+int(larg)), min(s.A, y+int(alt)); j = object.__new__(Folha); S = s.S
        j.L, j.A, j.S, j.w, j.h = X-x, Y-y, S, (X-x)*S, (Y-y)*S; c = (slice(y*S, Y*S), slice(x*S, X*S)); j.img, j.grao, j.nuvem = s.img[c], s.grao[c], s.nuvem[c]
        j.nuvemG = s.nuvemG[y*S:(Y+70)*S, x*S:(X+70)*S]; j.n = 0; j.papel, j.mao, j.dentro = s.papel, s.mao, None; return j, x, y
    # ---- mascara de area
    def area(s, pts, suave=True):
        p = curva(pts, 4, True)[:, :2]*s.S if suave else np.array([q[:2] for q in pts], float)*s.S; q = np.roll(p, -1, 0); SUB = 4
        m = np.zeros((s.h*1, s.w+2), np.float64)
        for (x0, y0), (x1, y1) in zip(p, q):
            if y0 == y1: continue
            d = 1 if y1 > y0 else -1
            if d < 0: x0, y0, x1, y1 = x1, y1, x0, y0
            k = np.arange(max(0, math.ceil(y0*SUB-.5)), min(s.h*SUB, math.ceil(y1*SUB-.5)))
            if not len(k): continue
            x = np.clip(x0+(x1-x0)*(((k+.5)/SUB)-y0)/(y1-y0), 0, s.w); xi = x.astype(int); f = x-xi
            np.add.at(m, (k//SUB, xi), d*(1-f)/SUB); np.add.at(m, (k//SUB, xi+1), d*f/SUB)
        return np.clip(np.abs(np.cumsum(m, 1)[:, :s.w]), 0, 1).astype(F)
    # ---- traco
    def traco(s, pts, larg=2.2, tinta='#2B2623', forca=.8, tipo='lapis', tremor=.6, afina=True, reto=False):
        """tipos: lapis (pega no grao), nanquim (cheio), giz (muito grao), pincel (cheio e mole)"""
        p = curva(pts, 6) if not reto else curva([pts[0], pts[-1]], 14); n = len(p)
        if tremor:
            t = s.mao.normal(0, tremor, (n//9+3, 2)); i = np.arange(n)/9; j = i.astype(int); f = (i-j)[:, None]; p[:, :2] += t[j]*(1-f)+t[j+1]*f
        pr = p[:, 2]*(1+.10*np.sin(np.arange(n)*.21+s.mao.random()*6))
        if afina: u = np.linspace(0, 1, n); pr = pr*np.clip(np.minimum(u, 1-u)*7+.28, 0, 1)
        xy = p[:, :2]*s.S; r = np.maximum(.35, larg*s.S/2*(.45+.55*pr)); mg = r.max()+2
        X0, Y0 = np.maximum(0, np.floor(xy.min(0)-mg)).astype(int); X1, Y1 = np.minimum([s.w, s.h], np.ceil(xy.max(0)+mg)).astype(int)
        if X1 <= X0 or Y1 <= Y0: return
        cob = np.zeros((Y1-Y0, X1-X0), F)
        for k in range(n-1):
            a, b = xy[k]-(X0, Y0), xy[k+1]-(X0, Y0); R = max(r[k], r[k+1])+1.5
            xa, xb = int(max(0, min(a[0], b[0])-R)), int(min(X1-X0, max(a[0], b[0])+R+1)); ya, yb = int(max(0, min(a[1], b[1])-R)), int(min(Y1-Y0, max(a[1], b[1])+R+1))
            if xb <= xa or yb <= ya: continue
            gx = np.arange(xa, xb, dtype=F)[None]+.5; gy = np.arange(ya, yb, dtype=F)[:, None]+.5; d = b-a; q = float(d@d) or 1e-6
            t = np.clip(((gx-a[0])*d[0]+(gy-a[1])*d[1])/q, 0, 1); dist = np.sqrt((gx-a[0]-t*d[0])**2+(gy-a[1]-t*d[1])**2)
            c = np.clip(r[k]+(r[k+1]-r[k])*t-dist+.5, 0, 1)*(pr[k]+(pr[k+1]-pr[k])*t if tipo in ('lapis', 'giz') else 1)
            v = cob[ya:yb, xa:xb]; np.maximum(v, c, out=v)
        g = s.grao[Y0:Y1, X0:X1]
        if tipo == 'lapis': a = np.clip(cob*forca*1.75-g*.95, 0, 1)*.92+cob*forca*.10
        elif tipo == 'giz': a = np.clip((cob*forca*1.5-g)*2.6, 0, 1)
        else: a = cob*forca
        s._por(a, tinta, (Y0, Y1, X0, X1))
    def _por(s, a, tinta, cx=None, modo='normal'):
        Y0, Y1, X0, X1 = cx or (0, s.h, 0, s.w)
        if s.dentro is not None: a = a*s.dentro[Y0:Y1, X0:X1]
        a = np.clip(a, 0, 1)[..., None]; v = s.img[Y0:Y1, X0:X1]; c = cor(tinta)
        v[:] = v*(1-a*(1-c)) if modo == 'multiplica' else v*(1-a)+c*a
    # ---- pintura
    def aguada(s, m, tinta, forca=.85, borda=.35, mancha=.5):
        """aquarela: pigmento desigual, mais escuro na beirada, transparente sobre o papel"""
        e = np.clip(m-borrar(m, 5*s.S), 0, 1)*2; s.n += 1; a, b = s.n*17 % 69*s.S, s.n*29 % 67*s.S; n = s.nuvemG[a:a+s.h, b:b+s.w]   # mancha muda de forma para forma, mas fica parada de quadro para quadro
        s._por(m*np.clip(forca*(1-mancha*.5+mancha*(n-.5)*2)+e*borda-(s.grao-.5)*.10, 0, 1), tinta, modo='multiplica')
    def guache(s, m, tinta, forca=1): s._por(m*(forca-.10*s.grao), np.clip(cor(tinta), 0, 1))
    def degrade(s, tinta, p0, p1, f0=0., f1=1., m=1.0, modo='multiplica'):
        """passa a tinta crescendo de p0 ate p1"""
        d = np.array(p1, float)-p0; X = np.arange(s.w, dtype=F)[None]/s.S; Y = np.arange(s.h, dtype=F)[:, None]/s.S
        t = np.clip(((X-p0[0])*d[0]+(Y-p0[1])*d[1])/float(d@d), 0, 1); s._por((f0+(f1-f0)*t)*m, tinta, modo=modo)
    def hachura(s, m, ang=45, dist=5, larg=1.5, forca=.55, tinta='#2B2623', tipo='lapis', arco=0, compr=70):
        """sombra feita de muitos tracos curtos, presos na mascara m (0 a 1 tambem controla a pressao)"""
        ys, xs = np.nonzero(m > .03)
        if not len(ys): return
        x0, x1, y0, y1 = xs.min()/s.S, xs.max()/s.S, ys.min()/s.S, ys.max()/s.S; cx, cy = (x0+x1)/2, (y0+y1)/2; R = math.hypot(x1-x0, y1-y0)/2+4
        a = math.radians(ang); u = np.array([math.cos(a), math.sin(a)]); v = np.array([-u[1], u[0]]); ant = s.dentro; s.dentro = m if ant is None else m*ant
        o = -R
        while o < R:
            t = -R+s.mao.random()*compr*.5
            while t < R:
                c = compr*(.8+.5*s.mao.random()); A = np.array([cx, cy])+v*(o+s.mao.normal(0, .5))+u*t; B = A+u*c+v*s.mao.normal(0, .8); M = (A+B)/2+v*arco
                iy, ix = int(np.clip(M[1]*s.S, 0, s.h-1)), int(np.clip(M[0]*s.S, 0, s.w-1))
                if x0-compr < M[0] < x1+compr and y0-compr < M[1] < y1+compr: s.traco([tuple(A), tuple(M), tuple(B)], larg, tinta, forca*(.85+.3*s.mao.random()), tipo, .25)
                t += c*.86
            o += dist*(.85+.3*s.mao.random())
        s.dentro = ant
    def final(s): return s.img.reshape(s.A, s.S, s.L, s.S, 3).mean((1, 3))
    def salvar(s, arq): salvar_png(s.final(), arq); return arq

def salvar_png(im, arq):
    b = (np.clip(im, 0, 1)*255+.5).astype(np.uint8); h, w, _ = b.shape; cru = np.concatenate([np.zeros((h, 1), np.uint8), b.reshape(h, -1)], 1).tobytes()
    ch = lambda t, d: struct.pack('>I', len(d))+t+d+struct.pack('>I', zlib.crc32(t+d))
    os.makedirs(os.path.dirname(arq) or '.', exist_ok=True); open(arq, 'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))+ch(b'IDAT', zlib.compress(cru, 6))+ch(b'IEND', b''))

class Olho:
    """perspectiva feita na mao: ponto do mundo (x direita, y altura, z fundo) vira ponto na folha"""
    def __init__(s, pos, alvo, foco, centro):
        s.p = np.array(pos, float); f = np.array(alvo, float)-s.p; s.f = f/np.linalg.norm(f); s.r = np.cross((0, 1, 0), s.f); s.r /= np.linalg.norm(s.r); s.u = np.cross(s.f, s.r); s.k = foco; s.c = centro
    def __call__(s, x, y, z): d = np.array((x, y, z), float)-s.p; k = s.k/max(.05, d@s.f); return (s.c[0]+k*(d@s.r), s.c[1]-k*(d@s.u))

def membro(pts, largs, ponta=True):
    """contorno de braco, perna, tronco: caminho com largura que muda. Devolve o poligono."""
    p = curva([(x, y, w) for (x, y), w in zip(pts, largs)], 7); d = np.gradient(p[:, :2], axis=0); d /= np.maximum(1e-6, np.hypot(d[:, 0], d[:, 1]))[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)*p[:, 2:3]/2; a, b = p[:, :2]+nrm, p[:, :2]-nrm; fim = []
    if ponta: ang = math.atan2(*d[-1][::-1]); r = p[-1, 2]/2; fim = [(p[-1, 0]+r*math.cos(ang+t), p[-1, 1]+r*math.sin(ang+t)) for t in (1, .5, 0, -.5, -1)]
    return [tuple(q) for q in a]+fim+[tuple(q) for q in b[::-1]]
def joelho(a, c, l1, l2, lado=1):
    """onde fica o cotovelo ou o joelho, dado ombro, mao e o tamanho dos ossos"""
    a, c = np.array(a, float), np.array(c, float); d = c-a; D = min(np.hypot(*d), (l1+l2)*.999) or 1e-6; u = d/max(1e-6, np.hypot(*d)); x = (l1*l1-l2*l2+D*D)/(2*D); h = math.sqrt(max(0, l1*l1-x*x))
    return tuple(a+u*x+np.array([-u[1], u[0]])*h*lado), tuple(a+u*D)
def filme(pasta, saida, qps=12):
    """junta os desenhos prontos num video (unico passo que nao e desenho)"""
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(qps), '-i', pasta+'/%04d.png', '-r', '24', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', saida], check=True)
def animar(fn, n, pasta, saida, qps=12, maos=4):
    from multiprocessing import get_context
    os.makedirs(pasta, exist_ok=True)
    for a in os.listdir(pasta):
        if a.endswith('.png'): os.remove(os.path.join(pasta, a))
    with get_context('fork').Pool(maos) as p: p.map(fn, range(n), chunksize=1)
    filme(pasta, saida, qps)
def folha_contato(pasta, quais, saida, col=4):
    """mostra varios quadros lado a lado, lendo os PNG que eu mesmo escrevi"""
    ims = []
    for q in quais:
        d = open(f'{pasta}/{q:04d}.png', 'rb').read(); w, h = struct.unpack('>II', d[16:24]); i = 33; z = b''
        while i < len(d):
            t = struct.unpack('>I', d[i:i+4])[0]
            if d[i+4:i+8] == b'IDAT': z += d[i+8:i+8+t]
            i += t+12
        ims.append(np.frombuffer(zlib.decompress(z), np.uint8).reshape(h, 1+3*w)[:, 1:].reshape(h, w, 3)[::2, ::2]/255)
    while len(ims) % col: ims.append(ims[0]*0+1)
    salvar_png(np.vstack([np.hstack(ims[i:i+col]) for i in range(0, len(ims), col)]), saida)
