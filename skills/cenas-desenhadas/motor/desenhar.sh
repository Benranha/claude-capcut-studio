#!/bin/zsh
# Acha um Python com numpy e roda o motor.
# Reel: zsh <skill>/motor/desenhar.sh prova | tudo | trecho A B | som      Outro arquivo: zsh <skill>/motor/desenhar.sh arquivo.py [args]
AQUI=${0:A:h}
for p in ~/venv-blender/bin/python python3 /opt/homebrew/bin/python3; do command -v $p >/dev/null 2>&1 && $p -c 'import numpy' 2>/dev/null && PY=($p) && break; done
[[ -z $PY ]] && PY=(uv run --no-project --with numpy python)
[[ $1 == *.py ]] && exec $PY "$@" || exec $PY $AQUI/reel.py "$@"
