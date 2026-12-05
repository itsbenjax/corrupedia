# Cierre de R3-g y R6-g

Este cotejo lo hizo Claude Opus 5.5 con esfuerzo High, como subagente de revisión. Se limita a los dos fallos latentes de [contraste-opus.md](contraste-opus.md). Se trabajó en el worktree `kb-nacional`, con HEAD `a13cef38d051` y el árbol modificado. No se usó la red, no se hizo commit y solo se creó este archivo. Las mutaciones se hicieron en una copia temporal, fuera del repositorio. El registro de respaldos y los índices del repositorio no se tocaron.

**Hora:** 5 de diciembre de 2026, de 19:05:57 a 19:07:28 (-03).

**Huellas SHA-256 cotejadas**

| Archivo | Huella |
| --- | --- |
| `modelo/respaldos.csv` | `c563ffdc2135f0375df86c23dae87f4df7e16876dc9618ebd5e9192014d1327f` |
| `cobertura/generar.py` | `c91ed6d24bee28160662f4afd6e0ad34b3eb87a7620ef041fde1976e84b79148` |
| `catalogo/compilar.py` | `39ffc0b98e74a1e1143720860371fc980f0b1dcf9178292c26e7605a9c5a8b00` |
| `catalogo/fuentes.csv` | `e60bae69a2ea6135745421264cc9bbe16921bdb445bfab999502f10273f7eb55` (ver nota) |
| `modelo/cruces.py` | `f169b5ca21a2dc63ac0815b7365749789cfc79980dc8dc36e2ef4bcfd7496102` |
| `qa/casos/test_cobertura.py` | `33b5acae230b141b106881987744e2c46a14933362384c007c46be46970afb20` |
| `qa/casos/test_cruces.py` | `4c9dc4a34cd140b2ed97103ff72606215fba1dcb42b188d44051ea920aadc24c` |
| `qa/verificar.py` | `897472ca3a448b75179fe110f6f37c2f7a48364492ff64965996fad85591fa1e` |
| `dominios/transferencias/muestras.csv` | `d2fe7a7c5b341524b6138e84e838040759c7615b6cc24a26abccc92c447d52bf` |
| `dominios/transferencias/proyecciones.json` | `43ae91e925c6e2a83b188cd200710d26eb9c023078ed825297b4de8ac1104bfe` |

**Nota.** A las 19:06:11, mientras corría el cotejo, otro carril agregó al catálogo la fuente `territorio-bcn-sanpablo-gasto-2025` (10307). La huella anterior del catálogo era `deb01925…`. Por eso la sonda se repitió sobre una copia nueva con la huella `e60bae69…` y dio los mismos resultados. Esa fuente queda fuera de este cotejo.

## Mutaciones de un carril normal

Cada caso modifica solo un `muestras.csv`, ya sea uno existente o uno nuevo en otra carpeta, o bien un expediente `.json`. Después se ejecuta `productos(fuentes())`.

| Caso | Resultado |
| --- | --- |
| R3-g. SINIM (`mun-sinim-agregados-2025`) como instrumento de 13123 | Rechazado: «no acreditan esta clase de hecho» |
| R3-g. Registro `gasto-providencia-otras-transferencias` como instrumento | Rechazado |
| R3-g. SINIM con el localizador exacto del respaldo de 06117 | Rechazado |
| R3-g. Fuente y evidencia reales de 06117 con el selector cambiado por un espacio | Rechazado |
| R3-g. Respaldo real de 06117 trasladado a 13123 | Rechazado: cruce entre entidades |
| R3-g. Familia genérica `transferencias` como muestra | Rechazado |
| R3-g. Familia con una «а» cirílica | Rechazado: fuera de esquema |
| R3-g. Un `muestras.csv` nuevo en `dominios/gasto/` | Rechazado |
| R3-g. SINIM como instrumento `verificada` | Se acepta como observación y no suma, porque `probada` es falso. El numerador sigue en 3. |
| R6-g. Índice `compras-providencia-contratos-filtro` como pago, con un expediente `.json` nuevo | Rechazado |
| R6-g. El mismo índice con SINIM como puente | Rechazado |
| R6-g. El índice como obra, con su evidencia o con un `.json` nuevo | Rechazado |
| R6-g. Un pago que apunta a la evidencia registrada de Colina con su selector real | Rechazado: el rol no corresponde |
| R6-g. Un pago incrustado en `proyecciones.json`, una evidencia registrada | Rechazado: «Respaldo documental obsoleto», porque cambia `sha256_evidencia` |

Al restaurar la copia, los numeradores vuelven a sus valores: instrumentos 3, obras 2 y pago 0.

## Positivos

- **Respaldos reales.** `cargar_respaldos` carga los 5 respaldos: instrumentos de 06117, 11102 y 13104, y obras de 13301 y 14101. Las cinco celdas quedan en `muestra reproducida`.
- **Pago sintético.** Un pago con comprobante de egreso y puente de contrato, cada uno con su respaldo de rol y selector, se acepta. Si el índice reemplaza a `fuente_pago` o a la fuente del vínculo, se rechaza aunque el índice tenga respaldo `pago_contrato`.
- **Pruebas y QA.** `test_cobertura` y `test_cruces` pasan 8 de 8. `cobertura/generar.py --verificar` y `catalogo/compilar.py --verificar` dan OK. `qa/verificar.py` termina con «QA del corte completado.» y código 0. El árbol de git quedó igual antes y después de correrlo.

## Folios homoglifos (residuo R1)

Ya están cubiertos. `clave_contable` rechaza los alfabetos no latinos y la categoría Lo. La suite incluye U+3164, U+0430 y U+0660 en `test_cruces.py:68-70`. En memoria también se rechazan las variantes del contraste anterior: `Е1` cirílica (U+0415), `E٨` (U+0668) y `E1ㅤ` (U+3164).

## Dictamen

**R3-g: cerrado. R6-g: cerrado** para un carril que solo aporta muestras o expedientes. Ningún caso sobrevivió, así que no hay fallo material.

El residuo está fuera de alcance y no es material. `cargar_respaldos` no examina la granularidad de la fuente, y el catálogo mantiene el índice de contratos en `muestra reproducida`. Una fila nueva en `respaldos.csv` podría registrar ese índice como `egreso_ejecutado`. Por eso esa tabla debe seguir bajo revisión humana en cada pull request.
