# Pendientes para revisión jurídica humana

Carril de autoridades, 5 de diciembre de 2026. Nada de este carril se publica, se integra a la demo ni se usa para afirmar algo sobre una persona antes de que una persona con criterio jurídico responda lo que sigue. Un agente de IA preparó el material. No decide.

**Advertencia general.** Ninguna cita legal está cotejada con el texto oficial: LeyChile respondió 401 y no se buscó eludirlo. Los números de ley y de artículo que aparecen abajo vienen de los propios documentos y portales consultados, o son recuerdo del agente y están marcados.

## A. Decisiones que bloquean

| N.º | Pregunta | Por qué importa | Qué se hizo mientras tanto |
| --- | --- | --- | --- |
| A1 | ¿Con qué base de licitud puede Corrupedia tratar datos de autoridades tomados de fuentes de acceso público, y con qué límites? Hay que revisar la legislación de protección de datos vigente a la fecha, incluida la reforma de 2024 (recuerdo del agente: Ley 21.719, con entrada en vigencia a fines de 2026; **verificar**) | Define si puede existir cualquier ficha con datos de una persona | La ficha interna identifica el mandato y no guarda nombre ni datos de la persona |
| A2 | ¿Se pueden publicar perfiles con nombre? ¿Con qué campos y por cuánto tiempo después del cese? | Es la diferencia entre la ficha interna y un perfil | No autorizado. Ver «Si se publica un perfil» en la [ficha](ficha-funcion-publica.md) |
| A3 | El identificador de persona de InfoLobby e InfoProbidad, ¿se deriva del RUN? ¿Puede usarse para unir registros? | Sin una clave segura no hay trayectoria ni cargos colegiados | No se solicita, compara ni guarda. Sugerencia: consultar al Consejo para la Transparencia por la vía que corresponda |
| A4 | La licencia CC BY 4.0 que declaran los catálogos del CPLT, ¿alcanza a los datos personales y al endpoint SPARQL? ¿Qué atribución exige? | El repositorio es público | `fuentes.json` dice «por confirmar». Solo se guardan proyecciones mínimas |
| A5 | ¿Qué licencia o condición de uso tienen los documentos de Transparencia Activa municipal? El PDF trae la cabecera `X-Robots-Tag: otherbot: noindex` | Define si se puede enlazar, citar o reproducir | Se enlaza y se guarda la huella. No se copia el documento |

## B. Reglas que hay que confirmar

| N.º | Regla propuesta | Dónde está |
| --- | --- | --- |
| B1 | Atribución de actos entre alcalde, concejo y municipalidad. La tabla se hizo con lo que muestran los documentos, sin cotejar la ley orgánica de municipalidades. Los documentos consultados citan sus artículos 12, 57, 58, 63, 83 y 128 | [Ficha](ficha-funcion-publica.md), sección «Roles» |
| B2 | Término del mandato. El acta fija solo el inicio. El término previsto se derivaría de la duración legal del período, sin cotejar | Ejemplo real, `fechas.termino_previsto` |
| B3 | Efecto de la subrogancia sobre la autoría de los actos | [Ficha](ficha-funcion-publica.md), [identidad](../../metodologia/identidad.md) |
| B4 | Registrar el hecho de declarar (tipo y fecha) sin el contenido, y enlazar la declaración. ¿Es suficiente y admisible? | [Privacidad](../../metodologia/privacidad.md) |
| B5 | Guardar el código y la fecha de una audiencia de lobby sin participantes. ¿Hace falta alguna cautela adicional respecto de terceros? | [Privacidad](../../metodologia/privacidad.md) |
| B6 | Plazos y canal para solicitudes de rectificación, supresión y oposición. Los plazos escritos son una propuesta de trabajo | [Correcciones](../../metodologia/correcciones.md) |
| B7 | Tratamiento de subrogantes y suplentes: ¿pueden figurar con intervalo y acto, sin nombre? | [Privacidad](../../metodologia/privacidad.md) |
| B8 | Exclusión total de antecedentes penales, causas, denuncias, sumarios y sanciones a personas, también cuando constan en un acto oficial publicado | [Privacidad](../../metodologia/privacidad.md), [etapas](../../metodologia/etapas.md) |
| B9 | Los registros de declaración de InfoProbidad se identifican con una URI que termina en 32 hexadecimales distintos por declaración. Se guardan como selector. ¿Hay objeción? | `ip-04-declaraciones-cargo.csv` |

## C. Comprobaciones que debe hacer una persona

| N.º | Tarea |
| --- | --- |
| C1 | Abrir el acta de proclamación y el decreto de asunción desde las tablas 24072 y 24067 de Transparencia Activa de Providencia y confirmar emisor, fechas, cargo e inicio del período |
| C2 | Confirmar el número manuscrito del decreto de asunción |
| C3 | Validar la firma electrónica del acta en el sitio del Segundo Tribunal Electoral de la Región Metropolitana, con el código que trae el documento |
| C4 | Cotejar en el texto oficial las normas que citan los documentos: Ley 20.730 (lobby), Ley 20.880 (probidad), Ley 18.695 (municipalidades) y Ley 18.700, artículo 119 (votaciones y escrutinios) |
| C5 | Revisar si la página de InfoProbidad que enlaza Transparencia Activa de Providencia corresponde a alguna de las cinco declaraciones registradas |
| C6 | Decidir si se informa al organismo emisor que su registro de InfoLobby del alcalde en ejercicio está codificado como «Jefe de servicio» |

## D. Constancias

- El repositorio es público. Este carril no hizo commit, push, issue, comentario en Linear ni envío alguno.
- Durante la exploración se leyeron, sin guardarlos en el repositorio, el identificador de persona del CPLT y nombres publicados de registros de la institución piloto. El detalle está en [evidencia](evidencia.md). Queda a criterio de la revisión si eso exige alguna medida.
- No se abrió ninguna declaración de intereses y patrimonio ni se consultó contenido patrimonial, familiar o de domicilio.
- No se consultaron antecedentes penales, causas, denuncias ni se calcularon puntajes.
- Se detuvo la consulta ante cada 401, 403 y prohibición de `robots.txt`. No se cambió el agente de usuario, no se usaron intermediarios y no se desactivó la verificación TLS.
