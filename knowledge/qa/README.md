# Verificación del corte

Desde la raíz del repositorio, ejecute con Python 3.9 o posterior:

```sh
python3 -B -m knowledge.qa.verificar
```

El comando falla si los derivados difieren de las fuentes de carril, hay CUT repetidos, queda un manifiesto vacío, difieren numeradores, faltan pruebas o se altera la proyección comprobada. Recuenta explícitamente los casos descubiertos. Comprueba formatos versionados y patrones acotados de información sensible. El barrido automático se complementó con revisión independiente del contenido.

| Control | Evidencia que contrasta |
| --- | --- |
| Catálogo, territorio y geografía | IDs únicos, estados, URL, fechas, huellas, archivos de respaldo, padrón SUBDERE, pares CUT del MOP, excepciones, sumas por región y referencias de cada manifiesto. |
| Presupuesto y gasto | Huellas de 16 lotes SINIM, concordancia del piloto con el lote regional, estados y alcance de seis expedientes de Providencia y el caso del decreto observado en Río Claro. |
| Cruces adversos | Homónimo y cese, URL caída o acceso restringido, documento corregido, recinto compartido, doble registro de un egreso, pago parcial, moneda, orden mal tipificada, cero, posible variante de folio, fuente insuficiente e importe sin respaldo. |
| Compras territoriales | 330 agregados de 2025, 17 adjudicaciones regionales y el acto del piloto y trazas de la correspondencia a entidades y unidades compradoras. |
| Portales y mandatos | Regeneración de los estados de portada, comprobación de los 32 registros del nuevo lote documental, nueve observaciones electorales de seis comunas y las proyecciones minimizadas del ejemplo de autoridad. |
| Instituciones y transferencias | Claves CPLT, cortes de los directorios y de DIPRES, correspondencia de enlaces, roles de otorgante/receptor, huellas y estado de la comprobación de cada instrumento. |

Para verificar por separado los archivos generados o reconstruirlos después de incorporar una tanda:

```sh
python3 -B knowledge/catalogo/compilar.py --verificar
python3 -B -m knowledge.cobertura.generar --verificar
```

Sin `--verificar`, ambos comandos escriben los derivados. El cambio queda sujeto a la comparación por CUT, estado, fuente y período. Una huella distinta puede indicar otra edición, un archivo incompleto o una corrección del organismo. Se conserva la versión previa y se documenta el resultado.

## Comparar con originales

Con copias autorizadas en una carpeta temporal fuera del repositorio, añada los recursos disponibles al comando. Los verificadores de origen comparan bytes o repiten selectores según cada receta.

```sh
python3 -B -m knowledge.qa.verificar \
  --cache-compras "$CACHE_CHILECOMPRA" --fragmento-bip "$FRAGMENTO_BIP" \
  --html-cplt "$DIRECTORIO_CPLT" --xlsx-cplt "$FISCALIZACION_CPLT"
```

El fragmento BIP son los primeros 65.536 bytes de la edición indicada. El cache de ChileCompra del piloto contiene seis respuestas OCDS y tres archivos 7z. Las dos entradas CPLT deben ser del mismo corte. Para fuentes con otros formatos, siga el manual del carril correspondiente. [Compras](../dominios/compras/evidencia.md) · [BIP](../dominios/obras/README.md) · [CPLT](../dominios/transparencia/README.md) · [Transferencias](../dominios/transferencias/evidencia.md) · [Autoridades](../dominios/autoridades/evidencia.md)

La evidencia de corrección enlaza el informe inicial, el segundo corte y las decisiones de integración. Los informes describen los archivos revisados en su fecha. [Primer informe Opus](revision-opus.md) · [Segundo informe Opus](revision-final-opus.md) · [Correcciones y condiciones abiertas](resolucion.md) · [Cotejo independiente de cierre](cierre-opus.md)
