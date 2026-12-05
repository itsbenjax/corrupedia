#!/bin/sh
# Muestra al agente lo que hicieron los demás. Claude Code lo ejecuta al iniciar
# la sesión (ver .claude/settings.json); otros agentes pueden ejecutarlo a mano.

cd "${CLAUDE_PROJECT_DIR:-$(git rev-parse --show-toplevel)}" || exit 0
git fetch --quiet --prune origin 2>/dev/null || echo "(No se pudo hacer git fetch; la bitácora puede estar desactualizada.)"

echo "== Bitácora de agentes: últimos 15 commits (sin merges) de todas las ramas remotas =="
git log --remotes=origin --no-merges -15 --date=short \
  --format='%h %ad %an — %s%n%(trailers:key=Agente,key=Tarea,key=Estado,key=Siguiente,key=Para,key=Bloqueos,key=Linear,key=Refs,separator=%x0a)%n' \
  2>/dev/null | sed -e 's/^\([A-Z][a-z]*:\)/    \1/'

if [ "$(git config core.hooksPath)" != ".githooks" ]; then
  echo "AVISO: el hook de commits no está activo. Ejecuta: git config core.hooksPath .githooks"
fi
echo "Protocolo completo en AGENTS.md. Busca los commits con «Para:» dirigido a ti."
