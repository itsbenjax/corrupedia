# Correspondencia para el mapa

El 5 de diciembre de 2026, la consulta de **atributos** a la DPA 2018 del MOP devolvió 345 pares únicos de región y CUT comunal en 17.547 bytes. Coinciden con 345 de las 346 entradas del padrón SUBDERE. La capa excluye expresamente el territorio antártico. La comuna 12202 sigue disponible en la lista de comunas y conduce a la entidad municipal 12201. [Capa MOP](https://rest-sit.mop.gob.cl/arcgis/rest/services/INTEROP/SERVICIO_DPA/MapServer/1) · [Padrón y ficha de versión](../padrones/README.md)

| Comuna observada | CUT | Tolerancia, grados | Posiciones decimales | Anillos | Posiciones, incluido cierre | Bytes de la respuesta |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Providencia | 13123 | 0,001 | 5 | 1 | 12 | 1.078 |
| Antofagasta | 02101 | 0,01 | 4 | 4 | 114 | 2.719 |
| Castro | 10201 | 0,01 | 4 | 4 | 57 | 1.594 |
| Chillán | 16101 | 0,01 | 4 | 1 | 35 | 1.156 |

Las respuestas geométricas usan EPSG:4326. La ficha de origen identifica SIRGAS Chile (WKID 5360), escala 1:50.000 y publicación el 29 de noviembre de 2018. Las cuatro respuestas contienen polígonos con anillos cerrados. Estos tamaños dependen de la geometría y los parámetros. Quedan sin medir el peso del conjunto nacional renderizado, la integridad topológica entre comunas y el detalle adecuado para cada nivel de zoom.

La clave de navegación es `edicion_dpa + CUT territorial`. El padrón relaciona cada comuna con su entidad municipal y las fuentes fiscales remiten a esta última. Un centroide solo sirve para situar una etiqueta o un pin. La consulta conserva tamaños, selectores y huellas. Para distribuir un mapa derivado, falta resolver la licencia aplicable y la revisión de DIFROL que indica el MOP. [Metadatos y consultas de la muestra](corte-2026-12-05.json) · [Piloto Providencia](../padrones/evidencia-2026-12-05.json)

Desde la raíz, `python3 -B -m knowledge.territorio.cartografia.verificar` coteja un máximo de cuatro respuestas, en serie y con tope de 150.000 bytes por respuesta. En una edición distinta, `--salida` permite guardar el nuevo corte en una ruta libre para revisarlo. La compilación y el QA ordinario usan el corte guardado y funcionan sin red.
