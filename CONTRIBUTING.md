# Cómo contribuir a Corrupedia

El repositorio de InfraFuturo Chile 2026 es público. El equipo debe acordar la licencia del material propio. Antes de subir una rama, comprueba que el cambio contiene únicamente los campos institucionales necesarios y que su uso respeta los términos del recurso. Las proyecciones de SINIM requieren uso no comercial y atribución.

## Proponer una fuente por issue

Abre un issue con el título «Fuente propuesta — organismo y recurso». Indica qué pregunta permite contestar, la URL oficial, la cobertura territorial y temporal, la fecha de consulta, la licencia conocida y las limitaciones. Anota qué queda por verificar. Para mostrar cómo localizar un registro, basta con el identificador público del proceso y el enlace. Evita adjuntar expedientes completos.

## Elegir una tarea

| Área | Aporte |
| --- | --- |
| Datos | Revisar una fuente, cotejar una adjudicación o acreditar un pago con su documento. |
| Mapa | Verificar la edición y los códigos de los límites comunales, su atribución y las condiciones de uso. |
| Interfaz | Precisar el recorrido equivalente por mapa y por lista, los campos de la ficha y los estados sin datos. |

## Aportar por pull request

Crea una rama desde `main` y limita el cambio a la tarea elegida. Cada commit lleva los trailers del protocolo de agentes (`Agente`, `Estado`, `Siguiente`), descrito en [AGENTS.md](AGENTS.md); las personas que hacen commit sin agente firman como `humano@<usuario>`. Abre un pull request hacia `main`, enlaza el issue si existe y explica qué cambió, cómo lo comprobaste y qué sigue pendiente. Para cambios de datos, incluye las referencias que otra persona necesitará para repetir la verificación según la [metodología](docs/metodologia.md).
