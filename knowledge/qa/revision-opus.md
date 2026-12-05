# Revisión independiente · Opus

Revisión hecha por Claude Opus 5.5, con esfuerzo High, para la persona responsable F/Opus. Corte: **2026-12-05T21:29:42Z**. Worktree `kb-nacional`, rama `conocimiento/integracion-local`, HEAD `8dfb5e82953d63ca6a1f094881e9b7b3ee3144c5`. Las entregas revisadas no tienen commit. Algunas cambiaron mientras se revisaban. Los hallazgos corresponden a la copia congelada a esa hora. Un archivo con otra huella debe volver a revisarse.

| Archivo | SHA-256 (16) |
| --- | --- |
| dominios/compras/casos-providencia.json | c2e492d76580444e |
| dominios/compras/evidencia.md | c4f2c10677798a7d |
| dominios/compras/verificar.py | 360055fd6831dd07 |
| dominios/gasto/evidencia.md | afb2128783321f36 |
| dominios/gasto/fuentes.json | 787b48a31eb6d217 |
| dominios/gasto/muestras-providencia.json | ef4f193e7a7d502b |
| modelo/cruces.py | 8876ee04126e7958 |
| qa/casos/test_cruces.py | d1600829a888a93f |
| dominios/autoridades/evidencia/reproducir.sh | e77d8dd9143fc15c |

**Alcance real.** Se leyeron completos compras, gasto, `modelo/cruces.py` y su prueba, `territorio/padrones` (README y generador), `territorio/sinim` (README, extractor y lotes), los scripts y proyecciones de autoridades, `elecciones/reproducir.py` y `congreso/reproducir.py`, más el inicio de `elecciones/evidencia.md`, `transparencia/README.md` y los `proyectar.py` de gore y ejecutivo. En el resto de congreso, ejecutivo, gore, fiscalización y transparencia se revisaron encabezados, fuentes y privacidad, sin cotejar cada afirmación. Quedaron fuera `territorio/portales` y `dominios/obras`, que apareció durante la revisión. No se descargó ningún original ni se abrió una fuente remota. Las pruebas se hicieron en local sobre la copia congelada.

## Resumen

No se encontró un hallazgo crítico de privacidad. El barrido de patrones RUT/RUN, con y sin puntos ni guion, no encontró ninguno en `knowledge/`. Los seis expedientes conservan «Pago no verificado» con importe nulo. Los egresos candidatos de arbolado y ferias siguen sin atribuir y la exclusión está bien justificada. Antes de integrar hay que corregir tres puntos de severidad alta: el repositorio ya es público, y la función de cruce de pagos puede sumar dos veces el mismo pago o aceptar un vínculo por nombre.

## Hallazgos

### A1 · Alta · El repositorio ya es público y la documentación dice que es privado

- **Ubicación.** `README.md:16` y `CONTRIBUTING.md:3` lo describen como privado. `knowledge/control/arranque.md` dice que GitHub lo reporta público.
- **Reproducción.** `gh repo view --json visibility` devuelve `PUBLIC` para el repositorio de origen. Las proyecciones SINIM ya están en `main` desde el PR #7 (`git log -- knowledge` → 9ecfcd0d).
- **Riesgo.** No hay un período privado. Todo lo que se empuje queda publicado y en el historial. El SINIM declara uso no comercial con cita, y 345 filas derivadas de esa fuente ya se distribuyen sin una licencia del repositorio.
- **Corrección mínima.** Tratar cada push como publicación y revisar la privacidad antes de cada PR. Corregir README y CONTRIBUTING. Decidir sobre los CSV SINIM: conservar solo URL y huella o agregar un aviso de términos. Ver M7.

### A2 · Alta · `pagos_documentados` cuenta dos veces el mismo egreso si la clave cambia de forma

- **Ubicación.** `modelo/cruces.py`, en `pagos_documentados`, la tupla `clave` de `organo_pagador, ejercicio, id_egreso, linea`. Se exige que el valor sin espacios no esté vacío, pero la clave se compara sin normalizar.
- **Reproducción.** Un movimiento de 100 repetido con `id_egreso="E1 "` y con `ejercicio=2026` (entero) devuelve `('Pagos documentados', Decimal('300'))`.
- **Corrección mínima.** Normalizar cada elemento de la clave con `str(x).strip().upper()` y rechazar tipos no textuales. Agregar en `test_cruces.py` un caso con espacios y con tipos distintos que espere 100.

### A3 · Alta · `pagos_documentados` acepta un vínculo por nombre, glosa o proveedor

- **Ubicación.** `modelo/cruces.py`. `respaldo_vinculo` solo necesita ser verdadero, y el campo `contrato` lo asigna quien llama a la función.
- **Reproducción.** `respaldo_vinculo="mismo proveedor y glosa de áreas verdes"` produce `Pagos documentados` por 100. Es justo el caso del candidato de ferias: glosa exacta y mismo proveedor, sin OC.
- **Corrección mínima.** Exigir `respaldo_vinculo = {tipo, valor, fuente, selector}` con `tipo ∈ {codigo_oc, codigo_licitacion, numero_contrato, folio_factura_enlazada}`. Comprobar que `valor` pertenezca a los identificadores del contrato (agregar al `Contrato` la lista de OC). Agregar una prueba negativa: «glosa exacta + proveedor» debe devolver `Pago no verificado`.

### M1 · Media · Puntos ciegos de calendario en la prueba de pago

- **Ferias 2460-7-LE25.** Solo se leyó el libro diario de abril de 2025. El egreso candidato equivale a cerca del 31 % de la OC, que es de 28.865.440,87 CLP IVA incluido. Los demás pagos podrían estar en otros meses de 2025, que no se revisaron.
- **Arbolado.** El contrato se firmó el 20-10-2026. A la fecha de corte, el último libro publicado era el de octubre. El de noviembre no estaba publicado.
- **Montecarmelo.** Las obras de plaza y electricidad cierran en noviembre y su adjudicación está programada para el 31-12-2026 y el 29-01-2027.
- **Campo.** En `compras/casos-providencia.json`, `evidencia_busqueda_pago` es `null` en 5 de los 6 casos. «Pago no verificado» no distingue entre «no se buscó» y «se buscó en el período X sin resultado».
- **Corrección mínima.** Agregar `alcance_busqueda_pago: {fuente, periodos: [...], resultado, fecha_revision_siguiente}` y agregar en `verificar.py` una comprobación de que ese campo existe en cada caso.

### M2 · Media · Los egresos candidatos están dentro del registro del expediente

- **Ubicación.** En `gasto/muestras-providencia.json`, `casos[0].candidato.importe` (arbolado) y `casos[*].egreso_institucional.importe` (ferias).
- **Riesgo.** Una ficha o portada que lea los importes del caso podría mostrar 12,9 M o 8,8 M como pagos del contrato. El estado textual protege la lectura humana, pero no a quien consume el dato.
- **Corrección mínima.** Mover los candidatos a una colección propia, por ejemplo `egresos_candidatos[]`, con `atribuible: false` y la clave del caso como referencia. Agregar en `verificar.py` una comprobación de que ningún registro de caso contiene `importe` fuera de `importes`.

### M3 · Media · Identidad del proveedor y del comprador en ferias

- **Proveedor.** El caso dice «… SpA» y el libro dice «… Limitada». La evidencia afirma que se cotejó el identificador corporativo sin guardarlo, lo que es correcto, pero no explica el cambio de forma jurídica.
- **Comprador.** La unidad compradora OCDS de ferias es `CL-MP-3452`, mientras que los demás casos son `CL-MP-3482`. El ID `13123:` se apoya en el entcode del archivo y en el Acuerdo 74.
- **Corrección mínima.** Agregar una nota de transformación societaria con su fuente, o dejarla como pendiente. Agregar `organo_comprador` a cada caso, porque `misma_licitacion` lo exige.

### M4 · Media · Scripts que pueden dar un falso PASS

- `compras/verificar.py` sin `--cache` solo compara el JSON consigo mismo, con constantes copiadas del JSON, y aun así imprime «Verificados 6 casos…». **Corrección:** imprimir «Coherencia interna OK; origen no cotejado» cuando no se pasa `--cache`.
- `autoridades/evidencia/reproducir.sh` termina con `diff … || true` y sale con código 0 aunque las huellas cambien. Además, `extraer_tabla.py` escribe un total vacío o solo el encabezado si cambia el HTML, sin fallar. `curl -L` sigue redirecciones a cualquier dominio. **Corrección:** quitar `|| true` y usar `exit 4` si hay diferencias. Fallar si `total` no aparece o si no hay filas. Comprobar el dominio final con `-w '%{url_effective}'`.
- `python3 -m unittest discover` ejecuta 0 pruebas y sale con código 0 en Python 3.9.6, porque faltan los `__init__.py`. Solo funciona `-m unittest knowledge.qa.casos.test_cruces`. **Corrección:** documentar ese comando o agregar los paquetes.
- `territorio/sinim/extraer.py` informa «caché» sin consultar la red si `--salida` apunta a la carpeta del repositorio. Así solo compara un archivo con su propio JSON. **Corrección:** rechazar como salida la carpeta versionada.

### M5 · Media · Minimización de datos en autoridades

- **Ubicación.** `autoridades/evidencia/proyecciones/ip-05-profesion-declarada.csv` conserva la profesión declarada, un dato de perfil personal que `docs/metodologia.md:12` deja fuera del MVP. `il-07-audiencia-muestra.csv` conserva la columna `idRegistrador`, que no hace falta para la prueba. `ip-04` conserva cinco `idFuente` de declaraciones. El nombre de la autoridad en ejercicio es público por su cargo, pero no es necesario en el repositorio si basta la URI.
- **Bien resuelto.** `x-01-clave-persona.csv` guarda solo un booleano y la clave de persona se compara en memoria.
- **Falta.** El carril no tiene `evidencia.md` ni `fuentes.json`, así que no declara licencia, fuente ni límites.
- **Corrección mínima.** Eliminar `ip-05`. Eliminar `idRegistrador` de la consulta `il-07`. Reemplazar `nombrePublicado` por la URI. Agregar `fuentes.json` con licencia «por confirmar».

### M6 · Media · URL temporal como fuente «verificada»

- **Ubicación.** `gasto/fuentes.json`, `gasto-providencia-plan-inversion-2023`, cuyo endpoint está en `firma.providencia.cl/dsign/temp/…`. Tiene estado `verificada`, no tiene huella y se cita en `gasto/evidencia.md`.
- **Corrección mínima.** Reemplazarla por el índice estable (VerTabla) más el ID del documento firmado, y agregar la huella. Si no se puede, bajar el estado a `descubierta`.

### M7 · Media · Licencias

- SINIM permite uso no comercial con cita. PJUD restringe a «fines particulares o académicos». La mayoría de los `fuentes.json` dicen «por confirmar», y elecciones no tiene licencia en sus 20 fuentes.
- Como el repositorio es público (A1), hace falta una decisión antes de integrar. **Corrección:** agregar `knowledge/LICENCIAS.md` con lo que se redistribuye y lo que solo se enlaza.

### Bajas

- **B1 · nulidad.** En `sinim/2025/10.csv`, el municipio 10307 informa `IRH05=0` y aun así se cuenta como cubierto en 328/345. Marcarlo como «cero informado, plausibilidad pendiente».
- **B2 · estado.** `estado_http` clasifica 400 y 3xx como «descubierta». Si quien llama pasa `contenido_esperado=True` para una página con CAPTCHA, el resultado es «verificada». Separar «error» y exigir la comprobación de contenido.
- **B3 · formato.** `Decimal("12.875.443")` lanza `InvalidOperation`, que no es una subclase de `ValueError`, y quien llama no la captura.
- **B4 · mandato.** `relacion_mandato` devuelve «mismo mandato» cuando un lado tiene `fin` y el otro no. Eso oculta un cese anticipado.
- **B5 · duplicados.** `il-07` trae una fila por materia de la misma audiencia. Usar `COUNT(DISTINCT)` en los usos posteriores.
- **B6 · fechas.** Las fechas OCDS están en UTC. Por ejemplo, el paquete 2490-54 de 2026-10-28T02:25Z corresponde al 27-10 en Chile. Convertirlas antes de mostrar una fecha.
- **B7 · falso cruce textual.** La razón social del proveedor de ferias contiene la palabra «Alcalde». No hacer búsquedas por cargo en texto libre sobre proveedores.

## Lo que se comprobó y está bien

- `compras/verificar.py` pasa en la copia congelada: 6 casos y 30 referencias, todos con `estado_pago = Pago no verificado`, `total_pagado = null` y `pagos = []`.
- **Arbolado.** El egreso candidato se excluye porque su documento de origen es anterior a la firma del contrato y a ambas OC, y porque su glosa es genérica. La conciliación OC ↔ contrato redondea por línea (330.774.512,25 → 330.774.513). El ítem B se conserva como tope.
- **Montecarmelo.** Se descartan expresamente los cruces por nombre de lugar, el plan 2023 por 350.000 M$, los 15.450 CLP de la cafetería y el saldo cero de la concesión anterior.
- **Ferias.** El egreso de abril de 2025 se registra como «candidato sin puente explícito a la OC» y se pide como puente el decreto 1944 o el documento de origen 2329.
- `test_cruces.py`: 5/5 OK con `-m unittest knowledge.qa.casos.test_cruces`.
- El padrón (346/345/16, Antártica → 12201) se valida en forma estricta y coincide con los CUT de SINIM, salvo 12202, que se omite como corresponde.
- `elecciones/reproducir.py` y `congreso/reproducir.py` fallan si cambia la huella o el valor esperado.

## Pendientes

- Repetir la revisión cuando las entregas tengan commit y comparar huellas con la tabla de arriba.
- Cotejar contra los originales (páginas de libros, decretos y OCDS) sin guardarlos.
- Revisar `territorio/portales` y `dominios/obras`.
- Revisar a fondo la evidencia de fiscalización, ejecutivo, gore y transparencia.
- Confirmar con el equipo la licencia del repositorio y qué fuentes pueden redistribuirse.
