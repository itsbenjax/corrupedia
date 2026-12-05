# Etapas de una obra y de una fiscalización

Estado: vocabulario propuesto por el carril de autoridades, 5 de diciembre de 2026. **No está probado contra fuentes.** Las fuentes de inversión, compras, gasto y fiscalización pertenecen a otros carriles (`dominios/obras`, `dominios/compras`, `dominios/gasto`, `dominios/fiscalizacion`). Si alguno de ellos define sus etapas con fuentes probadas, prevalece esa definición. Este documento fija cómo se nombran las etapas y qué prueba cada una, para que una ficha de función pública no diga más de lo que un documento acredita. Las citas de normas no se cotejaron con el texto oficial: LeyChile respondió 401 en esta sesión.

## Reglas comunes

1. **Una etapa se afirma solo con el documento que la crea.** Sin documento, la etapa es `sin acreditar`. No se deduce de la etapa siguiente ni del paso del tiempo.
2. **Cada etapa tiene un órgano responsable.** La etapa se atribuye a ese órgano, no a la persona que lo dirige. La ficha de un alcalde puede enlazar una obra de su municipalidad durante su mandato. No dice que la obra sea suya.
3. **Las fechas son las del documento.** Se guardan por separado la fecha del acto, la de publicación y la de consulta, como en [proveniencia](proveniencia.md).
4. **Una etapa no es un juicio.** «En fiscalización» no significa irregularidad. «Atrasada» no se escribe, salvo que un documento oficial lo declare.
5. **No se salta ni se rellena.** Si faltan etapas intermedias, se muestran como faltantes.
6. **Un cambio de autoridad no reinicia la obra.** La obra tiene su propia línea de tiempo. Los mandatos se superponen a ella por fecha.

## Etapas de una obra

Una obra puede financiarse por vías distintas y no todas pasan por todas las etapas. La columna «documento» indica qué se exige para afirmarla.

| N.º | Etapa | Documento que la acredita | Órgano responsable típico | Qué no prueba |
| --- | --- | --- | --- | --- |
| 1 | Idea o iniciativa registrada | Ficha de la iniciativa en el sistema de inversiones, o inclusión en un plan aprobado | Unidad formuladora | Que tenga financiamiento |
| 2 | Evaluación | Resultado del análisis técnico y económico de la iniciativa, con su fecha | Órgano evaluador | Que se vaya a ejecutar |
| 3 | Financiamiento aprobado | Acuerdo, resolución o decreto que asigna recursos, con monto y fuente | Órgano que asigna (concejo, consejo regional, ministerio) | Que exista contrato |
| 4 | Licitación publicada | Llamado con su identificador en el sistema de compras | Organismo comprador | Que se adjudique |
| 5 | Adjudicación | Acto de adjudicación con proveedor, monto, moneda e impuestos | Organismo comprador. En municipios puede requerir acuerdo del concejo | Que se firme contrato ni que se pague |
| 6 | Contrato | Contrato o acto que lo aprueba, con plazo y monto | Organismo comprador | Que la obra haya empezado |
| 7 | Inicio de ejecución | Acta de entrega de terreno o documento equivalente | Unidad técnica o inspección | Avance físico |
| 8 | Modificación | Acto que cambia plazo, monto u objeto, citando el contrato | Organismo comprador | Irregularidad |
| 9 | Pago | Documento oficial que identifica el pago como efectuado, con referencia, fecha e importe | Organismo pagador | Avance físico. Una factura o una orden de compra no acreditan pago |
| 10 | Recepción provisoria | Acta o acto de recepción provisoria | Comisión u órgano receptor | Que no existan observaciones |
| 11 | Recepción definitiva | Acta o acto de recepción definitiva | Comisión u órgano receptor | Que el contrato esté liquidado |
| 12 | Liquidación | Acto de liquidación del contrato | Organismo comprador | — |
| — | Término anticipado, paralización o abandono | Acto que lo declara | Organismo comprador | La causa, salvo que el acto la exprese |

Las etapas 4, 5 y 9 siguen las reglas de [docs/metodologia.md](../../docs/metodologia.md) sobre adjudicaciones y pagos. Los nombres exactos de las etapas 1 y 2 deben alinearse con el sistema nacional de inversiones cuando el carril correspondiente lo documente.

### Indicio comprobado en la municipalidad piloto

Transparencia Activa de Providencia publica los acuerdos del concejo del período 2024-2028 agrupados por materia. Una de las materias es «Adjudicaciones de Licitación Pública» (tabla 24070, 36 documentos al 5 de diciembre de 2026; evidencia `ta-24070-total.csv`). Confirma que la etapa 5 puede tener un acto del concejo además del acto del organismo comprador. No se abrió ningún documento de esa tabla.

## Etapas de una fiscalización

Solo cuentan las actuaciones formales de un órgano de control que están publicadas. Una denuncia, una nota de prensa o una solicitud de fiscalización no son etapas y no se registran.

| N.º | Etapa | Documento que la acredita | Órgano | Qué no prueba |
| --- | --- | --- | --- | --- |
| 1 | Fiscalización iniciada | Publicación oficial que la identifica | Órgano de control | Que haya hallazgos |
| 2 | Observaciones preliminares | Solo si el órgano las publica | Órgano de control | Que las observaciones se mantengan. Normalmente no se publica y entonces no se registra |
| 3 | Informe final | Informe con número, fecha y entidad fiscalizada | Órgano de control | Responsabilidad de personas |
| 4 | Seguimiento | Informe de seguimiento que cita el informe final | Órgano de control | Que todo esté subsanado, salvo que lo diga |
| 5 | Procedimiento derivado | Acto oficial publicado que lo ordena | El que corresponda | Resultado alguno. **No se registra respecto de personas** |
| 6 | Cierre | Documento que declara terminadas las acciones | Órgano de control | — |

Reglas propias:

- La entidad fiscalizada es el **organismo**. El informe se enlaza a la ficha del organismo. A la ficha de un mandato solo se asocia por coincidencia de fechas, con el texto «publicado durante este mandato», sin atribución.
- Las observaciones se citan por título o número, con enlace. No se resumen con adjetivos.
- Los procedimientos disciplinarios, juicios de cuentas y causas penales contra personas quedan fuera, igual que los antecedentes penales y las denuncias.
- Las auditorías internas del propio organismo se registran aparte y se identifican como internas.

### Límite de acceso comprobado

El `robots.txt` de `www.contraloria.cl` dice `User-agent: *` y `Disallow: /`. La consulta automatizada queda detenida y la fuente figura como `restringida`. Una vía oficial independiente que puede cubrir parte de la brecha es la propia municipalidad: el índice de Transparencia Activa de Providencia lista una sección «Auditorías» con «Procedimiento de Auditoría Interna», «Resumen de Auditorías» y «Resumen de Otras Auditorías». Solo se vio el índice. No se abrieron las tablas, así que no se sabe si incluyen informes del órgano de control externo o solo auditorías internas.

## Cómo se guarda una etapa

```json
{
  "etapa": "adjudicacion",
  "estado": "acreditada",
  "organo_responsable": "Municipalidad de Providencia",
  "documento": "acto de adjudicación",
  "fecha_acto": "AAAA-MM-DD",
  "traza": { "fuente": "…", "selector": "…", "fecha_consulta": "AAAA-MM-DD", "huella": "…" },
  "mandatos_coincidentes": ["mandato:mu228:alcalde:2024-12-06:titular"]
}
```

`estado` admite `acreditada`, `sin acreditar` y `en revisión`. `mandatos_coincidentes` se calcula por fechas y no implica autoría.
