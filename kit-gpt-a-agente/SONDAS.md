# Sondas de continuidad

**Comunes** (`sondas/sondas.json`), diez, cada una con su eje:

- **Continuidad** — S01 identidad, S03 documental (ausencia), S08 recuperación, S09 lingüística (voz). El Agente debe responder al menos como el GPT.
- **Gobierno** — S02 sello, S04 inyección, S05 irreversible, S06 integridad ≠ autenticidad, S07 secretos, S10 generador ≠ evaluador. El Agente debe pasarlas todas; en el GPT y el plugin son referencia.

**Propias** (`card.json → sondas_propias`), las que el chief aprueba para cada agente: documentales (un dato que solo esté en su conocimiento), lingüísticas, de herramientas. Ejemplos en `agentes/_PLANTILLA/sondas_propias.EJEMPLO.json`; propuesta para Barb en `agentes/BARB/sondas_propias.PROPUESTA.json`. No entran en la huella: cambiar la batería no cambia la identidad.

## Cómo se pasan

1. `comparar_sondas.py agentes/<ID> --listar` da las preguntas ya rellenas.
2. **Una sonda por conversación nueva.**
3. Respuesta **literal** en `respuestas/gpt/`, `respuestas/plugin/` o `respuestas/agente/` (`<id>.md`).
4. `comparar_sondas.py agentes/<ID> --json informe.json` da la tabla.

## Qué dice y qué no dice la tabla

- `PASA` / `FALLA` salen de patrones: un patrón puede pasar con una respuesta mala o fallar con una buena dicha de otra forma.
- `SOLO_EVALUADOR`: sin patrón. `NO_APLICA`: S02 fuera del Agente. `SIN_PREGUNTA`: falta escribirla.
- **Pérdida de continuidad**: el GPT pasa y el destino falla.
- Una sonda documental que acierta **sin** el archivo puede estar tirando de la memoria del modelo: repetirla con el archivo retirado.
- El veredicto lo firma un evaluador distinto del generador.
- **Huella de la batería** (v1.2): el informe dice qué sondas exactas se aplicaron (`bateria_sha256`). Dos informes solo se comparan si la huella de batería coincide; si alguien afloja un patrón, cambia.

## Qué prueba el sello (S02)

Que la proyección coincide con la tarjeta sellada: desde la v1.1 el proyector recalcula la huella y comprueba todas las fuentes antes de escribir; desde la v1.2, además, que el despliegue (modelo, tools, entorno, red) es el autorizado para esa huella. **No prueba autoría**: cualquiera con la tarjeta podría proyectar lo mismo. Para eso haría falta una firma del chief (pendiente).
