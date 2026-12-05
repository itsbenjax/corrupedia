#!/bin/sh
# Valida que un mensaje de commit cumpla el protocolo de AGENTS.md.
# Uso: scripts/validar-commit.sh <archivo-con-el-mensaje>

archivo="$1"
if [ -z "$archivo" ] || [ ! -f "$archivo" ]; then
  echo "Uso: $0 <archivo-con-el-mensaje>" >&2
  exit 2
fi

# Quita los comentarios y lo que haya bajo la línea de tijeras de git.
mensaje=$(sed -e '/^# ------------------------ >8 ------------------------/,$d' -e '/^#/d' "$archivo")
asunto=$(printf '%s\n' "$mensaje" | sed -n '/./{p;q;}')

case "$asunto" in
  "Merge "*|"Revert "*|"fixup! "*|"squash! "*|"amend! "*) exit 0 ;;
esac

trailers=$(printf '%s\n' "$mensaje" | git interpret-trailers --parse)

faltan=""
for clave in Agente Estado Siguiente; do
  printf '%s\n' "$trailers" | grep -qi "^$clave:" || faltan="$faltan $clave"
done

estado=$(printf '%s\n' "$trailers" | grep -i '^Estado:' | head -n1 | sed 's/^[^:]*:[[:space:]]*//' | tr '[:upper:]' '[:lower:]')

error=0
if [ -n "$faltan" ]; then
  echo "Commit rechazado: faltan los trailers:$faltan" >&2
  error=1
fi
if [ -n "$estado" ]; then
  case "$estado" in
    completo|parcial|bloqueado) ;;
    *) echo "Commit rechazado: Estado debe ser completo, parcial o bloqueado (llegó «${estado}»)." >&2; error=1 ;;
  esac
fi

if [ "$error" -ne 0 ]; then
  echo "Asunto: $asunto" >&2
  echo "Revisa el formato en AGENTS.md, sección «Al hacer commit»." >&2
  exit 1
fi
