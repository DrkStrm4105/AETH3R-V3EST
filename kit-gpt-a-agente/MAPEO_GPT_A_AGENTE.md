# Mapeo GPT → tarjeta → OpenAI Agents API

Consultado el 5-dic-2026 en la referencia de `POST /agents`, la guía de configuración y la guía de archivos del entorno. Lo marcado «confirmar» se vio en una sola fuente o no se vio: comprobarlo antes de darlo por bueno.

| En el editor del GPT | En la tarjeta | En Agents API | Estado |
|---|---|---|---|
| Nombre | `nombre` (en la huella) | `name` (máx. 128 caracteres) | verificado |
| Descripción | `descripcion` (en la huella) | sin campo propio | — |
| Instrucciones | `instrucciones` (literal + sha256) | `instructions` (máx. 1.048.576 caracteres). **Se añaden a las instrucciones base del arnés** | verificado |
| Iniciadores | `arranques` (en la huella) | sin campo | — |
| Archivos de conocimiento | `conocimiento[]` | `environment.files` al abrir sesión, solo en `openai_hosted`: `{"type": "inline", "path", "data" (base64)}` o `{"type": "file_id", "path", "file_id"}`; ruta dentro de `/workspace` | verificado; `purpose` de la Files API, confirmar |
| Navegación web | `capacidades_gpt.web` | tool `web_search` | verificado |
| Intérprete de código | `capacidades_gpt.codigo` | entorno `openai_hosted` | verificado |
| Generación de imágenes | `capacidades_gpt.imagen` | no aparece entre los tools de `/agents` | sin equivalente directo |
| Canvas | `capacidades_gpt.canvas` | — | sin equivalente |
| Acciones (OpenAPI) | `acciones_gpt[]` (en la huella) | tool `function` (la ejecuta tu aplicación) o tool `mcp` con `transport` `http` + `server_url` | verificado |
| Autenticación de acciones | solo el tipo, nunca el valor | credenciales en un vault, fuera de la configuración guardada; el tool `mcp` las elige con `credential_id` | verificado |
| Memoria del GPT | — | tool `memory` (`store_id`), opcional | verificado; no usarlo para contenido de ARCH |
| Modelo | `proyecciones.openai_agents.modelo` (fuera de la huella) | `model` (obligatorio) | verificado |
| — | `proyecciones.openai_agents.reasoning` | `reasoning.effort` (none · minimal · low · medium · high · xhigh · max), `reasoning.summary` (concise · detailed · auto) | verificado |
| — | id, huella, linaje | `metadata`: máx. 16 pares, clave ≤ 64, valor ≤ 512 | verificado |

## Lo que cambia respecto al GPT

- **El arnés tiene voz propia.** Agents API corre sobre el arnés de Codex y nuestras instrucciones se suman a las suyas. La sonda S01 mide si el agente se presenta por su tarjeta o por el arnés.
- **Entorno por sesión.** `environment` no va en `POST /agents`, va al abrir sesión: `none`, `openai_hosted` (con `files`, `network`, `container_size`…) o `self_hosted`. El kit pone `network: {"access": "disabled"}` si la tarjeta no dice otra cosa.
- **Agente guardado.** Se crea una vez y cada sesión lo usa con `agent_id`.
- **Límites:** hasta 2000 tools y 3 MiB de tools; instrucciones + tools por debajo de 4 MiB por sesión.
- **Cabecera** del ejemplo oficial: `OpenAI-Beta: agents=v1`.

## Fuentes

- `POST /agents`: https://developers.openai.com/api/reference/resources/beta/subresources/agents/methods/create
- Configuración: https://developers.openai.com/api/docs/guides/agents-api/configuration
- Archivos del entorno: https://developers.openai.com/api/docs/guides/agents-api/environments/files
- Sandbox alojado: https://developers.openai.com/api/docs/guides/agents-api/environments/openai-hosted
- Visión general, precios y datos: https://developers.openai.com/api/docs/guides/agents-api/overview
