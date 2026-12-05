# Carril de autoridades y función pública

Consulta del 5 de diciembre de 2026. Responsable: E / Fable 5.2 High. Sin commit, sin publicación y sin revisión jurídica. El repositorio es público: lo que se empuje queda publicado.

Este carril define cómo registrar **quién ocupa un cargo público, desde cuándo y con qué acto**, para poder acotar por fechas y por órgano los contratos, pagos y controles que documentan los demás carriles. Entrega una ficha interna de mandato. No entrega perfiles de personas.

## Contenido

| Documento | Para qué |
| --- | --- |
| [Ficha de función pública](ficha-funcion-publica.md) | Campos, reglas de atribución y diferencia entre ficha interna y perfil publicado |
| [Ejemplo real](ejemplos/ficha-real-mandato.json) | Mandato del cargo de alcalde de Providencia desde el 06-12-2024, con traza por campo y sin datos de la persona |
| [Ejemplo sintético](ejemplos/ficha-sintetica.json) | Ficha completa con datos inventados y rotulados |
| [Catálogo de fuentes](fuentes.json) | 17 fuentes: 3 con muestra reproducida, 2 verificadas, 5 descubiertas, 6 restringidas y 1 sin fuente localizada |
| [Evidencia](evidencia.md) | Proyecciones, huellas, pruebas, límites y accesos detenidos |
| [Pendientes para revisión jurídica](pendientes-revision-juridica.md) | Decisiones que bloquean, reglas por confirmar y comprobaciones humanas |

Metodología común, en `knowledge/metodologia/`: [identidad](../../metodologia/identidad.md), [proveniencia](../../metodologia/proveniencia.md), [privacidad](../../metodologia/privacidad.md), [correcciones](../../metodologia/correcciones.md) y [etapas de obras y fiscalización](../../metodologia/etapas.md).

## Lo que quedó comprobado

- Un mandato municipal se puede acreditar con dos documentos oficiales publicados por la propia municipalidad: el acta de proclamación del tribunal electoral y el decreto de asunción.
- InfoLobby e InfoProbidad se pueden consultar por SPARQL, por selector y con proyección mínima, sin descargar sus catálogos.
- Ambas fuentes usan el mismo código de organismo para la municipalidad piloto.
- El cargo codificado en las fuentes no sirve para saber quién es titular.
- Las fuentes y los dos documentos coinciden en la fecha de inicio del mandato.
- La evidencia se reproduce: una corrida independiente dio las mismas 21 huellas, y el script falla cuando una huella cambia.

## Lo que no está resuelto

- Ninguna cita legal está cotejada con el texto oficial.
- No hay clave de persona utilizable. Sin ella no hay trayectoria ni fichas de cargos colegiados.
- La lectura de los documentos la hizo un agente. Falta la confirmación de una persona.
- Todo se probó con un solo mandato.
- El vocabulario de etapas de obras y fiscalización es una propuesta sin probar contra fuentes.

## Reglas que no se negocian

1. No se une por nombre.
2. No se atribuyen al alcalde los actos del concejo ni de la municipalidad.
3. No se guardan datos privados, antecedentes penales, denuncias ni puntajes.
4. No se solicita ni se guarda un identificador que pueda derivarse del RUN.
5. Ante 401, 403, CAPTCHA o prohibición, se detiene.
6. La publicación de un perfil requiere revisión humana.

## Siguiente paso sugerido

Que una persona resuelva A1 a A3 de los [pendientes](pendientes-revision-juridica.md) y haga las comprobaciones C1 a C4. Después, probar la ficha interna con un segundo municipio de otra región para ver si el código de organismo y las tablas de investidura se repiten.
