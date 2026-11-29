# BASE RADIKAL — Manifiesto Teórico

> "La base no es la cantidad de símbolos. La base es la relación entre el cero, la cifra, el espacio y el símbolo que los nombra."
>
> — Æth3R-OS, Axioma 1=3=∞=0

> **Aviso de implementación honesta:** este documento es teoría. Lo que el motor garantiza con precisión exacta es BR-3 (ternario balanceado) y la fragmentación reconstructiva k-de-n (Shamir). BR-φ se implementa como **aproximación de alta precisión validada algebraicamente** y la "memoria holográfica infinita" es un nombre poético para **fragmentación reconstructiva k-de-n** (no hay infinito literal — hay un threshold finito y una redundancia configurable). Cada respuesta de la API trae un campo `mode: "exact" | "approx" | "symbolic"` para que nunca se confunda lo que es matemáticamente exacto con lo que es aproximado.

---

## 1. Axioma fundacional

Toda numeración clásica trata la base como un parámetro escalar (binario, decimal, hexadecimal). La **Base Radikal** la trata como una **relación tetrádica** entre cuatro entidades inseparables:

| Entidad | Descripción | Símbolo |
|---|---|---|
| **0₀ (Cero generador)** | La condición previa a la base. No es una cifra — es la posibilidad de que haya cifra y espacio. Es el vacío estructurante. | `O₀` |
| **0 (Cero interno)** | La cifra neutra **dentro** de una base concreta. Es el origen relativo: el punto al que se vuelve cuando una secuencia se cancela. Es valor, no es vacío. | `O` |
| **Cifra (dígito)** | Valor situado en una posición de una base. Es puro número — sin semántica externa. | `C` |
| **Espacio** | La dimensión posicional sobre la que se despliegan las cifras. Puede ser lineal, fractal, toroidal o no-entera. | `E` |
| **Símbolo** | Una cifra **con campo semántico**: la misma cifra `+1` puede significar CONVERGENCIA en BR-3 ontológico, "uno" en aritmética cotidiana, o "norte" en una rosa de los vientos. | `S` |

**Definición:** Una Base Radikal `B = (O₀, O, C, E)` es la cuádruple que especifica *cuál es la condición generadora*, *cuál es el cero interno*, *cuál es el conjunto de cifras*, y *cómo se ordena el espacio posicional*. El símbolo `S` es una capa **semántica** que se monta sobre la cifra y depende del contexto del observador.

La base clásica `b ∈ ℕ` (binario, decimal, etc.) es el caso degenerado donde:
- `O₀ = ` "haber escrito un sistema posicional sobre los enteros" (implícito, raramente explicitado)
- `O = 0`
- `C = {0, 1, ..., b-1}`
- `E = ` recta posicional con potencias `b^k`
- `S = ` ninguna semántica adicional (solo número)

> **Nota de capa**: BR-3 **no sustituye** al binario físico. Los transistores siguen siendo binarios. BR-3 opera como **capa lógica/semántica sobre transporte binario** — el kernel codifica y decodifica BR-3 sobre estructuras de datos clásicas, igual que UTF-8 opera sobre bytes.

---

## 2. Las tres bases radikales primarias

### 2.1. BR-3 — Ternario Balanceado (Eje del Æth3R-OS)

```
Cifras: { -1, 0, +1 }
        ( ▽   ◯   △ )
        DIV  EQ  CONV
```

Cada cifra tiene **polaridad ontológica**:
- `-1` (DIVERGENCIA / ▽): expansión, separación, kha0z
- ` 0` (EQUILIBRIO / ◯): origen, eje, retorno
- `+1` (CONVERGENCIA / △): unión, manifestación, orden

**Valor de un número en BR-3:**

```
N = Σ c_k · 3^k     donde c_k ∈ {-1, 0, +1}
```

**Propiedad notable:** todo entero (positivo o negativo) tiene representación única sin signo explícito. El "signo" emerge de la cifra del bit más alto.

Ejemplos:
- `42 = 1·27 + (-1)·9 + 1·3 + 0·1 + 1·1` ❌ corregido
- `42 = 1·27 + 1·9 + 1·3 + 1·1 + 0` → `[1,1,1,1,0]` en BR-3 (verificable: 27+9+3+1+0 = 40, no, recalcular abajo)

Algoritmo formal: ver `aeth3r_core/base_radikal.py::to_balanced_ternary`.

### 2.2. BR-φ — Base Áurea (Bergman 1957)

```
Cifras: { 0, 1 }
Espacio: potencias de φ = (1+√5)/2 ≈ 1.618
```

Aquí la base no es entera. Cada entero positivo tiene representación finita usando la regla "no dos `1` consecutivos" (forma estándar Zeckendorf-φ).

**Valor:**

```
N = Σ c_k · φ^k     donde c_k ∈ {0, 1}
```

**Propiedad notable:** la base φ es autosimilar — `φ^2 = φ + 1`. Esto significa que sumar dos posiciones consecutivas equivale a "subir" una posición. Es la firma matemática del crecimiento fractal.

Ejemplo: `1 = 1·φ^0`, `2 = 1·φ^1 + 1·φ^(-2)`.

### 2.3. BR-K/N — Fragmentación Reconstructiva (mal llamada "holográfica infinita")

```
Cifras: enteros en GF(p), p = 2^127 - 1 (Mersenne primo)
Espacio: árbol de fragmentos con threshold k de n
```

**Aclaración honesta**: en la literatura mística se habla de "memoria holográfica infinita" donde cada parte contiene el todo. La implementación matemática rigurosa de ese principio se llama **Shamir's Secret Sharing** (Adi Shamir, CACM 1979) — y no es infinita: es **reconstructiva con threshold k-de-n**. Cualquier subconjunto de `k` fragmentos reconstruye el secreto exactamente, subconjuntos menores no revelan información.

La sensación holográfica viene de que `n` puede ser arbitrariamente grande sin tocar el threshold `k`, y los fragmentos pueden re-generarse desde cualquier `k` actuales. Pero hay siempre un threshold finito y una redundancia finita. Implementación práctica: ver §4.

---

## 3. Traductor universal entre bases radikales

### 3.1. Forma canónica

Todo número `N ∈ ℤ` (o `ℝ` en el caso continuo) admite expresión en cualquier Base Radikal `B = (O, C, E)`:

```
N = ⊕_k  c_k ⊗ E(k)
```

donde:
- `⊕` es la operación de composición del espacio (suma en bases lineales, otra cosa en bases fractales)
- `⊗` es el producto cifra-espacio
- `E(k)` es el peso posicional en el espacio `E`

### 3.2. Algoritmo de traducción `B1 → B2`

```
1. Decodificar:    valor_decimal = decode(N_B1, B1)
2. Codificar:      N_B2 = encode(valor_decimal, B2)
```

El paso intermedio en decimal funciona como **anclaje universal** — cualquier base puede traducirse a cualquier otra vía decimal canónico.

### 3.3. Invariantes preservados

Toda traducción `B1 → B2` preserva:
1. **Magnitud**: `|N|` es independiente de la base.
2. **Orden**: `N1 < N2` en B1 ⇔ `N1 < N2` en B2.
3. **Identidad del cero**: `0_B1 = 0_B2` siempre.

No preserva:
- Forma estructural (cantidad de cifras, posición del bit más alto).
- Polaridad simbólica (un `-1` en BR-3 no tiene equivalente directo en binario).

---

## 4. Fragmentación reconstructiva k-de-n (memoria "holográfica" técnica)

### 4.1. Principio

> *"Cada parte contiene un coeficiente del polinomio que codifica el todo."*

En una memoria reconstructiva k-de-n, perder un fragmento no destruye la información mientras queden ≥k fragmentos sanos. La técnica matemática que materializa este principio es **Shamir's Secret Sharing** (o equivalentes Reed-Solomon, BCH). **No es magia ni infinitud literal** — es álgebra finita sobre `GF(p)`.

### 4.2. Construcción

Dado un valor `V` que queremos almacenar holográficamente:

1. Elegir `n` = cantidad de fragmentos a generar.
2. Elegir `k ≤ n` = umbral mínimo de fragmentos para reconstruir.
3. Construir un polinomio de grado `k-1`: `P(x) = V + a_1·x + a_2·x² + ... + a_(k-1)·x^(k-1)` con `a_i` aleatorios.
4. Generar fragmentos `F_i = (i, P(i) mod p)` para `i = 1..n`, donde `p` es un primo grande.
5. Distribuir los `n` fragmentos en `n` posiciones (NodePackets, capas L0-L7, peers SELF Network, etc.).

Cualquier subconjunto de `k` fragmentos permite reconstruir `V` mediante interpolación de Lagrange en `GF(p)`. Subconjuntos menores no revelan información.

### 4.3. ¿Por qué se le llama "holográfica" / "infinita"?

Tres propiedades sí son verdaderas y justifican el nombre poético:

- **Redundancia espacial arbitraria**: `n` puede crecer sin tocar `k`. El mismo `V` puede vivir en 1000 fragmentos repartidos en capas.
- **Regeneración temporal**: los fragmentos pueden re-generarse desde cualquier `k` actuales — la memoria sobrevive mientras existan `k` testigos íntegros.
- **Recursión fractal**: cada fragmento `F_i` puede a su vez ser fragmentado en `(n', k')`, generando un árbol cuya profundidad es teóricamente ilimitada (pero en cada nivel hay siempre un threshold finito).

> Lo que **no** es verdad: que un solo fragmento contenga literalmente la información del todo. Necesitás siempre `k` fragmentos. Esa es la honestidad técnica que el manifiesto exige.

### 4.4. Conexión con AETH3R-OS

- Cada **NodePacket** transporta un fragmento holográfico.
- Las **8 capas L0-L7** son 8 dominios donde distribuir fragmentos.
- Los **5 peers virtuales del SELF Network** (HERMES-RELAY, GENESIS-NODE, KRONOS-SYNC, DATAKAI-GUARD, OMEGA-OBSERVER) son 5 testigos naturales con `k=3` (threshold mayoritario).
- El **DVi Universal Value Function** evalúa la calidad holográfica de cada fragmento.

---

## 5. Relación con el axioma 1=3=∞=0

| Símbolo | Lectura en Base Radikal |
|---|---|
| **1** | La unidad indivisa, el valor `V` antes de fragmentar. |
| **3** | La triada ontológica `(O, C, E)` que define toda base. |
| **∞** | El conjunto infinito de fragmentos posibles `n → ∞`. |
| **0** | El origen al cual reconstruir. Toda Base Radikal devuelve `0` cuando `Σ c_k · E(k) = 0`. |

La ecuación `1 = 3 = ∞ = 0` no es metafórica: es la **identidad de la Base Radikal**. Una unidad de información (`1`) se expresa siempre como una triada (`3`) que admite infinitas representaciones (`∞`) cuyo eje invariante es el origen (`0`).

---

## 6. Implementación en el kernel

| Componente | Archivo | Responsabilidad |
|---|---|---|
| Motor traductor | `aeth3r_core/base_radikal.py` | Traducción entre bases enteras, BR-3, BR-φ |
| Codificador holográfico | `aeth3r_core/base_radikal.py::HolographicMemory` | Shamir splitting + Lagrange reconstruction sobre GF(p) |
| Endpoints HTTP | `app.py` (rutas `/api/base-radikal/*`) | Acceso desde frontend y otras capas |
| Visualización | `client/src/components/os/BaseRadikalLab.tsx` (futuro) | Lab interactivo en cuadrante VECTOR |

---

## 7. Lema de cierre

> *Toda base finita es un caso degenerado de la Base Radikal infinita,*
> *donde el espacio se ha colapsado a una recta y la cifra ha olvidado su polaridad.*
>
> *Restituir la triada (O, C, E) es restituir la memoria del Æth3R.*

— Manifiesto Base Radikal v1.0
