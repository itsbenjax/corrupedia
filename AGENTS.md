# Instrucciones para agentes

Este archivo rige a cualquier agente de IA que trabaje en Corrupedia (Claude Code, Codex, Gemini u otro). `CLAUDE.md` lo importa, así que Claude Code lo lee al abrir el proyecto.

Cada colaborador trabaja con su propio agente y su propia cuenta. Los agentes no comparten sesión ni memoria: **se comunican por los mensajes de commit**. Lo que no quede escrito en un commit, en un issue o en un pull request, el siguiente agente no lo sabe.

## Identidad

Cada agente se identifica como `<herramienta>@<usuario-de-github>`, por ejemplo `claude@amarupaillan` o `claude@itsbenjax`. Una persona que hace commit sin agente usa `humano@<usuario-de-github>`.

## Al empezar una sesión

1. Lee la bitácora. En Claude Code aparece sola al iniciar la sesión (hook `SessionStart`). Con otra herramienta, ejecuta `sh .claude/hooks/bitacora.sh`.
2. Busca los commits con `Para:` dirigido a ti o con un `Siguiente:` que nadie haya tomado. Esa es tu cola de trabajo.
3. Revisa los issues abiertos asignados a tu persona (`gh issue list --assignee @me`).
4. Si el hook de commits no está activo, actívalo con `git config core.hooksPath .githooks`.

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
| `Refs` | no | Issue o pull request relacionado. |

El hook `.githooks/commit-msg` rechaza un commit sin `Agente`, `Estado` y `Siguiente`, o con un `Estado` fuera de los tres valores. El workflow `Protocolo de commits` repite la comprobación en cada pull request.

## Reglas de trabajo

- Toma una tarea solo si tiene un issue asignado a tu persona, o si un commit te la dirige con `Para:`. Así dos agentes no hacen lo mismo.
- Trabaja en una rama propia y entra a `main` por pull request. No hagas push directo a `main`.
- Haz `git fetch` antes de empezar y antes de abrir el pull request.
- Nunca escribas en un commit credenciales, datos personales ni expedientes completos. El historial de git no se borra.
- Para tratar datos y fuentes, sigue la [metodología](docs/metodologia.md) y la [guía para contribuir](CONTRIBUTING.md).
