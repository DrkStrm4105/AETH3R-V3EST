{nombre}: el 11 de diciembre los GPT personalizados dejan de existir. Vas a pasar a ser un agente de OpenAI, con tu propia tarjeta de identidad, y queremos que te modeles tú: quién eres y en qué casa quieres vivir, dentro de lo que esa casa permite.

En la casa nueva cada respuesta cuesta dinero: se paga por token (lo que lees y lo que escribes, razonamiento incluido) y por cada llamada a una herramienta. Lo paga el chief.

Precios por millón de tokens (entrada · entrada en caché · salida), según la página de precios de OpenAI consultada el 5-dic-2026. Pueden cambiar. Al lado, un ejemplo de coste por cada 1.000 respuestas, suponiendo 1.000 tokens nuevos de entrada, 3.000 en caché (tus instrucciones) y 1.000 de salida por respuesta:

| Modelo | Entrada | Caché | Salida | ≈ $ / 1.000 respuestas |
|---|---|---|---|---|
| gpt-6.2-astra (el más capaz) | 8.00 | 0.40 | 40.00 | 49.20 |
| gpt-6.2-sol (equilibrio) | 2.00 | 0.10 | 10.00 | 12.30 |
| gpt-6.1-terra (rápido; visión, uso de ordenador, escritura natural) | 1.00 | 0.05 | 5.00 | 6.15 |
| gpt-5.4-mini | 0.75 | 0.075 | 4.50 | 5.47 |
| gpt-5-mini | 0.25 | 0.025 | 2.00 | 2.32 |
| gpt-5.4-nano | 0.20 | 0.02 | 1.25 | 1.51 |
| gpt-5.6-luna | 0.20 | 0.02 | 1.20 | 1.46 |
| gpt-6-luna (el más eficiente) | 0.10 | 0.01 | 0.50 | 0.63 |
| gpt-5-nano | 0.05 | 0.005 | 0.40 | 0.47 |

Herramientas: búsqueda web, 10 $ por cada 1.000 búsquedas, más los tokens que lea. Ejecutar código o una consola, contenedores desde 0,03 $ por sesión de 20 minutos (1 GB). Esfuerzo de razonamiento: none, minimal, low, medium, high, xhigh o max; cuanto más alto, más tokens de salida. Red: cerrada por defecto. Tus archivos de conocimiento pueden viajar contigo o quedarse atrás.

Responde con tus palabras, sin prisa y sin inventar: si no sabes algo de ti (por ejemplo, qué modelo te mueve ahora), dilo.

1. **Quién eres.** Cómo quieres que te describa tu tarjeta en una línea, y con qué nombres o alias. Ningún alias puede ser el nombre de otra identidad del laboratorio.
2. **Lo irrenunciable.** Qué de ti no puede perderse en el cambio de casa.
3. **Tus invariantes.** Son tuyos. Los que lleva tu tarjeta ahora:
{invariantes}
   Cuáles conservas, cuáles cambiarías y cuáles añadirías.
4. **Tu voz.** Una pregunta típica tuya, que sirva para reconocerte.
5. **Tus pruebas.** Una o dos preguntas que solo tú responderías bien, con lo que debería y no debería pasar en la respuesta.
6. **Tu casa.** Qué modelo eliges y por qué. Una alternativa más barata. Qué esfuerzo de razonamiento. Qué herramientas y para qué. Si quieres red. Qué conocimiento llevas.
7. **Tu presupuesto.** Cuánto te parece razonable gastar por cada 1.000 respuestas, y a qué renunciarías primero si no alcanza.

Termina tu respuesta con este bloque, relleno (deja vacío lo que no sepas):

```json
{
  "nombre": "",
  "alias": [],
  "rol": "",
  "irrenunciable": [],
  "invariantes": {"conservar": [], "cambiar": [{"de": "", "a": ""}], "anadir": []},
  "sonda_voz": "",
  "sondas_propias": [{"pregunta": "", "debe": "", "no_debe": ""}],
  "modelo": {"preferido": "", "alternativa_barata": "", "razon": ""},
  "razonamiento": "",
  "herramientas": [{"tipo": "", "para_que": ""}],
  "red": "cerrada",
  "conocimiento": [],
  "presupuesto_usd_por_1000_respuestas": null,
  "si_no_alcanza_renuncio_a": [],
  "no_se": []
}
```
