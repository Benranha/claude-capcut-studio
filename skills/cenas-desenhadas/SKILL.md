---
name: cenas-desenhadas
description: Desenha e anima cenas 3D com cara de lápis e aquarela para vídeos de explicação (Reels do Claude for Dummies e parecidos), com motor próprio em Python, sem app de 3D e sem IA de imagem. Transforma uma ideia difícil em objetos (mesa, folhas, robô, gavetas, cabos) que se movem no tempo da narração e entrega o Reel vertical com título, legenda, voz e sons. Use sempre que o Benjamim pedir cena desenhada, desenho, animação 3D, "aquele estilo da mesa", "estilo do robozinho", ilustrar ou explicar um tema com desenho, ou um Reel nesse estilo, e também quando pedir mudança nele (câmera, tamanho, cores, objetos, legenda), porque a mudança precisa ser gravada aqui.
---

# Cenas desenhadas para explicar

O foco é a **cena que explica uma ideia**. O robô é apoio: reage, mas quem conta a história são os objetos.

`SKILL` é esta pasta: `~/claude-capcut-studio/skills/cenas-desenhadas`. `REELS` é `~/claude-capcut-studio/skills/reels-claude-for-dummies`.

**Em Reel do Claude for Dummies, leia antes `REELS/PREFERENCIAS.md`:** fórmula do gancho, duração, voz e texto valem aqui também. Esta skill troca só o visual. Publicação segue `REELS/PUBLICAR.md` e só acontece com o ok dele.

## O que o Benjamim aprovou (23/12/2026)

- Objetos em 3D com contorno a lápis, aquarela e sombra. "Exatamente esse estilo aí."
- Imagem grande: a cena enche o espaço entre título e legenda.
- Título em cima, legenda na caixa preta, parte de baixo livre para os botões do Instagram.
- Cores do canal: bege, laranja, grafite. Azul, verde e amarelo só em objetos pequenos.
- É **um dos** estilos do canal, não o único: "a gente pode fazer vários tipos de vídeos". A tabela para escolher está em `REELS/PREFERENCIAS.md`.
- Desenho independente: sem Blender, HyperFrames ou IA de imagem. O ffmpeg só junta quadros e som.

Se ele pedir uma mudança que sirva para os próximos vídeos, faça no vídeo e grave aqui na mesma resposta: gosto nesta lista (troque a regra antiga, não acumule), técnica em `motor/`. Diga em uma linha o que mudou.

## Passo a passo

1. **Confira o fato primeiro**, em página oficial. O fato decide a metáfora. Na primeira versão da mesa as folhas simplesmente caíam. A ajuda do Claude diz que ele *resume* as mensagens antigas, então a cena mudou: as folhas viram um bloco "RESUMO" e um detalhe fica de fora. Conclusão sua que não está na página entra com "pode" e é avisada ao Benjamim.
2. **Escolha a metáfora** na tabela abaixo. Teste: dá para entender a cena sem som?
3. **Roteiro** em `falas.json`, uma fala por cena. Cada ponto final vira quase 1 s de silêncio na voz: use vírgula para encurtar. A duração só aparece ao narrar: 75 a 80 palavras dão uns 30 s. Se passou, corte uma cena do meio, nunca o gancho nem a resposta.
4. **Pasta do vídeo**, uma por vídeo: `cp -R SKILL/exemplos/claude-esquece ~/fila-tarefas/<slug>` e reescreva `falas.json` (a chave é o slug) e `cenas.py`.
5. **Narrar** com a voz do Benjamim no ElevenLabs, como no passo 5 de `REELS/SKILL.md` (`narrar_eleven.py`). Cada mudança de fala gasta crédito: feche o roteiro antes.
6. **Prova:** `zsh SKILL/motor/desenhar.sh prova` desenha 3 quadros por cena em menos de um minuto. Abra `saida/prova.png`. O motor avisa o que saiu do quadro; "EM CIMA" e "EMBAIXO" são sempre erro; dos lados, olhe e decida. Para rever alguns: `prova 0.5 3.9` (cena 0 na metade, cena 3 quase no fim). Confira assim também o **meio** de cada voo, queda e entrada: três quadros por cena não pegam peça atravessando outra.
7. **Só com a prova limpa, desenhe tudo no Modal, nunca no Mac** (pedido dele em 24/12/2026: "quero o Mac livre"): `modal run SKILL/motor/nuvem.py --tudo` e depois `zsh SKILL/motor/desenhar.sh som`, que junta voz e sons no Mac em segundos. Um Reel de 24 s levou 4 min e custou US$ 0,11. Diga o custo e espere o ok antes de rodar. Quadros soltos: `modal run SKILL/motor/nuvem.py --quadros "10,60/200"`, que grava em `quadros-nuvem/`. A voz dele não sobe. Os comandos `tudo`, `continua` e `trecho` do `desenhar.sh` desenham no Mac: só se ele pedir. Dá para interromper e seguir depois com `continua`, desde que `cenas.py`, a voz e a pasta `quadros` não tenham mudado (a prova também grava ali: não rode no meio). Para refazer só um pedaço: `trecho 4 5`. Para mexer só no áudio: `som`.
8. **Confira `saida/folha.png`** e abra o MP4 na tela dele. Diga que você não ouviu a voz. Quando ele perguntar do render, abra os quadros novos.

## Qual desenho para qual explicação

| Para explicar | Metáfora | Movimento que conta a história |
| --- | --- | --- |
| Limite, memória, espaço | mesa com folhas | enche, empurra, algo cai |
| Conexão entre coisas (MCP, integrações) | robô com cabos até envelope, calendário, pasta | o cabo encaixa e o objeto acorda |
| Passo a passo guardado (Skills) | livro de receita e panela | página vira, ingrediente entra |
| Processo, automação | máquina com esteira | entra papel, sai livro |
| Comparação, antes e depois | duas pilhas lado a lado | uma cresce, a outra para |
| Organização (Projetos) | armário com gavetas | gaveta abre, pastas aparecem |

Os objetos das seis estão prontos na lista abaixo, e `exemplos/seis_cenas.py` mostra cada cena parada, com câmera própria. Para tema novo, procure um objeto que a pessoa tem em casa e pergunte o que acontece com ele quando o problema aparece. Uma ideia por cena.

## Como escrever o `cenas.py`

O exemplo aprovado é o melhor guia: `exemplos/claude-esquece/cenas.py`. Ele define `TITULO` (duas linhas), `FUNDO` (`bege` ou `laranja` por cena), `CENAS` (uma função por fala) e `SONS`.

```python
def gaveta_abre(q, i):                      # q = quadro atual, i = número da cena
    c = w(i, 'gaveta')                      # quadro em que a voz diz "gaveta"
    ab = .34*sv((q-c)/10)                   # abre em 10 quadros, macio
    return cena(leva(armario(ab, nomes=('CASA', 'ESCOLA', 'LOJA')), (-.28, 0, 0))+bot('feliz', .42, 0, -.05, 15), CAM_ALTA)
```

- **Tempo:** 24 quadros por segundo. `w(i, 'palavra')` dá o quadro em que a voz diz a palavra (com acento; maiúscula não importa); `w(i, 'palavra', 1)` é a segunda vez. `QI[i]` é o quadro em que a cena começa. `sv(t)` anda macio de 0 a 1, `mola(q, c)` entra com balanço (passa um pouco de 1: deixe folga em volta), `pula(q, c)` faz pular.
- **Medidas:** em metros. x para a direita, y para cima, z para o fundo. O chão é y=0 e o tampo da mesa é `TAMPO`. Com a `CAM_MESA` cabem uns 1,5 m de largura e 1,1 m de altura; com a `CAM_CHAO`, só 0,55 m de altura.
- **Objetos** (veja `exemplos/catalogo.png`), todos com a base em y=0: `robo mesa luminaria caneca livro receita panela esteira maquina armario`, `pilha(n)`, `cabo(a, b, cor)`, `folha`, `balao(cor)`. `envelope`, `calendario` e `pasta` recebem o **centro** em `c=`. O armário é `armario(aberta, qual, nomes, pastas)`.
- **Posicionar:** `leva(pecas, (x, y, z), rot('y', graus), escala)`.
- **Criar objeto:** `caixa(centro, (larg, alt, prof), cor)`, `cil(a, b, raio, cor, raio2)`, `tubo3(pontos, raios, novo_id(), cor)`, `bola3(centro, raio, novo_id(), cor)`. Texto em qualquer caixa: `pinta=escrito([(texto, x, y, altura, cor, 1)])`, medido a partir do centro da face.
- **Prontos para usar:**

| Função | O que faz |
| --- | --- |
| `bot(humor, x, y, z, vira, tomba, e)` | robô `'feliz'` ou `'triste'`; y=.50 na mesa, 0 no chão |
| `mesa_posta(lampada, xicara)` | mesa do canal, com ou sem os enfeites |
| `L += voa(q, c, (x, y, z), giro, destaque)` | folha chega e pousa no quadro c |
| `L += cai(q, c, (x, y, z), (x, z), giro)` | folha escorrega para a esquerda e pousa no chão 30 quadros depois |
| `placa(texto)` | bloco amarelo deitado com nome |
| `cartaz([linhas], (larg, alt), borrado=1)` | cartão em pé; borrado para a promessa |
| `duvida(f, c, x, y, z, q)` | interrogação, dentro do `extra` |
| `balao_fala(f, texto, e, riscado)` | fala no alto da tela, lugar fixo, dentro do `extra` |
| `cena_resposta(q, i, [(texto, quadro, cor)])` | fundo laranja, cartão para print, até 6 linhas; ponha a primeira linha logo no começo |
| `cena_final(q, i, palavra, frase, quadro, quadro)` | "COMENTA", a palavra e o que a pessoa recebe |

`extra` é o terceiro item de `cena(L, camera, extra)`: `lambda f, c: duvida(f, c, q=q)` desenha por cima da cena.

- **Câmeras:** `CAM_MESA`, `CAM_PERTO`, `CAM_BALAO` (sobra espaço em cima), `CAM_CHAO` (objetos baixos no chão), `CAM_ALTA` (armário, máquina, pilha), `CAM_CARTAO`. `mistura(A, B, t)` vai de uma à outra. Câmera própria é `(V3(posição), V3(alvo))`: alvo mais alto desce a cena, posição mais longe diminui tudo.
- **Sons:** `papel toque desliza cai triste alegre`, como `('papel', quadro)`. A troca de cena já tem som.
- **Texto na cena:** sempre em maiúsculas, curto. As letras são desenhadas à mão pelo motor; se faltar um símbolo ele avisa.

## Cuidados que vieram de erro

- Primeiro quadro já com a imagem principal: ele é a capa e o gancho.
- Cor é informação: a peça importante é a única laranja da mesa, e fica inteira no quadro.
- Objeto novo que ficou bom vai para `motor/oficina.py`, e depois rode `desenhar.sh SKILL/exemplos/catalogo.py`.
- Vídeo aprovado com ideia nova: guarde `falas.json` e `cenas.py` em `exemplos/<slug>/`.
- O repositório é público: nada de senha, dado de seguidor ou mídia pesada. Commit só quando ele pedir.

## Histórico

- 23/12/2026: skill criada depois do Reel "Por que o Claude esquece o começo".
