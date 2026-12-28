# Preferências do Benjamim para os Reels

Arquivo vivo. Regra nova substitui a antiga. As instruções de como atualizar estão no `SKILL.md`.

## Fórmula do gancho (em todo Reel)

1. **Gancho, 0 a 3 s:** pergunta direta, sobre uma situação que a pessoa reconhece.
2. **Promessa:** algo que só aparece no fim, com o item **borrado** na tela.
3. **Erro comum:** o que todo mundo faz, **riscado**.
4. **Reengate, perto da metade:** "falta uma frase", "mas tem um detalhe".
5. **Resposta só no fim,** em **fundo laranja**, pronta para print. Pode vir mais uma cena curta que revela o borrado.
6. **Final:** "Comenta PALAVRA", com a DM já escrita.

- **Reel em história:** quando o tema tem uma situação e um personagem, use as sete batidas do `HISTORIA.md` no lugar dos passos 2 a 5.
- Nunca adiantar a resposta. Para encurtar, corte o meio.
- Imagem concreta desde o primeiro quadro.
- Roteiro que ele traz pronto pode fugir da fórmula: siga o dele.

## Duração e ritmo

- Alvo: 25 a 30 s. Em história, 40 a 50 s. Só passa disso se o roteiro dele pedir.
- Ritmo de fala: 3,8 a 4 palavras por segundo (história: 3,1 a 3,6), medido depois de narrar.

## Voz e texto

- Voz: **"minha voz2OG"**, a voz do Benjamim no ElevenLabs, modelo Eleven v4. É a final de todo Reel. O código dela está em `PUBLICAR.md`.
- Antes de narrar, confira os créditos: cada letra gasta meio crédito (25 s de fala, uns 220). Gere o texto inteiro de uma vez e só depois de fechar o roteiro.
- Se faltar crédito, avise e pergunte. Não troque de voz por conta própria.
- Português simples, para quem não sabe nada de tecnologia, do jeito que se fala.
- Sem travessão. Sem frase genérica de IA.
- **Texto na tela, em todo estilo menos a cena desenhada e o 3D Premium:** a fala aparece grande no alto, palavra por palavra, com a já dita em cinza e **moldura quadrada na palavra-chave**. Sem título parado e sem caixa preta. Uma ou duas molduras por fala. Nos cartões, é o campo `chaves` do `cenas.mjs`.
- **No 3D Premium (preto e branco),** o texto são duas linhas centralizadas embaixo do objeto, fina em cima e negrito embaixo, sem moldura (`PB.md`).
- Dizer o que funciona no plano grátis, só quando confirmado. Fonte na tela ou na legenda quando houver dado.

## Capa

- No 3D Premium a capa é preta e branca e sem moldura (`PB.md`). O resto desta lista vale igual.
- Todo Reel tem **capa planejada**, feita à parte. Nunca um quadro solto do vídeo.
- Uma pergunta ou frase de até 7 palavras, enorme, em três linhas, com a moldura na última. É o gancho, sem entregar a resposta.
- Um objeto só, grande, que mostra o assunto. Em Reel 3D, a cena vem do próprio motor.
- Tudo dentro do corte 3:4 da grade. Confira a folha `capas.png`: tem que dar para ler pequena.
- Alterne o fundo com as capas vizinhas da agenda (laranja, grafite, bege).
- Não repita a frase de um Reel que já saiu.

## Estilos do canal

**Toda vez que ele pedir Reel, pergunte o tipo de cada um antes de produzir.** Vale para um Reel só e para lote: num lote, faça uma pergunta só, com um tipo por Reel. Os três tipos da pergunta:

- **Normal:** o mais simples, de texto e cartões.
- **3D:** o 3D liso, do robozinho de brinquedo.
- **3D Premium:** o preto e branco com um objeto grande por cena, filmado (Mini Revólver) ou modelado em 3D (Claude Duet).

Pode dizer em uma linha qual você sugere para cada um e por quê, mas quem escolhe é ele. Se ele já disse o tipo de um Reel no pedido, não pergunte de novo desse. Num lote, dá para misturar. Cena desenhada e motion design continuam existindo, mas só entram quando ele pedir pelo nome.

| Estilo | Combina com | Como fazer |
| --- | --- | --- |
| **Normal** (texto e cartões) | novidade, aviso, lista, tela do Claude, vídeo com pressa | esta skill |
| Cena desenhada em 3D (lápis e aquarela, robozinho) | explicar uma ideia ou como algo funciona | skill `cenas-desenhadas` (no Modal: uns 4 min, US$ 0,11) |
| **3D** (3D liso: robozinho de brinquedo, câmera que corre) | novidade, ferramenta grátis, passo a passo, tema de data; é o mais usado desde 24/12 | `LISO.md` e `gerador/liso/` (no Modal: US$ 0,03 a 0,07) |
| Motion design (título palavra a palavra, moldura, um objeto vira a próxima cena) | lista de dicas, passo a passo, explicar conceito | `MOTION.md`, `gerar-motion.mjs` e `nuvem-motion.py` |
| **3D Premium** (preto e branco: um objeto grande, duas linhas de texto, fundo escuro e claro alternando) | produto de verdade, propaganda, comparação; aplicativo ou história curta contada com objetos | `PB.md`; filmado: `exemplos/pb-mini-revolver/`; modelado: `exemplos/pb-claude-duet/` (no Modal: uns US$ 0,90 por 35 s) |

A fórmula do gancho, a voz e a duração valem para todos. Estilos em 3D, desenho e motion saem no Modal, nunca no Mac: diga o custo e espere o ok antes do vídeo inteiro. Mudança que passe do valor aprovado: diga o custo a mais antes de gerar.

## Temas

- Ele prefere "algo que o Claude pode fazer": um site que o Claude cria e publica, um projeto grátis do GitHub que ele roda, uma tarefa do dia a dia resolvida.
- Projeto do GitHub: confira licença, riscos e se é grátis, e conte o risco no vídeo. Gancho que combina: "E se você...?".
- **"Salva e não consegue" (prioridade):** coisa que todo mundo amaria fazer, salva o vídeo e trava na hora. Objeto que a pessoa já tem em casa (Alexa, TV, celular velho) + resultado que parece mágica + o Claude faz a parte difícil + link e pedido pronto na DM. Lista em `~/fila-tarefas/ideias-salva-e-nao-consegue.md`. Teste o projeto antes de gravar.
- **Série "salva e não consegue", regras de 26/12/2026** (valem no lugar da fórmula do gancho): prova real nos 3 primeiros segundos; nome do projeto na tela; requisito e risco principais na narração; pedido pronto na legenda; cartão final salvável por uns 2 s; final "Salva para..." ou "Manda para...", sem "Comenta PALAVRA"; link do projeto na bio no dia. Entre dois projetos mais difíceis, um Reel de uso direto e grátis do Claude. Só gravar depois do teste. Roteiros em `~/fila-tarefas/roteiros-salva-producao.md`.
- Antes de propor, veja o que já saiu e o que está agendado. Mesmo assunto, só depois de umas semanas; assuntos vizinhos, com pelo menos uma semana entre eles.

## Visual (estilo texto e cartões)

- Bege #F4ECE1, laranja #D86439, grafite #1F1B15, fonte Inter.
- Texto com moldura no alto (regra acima), rodapé "Claude For Dummies".
- Whoosh discreto na troca de cena.

## Histórico

- 22/12/2026: ganchos do lote 5 refeitos para seguir a fórmula acima.
- 22/12/2026: "eu quero mudar e mostrar a resposta so depois mesmo". Resposta fica no fim; versões curtas de 25 a 28 s aprovadas.
- 23/12/2026: Reel do presente de Natal, com roteiro dele (42 s), aprovado. Virou o exemplo `novidade-do-claude`.
- 23/12/2026: "vai ser um dos padrões do canal, a gente pode fazer vários tipos de vídeos". Cena desenhada entrou como segundo estilo.
- 23/12/2026: pediu esta skill, e que ela se atualize a cada mudança que ele pedir.
- 24/12/2026: "usa essa voz do eleven labs nos meus videos a partir de agora" ("minha voz OG"). Substitui o Antonio e o clone local.
- 24/12/2026: mandou um Reel de referência sobre tirar a cara de IA dos vídeos e pediu "aprende". Virou `MOTION.md`, como mais um estilo.
- 24/12/2026: "Faz nesse modelo e na voz": lote de janeiro em motion design, com a "minha voz OG". Gerador criado.
- 24/12/2026: "Eu quero um video nesse modelo" e, à noite, "com aqueles itens em 3D". O 3D liso entrou como estilo, com `LISO.md` e motor próprio.
- 24/12/2026: "quero que seja mais algo que o claude pode fazer". Virou a seção Temas.
- 25/12/2026: "faltou aquela legenda como quadrado". Texto palavra a palavra com moldura virou padrão também nos cartões.
- 25/12/2026: "tenta fazer uma capa planejada" e "colocar capa em todos os outros vídeos também". Criado `gerador/capa.mjs`.
- 25/12/2026: "usa essa aqui da próxima vez" ("minha voz2OG"). Substitui a "minha voz OG" nos vídeos novos.
- 25/12/2026: "aprende a fazer um storytelling assim nos vídeos", com um Reel de referência. Criado `HISTORIA.md`.
- 25/12/2026: "tenta começar com uma frase de efeito que segure a pessoa". Abertura dos Reels em história.
- 25/12/2026: "coisas que todo mundo amaria fazer, salva o vídeo mas não consegue, tipo o da Alexa e o da TV Detox". Virou prioridade em Temas, com pesquisa diária.
- 26/12/2026: mandou os seis roteiros ajustados, com prova real no começo e final de salvar ou mandar. Virou a regra da série em Temas.
- 27/12/2026: "Eu quero um vídeo completo, baseado nesse modelo", com um Reel de referência em preto e branco, e depois "Adiciona esse modelo na skill de vídeos para instagram". Criado `PB.md`, como mais um estilo; o texto dele é exceção à regra da moldura.
- 27/12/2026: "toda vez que eu for pedir para fazer qualquer tipo de reel, ele pergunta qual vai ser cada tipo de cada reel". Os tipos da pergunta: Normal, 3D e 3D Premium (o novo, do Mini Revólver). Substitui a regra de só sugerir um estilo.
- 27/12/2026: "quero fazer o do duet no 3d premium", "coloca o do claude e o do claude duet no video mesmo" e "atualiza a skill com o que aprendemos no 3d premium". O `PB.md` ganhou o jeito modelado em Blender, a regra das logos e do nome grande, e o exemplo `pb-claude-duet`.
- 28/12/2026: "no video do duet faltou os efeitos sonoros dos elementos". No 3D Premium, todo objeto que se mexe tem o seu som (`PB.md`, seção Som).
