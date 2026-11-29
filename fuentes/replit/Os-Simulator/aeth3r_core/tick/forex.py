"""
aeth3r_core.tick.forex — UnifiedTick C2.2.X
============================================

Tabla simbólica/simulada de divisas para pruebas, corpus monetario y
futuros mappings.

**ADVERTENCIA — LEER ANTES DE USAR:**

  Esto NO es FX live.
  Esto NO es dato financiero operativo.
  Esto NO debe usarse para decisiones reales.
  Tasas son arbitrarias, internamente consistentes, simbólicas.

**Tesis (regla rectora C2.2):**

C2.2 no decide valor; crea lenguaje común. Para forex, esto significa
proporcionar un SUSTRATO de pruebas que permite:

  1. Simular conversiones reversibles entre divisas BRICS+ + reservas.
  2. Documentar metadata de cada divisa (jurisdicción, polo monetario).
  3. Mantener `digital_currency_references` (CBDCs) **separadas** de
     fiat spot, sin convertibilidad cruzada.
  4. Bloquear estructuralmente cualquier uso real (`SIMULATION_MODE`
     hard-coded a `True`; cualquier intento de bajarlo → error).

**Restricciones de import (puro):**

Solo `__future__`, `dataclasses`, `math`, `typing`. Cero `requests`,
`urllib`, `httpx`, `aiohttp`, `pandas`, `pandas-datareader`, `yfinance`
o cualquier API externa. Verificado por test.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Tuple


#: Modo simulación obligatorio. Bajarlo a `False` desde fuera del
#: módulo provoca que `convert()` lance error.
#:
#: NO cambiar a `False` por ningún motivo. Si se requiere FX real,
#: debe vivir en otro módulo con auditoría externa, NO aquí.
SIMULATION_MODE: bool = True

#: Disclaimer adjunto a cada conversión. Texto fijo, auditable por test.
SIMULATION_DISCLAIMER: str = "NO REAL — SIMULATION ONLY"


#: Divisas soportadas. Orden estable: USD primero (numéraire interno),
#: EUR, BRICS (CNY/RUB/INR/ZAR/BRL), JPY, GBP.
SUPPORTED_CURRENCIES: Tuple[str, ...] = (
    "USD",
    "EUR",
    "CNY",
    "RUB",
    "INR",
    "ZAR",
    "BRL",
    "JPY",
    "GBP",
)

#: Vocabulario CERRADO de polos monetarios (anti-Goodhart C2.2.X).
#: Cualquier valor fuera de este set debe rechazarse en metadata.
#: Promovido por hardening de code review como guardia contra deriva
#: semántica antes de C2.2.Y (vault schema).
MONETARY_POLES: frozenset = frozenset({
    "western_reserve",
    "brics_core",
    "asia_pacific_strategic",
})


#: Metadata por divisa. `monetary_pole` es taxonomía simbólica
#: (NO oficial); `is_brics` refleja membresía bloque BRICS+.
_CURRENCY_METADATA: Mapping[str, Dict[str, Any]] = {
    "USD": {
        "code": "USD",
        "name": "US Dollar",
        "jurisdiction": "United States",
        "monetary_pole": "western_reserve",
        "is_brics": False,
        "is_simulated": True,
    },
    "EUR": {
        "code": "EUR",
        "name": "Euro",
        "jurisdiction": "Eurozone",
        "monetary_pole": "western_reserve",
        "is_brics": False,
        "is_simulated": True,
    },
    "CNY": {
        "code": "CNY",
        "name": "Chinese Yuan Renminbi",
        "jurisdiction": "China",
        "monetary_pole": "brics_core",
        "is_brics": True,
        "is_simulated": True,
    },
    "RUB": {
        "code": "RUB",
        "name": "Russian Ruble",
        "jurisdiction": "Russia",
        "monetary_pole": "brics_core",
        "is_brics": True,
        "is_simulated": True,
    },
    "INR": {
        "code": "INR",
        "name": "Indian Rupee",
        "jurisdiction": "India",
        "monetary_pole": "brics_core",
        "is_brics": True,
        "is_simulated": True,
    },
    "ZAR": {
        "code": "ZAR",
        "name": "South African Rand",
        "jurisdiction": "South Africa",
        "monetary_pole": "brics_core",
        "is_brics": True,
        "is_simulated": True,
    },
    "BRL": {
        "code": "BRL",
        "name": "Brazilian Real",
        "jurisdiction": "Brazil",
        "monetary_pole": "brics_core",
        "is_brics": True,
        "is_simulated": True,
    },
    "JPY": {
        "code": "JPY",
        "name": "Japanese Yen",
        "jurisdiction": "Japan",
        "monetary_pole": "asia_pacific_strategic",
        "is_brics": False,
        "is_simulated": True,
    },
    "GBP": {
        "code": "GBP",
        "name": "British Pound Sterling",
        "jurisdiction": "United Kingdom",
        "monetary_pole": "western_reserve",
        "is_brics": False,
        "is_simulated": True,
    },
}


#: Tasas SIMBÓLICAS contra USD. Significado: "1 unidad de la divisa
#: equivale a N USD bajo esta tabla simulada". Valores arbitrarios pero
#: internamente consistentes; NO reflejan mercado real. Cualquier
#: parecido con tasas reales es coincidencia simbólica.
SYMBOLIC_RATES_TO_USD: Mapping[str, float] = {
    "USD": 1.0,
    "EUR": 1.10,
    "CNY": 0.14,
    "RUB": 0.011,
    "INR": 0.012,
    "ZAR": 0.055,
    "BRL": 0.20,
    "JPY": 0.0067,
    "GBP": 1.27,
}


#: Tolerancia de reversibilidad para `A → B → A ≈ A`. Suficiente para
#: doble precisión IEEE 754 sin acumular error notable.
REVERSIBILITY_TOLERANCE: float = 1e-9


#: CBDCs / referencias digitales. **NO convertibles** dentro de la
#: tabla FX (queden separadas como referencia documental). Categoría
#: `digital_currency_reference`, no `fiat_spot`.
DIGITAL_CURRENCY_REFERENCES: Mapping[str, Dict[str, Any]] = {
    "e-CNY": {
        "code": "e-CNY",
        "name": "Digital Yuan (DC/EP)",
        "issuer": "People's Bank of China",
        "category": "digital_currency_reference",
        "convertible_in_forex_table": False,
        "is_simulated": True,
    },
    "digital_ruble": {
        "code": "digital_ruble",
        "name": "Digital Ruble",
        "issuer": "Bank of Russia",
        "category": "digital_currency_reference",
        "convertible_in_forex_table": False,
        "is_simulated": True,
    },
    "digital_rupee": {
        "code": "digital_rupee",
        "name": "Digital Rupee (e₹)",
        "issuer": "Reserve Bank of India",
        "category": "digital_currency_reference",
        "convertible_in_forex_table": False,
        "is_simulated": True,
    },
    "Drex": {
        "code": "Drex",
        "name": "Drex (Brazilian Digital Real)",
        "issuer": "Banco Central do Brasil",
        "category": "digital_currency_reference",
        "convertible_in_forex_table": False,
        "is_simulated": True,
    },
}


# ─── Frozen dataclass ───────────────────────────────────────────────


@dataclass(frozen=True)
class ForexConversion:
    """Resultado inmutable de `convert()`. Auditable."""

    amount: float
    from_currency: str
    to_currency: str
    converted_amount: float
    rate: float
    simulation_mode: bool
    disclaimer: str


# ─── Helpers ────────────────────────────────────────────────────────


def supported_currencies() -> Tuple[str, ...]:
    """Devuelve tuple de divisas soportadas en orden estable."""
    return SUPPORTED_CURRENCIES


def is_supported_currency(code: Any) -> bool:
    """Predicate: `code` está entre las divisas soportadas."""
    if not isinstance(code, str):
        return False
    return code in SUPPORTED_CURRENCIES


def currency_metadata(code: str) -> Dict[str, Any]:
    """Devuelve **copia** de la metadata de una divisa.

    Raises:
        ValueError(`currency_not_supported:<code>`) si no existe.
    """
    if not is_supported_currency(code):
        raise ValueError(
            f"currency_not_supported:{code!r} "
            f"(supported={list(SUPPORTED_CURRENCIES)})"
        )
    return dict(_CURRENCY_METADATA[code])


def digital_currency_references() -> Dict[str, Dict[str, Any]]:
    """Devuelve **copia profunda** de las CBDCs registradas.

    NO convertibles en `convert()`; documentadas como referencia.
    """
    return {k: dict(v) for k, v in DIGITAL_CURRENCY_REFERENCES.items()}


def convert(
    amount: float,
    from_currency: str,
    to_currency: str,
) -> ForexConversion:
    """Conversión simbólica entre divisas soportadas.

    Reglas:
      - `SIMULATION_MODE` debe ser `True` (raise si no).
      - `amount` debe ser numérico (`int`/`float`, NO bool, NO str)
        y >= 0.
      - `from_currency` y `to_currency` deben estar en
        `SUPPORTED_CURRENCIES`.
      - CBDCs (e-CNY, digital_ruble, digital_rupee, Drex) NO son
        convertibles aquí: se rechazan como `currency_not_supported`.

    Returns:
        `ForexConversion` con disclaimer obligatorio.

    Raises:
        ValueError con uno de los códigos:
          - `simulation_mode_disabled`
          - `amount_not_numeric`
          - `amount_negative`
          - `currency_not_supported:<code>`
    """
    # 1. Simulation mode (chequeo dinámico — alguien puede patchearlo).
    #    Resolvemos vía atributo de módulo para detectar mutaciones.
    #    Solo `True` exacto (identity) permite continuar; `1`, truthy,
    #    None, "True" → todos rechazados.
    #    Hardening (code review): si por algún caso anómalo
    #    `sys.modules[__name__]` no existe (ej. import circular roto,
    #    namespace destruido), usar `.get()` y tratar ausencia como
    #    `simulation_mode_disabled` en vez de KeyError no tipificado.
    import sys
    mod = sys.modules.get(__name__)
    sim_mode = getattr(mod, "SIMULATION_MODE", False) if mod is not None else False
    if sim_mode is not True:
        raise ValueError(
            "simulation_mode_disabled: convert() solo opera con "
            "SIMULATION_MODE is True; este módulo NO maneja FX real."
        )

    # 2. Tipo de amount. Booleanos son `int` en Python pero NO los
    #    aceptamos como cantidad monetaria.
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise ValueError(
            f"amount_not_numeric: got {type(amount).__name__} "
            f"(expected int or float)"
        )
    if math.isnan(amount) or math.isinf(amount):
        raise ValueError(
            f"amount_not_numeric: got non-finite ({amount!r})"
        )

    # 3. Signo.
    if amount < 0:
        raise ValueError(
            f"amount_negative: got {amount!r} "
            f"(must be >= 0)"
        )

    # 4. Divisas soportadas.
    if not is_supported_currency(from_currency):
        raise ValueError(
            f"currency_not_supported:{from_currency!r} (from_currency)"
        )
    if not is_supported_currency(to_currency):
        raise ValueError(
            f"currency_not_supported:{to_currency!r} (to_currency)"
        )

    # 5. Conversión vía USD numéraire.
    from_to_usd = SYMBOLIC_RATES_TO_USD[from_currency]
    to_to_usd = SYMBOLIC_RATES_TO_USD[to_currency]
    rate = from_to_usd / to_to_usd
    converted = float(amount) * rate

    return ForexConversion(
        amount=float(amount),
        from_currency=from_currency,
        to_currency=to_currency,
        converted_amount=converted,
        rate=rate,
        simulation_mode=True,
        disclaimer=SIMULATION_DISCLAIMER,
    )


__all__ = [
    "SIMULATION_MODE",
    "SIMULATION_DISCLAIMER",
    "SUPPORTED_CURRENCIES",
    "MONETARY_POLES",
    "SYMBOLIC_RATES_TO_USD",
    "DIGITAL_CURRENCY_REFERENCES",
    "REVERSIBILITY_TOLERANCE",
    "ForexConversion",
    "supported_currencies",
    "is_supported_currency",
    "currency_metadata",
    "digital_currency_references",
    "convert",
]
