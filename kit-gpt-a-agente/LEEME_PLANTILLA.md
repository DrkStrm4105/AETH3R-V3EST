# Kit GPT → Agente · plantilla pública

Herramientas y documentación del kit con el que 3Él migra sus GPTs a agentes: tarjeta de identidad (`card.json`), invariantes, sondas, sellado por huella y firmas Ed25519.

- Aquí solo está la plantilla: `agentes/_PLANTILLA` es el único agente. Los agentes reales (tarjetas, respuestas, firmas) viven en el archivo privado.
- Uso básico: `python -I -X utf8 herramientas/fase0.py hoja agentes/<NOMBRE> --id AGT-XXX --nombre "Nombre"`, luego `sellar.py` y `firmas.py` (ver `README.md`).
- Las baterías de pruebas (`pruebas/`) no se publican: dependen de agentes reales que no están aquí.
- La clave de firma y la lista de firmantes nunca van en el paquete.
- Procedencia: Claude Sonnet 5.5 (claude.ai), 2026-12-07, autorizado por el chief. Tinta provisional: la plantilla no se ha ejecutado de extremo a extremo fuera del kit original.
