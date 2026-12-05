# Documentos municipales

Consulta del **5 de diciembre de 2026**. Se cotejaron **15 documentos** de municipios cuyas portadas ya estaban verificadas. Hay al menos un documento adicional en cada una de las doce regiones que carecían de muestras documentales y una recepción de obra adicional en la Metropolitana. Junto con las cuatro muestras de [portales](../portales/README.md), el inventario suma 19 documentos en las 16 regiones. Esta selección permite comprobar ejemplos de cada familia y deja pendiente la cobertura de los 345 municipios.

| Región | Municipio y documento cotejado |
| --- | --- |
| 01 · Tarapacá | Alto Hospicio, Decreto 9142/2023 y Acuerdo 330 sobre transporte de residuos. |
| 02 · Antofagasta | Antofagasta, Ordenanza 3 sobre separación de envases y embalajes, con certificado de la sesión 25. |
| 03 · Atacama | Chañaral, extracto publicado del Decreto 1711 sobre enmienda al plan regulador. |
| 04 · Coquimbo | Los Vilos, certificado sobre medios de apoyo al Concejo, vinculado a la sesión del 11 de diciembre de 2024. |
| 06 · O’Higgins | Requínoa, decreto y certificación de aprobación del reglamento del Concejo. Doñihue, escala municipal por grado vigente desde junio de 2026. |
| 07 · Maule | Río Claro, Decreto 3605 y Acuerdo 376 sobre derechos de aseo domiciliario. |
| 08 · Biobío | Talcahuano, cuadro de ingresos de la Cuenta Pública 2025, p. 10. Cabrero, publicación municipal de la escala general de la Contraloría. |
| 09 · La Araucanía | Collipulli, Acta Ordinaria 29 del 8 de octubre de 2025, con aprobación del acta anterior. |
| 10 · Los Lagos | Quellón, Decreto 3916 del 16 de octubre de 2026 sobre intervención sanitaria en el vertedero municipal. |
| 11 · Aysén | Guaitecas, Ordenanza 998 sobre tenencia responsable y Acuerdo 44. |
| 13 · Metropolitana | Colina, acta DOM del 5 de agosto de 2022 que recibe provisoriamente y sin observaciones el CESFAM La Reina. |
| 15 · Arica y Parinacota | Camarones, Reglamento 1 de planta municipal, publicado en 2019. |
| 16 · Ñuble | Chillán, Decreto 9497/2026 que aprueba modificaciones y el texto refundido de derechos municipales para 2027. |

Las muestras corresponden a once actos, dos escalas, una cuenta pública y una recepción de obra. En Doñihue se comprobaron los componentes de la escala municipal para un grado y estamento. La tabla publicada por Cabrero tiene alcance general y su aplicación a cargos del municipio queda por cotejar. El acta de Colina acredita una recepción provisoria. La recepción definitiva y cualquier desembolso requieren su propio respaldo.

## Brechas para integración

- **Cuentas públicas.** La cuenta 2025 de Antofagasta agotó el límite de lectura parcial en el capítulo de Secretaría Municipal (pp. 100–101). Los servidores de Palena y Guaitecas devolvieron HTTP 200 a una solicitud parcial y se cerró la respuesta sin leer el cuerpo. Pedir a esos municipios el capítulo de gestión o el balance como archivo separado.
- **Actas.** El Acta 117 de Río Claro y el Acta 01/2026 de General Lagos agotaron el límite de lectura parcial. Para esas sesiones conviene un certificado del acuerdo o una copia accesible. La prueba de Collipulli acredita el punto de aprobación del acta anterior y se limita a las pp. 1–2.
- **Obras.** En Palena, el Decreto 2096 y el acta de entrega de terreno del sector Aeródromo son candidatos para una consulta a la DOM. El expediente en SNIFA superó el límite de tamaño. En Canela, la p. 121 de la cuenta de gestión 2024 orienta la búsqueda hacia recepciones de la EGR y SERVIU. El PDF agotó la lectura parcial. Pedir actas y folios antes de incorporar obras individuales.
- **Remuneraciones.** La escala de Hualañé de febrero de 2026 quedó pendiente porque el servidor devolvió HTML para `robots.txt`. La alternativa es solicitar la tabla por grado y estamento a Administración y Finanzas. Los índices de Los Vilos y Río Verde conservan su estado de la tanda previa.

## Archivos y reproducción

- [fuentes.json](fuentes.json) usa el contrato del catálogo. [muestras.csv](muestras.csv) usa el CUT municipal y referencia los IDs del catálogo.
- [evidencia.json](evidencia.json) conserva las páginas físicas del PDF, los marcadores institucionales, las consultas HTTP y las alternativas. Para agregar cobertura documental, el integrador puede contar únicamente las filas con estado `muestra reproducida`. Las otras 17 filas registran candidatos y restricciones.

La huella es SHA-256 de la proyección con URL final, formato y marcas normalizadas por página. Se serializa en JSON UTF-8 con claves ordenadas, separadores compactos y sin escape ASCII. La lectura se limita a las páginas indicadas. El máximo de descarga directa fue 2.048 KiB por PDF, con 2.250 KiB para la primera página del decreto de Alto Hospicio. Los ensayos parciales, registrados en los candidatos, usaron hasta diez bloques de 64 KiB en memoria. Las tablas, extractos y referencias oficiales se cotejaron en el origen publicado.

Se reutilizaron las restricciones previas, el agente de consulta y el control de tasas del carril de portales. Cuando la respuesta de robots fue HTML, se detuvo el acceso al contenido. La primera serie en LeyChile repitió la consulta de robots antes de guardar ese resultado en la caché de restricciones. No se solicitó el contenido de LeyChile. Se conservan exclusivamente marcadores de cada muestra y referencias oficiales. Las condiciones de reutilización siguen pendientes.

La comprobación local revisa la correspondencia entre los tres archivos, los estados, la cobertura, los CUT y las URL duplicadas con el carril previo.

```sh
python3 -B knowledge/territorio/documentos/verificar.py
```

La reproducción en red acepta un ID de documento a la vez y compara la huella. Requiere Python 3.9 o posterior y `pypdf==5.9.0`. Las páginas marcadas para OCR usan macOS con Swift, PDFKit y Vision.

```sh
python3 -B knowledge/territorio/documentos/verificar.py --id documentos-colina-recepcion-cesfam
python3 -B knowledge/territorio/documentos/verificar.py --id documentos-alto-hospicio-9142
```
