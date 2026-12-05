# Privacidad: qué se guarda de una persona y qué no

Estado: propuesta del carril de autoridades, 5 de diciembre de 2026. **Requiere revisión jurídica humana.** Amplía la sección «Privacidad y alcance» de [docs/metodologia.md](../../docs/metodologia.md). Donde este documento y aquel difieran, vale el más restrictivo.

## Principio

Corrupedia describe **funciones públicas**, no personas. De un cargo se guarda lo que acredita el mandato y lo que el órgano hizo, según documentos oficiales. Que un dato esté publicado por el Estado no basta para copiarlo: se copia solo si el trabajo lo necesita.

**El repositorio es público.** Todo lo que se escribe en un archivo y se empuja queda publicado y en el historial. No hay un borrador privado dentro del repositorio.

## Dos cosas distintas

| | Ficha interna de mandato | Publicación de un perfil |
| --- | --- | --- |
| Para qué sirve | Acotar por fechas y por órgano los actos, contratos y controles. Es una herramienta de fiscalización del gasto y de los actos | Mostrar a una persona con nombre a quien visita el sitio |
| Qué identifica | Organismo, cargo, calidad e intervalo | Una persona natural |
| Qué contiene | Enlaces a actos oficiales, fechas, registros de fuente y conteos | Nombre y, eventualmente, trayectoria y estudios |
| Nombre de la persona | No se copia. Se lee en el acto enlazado | Sí |
| Estado | Diseñada y probada con un mandato | **No autorizada.** Requiere revisión humana jurídica y editorial, caso a caso |

Este carril entrega solo la primera. Nada de lo que contiene autoriza a publicar perfiles.

## Quién puede aparecer

| Persona | Ficha interna | Publicación |
| --- | --- | --- |
| Titular de un cargo objeto de la ficha | Solo como mandato, sin nombre | Requiere revisión humana |
| Subrogante o suplente | Intervalo y acto, sin nombre | No, salvo decisión expresa |
| Funcionario que firma como ministro de fe, integra un tribunal o una comisión | No se extrae | No |
| Lobista, gestor de intereses, representado o asistente a una audiencia | No se consulta | No |
| Cónyuge, conviviente, hijos y otros parientes | Nunca | Nunca |
| Persona natural que es proveedor, beneficiario o denunciante | Nunca en este carril | Nunca en este carril |

## Lista de exclusión

Estos datos no se consultan cuando la consulta permite elegir columnas, y nunca se guardan:

- RUN o RUT de personas naturales, completos o parciales.
- Cualquier identificador o URI que incorpore un RUN o que pueda derivarse de él. Incluye el identificador de persona de InfoLobby e InfoProbidad mientras no se aclare su origen. **No se solicita, no se compara y no se guarda.** Ver [identidad](identidad.md).
- Nombres de personas, cuando basta el enlace al acto o al registro.
- Identificadores internos de registro que no hacen falta para volver al documento.
- Profesión, estudios, actividades y cualquier otro dato de perfil de una persona determinada.
- Domicilio, teléfono, correo, estado civil, fecha de nacimiento, nacionalidad.
- Patrimonio: bienes muebles e inmuebles, acciones y derechos, valores, deudas, gravámenes, concesiones, derechos de agua, contratos de mandato, remuneración y grado.
- Familia: cónyuge, hijos, parientes y sus bienes.
- Salud, creencias, afiliación sindical y vida privada.
- Antecedentes penales, causas judiciales, denuncias, sumarios en curso y sanciones a personas.
- Puntajes, índices de riesgo, rankings de personas e inferencias sobre personalidad, patrimonio o vínculos.
- Texto libre de las fuentes que puede nombrar a terceros (descripción y observaciones de audiencias, filas de tablas de subrogancia).

### Exclusión concreta en InfoProbidad

Las declaraciones usan 39 predicados, contando el tipo RDF (evidencia `ip-06-predicados-declaracion.csv`). Se proyectan solo estos, que describen el hecho de declarar:

`tipoDeclaracion`, `fechaDeclaracion`, `fechaAsuncion`, `fechaCeseCargo`, `poseeCargo`, `perteneceA`, `organismoFuente`, `ultimaDecDeclarante`.

Todo lo demás queda excluido, también lo que se agregue después. En particular: `declaracionDe` (identificador de persona), `identificadorFuente`, `poseeProfesion`, `estadoCivil`, `direccion`, `regimenPatrimonial`, `remuneracionMoneda`, `grado`, `montoPasivoGlobal`, `jsonCargado`, todos los `tiene…` (bienes, actividades, pasivos, acciones, valores, aguas, contratos, concesiones, otras fuentes), `deComuna`, `dePais`, `deCiudadExtranjera`, y de la persona: nombre, apellidos, `esConyugeDe`, `URIDeclarante`.

La ficha registra que una declaración existe, de qué tipo es y cuándo se presentó, y enlaza su registro. No reproduce su contenido.

### Exclusión concreta en InfoLobby

Se proyectan el registro del sujeto pasivo (código, cargo codificado, descripción del cargo, intervalo, institución) y, de cada audiencia, su código, fechas, forma, número de materias e institución. No se proyectan el nombre ni la nacionalidad del sujeto pasivo, `correspondeA` (identificador de persona), `identificadorOtorgaRegistrador` de la audiencia, `datosActivos`, `datosRepresentados`, `datosAsistentes`, `descripcion` ni `observaciones`. Los catálogos CSV de sujetos activos, representaciones, empleadores y otros asistentes no se descargan.

### Roles, trayectoria y estudios

Se documenta **qué ofrece cada fuente**, no el dato de cada persona:

- Mediante preguntas de esquema: qué clases y predicados existen y cuántos registros tienen (por ejemplo, que InfoProbidad tiene un vocabulario de profesiones y que BCN tiene períodos de cargo de parlamentarios).
- Mediante el [ejemplo sintético](../dominios/autoridades/ejemplos/ficha-sintetica.json), con datos inventados y rotulados.

## Minimización en la práctica

1. **Consulta por selector, no por barrido.** Se pide un registro o un organismo. No se descargan los catálogos completos (según sus cabeceras, el de audiencias pesa 514 MB y el de declaraciones 48 MB).
2. **Proyección explícita.** La consulta nombra sus columnas y declara su cabecera esperada. No se usa `SELECT *` ni se guarda la respuesta completa.
3. **Agregado antes que detalle.** Si basta un conteo, se guarda el conteo.
4. **La evidencia sigue la misma lista de exclusión que la ficha.** El script rechaza una respuesta que traiga un identificador de persona o un patrón de RUN.
5. **Sin copias de documentos.** Se guarda la huella y el enlace. El PDF se borra al terminar.
6. **El historial de git no se borra.** Un dato que no debe publicarse no se escribe.

## Atribuir también afecta

Atribuir a una persona un acto que no es suyo la perjudica. Las reglas están en la [ficha de función pública](../dominios/autoridades/ficha-funcion-publica.md): un acuerdo del concejo es del concejo, un contrato es de la municipalidad y un acto firmado por un subrogante no es del titular.

## Lo que este documento no resuelve

Queda para la revisión jurídica humana, detallado en [pendientes](../dominios/autoridades/pendientes-revision-juridica.md):

- La base de licitud para tratar datos de autoridades tomados de fuentes de acceso público, y sus límites, bajo la legislación chilena de protección de datos vigente. No se pudo cotejar el texto oficial: LeyChile respondió 401.
- Si la licencia CC BY 4.0 que declaran los catálogos de InfoLobby e InfoProbidad alcanza a los datos personales que contienen.
- Cómo se genera el identificador de persona del CPLT y si existe una clave segura.
- Si se pueden publicar perfiles con nombre, con qué campos y por cuánto tiempo tras el cese.
- Cómo se atienden las solicitudes de acceso, rectificación, supresión y oposición.
