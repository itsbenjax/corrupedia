# Presupuesto, devengo, transferencias y dotación municipal

Fuente: **Sistema Nacional de Información Municipal (SINIM), SUBDERE, Ministerio del Interior**. El sitio permite utilizar la información con fines no comerciales y exige citar al sistema. El corte consultado el 5 de diciembre de 2026 se limita al ejercicio 2025. [Consulta oficial y condiciones](https://datos.sinim.gov.cl/datos_municipales.php)

La planilla de Providencia devuelve 208.877.000 M$ de presupuesto inicial de gastos, 224.381.528 M$ vigentes, 204.431.196 M$ devengados, 110.887.973 M$ de transferencias corrientes y 595 funcionarios de planta. Los montos son miles de pesos nominales de 2025. Cada variable conserva la magnitud original. La ejecución agregada carece de una llave de contrato, documento de pago y destinatario individual.

| Columna | Medida SINIM | Alcance |
| --- | --- | --- |
| BPIGM | Presupuesto inicial de gastos municipales | Autorización inicial del ejercicio, M$. |
| BPVGM | Presupuesto vigente de gastos municipales | Autorización actualizada, M$. |
| IADM11 | Gastos municipales totales devengados | Obligaciones reconocidas, M$. |
| IADM60 | Transferencias corrientes | Agregado de la entidad, M$. Puede estar incluido en el total devengado. |
| IRH05 | Número de funcionarios de planta | Personas de planta. Otras modalidades y remuneraciones individuales quedan fuera. |

El adaptador lee el XML Spreadsheet que entrega «Descargar planilla Excel» en Datos Municipales. Los IDs de filtros provienen del formulario oficial y sus opciones. Preserva toda marca de ausencia, incluidas las celdas «No Recepcionado». La columna de unidad y los códigos de variable se comprueban antes de aceptar filas. El parámetro de corrección monetaria está desactivado.

## Reproducción

Con Python 3.9 o posterior desde la raíz del repo:

```sh
python3 knowledge/territorio/sinim/extraer.py --salida /tmp/sinim-comprobacion piloto
python3 knowledge/territorio/sinim/extraer.py --salida /tmp/sinim-comprobacion 01 12 16
```

La misma herramienta admite los 16 códigos regionales, uno por argumento. Cada consulta contiene solo cinco indicadores, una región y un ejercicio. Los CSV de [2025](2025/) guardan la proyección por municipio y los JSON documentan parámetros, hora de prueba, tamaño de la respuesta y SHA-256 de la respuesta y de la proyección. Contrastar los CSV con `cmp`; la marca de tiempo de una nueva prueba será distinta. La fila de Providencia de la consulta piloto debe coincidir con su fila del lote 13. Para otra edición, usar una carpeta nueva y conciliar cambios antes de incorporarlos.

La muestra interregional incluye Tarapacá, Magallanes y Ñuble. En las 16 consultas regionales se recuperaron 345 filas municipales distintas. Cinco entidades presentan «No Recepcionado» en los cuatro indicadores financieros. En dotación hay 17 con esa marca. La cobertura numérica-financiera es 340/345 y la de dotación de planta 328/345. Una fila del exportador sin dato numérico solo prueba la observación de esa marca.


## San Pablo, CUT 10307

La consulta original y un segundo acceso el 5 de diciembre de 2026 a las 22:05:35 UTC devolvieron literalmente cero en IRH05 de San Pablo. La proyección del lote 10 volvió a coincidir byte a byte. Se marca «cero informado, plausibilidad pendiente». La sección 6.4 del reporte comunal 2026 de la BCN incluye para 2025 viáticos de planta y contrata en una misma partida y declara como fuente a SINIM. Difiere tanto la unidad como el concepto. La comprobación de la cantidad efectiva todavía requiere un recuento municipal agregado para ese ejercicio. [Recibo de la segunda consulta](cotejo-10307.json) · [Reporte BCN, sección 6.4](https://www.bcn.cl/siit/reportescomunales/reporpdf.html?anno=2026&idcom=10307)
