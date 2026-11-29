# METODOLOGÍA — Protocolos y meta-protocolos activos

## Protocolos operativos

- **Π (No-Colapso):** dadas N≥2 posibilidades y un criterio de discriminación,
  evalúa cuáles sobreviven. Conserva las vivas (F.3); colapso solo cuando una sobrevive.
  - **Π-firma:** instancia de Π — ¿el resultado sobrevive al enriquecimiento de firma?
    Si cambia, era proyección (projection), no invariante (invariant).
- **Σ (Cementerio):** archiva hipótesis falsadas con su falsador. `revisar_bajo_firma_nueva`
  compara por solape léxico real y ordena por relevancia.
- **Λ (Localización de régimen):** acota una afirmación a cotas numéricas de validez a
  partir de observaciones (valor, ¿válida?).
- **Ξ (Cambio de objeto):** cuando la pregunta central cambia, abre un proyecto sucesor
  con acta de herencia.

## Meta-protocolos

- **Ω-META-1:** evalúa un protocolo a partir de un VectorMetricas (18 métricas [0,1]) ya
  poblado; clasifica A/B/C/D. No fabrica el vector.
- **Ω-META-2:** inversión — compara riqueza estructural (entropía de Shannon + nº de
  tamaños distintos). Sharpiza si la inversa es más rica.
- **Ω-META-3:** generatividad — ¿el protocolo sugirió protocolos derivados?
- **Ω-META-4:** recuperabilidad — ¿se recorrería el mismo camino con los datos?
- **Ω-META-5:** auditoría de compresión — qué se conservó, desapareció y se agregó
  (proyección retroactiva) al comprimir el corpus en informe.

## Composiciones típicas

1. Encabezado declarado → corrida con seed → Π-firma → sello.
2. Falsación → Σ.archivar → Ω-META-5 sobre el corpus.
3. Afirmación que falla globalmente → Λ → régimen acotado.
4. Pregunta cambió de objeto → Ξ → proyecto sucesor.
