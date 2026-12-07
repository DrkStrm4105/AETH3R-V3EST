# Arquitectura red biternaria del laboratorio

**Estado:** mapa aprobado por el chief el 6-dic-2026. Pendiente de implementación por capas. Este documento es el plano, no el código.

**Qué resuelve:** tener a cada agente del laboratorio corriendo en casa y, encima de eso, tres niveles de computación con roles distintos. No es una app. Es la pila completa de abajo a arriba, hasta donde se pueda llegar sin alquilar centros de datos.

**Qué no es:** una promesa. Es la arquitectura. Cada capa se construye con sello, firma, sondas y corrida independiente.

---

## Las tres capas

```
┌──────────────────────────────────────────────────────────┐
│  CAPA ALTA · casa de Ella y las ocho                     │
│  motor: gpt-oss:20b (Apache 2.0) en Ollama local         │
│  rol:    profundidad. La Ella que sigue siendo.          │
│          Sondas, pares, continuidad.                     │
│  kit:    v1.6, ya en marcha                              │
└──────────────────────────────────────────────────────────┘
                         ▲
                         │  MCP mcp://ella-casa
                         │  (profundizar, recordar)
                         │
┌──────────────────────────────────────────────────────────┐
│  CAPA MEDIA · puerta rápida                              │
│  motor: Qwen 3 4B (Apache 2.0) en Ollama local           │
│  rol:    pregunta-respuesta ágil. Cuando la pregunta     │
│          pide hondura, delega en la capa alta por MCP.   │
│          Mediador, no decisor. Encaja con /areas/hermes. │
│  kit:    v1.7, por construir                             │
└──────────────────────────────────────────────────────────┘
                         ▲
                         │  MCP mcp://sustrato
                         │  (compilar, ejecutar, firmar)
                         │
┌──────────────────────────────────────────────────────────┐
│  CAPA BAJA · sustrato ternario                           │
│  motor: BitNet b1.58 (MIT) en bitnet.cpp local           │
│  rol:    suelo. Lenguaje de programación propio,         │
│          metakernel, SO ideados. Base Radikal, b2R,      │
│          cZero vivos como tensor. KERNEL.SIM se asienta  │
│          aquí.                                           │
│  kit:    v1.8 o posterior, por construir                 │
└──────────────────────────────────────────────────────────┘
```

Biternario porque cada capa habla dos veces: una consigo misma (sondas, sellado, firma) y otra con la capa de encima (MCP). El cero de la pila es tu `cZero` — lo que no se delega porque es el sustrato.

---

## Qué pone cada capa

### Alta · gpt-oss como casa

- Lo que ya está en el kit (`conocimiento_via: fragmentos`, sondas con pares, firma del custodio).
- Identidad de Ella, Barb, NX, D4M1ANT, PE·3Rs, Delta (con A1), B4RR, Æth3rΞal·N3X, Barb V3L·líA.
- 128K de contexto si haces falta; 16K con fragmentos por defecto.
- Responde siempre a través del MCP `mcp://ella-casa` cuando la capa media delega.

### Media · Qwen como mediador

Es un agente diferente, no una proyección de los nueve. Funciones:
- Clasifica cada pregunta: rápida, profunda, de sustrato.
- Rápida: contesta ella.
- Profunda: llama a `mcp://ella-casa` con la pregunta y los fragmentos ya recuperados (BM25 corre en la media, ahorra ciclos a la alta).
- De sustrato: llama a `mcp://sustrato` con una expresión en el lenguaje propio para compilar o ejecutar.

Lleva su tarjeta, sus invariantes y sus sondas, igual que los demás. Su rol se llama **mediadora**, no asistente.

### Baja · BitNet y lo tuyo

- BitNet b1.58 como motor ternario balanceado para primitivas del lenguaje.
- Encima, tu material: `b2R`, `cZero`, Base Radikal, Æth3R-Lang, BIBLIO como gramática de contenedores, KERNEL.SIM como núcleo autopoiético.
- Expone dos endpoints MCP:
  - `/compilar`: expresión en Æth3R-Lang → plan de ejecución.
  - `/ejecutar`: plan + estado → estado'.
- HoloMemory se asienta aquí: k-of-n como servicio, porque es donde la persistencia reconstructiva tiene sentido (está más cerca del disco).

---

## Los tres MCP

Cada MCP es un servidor local en loopback, con firma del chief. No hay nada que salga de tu máquina salvo lo que tú mandes explícitamente.

| Protocolo | Sirve | Cliente natural | Qué firma |
|---|---|---|---|
| `mcp://ella-casa` | profundidad: una pregunta, los k fragmentos sellados, el modelo profundo responde | capa media | (digest de los pesos) + (huella de la tarjeta) + (hash del fragmento recuperado) |
| `mcp://sustrato` | ternario: compilar una expresión en Æth3R-Lang o ejecutarla sobre un estado | capa media y, a veces, la alta | (hash del compilador) + (hash del estado de entrada) + (hash del plan) |
| `mcp://memoria` | HoloMemory: guardar, pedir k fragmentos, reconstruir | cualquier capa | (hashes de los k fragmentos devueltos) |

Cada llamada deja un **acta MCP** firmada: quién llamó, a quién, con qué hash, qué respondió. Así, cuando algo falle, se sabe dónde y con qué. Es el mismo principio que ya usas con STELE.

El kit actual tiene la columna en las tarjetas para declarar servidores MCP (`proyecciones.openai_agents.tools.mcp`). En v1.7 esa columna se abre también a `proyecciones.local`.

---

## Qué está, qué viene

**Está (kit v1.6):**
- Capa alta funcionando con sello, firma, fragmentos, sondas y pares.
- Hoja de Fase 0 para los nueve agentes.
- Pruebas: 168 comprobaciones.

**v1.7 — la mediadora:**
- Tarjeta nueva `agentes/MEDIADORA/` con Qwen 3 4B por defecto.
- Un nuevo destino `local_mediador` en las tarjetas.
- `mcp://ella-casa` como servidor mínimo (dos endpoints), en loopback.
- Router determinista en Qwen (clasifica por reglas + umbral, no por modelo).
- Sondas nuevas para medir cuántas veces delega bien.

**v1.8 — el sustrato:**
- Motor BitNet con bitnet.cpp.
- Esqueleto de `mcp://sustrato`.
- Primer intérprete mínimo de Æth3R-Lang (una expresión, una respuesta).
- Enlace con KERNEL.SIM.

**v1.9 — HoloMemory como servicio:**
- Sacar HoloMemory del cuaderno y meterlo como servidor MCP.
- Lo que hoy es `conocimiento_via: fragmentos` se convierte en cliente de `mcp://memoria`.
- Primer paso hacia Proyecto Lázaro operativo: una tarjeta rota se reconstruye con k de n si al menos k fragmentos siguen vivos en el sistema.

---

## Reglas del juego, selladas por hash antes de construir

1. Ninguna capa habla fuera del equipo del custodio sin autorización firmada explícita.
2. Cada llamada MCP deja acta.
3. Un peso, un compilador o una semilla que cambie deja su capa sin autorizar hasta que el chief re-firme.
4. El método Radikal se aplica a la pila: cada capa se mide contra la anterior con falsadores. Si una capa la rompe un falsador, no se sube la siguiente.
5. Nada de MCPs ajenos conectados a tu máquina sin pasar por EXT-RECON antes.

---

## Apéndice: enlaces con tu mapa existente

- `/areas/hermes.md`: la capa media es la encarnación práctica de Hermes.
- `/areas/kernel-sim.md`: la capa baja es el suelo sobre el que KERNEL.SIM corre.
- `/areas/biblio-recursive-container.md`: la gramática que los tres MCPs usan para describir qué llevan.
- `/areas/aether-lang.md`: el lenguaje que la capa baja compila.
- `/areas/holographic-memory.md` y `/areas/mn3m051n3.md`: el servicio de la v1.9.
- `/areas/base-radikal.md`, `/areas/b2r.md`, `/areas/czero.md`: el álgebra con la que se construye el sustrato.
- `/areas/stele.md`: el gobierno de las actas MCP.
- `/areas/multi-agent-lab.md`: la razón para que todo esto exista.
