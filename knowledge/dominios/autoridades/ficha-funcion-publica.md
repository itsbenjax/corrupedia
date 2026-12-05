# Ficha de función pública

Estado: diseño propuesto, 5 de diciembre de 2026. Sin revisión jurídica ni editorial. Sin commit ni integración a la demo. Se apoya en [identidad](../../metodologia/identidad.md), [proveniencia](../../metodologia/proveniencia.md), [privacidad](../../metodologia/privacidad.md), [correcciones](../../metodologia/correcciones.md) y [etapas](../../metodologia/etapas.md).

## Dos productos distintos

| | Ficha interna de mandato | Perfil publicado |
| --- | --- | --- |
| Para qué | Fiscalizar: acotar por fechas y por órgano los actos, contratos, pagos y controles, y saber qué obligaciones del cargo constan registradas | Presentar a una persona con nombre |
| Sujeto | Un mandato: organismo, cargo, calidad e intervalo | Una persona natural |
| Nombre | No se copia. Se lee en el acto enlazado | Sí |
| Trayectoria y estudios | Solo como disponibilidad en la fuente, o en el ejemplo sintético | Sí, si se autoriza |
| Estado | **Este documento la define.** Probada con un mandato | **No autorizada.** Requiere revisión humana jurídica y editorial, caso a caso |

Lo que sigue describe la ficha interna. La sección «Si se publica un perfil» lista lo que cambiaría y quién debe decidirlo.

## Qué responde la ficha interna

1. ¿Qué acto acredita que alguien ocupa el cargo, y en qué calidad?
2. ¿Desde cuándo y hasta cuándo?
3. ¿Qué obligaciones de transparencia del cargo constan registradas (declaraciones, registro de audiencias)?
4. ¿Qué actos son del cargo y cuáles son del órgano?

Ejemplos:

- [`ejemplos/ficha-real-mandato.json`](ejemplos/ficha-real-mandato.json): mandato real del cargo de alcalde de Providencia iniciado el 6 de diciembre de 2024, con traza por campo. No contiene el nombre ni ningún dato de la persona.
- [`ejemplos/ficha-sintetica.json`](ejemplos/ficha-sintetica.json): ficha completa con datos inventados y rotulados. Muestra los campos que el ejemplo real deja vacíos, incluidos los de un perfil.

## Campos

Todo campo lleva `valor` y `traza`. Un campo sin traza no se usa.

### Identificación del mandato

| Campo | Contenido | Fuente admisible | Regla |
| --- | --- | --- | --- |
| `ficha_id` | `mandato:<organismo>:<cargo>:<inicio>:<calidad>` | Interno | Sin nombre ni RUN |
| `organismo.nombre` | Denominación oficial | Acto de investidura | — |
| `organismo.codigo` | Código en la fuente | InfoLobby, InfoProbidad | Clave para unir fuentes |
| `organismo.cut` | Código comunal de cinco caracteres | Padrón territorial | Solo organismos comunales |
| `cargo` | Nombre del cargo | Acto de investidura | El catálogo de la fuente no decide |
| `calidad` | `titular`, `subrogante`, `suplente`, `interino` o `sin acreditar` | Acto de investidura o de subrogancia | Sin acto, `sin acreditar` |
| `titular.nombre` | Vacío en la ficha interna | — | Se indica en qué acto se lee |
| `titular.identificador_persona` | Vacío | — | `pendiente_clave` |

### Fechas

| Campo | Contenido | Fuente admisible | Regla |
| --- | --- | --- | --- |
| `inicio` | Inicio del mandato | Acta de proclamación, decreto de nombramiento o de asunción | Fecha que fija el acto |
| `termino` | Fin efectivo | Acto de cese, renuncia aceptada o proclamación de quien sucede | Vacío mientras no haya acto |
| `termino_previsto` | Fin según la norma | Norma citada | Siempre marcado `derivado`. No se usa sin cotejo humano del texto oficial |
| `investidura[]` | Actos que crean el mandato | Tribunal electoral, decreto, resolución | Con fecha del acto y, aparte, la fecha que le asigna la fuente |

### Obligaciones del cargo

| Campo | Contenido | Fuente admisible | Regla |
| --- | --- | --- | --- |
| `declaraciones[]` | Tipo, fecha de presentación y registro | InfoProbidad | Solo el hecho de declarar. Nunca el contenido ni el identificador interno |
| `agenda_lobby` | Registro del sujeto pasivo, número de audiencias y rango de fechas a la fecha de consulta | InfoLobby | Sin lobistas, gestores, representados ni asistentes |

Que no aparezca una declaración o una audiencia no prueba un incumplimiento. Puede faltar el registro en la fuente, el vínculo o la consulta. Se escribe «No se encontró en la fuente al AAAA-MM-DD». No se escribe «No declaró». Un conteo de audiencias no es una medida de conducta.

### Actos

| Campo | Contenido | Regla |
| --- | --- | --- |
| `actos_del_cargo[]` | Actos dictados en ejercicio del cargo, con tipo, número, fecha y enlace | Solo si el documento muestra que los dictó quien ejerce como titular |
| `subrogancias[]` | Intervalos en que otra persona ejerció el cargo, con el acto que lo dispone | Los actos de esos intervalos no son del titular |
| `organo_relacionado[]` | Enlaces a los actos del órgano colegiado o de la institución | Se enlazan. No se atribuyen |

### Trayectoria y estudios

En la ficha interna estos campos no guardan datos de una persona.

| Campo | Ficha interna | Qué se documenta |
| --- | --- | --- |
| `trayectoria` | `pendiente_clave` | Que BCN publica períodos de cargo de parlamentarios (8.834 `PositionPeriod`, evidencia `bcn-01-clases-biografias.csv`) y que las fuentes del CPLT permiten listar registros por organismo y cargo |
| `estudios` | Sin dato individual | Que InfoProbidad tiene el predicado `poseeProfesion` y un vocabulario de profesiones (evidencia `ip-06-predicados-declaracion.csv`, `ip-01-clases.csv`). Es un dato declarado, no un título |

No se registra la trayectoria privada, la militancia, las candidaturas no electas ni las actividades que figuran en la declaración de intereses.

### Fuentes

`fuentes[]` lista los ID del catálogo usados. `consultado` es la fecha de consulta más reciente. `correcciones[]` lleva el historial según [correcciones](../../metodologia/correcciones.md).

## Roles: a quién se atribuye cada acto

**No se atribuyen al alcalde los actos del órgano.** Vale igual para cualquier autoridad que preside o integra un cuerpo colegiado.

| Acto | De quién es | Dónde va |
| --- | --- | --- |
| Decreto alcaldicio firmado por el titular | Del cargo de alcalde | `actos_del_cargo` |
| Decreto firmado por quien subroga | De quien subroga, en ese intervalo | No es acto del titular |
| Acuerdo del concejo municipal | Del concejo, como órgano | `organo_relacionado`, con enlace |
| Voto de un concejal | De ese concejal | No aparece |
| Voto del alcalde en el concejo | Del alcalde, solo si el acta registra su voto de forma individual | `actos_del_cargo`, con el acta |
| Contrato, adjudicación, pago | De la municipalidad, como persona jurídica | `organo_relacionado`. Nunca «el alcalde contrató» |
| Acto de una corporación o fundación municipal | De esa entidad, que tiene otro código | No aparece |
| Informe de un órgano de control | Se dirige al organismo | En la ficha del organismo. En la del mandato, solo «publicado durante este mandato» |
| Audiencia de lobby | Del sujeto pasivo que la registra | `agenda_lobby`, solo si el registro corresponde a este mandato |

Redacción:

- Se escribe «La Municipalidad adjudicó», «El Concejo acordó», «Se dictó el decreto alcaldicio N.º …».
- No se escribe «durante su gestión se…» como forma de atribuir.
- Un acto que ocurre dentro del intervalo del mandato no es por eso del titular.

Las atribuciones exactas de alcalde y concejo están en la ley orgánica de municipalidades. No se pudieron cotejar con el texto oficial en esta sesión. La tabla usa solo lo que los documentos consultados muestran: quién firma y qué órgano emite.

## Qué se comprobó con la municipalidad piloto

| Hallazgo | Evidencia |
| --- | --- |
| El mandato se acredita con dos documentos oficiales: acta complementaria de proclamación del Segundo Tribunal Electoral de la Región Metropolitana (29-11-2024) y decreto de asunción (06-12-2024) | `ta-24072.csv`, `ta-24067.csv`, `ta-documentos.csv` |
| Las cuatro fuentes coinciden en el inicio: 6 de diciembre de 2024 | Acta, decreto, `il-05-registro-vigente.csv`, `ip-04-declaraciones-cargo.csv` |
| El acta no fija el término del período | Lectura visual del acta |
| InfoLobby codifica el registro del alcalde en ejercicio como «Jefe de servicio» | `il-05-registro-vigente.csv` |
| De los 18 registros con cargo «Alcalde» en InfoLobby, 15 son subrogancias | `il-04-registros-alcalde-agregado.csv` |
| Hay cinco declaraciones del cargo en InfoProbidad, de enero de 2025 a septiembre de 2026 | `ip-04-declaraciones-cargo.csv` |
| El registro de InfoLobby tiene 114 audiencias entre el 3 de enero de 2025 y el 27 de octubre de 2026 | `il-06-audiencias-conteo.csv` |
| La municipalidad lista 14 documentos de subrogancia y cometidos | `ta-24088-total.csv` |
| Los actos del concejo se publican aparte: 37 documentos de votaciones y 36 de acuerdos del período | `ta-22957-total.csv`, `ta-24070-total.csv` |

## Cómo se arma una ficha interna

1. Ubicar el organismo por su código. Anotar el código en cada fuente.
2. Obtener el acto de investidura en la fuente del organismo o del tribunal. Leerlo. Tomar cargo, calidad e inicio.
3. Calcular la huella de bytes del documento. Guardar el enlace y los campos. No guardar el documento ni el nombre.
4. Consultar InfoLobby e InfoProbidad por código de organismo y cargo. Aplicar la regla de mandato unipersonal. Lo que no la cumple no entra.
5. Proyectar solo las columnas permitidas.
6. Clasificar cada acto según la tabla de roles.
7. Escribir la traza de cada campo.
8. Pasar la revisión: una segunda persona abre cada enlace y compara cada valor.

## Si se publica un perfil

No está autorizado. Antes haría falta, como mínimo:

1. Una decisión jurídica sobre la base de licitud, los campos admitidos y el tiempo de conservación tras el cese.
2. Una decisión editorial sobre para qué sirve mostrar el nombre.
3. El nombre transcrito del acto de investidura por lectura visual de una persona, nunca de la capa de texto de un PDF.
4. Una clave de persona segura, si se quiere mostrar trayectoria.
5. Títulos solo con una fuente oficial que los afirme. La profesión declarada no es un título.
6. El canal de [correcciones](../../metodologia/correcciones.md) funcionando antes de la primera publicación.
7. Revisión humana de cada perfil. Un agente de IA puede preparar el material. No decide publicarlo.

## Límites conocidos

- Probado con un solo mandato de un cargo unipersonal. Los cargos colegiados y la trayectoria necesitan una clave de persona que hoy no existe.
- Las fechas de término y las subrogancias no tienen ejemplo real.
- La fuente del mandato usada es la publicación municipal del acta. No se validó en el sitio del tribunal: el certificado de `www.segundotribunalelectoral.cl` no correspondía al dominio y no se aceptó.
- El número del decreto de asunción está manuscrito. Se leyó en la imagen y falta que lo confirme una persona.
- Los documentos del mandato se sirven por HTTP sin cifrado desde `firma.providencia.cl`. La huella detecta un cambio entre consultas. No prueba autenticidad.
