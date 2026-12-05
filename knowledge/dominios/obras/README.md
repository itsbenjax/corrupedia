# Obras e iniciativas de inversión

La base del Banco Integrado de Proyectos identifica iniciativas por código BIP, parte, año y etapa postulada. El 5 de diciembre de 2026 se tomó un fragmento de 65.536 bytes de los 55.830.861 anunciados en la respuesta 206. SHA-256 del fragmento: `9b8c68e90e2111de4c70d71461b8520ed516e4950a1cc979eac0eb300a34d7e7`. Se retuvieron siete filas con comuna identificada e institución responsable municipal. La selección sigue el orden del archivo y carece de valor estadístico nacional. [BIDAT · recurso 2026](https://bidat.gob.cl/details/ficha/dato/iniciativas-de-inversion-2026) · [Licencia CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es)

La iniciativa 40019869, parte 0, identifica a la Municipalidad de Casablanca y una postulación a la etapa de ejecución en 2026. Eso permite mostrar **etapa postulada: ejecución**. Para afirmar que la obra comenzó hace falta acta de entrega de terreno, orden de inicio u otra evidencia del proyecto. Para afirmar que terminó hay que identificar la recepción y su alcance. Un proceso de compra solo se conecta con el BIP cuando algún documento identifica las dos claves. La proximidad a una calle, un recinto o un pin queda fuera del cruce.

La ficha de descarga genera un enlace temporal. El adaptador resuelve el botón público en cada prueba. La API de la instancia CKAN está excluida para rastreadores en su robots.txt; se utilizó la descarga ofrecida directamente por BIDAT. [Directorio del SNI](https://sni.gob.cl/datosabiertos/)

```sh
python3 knowledge/dominios/obras/muestra_bip.py --salida /tmp/bip-muestra.csv
cmp /tmp/bip-muestra.csv knowledge/dominios/obras/postulaciones-2026.csv
```

El campo bruto `CMN_CLAVE` se conserva. Su valor decimal integral se normaliza para compararlo con CUT, y se comprueba el nombre del municipio responsable. Un CUT de localización por sí solo no identifica al órgano ejecutor. Las cuentas de usuario, descripciones libres y avances declarados quedan fuera de esta proyección.
