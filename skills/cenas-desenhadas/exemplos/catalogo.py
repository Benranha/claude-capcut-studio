"""Mostra todos os objetos da oficina com o nome da funcao. Uso: zsh <skill>/motor/desenhar.sh <skill>/exemplos/catalogo.py"""
import os, sys; A = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, os.path.join(A, '..', 'motor'))
from oficina import *
IT = [('ROBO FELIZ', robo(), 1), ('ROBO TRISTE', robo('triste'), 1), ('MESA', mesa(), .28), ('LUMINARIA', luminaria(), .8), ('CANECA', caneca(), 2.2), ('LIVRO', livro('azul'), 1.2), ('ENVELOPE', envelope(c=(0, .10, 0)), 1), ('CALENDARIO', calendario(c=(0, .125, 0)), 1), ('PASTA', pasta(c=(0, .10, 0)), 1), ('FOLHA', [folha((0, .12, 0), R=rot('x', -60))], 1), ('ARMARIO', armario(.3), .3), ('RECEITA', receita(), .8), ('PANELA', panela(), .8), ('MAQUINA', esteira(.9)+maquina(), .3), ('PILHA', pilha(6), .5), ('CAIXA', [caixa((0, .1, 0), (.24, .2, .2), 'verde')], 1), ('CIL', [cil((0, 0, 0), (0, .22, 0), .09, 'aco')], 1), ('BALAO', leva(balao('papel'), (0, .19, 0)), 1), ('TUBO3', [tubo3([(-.13, .02, 0), (-.05, .2, 0), (.05, .04, 0), (.13, .2, 0)], [.02]*4, 900, 'rosa')], 1), ('BOLA3', [bola3((0, .1, 0), .1, 901, 'vinho')], 1)]
f = Folha(1300, 1320, papel=hx('bege'), S=2, semente=3)
for k, (n, L, e) in enumerate(IT):
    j = Folha(260, 320, papel=hx('bege'), S=2, semente=3); desenha(j, Cam3((.35, .62, -1.5), (0, .13, 0), 850, (130, 150)), leva(L, e=e)); letras(j, n, 130, 292, 17, '#2A241D', .13); x, y = k % 5*520, k//5*660; f.img[y+10:y+650, x:x+520] = j.img
f.salvar(os.path.join(A, 'catalogo.png'))
