# Aplicar la Metodología Æth3RÍA a la Escritura (Writing)

## Principio rector en escritura

**Conservar posibilidades hasta que el lector obligue a colapsarlas.**

El error más común en la escritura no es la ambigüedad: es la *falsa precisión*.
Colapsar el sentido de una frase antes de tiempo cierra interpretaciones
que el lector podría haber activado.

---

## Protocolos aplicados a texto

### Π — Prueba de No-Colapso aplicada a un párrafo

**Firma básica:** una lectura rápida (primera impresión).
**Firma enriquecida:** lectura lenta con atención a cada palabra.

Si el significado cambia entre firma básica y enriquecida, el párrafo
tenía información que la lectura rápida colapsaba.

**Cómo aplicarlo:**
1. Escribe el párrafo.
2. Léelo rápido y anota qué entendiste.
3. Léelo lento y anota qué entendiste.
4. Si difieren → el texto era proyección, no invariante.
5. Decide: ¿quieres la ambigüedad? Si no, reescribe con la firma enriquecida como objetivo.

---

### Σ — Cementerio de Hipótesis: versiones descartadas

No borres las versiones anteriores de un texto. Archívalas con:
- Por qué se descartó esta versión.
- Qué lección ofrece.
- En qué contexto podría resucitar.

```markdown
## [D001] Versión original del párrafo de apertura

"El silencio es la única respuesta honesta."

**Descartada porque:** demasiado categórica, colapsaba la ambigüedad productiva.
**Lección:** las frases universales cierran el espacio antes de tiempo.
**Posible rescate:** en un ensayo argumentativo explícito, sería apropiada.
```

---

### Λ — Localización Algebraica: múltiples registros vivos

Mantén el mismo fragmento en varias voces simultáneamente:
- Voz formal
- Voz coloquial
- Voz poética

No colapses a una voz final hasta que el contexto de publicación lo exija.

---

### Ξ — Cambio de Objeto: cambiar el punto de vista

Cada N párrafos, escribe desde un punto de vista distinto:
- Del personaje opuesto
- Del lector más escéptico
- Del tiempo futuro mirando hacia atrás

Esto revela dependencias ocultas en el argumento.

---

## Sellado aplicado a hipótesis narrativas

```python
from lab_aetheria.ambito import Ambito
from lab_aetheria.sellado import Sello, NivelSellado

ambito_narrativo = Ambito(
    operadores=["punto_de_vista_1p", "punto_de_vista_3p"],
    bases=[1],   # un solo texto
    dimension=1,
    resolucion="revisión editorial",
    fuera_de_ambito=["géneros distintos al ensayo"],
)

sello = Sello(
    id="S-narrativa-01",
    enunciado="El narrador en primera persona es más efectivo para este ensayo",
    nivel=NivelSellado.LAPIZ_TENUE,
    ambito=ambito_narrativo,
    verificaciones=["lectura rápida: sí", "lectura a voz alta: sí"],
    falsador_pre_declarado="lectores beta encuentran la voz distante o poco confiable",
)
```

---

## Los tres frases en la escritura

> "Las demociones no son pérdidas. Son datos sobre el espacio."

Una versión descartada te dice qué no funciona en este contexto — 
eso es información sobre el espacio de posibilidades del texto.

> "Las inversiones no son ataques. Son datos sobre el protocolo."

Reescribir desde el punto de vista opuesto no destruye el argumento:
revela qué partes son invariantes y cuáles eran proyecciones de cámara.

> "Los detours no son ineficiencias. Son cartografía epistémica."

Los desvíos de escritura — los capítulos que no acabaron en el libro,
los personajes que se convirtieron en otros — son el mapa del terreno
que el texto final no muestra, pero que lo sostiene.
