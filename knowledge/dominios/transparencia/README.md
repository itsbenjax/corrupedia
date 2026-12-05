# Transparencia activa y fiscalización municipal

El directorio del Consejo para la Transparencia identifica 345 municipalidades mediante códigos MU. En el corte del 5 de diciembre de 2026 había 327 enlaces de TA al Portal de Transparencia del Estado y 18 filas donde el directorio señalaba que el organismo no publicaba en el portal común. En ambos grupos pueden existir sitios propios. La comprobación del acceso automatizado al host del PTE se detuvo por un 403 en robots.txt. Las URL del directorio son rutas declaradas. [Directorio CPLT](https://www.consejotransparencia.cl/transparencia_activa/datoabierto/archivos/lista_enlaces_banner_sai.html)

La base de fiscalización 2026 incluye 345 registros del proceso 111. La muestra guarda la entidad, el identificador de fiscalización, el rol, el estado y el número de fila en la hoja original. «Finalizado» describe el procedimiento de fiscalización al órgano. Para hablar de sanciones o resoluciones firmes se debe consultar el expediente específico y su situación procesal. El informe describe 21 municipios con sitio propio al momento del trabajo de campo; la fecha y la definición difieren del directorio consultado en diciembre. [Informe del proceso](https://www.consejotransparencia.cl/wp-content/uploads/2026/11/Informe_FC_Municipalidades_2026_v2.pdf) · [Descarga oficial](https://www.consejotransparencia.cl/wp-content/uploads/2026/11/BBDD-Municipalidades-2026.xlsx)

## Correspondencia institucional

El script selecciona códigos MU y contrasta la denominación única de la municipalidad en el padrón nacional. Normaliza tildes y el tratamiento «Ilustre». La tabla explícita de variantes cubre, entre otras, San Pedro de Melipilla (13505), Puerto Natales (12401), Cabo de Hornos y Antártica (12201) y las grafías de Marchihue (06204). El directorio escribe «Marchige» para MU165; el informe mensual de noviembre de 2015 explicita el mismo código para Marchigüe. Una fila ambigua o un cambio en el universo detiene la proyección. Para Providencia, el código MU228 carece de enlace TA en la columna del PTE, y la fila 228 de Proceso_111 acredita la fiscalización 13121 con rol F292-26. El mismo número 228 en esos dos lugares es accidental. [Informe mensual CPLT, p. 24](https://www.consejotransparencia.cl/consejo/site/artic/20151229/asocfile/2015_11_informe_mensual_pdt.pdf#page=24)

## Reproducción

Descargar en una carpeta temporal el HTML y el Excel enlazados arriba (641.029 y 1.192.508 bytes en este corte). Sus huellas SHA-256 son `536de6fa369baeb7acb8db2856872420bfb87cb2283da31b97c19063940f2721` y `5c60c0736731893e940bf8e23c16efff484da39f9306b43cb83f105edf32bc6e`, respectivamente. La base contiene más campos que los retenidos en el repositorio. El extractor omite calificaciones y observaciones libres.

```sh
python3 knowledge/dominios/transparencia/proyectar.py --html /tmp/directorio.html --xlsx /tmp/municipios-2026.xlsx --salida /tmp/cplt-proyeccion
diff -ur knowledge/dominios/transparencia/2026-12-05 /tmp/cplt-proyeccion
```

En la cobertura, la fiscalización cuenta como muestra de su propia familia. Los destinos TA declarados figuran como descubiertos hasta disponer de evidencia sustantiva del portal municipal.
