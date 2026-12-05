# Evidencia del carril de autoridades

Consulta del 5 de diciembre de 2026. Responsable: E / Fable 5.2 High. Sin commit, sin publicación y sin revisión jurídica. El catálogo está en [`fuentes.json`](fuentes.json) y sigue el [contrato del catálogo](../../modelo/fuentes.md).

## Qué hay

| Ruta | Contenido |
| --- | --- |
| `evidencia/consultas/*.rq` | 14 consultas SPARQL. La primera línea declara la cabecera esperada y el mínimo de filas |
| `evidencia/proyecciones/*.csv` | 21 proyecciones mínimas obtenidas el 2026-12-05 |
| `evidencia/proyecciones/HUELLAS.sha256` | SHA-256 de cada proyección |
| `evidencia/reproducir.sh` | Vuelve a consultar, valida cada respuesta, compara las huellas y falla si algo cambió |
| `evidencia/extraer_tabla.py` | Proyecta una tabla de Transparencia Activa. Falla si la página cambió |
| `evidencia/verificar.py` | Comprobaciones locales, sin red |
| `evidencia/accesos.csv` | Qué respondió cada sitio y qué se decidió |

No se guarda ningún documento, respuesta completa ni catálogo. No hay nombres de personas, RUN, identificadores de persona, profesiones individuales ni contenido de declaraciones.

## Alcance de cada huella

La columna «tipo» indica si la huella debe repetirse (`fijo`) o si cambia cuando la fuente se actualiza (`agregado`).

| Proyección | SHA-256 (16) | Tipo | Qué contiene |
| --- | --- | --- | --- |
| `il-01-clases.csv` | 35402185dd81213f | agregado | InfoLobby: instancias por clase |
| `il-02-institucion-piloto.csv` | 529c99bfcdce498a | fijo | InfoLobby: institución con código `mu228` |
| `il-03-cargos.csv` | 5c2395677546d34e | fijo | InfoLobby: vocabulario de 55 cargos |
| `il-04-registros-alcalde-agregado.csv` | 4c089e5785233e14 | agregado | InfoLobby: registros con cargo «Alcalde» en `mu228`, agrupados por descripción |
| `il-05-registro-vigente.csv` | 0ef50fc9cdb743e3 | fijo | InfoLobby: registro `MU228758074`, sin nombre |
| `il-06-audiencias-conteo.csv` | be3f48b29dd3d0d3 | agregado | InfoLobby: número y rango de audiencias de ese registro |
| `il-07-audiencia-muestra.csv` | e810ecf4b5ade602 | fijo | InfoLobby: una audiencia, en una fila, sin participantes |
| `ip-01-clases.csv` | cab70772a61dca14 | agregado | InfoProbidad: instancias por clase |
| `ip-02-tipos-declaracion.csv` | c007041824e19e88 | fijo | InfoProbidad: 10 tipos de declaración |
| `ip-03-institucion-piloto.csv` | b63201bca1af9fd4 | fijo | InfoProbidad: institución con `IDORPortal` `mu228` |
| `ip-04-declaraciones-cargo.csv` | 36b60f0a160a7a44 | fijo | InfoProbidad: cinco declaraciones del cargo, solo tipo y fechas |
| `ip-06-predicados-declaracion.csv` | 74fab365223ff31c | agregado | InfoProbidad: predicados de las declaraciones (esquema) |
| `ip-07-cargos-alcalde.csv` | d0a33da680a914cc | agregado | InfoProbidad: 17 etiquetas de cargo con «alcalde» |
| `bcn-01-clases-biografias.csv` | e6f6e2793a962f6f | agregado | BCN: clases de la ontología de biografías |
| `ta-24067.csv` | a5eecb454de43167 | fijo | Transparencia Activa: fila del decreto de asunción |
| `ta-24071.csv` | a3cb83990290e8a1 | fijo | Transparencia Activa: fila de la sentencia de calificación |
| `ta-24072.csv` | ced2ad37b4c40924 | fijo | Transparencia Activa: fila del acta de proclamación |
| `ta-24088-total.csv` | 529b7536f067cc62 | agregado | Total de documentos de subrogancia (14) |
| `ta-22957-total.csv` | bef64d7717373b21 | agregado | Total de documentos de votaciones del concejo (37) |
| `ta-24070-total.csv` | aeec3444ff8a5322 | agregado | Total de acuerdos del concejo 2024-2028 (36) |
| `ta-documentos.csv` | 91a457e679693770 | fijo | SHA-256 y tamaño de los dos PDF del mandato |

Huellas del catálogo:

| Fuente | Huella | Alcance |
| --- | --- | --- |
| `AUT-CPLT-INFOLOBBY-SPARQL` | `il-05-registro-vigente.csv` | Proyección de selector fijo |
| `AUT-CPLT-INFOPROBIDAD-SPARQL` | `ip-04-declaraciones-cargo.csv` | Proyección de selector fijo |
| `AUT-MUNI-13123-TA-ALCALDE` | `4babe88e…` | Bytes del PDF del acta de proclamación (957.335 bytes), registrada en `ta-documentos.csv` |
| `AUT-MUNI-13123-TA-CONCEJO` | `ta-22957-total.csv` | Proyección agregada |
| `AUT-BCN-DATOS-BIOGRAFIAS` | `bcn-01-clases-biografias.csv` | Proyección agregada |

## Pruebas hechas

| Prueba | Resultado |
| --- | --- |
| `reproducir.sh` contra la evidencia registrada, en una corrida independiente | Salida 0. Las 21 huellas coinciden |
| `reproducir.sh` contra una copia con una huella alterada | Salida 4. Muestra la diferencia |
| `reproducir.sh` con la carpeta registrada como salida | Salida 2, sin usar la red |
| Los dos PDF del mandato, en seis descargas durante la sesión | Mismo SHA-256 cada vez |
| `verificar.py` | Ver la sección «Cómo repetir» |

Antes de la revisión de Opus hubo dos corridas completas con otra versión de las consultas (22 proyecciones, huellas idénticas entre sí). Esa versión incluía un nombre publicado, identificadores internos y una profesión declarada. Se eliminó y no forma parte de esta evidencia.

## Qué muestra la evidencia

1. **Mandato.** Transparencia Activa de Providencia publica el acta complementaria de proclamación (Segundo Tribunal Electoral de la Región Metropolitana, 29-11-2024) y el decreto de asunción (06-12-2024). Ambos se leyeron en la imagen del documento. El acta proclama al alcalde «por el periodo legal que se inicia el día 6 de diciembre de 2024» y no fija el término.
2. **Código de organismo.** `mu228` identifica a la Municipalidad de Providencia en InfoLobby y en InfoProbidad.
3. **Cargo codificado.** En InfoLobby, 15 de los 18 registros con cargo «Alcalde» son subrogancias. El registro vigente está codificado como «Jefe de servicio».
4. **Fechas coincidentes.** El registro de InfoLobby y las cinco declaraciones de InfoProbidad informan como inicio el 6 de diciembre de 2024.
5. **Declaraciones.** Cinco para el cargo: una primera declaración (02-01-2025) y cuatro actualizaciones periódicas (marzo y septiembre de 2025 y 2026). El organismo fuente es la Contraloría.
6. **Audiencias.** 114 registradas entre el 03-01-2025 y el 27-10-2026.
7. **Órgano.** Las votaciones y los acuerdos del concejo se publican en tablas propias.
8. **Disponibilidad de datos de perfil, sin extraerlos.** InfoProbidad tiene 138 profesiones en su vocabulario y 113.756 declaraciones con profesión. BCN tiene 8.834 períodos de cargo.

## Límites

- **Un solo caso.** Todo se probó con un mandato de una municipalidad.
- **Lectura visual hecha por un agente.** Falta que una persona confirme la lectura del acta y del decreto. El número del decreto está manuscrito.
- **Sin validación en el tribunal.** No se validó la firma electrónica del acta: el certificado TLS del sitio del tribunal no correspondía al dominio y no se aceptó.
- **HTTP sin cifrado.** Los PDF se sirven desde `firma.providencia.cl` por HTTP. La huella detecta cambios entre consultas. No prueba autenticidad.
- **Normas sin cotejar.** LeyChile respondió 401. Ninguna cita legal de este carril está comprobada contra el texto oficial.
- **Cruce por persona pendiente.** No se solicita el identificador de persona del CPLT. Sin él no hay trayectoria ni cargos colegiados.
- **Agregados volátiles.** Diez de las 21 huellas cambian cuando la fuente se actualiza. `reproducir.sh` termina con 4 en ese caso y hay que revisar y registrar de nuevo.
- **Observaciones no guardadas.** Tres hallazgos citados en [identidad](../../metodologia/identidad.md) (otros organismos con «providencia» en el nombre, `comunaDesempenio` y `tipoInstitucion`) vienen de consultas exploratorias sin proyección. Hay que repetirlos antes de citarlos.

## Accesos detenidos

Detalle en [`evidencia/accesos.csv`](evidencia/accesos.csv).

| Recurso | Respuesta | Vía alternativa oficial |
| --- | --- | --- |
| LeyChile y `www.bcn.cl` | 401 | Ninguna automatizable. Consulta manual |
| `leylobby.gob.cl` | 403 | InfoLobby por SPARQL. **Resuelta** |
| `portaltransparencia.cl` | 403 | Sitio de Transparencia Activa del organismo. **Resuelta para el piloto** |
| `contraloria.cl` | `robots.txt` prohíbe todo | InfoProbidad por SPARQL para declaraciones. **Resuelta en parte**. Informes de control: consulta manual |
| `diariooficial.interior.gob.cl` | 403 | Tabla de publicaciones en Transparencia Activa. Sin probar |
| `serviciocivil.cl` | 403 | No localizada |
| `segundotribunalelectoral.cl` | Certificado no corresponde | Publicación municipal del acta. **Resuelta en parte** |

En LeyChile se enviaron seis solicitudes en un mismo lote, una por norma, antes de leer la primera respuesta. Todas devolvieron 401 y no se reintentó. Los demás sitios se detuvieron en la primera respuesta.

## Constancia de la exploración

Antes de fijar la regla sobre la clave de persona, la sesión hizo consultas exploratorias que leyeron el identificador de persona del CPLT y el nombre publicado de registros de la institución piloto, y comparó ese identificador entre InfoLobby e InfoProbidad para tres casos (uno coincidió y dos no tenían declaraciones bajo el filtro usado). Nada de eso se escribió en el repositorio. Las consultas actuales no solicitan esos campos y `reproducir.sh` rechaza una respuesta que los traiga.

## Cómo repetir

Desde la raíz del repositorio:

```
python3 knowledge/dominios/autoridades/evidencia/verificar.py
sh knowledge/dominios/autoridades/evidencia/reproducir.sh
```

`verificar.py` no usa la red y solo prueba coherencia interna. `reproducir.sh` hace 22 solicitudes en cerca de dos minutos y termina con un código distinto de cero si una respuesta no es válida o si una huella cambió. Los códigos están en [proveniencia](../../metodologia/proveniencia.md).
