"""
BASE RADIKAL — Motor traductor entre bases + memoria holográfica infinita.

Implementa la teoría descrita en docs/BASE_RADIKAL.md:
- Traducción universal entre bases enteras (2..36)
- Ternario balanceado BR-3 con cifras {-1, 0, +1}
- Base áurea BR-φ (Bergman) para enteros positivos
- Memoria holográfica vía Shamir's Secret Sharing sobre GF(p)

Referencias:
- Knuth, "The Art of Computer Programming", vol. 2, §4.1 (balanced ternary)
- Bergman 1957 — "A Number System with an Irrational Base" (base φ)
- Shamir 1979 — "How to Share a Secret" (CACM)
"""

from __future__ import annotations
import math
import secrets
from typing import List, Tuple, Dict, Union, Optional
from dataclasses import dataclass, field

try:
    import mpmath
    mpmath.mp.dps = 80
    PHI_MP = (1 + mpmath.sqrt(5)) / 2
    _HAS_MPMATH = True
except ImportError:
    _HAS_MPMATH = False
    PHI_MP = None

PHI = (1 + math.sqrt(5)) / 2

SHAMIR_PRIME = (1 << 127) - 1
"""4° primo de Mersenne (M_127). Probado primo por Édouard Lucas en 1876.
Suficiente para secretos de hasta 126 bits (≈ 15 bytes UTF-8 por chunk).
Para secretos mayores se usa chunking en `HolographicMemory.encode_text`."""

DIGIT_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


class BaseRadikalError(Exception):
    """Error en operación de Base Radikal."""


@dataclass
class RadikalNumber:
    """Representación canónica de un número en una Base Radikal.

    `digits` son las cifras de la parte ENTERA (LSB-first).
    `frac_digits` son las cifras de la parte FRACCIONARIA (LSB-first, exponentes negativos).
    Solo BR-φ usa `frac_digits` para enteros que requieren posiciones < 0.
    `mode` indica si la representación es matemáticamente exacta o aproximada."""
    digits: List[Union[int, float]]
    base_label: str
    decimal_value: int
    sign: int = 1
    frac_digits: List[int] = field(default_factory=list)
    mode: str = "exact"  # "exact" | "approx" | "symbolic"

    def to_string(self) -> str:
        if self.base_label == "BR-3":
            mapping = {-1: "T", 0: "0", 1: "1"}
            return "".join(mapping[d] for d in reversed(self.digits)) or "0"
        if self.base_label.startswith("BR-PHI"):
            int_part = "".join(str(d) for d in reversed(self.digits)) or "0"
            if self.frac_digits:
                frac_part = "".join(str(d) for d in self.frac_digits)
                return f"{int_part}.{frac_part}"
            return int_part
        try:
            base_int = int(self.base_label)
            if 2 <= base_int <= 36:
                s = "".join(DIGIT_ALPHABET[d] for d in reversed(self.digits)) or "0"
                return ("-" + s) if self.sign < 0 else s
        except ValueError:
            pass
        return str(self.digits)


def fib_kk(k: int) -> Tuple[int, int]:
    """Devuelve (F_(k-1), F_k) para cualquier entero k.
    Identidad: F_(-n) = (-1)^(n+1) · F_n. Implementado iterativamente sin recursión.

    Útil para reconstrucción ALGEBRAICAMENTE EXACTA de BR-φ:
    φ^k = F_(k-1) + F_k · φ para todo k ∈ ℤ."""
    if k == 0:
        return (1, 0)
    f_km1, f_k = 1, 0  # arrancamos en (F_-1, F_0)
    if k > 0:
        for _ in range(k):
            f_km1, f_k = f_k, f_km1 + f_k
    else:
        for _ in range(-k):
            f_km1, f_k = f_k - f_km1, f_km1
    return (f_km1, f_k)


def reconstruct_phi_exact(int_digits: List[int], frac_digits: Optional[List[int]] = None) -> Tuple[int, int]:
    """Reconstruye exactamente el valor BR-φ como (A, B) tal que valor = A + B·φ.
    Como {1, φ} son ℚ-linealmente independientes, un entero N tiene representación
    BR-φ exacta SII reconstruct devuelve (N, 0). Esto es la prueba algebraica
    definitiva de exactitud, sin floats."""
    A, B = 0, 0
    for k, d in enumerate(int_digits):
        if d:
            a, b = fib_kk(k)
            A += d * a
            B += d * b
    if frac_digits:
        for k, d in enumerate(frac_digits):
            if d:
                a, b = fib_kk(-(k + 1))
                A += d * a
                B += d * b
    return A, B


def to_balanced_ternary(n: int) -> List[int]:
    """Convierte entero a ternario balanceado. Devuelve cifras LSB-first.
    Cifras ∈ {-1, 0, +1}. El signo emerge de la cifra más alta, no se separa."""
    if n == 0:
        return [0]
    digits: List[int] = []
    val = n
    while val != 0:
        r = val % 3
        val //= 3
        if r == 2:
            r = -1
            val += 1
        digits.append(r)
    return digits


def from_balanced_ternary(digits: List[int]) -> int:
    """Reconstruye entero desde cifras BR-3 (LSB-first)."""
    return sum(d * (3 ** k) for k, d in enumerate(digits))


def to_base_int(n: int, base: int) -> Tuple[List[int], int]:
    """Entero a base estándar (2..36). Devuelve (digits LSB-first, sign)."""
    if not (2 <= base <= 36):
        raise BaseRadikalError(f"Base entera debe estar en [2, 36], recibido {base}")
    if n == 0:
        return [0], 1
    sign = -1 if n < 0 else 1
    val = abs(n)
    digits: List[int] = []
    while val > 0:
        digits.append(val % base)
        val //= base
    return digits, sign


def from_base_int(digits: List[int], base: int, sign: int = 1) -> int:
    if not (2 <= base <= 36):
        raise BaseRadikalError(f"Base entera debe estar en [2, 36], recibido {base}")
    val = sum(d * (base ** k) for k, d in enumerate(digits))
    return sign * val


def to_base_phi(n: int) -> List[int]:
    """Entero positivo a base áurea BR-φ usando algoritmo greedy.
    Devuelve cifras LSB-first ∈ {0, 1}.

    Soporta exponentes negativos: el primer índice de digits es φ^min_exp.
    Para uso interno, devolvemos solo los exponentes ≥ 0 truncados con
    precisión finita (las representaciones exactas de algunos enteros en BR-φ
    requieren cifras en exponentes negativos: ej. 2 = 10.01_φ).

    Esta versión devuelve la parte entera (exponentes ≥ 0). Para reversibilidad
    exacta usar `to_base_phi_exact` que retorna también la parte fraccionaria."""
    if n < 0:
        raise BaseRadikalError("BR-φ no soporta negativos en esta versión")
    if n == 0:
        return [0]
    integer_part, _ = to_base_phi_exact(n)
    return integer_part


def to_base_phi_exact(n: int, max_neg_exp: int = 80) -> Tuple[List[int], List[int]]:
    """Retorna (cifras_enteras_LSB_first, cifras_fraccionarias_LSB_first).
    cifras_fraccionarias[i] corresponde a φ^(-i-1).

    Usa `mpmath` con 80 dígitos decimales si está disponible para minimizar
    errores de redondeo de IEEE-754. Tras codificar, la función llamadora
    `BaseRadikal.encode` valida el round-trip y lanza si no es exacto."""
    if n == 0:
        return [0], []
    if n < 0:
        raise BaseRadikalError("BR-φ no soporta enteros negativos en esta versión")

    if _HAS_MPMATH:
        phi = PHI_MP
        eps = mpmath.mpf("1e-60")
        remaining = mpmath.mpf(n)
        max_exp = int(mpmath.ceil(mpmath.log(n + 1) / mpmath.log(phi))) + 2
    else:
        phi = PHI
        eps = 1e-12
        remaining = float(n)
        max_exp = max(1, int(math.ceil(math.log(n + 1) / math.log(PHI))) + 2)

    int_digits = [0] * (max_exp + 1)
    frac_digits = [0] * max_neg_exp

    for k in range(max_exp, -1, -1):
        weight = phi ** k
        if weight <= remaining + eps:
            int_digits[k] = 1
            remaining -= weight

    for k in range(1, max_neg_exp + 1):
        weight = phi ** (-k)
        if weight <= remaining + eps:
            frac_digits[k - 1] = 1
            remaining -= weight
        if remaining < eps:
            break

    while len(int_digits) > 1 and int_digits[-1] == 0:
        int_digits.pop()
    while frac_digits and frac_digits[-1] == 0:
        frac_digits.pop()

    return int_digits, frac_digits


def from_base_phi_exact(int_digits: List[int], frac_digits: Optional[List[int]] = None) -> float:
    """Reconstruye valor (real) desde cifras BR-φ enteras + fraccionarias.
    Usa mpmath si está disponible para alta precisión."""
    if _HAS_MPMATH:
        phi = PHI_MP
        val = mpmath.mpf(0)
        for k, d in enumerate(int_digits):
            if d:
                val += d * (phi ** k)
        if frac_digits:
            for k, d in enumerate(frac_digits):
                if d:
                    val += d * (phi ** (-(k + 1)))
        return float(val)
    val = sum(d * (PHI ** k) for k, d in enumerate(int_digits))
    if frac_digits:
        val += sum(d * (PHI ** (-(k + 1))) for k, d in enumerate(frac_digits))
    return val


class BaseRadikal:
    """Traductor universal entre Bases Radikales.

    Bases soportadas (etiquetas):
    - "2".."36" → bases enteras estándar
    - "BR-3"   → ternario balanceado {-1, 0, +1}
    - "BR-PHI" → base áurea (solo enteros positivos en esta versión)
    """

    SUPPORTED = {"BR-3", "BR-PHI"}

    @staticmethod
    def _normalize(label: Union[str, int]) -> str:
        if isinstance(label, int):
            return str(label)
        s = str(label).strip().upper()
        if s in {"PHI", "Φ", "BR-Φ"}:
            return "BR-PHI"
        if s in {"BAL3", "TERNARIO", "BALANCED3"}:
            return "BR-3"
        return s

    @classmethod
    def encode(cls, value: int, base: Union[str, int]) -> RadikalNumber:
        """Codifica un entero decimal a la base destino."""
        label = cls._normalize(base)
        if label == "BR-3":
            digits = to_balanced_ternary(value)
            return RadikalNumber(
                digits=digits, base_label="BR-3", decimal_value=value, sign=1, mode="exact"
            )
        if label == "BR-PHI":
            int_digits, frac_digits = to_base_phi_exact(value)
            # Validación ALGEBRAICAMENTE EXACTA: A + B·φ debe ser exactamente (value, 0).
            A, B = reconstruct_phi_exact(int_digits, frac_digits)
            if A != value or B != 0:
                raise BaseRadikalError(
                    f"BR-φ round-trip algebraico falló para n={value}: "
                    f"reconstruido como ({A} + {B}·φ), esperado ({value} + 0·φ). "
                    f"int_digits={int_digits} frac_digits={frac_digits}"
                )
            return RadikalNumber(
                digits=int_digits,
                frac_digits=frac_digits,
                base_label="BR-PHI",
                decimal_value=value,
                sign=1,
                mode="exact",  # validado algebraicamente sobre ℤ[φ]
            )
        try:
            base_int = int(label)
        except ValueError as e:
            raise BaseRadikalError(f"Base no soportada: {label}") from e
        digits, sign = to_base_int(value, base_int)
        return RadikalNumber(digits=digits, base_label=str(base_int), decimal_value=value, sign=sign)

    @classmethod
    def decode(cls, digits: List[Union[int, float]], base: Union[str, int],
               sign: int = 1, frac_digits: Optional[List[int]] = None) -> int:
        """Decodifica cifras (LSB-first) a entero decimal.

        Para BR-φ se usa reconstrucción algebraicamente exacta sobre ℤ[φ]:
        si el resultado A + B·φ no tiene B==0, lanza BaseRadikalError."""
        label = cls._normalize(base)
        if label == "BR-3":
            return from_balanced_ternary([int(d) for d in digits])
        if label.startswith("BR-PHI"):
            ints = [int(d) for d in digits]
            frac = [int(d) for d in frac_digits] if frac_digits else []
            A, B = reconstruct_phi_exact(ints, frac)
            if B != 0:
                raise BaseRadikalError(
                    f"BR-φ no representa un entero: {A} + {B}·φ (B≠0)"
                )
            return A
        try:
            base_int = int(label)
        except ValueError as e:
            raise BaseRadikalError(f"Base no soportada: {label}") from e
        return from_base_int([int(d) for d in digits], base_int, sign)

    @classmethod
    def translate(cls, value: Union[int, str, List[int]],
                  from_base: Union[str, int],
                  to_base: Union[str, int]) -> Dict:
        """Traduce un valor entre dos bases radikales.

        `value` puede ser:
        - int decimal directo (cuando from_base="10" o se infiere)
        - str con dígitos en la base de origen (ej "1T01" para BR-3, "FF" para 16)
        - list de cifras LSB-first

        Retorna dict con la representación origen, decimal canónico, y destino.
        """
        from_label = cls._normalize(from_base)
        to_label = cls._normalize(to_base)

        decimal_value = cls._to_decimal(value, from_label)
        rn_dest = cls.encode(decimal_value, to_label)
        rn_src = cls.encode(decimal_value, from_label)

        warnings: List[str] = []
        # mode global: el más débil de origen y destino
        modes = {rn_src.mode, rn_dest.mode}
        if "approx" in modes:
            mode = "approx"
        elif "symbolic" in modes:
            mode = "symbolic"
        else:
            mode = "exact"

        if to_label == "BR-PHI" and rn_dest.frac_digits:
            warnings.append(
                f"BR-φ usa {len(rn_dest.frac_digits)} cifras fraccionarias para "
                f"representar {decimal_value} exactamente (forma INT.FRAC)."
            )

        result = {
            "decimal": decimal_value,
            "from": {
                "base": from_label,
                "digits": rn_src.digits,
                "frac_digits": rn_src.frac_digits,
                "string": rn_src.to_string(),
            },
            "to": {
                "base": to_label,
                "digits": rn_dest.digits,
                "frac_digits": rn_dest.frac_digits,
                "string": rn_dest.to_string(),
            },
            "mode": mode,
            "warnings": warnings,
            "axiom": "1=3=∞=0",
        }
        return result

    @classmethod
    def _to_decimal(cls, value: Union[int, str, List], from_label: str) -> int:
        if isinstance(value, int):
            return value

        if isinstance(value, list):
            if from_label == "BR-3":
                return from_balanced_ternary([int(d) for d in value])
            if from_label.startswith("BR-PHI"):
                # Lista pura asume cifras enteras LSB-first sin parte fraccionaria.
                # Para enteros que requieran cifras fraccionarias usar dict o string "INT.FRAC".
                A, B = reconstruct_phi_exact([int(d) for d in value], [])
                if B != 0:
                    raise BaseRadikalError(
                        f"BR-φ list-only no representa un entero ({A} + {B}·φ). "
                        f"Pasar dict {{'int':[...], 'frac':[...]}} o cadena 'INT.FRAC' para enteros con parte fraccionaria."
                    )
                return A
            base_int = int(from_label)
            return from_base_int([int(d) for d in value], base_int, 1)

        if isinstance(value, dict) and from_label.startswith("BR-PHI"):
            ints = [int(d) for d in value.get("int", [])]
            frac = [int(d) for d in value.get("frac", [])]
            A, B = reconstruct_phi_exact(ints, frac)
            if B != 0:
                raise BaseRadikalError(
                    f"BR-φ dict no representa un entero ({A} + {B}·φ)"
                )
            return A

        if isinstance(value, str):
            s = value.strip()
            if from_label == "BR-3":
                inv = {"T": -1, "0": 0, "1": 1}
                digits_msb = []
                for c in s:
                    cu = c.upper()
                    if cu not in inv:
                        raise BaseRadikalError(
                            f"Carácter inválido en cadena BR-3: {c!r}. "
                            f"Solo se aceptan {list(inv.keys())}."
                        )
                    digits_msb.append(inv[cu])
                return from_balanced_ternary(list(reversed(digits_msb)))
            if from_label.startswith("BR-PHI"):
                int_part_s, _, frac_part_s = s.partition(".")
                for c in int_part_s + frac_part_s:
                    if c not in "01":
                        raise BaseRadikalError(
                            f"Cifra inválida en cadena BR-φ: {c!r}. Solo {{0, 1}}."
                        )
                ints_msb = [int(c) for c in int_part_s]
                # Parte entera: invertir (string MSB → lista LSB)
                int_lsb = list(reversed(ints_msb))
                # Parte fraccionaria: la cifra a la izquierda del "." es φ^(-1),
                # luego φ^(-2), etc. Como nuestra lista frac_digits[i]=φ^(-i-1),
                # se mantiene en el orden natural del string.
                frac_lsb = [int(c) for c in frac_part_s]
                A, B = reconstruct_phi_exact(int_lsb, frac_lsb)
                if B != 0:
                    raise BaseRadikalError(
                        f"BR-φ string '{s}' no es un entero ({A} + {B}·φ)"
                    )
                return A
            base_int = int(from_label)
            sign = 1
            if s.startswith("-"):
                sign = -1
                s = s[1:]
            digits_msb = [DIGIT_ALPHABET.index(c.upper()) for c in s]
            return from_base_int(list(reversed(digits_msb)), base_int, sign)

        raise BaseRadikalError(f"Tipo de valor no soportado: {type(value)}")


@dataclass
class HolographicFragment:
    """Un fragmento holográfico Shamir.

    `index` es la x-coord (1..n), `share` es y = P(index) mod p.
    Cualquier `k` fragmentos de los `n` totales reconstruyen el secreto
    mediante interpolación de Lagrange en GF(p)."""
    index: int
    share: int
    n: int
    k: int
    prime: int = SHAMIR_PRIME

    def to_dict(self) -> Dict:
        return {
            "index": self.index,
            "share": str(self.share),
            "n": self.n,
            "k": self.k,
            "prime": str(self.prime),
        }

    @classmethod
    def from_dict(cls, d: Dict) -> "HolographicFragment":
        return cls(
            index=int(d["index"]),
            share=int(d["share"]),
            n=int(d["n"]),
            k=int(d["k"]),
            prime=int(d.get("prime", SHAMIR_PRIME)),
        )


class HolographicMemory:
    """Memoria holográfica infinita: cada fragmento codifica el todo.

    Implementación: Shamir's Secret Sharing sobre GF(SHAMIR_PRIME).
    Soporta secretos enteros en [0, prime).

    Para almacenar el todo en n piezas con threshold k:
        fragments = HolographicMemory.encode(secret, n, k)

    Para reconstruir desde cualquier subconjunto de >=k fragmentos:
        recovered = HolographicMemory.decode(fragments_subset)
    """

    @staticmethod
    def encode(secret: int, n: int, k: int,
               prime: int = SHAMIR_PRIME) -> List[HolographicFragment]:
        if not (1 <= k <= n):
            raise BaseRadikalError(f"Se requiere 1 <= k({k}) <= n({n})")
        if not (0 <= secret < prime):
            raise BaseRadikalError(f"Secreto fuera de rango [0, {prime})")

        coeffs = [secret] + [secrets.randbelow(prime) for _ in range(k - 1)]

        fragments: List[HolographicFragment] = []
        for i in range(1, n + 1):
            y = 0
            for power, c in enumerate(coeffs):
                y = (y + c * pow(i, power, prime)) % prime
            fragments.append(HolographicFragment(index=i, share=y, n=n, k=k, prime=prime))
        return fragments

    @staticmethod
    def decode(fragments: List[HolographicFragment]) -> int:
        if not fragments:
            raise BaseRadikalError("Se requiere al menos un fragmento")
        prime = fragments[0].prime
        k_required = fragments[0].k
        if len(fragments) < k_required:
            raise BaseRadikalError(
                f"Insuficientes fragmentos: {len(fragments)} < threshold {k_required}"
            )

        seen_indices = set()
        for f in fragments:
            if f.index in seen_indices:
                raise BaseRadikalError(f"Fragmento con índice duplicado: {f.index}")
            seen_indices.add(f.index)
            if f.prime != prime:
                raise BaseRadikalError("Todos los fragmentos deben usar el mismo primo")

        used = fragments[:k_required]
        secret = 0
        for i, fi in enumerate(used):
            num = 1
            den = 1
            for j, fj in enumerate(used):
                if i == j:
                    continue
                num = (num * (-fj.index)) % prime
                den = (den * (fi.index - fj.index)) % prime
            inv_den = pow(den, -1, prime)
            term = (fi.share * num * inv_den) % prime
            secret = (secret + term) % prime
        return secret

    @staticmethod
    def encode_text(text: str, n: int, k: int) -> Dict:
        """Codifica una cadena UTF-8 fragmentándola en chunks holográficos.

        Cada chunk de hasta `max_bytes` se holografía independientemente con
        el mismo (n, k). Para reconstruir se necesitan ≥k fragmentos *del mismo
        chunk index*. La cadena completa se recupera concatenando chunks.

        Devuelve `chunks`: lista de objetos {chunk_index, byte_length, fragments}."""
        data = text.encode("utf-8")
        max_bytes = (SHAMIR_PRIME.bit_length() - 1) // 8

        if not data:
            return {"chunks": [], "total_bytes": 0, "n": n, "k": k, "max_bytes_per_chunk": max_bytes}

        chunks: List[Dict] = []
        for chunk_index, offset in enumerate(range(0, len(data), max_bytes)):
            chunk_bytes = data[offset:offset + max_bytes]
            secret_int = int.from_bytes(chunk_bytes, "big")
            fragments = HolographicMemory.encode(secret_int, n, k)
            chunks.append({
                "chunk_index": chunk_index,
                "byte_length": len(chunk_bytes),
                "fragments": [f.to_dict() for f in fragments],
            })

        return {
            "chunks": chunks,
            "total_bytes": len(data),
            "n": n,
            "k": k,
            "max_bytes_per_chunk": max_bytes,
        }

    @staticmethod
    def decode_text(chunks: List[Dict]) -> str:
        """Reconstruye texto desde una lista de chunks. Cada chunk debe traer
        al menos k fragmentos (acepta más; usa los primeros k)."""
        if not chunks:
            return ""
        ordered = sorted(chunks, key=lambda c: int(c.get("chunk_index", 0)))
        out = bytearray()
        for c in ordered:
            byte_length = int(c["byte_length"])
            if byte_length == 0:
                continue
            fragments = [HolographicFragment.from_dict(d) for d in c["fragments"]]
            secret_int = HolographicMemory.decode(fragments)
            out.extend(secret_int.to_bytes(byte_length, "big"))
        return out.decode("utf-8")


def get_manifest() -> Dict:
    """Devuelve el manifiesto teórico estructurado para la API."""
    return {
        "version": "1.0",
        "axiom": "1=3=∞=0",
        "tagline": "La base es la relación entre cero, cifra y espacio",
        "triada": {
            "O": {"name": "Cero / Origen", "role": "Punto de retorno, singularidad"},
            "C": {"name": "Cifra", "role": "Símbolo distinto que ocupa una posición"},
            "E": {"name": "Espacio", "role": "Dimensión posicional (lineal/fractal/toroidal)"},
        },
        "bases_primarias": {
            "BR-3": {
                "cifras": [-1, 0, 1],
                "polaridad": ["DIVERGENCIA", "EQUILIBRIO", "CONVERGENCIA"],
                "espacio": "lineal con potencias de 3",
                "unico": "todo entero (±) tiene representación única sin signo explícito",
            },
            "BR-PHI": {
                "cifras": [0, 1],
                "espacio": f"potencias de φ ≈ {PHI:.10f}",
                "regla": "φ² = φ + 1 (autosimilaridad fractal)",
            },
            "BR-INF": {
                "cifras": "ℝ continuo",
                "espacio": "fractal (dimensión Hausdorff variable)",
                "implementacion": "Shamir Secret Sharing sobre GF(p)",
            },
        },
        "memoria_holografica": {
            "principio": "Cada parte contiene el todo",
            "tecnica": "Shamir's Secret Sharing",
            "campo": f"GF({SHAMIR_PRIME})",
            "umbral": "k de n fragmentos reconstruyen el secreto",
            "infinitud": ["espacial: n→∞", "temporal: regenerable", "recursiva: fractal"],
        },
        "conexion_aether": {
            "polaridad_triadica": "BR-3 nativo del kernel",
            "node_packets": "cada uno transporta un fragmento holográfico",
            "capas_L0_L7": "8 dominios para distribuir fragmentos",
            "self_network_peers": ["HERMES-RELAY", "GENESIS-NODE", "KRONOS-SYNC",
                                   "DATAKAI-GUARD", "OMEGA-OBSERVER"],
        },
        "lema": ("Toda base finita es un caso degenerado de la Base Radikal infinita, "
                 "donde el espacio se ha colapsado a una recta y la cifra ha olvidado "
                 "su polaridad."),
    }
