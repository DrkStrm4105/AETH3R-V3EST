# K@m1nO Z3r0 — Spec de replicación (KAMINO-Z3R0-Φ-001)

**Sello:** `spec_replicable` · **Estado:** `pendiente_de_materializacion`
**Postura cripto (Regla #0):** `NOT CRYPTOGRAPHICALLY SECURE`.

> **No es producción.** No hay código ejecutable verificado en este repo para K@m1nO
> Z3r0. Esto es una **especificación de replicación** registrada como tal. Declararlo
> "completo", "producción" o "entregado" sin código ejecutable está **prohibido**
> (directiva). No se generan Dockerfile ni ZIP salvo orden posterior.

## 1. Arquitectura (declarada, no materializada)

- LLM + tool calling + agent loop (p.ej. LangGraph).
- Sandbox de ejecución aislado (Docker Linux).
- Sistema de skills modular (carpeta `skills/` con `SKILL.md` + código).
- Volumen persistente para artefactos.
- Frontend de chat (Chainlit/Gradio o equivalente).

## 2. Requisitos (estimados)

- CPU multinúcleo, RAM holgada, SSD; GPU **solo** si se quiere generación de imagen local.
- Estos números son **orientativos**, no benchmarkeados aquí.

## 3. Pasos de replicación (alto nivel)

1. Crear estructura de directorios.
2. Montar el sandbox de ejecución.
3. Implementar el agent loop con tools.
4. Añadir skills uno a uno (cada uno con su `SKILL.md`).
5. Configurar tools externas (búsqueda, redes, generación) — requieren credenciales propias.
6. Conectar el frontend.

## 4. Dependencias externas (bloqueantes para ejecución real)

- Acceso a uno o varios proveedores LLM (API con coste/credenciales del replicador).
- Tools externas opcionales (búsqueda web, generación de imagen) con sus propias keys.
- Sin estas credenciales, la replicación **no ejecuta**: queda en estructura inerte.

## 5. Límites y postura honesta

- La réplica exacta de un proveedor concreto (p.ej. un generador propietario) **no es
  posible** sin su API; se listan alternativas open-source como sustituto parcial, con
  pérdida de paridad.
- El núcleo conceptual referenciado (`b2R`, B-SHIFT, holonomía) tiene partes rescatables
  pero NO está implementado ni verificado en este repo. Ver postura sobre encoding en
  `docs/G6GEM_PIVOTS_SPEC.md` y la memoria del proyecto.

## 6. Qué falta para ejecutarlo realmente

1. Código del agent loop + tools, versionado y testeado.
2. Definición concreta de cada skill con falsadores.
3. Credenciales de proveedores (del replicador).
4. Suite de verificación end-to-end.
5. Recién entonces podría hablarse de "materializado" — nunca antes.
