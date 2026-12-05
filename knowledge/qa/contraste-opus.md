# Contraste de correcciones · Opus

Revisión de Claude Opus 5.5, con esfuerzo High, como subagente de revisión. Cubre las correcciones a R1, R2, R3, R6, R7, R8, R9 y B1–B4 del informe [revision-final-opus.md](revision-final-opus.md) y de su antecesor. Worktree `kb-nacional`, rama `conocimiento/integracion-local`, HEAD `a13cef38d051`. No se usó la red, no se hicieron commits y no se cambió ningún otro archivo.

## Entrada fotografiada

El árbol cambió durante la revisión. Se hicieron tres copias locales:

- **F1**, a las 21:57:14Z.
- **F2**, a las 22:01:11Z. Es la versión dictaminada.
- **F3**, a las 22:01:51Z. Solo para el QA integrado.

Entre F2 y F3 solo cambió `qa/verificar.py`, que pasó de `328765f0…` a `897472ca…` para agregar las guardas de compras de R5.

Huellas SHA-256 de F2, primeros 16 hex. Todas las rutas están dentro de `knowledge/`.

| Archivo | SHA-256 (16) |
| --- | --- |
| modelo/cruces.py | d3baba3bbffabe95 (en F1: 7ad1dbdbaecf1689) |
| qa/casos/test_cruces.py · test_cobertura.py | c2d73a01cd185b3c · 4eeed943a9fb98da |
| cobertura/generar.py | 32762981eea410f8 (en F1: 39b9cbb4ba565a56) |
| cobertura/municipios.csv · resumen.md | 72902199f1b23bf4 · 8a712621fb8e1623 |
| catalogo/fuentes.csv | deb019254196031e |
| dominios/transferencias/fuentes.json · muestras.csv · verificacion.json | d00d047628040904 · d2fe7a7c5b341524 · 0a8cb1d2323b12c2 |
| dominios/gasto/fuentes.json | 3333de178a5444f8 |
| dominios/compras/verificar.py · casos-providencia.json | e42f4f470a638467 · 77a413c4e82fdcfb |
| dominios/obras/muestra_bip.py | ca4923bb702517ac |
| metodologia/identidad.md | bc6559737748d268 |
| territorio/sinim/2025/10.csv | d65609d2c6b45a53 |

Las pruebas adversas son sintéticas y se ejecutaron sobre las copias, fuera del repositorio.

## Resultados por hallazgo

| ID | Resultado | Evidencia |
| --- | --- | --- |
| **R1** variantes de folio | **PASA** | Sobre un egreso de 100, estas variantes lanzan `ValueError` y no hay doble cómputo: `"0008"`/`8`, `linea "01"`/`1`, `ÓRGANO`/`ORGANO`, ZWSP, guion blando, tabulador, NBSP interno, dígito de ancho completo y `E1`/`E 1`/`E-1`. Las formas que son la misma clave dan 100: mayúsculas, `ejercicio` entero y NFD frente a NFC. Queda un residuo bajo, sin datos reales afectados: el relleno invisible U+3164 (categoría Lo), el homoglifo cirílico `Е` y el dígito arábigo-índico `٨` dan 200. |
| **R2** OC textual | **PASA** | `Contrato` rechaza `ordenes` cuando llega como `str`, con espacios o con un `int`. Dan «Pago no verificado» la subcadena `OC1` dentro de `XOC12`, el texto libre «OC1 según glosa», el valor en minúsculas o con espacio, el selector en blanco, `codigo_licitacion` y otro órgano comprador. |
| **R3** agregado SINIM frente a instrumentos | **PASA en los datos** | En F2 hay 340 entidades en `transferencias_agregadas` (IADM60), 1 en `transferencias_registradas` (13123) y 3 en `transferencias_instrumentos` (06117, 11102 y 13104). El registro de subtítulo 24 de 13123 ya no suma en instrumentos. En F1 sí sumaba: instrumentos era 7 e incluía 13123. |
| **R3-g** salvaguarda del numerador de convenios | **FALLA (latente)** | `validar_observacion` acepta `transferencias_instrumentos / muestra reproducida` con la fuente `mun-sinim-agregados-2025`, y también con `gasto-providencia-otras-transferencias`, y `probada()` lo cuenta. Además, `agregar` sigue convirtiendo la familia `transferencias` en instrumentos. Ninguna fila real lo explota hoy. **Corrección mínima:** una lista de fuentes o granularidades admitidas por familia, que excluya los agregados y los registros de los instrumentos, más una prueba negativa. |
| **R6** observación por encima de su fuente | **PASA** | Se rechazan la obra con una fuente `descubierta` y el pago con evidencia `.md` o `.txt`. El índice de contratos entra en transparencia como `verificada` y no suma. La redacción de 2490-54-LE26 ya es propia del caso. |
| **R6-g** índice como pago u obra | **FALLA (latente)** | `compras-providencia-contratos-filtro` («una fila por acto») sigue en `muestra reproducida` en el catálogo. Un expediente `.json` escrito a mano, con ese índice como `fuente_pago` y como fuente del vínculo, pasa `validar_observacion` y cuenta como pago probado. Lo mismo ocurre con una obra respaldada por ese índice. La rebaja a `verificada` se aplica solo en una llamada del generador, no en el catálogo. `test_cobertura` prueba un índice `verificada`, no este caso. Hoy no hay filas reales con este problema, y `pago_contrato` es 0/345. **Corrección mínima:** rebajar el índice en el catálogo, o rechazar las fuentes con granularidad de índice en `pago_contrato` y `obras`. |
| **R7** BIP contra el padrón | **PASA** | `muestra_bip.py:54-66` coteja el responsable con el padrón. Con el fragmento en caché (huella `9b8c68e9…`) regenera `postulaciones-2026.csv` byte a byte (`cmp` OK). |
| **R8** fuente e importe | **FALLA (baja)** | Ya se omiten los importes `0` y `"-0"`, y se rechazan los negativos, `NaN` y `True`. `0.1+0.2` da exactamente `0.3`. Pero `pagos_documentados` sigue aceptando un `fuente_pago` igual a `" "` o `True` y un importe `float`. No afecta al generador, que valida `fuente_pago` contra el catálogo. |
| **R9** identidad institucional | **PASA** | `metodologia/identidad.md:99-101` declara la excepción por nombre institucional único, región compatible y exclusión de personas. |
| **B1** cero de SINIM | **PASA** | 10307 trae `IRH05 = "0"`, el único cero en las cinco columnas de los 16 lotes. `extraer.py` copia el texto de la celda sin imputar nada. Una celda vacía o no decimal hace fallar al generador. El localizador dice «cero informado, plausibilidad pendiente», el resumen lo declara y la huella de la proyección coincide con su recibo. **Límite:** no había caché local de la respuesta original del lote 10, así que no se cotejaron sus bytes. |
| **B2** estado HTTP | **PASA** (F2) | 400 y 503 dan «caída» y 407 y 451 dan «restringida». Un 200 con contenido da `verificada` solo si se pasa `acceso_restringido=False`. Sin comprobar el acceso, da `descubierta`. |
| **B3** formato del importe | **PASA** | Los importes `"12.875.443"` y `""` lanzan `ValueError`. |
| **B4** fin del mandato | **PASA** | Si solo un lado tiene `fin`, el resultado es «revisión humana». |

**Ejecuciones.**

- `test_cruces` y `test_cobertura`: 8/8 OK.
- `compras/verificar.py`: OK. Con la caché OCDS/7z también da OK, con 6 respuestas y 3 descargas.
- `cobertura/generar.py --verificar`: OK en F2.
- `qa/verificar.py`:
  - En F1 fallaba por tres motivos: «Catálogo desactualizado», el control de familia de `organos()` y la falta de `verificacion.json`.
  - En F2 y F3 da «QA del corte completado».

## Trabajos independientes (R4, R5, M6)

Estaban presentes en F2. Este informe no los bloquea.

- **R4.** Las 4 fuentes de transferencias en `muestra reproducida` tienen una huella igual al SHA del PDF declarado en `verificacion.json`. No hay caché local, así que no se cotejaron los bytes. La Serena y Ancud quedan en `verificada`.
- **M6.** `gasto-providencia-plan-inversion-2023` está en `descubierta`, sin endpoint temporal, y el catálogo ya está regenerado.
- **R5.** Existe `--probar-guardas`, que no se revisó.

## Dictamen

- **Regresiones materiales del cambio:** ninguna en F2. Ningún dato real suma un pago, y ningún registro ni agregado suma en instrumentos.
- **Salvaguardas pedidas que no se cumplen:** dos, ambas latentes y sin efecto actual en los datos.
  - **R3-g.** Un agregado o un registro puede entrar en instrumentos.
  - **R6-g.** Un índice catalogado como muestra puede acreditar un pago u obra.

  Hay que cerrarlas antes de aceptar nuevas `muestras.csv` o expedientes de pago.
- **Residuos bajos:** R8, y en R1 el carácter de relleno de la categoría Lo y los homoglifos.
