# Revisión final independiente · Opus

Revisión de Claude Opus 5.5, con esfuerzo High, como subagente de revisión. Inicio **2026-12-05T21:41:58Z**, cierre de pruebas **21:48:30Z**. Worktree `kb-nacional`, rama `conocimiento/integracion-local`.

- **Referencia pedida.** HEAD `0189e3da7068406c1dfb17a66217cf61a66d24e6`, congelado en una copia local a las 21:42:07Z.
- **HEAD durante la revisión.** Pasó a `972ee0e38c5a027b46f07dee979927fcfadad38c` (PR #10: portales, transferencias, gore y otros). Los 49 archivos del PR coinciden byte a byte con la copia congelada, así que los hallazgos sobre portales y transferencias valen para ese HEAD. A las 21:45:54Z se hizo una segunda copia para el generador.
- **Archivos en curso.** `cobertura/generar.py` cambió en vivo de `9ae41bdf…` a `c30e7a3d…` a las 21:48Z. Autoridades, `compras/territorial`, catálogo y cobertura siguen sin commit.
- **Sin red.** No se abrió ninguna URL ni se publicó nada. Los originales se cotejaron solo cuando ya había una caché local con la huella declarada.

## Archivos leídos y huellas

SHA-256, primeros 16 hex, de la copia de las 21:45:54Z.

| Archivo (`knowledge/…`) | SHA-256 (16) | Lectura |
| --- | --- | --- |
| modelo/cruces.py | 709a9bbb04b88a10 | completa |
| qa/casos/test_cruces.py | 9a76826b59ad5fa4 | completa |
| dominios/compras/casos-providencia.json | 85dc59f731295071 | completa |
| dominios/compras/verificar.py | 16c1575a5f515239 | completa |
| dominios/compras/muestras-ocds.json · muestras-archivo.json | 05c3bea56c05476f · f9a40725abbd26cd | completa |
| dominios/compras/evidencia.md · fuentes.json | c4f2c10677798a7d · 614ccc2f76b1b3b0 | parcial (pasajes de pago) |
| dominios/gasto/muestras-providencia.json · fuentes.json · evidencia.md | b88f6727456cc4c9 · 44e16e32b38eac3b · afb2128783321f36 | completa · parcial · completa |
| dominios/obras/muestra_bip.py · postulaciones-2026.csv · README.md | 403a9240e619d00d · 45276a070aed517d · c7cb3c9430136aff | completa |
| dominios/transparencia/proyectar.py + 2026-12-05/*.csv | 7ae6dda91dc89eb0 · bae86e0885d5ad16 · fddf73e2a0e0fd52 | ejecutado contra caché |
| dominios/transferencias/proyecciones.json · muestras.csv · fuentes.json · evidencia.md | 4dc2945d00afadc1 · a972fd08507c4e4a · aea095d0af67c841 · dac92565e5fa32ab | completa |
| cobertura/generar.py | 9ae41bdf4c424f4f (vivo: c30e7a3d2b63a745) | completa, más diff de la versión viva |
| catalogo/compilar.py | 39ffc0b98e74a1e1 | completa |
| territorio/portales/README.md · test_portales.py · generar.py · muestras.csv | e18a6f22000fd5ae · 3b1460697b6d3e0f · 2c6318fae0bced6e · 0bd0db57d9bfb70b | README y pruebas completos; generar parcial |
| territorio/sinim/README.md | d709ba060a49e263 | definiciones de variables |
| dominios/compras/territorial/muestras.csv · verificar.py (en curso) | 65b15016f5ff7e21 · 031216a64ae6f765 | recuentos y ejecución |
| dominios/autoridades/evidencia/reproducir.sh · il-07 (en curso) | c1b8dcd405d4ead9 · e810ecf4b5ade602 | solo los puntos M4/M5 |
| README.md · CONTRIBUTING.md (raíz) | 8710b59500199f1b · b46cc4b1bdb0ac53 | líneas de visibilidad |

**Cachés locales usadas, todas con la huella declarada:**

- `/private/tmp/corrupedia-b-compras/`: 6 OCDS y 3 archivos 7z.
- `/private/tmp/corrupedia-kb.xsg3l7/bip-fragmento`: SHA `9b8c68e90e2111de…`.
- `cplt-directorio.html` (`536de6fa…`) y `cplt-auditoria.xlsx` (`5c60c073…`).

**Scripts adversos**, fuera del repositorio, en el scratchpad de la sesión:

- `pruebas/adv_cruces.py`: 27 casos sintéticos.
- `pruebas/mut_compras.py` y su variante con `--cache`: 16 mutaciones.
- `pruebas/mut_generar.py`: inyección de observaciones en una copia.

No contienen datos reales.

## Estado de las correcciones del informe anterior

| ID | Estado | Prueba |
| --- | --- | --- |
| A1 repositorio público | **Corregido** | `README.md:16` y `CONTRIBUTING.md:3` dicen «público» y exigen atribución SINIM. Falta `knowledge/LICENCIAS.md` (ver M7). |
| A2 doble conteo por forma de clave | **Corregido en su forma original, con variantes abiertas** | El caso original (espacio, minúsculas, `ejercicio` entero) da 100. La regresión está en `test_cruces.py:42`. Ver R1. |
| A3 vínculo por nombre o glosa | **Corregido, con un resquicio de tipos** | `vinculo_exacto` exige `{fuente, selector, sistema, organo_comprador, proceso, tipo, valor}` y `tipo ∈ {numero_contrato, codigo_oc}`. El texto libre, el selector vacío, la OC ajena y `codigo_licitacion` dan «Pago no verificado». Ver R2. |
| M1 alcance de la búsqueda de pago | **Corregido en parte** | Los 6 casos tienen `alcance_busqueda_pago`. `verificar.py:48` solo exige `resultado`. El caso 2490-54-LE26 tiene un texto copiado de otro caso (ver R6). |
| M2 candidatos dentro del caso | **Corregido** | La colección `egresos_candidatos[]` lleva `atribuible: false` y `verificar.py:72` lo comprueba. Falta exigir unicidad (ver R5). |
| M3 unidad compradora de ferias | **Corregido** | Hay `organo_comprador` por caso. Con caché, el OCDS confirma CL-MP-3452 para ferias y CL-MP-3482 para los demás. La diferencia societaria queda pendiente y declarada. |
| M4 falso PASS | **Corregido en parte** | `verificar.py` imprime «Coherencia local» sin `--cache`. `reproducir.sh` sale con `exit 4` y comprueba `url_effective`. `extraer.py` rechaza una salida dentro del repositorio. `unittest discover` sigue ejecutando 0 pruebas de `test_cruces`. |
| M5 minimización en autoridades | **Corregido en lo observable** (en curso) | `ip-05` ya no existe. `il-07` conserva `registradoPor`, pero su valor es la URI de la institución y no de una persona. |
| M6 URL temporal «verificada» | **Abierto** | La fuente `gasto-providencia-plan-inversion-2023` sigue con un endpoint `dsign/temp` y estado `verificada`. La huella cubre la proyección CSV, no el documento. |
| M7 licencias | **Abierto** | No existe `knowledge/LICENCIAS.md`. |
| B1 SINIM con cero | Abierto | Una celda `IRH05=0` cuenta como dotación probada. |
| B3 `InvalidOperation` | Abierto | `importe="12.875.443"` o `""` lanzan `InvalidOperation`, que no es `ValueError`. |
| B2, B4 | Abiertos | Sin cambios en `estado_http` ni en `relacion_mandato`. |

## Resultados reproducibles

- `python3 -m unittest knowledge.qa.casos.test_cruces`: 5/5 OK. `python3 -m unittest discover` ejecuta 0 pruebas.
- `compras/verificar.py`: OK, 6 casos y 30 referencias. Con `--cache /private/tmp/corrupedia-b-compras` también da OK con 6 OCDS y 3 archivos 7z, así que los identificadores de adjudicación, OC, comprador y fechas coinciden con el origen.
- **Adjudicaciones contra OCDS en caché.**
  - 2490-100-LP26 tiene una adjudicación con `status` vacío y sin `value`, y el caso no la trata como adjudicada.
  - 2490-109-LP26 no tiene adjudicaciones.
  - En 2490-54-LE26, la adjudicación OCDS sigue activa a nombre del adjudicatario original. El caso usa el acto municipal de readjudicación y deja explícita la discrepancia.
  - El valor nominal de 1 CLP de 2490-38-LE20 está marcado como «no se usa como gasto».
- **BIP.** `muestra_bip.py --fragmento <caché>` reproduce `postulaciones-2026.csv` byte a byte (`cmp` OK). De 8 filas municipales, la que queda fuera es el registro truncado al final del fragmento, como corresponde. Los 7 responsables coinciden con la comuna del padrón; dos de ellos traen el sufijo «REGION DE LOS RIOS».
- **CPLT.** `transparencia/proyectar.py` contra las cachés reproduce `2026-12-05/` (`diff -ur` vacío).
- **Transferencias.** Las 8 huellas coinciden con `proyecciones.json` (ver R4 sobre qué significa esa huella).
- **Portales.** `unittest discover -s knowledge/territorio/portales`: 7/7 OK, incluida la regeneración byte a byte de las cuatro tablas.
- `compras/territorial/verificar.py` (en curso): OK, 330 agregados y 17 CUT OCDS.
- **Generador de cobertura.** `--verificar` falla sobre el árbol vivo con «Derivado ausente u obsoleto». Las salidas no tienen commit y sus entradas siguen cambiando, así que esto es trabajo en curso y no un error. Al regenerarlo en una copia, `pago_contrato` da 0/345 en todas las regiones.
- **Contraste con el catálogo.** Todas las observaciones reales tienen un estado igual o inferior al del catálogo. Hay 327 filas de directorio TA «descubierta» frente a un catálogo «muestra reproducida», 22 «No Recepcionado» y 1 «Pago no verificado». Ninguna observación real supera a su fuente.
- **Privacidad.** El barrido de RUT/RUN, correos y móviles chilenos en `knowledge/` da 0 coincidencias de personas. Las 21 coincidencias con forma de RUT son códigos BIP precedidos de «BIP». Las 16 con forma de teléfono son fragmentos de hashes o valores sintéticos con prefijo `ZZ` en `autoridades/ejemplos`. No se copia aquí ningún valor.

## Hallazgos

Ningún hallazgo es crítico. No hay pagos reales mal atribuidos. Los 6 expedientes conservan «Pago no verificado», `total_pagado = null` y `pagos = []`, y ningún índice ni recepción conforme cuenta como pago ni como acto terminado.

### R3 · Alta (metodológica) · La cobertura de transferencias cuenta agregados SINIM como si fueran actos individualizados

- **Ubicación.** `cobertura/generar.py:17` define la familia como «Individualizar el acto, folio, etapa y rol de cada órgano». `generar.py:53` mapea `transferencias` a `IADM60`. Según `sinim/README.md:12`, esa variable es el agregado de transferencias corrientes de la entidad, en M$.
- **Caso mínimo.** Un municipio con un `IADM60` decimal y sin ningún acto pasa a `transferencias = muestra reproducida` y suma al numerador. El resultado nacional es 340/345, y solo 7 entidades tienen un acto o informe individualizado (`transferencias/muestras.csv`).
- **Sentido mezclado.** IADM60 y el subtítulo 24 de Providencia miden transferencias *otorgadas* por el municipio. Las filas del carril de transferencias miden transferencias *recibidas* (GORE o SEREMI → municipio). La misma columna mezcla los dos sentidos.
- **Contradicción interna.** `transferencias/evidencia.md` dice: «Los casos observados no permiten calcular cobertura regional o nacional».
- **Mitigación en curso.** La versión viva `c30e7a3d…` agrega una nota: «Transferencias incluye agregados corrientes…». La nota informa la mezcla, pero no cambia la cifra ni el criterio.
- **Corrección mínima.** Separar `transferencias_agregado` (SINIM) y `transferencias_acto` (folio o acto con sentido otorgante → receptor), o sacar IADM60 del numerador de `transferencias`. Agregar una prueba: un CUT que solo tiene IADM60 no puede quedar probado en `transferencias_acto`.

### R2 · Media · `vinculo_exacto` acepta una subcadena si `ordenes` llega como `str`

- **Ubicación.** `modelo/cruces.py:76`, `referencia["valor"] in contrato.ordenes`. `Contrato.ordenes` no tiene validación de tipo (`:55`).
- **Caso mínimo.** `Contrato("S","O","P","C1","XOC12")` con `valor="OC1"` devuelve `Pagos documentados 100`. Lo esperado es «Pago no verificado».
- **Corrección mínima.** En `__post_init__`, exigir que sea `tuple` de `str` no vacíos y normalizar con `clave_contable`. Agregar la prueba negativa.

### R1 · Media · `clave_contable` admite `int` y pierde los ceros iniciales, y el mismo egreso vuelve a contarse

- **Ubicación.** `modelo/cruces.py:58-62`. El comentario dice que los folios se conservan como texto para mantener los ceros, pero la función acepta `int`.
- **Casos mínimos**, cada uno con un importe de 100:

  | Variante | Resultado |
  | --- | --- |
  | `id_egreso="0008"` y `8` | 200 |
  | `linea="01"` y `1` | 200 |
  | `"E1"` y `"E1​"` | 200 |
  | `"ÓRGANO"` y `"ORGANO"` | 200 |
  | `"E1"`, `"E 1"` y `"E-1"` | 300 |

- **Alcance.** Hoy `pagos_documentados` no tiene llamadores reales; solo lo usan las pruebas. El riesgo aparece al integrar libros diarios.
- **Corrección mínima.** Rechazar `int` en `id_egreso` y `linea` con `ValueError`, quitar caracteres de formato (`unicodedata.category == "Cf"`) y aplicar NFKC. Para separadores y tildes, documentar una canonicalización por fuente o exigirla al llamador con un error.

### R4 · Media (metodológica) · «Muestra reproducida» con huella de la propia transcripción

- **Ubicación.** En `transferencias/fuentes.json`, la huella es el SHA-256 del JSON de `proyecciones.json`, escrito a mano a partir de la lectura de PDF. No hay un extractor que lo regenere desde el original. Así se declaran 6 fuentes en estado `muestra reproducida`.
- **Caso mínimo.** Cambiar un monto en `proyecciones.json` y recalcular su huella deja todo verde. Ninguna comprobación local puede detectar un error de transcripción.
- **Contraste.** En BIP, CPLT, SINIM y OCDS de compras, la huella reproduce el original o su proyección automática.
- **Corrección mínima.** Usar `verificada` (lectura humana con selector) para estas fuentes, o agregar la huella de los bytes del PDF consultado con un extractor por página, como se hizo en compras.

### R5 · Media · Guardas incompletas en `compras/verificar.py`: un pago por otro campo o un candidato duplicado pasan

Mutaciones sobre una copia (`mut_compras.py`). Todas pasan sin `--cache`, y las marcadas con * pasan también con `--cache`:

- `devengado = 8837637` en el caso de ferias*
- `hitos += {tipo:"pago", importe}`*
- `organo_comprador` cambiado por el de otro caso*
- `estado = "contrato terminado y pagado"` en 2490-109-LP26
- un `importes.tipo` que empieza con «Estimado», en mayúscula
- `alcance_busqueda_pago` sin `periodos_libro_diario` o sin `siguiente_comprobacion`
- en gasto, `importe_pagado` o `ejecutado` numéricos dentro de un caso
- el mismo egreso candidato (mismo folio) duplicado para otro caso

**Bien rechazadas:** `pagos=[{importe:0}]`, `estado_pago` con un espacio, `total_pagado` en gasto, `atribuible: true` y la OC de ferias copiada en otro caso (con `--cache`).

**Corrección mínima:**

- Lista blanca de claves por caso.
- `devengado is None` mientras no exista una fuente contable.
- Ningún `importe` en `hitos`.
- `estimad` sin distinguir mayúsculas.
- `organo_comprador` contra `muestras-ocds.comprador_id` cuando se use `--cache`.
- Unicidad de `folio_egreso` entre candidatos.
- Campos obligatorios en `alcance_busqueda_pago`.
- Acceso por `id` en lugar de las posiciones `gasto["casos"][0]` y `[1]` (invertir el orden produce un `KeyError`).

### R6 · Media · El generador de cobertura no impide que una observación supere el estado de su fuente

- **Ubicación.** `cobertura/generar.py:98-108`. `agregar` valida familia, estado, CUT y selector, pero no compara la observación con el estado ni con la huella de la fuente en el catálogo.
- **Casos mínimos** (`mut_generar.py`, `muestras.csv` sintético en una copia):
  - `pago_contrato / muestra reproducida` apoyado en `compras-providencia-contratos-filtro`, que es un índice HTML, se cuenta como pago probado.
  - `obras / muestra reproducida` apoyado en una fuente `descubierta`, sin huella, también se cuenta.
- **Datos reales.** No hay ninguna inflación: todas las observaciones reales son iguales o inferiores a su fuente. Es una salvaguarda ausente, no un error en los datos.
- **Índice que hoy suma.** La única celda `transparencia` probada (13123) viene de `compras-providencia-contratos-filtro`. Es un índice filtrado, una fila por acto, con estado `muestra reproducida` en el catálogo. Pero el resumen dice «Los índices… no suman», y en portales los índices equivalentes están en `verificada` y no suman.
- **Corrección mínima.**
  - Exigir `ORDEN[obs] <= ORDEN[catálogo]`.
  - Para `pago_contrato`, aceptar solo «Pago no verificado» mientras no exista una salida de `pagos_documentados` con vínculo exacto.
  - Rebajar `contratos-filtro` a `verificada`, o declarar la excepción en el resumen.
- **Asunto de redacción.** En `casos-providencia.json`, el caso 2490-54-LE26 (cafetería, readjudicada el 2026-10-09) repite literalmente el `resultado` y la `siguiente_comprobacion` de las obras 100/109: «Las obras tenían cierre de ofertas en noviembre… Después de un acto de adjudicación…». Es un error de redacción y no cambia el estado de pago.

### Bajas

- **R7.** `muestra_bip.py` no compara el responsable con el padrón, aunque el README dice «se comprueba». El cotejo sí se hace en `cobertura/generar.py:91-93`. Corregir la redacción o mover la comprobación.
- **R8.** `pagos_documentados` acepta como `fuente_pago` un `" "` o `True`, y como importe un `0`, `"-0"` o un `float`: el importe `0` da «Pagos documentados 0», cuando un registro sin dato no debería contar como pago, y `0.1+0.2` produce `0.30000000000000004`. Exigir un `str` no vacío tras `strip`, un importe `> 0` y rechazar `float`.
- **R9.** `compras/territorial` (en curso, `031216a6…`) enlaza la institución de compras con el CUT por nombre normalizado más región compatible (`verificar.py:38-48`). Las colisiones están controladas por unicidad, pero el método debe quedar declarado en `metodologia/identidad.md` como excepción institucional, no personal.

## Fuera de alcance o sin huella atribuible

- **Autoridades y la documentación regional de gore y ejecutivo.** Solo se tocaron los puntos M4/M5 con huella. No se emite juicio sobre su contenido.
- **Originales sin caché local.** Libros diarios, decretos, PDF de transferencias y portadas municipales no se cotejaron.
- **Portales.** No se revisaron `auditar.py` ni `verificar_muestras.py` línea por línea; sí sus pruebas y la regeneración.
- **El catálogo y los manifiestos** fallan `--verificar` sobre el árbol vivo porque siguen en edición.

## Dictamen

**Correcciones del piloto.** A1, A2, A3, M2, M3 y M5 están corregidos en su forma original. M1 y M4 lo están en parte. M6, M7 y las bajas del informe anterior siguen abiertos. Los seis expedientes de Providencia y los dos egresos candidatos están bien tratados: ninguno suma pago, la recepción conforme no se lee como pago y una adjudicación sin estado no se lee como acto terminado. Esto se comprobó contra los OCDS y los 7z del origen en caché.

**Cobertura parcial, que no es un error:**

- `pago_contrato` en 0/345.
- `transparencia`, `actos`, `obras` y `cuenta_publica` con 1 o 2 entidades.
- 7 postulaciones BIP de un fragmento no aleatorio.
- La búsqueda de pagos limitada a uno o dos meses de libro diario.
- La diferencia societaria pendiente en ferias.

Todo esto está declarado y es honesto.

**Error metodológico que hay que corregir antes de publicar cifras de cobertura:**

- **R3.** Los agregados SINIM inflan `transferencias` de 7 a 340, contra el criterio de la propia familia.
- **R4.** «Muestra reproducida» se apoya en una huella de la propia transcripción.
- **R6.** Falta la regla de que una observación no puede superar a su fuente, y hay un índice que suma.

**Errores de código latentes, sin efecto actual en los datos:** R1, R2, R5 y R8. Corregirlos antes de conectar libros diarios a `pagos_documentados`.
