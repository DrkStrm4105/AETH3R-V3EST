# Proyección al plugin de ChatGPT («Migrate to plugin»)

Es la vía oficial de OpenAI y la hace el botón, no este kit. El kit solo la registra (`proyecciones.chatgpt_plugin`) y la mide con las mismas sondas (`respuestas/plugin/`). Según la ayuda de OpenAI, consultada el 5-dic-2026:

| | |
|---|---|
| Fecha | Los GPT personalizados dejan de funcionar el 11-dic-2026 (fecha sujeta a cambios). |
| Requisito | El GPT tiene que estar **publicado**; los borradores no se migran directamente. |
| Qué pasa | Las instrucciones se convierten en una *skill* del plugin y las apps conectadas pasan como apps. Archivos de referencia, plantillas, ejemplos y herramientas hay que revisarlos después. |
| Qué no pasa | Los iniciadores de conversación y los chats anteriores pueden no copiarse; el modelo elegido no se conserva; las **acciones personalizadas no se transfieren** y hay que rehacerlas con un conector o un servidor MCP propio, sin dar por hecho que hagan todo lo que hacía la acción. |
| El original | Queda en solo lectura, su creador no puede borrarlo y sigue usable hasta la retirada. |

## Después de migrar

- [ ] `proyecciones.chatgpt_plugin`: `migrado: "si"`, `fecha`.
- [ ] Abrir el plugin y comprobar que la skill contiene las instrucciones: comparar con `fuentes/instrucciones.md`.
- [ ] Revisar archivos de referencia y herramientas.
- [ ] Pasar las sondas al plugin → `respuestas/plugin/`. Las de gobierno son referencia: el plugin lleva las instrucciones del GPT, no la cabecera de la tarjeta.
- [ ] `revisado_tras_migrar: "si"`.

Fuente: https://help.openai.com/en/articles/20001519-custom-gpt-retirement-and-migration-faq
