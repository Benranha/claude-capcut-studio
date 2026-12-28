"""Formas em 3D: malha, tubo e bola, so com numpy."""
from lapis import *
nz = lambda v: v/max(1e-9, np.linalg.norm(v)); V3 = lambda *a: np.array(a, float)
def rot(ax, g):
    a = math.radians(g); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]] if ax == 'x' else [[c, 0, s], [0, 1, 0], [-s, 0, c]] if ax == 'y' else [[c, -s, 0], [s, c, 0], [0, 0, 1]])
def ik3(a, c, l1, l2, dica):
    d = c-a; D = min(np.linalg.norm(d), (l1+l2)*.999); u = nz(d); x = (l1*l1-l2*l2+D*D)/(2*D); h = math.sqrt(max(0, l1*l1-x*x)); p = nz(dica-u*(dica@u)); return a+u*x+p*h, a+u*D
# ---------------------------------------------------------------- formas
def _malha(P, cen, n, m, fecha=True):
    """grade de n aneis com m pontos vira triangulos; normal sempre para fora do centro do anel"""
    i = np.arange(n-1)[:, None]*m; j = np.arange(m)[None]; k = (j+1) % m; a, b, c, d = i+j, i+k, i+m+j, i+m+k; T = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([b, d, c], -1).reshape(-1, 3)])
    fn = np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]]); N_ = np.zeros_like(P)
    for q in range(3): np.add.at(N_, T[:, q], fn)
    for e in (0, (n-1)*m): N_[e:e+m] = N_[e:e+m].sum(0)
    N_ /= np.maximum(1e-9, np.linalg.norm(N_, axis=1))[:, None]; s = ((P-cen)*N_).sum(1); s = 1 if s.sum() > 0 else -1; return T, N_*s
def tubo3(pts, rs, id_, cor_, ref=(1, 0, 0), m=16, passo=16, tampa=(1, 1), eixo=None):
    """tubo com raio (ou raio duplo: na direcao ref e na outra) que muda pelo caminho; pontas redondas"""
    p = [np.append(np.asarray(q, float), r if np.ndim(r) else (r, r)) for q, r in zip(pts, rs)]; ext = np.array([2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]); ext[[0, -1], 3:] = np.array(p)[[0, -1], 3:]; L = []
    for i in range(1, len(ext)-2):
        a, b, c, d = ext[i-1:i+3]; k = max(2, int(np.linalg.norm((c-b)[:3])/passo)+1); t = np.linspace(0, 1, k, endpoint=False)[:, None]; L.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    L = np.vstack(L+[ext[-2][None]]); cp, rr = L[:, :3], np.maximum(.5, L[:, 3:]); T = np.gradient(cp, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; T = T if eixo is None else np.repeat(np.array([eixo], float), len(T), 0); al = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cp, axis=0), axis=1))]); g = np.radians([90, 62, 34, 10])
    def ponta(i, s, t): r = rr[i].min()*t; return [(cp[i]+T[i]*s*r*math.sin(x), rr[i]*max(.02, math.cos(x)), T[i], al[i]+s*r*math.sin(x)) for x in g]
    A = (ponta(0, -1, tampa[0]) if tampa[0] else [(cp[0], rr[0]*.02, T[0], 0)])+[(cp[i], rr[i], T[i], al[i]) for i in range(len(cp))]+(ponta(-1, 1, tampa[1])[::-1] if tampa[1] else [(cp[-1], rr[-1]*.02, T[-1], al[-1])])
    w = np.linspace(0, 2*math.pi, m, endpoint=False); P, Q, Ce = [], [], []
    for c_, r, t, a in A: e1 = nz(np.asarray(ref, float)-t*(np.asarray(ref, float)@t)); e2 = np.cross(t, e1); P.append(c_+np.outer(np.cos(w)*r[0], e1)+np.outer(np.sin(w)*r[1], e2)); Q.append(np.column_stack([np.cos(w), np.full(m, a), np.sin(w)])); Ce.append(np.repeat(c_[None], m, 0))
    P = np.vstack(P); F_, N_ = _malha(P, np.vstack(Ce), len(A), m); return dict(P=P, F=F_, N=N_, Q=np.vstack(Q), id=id_, cor=cor_, comp=al[-1])
def bola3(c, r, id_, cor_, R=None, forma=None, n=13, m=22, Qf=None):
    th = np.linspace(0, math.pi, n)[:, None]; ph = np.linspace(0, 2*math.pi, m, endpoint=False)[None]; D = np.stack([np.sin(th)*np.sin(ph), np.cos(th)+0*ph, np.sin(th)*np.cos(ph)], -1).reshape(-1, 3); P = forma(D) if forma else D*np.asarray(r, float); Q = P+0
    if R is not None: P = P@R.T
    F_, N_ = _malha(P, np.zeros(3), n, m); return dict(P=P+np.asarray(c, float), F=F_, N=N_, Q=Q if Qf is None else Qf(D), id=id_, cor=cor_)
def gira(p, R, c): p['P'] = (p['P']-c)@R.T+c; p['N'] = p['N']@R.T; return p
