"""Seis jeitos de explicar, em cena parada. Uso, em qualquer pasta: zsh <skill>/motor/desenhar.sh <skill>/exemplos/seis_cenas.py  (salva em ./estudos)"""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), '..', 'motor'))
from oficina import *
# ---------------------------------------------------------------- seis jeitos de explicar
LA, AL = 1080, 760
def palco(fundo='bege', semente=3, S=2, alt=AL): return Folha(LA, alt, papel=hx(fundo), S=S, semente=semente)
def cam3(pos, alvo, k=1500, cy=AL/2): return Cam3(pos, alvo, k, (LA/2, cy))
def c1():      # LIMITE: a mesa enche
    f = palco(); L = mesa(); r = np.random.default_rng(2)
    for i in range(9): x, z = (i % 5-1.7)*.225, (i//5-.5)*.31; L.append(folha((x, .745+.003*(i % 3), z), R=rot('y', r.uniform(-9, 9)), cor_='laranja' if i == 0 else 'papel', destaque='papel' if i == 0 else None, curva_=.004))
    L += leva(luminaria(), (-.55, .74, .22)); L.append(folha((-.80, .50, -.26), R=rot('z', 58)@rot('y', 14), curva_=.03)); L += leva(caneca('azul'), (.54, .74, .24), rot('y', -30)); desenha(f, cam3((.35, 1.62, -2.35), (-.03, .56, 0), 1420), L); return f
def c2():      # CONEXAO: uma tomada so, varios aparelhos
    f = palco(semente=4); L = leva(robo(), (0, 0, .15), e=1.35); hub = lambda q, f_: [((q[..., 2] < .5) & (np.abs(q[..., 0]-s*.13) < .035) & (np.abs(q[..., 1]) < .016), 'grafite') for s in (-1, 0, 1)]
    L.append(caixa((0, .06, -.22), (.46, .11, .13), 'cinza', pinta=hub)); L += envelope(rot('x', -8), (-.60, .13, -.42)); L += calendario(rot('x', -8), (.0, .13, -.80)); L += pasta(R=rot('x', -8), c=(.60, .12, -.42))
    for s, e, c_ in ((-1, (-.44, .06, -.42), 'azul'), (0, (.0, .02, -.66), 'laranja'), (1, (.44, .06, -.42), 'verde')): a = V3(s*.13, .06, -.285); L += [tubo3([a+(0, 0, -.05), a+(s*.03, -.03, -.13), V3(*e)*.55+a*.45+(0, -.05, -.03), e], [.012]*4, novo_id(), c_, passo=.03, m=10), caixa(a+(0, 0, -.035), (.075, .045, .06), c_)]
    desenha(f, cam3((.0, 1.05, -2.75), (0, .17, -.25), 1720), L); return f
def c3():      # RECEITA: a skill e o passo a passo guardado
    f = palco(semente=5); L = leva(robo(), (-.40, 0, .10), rot('y', -18), 1.25); ab = lambda s: folha((s*.125, .30, 0), (.25, .33), R=rot('x', -62)@rot('z', s*7), curva_=.0, linhas=5); P_ = leva([ab(-1), ab(1), caixa((0, .285, .012), (.54, .012, .36), 'laranja', rot('x', -62))], (.32, -.10, -.02)); L += P_
    L += leva([cil((0, 0, 0), (0, .15, 0), .15, 'aco', pinta=lambda q, f_: [((q[..., 2] > 1.5) & (np.hypot(q[..., 0], q[..., 1]) < .135), 'laranja')]), caixa((-.18, .11, 0), (.07, .02, .05), 'grafite'), caixa((.18, .11, 0), (.07, .02, .05), 'grafite'), tubo3([(.05, .14, 0), (.10, .33, .03)], [.010, .012], novo_id(), 'madeira2', passo=.03, m=10)], (-.02, 0, -.42)); L += [caixa((.42, .035, -.40), (.12, .07, .12), 'amarelo', rot('y', 20)), bola3((.62, .045, -.30), .045, novo_id(), 'vinho', n=10, m=16), bola3((.30, .035, -.52), .035, novo_id(), 'verde', n=10, m=16)]
    desenha(f, cam3((.0, 1.05, -2.6), (.04, .22, -.1), 1700), L); return f
def c4():      # PROCESSO: entra pergunta, sai resposta
    f = palco(semente=6); L = [caixa((0, .10, 0), (2.1, .05, .30), 'grafite'), caixa((0, .13, 0), (2.1, .012, .26), 'cinza')]+[cil((x, .05, -.13), (x, .05, .13), .05, 'aco') for x in np.linspace(-.95, .95, 7)]
    luzes = lambda q, f_: [((q[..., 2] < .5) & (np.hypot(q[..., 0]-x, q[..., 1]-.17) < .022), c_) for x, c_ in ((-.15, 'amarelo'), (-.07, 'verde'), (.01, 'azul'))]+[((q[..., 2] < .5) & (np.abs(q[..., 0]) < .17) & (np.abs(q[..., 1]-.05) < .055), 'grafite')]+[((q[..., 2] < .5) & (np.abs(q[..., 0]+.14-i*.04) < .012) & (q[..., 1] > .0) & (q[..., 1] < .02+.06*abs(math.sin(i*1.7))), 'amarelo') for i in range(8)]
    L += [caixa((0, .42, 0), (.52, .56, .44), 'laranja', pinta=luzes), caixa((-.262, .22, 0), (.012, .19, .27), 'grafite'), caixa((.262, .22, 0), (.012, .19, .27), 'grafite'), cil((0, .70, 0), (0, .88, 0), .07, 'aco', .17)]
    for i, x in enumerate((-.86, -.55)): L.append(folha((x, .16+.0*i, 0), (.17, .20), R=rot('y', 8-14*i)@rot('x', -20), curva_=.02, linhas=2, cor_='papel'))
    L += leva(livro('azul', (.17, .05, .22)), (.55, .137, 0), rot('y', 12)); L += leva(livro('azul', (.17, .05, .22)), (.86, .137, 0), rot('y', -10)); desenha(f, cam3((.25, 1.02, -2.9), (.0, .36, 0), 1480), L); return f
def c5():      # COMPARACAO: o pequeno do lado do grande
    f = palco(semente=7); L = []
    for j, (x, n, c_) in enumerate(((-.42, 2, 'cinza'), (.36, 11, 'laranja'))):
        for i in range(n): L.append(caixa((x+.012*math.sin(i*2.1), .035+i*.066, .01*math.cos(i*1.3)), (.40, .06, .29), c_ if i % 2 == 0 else 'papel', rot('y', 5*math.sin(i*1.9))))
    L += leva(robo('triste'), (-.42, .135, 0), e=.72); L += leva(robo(), (.36, .73, 0), e=.72); desenha(f, cam3((-.35, .92, -3.1), (-.02, .45, 0), 1640), L); return f
def c6():      # ORGANIZACAO: cada projeto numa gaveta
    f = palco(semente=8); desenha(f, cam3((.95, 1.55, -2.5), (.02, .43, -.1), 1480), armario(.34)); return f
if __name__ == '__main__':
    import time; os.makedirs('estudos', exist_ok=True); from multiprocessing import get_context
    def um(i): t = time.time(); globals()['c%d' % i]().salvar(f'estudos/explica{i}.png'); return i, round(time.time()-t, 1)
    with get_context('fork').Pool(4) as p: print(p.map(um, [int(a) for a in sys.argv[1:]] or range(1, 7), chunksize=1))
