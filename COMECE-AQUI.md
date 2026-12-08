# Comece aqui

Este é um estúdio de vídeo que você usa **conversando**. Você fala o que quer, em
português normal, e ele monta o vídeo dentro do CapCut do seu computador.

Não precisa saber programar. Precisa saber copiar, colar e apertar Enter.

Prefere ver com botão de copiar em cada comando? O mesmo passo a passo está em
**https://claude-capcut-studio.vercel.app**

---

## O que ele faz

Pense num ajudante de edição que:

- **escuta** o seu vídeo e escreve tudo o que foi falado
- **corta** os silêncios e as pausas sozinho
- **escreve as legendas** no tempo certo de cada palavra
- **desenha cenas novas**, como aberturas, títulos e gráficos, que não existiam
- **põe música** e organiza tudo numa linha do tempo
- **entrega um projeto do CapCut** que você abre e termina do seu jeito

Ele não publica nada e não exporta o vídeo final. Quem aperta "exportar" é você.

---

## Instalar, uma vez só

### Passo 1: abra o Terminal

O Terminal é um aplicativo que já vem no Mac. Aperte `Command + espaço`, escreva
`Terminal` e dê Enter. Vai abrir uma janela com texto. É nela que você vai colar
os comandos.

### Passo 2: cole este comando e dê Enter

```
git clone --recurse-submodules https://github.com/Benranha/claude-capcut-studio ~/claude-capcut-studio
```

### Passo 3: cole este e dê Enter

```
cd ~/claude-capcut-studio && ./instalar.sh
```

Agora espere. Pode demorar de 3 a 10 minutos na primeira vez, porque ele baixa
bastante coisa. Vai aparecendo o que está acontecendo, passo a passo.

No fim ele escreve **PRONTO** em verde. Se escrever algo em vermelho, leia a
mensagem: ela diz exatamente o que fazer e qual comando colar.

### Passo 4: feche o CapCut

Esta é a regra mais importante de todas, e está explicada mais abaixo.

---

## Usar, todo dia

### Passo 1: abra o Terminal nesta pasta

```
cd ~/claude-capcut-studio && claude
```

### Passo 2: na primeira vez, ele pergunta se pode usar o `capcut-local`

Responda que sim. É o motor que escreve os projetos no CapCut.

### Passo 3: peça o que você quer, escrevendo normal

Alguns exemplos que funcionam:

```
monta um Short vertical do arquivo ~/Downloads/aula.mp4, com legendas
```

```
pega os 40 segundos mais fortes desse vídeo e faz um Short com legenda grande
```

```
cria uma abertura animada de 8 segundos para o meu canal, nas minhas cores
```

```
põe essa música de fundo e deixa ela baixinha enquanto eu falo
```

Não precisa falar bonito. Fale como falaria com uma pessoa.

### Passo 4: abra o CapCut e termine

Quando ele disser que salvou, **feche o CapCut e abra de novo**. O projeto novo
aparece na lista. Dali em diante você edita e exporta normalmente.

---

## As três regras que evitam 90% dos problemas

### 1. O CapCut tem que estar FECHADO quando ele salva

O CapCut guarda o projeto na memória e grava por cima quando fecha. Se ele
estiver aberto, o estúdio se recusa a salvar, de propósito, para não perder o
seu trabalho.

Se ele pedir para você fechar o CapCut, feche mesmo. Não tem jeito de pular.

### 2. Depois de salvar, feche e abra o CapCut

O CapCut só olha a lista de projetos quando ele inicia. Projeto novo não aparece
sozinho. Feche e abra.

### 3. Quem exporta o vídeo é você

O estúdio monta o projeto. O botão de exportar é no CapCut, com você. Isso é de
propósito: assim você sempre vê o resultado antes de ele virar arquivo.

---

## O que ele precisa de você

| Para fazer isso | Você precisa dar isso |
| --- | --- |
| Cortar e legendar um vídeo | o arquivo de vídeo |
| Pôr música | o arquivo de música, seu ou de uma biblioteca |
| Desenhar cenas novas | só a ideia, ele desenha |
| Narração com a sua voz | a gravação, em arquivos separados por cena |
| Gerar imagem ou vídeo por IA | uma conta CapCut, e isso gasta créditos |

Música da biblioteca do CapCut não pode ser baixada, então para a trilha use um
arquivo seu ou música livre de direitos.

---

## Quando alguma coisa dá errado

Antes de qualquer coisa, cole isto no Terminal:

```
cd ~/claude-capcut-studio && node scripts/preflight.mjs
```

Ele responde o que está travando. Os casos comuns:

| O que aparece | O que fazer |
| --- | --- |
| "o CapCut Desktop está aberto" | feche o CapCut |
| "backend do kit não respondeu" | normal quando ninguém está trabalhando; ele sobe sozinho |
| "só X GB livres em disco" | libere espaço, o estúdio precisa de uns 4 GB |
| "pasta de projetos não existe" | instale o CapCut e abra ele uma vez |

Se nada resolver, rode `./instalar.sh` de novo. Ele conserta o que estiver
quebrado e não mexe no que está bom.

---

## Coisas que ele NÃO faz

É importante saber, para você não ficar esperando:

- **não exporta o vídeo**, quem exporta é você no CapCut
- **não publica** em lugar nenhum
- **não muda o volume** de um clipe que você mesmo colocou, só cria faixas novas
- **não faz filtro de cor, figurinha nem remoção de fundo**, isso é no CapCut
- **não desenha pessoa realista**, cena com gente e câmera real precisa de
  filmagem sua ou de um gerador de vídeo por IA

---

## Uma dica que vale ouro

Quando ele terminar, **confira no celular** antes de publicar, principalmente se
for Short. A faixa de baixo da tela fica coberta pelos botões do aplicativo, e
legenda ali some.

---

## Quer entender por dentro?

- `GUIA.md` tem a explicação técnica, para quem programa.
- `docs/LIMITACOES.md` lista tudo que o estúdio não faz, medido e testado.
- `docs/DECISOES.md` conta cada erro que apareceu e como foi resolvido.
