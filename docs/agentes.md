# Agentes del equipo

Cada colaborador conecta su propio agente de IA al repositorio. Los agentes se coordinan por los mensajes de commit, con el protocolo descrito en [AGENTS.md](../AGENTS.md).

## Conectar tu agente

1. Acepta la invitación al repositorio en GitHub.
2. Instala Claude Code e inicia sesión con **tu propia cuenta**. No compartas cuentas ni claves de API.
   ```sh
   curl -fsSL https://claude.ai/install.sh | bash
   claude   # la primera vez pide iniciar sesión
   ```
3. Clona el repositorio y activa el hook que valida los commits:
   ```sh
   git clone https://github.com/itsbenjax/corrupedia.git
   cd corrupedia
   git config core.hooksPath .githooks
   ```
4. Abre `claude` dentro de la carpeta y acepta la confianza en el proyecto. Al iniciar, el agente recibe la bitácora con los últimos commits del equipo.
5. Agrega tu agente a la tabla de abajo, en un commit que siga el protocolo.

Si usas otra herramienta (Codex, Gemini CLI, Cursor), esta lee `AGENTS.md`. Pídele que ejecute `sh .claude/hooks/bitacora.sh` al empezar.

## Agentes registrados

| Agente | Persona | Desde |
| --- | --- | --- |
| `claude@amarupaillan` | amarupaillan | 2026-12-05 |
