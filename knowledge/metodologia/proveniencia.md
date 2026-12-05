# Proveniencia: de dónde sale cada dato

Estado: propuesta del carril de autoridades, 5 de diciembre de 2026. Sin revisión jurídica ni editorial. Aplica el [contrato del catálogo de fuentes](../modelo/fuentes.md) y la regla de [docs/metodologia.md](../../docs/metodologia.md): cada dato se rastrea hasta una fuente oficial, un identificador y una fecha.

## La traza de un campo

Cada campo de una ficha lleva una traza propia. Un campo sin traza no se muestra.

| Elemento | Contenido | Ejemplo |
| --- | --- | --- |
| `fuente` | ID del catálogo `fuentes.json` | `AUT-MUNI-13123-TA-ALCALDE` |
| `selector` | Lo mínimo para volver al mismo registro: URL exacta, ID del registro, o consulta con su archivo | Tabla 24072, fila única; o `consultas/il-05-registro-vigente.rq` |
| `fecha_acto` | Fecha del hecho o del documento | 2024-11-29 |
| `fecha_publicacion` | Fecha en que la fuente dice haberlo publicado o registrado, si la informa. Si la fuente da una fecha sin decir qué es, se guarda como `fecha_en_tabla_de_la_fuente` | 2024-12-16 |
| `fecha_consulta` | Fecha ISO en que se consultó | 2026-12-05 |
| `evidencia` | Ruta del archivo de proyección, desde la raíz del repositorio | `knowledge/dominios/autoridades/evidencia/proyecciones/ta-24072.csv` |
| `huella` | SHA-256 con el alcance indicado abajo | `4babe88e…` |
| `verificacion` | Cómo se comprobó el valor | `lectura visual del documento` |

Las tres fechas son distintas y no se sustituyen entre sí. En el ejemplo de Providencia, el acta de proclamación es del 29 de noviembre de 2024 y la tabla de Transparencia Activa le asigna el 16 de diciembre de 2024, sin explicar si es la fecha de publicación.

## Qué cubre una huella

Una huella sin alcance declarado no prueba nada. Se usan dos tipos:

| Tipo | Qué se resume | Cuándo cambia |
| --- | --- | --- |
| `bytes` | El archivo tal como lo sirve la fuente (un PDF) | Solo si la fuente reemplaza el documento |
| `proyeccion` | El resultado de una consulta o de un extractor declarado, con las columnas y el orden fijados | Si cambia el dato o si cambia el extractor |

Además, cada proyección se clasifica por estabilidad:

- **Selector fijo.** Apunta a un registro por su identificador. La huella debe repetirse mientras la fuente no corrija ese registro. Una huella distinta es una señal que hay que explicar.
- **Agregado.** Conteos o rangos sobre un conjunto que crece. La huella cambia con cada actualización de la fuente (InfoLobby declara actualización mensual; InfoProbidad, martes y viernes). Sirve para fechar una consulta, no para detectar correcciones.

Los documentos no se copian al repositorio. Se guarda su huella de bytes, el enlace oficial y los campos extraídos. Así se cumple la regla de no adjuntar expedientes completos y se puede detectar un reemplazo.

## Estados de una fuente

Son los del contrato del catálogo. Lo que exige cada uno en este carril:

| Estado | Exigencia | Caso |
| --- | --- | --- |
| `descubierta` | Hay una URL oficial de entrada. Puede faltar la prueba de acceso | Catálogos CSV completos de InfoLobby, que no se descargan |
| `verificada` | Se comprobó contenido pertinente, aunque sea agregado | Biografías de BCN: solo conteos de clases |
| `muestra reproducida` | Selector, proyección guardada, huella con alcance y un script que la repite y falla si cambia | InfoLobby e InfoProbidad por SPARQL; tablas del mandato en Transparencia Activa |
| `restringida` | La fuente respondió 401 o 403, pidió CAPTCHA o prohíbe la consulta automatizada | LeyChile (401), Contraloría (`robots.txt` con `Disallow: /`) |
| `caída` | No responde o responde con error del servidor de forma sostenida | Ninguna en esta consulta |
| `sin fuente localizada` | No se encontró vía oficial | Ninguna declarada todavía |

Ningún estado autoriza a redistribuir. Una portada que responde no prueba que existan los documentos de un organismo.

## Reglas de acceso

1. Antes de consultar un sitio se lee su `robots.txt`. Si prohíbe el acceso general, la fuente queda `restringida` y se consulta a mano.
2. Ante 401, 403, CAPTCHA o un aviso de prohibición, se detiene la consulta de ese recurso. No se cambia el agente de usuario, no se usan intermediarios y no se reintenta en bucle.
3. Un error 5xx o un tiempo agotado no es un control de acceso. Se revisa la consulta (suele ser demasiado amplia) y se repite una vez, más acotada.
4. Las consultas van de una en una y con pausa. Si `robots.txt` indica un intervalo, se respeta.
5. No se descargan catálogos completos de registros personales. Se consulta por selector y se proyectan solo las columnas necesarias. Para saber si un catálogo existe basta una solicitud de cabeceras.
6. El cliente no envía datos de quien consulta.
7. Un certificado TLS que no corresponde al dominio no se acepta. Se busca el dominio correcto o se deja constancia.

## Valores que no vienen escritos en la fuente

| Caso | Regla |
| --- | --- |
| Valor **derivado** de una norma (por ejemplo, el término de un mandato cuando el acta solo fija el inicio) | Se marca como `derivado`, se cita la norma y no se muestra como dato de la fuente hasta que una persona coteje el texto oficial |
| Valor **leído de una imagen** o escrito a mano | Se marca `lectura visual`, con el nombre de quien lo leyó. La capa de texto de un PDF escaneado no sustituye la lectura |
| Valor **declarado** por la propia persona | Se marca `declarado`. No se presenta como verificado. Los datos de perfil declarados (profesión, actividades) no se copian |
| Valor **normalizado** (mayúsculas, tildes, formato de fecha) | Se guarda también el valor original |

## Cuando dos fuentes no coinciden

1. Se guardan los dos valores con sus trazas. Ninguno se borra.
2. El campo pasa a `en revisión` y la ficha lo dice.
3. Prevalece el acto que crea el hecho sobre el registro que lo recoge: el acta de proclamación sobre el catálogo de cargos, el decreto sobre la tabla que lo lista.
4. Si la discrepancia es un error de la fuente, se sigue el [procedimiento de correcciones](correcciones.md). Corrupedia no corrige en silencio.

Discrepancias abiertas encontradas en esta consulta:

- Transparencia Activa de Providencia enlaza la declaración de intereses y patrimonio del alcalde con una página de InfoProbidad. No se abrió, porque muestra el contenido patrimonial, y no se comprobó a cuál de las cinco declaraciones obtenidas por SPARQL corresponde. Los identificadores internos de las declaraciones no se guardan.
- InfoLobby codifica el registro del alcalde en ejercicio como «Jefe de servicio» (evidencia `il-05-registro-vigente.csv`).

## Cómo repetir la evidencia

```
sh knowledge/dominios/autoridades/evidencia/reproducir.sh
python3 knowledge/dominios/autoridades/evidencia/verificar.py
```

`reproducir.sh` consulta las fuentes, valida cada respuesta y compara las huellas con `proyecciones/HUELLAS.sha256`. Termina con un código distinto de cero si algo no coincide:

| Código | Causa |
| --- | --- |
| 3 | Control de acceso (401, 403, 429, CAPTCHA) o estado distinto de 200. Se detiene sin reintentar |
| 4 | Alguna huella difiere de la registrada |
| 5 | Una redirección llevó a un dominio fuera de la lista permitida |
| 6 | La respuesta no tiene la forma esperada: cabecera CSV, mínimo de filas, o no es un PDF |
| 7 | La proyección trae un identificador de persona o un patrón de RUN |
| 8 | Una tabla de Transparencia Activa cambió de estructura |

Una respuesta solo cuenta como válida después de pasar todas esas comprobaciones. Un código 200 con una página de CAPTCHA o de error no es una respuesta válida.

Una diferencia de huella en un agregado es esperable cuando la fuente se actualiza: se revisa y se registra de nuevo. Una diferencia en un selector fijo o en la huella de un documento se investiga antes de usar el dato.

`verificar.py` no usa la red. Comprueba la coherencia interna: huellas contra archivos, forma de `fuentes.json`, trazas de los ejemplos y ausencia de datos excluidos. Que pase no significa que el origen esté cotejado.
