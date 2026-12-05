# Diccionario y claves de relación

## Unidades y claves

| Unidad | Clave que se conserva | Alcance del cruce |
| --- | --- | --- |
| Región y comuna | Edición del padrón, CUT regional de dos caracteres y CUT territorial de cinco | La geometría se solicita por CUT y edición. El padrón enlaza la comuna con el `municipio_cut` de su administración en ese corte. Desde 2002 Antártica comparte la administración de Cabo de Hornos. |
| Entidad pública | Identificador en el sistema emisor, denominación literal, vigencia y evidencia de equivalencia | MU228 en CPLT, 88102 como institución compradora de ChileCompra y 13123 en el padrón son claves diferentes de Providencia. Una unidad compradora puede representar una parte del municipio. El código de una partida presupuestaria requiere ejercicio. |
| Fuente y prueba | ID estable en el catálogo, URL de entrada, endpoint utilizado, fecha de consulta, edición, selector y huella | La huella identifica el cuerpo o una proyección canónica según la receta. Fecha del acto, publicación, corte de datos y momento de consulta se conservan por separado. |
| Compra | Sistema, órgano y unidad compradora, licitación u OCID, adjudicación o línea, OC y número de contrato cuando existan | Permite que varias adjudicaciones, OC o modificaciones pertenezcan a un proceso. El recinto y la denominación del proveedor por sí solos dejan el vínculo pendiente. |
| Movimiento contable | Pagador, ejercicio, folio de egreso y línea con su moneda | Requiere prueba del desembolso y un puente documental al contrato u OC concretos. Los ceros iniciales en folios se conservan. Se concilian discrepancias entre fuentes antes de sumar. |
| Transferencia | Otorgante, receptor, folio o convenio, resolución, ejercicio y cuota | Una transferencia registrada, el desembolso del otorgante, el ingreso del receptor y el gasto posterior son hechos distintos. Los dos lados de una misma transferencia se concilian antes de consolidar. |
| Obra o compromiso | Emisor, ID de proyecto y parte si consta, fecha, etapa y documento | Una postulación BIP puede ser capacitación o equipamiento. Para vincular BIP y compra hace falta un documento que cite ambas claves. Para situar el proyecto se conserva separadamente su territorio. |
| Elección y mandato | Tipo de elección, vuelta, fecha, cargo, territorio o circunscripción y acto calificador. Para ejercicio, acto de instalación, reemplazo o cese | Un resultado preliminar y una proclamación tienen distinto valor probatorio. Las sustituciones, la subrogancia y la afiliación se documentan con su período. |
| Acto legislativo | Cámara, boletín, trámite, sesión, ID de votación, fecha y autoridad en el sistema respectivo | Moción o mensaje, patrocinio, votación nominal, aprobación por órgano, promulgación y ejecución se representan como acciones distintas. La asistencia tiene su propia fuente. |
| Acto de fiscalización | Organismo, rol o ID, órgano auditado, período, fecha y fase procesal | Observación, descargos, respuesta del emisor, seguimiento y resolución firme se sustentan individualmente. La persona titular del órgano solo se identifica si el acto se refiere a ella y ha pasado la revisión. |

## Importes

| Etapa | Qué permite afirmar |
| --- | --- |
| Presupuesto inicial / vigente | Autorización al inicio del ejercicio o autorización actualizada al corte. Son mediciones sucesivas. |
| Compromiso | Reserva u obligación presupuestaria en la acepción del sistema emisor. Requiere documento y clasificación del órgano. |
| Adjudicación | Monto, moneda y proveedor del acto o de su línea. Una readjudicación conserva el antecedente y la fecha de sustitución. |
| Contrato y modificación | Precio y condiciones del instrumento. Se distinguen precio fijo, tope eventual, unidades y adendas vigentes. |
| Devengo | Obligación reconocida por el órgano en el ejercicio. La factura o recepción pueden servir para documentar esta etapa. |
| Pago ejecutado | Salida de fondos respaldada por comprobante o contabilidad de tesorería y vinculada de forma expresa al contrato. Un pago parcial solo permite mostrar el importe acreditado. |
| Rendición | Cuenta del uso de fondos presentada o aprobada por quien corresponda. Se conserva el identificador de la revisión y su estado. |

Toda cifra conserva `importe_original`, unidad (por ejemplo CLP o miles de CLP), moneda, condición de IVA, fecha, alcance y documento. Las normalizaciones se anotan con su factor o tipo de cambio y su fecha. Un monto en M$ chilenos tiene un factor de 1.000 respecto de CLP. Se usa aritmética decimal para las líneas con fracciones. Un saldo contable de cero describe ese saldo. `total_pagado: null` con «Pago no verificado» representa falta de un pago atribuible. Los candidatos con coincidencia de proveedor o glosa se conservan en una colección de contraste excluida de los importes del contrato. [Piloto](../dominios/compras/casos-providencia.json) · [Reglas ejecutables de cruces](cruces.py)

## Cobertura y correcciones

El catálogo registra el estado de **la fuente**. La matriz registra el estado de **la observación de una familia en una entidad**. Un índice comprobado y un recurso con muestra en otro territorio no convierten todas sus referencias en datos comprobados. «No Recepcionado» es el texto del proveedor para una celda SINIM. «Sin muestra en este corte» describe el alcance de la investigación. Cada fila contiene el respaldo y el siguiente paso cuando falta evidencia. [Esquema del catálogo](fuentes.md) · [Matriz municipal](../cobertura/resumen.md)

Las afirmaciones de fichas de autoridad conservan emisor, documento, fecha efectiva, fecha de consulta, valor y estado de comprobación. Las identidades dudosas quedan para revisión humana. Una rectificación registra versión previa, acto que la sustituye, fecha y alcance de la corrección. Para obras se distingue anuncio, financiamiento, contrato, inicio y término según el documento disponible. [Identidad](../metodologia/identidad.md) · [Etapas](../metodologia/etapas.md) · [Correcciones](../metodologia/correcciones.md)


## Respaldos para obras, instrumentos y pagos

El [registro de respaldos](respaldos.csv) vincula el CUT, rol documental, ID de fuente, página o fila, archivo y sus huellas. El registro diferencia una lectura de un índice de un acto material. Para un nuevo pago positivo se registra el expediente y se identifica qué fuente demuestra el egreso ejecutado y cuál respalda el nexo contractual. Los selectores deben coincidir con los del expediente. El verificador exige que el monto cuadre con los movimientos respaldados. En este corte existen cinco respaldos de obras o instrumentos y ningún desembolso contractual acreditado. Un enlace general municipal conserva su familia de descubrimiento y no otorga cobertura de convenio.
