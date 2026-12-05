# Inventario del Ejecutivo y fuentes fiscales

Consulta del 5 de diciembre de 2026, hora de Chile. Los CSV contienen identificadores de sus respectivas fuentes, nombres institucionales y, según el caso, señales de directorio o tres renglones contables. La fecha del directorio es de observación. La vigencia y sucesión jurídica requieren el acto orgánico de cada servicio.

## Denominadores observados

| Universo | Cobertura de esta entrega | Qué queda abierto |
| --- | --- | --- |
| Ministerios de Gob.cl | 25 declarados y listados en su índice oficial. DIPRES mostró 25 encabezados ministeriales de la Ley 2026, excluido el Ministerio Público, entre 33 partidas. El CSV conserva el identificador del grupo HTML de DIPRES. | El GET directo a Gob.cl devolvió 403. Se detuvo esa ruta después de una lectura del índice oficial ya indexado. El ID del grupo DIPRES sirve en ese sitio y ejercicio. |
| Servicios de Gob.cl | El índice editorial declara 162. Incluye rótulos como la SBIF y el Consejo Superior de Educación. | Sin exportación ni cotejo fila a fila. El total declarado del índice carece de estatuto de padrón legal. |
| Selección CPLT | 398 códigos únicos de los 1.304 registros observados en el directorio. Prefijos AA–AZ y BA–BE, excluidos los rótulos que empiezan con Gobierno Regional o Delegación Presidencial. Entre los 398, 349 registran banner TA y 340 banner SAI. | Incluye subsecretarías, servicios, unidades territoriales, hospitales y entradas históricas como AV001. Los prefijos se usan como filtro operativo. Siguen pendientes la vigencia, dependencia y naturaleza jurídica de cada ficha. |
| ChileAtiende e INE | ChileAtiende enumera instituciones que publican fichas de trámites. El inventario de registros administrativos del INE aporta códigos propios y relación informada con un ministerio o entidad. | Son universos independientes. Las fichas de trámites, los registros administrativos y los órganos jurídicos tienen unidades diferentes. |

Fuentes de contraste. [Gob.cl](https://www.gob.cl/instituciones/), [Ley de Presupuestos 2026](https://www.dipres.gob.cl/597/w3-multipropertyvalues-15145-37782.html), [BCN, Presupuesto 2026](https://www.bcn.cl/presupuesto/periodo/2026), [ChileAtiende](https://www.chileatiende.gob.cl/instituciones), [INE, inventario por institución](https://ineportaldpr.ine.gob.cl/institucional/inventario-de-registros-administrativos/consulta-por-institucion).

El recurso HTML se registra una sola vez en el catálogo como `mun-cplt-directorio`. La proyección de los 398 códigos del Ejecutivo tiene SHA-256 `2a989684469f22fa4c92ca9d0f6844f459b84b9742cfc71fbf5bbfb97ae890c1`. El CPLT documenta la descarga de datos abiertos con licencia Creative Commons y la falta de una API pública. Quedaron pendientes la variante de licencia para este HTML y el acceso al CSV nativo. El servidor institucional que publica el HTML respondió 200 y su robots.txt admite la ruta. El robots.txt de portaltransparencia.cl respondió 403 y se detuvieron las solicitudes directas a ese host. Cada booleano de los CSV refleja la etiqueta de enlace del HTML, incluida la distinción SAI/TA. Los falsos pueden incluir portales propios o distintos regímenes legales. Para cada código, la cobertura de documentos, fechas y formatos de cada materia queda pendiente hasta abrir un documento pertinente. [Documentación CPLT](https://www.consejotransparencia.cl/docs/api-datos-abiertos-portal/).

### Cruces acotados

| Órgano o unidad | Clave CPLT | Evidencia presupuestaria | Límite |
| --- | --- | --- | --- |
| Presidencia de la República | AA001 | 01-01-01 en las muestras SIAP de diciembre 2025 y octubre 2026 | Tres renglones por corte. Excluye contratos, actos de personal y pagos individuales. |
| Servicio de Registro Civil e Identificación | AK002 | 10-02-01, Ley 2026, pág. 1 | Clasificación confirmada para 2026. Definiciones estratégicas como ficha separada, sin serie de cumplimiento extraída. |
| Subsecretaría de Prevención del Delito | AB091 | 32-02-01, Ley 2026, pág. 1 | AB091 mantiene su código en CPLT. El prefijo AB carece de valor para inferir la partida vigente. |
| Agencia Nacional de Ciberseguridad | AB100 | Rótulo presente bajo Interior y Seguridad Pública en la navegación de DIPRES 2026 | Revisar el acto y los documentos de la edición antes de atribuir una cifra. El menú reutiliza rótulos y ramas históricas. |

Los cruces marcan año y ficha de respaldo. Una partida puede incluir servicios distintos. Un servicio puede financiarse por varios programas o reaparecer con otra clasificación tras una reforma. El balance DIPRES 2025 reportó cero en la ley aprobada de la partida Seguridad y ejecución en la partida modificada. Cotejar periodos equivalentes antes de medir variación. [Registro Civil 2026, presupuesto](https://www.dipres.gob.cl/597/articles-397159_doc_pdf.pdf#page=1), [Registro Civil 2026, definiciones](https://www.dipres.gob.cl/597/articles-397624_doc_pdf.pdf#page=1), [Prevención del Delito 2026](https://www.dipres.gob.cl/597/articles-397410_doc_pdf.pdf#page=1), [Informe de Finanzas Públicas 1T 2026, continuación de ejecución 2025](https://www.dipres.gob.cl/598/articles-413367_Informe_PDF.pdf#page=44).

## Familias y periodos

| Familia | Evidencia del contenido consultado | Cobertura y siguiente verificación |
| --- | --- | --- |
| Ley y ejecución total SIAP | La Ley 2026 ofrece navegación nacional, partida, capítulo y programa. En los CSV de diciembre 2025 y octubre 2026 hay columnas de presupuesto inicial, vigente y acumulado, con códigos monetarios. | La comparación propuesta mantiene ejercicio, corte y vista Total/Ley Regular/FET. Se conservaron los rótulos y montos originales. Diciembre preserva ceros iniciales en los códigos y octubre los omite. El prefijo del archivo confirma estructura y un programa, con frecuencia mensual visible hasta octubre en el índice 2026. [2025](https://www.dipres.gob.cl/597/w3-multipropertyvalues-25910-36882.html), [2026](https://www.dipres.gob.cl/597/w3-multipropertyvalues-25910-37782.html). |
| Presupuesto Abierto | La metodología documenta publicación transaccional mensual, ajustes posteriores, licencia CC BY-SA 4.0 y diferencias entre devengo, fecha de pago, pago parcial y deuda flotante. La portada anunciaba corte al 31-10-2026 y la página de documentación conserva descripciones históricas. | Cobertura efectiva por servicio y ejercicio pendiente. El portal muestra RUT y receptores y ofrece descargas desagregadas. Se comprobó la documentación, con cero transacciones copiadas. El universo declarado incluye órganos autónomos. Seleccionar un caso institucional o jurídico según las condiciones y cotejar el comprobante para acreditar pago. [Metodología](https://api.presupuestoabierto.gob.cl/about-data), [alcance](https://api.presupuestoabierto.gob.cl/about). |
| Transferencias Ley 19.862 | La Circular de Hacienda del 23-08-2025 identifica el host gob.cl y hace responsable a cada emisor de actualizar la publicación. HTTP 200 de la portada pública, con buscador anunciado por nombre o folio. | Sin consulta a receptores ni cobertura de folios por organismo/año. La inscripción de una entidad y una transferencia registrada tienen significados distintos. Para verificar un caso buscar primero el enlace institucional al registro y conciliar el folio con el acto o comprobante. [Circular](https://www.diariooficial.interior.gob.cl/publicaciones/2025/08/23/44232/01/2689474.pdf#page=5), [CPLT](https://consejotransparencia.cl/docs/enlace-registros-19862-transferencias-organismo/). |
| Convenios administrativos | La instrucción del CPLT ubica actos aprobatorios de convenios y actas en las categorías de TA pertinentes. DIPRES documenta glosas concretas con obligaciones de informar, por ejemplo las glosas de Prevención del Delito, partida 32. | Queda pendiente un inventario nacional de convenios de colaboración, cooperación, mandato y transferencias, con acto, fecha, emisor y objeto por servicio. El monto de una glosa describe autorización presupuestaria. El convenio firmado, su acto aprobatorio y las fases de ejecución tienen identificadores propios. [Instrucción CPLT](https://www.bcn.cl/leychile/navegar?idNorma=1221720&idVersion=2026-04-25), [ejemplo de glosas 2026](https://www.dipres.gob.cl/597/articles-397410_doc_pdf.pdf#page=4). |
| Metas institucionales | La ficha GORE Araucanía 2026 muestra el capítulo 69 en partida 31, denominador, numerador y años efectivo 2024, estimado 2025 y estimado 2026. DIPRES publica resultados de desempeño 2025. | Verificar órgano, instrumento, año, fórmula y tipo de valor. La ficha de ley muestra estimaciones y valores efectivos de años distintos. La cobertura de informes de cumplimiento y PMG por órgano queda pendiente. [Indicadores DIPRES](https://www.dipres.gob.cl/598/w4-propertyvalue-15220.html), [ficha Araucanía](https://www.dipres.gob.cl/597/articles-397939_doc_pdf.pdf#page=1). |
| Programas y evaluación | La publicación SES–DIPRES del 29-05-2026 informó 677 programas monitoreados en 2025, de los cuales 475 sociales y 202 no sociales. BIPS identifica fases ex ante, ex dure y ex post. | Cobertura del operativo del año, que puede cambiar por altas, fusiones o metodología. Relacionar ID BIPS y ejercicio con el acto o plan del servicio. El programa presupuestario es una unidad distinta. Un resultado adverso de evaluación es una señal de desempeño. [BIPS 2025](https://bips.ministeriodesarrollosocial.gob.cl/novedadDetalle/18/monitoreo_2025). |
| Convenios de desempeño ADP y nombramientos | Servicio Civil publica documentación y resultados agregados. El informe al Congreso de 2025 incluye series de nombramientos. SICDE describe suscripción, evaluación y un registro administrado por Servicio Civil, con acceso de contrapartes. | Para acreditar un nombramiento se requiere acto emisor con fecha de efecto y tipo de provisión. El concurso, el convenio y el nombramiento se documentan por separado. Convenios por órgano, nómina histórica nacional de nombramientos y enlace al acto quedan pendientes. [Convenios y evaluaciones](https://www.serviciocivil.cl/sistema-de-alta-direccion-publica-2/convenios-y-evaluaciones/), [reglas de acceso a SICDE](https://sicde.serviciocivil.cl/sobre-uso-de-sicde), [informe ADP 2025](https://www.serviciocivil.cl/wp-content/uploads/2026/06/Informe-SADP-2025-al-Congreso-Nacional.pdf#page=68). |

La base en modo Total contiene renglones subtítulo, ítem y asignación. Al calcular un total se debe elegir un nivel y aplicar la regla de consolidación pertinente. La nota del índice 2026 explica que algunas correcciones a transferencias de febrero, marzo y abril cambian gasto bruto por partida y mantienen el Estado de Operaciones nacional. Un devengo contable y un pago acreditado se leen en campos y documentos diferentes.

### Transparencia histórica observada por CPLT

El informe de noviembre 2025 cubre 40 subsecretarías. La captura del 25-08-2025 evaluó la información exigible a julio de 2025. Hubo cotejo manual de compras, participación, presupuesto y ejecución entre el 3 y el 12 de septiembre. La Tabla 1 presenta comparaciones por subsecretaría y el anexo identifica materias evaluadas. Esta cobertura sirve para esos sujetos y ese corte. Para los restantes servicios del CSV aún se requiere un cotejo por emisor y materia. [CPLT, Subsecretarías de Estado 2025](https://www.consejotransparencia.cl/wp-content/uploads/fiscalizacion_ta/2026/03/Reporte_Global_Subsecretarias_TA_2025.pdf#page=2).

## Reproducción local

Desde la raíz. Para una nueva fecha, revisar las condiciones del sitio y detener ante 401, 403, CAPTCHA o regla de acceso. Reutilizar las respuestas de una misma sesión y conservar solo las proyecciones. Python 3.9 o posterior y curl. Los SHA-256 son de los CSV UTF-8 con LF, en el orden emitido por el selector.

```sh
set -eu
fuentes_tmp=$(mktemp -d)
trap 'rm -rf "$fuentes_tmp"' EXIT
selector=knowledge/dominios/ejecutivo/proyectar.py
curl -fsS --max-time 20 --max-filesize 800000 'https://www.consejotransparencia.cl/transparencia_activa/datoabierto/archivos/lista_enlaces_banner_sai.html' -o "$fuentes_tmp/cplt.html"
for grupo in ejecutivo gore fiscalizacion; do
    python3 "$selector" "cplt-$grupo" < "$fuentes_tmp/cplt.html" > "$fuentes_tmp/$grupo.csv"
    shasum -a 256 "$fuentes_tmp/$grupo.csv"
done
curl -fsS --max-time 20 --max-filesize 2000000 'https://www.dipres.gob.cl/597/w3-multipropertyvalues-15145-37782.html' -o "$fuentes_tmp/ley2026.html"
for proyeccion in ministerios gore-dipres; do
    python3 "$selector" "$proyeccion" < "$fuentes_tmp/ley2026.html" > "$fuentes_tmp/$proyeccion.csv"
    shasum -a 256 "$fuentes_tmp/$proyeccion.csv"
done
curl -fsS --max-time 20 --range 0-4095 --max-filesize 4096 'https://www.dipres.gob.cl/597/articles-437472_doc_csv.csv?ts=1796050371' -o "$fuentes_tmp/octubre.csv"
curl -fsS --max-time 20 --range 0-4095 --max-filesize 4096 'https://www.dipres.gob.cl/597/articles-404417_doc_csv.csv?ts=1769813161' -o "$fuentes_tmp/diciembre.csv"
for cierre in octubre diciembre; do
    python3 "$selector" "ejecucion-$cierre" < "$fuentes_tmp/$cierre.csv" > "$fuentes_tmp/ejecucion-$cierre.csv"
    shasum -a 256 "$fuentes_tmp/ejecucion-$cierre.csv"
done
```

[Directorio CPLT](directorio-cplt.csv) · [Ministerios](ministerios-2026.csv) · [Diciembre 2025](muestra-ejecucion-2025-12.csv) · [Octubre 2026](muestra-ejecucion-2026-10.csv). Los SHA de los cortes regional y fiscalizador del mismo HTML CPLT son `973aa1abe6677abffee455ce9b797fa91a54cf6a9d88b8d473c16ac9f7e00351` y `5ddf975be6f8048ea19554c208fbeb6309391874956587fd2780d0ee4beb1da6`. El SHA de los grupos GORE en la página nacional DIPRES es `03a93fdd26eb304a3730640513af8f9cad96041d0562662063c68ce5a1ff6116`.
