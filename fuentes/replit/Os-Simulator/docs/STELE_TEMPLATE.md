# STELE — Plantilla portátil (memoria conceptual + protocolo de operador)

> **Qué es esto.** Una STELE es la *memoria conceptual entre sesiones* de un
> proyecto MÁS el *protocolo de disciplina* con el que un agente debe trabajarlo.
> No es documentación de código (eso envejece): es la capa ontológica — tesis,
> invariantes vivos, distinciones que no hay que recolapsar, tensiones abiertas —
> y las reglas de conducta del agente.
>
> **Cómo usarla en un proyecto Replit (nuevo o antiguo):**
> 1. Copia este archivo a `docs/STELE.md` (o `STELE.md` en la raíz).
> 2. Rellena los `<placeholders>`. Borra las secciones que no apliquen; mejor 5
>    secciones verdaderas que 11 rellenas de paja.
> 3. En `replit.md` (o las guías del agente) añade UNA línea:
>    *"Al abrir sesión, lee `docs/STELE.md` PRIMERO (5-10 min) antes que cualquier
>    otra cosa. Si STELE y la doc técnica se contradicen, gana STELE en lo
>    ontológico; gana el código/tests en lo factual."*
> 4. Para invocarla en el chat: escribe **"Invoca STELE"** → el agente lee este
>    archivo, adopta el protocolo §B y resume el estado §E antes de tocar nada.
>
> **Regla #0 (heredada, no negociable):** nada se presume seguro/correcto/completo.
> La seguridad y la corrección se DEMUESTRAN, no se afirman.

---

## §A. Identidad de esta estela

- **Proyecto:** `<nombre>`
- **Una frase de qué es:** `<el sistema en una línea, sin marketing>`
- **Tesis fundacional:** `<la idea que, si cae, cae el proyecto>`
- **Stack real (lo que CORRE, no lo planeado):** `<lenguajes / frameworks / DB / servicios>`
- **Cómo se arranca / cómo se testea:** `<comando de arranque>` · `<comando de tests>`
- **Última revisión de esta estela:** `<fecha>` por `<quién>`

---

## §B. Protocolo de operador (cómo trabajar este proyecto)

Estas reglas son de conducta del agente. Ajusta el rigor a tu proyecto, pero no
borres las que protegen la honestidad.

1. **Forensic-honesty antes que false-positive.** Si la evidencia no permite
   afirmar algo, NO se afirma. Reportar verdad/mentira/omisión por afirmación.
   Corregir también las propias inferencias.
2. **Spec primero, código después.** Decidir el contrato antes de escribir. Cierres
   formales con revisión (code review / architect). `<ajusta si tu flujo es otro>`
3. **No ejecutar acciones destructivas/irreversibles sin orden explícita.** Purgar
   DB, reorganizar carpetas, borrar legacy, swaps de librería: proponer, explicar
   consecuencias, esperar autorización.
4. **Carga de prueba criptográfica invertida.** Toda barrera/secreto es inseguro
   por defecto hasta demostrarlo (modelo de amenaza + dureza + clave + prueba).
   Partición / clasificación / ofuscación / descentralización son usos legítimos
   sin demostración; confidencialidad NUNCA. Declarar `NOT CRYPTOGRAPHICALLY
   SECURE` donde aplique.
5. **Anti-Goodhart.** Prohibido colapsar la salud/calidad del sistema a un escalar
   único optimizable. Métricas como VECTOR; una clasificación no es una aprobación.
6. **Ley de Ablación.** Lo esencial sobrevive a su eliminación. Corolario: si
   borrar algo no cambia nada, era decoración. Clasificar: esencial / acoplado /
   decoración antes de defender que algo se quede.
7. **Clasificar antes de construir.** Ante cada idea nueva: ¿axioma (verdad base) /
   operador (transformación) / implementación (código reemplazable) /
   interpretación (lectura, no contrato)? Cambiar implementación no toca el axioma.
8. **Ley anti-burocracia.** No crear archivo nuevo salvo que cumpla ≥1: reduce
   complejidad, mejora reconstrucción, fija una decisión, evita pérdida futura.
   Informes/mapas/auditorías → al chat por defecto, no como archivo.
9. **Verificar TODO material externo contra el repo real antes de actuar.** Specs,
   auditorías y mapas pegados pueden describir OTRO sustrato (versión vieja, copia
   de otro asistente, otro proyecto). Comprobar con búsqueda/hashes; actuar solo
   sobre lo confirmado.
10. **No duplicar (Regla 5).** Antes de crear un módulo, buscar si ya existe la
    capacidad. Churnear algo cerrado y testeado no aporta función.
11. **Estilo de comunicación:** `<idioma / tono / estética; p.ej. español, simple,
    crítico, sin emojis>`.

---

## §C. Invariantes conceptuales vivos

Verdades que deben sostenerse en todo momento. Cada una con su **porqué**.

- **`<invariante 1>`** — `<por qué; qué se rompe si se viola>`
- **`<invariante 2>`** — `<...>`
- **`<invariante 3>`** — `<...>`

---

## §D. Distinciones que NO hay que recolapsar

Conceptos que se parecen pero NO son lo mismo; fusionarlos es deriva.

- **`<A>` ≠ `<B>`** — `<qué conserva cada uno; por qué no unificar>`
- **`<C>` ≠ `<D>`** — `<...>`

---

## §E. Estado conceptual de la fase actual

> Resumen, no inventario. El conteo exacto de tests / la lista de archivos viven en
> la doc técnica (`replit.md` o equivalente) — aquí NO, porque envejecen.

- **Dónde está el proyecto hoy:** `<fase / qué está cerrado / qué está en spec sin código>`
- **Próximo paso comprometido:** `<lo siguiente, y qué lo bloquea>`
- **Decisiones del usuario pendientes:** `<las que bloquean avanzar>`

---

## §F. Decisiones abstractas vivas

Decisiones tomadas que el trabajo futuro debe respetar (con porqué, para juzgar
casos límite).

- **`<decisión>`** — **Why:** `<razón>` — **Cómo aplica:** `<cuándo entra en juego>`

---

## §G. Tensiones no resueltas

Lo que aún no está decidido. Marcar lo que requiere FIRMA del usuario (no va a spec
ni a código hasta entonces).

- **`<tensión>`** — opciones `<X vs Y>`; bloquea `<qué>`; requiere `<firma del usuario / dato externo>`.

---

## §H. Glosario operacional

Términos propios del proyecto, definidos una vez para no re-derivarlos.

- **`<término>`** — `<definición seca>`
- **`<término>`** — `<...>`

---

## §I. Bitácora de revisiones de la estela

Solo entradas por SALTOS DE ABSTRACCIÓN (no por cada commit). Una estela cambia
poco y a propósito.

| Fecha | Cambio conceptual | Autorizado por |
|---|---|---|
| `<fecha>` | `<qué saltó / qué invariante nació o murió>` | `<usuario>` |

---

### Notas de mantenimiento (borrar al instanciar)

- **Qué va aquí:** tesis, invariantes, distinciones, decisiones durables, tensiones,
  glosario. Cosas que el código NO te puede decir.
- **Qué NO va aquí:** conteos de tests, rutas de archivos, firmas de funciones,
  números de versión volátiles, changelogs ("cambié X a Y"), IDs de tareas/tickets.
  Todo eso es derivable o envejece — vive en la doc técnica o en git.
- **Prueba de cada línea antes de escribirla:** ¿un agente futuro lo descubriría
  leyendo el código o con un grep? Si sí, no va a la estela.
- **Prioridad ante conflicto:** la estela manda en lo ontológico; el código/tests
  reales mandan en lo factual. Si la estela contradice al filesystem, gana el
  filesystem y se corrige la estela.
