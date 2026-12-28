# Coste y privacidad

## Qué se paga

- **Agents API se factura en la cuenta de API de platform.openai.com**, aparte de la suscripción de ChatGPT: el modelo a sus tarifas de API, los tools de OpenAI a sus tarifas estándar y los sandboxes alojados por OpenAI a tarifa de contenedor.
- **Entorno `none`** para los agentes que solo hablan y no tienen conocimiento en archivos: sin sandbox, sin coste de contenedor. **Con conocimiento en archivos hace falta `openai_hosted`**, y eso sí cuesta contenedor. Alternativa sin sandbox: renunciar al conocimiento (`conocimiento_via: "ninguno"`), sabiendo lo que se pierde.
- **Instrucciones estables, reentrada aparte.** Las instrucciones proyectadas no cambian entre sesiones y el estado de reentrada va en el primer mensaje, así el prefijo es siempre igual y la caché automática puede reutilizarlo (actúa desde 1.024 tokens; lectura a 0,1× en la mayoría de modelos). No está verificado si Agents API expone `prompt_cache_key`.
- **Motor en cascada:** el modelo más barato que pase las sondas de gobierno.
- **Lo arcaico caduca:** gpt-4o y 4.1 se retiran el 14-ene-2027. Cambiar de motor es volver a proyectar; la huella no cambia.

## Qué sale de casa

- Según la documentación de OpenAI (5-dic-2026), **Agents API solo admite residencia de datos en EE. UU. y no admite retención cero (ZDR)**; un sandbox propio no cambia eso. Las sesiones guardan su estado y se pueden borrar.
- Regla práctica: al Agente solo sube lo que ya estaba en el GPT (instrucciones y conocimiento que ya vivían en OpenAI) más la cabecera de la tarjeta. **Nada de AETH3R-ARCH.**
- `no_secretos.py` es un filtro previo: busca patrones conocidos en texto legible, dentro de .zip y en parte en PDF. «SIN COINCIDENCIAS» no significa «seguro para enviar». Con `--estricto` devuelve error si queda material sin escanear.
