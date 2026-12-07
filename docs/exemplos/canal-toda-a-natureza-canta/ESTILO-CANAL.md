# Estilo do canal Toda a Natureza Canta

Referência de estilo do canal Toda a Natureza Canta.
     Não é uma composição: é o bloco que cada cena copia no seu próprio <style>,
     porque cada composição do HyperFrames é uma página completa e independente.

     Paleta (pôr do sol e arara):
       --azul-profundo #0F4260   fundo de noite
       --azul-escuro   #1F4E68   faixa de céu
       --azul-vivo     #1583A8   faixa de céu clara
       --laranja-queimado #EA6113  só sobre fundo escuro
       --laranja-sobre-creme #9C3E09  5,44:1 sobre o creme, usar sempre que o fundo for creme
       --laranja       #F88F22
       --dourado       #FBB931   destaque sobre azul, 6,14:1
       --oliva         #7A8F1F   NUNCA como texto sobre creme (2,92:1)
       --folha         #93AE23
       --creme         #FFE3B3   papel

     Fontes: Lora nos títulos, Carlito no texto.
     Estilo: recorte de papel em camadas, cantos arredondados, sem contorno,
     sombra dura deslocada (box-shadow 0 26px 0 rgba(15,66,96,.25)), textura com semente fixa.

     Regras que o verificador cobra:
       1. O quadro 0 é a miniatura: o essencial já tem que estar na tela em t=0.
       2. Contraste mínimo de 3:1, e 4,5:1 para texto corrido.
       3. Camadas que sangram para fora do quadro precisam de um #palco com overflow hidden.
       4. Nada de aleatório sem semente, relógio ou dado buscado durante a renderização.
       5. Em 9:16, nada essencial no quinto de baixo, no décimo de cima nem na borda direita.

