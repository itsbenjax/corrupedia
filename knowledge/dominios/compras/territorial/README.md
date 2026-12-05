# Compras municipales por CUT

Corte del **5 de diciembre de 2026**. El CSV oficial de ChileCompra aportó totales de **330 de 345 entidades municipales (95,65 %)** en las 16 regiones para el ejercicio 2025. La segunda prueba individualizó **17 municipios en 16 regiones** con adjudicaciones activas en OCDS, con publicación y adjudicación informadas en 2026. Las dos pruebas registran operaciones o compromisos de compra. El pago por contrato requiere una fuente de desembolso y su vínculo documental. [Totales por CUT](totales-2025.csv) · [Muestras para cobertura](muestras.csv) · [Catálogo](fuentes.json) · [Metodología de ChileCompra](https://www.chilecompra.gob.cl/analiza-los-datos-de-compras-publicas/)

## Agregado oficial 2025

En **Datos Abiertos › Compradores › Municipalidades › Organismos compradores del sector**, el filtro **AÑO 2025 / MECANISMO DE COMPRA Todos** mostró 422 resultados, 10 por página y actualización visible 05-12-2026. El botón **Descargar datos** de esa sección produjo un CSV de 24.314 bytes con las 422 filas. La tabla declara montos brutos, con impuestos incluidos. El encabezado `Nombre proveedor` también aparece en el CSV de compradores. Se verificaron nombre, número de OC y monto CLP de cuatro filas contra la misma tabla. El identificador de fila se cuenta desde la cabecera como fila 1. [Vista Municipalidades](https://datos-abiertos.chilecompra.cl/organismos-compradores/municipalidades) · [Huella y proyección](agregado-2025.json) · [Cotejo de la interfaz](observaciones.json)

| Comuna | CUT | Institución ChileCompra | Fila oficial | OC 2025 | Monto bruto 2025 (CLP) |
| --- | --- | --- | ---: | ---: | ---: |
| Iquique | `01101` | `87175` | 25 | 1.704 | 32.211.691.057 |
| Valparaíso | `05101` | `87402` | 36 | 1.548 | 23.886.129.925 |
| Punta Arenas | `12101` | `86580` | 117 | 1.459 | 9.169.918.223 |
| Cabo de Hornos | `12201` | `116407` | 200 | 405 | 5.299.416.351 |

El **Registro histórico de organismos compradores** contiene 7.572 filas y 1.296 códigos distintos de institución en todos los sectores. Se buscó el nombre completo de la municipalidad, normalizando tildes, puntuación, mayúsculas y el prefijo municipal, con un único código en el sector Municipalidades. Se obtuvieron 333 coincidencias nominales con el padrón. En 332 de ellas, al menos una región de unidad publicada en el directorio coincide con la región del asiento. El CSV anual se enlazó a esas candidatas por denominación institucional completa normalizada, con coincidencia única. El código de institución procede del directorio. El CSV anual carece de código y de CUT. Se conservaron los nombres y los montos originales correspondientes a las 330 coincidencias positivas, con una fila por CUT, código de institución y ejercicio. [Padrón territorial](../../../territorio/padrones/padron.csv) · [Proyección del directorio](directorio.json) · [Descarga de ChileCompra](https://datos-abiertos.chilecompra.cl/descargas/complementos)

Cobertura del agregado por región, en orden de prefijo CUT. **01** 7/7 · **02** 9/9 · **03** 9/9 · **04** 12/15 · **05** 36/38 · **06** 32/33 · **07** 30/30 · **08** 31/33 · **09** 32/32 · **10** 30/30 · **11** 9/10 · **12** 9/10 · **13** 48/52 · **14** 12/12 · **15** 4/4 · **16** 20/21. [Totales por CUT](totales-2025.csv)

Los **15 CUT sin agregado atribuible en este corte** quedan pendientes. Hay doce variantes nominales con candidatos en el directorio, entre ellas una entrada de Los Álamos rotulada como departamento comunal. Florida (`08104`) tiene divergencia entre Biobío en el padrón y Metropolitana en el campo región de unidad del directorio. Quilicura (`13125`) y San Joaquín (`13129`) tienen códigos en el directorio y quedaron fuera de la coincidencia con el CSV 2025. Estos estados se mantienen como ausencia de cruce o de observación y carecen de importe imputado. El universo del sector en la vista incluye entidades fuera del padrón municipal. Se excluyeron corporaciones y demás entidades sin vínculo institucional comprobado. Antártica (`12202`) comparte administración con Cabo de Hornos. Su dato financiero queda atribuido una sola vez a la entidad `12201`. La exportación incluyó a Providencia en el total nacional. Se dejó su evidencia de cobertura en el carril piloto. [Directorio y candidatos](directorio.json) · [Regla del padrón](../../../territorio/padrones/README.md) · [Piloto Providencia](../evidencia.md)

El informe anual de ChileCompra consigna 1.868.361 OC y US$21.953 millones a nivel nacional. Para el sector Municipalidades consigna US$4.406 millones (20,1 %). Son magnitudes de la metodología y corte del informe. La suma de las 330 filas acotadas del portal corresponde a ese subconjunto, con 545.562 OC y $3.887.634.927.644 CLP brutos. Mantener origen, moneda, ejercicio y universo al presentar ambas cifras. [Informe 2025, pp. 1–2](https://www.chilecompra.gob.cl/wp-content/uploads/2026/07/Cifras_Nacionales_MercadoPublico_2025.pdf) · [Condiciones ChileCompra](https://www.chilecompra.gob.cl/terminos-y-condiciones-de-uso/)

## Contraste OCDS 2026

Se ejecutaron cuatro lotes de códigos públicos conocidos. Los buscadores y documentos municipales sirvieron para localizar los códigos; el contenido probatorio procede de ChileCompra. De 29 consultas, se proyectaron 27 registros con vínculo comprador–unidad–institución corroborado. Una respuesta declaró 429.236 bytes y se dejó fuera por el límite por registro. Otra respondió HTTP 200 con estado aplicativo 404 y sin `records`. El selector es `records[0].compiledRelease`. Se exige que `buyer.id` sea la parte con rol comprador, que su nombre institucional coincida con el directorio y que el código de la unidad esté asignado a una sola institución del directorio. El vínculo se hace por el rol comprador, preservando además la región observada y el CUT del asiento. [Portal OCDS](https://datos-abiertos.chilecompra.cl/descargas/procesos-ocds) · [Primera ronda](lote-1.jsonl) · [Ampliación](lote-2.jsonl) · [Contrastes](lote-3.jsonl) · [Último lote](lote-4.jsonl)

| CUT | Licitación 2026 | Comprador OCDS | ID de adjudicación activa |
| --- | --- | --- | --- |
| `01101` | `2405-71-LP26` | `CL-MP-3397` | `9662812` |
| `05101` | `2427-25-LE26` | `CL-MP-3419` | `9646952` |
| `12101` | `2355-7-LP26` | `CL-MP-3348` | `9633369` |

Cada registro conserva emisor, OCID, fecha de publicación del paquete, inicio y cierre informados de licitación, estado de licitación, ID, estado, fecha y valor de cada adjudicación, e IDs de contratos presentes. Los valores OCDS son los de `awards[].value` en su moneda original. El tratamiento de impuestos se deja sin determinar en estas adjudicaciones. Se eligió una licitación con adjudicación activa y valor CLP positivo por CUT para el índice de 2026. El estado original de licitación se conserva separado. La aceptación de una OC, una adjudicación activa y el monto agregado representan hechos distintos. [Selección por CUT](muestras.csv)

## Reproducción

- **Directorio y registros individuales.** Desde la raíz, usar Python 3.9 o superior y ejecutar lo siguiente. El programa consulta el ZIP enlazado por el botón **Registro histórico de organismos compradores** y los endpoints OCDS individuales publicados. Procesa los cuerpos en memoria. Aplica una pausa de tres segundos entre inicios de solicitudes del mismo host y un máximo de nueve códigos conocidos por lote. La caché externa guarda proyecciones y recibos, incluida la huella SHA-256 del cuerpo HTTP de origen. La opción `--renovar` fuerza una nueva consulta. No encadenar lotes en paralelo ni reintentar automáticamente si el servicio limita el acceso.

```sh
ruta=knowledge/dominios/compras/territorial
cache=$(mktemp -d)
python3 -B "$ruta/sondear.py" directorio --cache "$cache"
for lote in "$ruta"/lote-*.csv; do
  python3 -B "$ruta/sondear.py" ocds --lote "$lote" --cache "$cache" || break
  sleep 3
done
python3 -B "$ruta/verificar.py"
```

- **Exportación agregada.** Abrir la [vista Municipalidades](https://datos-abiertos.chilecompra.cl/organismos-compradores/municipalidades), ubicar **Organismos compradores del sector** y fijar 2025 y Todos en esa sección. La página también ofrece una descarga de proveedores en un bloque diferente. [capturar-agregado.js](capturar-agregado.js) comprueba la sección y los filtros, usa su botón público y retiene únicamente el nombre de comprador admitido y tres valores numéricos. La función recibe el arreglo de `nombres_institucion` de los cruces con `region_compatible=true` en `directorio.json`. Ejecutarla como `await (<función>)(<arreglo>)` en esa vista. El CSV original se mantuvo en memoria. Registrar nombre del archivo, hora de consulta, actualización visible, filtros y huella de sus bytes. Comparar la huella con [agregado-2025.json](agregado-2025.json). Si cambió el corte, revisar contenido y cobertura antes de sustituir la evidencia.
- **PDF.** Abrir el [informe enlazado por ChileCompra](https://www.chilecompra.gob.cl/estadisticas-mercado-publico/), cotejar pp. 1–2 y calcular `shasum -a 256` sobre el PDF oficial si se guarda una copia temporal. El recibo y los números mínimos están en [observaciones.json](observaciones.json).
- **Acceso y minimización.** El host de fichas de Mercado Público permanece detenido tras el 403 del carril B. El directorio y los registros OCDS usan servicios oficiales independientes. La API v1 documenta consultas por organismo con ticket. Analiza devolvió error TLS. Ante TLS/CA, CAPTCHA, 401, 403 o prohibición, detener ese destino. Los archivos conservan exclusivamente claves públicas de proceso e institución, fechas, estados y cifras admisibles. Las descargas transaccionales masivas quedan fuera de la receta. Las licencias específicas del ZIP, el agregado y el PDF quedan pendientes. OCDS declara CC0 1.0 en los paquetes leídos. [API v1](https://www.chilecompra.gob.cl/api/) · [Recibos de acceso](observaciones.json) · [Fuentes](fuentes.json)

`verificar.py` comprueba el padrón, los códigos y selectores, las huellas del catálogo, las 330 filas enlazadas, la cobertura de las 16 regiones y ambos CSV derivados. `--escribir` actualiza solo `totales-2025.csv` y `muestras.csv` a partir de las proyecciones congeladas. El índice ofrece 346 observaciones, correspondientes a 329 agregados nuevos y 17 expedientes de 2026. Varios ejercicios pueden respaldar al mismo municipio.
