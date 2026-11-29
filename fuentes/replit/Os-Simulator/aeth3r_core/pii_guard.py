"""
PII guard BASICO (modulo hoja) — F_HOLO-5.

Detecta PII evidente en texto o payloads antes de sellarlos en un HoloNode. Es un
guardia de INGESTA: el llamador decide rechazar o redactar; este modulo NO muta el
payload ni lo sella (esa es responsabilidad de mn3m051n3 — disciplina de modulo hoja).

POSTURA HONESTA ("basico" no es "completo"):
    Es HEURISTICO por regex, NO un clasificador. Detecta patrones comunes (email,
    telefono, tarjeta, DNI/NIF espanol, SSN, IPv4). Un texto que pase scan() NO esta
    "garantizado sin PII": reduce riesgo, no lo elimina. Declararlo "PII-safe 100%"
    estaria prohibido. Los hallazgos se devuelven REDACTADOS (no se re-emite la PII).

Modulo HOJA: solo stdlib (re).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

# Patrones heuristicos. Orden = prioridad de etiqueta en caso de solapamiento parcial.
_PATRONES: Dict[str, "re.Pattern[str]"] = {
    "email": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "tarjeta": re.compile(r"(?<!\d)(?:\d[ -]?){13,16}(?!\d)"),
    "ssn": re.compile(r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)"),
    "dni_nif": re.compile(r"(?<![A-Za-z0-9])\d{8}[-]?[A-HJ-NP-TV-Z](?![A-Za-z0-9])"),
    "ipv4": re.compile(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)"),
    "telefono": re.compile(r"(?<![\d.])\+?\d[\d\s().-]{8,}\d(?![\d.])"),
}


def _redactar(muestra: str) -> str:
    """Devuelve una muestra REDACTADA (no re-emite la PII cruda)."""
    s = muestra.strip()
    if len(s) <= 4:
        return "*" * len(s)
    return s[:2] + "*" * (len(s) - 4) + s[-2:]


def scan(value: Any) -> List[Dict[str, str]]:
    """Escanea un valor (str o estructura anidada) y devuelve hallazgos de PII.

    Cada hallazgo: {"tipo": <patron>, "muestra_redactada": <str>}. Lista vacia =
    sin PII basica detectada (NO garantia de ausencia). Recorre dicts/listas;
    ignora claves, solo inspecciona valores string.
    """
    hallazgos: List[Dict[str, str]] = []
    _scan_into(value, hallazgos)
    return hallazgos


def _scan_into(value: Any, out: List[Dict[str, str]]) -> None:
    if isinstance(value, str):
        for tipo, patron in _PATRONES.items():
            for m in patron.finditer(value):
                muestra = m.group(0)
                # 'tarjeta'/'telefono' exigen densidad de digitos para bajar falsos +.
                if tipo in ("tarjeta", "telefono"):
                    digitos = sum(c.isdigit() for c in muestra)
                    if digitos < (13 if tipo == "tarjeta" else 9):
                        continue
                out.append({"tipo": tipo, "muestra_redactada": _redactar(muestra)})
    elif isinstance(value, dict):
        for v in value.values():
            _scan_into(v, out)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _scan_into(item, out)


def contains_pii(value: Any) -> bool:
    """True si scan() encuentra al menos un hallazgo de PII basica."""
    return bool(scan(value))
