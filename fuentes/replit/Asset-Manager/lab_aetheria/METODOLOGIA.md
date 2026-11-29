# METODOLOGÍA — Laboratorio Æth3RÍA

## Manifiesto

```
PRINCIPIO RECTOR:
   Conservar posibilidades hasta que los datos obliguen a colapsarlas.

TRES FRASES-GUÍA:
   "Las demociones no son pérdidas. Son datos sobre el espacio."
   "Las inversiones no son ataques. Son datos sobre el protocolo."
   "Los detours no son ineficiencias. Son cartografía epistémica."

DISTINCIÓN FUNDAMENTAL:
   estructura  ≠  interpretación
   invariante  ≠  dependiente de la cámara (camera-dependent)

NORMA LINGÜÍSTICA:
   Castellano primero + inglés en paréntesis para términos técnicos.
```

---

## Sistema de Sellado (Sealing System)

Un **sello** (seal) representa el estado epistémico de una hipótesis (hypothesis).
Tiene tres niveles vivos y un estado terminal. La promoción se basa en seed y
falsador preregistrado, no en contar verificaciones:

| Nivel | Requisito de promoción | Revisable bajo |
|---|---|---|
| Lápiz tenue | Estado inicial | — |
| Tinta provisional | Seed declarada para una corrida reproducible | Λ |
| Tinta firme | Conserva la seed; falsador preregistrado y no disparado | Ξ |
| Demotado al cementerio | Falsador disparado; se archiva la hipótesis | — |

Una seed declarada no demuestra por sí sola que la corrida se ejecutó ni que la
hipótesis quedó verificada. La aplicación debe conservar evidencia y declarar el
régimen. La API actual comprueba la presencia de seed y falsador, pero no valida
automáticamente la ejecución de la corrida ni la evidencia asociada. Las
clasificaciones A/B/C/D son heurísticas exploratorias y no certificaciones.

---

## Protocolos Operativos

### Π — Prueba de No-Colapso (Non-Collapse Test)

Verifica si un resultado sobrevive al enriquecimiento (enrichment) de firma (signature).
Si colapsa bajo firma enriquecida → la firma básica era una proyección (projection), no una invariante (invariant).

### Σ — Cementerio de Hipótesis (Hypothesis Cemetery)

Las hipótesis demotadas no se borran. Se archivan con:
- Prueba de democión (demotion proof)
- Firma de rescate posible (rescue signature)
- Lección extraída

### Λ — Localización Algebraica (Algebraic Localization)

Mantiene varios representantes (representatives) vivos simultáneamente.
No colapsar a una sola forma canónica (canonical form) antes de tiempo.

### Ξ — Cambio de Objeto (Object Change)

Cada N pruebas, cambiar el objeto estudiado para detectar dependencias ocultas.

---

## Meta-Protocolos Ω

### Ω-META-1: Evaluación

Evalúa un protocolo con el vector de 18 métricas (metrics).
Clasifica: A (mejora clara) / B (mejora parcial) / C (equivalente) / D (coste sin beneficio).

### Ω-META-2: Inversión (Inversion)

Aplica el protocolo inverso y clasifica el resultado:
- **DEGRADA** — la inversión pierde información
- **EQUIVALENTE** — el protocolo no era discriminativo
- **SHARPIZA** — la inversión revela estructura alternativa (un cociente distinto)

### Ω-META-3: Generatividad

¿El protocolo genera otros protocolos? Si sí, es una semilla metodológica.

### Ω-META-4: Recovery

¿Se replicaría el mismo camino con los datos disponibles? Mide la reproducibilidad epistémica.

---

## Vector de 18 Métricas

```
PRIMARIAS (R):
   R1 — robustez (robustness): ¿sobrevive a bases distintas?
   R2 — poder de democión (demotion power): ¿descarta hipótesis falsas?
   R3 — laterales (laterals): ¿genera resultados colaterales?
   R4 — cambio de objeto (object change): ¿aplica fuera del objeto original?
   R5 — reproducibilidad (reproducibility): ¿el encabezado declarado es suficiente?

SECUNDARIAS (S):
   S1 — coste computacional (computational cost)
   S2 — coste cognitivo (cognitive cost)
   S3 — conservación semántica (semantic preservation)

CODIFICACIÓN (P):
   P1 — defectos silenciosos (silent defects): riesgo de error oculto
   P2 — coste de pivotaje (pivot cost): ¿qué cuesta cambiar de protocolo?
   P3 — instrumentación (instrumentation): % del código cubierto
   P4 — vectorización (vectorization): ¿opera sobre conjuntos?

ADICIONALES (M):
   M1 — proyección retroactiva (retroactive projection): ¿pre-declarado o post-hoc?
   M2 — cobertura de ámbito (scope coverage): % del ámbito explorado
   M3 — distancia a la intuición (distance to intuition): iteraciones necesarias

ESPECIALES:
   ISP — índice de sorpresa (surprise index)
   T1  — transferibilidad (transferability): aplicable fuera del dominio
   F   — falsabilidad (falsifiability): ¿tiene falsadores pre-declarados?
```

---

## Norma de Encabezado Declarado

Todo experimento debe comenzar con un encabezado que declare:

1. `TEST_ID` — identificador único
2. `PREGUNTA` — la pregunta de investigación
3. `HIPÓTESIS` — lista de hipótesis activas
4. `FALSADORES` — condiciones que las falsificarían
5. `ÁMBITO` — operadores, bases, dimensión, observador
6. `RIESGOS` — posibles errores silenciosos

Sin encabezado completo, el experimento no puede ser auditado.

---

## Glosario (Glossary)

Ver `src/lab_aetheria/glosario.py` para el mapeo completo castellano → inglés.
