#!/bin/zsh
# Instalador do Claude CapCut Studio. Um comando só: ./instalar.sh
#
# Pode rodar de novo quando quiser. Ele confere o que falta, instala o que falta
# e não mexe no que já está funcionando.

set -e
REPO="$(cd "$(dirname "$0")" && pwd)"
KIT="$REPO/vendor/capcut-mcp-kit"
cd "$REPO"

verde()   { print -P "%F{green}$1%f" }
amarelo() { print -P "%F{yellow}$1%f" }
vermelho(){ print -P "%F{red}$1%f" }
titulo()  { print ""; print -P "%B==> $1%b" }

falhou() { vermelho "
PAROU AQUI: $1
"; exit 1 }

titulo "1 de 6: conferindo o que você já tem"

[[ "$(uname -s)" == "Darwin" ]] || falhou "Este estúdio só roda em Mac."

faltando=()
for programa in node npm ffmpeg ffprobe git uvx; do
  command -v $programa >/dev/null || faltando+=$programa
done
if (( ${#faltando} )); then
  vermelho "Faltam estes programas: ${faltando[*]}"
  print "
Para instalar, cole isto no Terminal e espere acabar:

    brew install node ffmpeg git uv

Se der erro dizendo que 'brew' não existe, instale o Homebrew primeiro,
seguindo as instruções de https://brew.sh e depois rode ./instalar.sh de novo.
"
  exit 1
fi
verde "   Node, ffmpeg, git e uv: tudo no lugar."

# O backend precisa do Python 3.14. O 3.15 não serve: as versões de torch e mlx
# que a transcrição usa ainda não têm pacote pronto para ele no Mac com chip Apple.
PY=""
for candidato in python3.14 python3.13 python3.12; do
  command -v $candidato >/dev/null && { PY=$(command -v $candidato); break }
done
if [[ -z "$PY" ]]; then
  vermelho "Não achei um Python entre 3.12 e 3.14."
  print "
Cole isto no Terminal e espere acabar:

    brew install python@3.14

Depois rode ./instalar.sh de novo.
"
  exit 1
fi
verde "   Python: $($PY --version) em $PY"

if [[ -d "/Applications/CapCut.app" ]]; then
  verde "   CapCut: instalado."
else
  amarelo "   CapCut não encontrado em Aplicativos."
  amarelo "   Baixe em https://www.capcut.com e abra uma vez antes de usar o estúdio."
fi

livre_gb=$(df -g "$HOME" | awk 'NR==2 {print $4}')
if (( livre_gb < 4 )); then
  amarelo "   Só restam ${livre_gb} GB livres no disco. O estúdio precisa de uns 4 GB."
  amarelo "   Vale liberar espaço antes de continuar."
else
  verde "   Disco: ${livre_gb} GB livres."
fi

titulo "2 de 6: baixando as peças de dentro (submódulos do git)"
if [[ ! -f "$KIT/setup.sh" ]]; then
  git submodule update --init --recursive
fi
verde "   Peças no lugar."

titulo "3 de 6: preparando o motor de edição (pode demorar uns minutos)"
cd "$KIT/vectcut-api"
if [[ -x venv/bin/python ]] && venv/bin/python -c "import flask, mlx_whisper" >/dev/null 2>&1; then
  verde "   Já estava pronto, pulei."
else
  mkdir -p venvs
  AMBIENTE="venvs/$(date +%Y%m%d-%H%M%S)"
  $PY -m venv "$AMBIENTE"
  "$AMBIENTE/bin/python" -m pip install -q --upgrade pip
  print "   Instalando as bibliotecas. Esta é a parte demorada, pode levar de 3 a 10 minutos."
  "$AMBIENTE/bin/python" -m pip install -q -r requirements.lock.txt
  if [[ "$(uname -m)" == "arm64" ]]; then
    "$AMBIENTE/bin/python" -m pip install -q -r requirements-whisper-mlx.lock.txt
  else
    "$AMBIENTE/bin/python" -m pip install -q "faster-whisper>=1.0,<2"
  fi
  ln -sfn "$AMBIENTE" venv
  venv/bin/python -c "import flask, imageio, requests, json5" || falhou "o motor de edição não ficou bom"
  verde "   Motor de edição pronto."
fi
[[ -f config.json ]] || cp config.json.example config.json

titulo "4 de 6: preparando o tradutor entre o Claude e o motor"
cd "$KIT/capcut-mcp-server"
if [[ -f dist/index.js ]] && [[ -d node_modules ]]; then
  verde "   Já estava pronto, pulei."
else
  npm ci --silent --ignore-scripts
  npx tsc
  chmod +x dist/index.js
  verde "   Tradutor pronto."
fi

titulo "5 de 6: preparando o desenhista de cenas (HyperFrames)"
cd "$REPO"
if node vendor/promptcut/scripts/motion.mjs setup 2>/dev/null | grep -q '"ready": *true'; then
  verde "   Desenhista pronto."
else
  amarelo "   Não consegui preparar o HyperFrames agora."
  amarelo "   O resto do estúdio funciona. Para tentar de novo depois:"
  amarelo "   node vendor/promptcut/scripts/motion.mjs setup"
fi

titulo "6 de 6: apontando o Claude para esta pasta"
# O arquivo .mcp.json diz ao Claude onde estão os motores. Os caminhos mudam de
# computador para computador, então ele é escrito aqui, com os caminhos deste Mac.
HF="$HOME/.cache/promptcut/hyperframes-0.8.185/node_modules/.bin/hyperframes"
cat > "$REPO/.mcp.json" <<FIM
{
  "mcpServers": {
    "capcut-local": {
      "command": "node",
      "args": ["$KIT/capcut-mcp-server/dist/index.js"],
      "env": {
        "CAPCUT_API_URL": "http://localhost:9001"
      }
    },
    "mcp-video": {
      "type": "stdio",
      "command": "uvx",
      "args": ["--from", "mcp-video", "mcp-video"],
      "env": {
        "MCP_VIDEO_HYPERFRAMES_COMMAND": "$HF"
      }
    }
  }
}
FIM
node -e 'JSON.parse(require("fs").readFileSync(".mcp.json","utf8"))' || falhou "não consegui escrever o .mcp.json"
verde "   Pronto, apontando para $REPO"

titulo "Conferindo se está tudo de pé"
node scripts/preflight.mjs > /tmp/estudio-preflight.json 2>/dev/null || true
node -e '
const r = JSON.parse(require("fs").readFileSync("/tmp/estudio-preflight.json", "utf8"));
console.log("   pasta de projetos do CapCut: " + r.pasta_de_projetos);
console.log("   espaço livre: " + r.disco_livre_gb + " GB");
' 2>/dev/null || true
npm test --silent >/dev/null 2>&1 && verde "   Testes do estúdio: passaram." || amarelo "   Testes do estúdio: deram problema, rode npm test para ver."

print ""
verde "========================================"
verde " PRONTO. O estúdio está instalado."
verde "========================================"
print "
Agora faça assim:

  1. Abra o Terminal nesta pasta e escreva:  claude
  2. Quando ele perguntar se pode usar o servidor 'capcut-local', responda que sim.
  3. Peça o que você quer, com suas palavras. Por exemplo:

       monta um Short vertical do arquivo ~/Downloads/aula.mp4, com legendas

Falta só uma coisa, e ela é opcional: a conta CapCut na nuvem, que serve para
gerar imagem e vídeo por inteligência artificial. Para ligar:

    claude plugin install promptcut --marketplace dsbabbar/promptcut

e depois, dentro do claude, escreva /mcp, escolha capcut e entre na sua conta.

Leia o COMECE-AQUI.md se quiser o passo a passo com desenho.
"
