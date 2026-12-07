# Guia técnico

Para o passo a passo simples, veja [COMECE-AQUI.md](COMECE-AQUI.md). Este arquivo é a explicação para quem programa.

Estúdio de produção e edição de vídeo dentro do Claude Code, com o CapCut Desktop como ambiente de edição e de entrega. Este repositório não reimplementa edição de vídeo: ele orquestra dois projetos de código aberto, incluídos como submódulos e sem modificação.

| Camada | Projeto | Papel |
| --- | --- | --- |
| Local | [capcut-mcp-kit](https://github.com/simopa/capcut-mcp-kit) | Escreve projetos do CapCut Desktop no disco: cortes, legendas, música, títulos, movimentos de câmera |
| Nuvem | [promptcut](https://github.com/dsbabbar/promptcut) | Conta CapCut: gerar imagem e vídeo, templates, materiais, rough cut por IA |

O projeto local do CapCut é a fonte de verdade do vídeo final. O rascunho de nuvem é um ramo separado. A ponte entre os dois é só por arquivo.

## Instalar

```bash
git clone --recurse-submodules <este repo> ~/claude-capcut-studio
cd ~/claude-capcut-studio
```

O backend local precisa de um venv com Python 3.14 (o 3.15 não tem wheel do `torch` fixado):

```bash
cd vendor/capcut-mcp-kit/vectcut-api
python3.14 -m venv venvs/$(date +%Y%m%d-%H%M%S) && ln -sfn venvs/* venv
./venv/bin/python -m pip install -r requirements.lock.txt -r requirements-whisper-mlx.lock.txt
cp config.json.example config.json
cd ../capcut-mcp-server && npm ci --ignore-scripts && npx tsc
```

O servidor MCP local já está declarado em `.mcp.json` como `capcut-local`, então basta aprovar ao abrir o Claude Code nesta pasta. O backend sobe sozinho na primeira chamada.

Para a camada de nuvem, instale o plugin e autentique:

```bash
claude plugin install promptcut --marketplace dsbabbar/promptcut
# depois, numa sessão: /mcp → capcut → Authenticate
```

## Usar

Abra o Claude Code nesta pasta e peça o vídeo. O `CLAUDE.md` define a ordem de trabalho e os limites. As skills ficam em `skills/`.

Checagem antes de escrever no CapCut:

```bash
node scripts/preflight.mjs
```

Mídia sintética para testar sem tocar em material real:

```bash
node scripts/synth-media.mjs --out test-media --seconds 20 --ratio 9:16
```

Para testar sem risco, aponte o backend para uma pasta de projetos de teste com a variável `CAPCUT_PROJECTS_DIR`.

## Estrutura

```
CLAUDE.md          regras do coordenador
.mcp.json          servidor MCP local (capcut-local)
skills/            as sete etapas: plan, research, create, ingest, edit, review, deliver
instalar.sh        instalador de um comando, pode rodar de novo
scripts/           preflight, manifest, mídia sintética, relatório (Node puro, sem dependências)
vendor/            promptcut e capcut-mcp-kit como submódulos
docs/              arquitetura, limitações, decisões, relatório da auditoria
tests/             node --test
```

## Avisos

A exportação do vídeo é manual no CapCut. O CapCut precisa ser reiniciado para ver um projeto novo. Nada é escrito com o CapCut aberto. Geração na nuvem gasta créditos da sua conta CapCut e sempre pede confirmação. Leia `docs/LIMITACOES.md`.

Licença MIT. Veja `NOTICE` para os projetos de terceiros e suas licenças. Não afiliado à CapCut nem à ByteDance.
