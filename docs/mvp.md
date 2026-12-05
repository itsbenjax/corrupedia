# Demo de compras municipales

**Recorrido:** Chile → región → comuna → compras municipales → ficha del contrato.

Desde una vista cenital 3D de Chile, la persona elige una región y luego una comuna. También puede completar el recorrido por una lista de regiones y comunas usando el teclado. Ambas rutas abren el mismo listado de compras y las mismas fichas. Las comunas sin contratos cargados muestran «Sin datos en esta demo». No se les asigna gasto cero.

## Qué muestra una ficha

| Campo | Criterio |
| --- | --- |
| Compra y municipio comprador | Título reconocible del contrato y nombre oficial de la municipalidad. La comuna corresponde al organismo que compra. |
| Identificación | ID oficial del proceso y referencia del contrato o de la línea adjudicada cuando corresponda. |
| Monto adjudicado | Importe, moneda y tratamiento de impuestos según el acto de adjudicación. Si los impuestos no se especifican, indicarlo. |
| Proveedor adjudicado | Denominación que figura en el documento, respetando la [metodología](metodologia.md). |
| Gasto efectivamente pagado | Campo independiente. Mostrar únicamente el importe acreditado, el período y su respaldo. Si falta evidencia, mostrar «Pago no verificado». |
| Respaldo | Fecha del acto, enlace al documento oficial y fecha de consulta. Si hay pagos acreditados, añadir sus referencias por separado. |

## Cuándo está lista la demo

Elegir una comuna con pocos contratos reales cuyos documentos oficiales puedan abrirse. Por cada contrato, comprobar monto y proveedor en el acto correspondiente y repetir el recorrido por mapa y por lista hasta ese mismo documento. Si se muestran cifras agregadas, identificarlas como totales de la muestra y mantener separados adjudicaciones y pagos.

Providencia es la comuna piloto de la base de conocimiento. Se cotejaron seis expedientes, con el alcance documental y contable de cada uno. La aceptación de la demo requiere comprobar el recorrido desde mapa y lista hasta esos respaldos en la aplicación. [Expedientes del piloto](../knowledge/dominios/compras/evidencia.md) · [Cobertura territorial](../knowledge/cobertura/resumen.md)
