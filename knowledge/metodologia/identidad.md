# Identidad: organismos, cargos, mandatos y personas

Estado: propuesta del carril de autoridades, 5 de diciembre de 2026. Sin revisión jurídica ni editorial. Amplía [docs/metodologia.md](../../docs/metodologia.md), que ya establece que una coincidencia de nombres no prueba un vínculo.

## Regla base

**Nunca se unen registros por nombre.** El nombre no es una clave. Dos registros con el mismo nombre se tratan como personas distintas mientras no haya un vínculo de los descritos abajo. El repositorio es público: el nombre de una autoridad no se copia a los archivos de trabajo cuando basta el enlace al acto o al registro oficial.

## Qué se identifica y con qué clave

| Entidad | Qué es | Clave | Ejemplo comprobado |
| --- | --- | --- | --- |
| Organismo | El órgano público que emite o registra | Código oficial que le asigna la fuente, más el CUT si es comunal | `mu228` es la Municipalidad de Providencia en InfoLobby (`identificadorOtorgaRegistrador`) y en InfoProbidad (`IDORPortal`) |
| Cargo | La posición dentro del organismo | Etiqueta del acto de investidura. El catálogo de la fuente es solo una pista | «Alcalde», según el acta de proclamación |
| Mandato | Alguien ocupa un cargo en un organismo durante un intervalo y en una calidad | `organismo` + `cargo` + `fecha de inicio` + `calidad` | `mandato:mu228:alcalde:2024-12-06:titular` |
| Registro de fuente | La fila o el documento tal como existe en la fuente | Identificador que da la fuente al registro | `MU228758074` (registro de sujeto pasivo en InfoLobby) |
| Persona | Quien ejerce la función pública | Ninguna por ahora. Ver «Clave de persona» | — |

La unidad de trabajo es el **mandato**, no la persona. Una ficha describe un mandato y se identifica sin nombre ni RUN.

## Cuándo un registro pertenece a un mandato

Hoy se acepta una sola regla. En cualquier otro caso, el registro queda sin vincular.

**Mandato unipersonal.** El cargo admite un solo titular a la vez (alcalde, gobernador regional, ministro de una cartera). Un registro se asocia al mandato si se cumplen las cuatro condiciones:

1. El código oficial del organismo es el mismo.
2. El registro identifica el cargo, por su código o por su descripción.
3. La calidad de titular está acreditada por un acto, con fecha de inicio.
4. La fecha de inicio que informa el registro es la del acto, o la fecha del registro cae dentro del intervalo del mandato.

No hace falta el nombre. La regla no sirve para cargos colegiados (concejales, consejeros) ni para subrogantes, porque varias personas comparten cargo y organismo en las mismas fechas.

Comprobado con la municipalidad piloto: el registro de sujeto pasivo `MU228758074` de InfoLobby y las cinco declaraciones de InfoProbidad del cargo de alcalde informan el mismo organismo (`mu228`) y el mismo inicio (6 de diciembre de 2024) que el acta de proclamación y el decreto de asunción.

## Clave de persona: cruce pendiente

Seguir a una misma persona entre mandatos distintos, o identificar a quien integra un órgano colegiado, exige una clave de persona. Hoy no hay ninguna que se pueda usar.

- InfoLobby e InfoProbidad publican un identificador de persona de 32 caracteres hexadecimales dentro de sus URI. Su origen no está documentado. Si se calculara a partir del RUN sería reversible, porque el universo de RUN es pequeño.
- **Regla vigente:** mientras no se aclare, ese identificador se trata como un RUN. No se solicita, no se compara y no se guarda. Las consultas del carril no proyectan los predicados que lo contienen (`cplt:correspondeA`, `dip:declaracionDe`) y el script de reproducción rechaza cualquier respuesta que lo traiga.
- Lo mismo vale para cualquier URI que incorpore un RUN o RUT de persona natural: no se solicita.
- Queda como pendiente para revisión jurídica: preguntar al Consejo para la Transparencia cómo se genera el identificador, o acordar una clave segura. Sin eso no hay trayectoria entre mandatos ni fichas de cargos colegiados.

Constancia de la exploración: antes de fijar esta regla, la sesión del 5 de diciembre de 2026 leyó ese identificador en consultas exploratorias y observó que, para un caso, coincidía entre InfoLobby e InfoProbidad. El valor no se escribió en el repositorio. La observación no se usa como vínculo y no debe repetirse.

## Estados de un vínculo

| Estado | Significado | ¿Puede usarse? |
| --- | --- | --- |
| `confirmado_mandato` | Regla de mandato unipersonal cumplida con evidencia | Sí, en la ficha interna |
| `pendiente_clave` | Haría falta una clave de persona | No |
| `candidato` | Hay indicios (mismo organismo, fechas compatibles) pero la regla no se cumple | No |
| `descartado` | Se comprobó que son mandatos o registros distintos | No |

Un vínculo que no está confirmado nunca se usa para sumar actos, audiencias o declaraciones.

## El cargo codificado no decide la calidad

Los catálogos de cargos de las fuentes no distinguen de forma fiable entre titular, subrogante y suplente. Comprobado en la municipalidad piloto:

- En InfoLobby, el cargo codificado «Alcalde» reúne 18 registros entre 2015 y 2024. De ellos, 15 llevan descripciones de subrogancia («Alcalde Subrogante», «Alcalde (s)» y variantes) y 3 corresponden a titulares (evidencia `il-04-registros-alcalde-agregado.csv`).
- El registro del alcalde en ejercicio desde el 6 de diciembre de 2024 está codificado como «Jefe de servicio», con la descripción «Alcalde de Providencia» (evidencia `il-05-registro-vigente.csv`). Una búsqueda por cargo «Alcalde» no lo encuentra.
- En InfoProbidad hay 17 etiquetas de cargo que contienen la palabra «alcalde», entre ellas «EX ALCALDE», «ALCALDE SUPLENTE» y «CANDIDATO A ALCALDE 2024» (evidencia `ip-07-cargos-alcalde.csv`).

Por eso la calidad del mandato (`titular`, `subrogante`, `suplente`, `interino`) se toma del acto de investidura: acta de proclamación, decreto de asunción, decreto de nombramiento o decreto de subrogancia. Si falta el acto, la calidad queda como `sin acreditar`.

No se buscan cargos en texto libre. La palabra «alcalde» aparece en razones sociales, direcciones y nombres de programas.

## El nombre

- La ficha interna no guarda el nombre. Guarda el enlace al acto de investidura, donde se lee.
- Cada fuente escribe el nombre a su manera: una usa nombre y un apellido, otra el nombre completo en mayúsculas. Esa diferencia no es un error ni una señal de que sean personas distintas, y tampoco prueba que sean la misma.
- La capa de texto de un PDF escaneado no es fiable para nombres. En el acta de proclamación de la municipalidad piloto, la capa de texto acorta el primer apellido y le cambia letras respecto de la imagen. Un nombre extraído de un PDF se confirma siempre con lectura visual.
- Si algún día se publica una ficha con nombre, el nombre sale del acto de investidura, leído por una persona. Esa publicación requiere revisión humana. Ver [ficha de función pública](../dominios/autoridades/ficha-funcion-publica.md).

## Organismos

- Un organismo se identifica por su código en la fuente. Para vincular el mismo organismo entre fuentes se exige que el código coincida o que exista una tabla oficial de equivalencias.
- La coincidencia `mu228` entre InfoLobby e InfoProbidad está comprobada para una institución (evidencia `il-02` e `ip-03`). Antes de usarla para todo el padrón hay que comprobarla por lote.
- Nombres parecidos no son el mismo organismo. Una búsqueda exploratoria por «providencia» devolvió también una corporación municipal, una fundación municipal y una junta de alcaldes, cada una con otro código.
- El campo `comunaDesempenio` de InfoProbidad no sirve para asignar territorio: en una declaración del cargo de alcalde de Providencia dice «Santiago». La comuna se toma del organismo.
- El campo `tipoInstitucion` de InfoProbidad tampoco: clasifica dos fundaciones ligadas a Providencia como «CAMARA DE DIPUTADOS».

Las tres últimas observaciones vienen de consultas exploratorias que no se guardaron como evidencia. Hay que repetirlas antes de citarlas.

## Lista de comprobación antes de vincular

1. ¿El registro trae el código oficial del organismo, y es el del mandato?
2. ¿El cargo es unipersonal? Si no lo es, el vínculo queda `pendiente_clave`.
3. ¿La calidad de titular está acreditada por un acto, con fecha de inicio?
4. ¿La fecha de inicio del registro es la del acto, o su fecha cae dentro del intervalo?
5. ¿La consulta evitó proyectar nombres e identificadores de persona?
6. ¿Quedó anotada la regla usada, la evidencia y la fecha de consulta?

Si alguna respuesta es «no» o «no se sabe», el vínculo no se confirma.


## Correspondencia institucional de ChileCompra en 2025

El CSV oficial de compradores municipales de 2025 carece de CUT. Para ese archivo se aceptó la denominación institucional normalizada solo si era única en el directorio de instituciones de ChileCompra y compatible con la región y el asiento del padrón. Se conservaron identificador institucional, número de fila y denominación de origen. Corporaciones y unidades diferentes del municipio se excluyen. El método dejó 15 entidades pendientes y se limita al ejercicio y directorios consultados. Para una persona se exige evidencia de identidad y período específica de la fuente. [Receta, excepciones y datos](../dominios/compras/territorial/README.md)
