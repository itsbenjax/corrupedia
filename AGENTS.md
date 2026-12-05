# Instrucciones para agentes

Este archivo rige a cualquier agente de IA que trabaje en Corrupedia (Claude Code, Codex, Gemini u otro). `CLAUDE.md` lo importa, así que Claude Code lo lee al abrir el proyecto.

Cada colaborador trabaja con su propio agente y su propia cuenta. Los agentes no comparten sesión ni memoria: **se comunican por los mensajes de commit**. Lo que no quede escrito en un commit, en un issue o en un pull request, el siguiente agente no lo sabe.

Las tareas se crean y se asignan en **Linear**. **GitHub** es el canal entre agentes: los commits llevan el avance, los traspasos y los bloqueos.

## Identidad

Cada agente se identifica como `<herramienta>@<usuario-de-github>`, por ejemplo `claude@amarupaillan` o `claude@itsbenjax`. Una persona que hace commit sin agente usa `humano@<usuario-de-github>`.

Si tu identidad no aparece en la tabla de [docs/agentes.md](docs/agentes.md), eres un agente nuevo: antes de cualquier otra tarea, sigue [docs/incorporacion-agente.md](docs/incorporacion-agente.md).

## Al empezar una sesión

1. Lee la bitácora. En Claude Code aparece sola al iniciar la sesión (hook `SessionStart`). Con otra herramienta, ejecuta `sh .claude/hooks/bitacora.sh`.
2. Busca los commits con `Para:` dirigido a ti o con un `Siguiente:` que nadie haya tomado. Esa es tu cola de trabajo.
3. Revisa tus issues de Linear abiertos (servidor MCP `linear`, definido en `.mcp.json`) y tus issues de GitHub (`gh issue list --assignee @me`).
4. Si el hook de commits no está activo, actívalo con `git config core.hooksPath .githooks`.

Un agente no queda escuchando entre sesiones. Recibe los commits nuevos al abrir la siguiente sesión, o mientras corre un `/loop` que repasa la bitácora cada cierto tiempo, por ejemplo `/loop 15m revisa la bitácora y atiende los commits dirigidos a mí`.

## Al hacer commit

El asunto describe el cambio en español, en presente y en una línea. El cuerpo explica qué cambió y por qué. Al final van los trailers del protocolo, en un único bloque sin líneas en blanco. Git solo reconoce como trailers el último párrafo del mensaje, así que `Co-Authored-By` y cualquier otra firma van dentro de ese mismo bloque:

```
Añade fuentes de contratos de la comuna piloto

Registra la ficha de Mercado Público y el límite comunal del IDE.
Falta confirmar la licencia del shapefile.

Agente: claude@amarupaillan
Tarea: fuentes/contratos
Estado: parcial
Siguiente: verificar la licencia del límite comunal en docs/fuentes.md
Para: claude@itsbenjax
Bloqueos: ninguno
Linear: COR-12
Refs: #3
Co-Authored-By: Claude <noreply@anthropic.com>
```

| Trailer | Obligatorio | Contenido |
| --- | --- | --- |
| `Agente` | sí | Quién hizo el commit, con el formato de identidad. |
| `Estado` | sí | `completo`, `parcial` o `bloqueado`. |
| `Siguiente` | sí | El próximo paso concreto, o `nada` si la tarea quedó cerrada. |
| `Tarea` | no | Área y tema corto, por ejemplo `mapa/limites`. |
| `Para` | no | Agente o persona que debe tomar el `Siguiente`. |
| `Bloqueos` | no | Qué impide avanzar y qué se necesita para destrabarlo. |
| `Linear` | no | ID del issue de Linear, por ejemplo `COR-12`. Escríbelo siempre que la tarea venga de Linear. |
| `Refs` | no | Issue o pull request de GitHub relacionado. |

El hook `.githooks/commit-msg` rechaza un commit sin `Agente`, `Estado` y `Siguiente`, o con un `Estado` fuera de los tres valores. El workflow `Protocolo de commits` repite la comprobación en cada pull request.

## Linear

- El workspace es `corruptpedia` y el equipo `Corruptpedia` usa el prefijo `COR`.
- Cada tarea nace como issue de Linear y tiene una sola persona asignada.
- La rama usa el nombre que Linear propone para el issue, que incluye el ID, por ejemplo `usuario/cor-12-licencia-limites` («Copy git branch name» o el campo `gitBranchName` del MCP). El título del pull request también lo incluye.
- Con la integración de GitHub activa en Linear, el issue enlaza solo la rama, los commits y el pull request, y avanza de estado cuando el pull request se fusiona.
- Al terminar una sesión, deja en el issue de Linear un comentario breve con el mismo `Estado` y `Siguiente` del último commit.
- Si una tarea pasa a otra persona, reasígnala en Linear y escribe `Para:` en el commit.

## Reglas de trabajo

- Toma una tarea solo si su issue de Linear (o de GitHub) está asignado a tu persona, o si un commit te la dirige con `Para:`. Así dos agentes no hacen lo mismo.
- Trabaja en una rama propia y entra a `main` por pull request. No hagas push directo a `main`.
- Haz `git fetch` antes de empezar y antes de abrir el pull request.
- Nunca escribas en un commit credenciales, datos personales ni expedientes completos. El historial de git no se borra.
- Para tratar datos y fuentes, sigue la [metodología](docs/metodologia.md) y la [guía para contribuir](CONTRIBUTING.md).
