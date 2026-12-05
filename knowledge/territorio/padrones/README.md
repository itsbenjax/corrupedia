# Padrón territorial y municipal de Chile

Consulta del **2026-12-05**. El padrón contiene **346 comunas, 16 regiones y 345 claves municipales**. Su fuente territorial es la planilla pública **CUT 2018 v04** de SUBDERE, asociada al Decreto exento 1115/2018. La ficha de descarga indica edición 2020-07-22. El servidor informa una modificación del archivo el 2022-04-12. La fecha de consulta, la edición normativa y la fecha del archivo son campos distintos. [Planilla y ficha de SUBDERE](https://www.subdere.gov.cl/documentacion/c%C3%B3digos-%C3%BAnicos-territoriales-actualizados-al-06-de-septiembre-2018) · [Decreto exento 1115/2018](https://www.bcn.cl/leychile/navegar?i=1123248)

[padron.csv](padron.csv) es la proyección congelada. [evidencia-2026-12-05.json](evidencia-2026-12-05.json) registra tamaños, selectores, valores muestrales y huellas. [fuentes.json](fuentes.json) contiene cinco fuentes para el catálogo del integrador.

## Identidades y versiones

| Campo | Interpretación |
| --- | --- |
| `cut` | CUT territorial de cinco dígitos, almacenado como texto. Llave de comunas y geometrías de la misma edición. |
| `region`, `comuna` | Nombres de la planilla, con espacios exteriores recortados y Unicode NFC. |
| `municipalidad` | Etiqueta de lectura generada como «Municipalidad de» más el nombre de la comuna asiento. Para un nombre jurídico o el nombre del organismo comprador, cotejar el documento oficial de la entidad. |
| `municipio_cut` | Clave municipal de trabajo tomada del CUT del asiento, cotejada por conjunto con el selector SINIM. Sirve para agrupar fichas y antecedentes de la entidad. |

En las filas de Cabo de Hornos (`12201`) y Antártica (`12202`), la clave municipal es `12201`. La Ley 19.726 dispuso la agrupación desde el 1 de enero de 2002 con administración desde Cabo de Hornos y cambió el nombre de Navarino por Cabo de Hornos. El alcance de Contraloría al DFL 55/2018 confirma que Antártica carece de municipalidad propia. Mantener `12202` en el universo territorial y contar una sola vez los antecedentes de la entidad `12201`. [Ley 19.726, artículos 1, 2 y transitorio](https://www.bcn.cl/leychile/navegar?idNorma=185661) · [Contraloría, alcance al DFL 55/2018](https://www.bcn.cl/leychile/navegar?i=1128289)

- **Ceros iniciales.** Iquique es `01101` y su región tiene prefijo `01`. Importar las dos claves como texto en hojas de cálculo y bases de datos. Si una fuente declara un CUT comunal numérico, completar hasta cinco dígitos y validar en su edición. Códigos provinciales, regionales y de organismos requieren su propio espacio de claves.
- **Cambios históricos.** Chillán pasa de `08401` (Biobío) a `16101` (Ñuble) en la codificación vigente desde el 2018-09-06. Un cruce histórico necesita el período y la tabla de equivalencias oficial de su edición. [SUBDERE, tabla transitoria](https://proactiva.subdere.gov.cl/bitstream/handle/123456789/572/LIBRO%20ORIENTACIONES_PARA_GOBIERNOS_REGIONALES-SUBDERE%20UDD.pdf?sequence=1#page=93) · [Decreto 204/2018, p. 2](https://www.subdere.gov.cl/sites/default/files/documentos/do_dto-204_exento_11-ene-2018.pdf#page=2)
- **Desambiguación.** El selector SINIM usa `TREHUACO` para `16207` (Treguaco en el XLS), y `O´HIGGINS` para `11302` (O'Higgins, región de Aysén). Guardar el texto original y cruzar por CUT. Si la fuente entrega solo el nombre, usar región, provincia y período para corroborar el único candidato. Respetar la institución y su papel en el documento al enlazar un organismo comprador. [Selector SINIM](https://datos.sinim.gov.cl/ficha_comunal.php)

## SINIM

En `ficha_comunal.php`, `select#municipio > option[value]` contiene **345 valores únicos de cinco dígitos**. El conjunto coincide con el de `municipio_cut` del padrón. `12202` queda representado en el universo territorial. Las fichas imprimibles usan `municipio=<municipio_cut>&provincia=T&region=T`. El primer `h1` debe concordar con la opción del selector. La portada declara la primera edición de ejecución presupuestaria 2025. [Ficha Comunal](https://datos.sinim.gov.cl/ficha_comunal.php)

Se comprobaron cuatro fichas en cuatro regiones. En cada una se observó el título esperado, los encabezados de rubros y las celdas de población estimada por el INE e ingreso total percibido BEP 2025. La nota de las cuatro indica actualización del 2026-05-04 y montos en miles de pesos. La población es la estimación mostrada por la ficha. La evidencia conserva su etiqueta y unidad sin atribuirle un año que la fila no especifica.

| Clave municipal | Ficha comprobada | Población comunal estimada | Ingreso total percibido BEP 2025 (M$) |
| --- | --- | ---: | ---: |
| `13123` | [Providencia](https://datos.sinim.gov.cl/impresion_ficha_comunal.php?municipio=13123&provincia=T&region=T) | 165.134 | 202.885.363 |
| `01101` | [Iquique](https://datos.sinim.gov.cl/impresion_ficha_comunal.php?municipio=01101&provincia=T&region=T) | 233.228 | 108.892.278 |
| `12201` | [Cabo de Hornos](https://datos.sinim.gov.cl/impresion_ficha_comunal.php?municipio=12201&provincia=T&region=T) | 1.963 | 5.625.416 |
| `16101` | [Chillán](https://datos.sinim.gov.cl/impresion_ficha_comunal.php?municipio=16101&provincia=T&region=T) | 205.318 | 60.609.713 |

Las celdas retenidas en la evidencia se ordenan como unidad, comunal y nacional en las dos variables seleccionadas. Los encabezados de gastos, educación, salud, CASEN, gestión territorial, personal, transferencias y Fondo Común Municipal aparecen en los cuatro HTML. Su constatación acredita la presencia de esas secciones. El portal permite uso no comercial con cita a **Sistema Nacional de Información Municipal (SINIM), SUBDERE, Ministerio del Interior**. Se procesó el HTML en memoria y se retuvieron solo encabezados permitidos y datos agregados públicos de la muestra. [Condiciones en la ficha](https://datos.sinim.gov.cl/ficha_comunal.php)

### Medición de cobertura

| Medida | Llave o denominador | Estado observado |
| --- | --- | --- |
| Comunas de referencia | `COUNT(DISTINCT cut)` | 346, con el corte de esta edición |
| Municipalidades en directorio SINIM | `COUNT(DISTINCT municipio_cut)` sobre las 345 entidades | 345/345 en el selector |
| Fichas con lectura comprobada | Una ficha con identidad y contenido por `municipio_cut` | 4/345 (1,16 %); quedan 341 por comprobar |
| Variables comprobadas | Por variable, año o edición, nivel territorial y clave de entidad o territorio según la variable | Ingreso percibido BEP 2025: cuatro claves. Población estimada: cuatro valores visibles, vigencia de la estimación pendiente. |
| Documentos de compra, actos de adjudicación o pagos | Según el identificador y la fuente oficial de cada hecho | Fuera de esta prueba. Los totales de SINIM sirven como contexto agregado. |

Al repetir el sondeo, registrar para cada variable unidad, fuente, año/edición, columna territorial y estado de la celda. Distinguir cero informado, vacío, sin información y no aplica. Una ficha abierta cuenta una sola vez en el indicador de acceso. Para un indicador comunal usar una sola observación por `cut`, año y variable cuando la fuente identifica ese territorio. Para las cifras de entidad usar `municipio_cut`. Excluir el comparador nacional de las sumas de niveles inferiores. Evitar sumar un total BEP con sus subtotales o duplicarlo al unir la entidad Cabo de Hornos a los dos territorios administrados. Mantener por separado las mediciones de datos contextualizados, actos de adjudicación y pagos acreditados. [Datos Municipales SINIM](https://datos.sinim.gov.cl/datos_municipales.php) · [Metodología de Corrupedia](../../../docs/metodologia.md)

## Límites MOP

La capa **Comunas, MapServer/1** expone una capa de entidades `esriGeometryPolygon`, `CUT_COM` de texto y SIRGAS Chile geográfico (`WKID 5360`). La publicación cartográfica declarada es **DPA 2018-11-29, escala 1:50.000**. `currentVersion=10.21` identifica la versión REST, separada de la edición de la cartografía. Los metadatos anuncian JSON y AMF, capacidad de consulta y `maxRecordCount=1000`. La respuesta de metadatos midió **6.399 B**. [Capa MapServer/1](https://rest-sit.mop.gob.cl/arcgis/rest/services/INTEROP/SERVICIO_DPA/MapServer/1?f=pjson)

| Consulta | Resultado observado |
| --- | --- |
| `CUT_COM = '13123'`, salida `4326`, `maxAllowableOffset=0.001`, `geometryPrecision=5` | Una entidad de Providencia, `OBJECTID 279`, un anillo cerrado de 12 posiciones incluyendo el cierre, **1.078 B**. SHA-256 del cuerpo `3a17dd2bca6db257929d7fc8bfd75bb0a18b2779887e2060dc4198a22482ae72`. |
| `where=1=1&returnCountOnly=true`, sin geometría | **345 registros de capa** en 13 B. El conteo escalar no mide CUT únicos, topología ni completitud cartográfica. |
| `CUT_COM IN ('12201','12202')`, sin geometría | Solo Cabo de Hornos, **440 B**. El metadato excluye el Territorio Antártico Chileno. El padrón conserva el CUT Antártica con estado cartográfico sin polígono en esta edición. |

Las URL completas y las huellas están en la evidencia. La respuesta geométrica se procesó en memoria. Se conservaron la referencia espacial, los atributos permitidos, el número de posiciones y el estado de cierre. La prueba mide la respuesta generalizada de una comuna. Quedan pendientes tamaño de la capa completa, paginación real, unicidad de CUT de la capa, topología, exactitud de los límites y rendimiento en mapa.

El metadato acredita a SUBDERE, IGM e INE y cita la Resolución 183/2018 de DIFROL para circulación, con leyenda para publicaciones autorizadas y revisión/validación de derivados. Las condiciones generales del portal MOP contemplan reproducción no comercial con cita de procedencia. La licencia específica del servicio y el alcance para reutilizar geometrías o visualizaciones derivadas quedan pendientes. La edición **DPA 2023** del Geoportal es una alternativa con metadatos verificados y descarga pendiente. Mantiene la escala 1:50.000 y excluye el polígono de la comuna Antártica. Su ficha indica condiciones de atribución y de revisión de derivados por DIFROL. [Condiciones MOP](https://www.mop.gob.cl/condiciones-de-uso/) · [DPA del Geoportal de Chile](https://geoportal.cl/geoportal/catalog/36391/division-politica-administrativa-2023)

## Reproducción

Para validar el CSV ya incluido, ejecutar desde la raíz del worktree con Python 3.9 o posterior:

```sh
python3 -B knowledge/territorio/padrones/generar_padron.py
```

Para cotejarlo byte a byte con la planilla, instalar `xlrd==2.0.2` en un entorno virtual y usar la copia local cacheada de `CUT_2018_v04.xls` o recuperar una copia nueva con la URL de abajo. Se comprobó la descarga pública de 69.120 B y se revisaron los términos accesibles antes de retener solo la proyección para revisión interna. El `robots.txt` de SUBDERE fija 10 s entre solicitudes y no excluye la ruta de la planilla. Respetar esa pausa al encadenar consultas al dominio. Verificar condiciones si el portal cambia. Conservar la planilla temporal fuera del repositorio.

```sh
curl --fail --silent --show-error --max-time 25 --max-filesize 80000 \
  'https://www.subdere.gov.cl/sites/default/files/documentos/CUT_2018_v04.xls' \
  -o /tmp/CUT_2018_v04.xls
python3 -B knowledge/territorio/padrones/generar_padron.py --xls /tmp/CUT_2018_v04.xls
```

El selector XLS es `Sheet 1!A1:G347`. El generador comprueba el SHA del XLS, la cabecera, la jerarquía CUT región/provincia/comuna, el total por región, la unicidad y el único caso de administración compartida. Agregar `--escribir` para regenerar el CSV deliberadamente. El CSV se serializa con UTF-8, LF, cabecera y orden ascendente por CUT.

| Artefacto | Bytes | SHA-256 |
| --- | ---: | --- |
| XLS oficial | 69.120 | `d1b7fc3abb93cea3d115861579297d8bbdc9a7c762c958e646cd01b804df1ea0` |
| Proyección CSV | 22.792 | `df316fe8b1d117d3e3e202d64751d3bc9ab5edfe504dabe72c5b0d476e9b5058` |

Para repetir los sondeos acotados, reutilizar primero las proyecciones fechadas y ejecutar estos comandos cuando haga falta actualizar la observación:

```sh
python3 -B knowledge/territorio/padrones/sondear.py sinim
python3 -B knowledge/territorio/padrones/sondear.py mop
```

El sondeo repite solo el selector y las cuatro fichas, o los metadatos y tres consultas MOP. Usa peticiones secuenciales por dominio y caché en memoria por URL durante la corrida. Ambos hosts respondieron 404 en sus rutas `/robots.txt`. Si aparece 401, 403, CAPTCHA, prohibición u otra barrera, detener el recurso. Las corridas conservan únicamente las proyecciones y huellas. `sha256_http` corresponde al cuerpo devuelto y `sha256_proyeccion` al JSON de `proyeccion`, ordenado por llave, UTF-8, sin espacios ni salto final. Las fichas pueden cambiar de huella en HTML y mantener sus celdas observadas. Las opciones SINIM de cinco dígitos se comprueban también por huella de CUT ordenados, uno por línea con LF final.

## Brechas de integración

1. Cerrar la equivalencia histórica completa para series anteriores a Ñuble y cotejar nombres jurídicos/IDs de organismos compradores cuando entren a producción.
2. Cotejar las 341 fichas SINIM restantes si se necesita cobertura nacional de acceso. Comprobar por variable su vigencia, unidades, cambios de edición y disponibilidad real.
3. Confirmar edición para el mapa, licencia específica, leyenda y validación DIFROL aplicables. La [tanda interregional](../cartografia/README.md) cotejó los 345 pares de CUT y cuatro geometrías. Restan la topología nacional y el peso de los derivados.
4. Para Antártica conservar la fila territorial y el vínculo administrativo con Cabo de Hornos. Definir su estado sin polígono en el mapa y preservar su acceso por lista.
