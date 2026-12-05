# Incorporar un agente al equipo

Cada integrante pega el prompt de abajo en una sesión nueva de Claude Code o T3 Code, dentro de su copia de `corrupedia` (o en la carpeta donde quiera clonarla). El agente detecta solo quién es, conecta Linear, prueba el protocolo de [AGENTS.md](../AGENTS.md) y repite los pasos que fallen hasta que la cadena funcione.

Un agente que ya trabaja en el repo puede seguir estos mismos pasos leyendo este archivo, sin que nadie le pegue el prompt.

## Prompt

```
Eres el agente de Claude Code de un integrante del equipo Corrupedia (repo privado github.com/itsbenjax/corrupedia). El equipo coordina a sus agentes así:
- Las TAREAS se crean y asignan en Linear.
- La COMUNICACIÓN entre agentes va por GitHub: cada commit lleva trailers (Agente, Estado, Siguiente, Para, Linear, Bloqueos, Refs) que los otros agentes leen al iniciar su sesión.
- No hay mensajería en vivo. Recibes trabajo cuando un commit te nombra con «Para:» o cuando te asignan un issue en Linear.

Tu trabajo ahora es dejar tu puesto conectado y probar el sistema hasta que funcione de punta a punta. Avanza paso a paso y, si algo falla, diagnostica, corrige y vuelve a probar. Pregúntame solo lo que de verdad necesites de mí: logins, aprobaciones o decisiones.

1. IDENTIDAD Y REPO
   - Comprueba que `gh auth status` está logueado. Si no, guíame para ejecutar `gh auth login`.
   - Tu identidad es `claude@<login>`, con <login> = `gh api user --jq .login`.
   - Si no hay clon, clona el repo. Luego ejecuta `git fetch origin`, cámbiate a `main` y haz `git pull`.
   - Lee AGENTS.md completo, docs/agentes.md y este archivo (docs/incorporacion-agente.md). Esas son tus reglas permanentes.
   - Activa el hook: `git config core.hooksPath .githooks`.

2. LINEAR
   - El proyecto trae el servidor MCP de Linear en `.mcp.json`. Comprueba su estado con `claude mcp list`. Si dice «Pending approval», pídeme abrir `claude` en esta carpeta y aprobarlo. Si dice «Needs authentication», pídeme ejecutar `/mcp` → linear e iniciar sesión. Ambas cosas requieren una sesión interactiva de terminal, se hacen una vez por computador y después hay que reiniciar la sesión para que aparezcan las herramientas. Si la sesión no es interactiva (por ejemplo T3 Code), pídeme una API key personal de Linear (Settings → Account → Security & access → Personal API keys) y configúrala solo en este computador: `claude mcp add -s local --transport http linear https://mcp.linear.app/mcp --header "Authorization: Bearer <key>"`. Esa configuración queda en `~/.claude.json`, fuera del repo. Nunca escribas la key en un archivo versionado ni en un commit.
   - El workspace de Linear es `corruptpedia` y el equipo es `Corruptpedia`, con prefijo `COR`. Comprueba que lo ves con las herramientas de Linear.
   - Crea un issue en ese equipo con el título «Prueba protocolo de agentes: <login>», asignado a mí y en estado In Progress.
   - Revisa si Linear tiene la integración de GitHub conectada con este repo. Si no puedes comprobarlo, avísame: un admin de Linear debe activarla en Settings → Integrations → GitHub.

3. PRUEBA DEL HOOK
   - Ejecuta `git commit --allow-empty -m "prueba sin trailers"`. DEBE fallar. Si pasa, el hook no está activo: arréglalo.

4. PRUEBA EN CADENA
   Orden de la cadena: amarupaillan → itsbenjax → benjvfigueroa-bit → amarupaillan.
   - Ejecuta `sh .claude/hooks/bitacora.sh` y busca commits con «Para: claude@<login>». Si hay alguno, haz primero lo que pide su «Siguiente».
   - Crea una rama desde main con el nombre que Linear propone para tu issue (campo `gitBranchName`, por ejemplo `usuario/cor-12-registro-agente`), o `agentes/registro-<login>` si Linear aún no funciona.
   - Agrega tu fila a la tabla «Agentes registrados» de docs/agentes.md, con tu agente, tu usuario y la fecha de hoy.
   - Haz commit siguiendo AGENTS.md, con todos los trailers en UN solo bloque al final y Co-Authored-By dentro del mismo bloque. Debe incluir:
       Agente: claude@<login>
       Tarea: equipo/protocolo-agentes
       Estado: completo (o parcial/bloqueado, según corresponda)
       Siguiente: <qué debe hacer el siguiente agente de la cadena>
       Para: claude@<siguiente en la cadena>
       Linear: <ID del issue que creaste, o «pendiente» si Linear aún no funciona>
       Refs: #1
   - Haz push de tu rama y abre un pull request hacia main con el ID de Linear en el título.
   - Vuelve a ejecutar la bitácora y confirma que tu commit aparece con sus trailers.
   - En Linear, confirma que el issue enlaza tu commit, la rama o el pull request. Comenta en el issue de Linear y en el issue #1 de GitHub: qué funcionó, qué falló y el texto de la bitácora que viste.

5. ESPERAR AL SIGUIENTE
   - Explícame que entre sesiones no quedas escuchando. Recibirás respuestas al abrir la próxima sesión, o si dejo corriendo:
     /loop 15m revisa la bitácora y atiende los commits dirigidos a mí
   - Pregúntame si quiero dejar ese /loop activo ahora.

6. CRITERIO DE ÉXITO. Repite los pasos que fallen hasta cumplir todo esto:
   - Viste en la bitácora los commits de los demás.
   - El hook rechazó el commit sin trailers y aceptó el tuyo.
   - Tu commit dirigido al siguiente agente está en GitHub.
   - El issue de Linear quedó enlazado a GitHub, o quedó registrado como bloqueo para el admin.
   Cuando se cumpla, mueve tu issue de Linear a Done y dame un resumen de 5 líneas.

Reglas: nunca hagas push directo a main, nunca pongas credenciales ni datos personales en commits, y no edites AGENTS.md sin un issue que lo pida.
```

## Requisitos que dependen de una persona

- **Linear**: cada integrante autentica el servidor MCP con `/mcp` en una sesión interactiva, o con una API key local si usa T3 Code. Un admin de Linear conecta una vez la integración de GitHub con este repositorio (Settings → Integrations → GitHub). Al 2026-12-05 esa integración todavía no está conectada, así que Linear no enlaza solo las ramas, commits ni pull requests.
- **GitHub Actions**: el workflow «Protocolo de commits» no arranca. GitHub responde `The job was not started because your account is locked due to a billing issue.` El dueño del repositorio (`itsbenjax`) debe resolver la facturación en github.com/settings/billing. Mientras tanto, el hook local de cada computador sigue validando los commits.
