# Contrato del catálogo de fuentes

Cada carril entrega un archivo `fuentes.json` en su carpeta con una lista de objetos. El integrador reúne esos objetos en `knowledge/catalogo/fuentes.csv`. Un recurso puede tener varios usos, pero conserva un único ID. Si se aportan varias ediciones o consultas, documentarlas en la evidencia. Las rutas de evidencia parten de la raíz del repositorio.

| Campo | Contenido |
| --- | --- |
| id | Identificador único y estable con prefijo del carril. |
| organismo, familia | Organismo que emite el dato y materia. |
| cut | Código de comuna de cinco caracteres solo para fuentes comunales, vacío para nacionales. |
| entrada, endpoint | URL oficial de entrada y URL exacta consultada, si se conoce. |
| metodo, formato, granularidad | Forma de acceso, formato y unidad de observación. |
| periodo, paginacion, limites, licencia | Alcance temporal confirmado, mecánica de paginación, restricciones y términos específicos o pendientes. |
| estado | descubierta, verificada, muestra reproducida, restringida, caída o sin fuente localizada. |
| fecha, huella, evidencia | Fecha ISO de consulta, SHA-256 de muestra o proyección definida en evidencia (vacío si no se obtuvo), y ruta local de respaldo. |
| responsable, alternativa | Responsable técnico del registro y vía de verificación manual o siguiente consulta. |

`verificada` requiere comprobar contenido pertinente. `muestra reproducida` requiere identificador o selector, evidencia de contenido, huella con alcance declarado e instrucciones para reproducir. Una portada o un registro en un directorio no comprueba documentos de un municipio. Una fuente descubierta puede carecer de prueba de acceso. Ningún estado autoriza redistribución por sí solo.
