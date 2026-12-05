# Correcciones: cómo se cambia un dato ya registrado

Estado: propuesta del carril de autoridades, 5 de diciembre de 2026. Sin revisión jurídica ni editorial. Los plazos son una propuesta de trabajo, no una obligación legal comprobada. Amplía la regla de [docs/metodologia.md](../../docs/metodologia.md): toda corrección documenta el campo afectado y la referencia oficial que la sustenta.

## Principios

1. **Nada se corrige en silencio.** Cada cambio deja el valor anterior, el nuevo, el motivo, la fuente y la fecha.
2. **Corrupedia corrige sus fichas, no las fuentes.** Si el error está en el registro oficial, se informa a quien lo emite. InfoLobby lo dice así: las solicitudes de corrección se presentan ante el organismo que informó el dato, y el Consejo para la Transparencia no está autorizado a modificar los registros que recibe.
3. **Ante la duda se retira el campo, no se adivina.** Un campo en revisión se muestra como tal o no se muestra.
4. **La persona afectada tiene una vía simple** y recibe respuesta.

## Tipos de corrección

| Tipo | Origen | Qué se hace | Ejemplo |
| --- | --- | --- | --- |
| A. Error propio | Transcripción, extracción o vínculo mal hecho por Corrupedia | Se corrige de inmediato y se anota | Tomar un apellido de la capa de texto de un PDF escaneado, que lo altera |
| B. Atribución indebida | Se atribuyó a una persona un acto del órgano, de otra persona o de un subrogante | Se retira la atribución de inmediato y se revisan las fichas hechas con la misma regla | Listar un acuerdo del concejo como acto del alcalde |
| C. Dato desactualizado | La fuente publicó una versión nueva | Se agrega la versión nueva y la anterior queda en el historial con su fecha | Declaración rectificada, cese del cargo |
| D. Error de la fuente | El registro oficial está mal | Se conserva lo que dice la fuente, se anota la discrepancia y se informa al organismo emisor. No se sustituye por un valor propio | Alcalde codificado como «Jefe de servicio» en InfoLobby |
| E. Fuentes discrepantes | Dos fuentes oficiales dicen cosas distintas | Se muestran ambas y el campo pasa a revisión. Ver [proveniencia](proveniencia.md) | Identificadores de declaración que no coinciden |
| F. Solicitud de la persona afectada | Rectificación, supresión u oposición | Se sigue el procedimiento de abajo | Pedido de retirar un dato de una ficha |
| G. Retiro por privacidad | Se guardó algo que la [lista de exclusión](privacidad.md) prohíbe | Se elimina de la versión vigente y se avisa al responsable del repositorio, porque el historial de git lo conserva | Un RUN, un identificador de persona o una profesión individual en una proyección |

## Procedimiento

1. **Recepción.** Por issue con la etiqueta `corrección`, o por el canal privado que el equipo defina para personas afectadas. Una solicitud que contenga datos personales no se abre como issue público.
2. **Registro.** Se anota fecha de recepción, ficha y campo, tipo (A a G) y quién la recibe. No se copian al registro los datos personales que acompañen la solicitud.
3. **Medida inmediata.** Para los tipos B, F y G el campo se oculta mientras se revisa. Para el resto se marca `en revisión`.
4. **Cotejo.** Otra persona, distinta de quien hizo el registro original, abre la fuente oficial por el selector de la traza y compara. Si la huella de un selector fijo cambió, se anota.
5. **Decisión.** Corregir, mantener o retirar, con el motivo en una frase. Las decisiones sobre los tipos F y G, y cualquier caso dudoso, las toma una persona con criterio jurídico. Un agente de IA puede preparar el cotejo. No decide.
6. **Cambio.** Por pull request, que indica el campo afectado, el valor anterior, el nuevo y la referencia oficial. Se actualiza la traza con la nueva fecha de consulta y la nueva huella.
7. **Constancia.** La ficha muestra la fecha de la última corrección y el campo afectado. No se repite el valor erróneo cuando hacerlo perjudica a la persona (tipos B, F y G).
8. **Respuesta.** Quien pidió la corrección recibe el resultado y el motivo.
9. **Revisión de alcance.** Si el error viene de una regla o de un extractor, se revisan todas las fichas hechas con esa regla antes de cerrar.

## Plazos de trabajo propuestos

| Paso | Plazo propuesto |
| --- | --- |
| Acuse de recibo | 2 días hábiles |
| Medida inmediata en tipos B, F y G | El mismo día en que se lee la solicitud |
| Decisión en tipos A, B y C | 5 días hábiles |
| Decisión en tipos D, E, F y G | 15 días hábiles, o el plazo legal si es menor |

La revisión jurídica debe confirmar si la legislación de protección de datos fija plazos distintos para las solicitudes de las personas titulares. Si los fija, prevalecen.

## Registro de una corrección

```json
{
  "id": "corr-2026-0001",
  "ficha": "mandato:mu228:alcalde:2024-12-06:titular",
  "campo": "investidura[0].numero",
  "tipo": "A",
  "recibida": "2026-12-05",
  "valor_anterior": "se omite si perjudica a la persona",
  "valor_nuevo": "…",
  "fuente": "AUT-MUNI-13123-TA-ALCALDE",
  "selector": "tabla 24072, fila única",
  "cotejado_por": "humano@<usuario>",
  "decision": "corregir",
  "motivo": "La capa de texto del PDF no coincide con la imagen del documento.",
  "cerrada": "2026-12-05",
  "alcance_revisado": "fichas con valores extraídos de la capa de texto de un PDF escaneado"
}
```

## Lo que no es una corrección

- Un desacuerdo con el contenido de un acto oficial. La ficha refleja el acto. Si existe otro acto oficial que lo modifica o anula, se agrega.
- Una solicitud de añadir valoraciones, denuncias o antecedentes. Están fuera del alcance.
- Un cambio de redacción que no altera datos.

## Pendiente

- Definir el canal privado de recepción y quién responde.
- Confirmar con revisión jurídica los plazos y la forma de atender las solicitudes de las personas titulares de datos.
- Decidir cómo se limpia el historial si se llega a escribir un dato excluido. La regla vigente del proyecto es que el historial no se borra, así que la prevención es la única defensa.
