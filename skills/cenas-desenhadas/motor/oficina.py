"""Oficina: objetos em 3D para cenas que EXPLICAM. Reaproveita as formas do estudante3d, com sombra de verdade (a luz tambem 'olha' a cena)
e linha a lapis nas quinas. Medidas em metros. Cores do Claude for Dummies."""
from lapis import *
from formas import tubo3 as _tubo, bola3, rot, nz, V3
def tubo3(pts, rs, id_, cor_, passo=.03, **k):              # o tubo original pensa em 'px da ficha'; aqui ele pensa em metros
    p = _tubo([np.array(q, float)*1000 for q in pts], [np.array(r, float)*1000 if np.ndim(r) else r*1000 for r in rs], id_, cor_, passo=passo*1000, **k); p['P'] = p['P']/1000; return p
COR = dict(bege='#F4ECE1', laranja='#D86439', grafite='#2A241D', papel='#FFFBF2', madeira='#DDAA70', madeira2='#B9804C', azul='#4C8DA3', verde='#7C9A55', amarelo='#F2B84B', cinza='#B9AFA2', rosa='#E9A58B', vinho='#8C3B2A', aco='#8E979B')
hx = lambda c: COR.get(c, c); LUZ = nz(V3(-.50, .78, -.42)); sv = lambda t: (lambda x: x*x*(3-2*x))(min(1., max(0., float(t)))); I3 = np.eye(3)
class Cam3(Olho):
    def ver(s, P): d = np.asarray(P, float)-s.p; z = d@s.f; k = s.k/np.maximum(z, .02); return s.c[0]+k*(d@s.r), s.c[1]-k*(d@s.u), z
# ---------------------------------------------------------------- formas da oficina
_n = [100]
def _id(): _n[0] += 1; return _n[0]
novo_id = _id                                                # tubo3 e bola3 pedem um numero proprio: tubo3(pontos, raios, novo_id(), cor)
def caixa(c, t, cor_, R=I3, pinta=None, id_=None):
    """bloco reto; pinta(face, u, v) devolve lista de (mascara, cor). faces: 0 frente(-z) 1 tras 2 esq 3 dir 4 cima 5 baixo; u, v em metros a partir do centro"""
    t = np.array(t, float)/2; P, N_, Q, T = [], [], [], []
    for i, (n, a, b) in enumerate((((0, 0, -1), (1, 0, 0), (0, 1, 0)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, 1)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)))):
        n, a, b = map(np.array, (n, a, b)); k = len(P)*1
        for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = (n+a*u+b*v)*t; P.append(p); N_.append(n); Q.append((p@a, p@b, i))
        T += [(k, k+1, k+2), (k, k+2, k+3)]
    return dict(P=np.array(P)@R.T+np.array(c, float), F=np.array(T), N=np.array(N_, float)@R.T, Q=np.array(Q, float), cor=cor_, id=id_ or _id(), reto=1, pinta=pinta)
def cil(a, b, r, cor_, r2=None, m=26, pinta=None):
    """cilindro ou cone de a ate b, com tampas retas"""
    a, b = V3(*a), V3(*b); d = nz(b-a); e1 = nz(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0))); e2 = np.cross(d, e1); w = np.linspace(0, 2*math.pi, m, endpoint=False); an = np.outer(np.cos(w), e1)+np.outer(np.sin(w), e2); r2 = r if r2 is None else r2; h = np.linalg.norm(b-a)
    nl = an*h+d*(r-r2); nl /= np.linalg.norm(nl, axis=1)[:, None]; P = np.vstack([a+an*r, b+an*r2, a+an*r, b+an*r2, a[None], b[None]]); N_ = np.vstack([nl, nl, np.repeat(-d[None], m, 0), np.repeat(d[None], m, 0), -d[None], d[None]]); i = np.arange(m); j = (i+1) % m
    T = np.vstack([np.column_stack([i, j, i+m]), np.column_stack([j, j+m, i+m]), np.column_stack([i+2*m, j+2*m, 0*i+4*m]), np.column_stack([i+3*m, j+3*m, 0*i+4*m+1])]); Q = np.vstack([np.column_stack([w, 0*w, 0*w]), np.column_stack([w, 0*w+h, 0*w]), np.column_stack([np.cos(w)*r, np.sin(w)*r, 0*w+1]), np.column_stack([np.cos(w)*r2, np.sin(w)*r2, 0*w+2]), [[0, 0, 1]], [[0, 0, 2]]])
    return dict(P=P, F=T, N=N_, Q=Q, cor=cor_, id=_id(), reto=1, pinta=pinta)
def folha(c, tam=(.21, .28), cor_='papel', R=I3, curva_=0., linhas=5, destaque=None):
    """papel com barriga: curva_ em metros. Deitado no plano xz, com a frente para cima"""
    nx, nz_ = 9, 9; u = np.linspace(-.5, .5, nx); v = np.linspace(-.5, .5, nz_); U, V = np.meshgrid(u, v); P = np.stack([U*tam[0], curva_*(4*V*V)+.25*curva_*U, V*tam[1]], -1).reshape(-1, 3); dy = np.stack([0*U+.25*curva_/tam[0], 0*U+1, 8*V*curva_/tam[1]], -1).reshape(-1, 3)*[-1, 1, -1]; N_ = dy/np.linalg.norm(dy, axis=1)[:, None]; i = (np.arange(nz_-1)[:, None]*nx+np.arange(nx-1)[None]).ravel(); T = np.vstack([np.column_stack([i, i+1, i+nx]), np.column_stack([i+1, i+nx+1, i+nx])])
    def tinta(q, f_):
        x, y = q[..., 0], q[..., 1]; o = []
        for k in range(linhas): yy = .30-k*.60/max(1, linhas-1); o.append(((np.abs(y-yy) < .018) & (x > -.36) & (x < (.36 if k % 3 != 2 else .10)), destaque or '#B8AFA3'))
        return o
    return dict(P=P@R.T+np.array(c, float), F=T, N=N_@R.T, Q=np.stack([U, V, 0*U], -1).reshape(-1, 3), cor=cor_, id=_id(), duas=1, pinta=tinta)
def leva(ps, t=(0, 0, 0), R=I3, e=1., c=(0, 0, 0)):
    c = np.array(c, float)
    for p in ps: p['P'] = ((p['P']-c)*e)@R.T+c+np.array(t, float); p['N'] = p['N']@R.T
    return ps
# ---------------------------------------------------------------- pintura com sombra de verdade
def _risca(X, Y, D, F_, at, h, w):
    """tela de profundidade; interpola com perspectiva correta"""
    Z = np.full((h, w), 1e9); B = np.zeros((h, w, at.shape[1]), F) if at is not None else None
    for a, b, c in F_:
        xa, xb, xc, ya, yb, yc = X[a], X[b], X[c], Y[a], Y[b], Y[c]; ar = (xb-xa)*(yc-ya)-(xc-xa)*(yb-ya)
        if abs(ar) < 1e-7: continue
        i0, i1, l0, l1 = max(0, math.ceil(min(xa, xb, xc))), min(w-1, math.floor(max(xa, xb, xc))), max(0, math.ceil(min(ya, yb, yc))), min(h-1, math.floor(max(ya, yb, yc)))
        if i1 < i0 or l1 < l0: continue
        gx = np.arange(i0, i1+1)[None]; gy = np.arange(l0, l1+1)[:, None]; wb = ((gx-xa)*(yc-ya)-(xc-xa)*(gy-ya))/ar; wc = ((xb-xa)*(gy-ya)-(gx-xa)*(yb-ya))/ar; wa = 1-wb-wc; ok = (wa >= -1e-5) & (wb >= -1e-5) & (wc >= -1e-5)
        if at is None: z = wa*D[a]+wb*D[b]+wc*D[c]
        else: ia, ib, ic = wa/D[a], wb/D[b], wc/D[c]; z = 1/np.maximum(1e-9, ia+ib+ic)
        zz = Z[l0:l1+1, i0:i1+1]; ok &= z < zz
        if not ok.any(): continue
        zz[ok] = z[ok]
        if at is not None: B[l0:l1+1, i0:i1+1][ok] = ((ia[..., None]*at[a]+ib[..., None]*at[b]+ic[..., None]*at[c])*z[..., None])[ok]
    return Z, B
def desenha(f, cam, pecas, luz=LUZ, chao=0., sombra='#6A4A5A', forca=.55, linha='#33271F', esp=1.0, lado_s=900):
    S = f.S; h, w = f.h, f.w; P, N_, Q, T, idx = [], [], [], [], []; k = 0
    for n, p in enumerate(pecas, 1): P.append(p['P']); N_.append(p['N']); Q.append(p['Q']); T.append(p['F']+k); idx.append(np.full(len(p['P']), n)); k += len(p['P'])
    P, N_, Q, T, idx = np.vstack(P), np.vstack(N_), np.vstack(Q), np.vstack(T), np.concatenate(idx); X, Y, D = cam.ver(P); v = cam.p-P; duas = np.array([0]+[p.get('duas', 0) for p in pecas])
    vis = ((N_*v).sum(1) > -.1*np.linalg.norm(v, axis=1)) | (duas[idx] > 0); T1 = T[vis[T].any(1) & (D[T] > .05).all(1)]; at = np.column_stack([N_, Q, P, idx]).astype(F); Z, B = _risca(X*S-.5, Y*S-.5, D, T1, at, h, w)
    I = np.round(B[..., 9]).astype(int); den = I > 0; Nn = B[..., :3]; Nn = Nn/np.maximum(1e-6, np.linalg.norm(Nn, axis=2))[..., None]; Wd = B[..., 6:9]; Qp = B[..., 3:6]
    olha = cam.p-Wd; vira = ((Nn*olha).sum(2) < 0) & (duas[I] > 0); Nn = np.where(vira[..., None], -Nn, Nn)
    # chao invisivel: so recebe sombra
    gx = (np.arange(w, dtype=F)+.5)/S-cam.c[0]; gy = (np.arange(h, dtype=F)+.5)/S-cam.c[1]; dy = np.minimum(-1e-4, cam.f[1]*cam.k-cam.u[1]*gy)[:, None]; t = (chao-cam.p[1])/dy; ch = ~den & (gy[:, None] > -cam.k*2)
    G = np.stack([cam.p[a]+t*(cam.f[a]*cam.k+cam.r[a]*gx[None]-cam.u[a]*gy[:, None]) for a in range(3)], -1); mundo = np.where(den[..., None], Wd, G)
    # a luz olha a cena: o que ela nao ve esta na sombra
    e1 = nz(np.cross((0, 1, 0), luz)); e2 = np.cross(luz, e1); a, b, c_ = P@e1, P@e2, -(P@luz); a0, b0 = a.min(), b.min(); es = (lado_s-3)/max(np.ptp(a), np.ptp(b), 1e-6); ZS, _ = _risca((a-a0)*es+1, (b-b0)*es+1, c_, T, None, lado_s, lado_s); M = mundo+Nn*np.where(den, .006, 0)[..., None]
    so = np.zeros((h, w), F)
    for ox, oy in ((0, 0), (.9, .4), (-.4, .9), (-.9, -.4), (.4, -.9)): i, j = ((M@e1-a0)*es+1+ox).round().astype(int), ((M@e2-b0)*es+1+oy).round().astype(int); dn = (i >= 0) & (j >= 0) & (i < lado_s) & (j < lado_s); so += np.where(dn, ZS[np.clip(j, 0, lado_s-1), np.clip(i, 0, lado_s-1)] < -(M@luz)-.006, False)/5
    f._por(borrar(np.where(den, 0, so).astype(F), 2*S)*.34*np.clip(1.25-np.abs(gx[None])/(f.L*.75), 0, 1), sombra, modo='multiplica')
    tab = np.array([[1, 1, 1]]+[cor(hx(p['cor'])) for p in pecas], F); img = tab[I]
    for n, p in enumerate(pecas, 1):
        if p.get('pinta'):
            m = I == n
            if m.any():
                ys, xs = np.nonzero(m); s = (slice(ys.min(), ys.max()+1), slice(xs.min(), xs.max()+1)); q = Qp[s]; sub = img[s]
                for mk, c2 in p['pinta'](q, vira[s]): ma = (np.asarray(mk, F)*m[s]*(~vira[s] if p.get('duas') else 1)); sub[:] = sub*(1-ma[..., None])+cor(hx(c2))*ma[..., None]
    man = f.nuvemG[7*S:7*S+h, 31*S:31*S+w]-.5; l = (Nn@luz).astype(F); pr = np.clip((.50-l-man*.25)/.85, 0, 1); pr = np.maximum(pr*pr*(3-2*pr), so.astype(F)*.80); brilho = np.array([0]+[p.get('acesa', 0) for p in pecas], F)[I]; pr *= 1-brilho
    pr = np.where(den, pr, 0); img = img*(1-(pr*forca)[..., None]*(1-cor(sombra))); cl = np.clip((l-.72)/.28, 0, 1)*.16*(1-so); img = img*(1-cl[..., None])+cl[..., None]; img = img*(1+(man*.20-(f.grao-.5)*.08)[..., None])
    reto = np.array([0]+[p.get('reto', 0) for p in pecas])[I] > 0; ids = np.array([0]+[p['id'] for p in pecas])[I]; ed = np.zeros((h, w), F); Zd = np.where(den, Z, 60)
    for dy_, dx in ((0, 1), (1, 0)):
        A1, A2 = (slice(0, h-dy_), slice(0, w-dx)), (slice(dy_, h), slice(dx, w)); e = (ids[A1] != ids[A2]) | (reto[A1] & reto[A2] & ((Nn[A1]*Nn[A2]).sum(2) < .82)) | (np.abs(Zd[A1]-Zd[A2]) > .035*np.minimum(Zd[A1], Zd[A2])); ed[A1] = np.maximum(ed[A1], e); ed[A2] = np.maximum(ed[A2], e)
    r_ = max(1, round(1.15*S*esp)); tr = np.clip(borrar(ed, r_)*(1.7+.35*r_), 0, 1); on = ruido(h, w, 30*S, f.mao, 2); tr = np.clip(tr*(1.0+.5*on)-f.grao*.40, 0, 1)*.92; al = den[..., None]
    f.img[:] = np.where(al, np.clip(img, 0, 1), f.img); f.img[:] = f.img*(1-tr[..., None])+cor(linha)*tr[..., None]; return Z
# ---------------------------------------------------------------- letra de mao (meu proprio alfabeto, em tracos)
_o = [(.5, 1), (.12, .82), (.0, .5), (.12, .18), (.5, 0), (.88, .18), (1, .5), (.88, .82), (.5, 1)]
LETRA = {'W': [[(0, 1), (.25, 0)], [(.25, 0), (.5, .7)], [(.5, .7), (.75, 0)], [(.75, 0), (1, 1)]], 'Y': [[(0, 1), (.5, .5)], [(1, 1), (.5, .5)], [(.5, .5), (.5, 0)]], '0': [_o], '4': [[(.68, 0), (.68, 1)], [(.68, 1), (0, .3)], [(0, .3), (.95, .3)]], '5': [[(.85, 1), (.15, 1)], [(.15, 1), (.1, .56)], [(.1, .56), (.5, .64), (.92, .34), (.5, 0), (.04, .12)]],
 '6': [[(.8, .95), (.3, .75), (.05, .32), (.45, 0), (.9, .28), (.5, .55), (.08, .35)]], '7': [[(.02, 1), (.92, 1)], [(.92, 1), (.35, 0)]], '8': [[(.5, .54), (.14, .77), (.5, 1), (.86, .77), (.5, .54), (.04, .26), (.5, 0), (.96, .26), (.5, .54)]], '9': [[(.88, .66), (.5, .44), (.08, .72), (.5, 1), (.9, .7), (.7, .25), (.3, 0)]],
 '%': [[(.85, 1), (.12, 0)], [(.2, .98), (.05, .85), (.2, .7), (.35, .85), (.2, .98)], [(.8, .3), (.65, .16), (.8, .02), (.95, .16), (.8, .3)]], '$': [[(.9, .84), (.5, 1), (.1, .82), (.22, .58), (.75, .42), (.92, .2), (.5, 0), (.05, .16)], [(.5, 1.12), (.5, -.12)]], '-': [[(.1, .46), (.8, .46)]], '+': [[(.1, .46), (.9, .46)], [(.5, .1), (.5, .82)]], '/': [[(.1, -.05), (.8, 1.05)]], 'K': [[(0, 0), (0, 1)], [(.9, 1), (0, .42)], [(.3, .6), (.95, 0)]], ',': [[(.55, .06), (.3, -.18)]], ':': [[(.5, .62), (.5, .58)], [(.5, .08), (.5, .04)]], 'A': [[(0, 0), (.5, 1)], [(.5, 1), (1, 0)], [(.2, .36), (.8, .36)]], 'B': [[(0, 0), (0, 1)], [(0, 1), (.6, .98), (.8, .77), (.58, .55), (0, .53)], [(0, .53), (.7, .5), (.95, .26), (.65, .02), (0, 0)]], 'C': [[(.95, .82), (.55, 1), (.12, .8), (0, .5), (.12, .2), (.55, 0), (.95, .18)]], 'D': [[(0, 0), (0, 1)], [(0, 1), (.6, .95), (.95, .5), (.6, .05), (0, 0)]], 'E': [[(.85, 1), (0, 1)], [(0, 1), (0, 0)], [(0, 0), (.88, 0)], [(0, .52), (.7, .52)]], 'F': [[(.85, 1), (0, 1)], [(0, 1), (0, 0)], [(0, .52), (.7, .52)]],
 'G': [[(.95, .82), (.55, 1), (.12, .8), (0, .5), (.12, .2), (.55, 0), (.95, .15)], [(.95, .15), (.95, .46)], [(.95, .46), (.58, .46)]], 'H': [[(0, 0), (0, 1)], [(.95, 0), (.95, 1)], [(0, .52), (.95, .52)]], 'I': [[(.5, 0), (.5, 1)]], 'J': [[(.8, 1), (.8, .25), (.5, 0), (.1, .15)]], 'L': [[(0, 1), (0, 0)], [(0, 0), (.85, 0)]], 'M': [[(0, 0), (.06, 1)], [(.06, 1), (.5, .35)], [(.5, .35), (.94, 1)], [(.94, 1), (1, 0)]], 'N': [[(0, 0), (0, 1)], [(0, 1), (.95, 0)], [(.95, 0), (.95, 1)]], 'O': [_o], 'P': [[(0, 0), (0, 1)], [(0, 1), (.7, .97), (.92, .74), (.68, .48), (0, .46)]],
 'Q': [_o, [(.6, .25), (1, -.05)]], 'R': [[(0, 0), (0, 1)], [(0, 1), (.7, .97), (.9, .75), (.66, .5), (0, .48)], [(.45, .48), (.95, 0)]], 'S': [[(.9, .84), (.5, 1), (.1, .82), (.22, .58), (.75, .42), (.92, .2), (.5, 0), (.05, .16)]], 'T': [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]], 'U': [[(0, 1), (.02, .3), (.48, 0), (.93, .3), (.95, 1)]], 'V': [[(0, 1), (.5, 0)], [(.5, 0), (1, 1)]], 'X': [[(0, 1), (.95, 0)], [(.95, 1), (0, 0)]], 'Z': [[(0, 1), (.95, 1)], [(.95, 1), (0, 0)], [(0, 0), (.95, 0)]],
 '?': [[(.05, .8), (.45, 1), (.88, .8), (.72, .55), (.48, .42), (.48, .28)], [(.48, .04), (.48, .0)]], '!': [[(.5, 1), (.5, .3)], [(.5, .04), (.5, 0)]], '.': [[(.5, .03), (.5, 0)]], '1': [[(.2, .8), (.55, 1)], [(.55, 1), (.55, 0)]], '2': [[(.05, .78), (.45, 1), (.88, .76), (.6, .4), (0, 0)], [(0, 0), (.92, 0)]], '3': [[(.08, .88), (.5, 1), (.85, .78), (.45, .54)], [(.45, .54), (.92, .3), (.5, 0), (.04, .14)]]}
LG = {',': .3, ':': .3, 'I': .30, 'M': 1.12, '!': .3, '.': .3, 'E': .85, 'F': .82, 'L': .82, 'J': .8, '1': .6}; AC = {'Á': 'A/', 'Ã': 'A~', 'Â': 'A^', 'É': 'E/', 'Ê': 'E^', 'Í': 'I/', 'Ó': 'O/', 'Õ': 'O~', 'Ú': 'U/', 'Ç': 'C,', 'À': 'A`', 'Ô': 'O^'}
ACENTO = {'/': [[(.42, 1.16), (.68, 1.34)]], '`': [[(.32, 1.34), (.58, 1.16)]], '~': [[(.14, 1.17), (.36, 1.29), (.62, 1.17), (.86, 1.29)]], '^': [[(.2, 1.15), (.5, 1.32), (.8, 1.15)]], ',': [[(.55, -.02), (.62, -.14), (.42, -.22)]]}
def larg(txt, alt=1.): return sum((.30 if c == ' ' else LG.get(AC.get(c, c)[0], 1)*.66+.19)*alt for c in txt)-.19*alt
def confere(txt):
    falta = sorted({c for c in txt if c != ' ' and AC.get(c, c)[0] not in LETRA})
    if falta: raise SystemExit(f'sem desenho para {falta} em "{txt}": use maiusculas ou desenhe a letra em LETRA (motor/oficina.py)')
    return txt
def letras(f, txt, x, y, alt, tinta='#2A241D', peso=.15, centro=True):
    """y = linha de base"""
    L_ = lambda c: (.30 if c == ' ' else LG.get(AC.get(c, c)[0], 1)*.66+.19)*alt; tot = sum(L_(c) for c in txt)-.19*alt; x -= tot/2 if centro else 0
    for c in txt:
        b = AC.get(c, c); g = b[0]; w = LG.get(g, 1)*.66*alt; tr = lambda p, dy=0: f.traco([(x+u*w, y-(v+dy)*alt) for u, v in p], alt*peso, tinta, .97, 'pincel', alt*.006, afina=False)
        if c != ' ':
            for p in LETRA[g]: tr(p)
            for p in (ACENTO[b[1]] if len(b) > 1 else ()): tr(p)
        x += L_(c)
# ---------------------------------------------------------------- objetos
def mesa(w=1.3, d=.72, h=.74): return [caixa((0, h-.02, 0), (w, .04, d), 'madeira')]+[caixa((sx*(w/2-.06), h/2-.02, sz*(d/2-.06)), (.06, h-.04, .06), 'madeira2') for sx in (-1, 1) for sz in (-1, 1)]
def luminaria(): return [cil((0, 0, 0), (0, .025, 0), .085, 'grafite'), tubo3([(0, .02, 0), (-.03, .20, 0), (.0, .36, 0)], [.011]*3, _id(), 'grafite', passo=.03, m=10), cil((-.01, .37, 0), (.13, .29, 0), .035, 'laranja', .10), bola3((.12, .295, 0), .035, _id(), 'amarelo', n=8, m=12)]
def caneca(c_='laranja'): return [cil((0, 0, 0), (0, .095, 0), .042, c_, pinta=lambda q, f_: [((q[..., 2] > 1.5) & (np.hypot(q[..., 0], q[..., 1]) < .034), '#4A2A1C')]), tubo3([(.040, .075, 0), (.075, .070, 0), (.078, .035, 0), (.040, .024, 0)], [.0075]*4, _id(), c_, passo=.012, m=10)]
def livro(c_='laranja', t=(.20, .045, .27)): return [caixa((0, .003, 0), (t[0], .006, t[2]), c_), caixa((.004, t[1]/2, 0), (t[0]-.012, t[1]-.012, t[2]-.012), 'papel'), caixa((0, t[1]-.003, 0), (t[0], .006, t[2]), c_), caixa((-t[0]/2, t[1]/2, 0), (.008, t[1], t[2]), c_)]
def envelope(R=I3, c=(0, 0, 0), t=(.30, .20, .02)): return [caixa(c, t, 'papel', R, lambda q, f_: [((q[..., 2] < .5) & (np.abs(q[..., 1]-(.02+np.abs(q[..., 0])*.52)+.02) < .0045), '#8A7A6A'), ((q[..., 2] < .5) & (np.hypot(q[..., 0], q[..., 1]-.0) < .022), 'laranja')])]
def calendario(R=I3, c=(0, 0, 0)):
    def p(q, f_): x, y, a = q[..., 0], q[..., 1], q[..., 2] < .5; return [(a & (y > .07), 'laranja')]+[(a & (np.abs(x-(i-1.5)*.055) < .017) & (np.abs(y-(.035-j*.05)) < .014), 'laranja' if (i, j) == (2, 1) else '#CFC4B4') for i in range(4) for j in range(3)]
    return [caixa(c, (.26, .25, .03), 'papel', R, p)]
def pasta(c_='amarelo', R=I3, c=(0, 0, 0)): return leva([caixa((0, 0, .012), (.29, .20, .008), c_), caixa((-.08, .108, .012), (.11, .022, .008), c_), caixa((0, .012, .003), (.26, .19, .006), 'papel'), caixa((0, -.012, -.006), (.29, .175, .008), c_)], c, R)
def balao(c_, txt=None, cauda=-1): return [bola3((0, 0, 0), (.19, .115, .05), _id(), c_, n=13, m=26, Qf=lambda D: D), tubo3([(cauda*.07, -.07, 0), (cauda*.12, -.13, 0), (cauda*.15, -.165, 0)], [.034, .02, .003], _n[0], c_, passo=.02, m=10)]
def robo(hum='feliz'):
    """caixinha simpatica que representa a IA, sem copiar marca nenhuma"""
    def cara(q, f_): x, y, a = q[..., 0], q[..., 1], q[..., 2] < .5; o = [(a & (np.abs(x) < .115) & (np.abs(y-.005) < .075), 'grafite')]+[(a & (((x-s*.05)/.016)**2+((y-.02)/.024)**2 < 1), 'papel') for s in (-1, 1)]; return o+[(a & (np.abs(x) < .034) & (np.abs(y-(-.040+(1 if hum == 'feliz' else -1)*(x*x*14-.008))) < .005), 'papel')]
    return [caixa((0, .13, 0), (.28, .21, .18), 'laranja', pinta=cara), cil((0, .235, 0), (0, .275, 0), .008, 'grafite'), bola3((0, .29, 0), .02, _id(), 'amarelo', n=8, m=12)]+[caixa((s*.07, .013, 0), (.075, .026, .11), 'grafite') for s in (-1, 1)]+[cil((s*.14, .13, 0), (s*.165, .13, 0), .035, 'grafite') for s in (-1, 1)]
def armario(aberta=0., qual=1, nomes=('', '', ''), pastas=4):
    """tres gavetas, .90 de altura (use CAM_ALTA); aberta em metros (.34 = toda aberta), qual = 0 em cima, 1 meio, 2 embaixo; nomes nas etiquetas; pastas = 0 a 4 dentro da gaveta"""
    if any(nomes): from reel import escrito
    L = [caixa((0, .45, .02), (.66, .90, .46), 'madeira2')]
    for i in range(3):
        y = ALTURA_GAVETA[i]; ab = aberta if i == qual else 0; n = nomes[i]; m = .13 if n else .085; tx = escrito([(n, 0, .008, min(.046, .23/larg(n)), 'grafite', 1)]) if n else None
        def et(q, f_, m=m, tx=tx): return [((q[..., 2] < .5) & (np.abs(q[..., 0]) < m) & (np.abs(q[..., 1]-.03) < .038), 'papel')]+(tx(q, f_) if tx else [])
        L += [caixa((0, y, -.225-ab), (.60, .25, .03), 'madeira', pinta=et), cil((-.05, y-.062, -.262-ab), (.05, y-.062, -.262-ab), .012, 'grafite')]
        if ab > .01: L += [caixa((s*.28, y-.03, -.21-ab/2), (.02, .17, ab), 'madeira') for s in (-1, 1)]+[caixa((0, y-.11, -.21-ab/2), (.56, .02, ab), 'madeira')]; [L.extend(pasta(('laranja', 'amarelo', 'azul', 'rosa')[k], rot('x', -7), (.02*(k % 2), y+.03, -.16-ab+k*.075))) for k in range(pastas) if ab > .10+k*.07]
    return L
ALTURA_GAVETA = (.74, .455, .17)
def receita():
    """livro aberto em pe, .33 de altura"""
    ab = lambda s: folha((s*.125, .30, 0), (.25, .33), R=rot('x', -62)@rot('z', s*7), linhas=5); return leva([ab(-1), ab(1), caixa((0, .285, .012), (.54, .012, .36), 'laranja', rot('x', -62))], (0, -.10, 0))
def panela(colher=1): return [cil((0, 0, 0), (0, .15, 0), .15, 'aco', pinta=lambda q, f_: [((q[..., 2] > 1.5) & (np.hypot(q[..., 0], q[..., 1]) < .135), 'laranja')]), caixa((-.18, .11, 0), (.07, .02, .05), 'grafite'), caixa((.18, .11, 0), (.07, .02, .05), 'grafite')]+([tubo3([(.05, .14, 0), (.10, .33, .03)], [.010, .012], _id(), 'madeira2', passo=.03, m=10)] if colher else [])
def esteira(l=1.4): return [caixa((0, .10, 0), (l, .05, .30), 'grafite'), caixa((0, .13, 0), (l, .012, .26), 'cinza')]+[cil((x, .05, -.13), (x, .05, .13), .05, 'aco') for x in np.linspace(-l/2+.1, l/2-.1, max(2, round(l*3.3)))]      # o que anda nela fica em y=.14
def maquina(fase=0.):
    """caixa com funil e painel, .88 de altura, para por em cima da esteira; mude fase com q para as barras mexerem"""
    pn = lambda q, f_: [((q[..., 2] < .5) & (np.hypot(q[..., 0]-x, q[..., 1]-.17) < .022), c_) for x, c_ in ((-.15, 'amarelo'), (-.07, 'verde'), (.01, 'azul'))]+[((q[..., 2] < .5) & (np.abs(q[..., 0]) < .17) & (np.abs(q[..., 1]-.05) < .055), 'grafite')]+[((q[..., 2] < .5) & (np.abs(q[..., 0]+.14-i*.04) < .012) & (q[..., 1] > .0) & (q[..., 1] < .02+.06*abs(math.sin(i*1.7+fase))), 'amarelo') for i in range(8)]
    return [caixa((0, .42, 0), (.52, .56, .44), 'laranja', pinta=pn), caixa((-.262, .22, 0), (.012, .19, .27), 'grafite'), caixa((.262, .22, 0), (.012, .19, .27), 'grafite'), cil((0, .70, 0), (0, .88, 0), .07, 'aco', .17)]
def pilha(n, c_='laranja'): return [caixa((.012*math.sin(i*2.1), .035+i*.066, .01*math.cos(i*1.3)), (.40, .06, .29), c_ if i % 2 == 0 else 'papel', rot('y', 5*math.sin(i*1.9))) for i in range(n)]      # topo em .066*n+.005
def cabo(a, b, c_='azul', barriga=.05):
    """fio de a ate b, com plugue em a; a e b = (x, y, z)"""
    a, b = V3(*a), V3(*b); m = a*.45+b*.55-V3(0, barriga, 0); m[1] = max(.015, m[1]); return [tubo3([a, a*.8+b*.2-V3(0, barriga*.5, 0), m, b], [.012]*4, _id(), c_, passo=.03, m=10), caixa(a, (.075, .045, .06), c_)]
