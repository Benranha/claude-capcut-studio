# Claude CapCut Studio

![Claude CapCut Studio](docs/social-preview.png)

Um estúdio de vídeo que você usa conversando. Você diz o que quer, em português
normal, e ele monta o projeto dentro do CapCut do seu Mac.

**Nunca usou algo assim? Vá direto para [COMECE-AQUI.md](COMECE-AQUI.md),**
ou abra o guia ilustrado em **[claude-capcut-studio.vercel.app](https://claude-capcut-studio.vercel.app)**.
É o passo a passo sem termo técnico, com os links de download do CapCut Desktop
e do Claude Code.

---

## Skill grátis: roteiro de Short

Não tem Claude Code? A skill `roteiro-de-short` funciona no claude.ai, inclusive no plano grátis.
Ela transforma um tema num roteiro de Short, Reels ou TikTok: gancho, cenas, o que aparece na tela e legenda do post.

1. Baixe [`skills-gratis/roteiro-de-short.zip`](skills-gratis/roteiro-de-short.zip).
2. No Claude, ligue **Execução de código e criação de arquivos** em Configurações › Capacidades.
3. Envie o ZIP na área de skills do Claude.
4. Peça: "faz um roteiro de Short sobre ...".

## Instalar

```bash
git clone --recurse-submodules https://github.com/Benranha/claude-capcut-studio ~/claude-capcut-studio
cd ~/claude-capcut-studio && ./instalar.sh
```

Um comando. Pode rodar de novo quando quiser: ele conserta o que falta e não
mexe no que já funciona.

## Usar

```bash
cd ~/claude-capcut-studio && claude
```

E pedir, com suas palavras:

```
monta um Short vertical do arquivo ~/Downloads/aula.mp4, com legendas
```

## O que ele faz

| Etapa | O que acontece |
| --- | --- |
| Planeja | entende o objetivo, o público, o formato e desenha as cenas |
| Pesquisa | busca referências e materiais, na nuvem da CapCut se você quiser |
| **Cria** | desenha cenas novas em HTML e renderiza em MP4 aqui mesmo, de graça |
| Traz | baixa o que veio da nuvem e registra tudo com conferência de integridade |
| Monta | transcreve a fala, corta pausas, legenda, põe trilha, títulos e câmera |
| Revisa | confere arquivos, duração, proporção e olha os quadros de verdade |
| Entrega | salva no CapCut, confirma backup e lista o que falta fazer à mão |

A transcrição roda no seu Mac, com Whisper. Nada de áudio sobe para a internet.

## Por dentro

Este repositório não reimplementa edição de vídeo. Ele orquestra dois projetos
de código aberto, incluídos como submódulos e sem modificação:

| Camada | Projeto | Papel |
| --- | --- | --- |
| Local | [capcut-mcp-kit](https://github.com/simopa/capcut-mcp-kit) | escreve projetos do CapCut Desktop no disco |
| Nuvem | [promptcut](https://github.com/dsbabbar/promptcut) | conta CapCut: gerar imagem e vídeo, templates, materiais |
| Desenho | [HyperFrames](https://github.com/heygen-com/hyperframes) | cenas em HTML renderizadas em MP4, local e grátis |

O projeto local do CapCut é a fonte de verdade do vídeo final. O rascunho de
nuvem é um ramo separado. A ponte entre os dois é só por arquivo.

```
CLAUDE.md          as regras que o Claude segue
.mcp.json          os servidores MCP deste projeto
skills/            as sete etapas, uma pasta cada
scripts/           preflight, manifest, mídia sintética, relatório (Node puro)
vendor/            os projetos de terceiros, como submódulos
docs/              limitações medidas, decisões com provas, exemplos de cena
```

## Limites, sem rodeio

A exportação do vídeo é manual no CapCut. O CapCut precisa estar fechado quando
o estúdio salva, e precisa ser reiniciado para ver um projeto novo. O estúdio
não altera volume de clipe que você mesmo colocou. Geração por IA na nuvem gasta
créditos da sua conta CapCut e sempre pede confirmação com o valor na tela.

A lista completa, medida e testada, está em [docs/LIMITACOES.md](docs/LIMITACOES.md).

## Licença

MIT. Veja [NOTICE](NOTICE) para os projetos de terceiros e suas licenças.
Não afiliado à CapCut nem à ByteDance.
