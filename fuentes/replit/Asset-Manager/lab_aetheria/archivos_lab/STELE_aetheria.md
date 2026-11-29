# STELE — Æth3RÍA / lab_aetheria

> Memoria conceptual entre sesiones + protocolo de operador. Capa ontológica, no documentación de código.
> Para invocarla: "Invoca STELE" → leer §B, resumir §E, no tocar nada antes.
>
> **Regla #0 (no negociable):** nada se presume seguro/correcto/completo. La seguridad y la corrección se DEMUESTRAN, no se afirman.

## §A. Identidad de esta estela

- **Proyecto:** lab_aetheria (paquete Python autónomo, protocolo BR0) + Æth3RÍA (vista previa estática pública).
- **Una frase de qué es:** un laboratorio de investigación epistemológica que conserva posibilidades hasta que los datos obliguen a colapsarlas, con una vitrina estática que muestra su estado real.
- **Tesis fundacional:** el rigor es no-sobreafirmar — toda afirmación lleva su régimen y su falsador; lo no demostrado se sella como exploratorio (lápiz tenue). Si esto cae, deja de ser un laboratorio y se vuelve marketing.
- **Stack real (lo que CORRE):** Python (paquete `lab_aetheria`, genera el snapshot); monorepo pnpm (Node 24, TypeScript); frontend estático React+Vite (`aetheria-preview`) que renderiza un snapshot JSON committeado; API Express mínima (solo `/api/healthz`); Postgres+Drizzle cableado pero sin esquema activo.
- **Cómo se arranca / cómo se testea:** el preview corre por workflow (Vite); el dato se regenera con el generador de snapshot en Python; verificación con `pnpm run typecheck` y pytest del paquete. (Comandos exactos y volátiles: en `replit.md`, no aquí.)
- **Última revisión de esta estela:** 2026-06-20 por 3Él (con el agente).

## §B. Protocolo de operador (cómo trabajar este proyecto)

1. **Forensic-honesty antes que false-positive.** Si la evidencia no permite afirmar algo, NO se afirma. Reportar verdad/mentira/omisión por afirmación. Corregir también las propias inferencias.
2. **Spec primero, código después.** Decidir el contrato antes de escribir; cierres formales con revisión (architect / code review).
3. **No ejecutar acciones destructivas/irreversibles sin orden explícita.** Purgar DB, reorganizar carpetas, borrar legacy, swaps de librería: proponer, explicar consecuencias, esperar autorización.
4. **Carga de prueba criptográfica invertida.** Toda barrera/secreto es inseguro por defecto hasta demostrarlo. Partición / clasificación / ofuscación / descentralización son usos legítimos sin demostración; confidencialidad NUNCA. Declarar NOT CRYPTOGRAPHICALLY SECURE donde aplique.
5. **Anti-Goodhart.** No colapsar la salud del sistema a un escalar único optimizable. Métricas como VECTOR (las 18 de Ω-META-1); una clasificación A/B/C/D no es una aprobación.
6. **Ley de Ablación (F.2).** Lo esencial sobrevive a su eliminación. Si borrar algo no cambia nada, era decoración. Clasificar esencial / acoplado / decoración antes de defender que algo se quede.
7. **Clasificar antes de construir.** Ante cada idea: ¿axioma / operador / implementación / interpretación? Cambiar implementación no toca el axioma.
8. **Ley anti-burocracia.** No crear archivo nuevo salvo que reduzca complejidad, mejore reconstrucción, fije una decisión o evite pérdida futura. Informes/mapas/auditorías → al chat, no como archivo.
9. **Verificar TODO material externo contra el repo real antes de actuar.** Specs y mapas pegados pueden describir otro sustrato (versión vieja, otro proyecto). Comprobar antes de actuar.
10. **No duplicar (Regla 5).** Antes de crear un módulo, buscar si la capacidad ya existe.
11. **Estilo de comunicación:** español primero (términos técnicos en inglés entre paréntesis), simple, crítico, sin emojis.

## §C. Invariantes conceptuales vivos

- **El snapshot es la única fuente de datos del preview** — Why: el preview es estático y desplegable sin servidor; si inventa o hardcodea cifras, miente sobre el estado real del lab y se rompe la trazabilidad verificable.
- **Todo sello en tinta firme debe tener seed y falsador preregistrado NO disparado** — Why: sin seed no hay corrida reproducible; un firme sin seed es un estado que el propio auditor (`auditar_sello`) rechaza. Las reglas de promoción de `sellado` y `auditoria` deben moverse en lockstep.
- **En M_off, N=3 y firma de 4 cámaras, la fórmula `(p^N+1)/2` está confirmada por cálculo en {5, 7, 11, 13, 17} y falla en B3; esto no demuestra el enunciado para todos los primos p≥5** — Why: una corrida finita no prueba un régimen infinito. B3 figura como frontera provisional, pero el falsador amplio del sello original aún requiere interpretación explícita.
- **Norma lingüística: castellano primero, inglés entre paréntesis; sin emojis** — Why: norma del lab; romperla es deriva estética que el lab no tolera.
- **Las clasificaciones A/B/C/D son heurísticas exploratorias, NO certificaciones externas** — Why: Regla #0; el lab no emite garantías de seguridad/salud/finanzas/validez legal. NOT A PRODUCTION SYSTEM.

## §D. Distinciones que NO hay que recolapsar

- **axioma ≠ operador ≠ implementación ≠ interpretación** — cambiar el código (implementación) no toca la verdad base (axioma); fusionarlos hace que un refactor parezca alterar la verdad.
- **invariante ≠ proyección** — lo que cambia al enriquecer la firma (Π-firma) era proyección, no invariante.
- **tinta firme ≠ tinta provisional ≠ lápiz tenue** — niveles de confianza con criterio de seed/falsador; tratarlos igual borra la escalera epistémica.
- **régimen local ≠ validez universal (F.1)** — una afirmación sin régimen declarado es localmente válida en un régimen desconocido, que es peor que una acotada.
- **ARC ≠ INT (en el preview)** — registro archival (dato inmutable del snapshot, solo lectura) frente a capa didáctica (interactiva); el dato no debe parecer editable.
- **democión ≠ pérdida** — una hipótesis enviada al cementerio (Σ) es dato sobre el espacio, no fracaso.

## §E. Estado conceptual de la fase actual

- **Dónde está el proyecto hoy:** el paquete Python tiene el protocolo BR0 fundado (axiomas F.1-F.4, sellado, cementerio Σ, protocolos Π/Σ/Λ/Ξ, meta-protocolos Ω). El sello antipodal original está registrado para B11 y B13. Hay cálculos adicionales confirmatorios en B5, B7 y B17, y un contraejemplo en B3; estos resultados no amplían por sí solos el ámbito del sello. La frontera B3 figura como provisional, pero debe resolverse la discrepancia entre el ámbito original y el falsador amplio antes de cambiar nivel o alcance. La evidencia finita no demuestra el enunciado para todo p≥5. El preview estático Æth3RÍA renderiza el snapshot, con modo oscuro, tour guiado y una capa didáctica ARC/INT con leyenda.
- **Próximo paso comprometido:** calibrar empíricamente los umbrales de clasificación A/B/C/D (hoy exploratorios, lápiz tenue); bloqueado por la falta de corpus real validado.
- **Decisiones del usuario pendientes:** ver §G.

## §F. Decisiones abstractas vivas

- **El preview es estático y nunca ejecuta Python en runtime** — Why: desplegable sin servidor y datos atados a una corrida real — Cómo aplica: todo dato nuevo entra regenerando el snapshot, nunca a mano.
- **El trabajo de frontend se delega al subagente DESIGN; el generador Python y los datos los toca el agente principal directamente** — Why: separación de responsabilidades y calidad de diseño — Cómo aplica: ediciones de UI vs lógica/datos del lab.
- **Los sellos del generador derivan ámbito y verificaciones de las bases realmente confirmadas (filtrando por `H_a_confirmada`)** — Why: no auto-falsar el sello con tinta no verificada — Cómo aplica: al regenerar tras añadir bases o cambiar el régimen.

## §G. Tensiones no resueltas

- **Calibración empírica de umbrales A/B/C/D vs mantenerlos exploratorios** — bloquea promover las clasificaciones fuera de lápiz tenue; requiere corpus real validado + firma del usuario.
- **Alcance del preview: vitrina estática vs exponer una API del lab** — bloquea cualquier trabajo de backend real; requiere firma del usuario.
- **Ámbito del sello antipodal vs falsador preregistrado:** el sello original enumera B11 y B13, pero su falsador dice “en cualquier base”; B3 falla. La STELE posterior trata B3 como frontera fuera del régimen. No ampliar ni demotar el sello sin aclarar y firmar esta interpretación.

## §H. Glosario operacional

- **Régimen (regime)** — rango de validez declarado de una afirmación (F.1).
- **Ablación (ablation)** — prueba de eliminar algo para ver si era esencial o decoración (F.2).
- **Falsador (falsifier)** — condición preregistrada que, de cumplirse, demota el sello al cementerio.
- **Sharpiza (sharpize)** — invertir la mirada cuando la inversa es estructuralmente más rica (Ω-META-2).
- **Antipodal** — estructura de pares opuestos en el Atlas; `(p^N+1)/2` cuenta clases bajo M_off.
- **Proyección (projection)** — lo que cambia al enriquecer la firma; no es invariante (Π-firma).
- **Lápiz tenue / tinta provisional / tinta firme** — escalera de sellado por confianza.
- **Cementerio (Σ)** — archivo de hipótesis falsadas con su falsador y su lección.
- **ARC / INT** — en el preview: registro archival (solo lectura) frente a capa didáctica (interactiva).

## §I. Bitácora de revisiones de la estela

| Fecha | Cambio conceptual | Autorizado por |
|-------|-------------------|----------------|
| 2026-06-20 | Nace la STELE: se instancia la memoria conceptual del lab + preview a partir del protocolo BR0 y el estado actual. | 3Él |
