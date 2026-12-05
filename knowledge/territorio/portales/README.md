# Portales municipales de Chile

Corte de consulta **2026-12-05**, responsable **Sol portales**. El padrón cubre 346 comunas y 345 entidades. La consulta usa el CUT municipal según el campo `municipio_cut` del padrón. Antártica (`12202`) se vincula a Cabo de Hornos (`12201`), que se cuenta una vez.

## Resultados

| Resultado de portada | Entidades |
| --- | ---: |
| Verificada por identidad y señales institucionales | 191 |
| Descubierta, con verificación pendiente | 124 |
| Restringida | 24 |
| Caída durante la consulta | 6 |
| Total con candidato examinado | 345 |

Hubo 357 intentos registrados para 355 URL literales de entrada, incluidos los candidatos alternativos y dos revisiones del criterio de identidad. El estado `caída` refleja el resultado puntual de la conexión o del servidor. Entre las portadas pendientes figuran 44 fallos TLS, 36 páginas con identidad sin comprobar, 22 redirecciones fuera del dominio o de HTTPS, 10 respuestas HTML a `robots.txt`, cinco límites de tamaño, cinco tiempos de espera y dos fallos adicionales de conexión o redirección. Una referencia gubernamental de migración puede coexistir con una portada pendiente, como en Rancagua, donde el HTML directo no presentó las señales exigidas. [Aviso municipal de migración](https://munirancagua.gob.cl/noticias/municipalidad-de-rancagua-inicia-cambio-de-dominio-para-fortalecer-la-ciberseguridad-institucional).

Los calendarios del SII de 2025 y 2024 aportaron 335 y 332 filas correspondientes a entidades del padrón. Las variantes de nombre se revisaron de forma explícita, como Calera/La Calera, Paiguano/Paihuano, Treguaco/Trehuaco y Llaillay/Llayllay. Para Zapallar se utilizó el rótulo legible de 2024, dado el espacio dentro del dominio impreso en la extracción de 2025. Diez municipios sin fila utilizable de 2025 tuvieron candidatos recuperados mediante referencias oficiales o portadas declaradas, incluidos Camiña, Camarones y General Lagos. En Camarones se excluyó el sitio homónimo de Chubut. Los candidatos de 2024 que difieren se guardan incluso si la URL de 2025 se verifica primero. [SII 2025](https://www.sii.cl/destacados/reavaluo/2025/calendario_exhibicion_2025.pdf), [SII 2024](https://www.sii.cl/destacados/reavaluo/2024/calendario_exhibicion_roles.pdf), [anuncio BiblioRedes de Camiña](https://www.biblioredes.gob.cl/bibliotecas/node/6698).

| Familia prioritaria | Entidades con enlace en portada | Índices verificados | Entidades con documento reproducido |
| --- | ---: | ---: | ---: |
| Transparencia | 142 | 5 | 0 |
| Cuenta pública | 90 | 2 | 1 |
| Actas y decretos | 34 | 3 | 1 |
| Obras | 121 | 0 | 1 |
| Remuneraciones | 2 | 2 | 1 |

Los enlaces suman 443 pares CUT y familia en 181 portadas. La revisión directa de recursos confirmó 12 índices, dos fichas de obras, una publicación institucional sobre pavimentación y cuatro documentos en nueve regiones. Las columnas de la tabla pueden solaparse por municipio. Un cero expresa que esta ronda no comprobó un recurso en ese nivel. Por ejemplo, el alcance de `obras` en la portada incluye accesos a la DOM, trámites y permisos. Enlaces a sistemas nacionales o a una unidad administrativa aportan una ruta de búsqueda.

## Evidencia de documentos y plataformas

- **Los Andes, cuenta pública 2024.** El PDF del portal municipal tiene 182 páginas. La p. 47 identifica la gestión 2024 y los informes trimestrales de ejecución presupuestaria. Se consultó con un límite explícito de 20 MiB, por el tamaño del documento. [Cuenta Pública 2024](https://www.losandes.cl/cuenta/cuenta_publica_2024.pdf#page=47).
- **Torres del Paine, acto 562 de 2020.** La tabla oficial contiene la fecha y el extracto que aprueba la ordenanza municipal de patentes de alcoholes. La huella cubre indicadores del extracto en HTML. El decreto íntegro queda pendiente de cotejo. [Ordenanzas municipales](https://www.munitorresdelpaine.cl/ordenanzas-municipales/).
- **Valdivia, obras.** Convenio 2035, pp. 9–10, plazas Pedro de Valdivia y Chile, tope de M$1.713.953 y regla de recepción provisoria. El texto embebido fue insuficiente y se cotejó por OCR local. El convenio permite verificar condiciones y financiamiento hasta el tope indicado. La recepción efectiva y el desembolso quedan fuera de la prueba. [Convenio 2035](https://www.munivaldivia.cl/doctos/transparencia/Convenios/2020/CONV_DE_2020_2035.pdf#page=9).
- **Providencia, remuneraciones.** Escala de empleados y obreros municipales vigente desde enero de 2015, con sueldo base y asignaciones por grado. El índice más reciente consultado publica ediciones de 2025 y 2026. [Escala 2015](https://firma.providencia.cl/dsign/cgi/sdoc.exe/sdoc/document?id=NYJ9SrPWGV1PtEP9IsDTRw%3D%3D), [índice de escalas](https://transparencia.providencia.cl/Carpeta/VerTabla/22487).
- **Transparencia compartida.** 110 portadas verificadas enlazaron explícitamente a `portaltransparencia.cl` por transparencia. El 403 de robots de la tanda previa mantuvo el destino detenido, igual que Cámara `verDoc`. Los portales propios de Río Verde y Talagante comparten el crédito de desarrollo a Applicatta y la estructura de navegación; esto acredita el proveedor en esas dos instancias. El inventario también registra enlaces hacia DOM en Línea en subdominios de MINVU. [Río Verde](https://www.rioverde.cl/transparencia_activa/), [Talagante](https://transparencia.munitalagante.cl/index.php).

## Archivos de integración

- [portales.csv](portales.csv) contiene una fila por entidad. La URL es el destino comprobado cuando la identidad se verifica y el candidato consultado en los casos pendientes.
- [muestras.csv](muestras.csv) entrega el vocabulario solicitado. `sitio / verificada` representa identidad de portada. `ENLACE EN PORTADA` conserva el estado `descubierta`. En las comprobaciones directas, el prefijo del localizador identifica `indice`, `ficha`, `publicacion` o `documento`. Solo un documento cotejado figura como `muestra reproducida`.
- [cobertura-regional.csv](cobertura-regional.csv) registra las 16 regiones y 11 familias. Los resultados se cuentan por CUT municipal único en cada nivel. El denominador `entidades` corresponde a toda la región.
- [fuentes.json](fuentes.json) registra 373 fuentes y 373 períodos informados. En 357 casos se indica el corte de consulta en lugar de inferir un período documental.
- [evidencia-portadas.json](evidencia-portadas.json) y [evidencia-muestras.json](evidencia-muestras.json) contienen proyecciones, resultados de robots y HTTP, motivos y localizadores. Las entradas de evidencia del calendario preservan el rótulo publicado, la página y la referencia al PDF. Los ensayos alternativos conservan su propio resultado. `portales-candidato-*` identifica procedencia en [candidatos-oficiales.json](candidatos-oficiales.json). Los IDs de `fuente` de los CSV resuelven en el catálogo.

### Criterios de acceso y huella

Se consultó por HTTPS tras revisar robots, con solicitudes seriales por dominio y demora mínima de un segundo. Se aplicaron las pausas adicionales declaradas por el sitio. Se limitó la lectura a 128 KiB de robots, 1.200 KiB de HTML y 5 MiB por PDF, salvo el PDF indicado de Los Andes. Una prohibición, 401, 403, 429, 451, desafío o condición de acceso detuvo la consulta del dominio. También se detuvo el seguimiento de redirecciones a otro dominio, HTTP o destinos sin confirmación. Las alternativas investigadas tenían una referencia independiente. La auditoría no ejecutó JavaScript ni siguió recursos desde portadas automáticamente. Los términos específicos y licencias de redistribución quedan por confirmar por recurso.

La identidad se proyecta a partir de la mención del municipio en título, encabezado, metadatos o texto alternativo, o de una mención en cuerpo acompañada por el topónimo en la cabecera y señales de actividad municipal. Una respuesta HTTP 200, un nombre parcial y un dominio histórico son insuficientes por sí solos.

Se guardaron marcadores institucionales, URL revisadas y campos mínimos de publicaciones. El extractor descarta texto libre de anclas, parámetros desconocidos, identificadores personales con dígito verificador, correos, redes, enlaces de publicidad y destinos externos sin relación identificada. La huella de portada es SHA-256 de la proyección `url_final, identidad, indicios, enlaces`. Para las muestras se usa SHA-256 del objeto `proyeccion`, con marcadores cotejados, URL final, tipo y páginas cuando corresponde. La codificación es JSON UTF-8, con claves ordenadas, sin espacios separadores y sin escape ASCII. Las huellas SII corresponden a los bytes de los calendarios de origen. El repositorio conserva las proyecciones y los localizadores.

## Reproducción

La comprobación sin red verifica integridad de claves, estados, referencias y regeneración de las tablas publicadas.

```sh
python3 -B -m unittest discover -s knowledge/territorio/portales -p 'test_*.py'
```

Para una nueva corrida, use una carpeta temporal y Python 3.9 o posterior. El OCR de una muestra usa macOS con Swift, PDFKit y Vision. Los demás recursos usan Python y `pypdf` 5.9.0. Los marcadores OCR se comparan en la proyección, con el reconocimiento de un número acotado de páginas. El texto OCR completo pasa en memoria al verificador.

```sh
PORTALES_TMP="$(mktemp -d)"
python3 -m venv "$PORTALES_TMP/venv"
"$PORTALES_TMP/venv/bin/python" -m pip install pypdf==5.9.0
"$PORTALES_TMP/venv/bin/python" -B - "$PORTALES_TMP" <<'PY'
import sys
from pathlib import Path

sys.path.insert(0, "knowledge/territorio/portales")
from auditar import Auditor, SII_URL

auditor = Auditor()
for year, url in SII_URL.items():
    final, events, payload, reason = auditor.get(url, 2 * 1024 * 1024, ("pdf",))
    if reason:
        raise SystemExit(f"SII {year}: {reason}")
    (Path(sys.argv[1]) / f"sii-{year}.pdf").write_bytes(payload)
PY

"$PORTALES_TMP/venv/bin/python" -B knowledge/territorio/portales/auditar.py \
    --sii-2024 "$PORTALES_TMP/sii-2024.pdf" --sii-2025 "$PORTALES_TMP/sii-2025.pdf" \
    --extras knowledge/territorio/portales/candidatos-oficiales.json \
    --salida "$PORTALES_TMP/portadas.json"

"$PORTALES_TMP/venv/bin/python" -B knowledge/territorio/portales/verificar_muestras.py \
    --portadas "$PORTALES_TMP/portadas.json" --salida "$PORTALES_TMP/muestras.json"

"$PORTALES_TMP/venv/bin/python" -B knowledge/territorio/portales/generar.py \
    --portadas "$PORTALES_TMP/portadas.json" --muestras "$PORTALES_TMP/muestras.json" \
    --fecha "$(date +%F)" --salida "$PORTALES_TMP/resultado"
```

Para repetir un municipio, use `auditar.py --cut 05301` con los demás argumentos de descarga y evidencia. Para una sola muestra, use `verificar_muestras.py --id andes-cuenta-2024`. Reutilizar la salida temporal conserva las proyecciones y las restricciones previas. Los resultados actuales pueden variar por cambios de portal y por disponibilidad del servidor. El regenerador offline conserva la fecha del corte si no se especifica otra.
