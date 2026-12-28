"""Reel aprovado: a conversa e uma mesa; as folhas antigas viram resumo e um detalhe fica de fora."""
from reel import *
TITULO = ('POR QUE O CLAUDE', 'ESQUECE O COMEÇO?')
FUNDO = ['bege']*6+['laranja', 'bege']
X, Z, GIRO = (-.41, -.165, .08, .325), -.13, (-4, 5, -3, 6)           # os quatro lugares na mesa
lugar = lambda k: (X[k], TAMPO+.002*(k % 3), Z); BEIRA = (X[0]-.10, TAMPO, Z); no_chao = lambda: [papel(-.79, .004, -.36, rot('y', 12), 1, .006)]
resumo = lambda e=1.: leva(leva(placa('RESUMO'), e=max(.05, e)), (-.10, TAMPO, Z))
def gancho(q, i):
    l = q-QI[i]; L = mesa_posta()+[papel(*lugar(k), rot('y', GIRO[k])) for k in range(4)]+no_chao()+bot('triste', vira=26*sv((q-4)/10), tomba=6*sv((q-4)/8))
    return cena(L, CAM_MESA, lambda f, c: duvida(f, c, q=q))
def promessa(q, i):
    fr = w(i, 'frase'); e = mola(q, fr-3); L = mesa_posta(0, 0)+bot('feliz', -.26, .50+pula(q, fr), .10, 24*math.sin((q-QI[i])*.62)*(1-sv((q-w(i, 'preguiça'))/10))-14*sv((q-fr)/8), e=1.4)
    if e > .05: L += leva(cartaz(['ANTES DE', ('CONTINUAR', 'laranja'), 'LEMBRA...'], borrado=1), (.33, .50, -.12), rot('y', -4)@rot('x', 6), e)
    return cena(L, CAM_MESA)
def mesa_enche(q, i):
    cs = (w(i, 'conversa')+4, w(i, 'mensagem')+4, w(i, 'folha')+3, w(i, 'enche')); L = mesa_posta()+bot('feliz', y=.50+sum(.014*max(0, 1-(q-c)/4) for c in cs if c <= q))
    for k, c in enumerate(cs): L += voa(q, c, lugar(k), GIRO[k], k == 0)
    return cena(L, CAM_MESA)
def vira_resumo(q, i):
    r, m = w(i, 'resumir'), w(i, 'antigas')+3; t = sv((q-r)/12); L = mesa_posta()+[papel(X[0]-.10*sv((q-m)/6), TAMPO, Z, rot('y', GIRO[0]), 1)]
    L += [papel(X[k]*(1-t)-.10*t, TAMPO+.002*k+.012*k*t+.05*math.sin(math.pi*t), Z, rot('y', GIRO[k]*(1-t*.5))) for k in (1, 2, 3)] if q < m else resumo(.75+.25*mola(q, m))
    return cena(L+bot('feliz', y=.50+pula(q, m)+pula(q, w(i, 'espaço')), vira=-10*sv((q-r)/8)), CAM_MESA)
def detalhe_cai(q, i):
    c = w(i, 'resumo'); ve = sv((q-c-4)/10); L = mesa_posta()+resumo()+cai(q, c, BEIRA, giro=GIRO[0])+bot('triste' if q >= w(i, 'detalhe')+8 else 'feliz', vira=24*ve, tomba=6*ve)
    return cena(L, mistura(CAM_MESA, CAM_PERTO, sv((q-QI[i])/20)))
def erro(q, i):
    e, r = min(1.05, mola(q, w(i, 'eu')-3)), sv((q-w(i, 'não'))/9); return cena(mesa_posta()+resumo()+no_chao()+bot('triste', tomba=-5*sv((q-w(i, 'eu'))/4)), CAM_BALAO, lambda f, c: balao_fala(f, 'EU JÁ TE FALEI ISSO!', e, r))
def resposta(q, i):
    g = w(i, 'repete'); return cena_resposta(q, i, [('ANTES DE CONTINUAR,', w(i, 'antes'), 'grafite'), ('LEMBRA DESTAS REGRAS:', w(i, 'lembra'), 'grafite'), ('TEXTO CURTO', g, 'laranja'), ('SEM GÍRIA', g+9, 'laranja'), ('PARA CLIENTE', g+18, 'laranja')])
def final(q, i): return cena_final(q, i, 'MESA', 'E RECEBE A FRASE NA DM', w(i, 'mesa'), w(i, 'frase'))
CENAS = [gancho, promessa, mesa_enche, vira_resumo, detalhe_cai, erro, resposta, final]
SONS = [('toque', w(1, 'frase')), ('papel', w(2, 'conversa')+4), ('papel', w(2, 'mensagem')+4), ('papel', w(2, 'folha')+3), ('papel', w(2, 'enche')), ('desliza', w(3, 'resumir')), ('toque', w(3, 'antigas')+3, 1.2), ('cai', w(4, 'resumo')), ('triste', w(4, 'resumo')+14), ('toque', w(5, 'eu')-2), ('desliza', w(5, 'não')), ('alegre', w(6, 'cola')), ('alegre', w(7, 'mesa'))]
