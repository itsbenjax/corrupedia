#!/bin/sh
# Reproduce las proyecciones mínimas del carril «autoridades», valida cada respuesta y compara las huellas.
#
# Uso (desde la raíz del repositorio):
#   sh knowledge/dominios/autoridades/evidencia/reproducir.sh              compara contra la evidencia registrada
#   sh knowledge/dominios/autoridades/evidencia/reproducir.sh <directorio> igual, dejando las proyecciones allí
#   REGISTRAR=1 sh knowledge/dominios/autoridades/evidencia/reproducir.sh  regenera la evidencia registrada
#   EVIDENCIA_REGISTRADA=<dir> sh …/reproducir.sh                         compara contra otra copia (prueba de fallo)
#
# Códigos de salida:
#   0  todas las respuestas son válidas y las huellas coinciden (o se registró evidencia nueva)
#   2  uso incorrecto
#   3  control de acceso (401, 403, 429 o CAPTCHA) o estado HTTP distinto de 200: detenido, sin reintento
#   4  alguna huella difiere de la evidencia registrada
#   5  la respuesta llegó desde un dominio que no está en la lista permitida (redirección)
#   6  la respuesta no tiene el tipo o la forma esperada (cabecera CSV, mínimo de filas, PDF)
#   7  la proyección contiene un patrón excluido (RUN, identificador de persona)
#   8  una tabla de Transparencia Activa cambió de estructura
#
# Reglas: una consulta a la vez, con pausa; cliente genérico sin datos de quien consulta; sin descargas masivas;
# no se solicita, compara ni guarda ningún identificador de persona; los PDF se resumen y se borran.
set -eu
AQUI=$(cd "$(dirname "$0")" && pwd)
REGISTRADA=${EVIDENCIA_REGISTRADA:-"$AQUI/proyecciones"}   # la variable solo se usa para probar el fallo por huella distinta
PAUSA=${PAUSA:-3}
PERMITIDOS="datosinfolobby.cplt.cl datos.cplt.cl datos.bcn.cl transparencia.providencia.cl firma.providencia.cl"

if [ "${REGISTRAR:-0}" = 1 ]; then
  [ $# -eq 0 ] || { echo "Con REGISTRAR=1 no se indica directorio." >&2; exit 2; }
  SALIDA="$REGISTRADA"
else
  SALIDA=${1:-$(mktemp -d)}
  mkdir -p "$SALIDA"
  SALIDA=$(cd "$SALIDA" && pwd)
  if [ "$SALIDA" = "$REGISTRADA" ]; then
    echo "La carpeta registrada no se usa como salida de una comprobación: se compararía consigo misma." >&2
    echo "Use otro directorio, o REGISTRAR=1 para regenerar la evidencia." >&2
    exit 2
  fi
fi
mkdir -p "$SALIDA"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

fallar() { echo "DETENIDO ($1): $2" >&2; exit "$1"; }

# validar <meta> <tipo esperado> <archivo> <etiqueta>   con meta = estado|tipo|url_final
validar() {
  estado=${1%%|*}; resto=${1#*|}; tipo=${resto%%|*}; final=${resto#*|}
  case "$estado" in
    200) ;;
    401|403|429) fallar 3 "$4 respondió $estado (control de acceso). No se reintenta ni se elude." ;;
    *) fallar 3 "$4 respondió $estado (error o tiempo agotado). Revisar a mano antes de repetir." ;;
  esac
  dominio=$(printf '%s' "$final" | sed -E 's#^[a-z]+://([^/:]+).*#\1#')
  ok=0; for d in $PERMITIDOS; do [ "$dominio" = "$d" ] && ok=1; done
  [ "$ok" = 1 ] || fallar 5 "$4 terminó en un dominio no permitido: $dominio"
  case "$tipo" in
    "$2"*) ;;
    *) fallar 6 "$4 devolvió «$tipo» y se esperaba «$2». Puede ser una página de error o de control de acceso." ;;
  esac
  if [ "$2" != application/pdf ] && grep -qiE 'captcha|access denied|acceso denegado' "$3"; then
    fallar 3 "$4 devolvió una página de control de acceso (CAPTCHA o denegación)."
  fi
}

# sparql <endpoint> <nombre de consulta>
sparql() {
  rq="$AQUI/consultas/$2.rq"
  esperada=$(sed -n '1s/^#! columnas=\(.*\) minimo=[0-9]*$/\1/p' "$rq")
  minimo=$(sed -n '1s/^#! columnas=.* minimo=\([0-9]*\)$/\1/p' "$rq")
  [ -n "$esperada" ] && [ -n "$minimo" ] || fallar 2 "La consulta $2 no declara columnas ni mínimo."
  meta=$(curl -sS -m 120 --max-redirs 2 -L -G "$1" --data-urlencode "query@$rq" -H 'Accept: text/csv' \
    -o "$TMP/$2.csv" -w '%{http_code}|%{content_type}|%{url_effective}')
  validar "$meta" text/csv "$TMP/$2.csv" "$1 ($2)"
  cabecera=$(head -1 "$TMP/$2.csv" | tr -d '\r')
  [ "$cabecera" = "$esperada" ] || fallar 6 "$2: cabecera «$cabecera», se esperaba «$esperada»."
  filas=$(tail -n +2 "$TMP/$2.csv" | grep -c . || true)
  [ "$filas" -ge "$minimo" ] || fallar 6 "$2: $filas filas, se esperaban al menos $minimo."
  if grep -qE '/persona/|infoprobidad/[0-9a-f]{32}"|[0-9]{1,2}\.?[0-9]{3}\.?[0-9]{3}-[0-9kK]"' "$TMP/$2.csv"; then
    fallar 7 "$2: la proyección contiene un identificador de persona o un patrón de RUN. No se guarda."
  fi
  mv "$TMP/$2.csv" "$SALIDA/$2.csv"
  sleep "$PAUSA"
}

# pagina <url> <archivo> <tipo esperado>
pagina() {
  meta=$(curl -sS -m 60 --max-redirs 2 -L "$1" -o "$2" -w '%{http_code}|%{content_type}|%{url_effective}')
  validar "$meta" "$3" "$2" "$1"
  sleep "$PAUSA"
}

# 1. InfoLobby
for c in il-01-clases il-02-institucion-piloto il-03-cargos il-04-registros-alcalde-agregado \
         il-05-registro-vigente il-06-audiencias-conteo il-07-audiencia-muestra; do
  sparql https://datosinfolobby.cplt.cl/sparql "$c"
done

# 2. InfoProbidad
for c in ip-01-clases ip-02-tipos-declaracion ip-03-institucion-piloto ip-04-declaraciones-cargo \
         ip-06-predicados-declaracion ip-07-cargos-alcalde; do
  sparql https://datos.cplt.cl/sparql "$c"
done

# 3. BCN (su robots.txt pide 10 segundos entre consultas)
sleep 10
sparql https://datos.bcn.cl/sparql bcn-01-clases-biografias

# 4. Transparencia Activa de la municipalidad piloto
TA=https://transparencia.providencia.cl/Carpeta/VerTabla
for t in 24067 24072 24071; do
  pagina "$TA/$t" "$TMP/$t.html" text/html
  python3 -I "$AQUI/extraer_tabla.py" "$t" "$TMP/$t.html" --minimo 1 > "$TMP/ta-$t.csv" || exit 8
  [ "$(tail -n +2 "$TMP/ta-$t.csv" | grep -c .)" = 1 ] || fallar 8 "La tabla $t ya no tiene una fila única."
  mv "$TMP/ta-$t.csv" "$SALIDA/ta-$t.csv"
done
for t in 24088 22957 24070; do
  pagina "$TA/$t" "$TMP/$t.html" text/html
  python3 -I "$AQUI/extraer_tabla.py" "$t" "$TMP/$t.html" --solo-total > "$TMP/ta-$t-total.csv" || exit 8
  mv "$TMP/ta-$t-total.csv" "$SALIDA/ta-$t-total.csv"
done

# 5. Documentos del mandato: se comprueba que sean PDF, se guarda la huella de los bytes y se borran.
{
  echo "documento,tabla,sha256,bytes"
  for par in "decreto-asuncion:24067" "acta-proclamacion:24072"; do
    nombre=${par%%:*}; tabla=${par##*:}
    url=$(python3 -I -c 'import csv,sys; print(list(csv.reader(open(sys.argv[1], encoding="utf-8")))[1][3])' "$SALIDA/ta-$tabla.csv")
    case "$url" in
      "http://firma.providencia.cl/dsign/cgi/sdoc.exe/sdoc/document?id="*) ;;
      *) fallar 5 "El enlace del documento $nombre no apunta al gestor documental municipal." ;;
    esac
    pagina "$url" "$TMP/$nombre.pdf" application/pdf
    [ "$(head -c 5 "$TMP/$nombre.pdf")" = "%PDF-" ] || fallar 6 "$nombre no es un PDF."
    bytes=$(wc -c < "$TMP/$nombre.pdf" | tr -d ' ')
    [ "$bytes" -ge 10000 ] || fallar 6 "$nombre pesa $bytes bytes; es demasiado pequeño para ser el documento."
    echo "$nombre,$tabla,$(shasum -a 256 "$TMP/$nombre.pdf" | cut -d' ' -f1),$bytes"
  done
} > "$TMP/ta-documentos.csv"
[ "$(grep -c . "$TMP/ta-documentos.csv")" = 3 ] || fallar 6 "No se obtuvieron las dos huellas de documentos."
mv "$TMP/ta-documentos.csv" "$SALIDA/ta-documentos.csv"

( cd "$SALIDA" && LC_ALL=C shasum -a 256 *.csv ) > "$TMP/HUELLAS.sha256"
mv "$TMP/HUELLAS.sha256" "$SALIDA/HUELLAS.sha256"

if [ "$SALIDA" = "$REGISTRADA" ]; then
  echo "Evidencia registrada de nuevo en $REGISTRADA. Revise el cambio antes de proponerlo."
  exit 0
fi
[ -f "$REGISTRADA/HUELLAS.sha256" ] || fallar 2 "No hay evidencia registrada contra la cual comparar."
if diff "$REGISTRADA/HUELLAS.sha256" "$SALIDA/HUELLAS.sha256"; then
  echo "Sin diferencias: las $(grep -c . "$SALIDA/HUELLAS.sha256") huellas coinciden con la evidencia registrada."
else
  echo "HUELLAS DISTINTAS. Proyecciones en $SALIDA." >&2
  echo "Los agregados (il-01, il-04, il-06, ip-01, ip-06, ip-07, bcn-01 y los totales ta-*-total) cambian cuando la" >&2
  echo "fuente se actualiza. Un cambio en un selector fijo (il-02, il-03, il-05, il-07, ip-02, ip-03, ip-04, ta-24067," >&2
  echo "ta-24071, ta-24072, ta-documentos) indica una corrección en la fuente y se investiga antes de usar el dato." >&2
  exit 4
fi
