"""
Módulo de fundación (foundation) — Protocolo de Autocontención (BR0 §5, axioma F.4).

Sin memoria previa, el laboratorio no improvisa: funda. Este módulo crea y verifica
los cinco archivos mínimos obligatorios que constituyen la memoria persistente del lab.

Los cinco archivos (BR0 §5):
    1. SPECS_aetheria.md              — reglas operativas (axiomas, Regla #0, sellado).
    2. METODOLOGIA_aetheria.md        — protocolos y meta-protocolos activos.
    3. INFORME_VIVO_aetheria.md       — estado actual del corpus (no informe final).
    4. CEMENTERIO_HIPOTESIS_aetheria.md — hipótesis falsadas con su falsador.
    5. HANDOFF_SESION_<fecha>.md      — puente entre sesiones.

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Dict, List

from lab_aetheria import axiomas

_ARCHIVOS_LAB = Path(__file__).parent.parent.parent / "archivos_lab"

# Secciones mínimas que verificar_lab exige en cada archivo.
_SECCIONES_REQUERIDAS: Dict[str, List[str]] = {
    "SPECS_aetheria.md": ["Regla #0", "F.1", "F.2", "F.3", "F.4", "Sellado"],
    "METODOLOGIA_aetheria.md": ["Π", "Σ", "Λ", "Ξ", "Ω-META"],
    "INFORME_VIVO_aetheria.md": ["Estado", "Pendientes"],
    "CEMENTERIO_HIPOTESIS_aetheria.md": ["Cementerio"],
}


def nombre_handoff(fecha: str | None = None) -> str:
    """Devuelve el nombre del archivo de hand-off para una fecha dada.

    Ejemplos:
        >>> nombre_handoff("2026-06-04")
        'HANDOFF_SESION_2026-06-04.md'
    """
    f = fecha or datetime.date.today().isoformat()
    return f"HANDOFF_SESION_{f}.md"


def _specs() -> str:
    return f"""# SPECS — Laboratorio Æth3RÍA

## Regla #0 (condición de régimen global)

{axiomas.REGLA_0}

### Regla #0 — instancia lab_aetheria

{axiomas.REGLA_0_LAB_AETHERIA}

## Axiomas operativos

- **F.1 — Régimen:** {axiomas.F1}
- **F.2 — Ablación:** {axiomas.F2}
- **F.3 — Conservación:** {axiomas.F3}
- **F.4 — Fundación:** {axiomas.F4}

## Norma lingüística

Castellano primero; términos técnicos en inglés entre paréntesis.

## Sellado (sealing)

Cuatro niveles, criterio basado en seed (no en conteo de verificaciones):

| Nivel | Requisito de promoción | Revisable bajo |
|-------|------------------------|----------------|
| lápiz tenue | (estado inicial) | — |
| tinta provisional | seed declarada (corrida reproducible) | Λ |
| tinta firme | falsador preregistrado y NO disparado | Ξ |
| demotado | falsador disparado → cementerio | — |

## Bloque obligatorio de lectura

Antes de cualquier corrida: leer SPECS, METODOLOGIA, INFORME_VIVO y el último HANDOFF.
"""


def _metodologia() -> str:
    return """# METODOLOGÍA — Protocolos y meta-protocolos activos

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
"""


def _informe_vivo() -> str:
    fecha = datetime.date.today().isoformat()
    return f"""# INFORME VIVO — Estado del corpus

> Informe vivo (live report): estado actualizable, NO informe final.

## Estado actual ({fecha})

- Linaje de proyectos: (declarar aquí los proyectos y su sucesión Ξ).
- Última corrida verificada: (pendiente de primera corrida).

## Métricas globales

- Sellos en tinta firme: 0
- Sellos en tinta provisional: 0
- Hipótesis en el cementerio: 0

## Pendientes declarados

- Calibrar empíricamente los umbrales de clasificación A/B/C/D (hoy exploratorios).

## Hand-offs declarados

- Ver el HANDOFF_SESION más reciente en este directorio.
"""


def _cementerio() -> str:
    return """# Cementerio de Hipótesis (Hypothesis Cemetery)

> Protocolo Σ. Las hipótesis falsadas no se borran: se archivan con su falsador,
> su lección, y una posible firma de rescate.

| ID | Hipótesis | Falsador | Fecha |
|----|-----------|----------|-------|
| (vacío) | — | — | — |
"""


def _handoff(fecha: str, autor: str) -> str:
    return f"""# HAND-OFF DE SESIÓN — {fecha}

> Acta de cierre (hand-off): permite continuidad sin depender del asistente.

**Autor:** {autor}

## Lo que se hizo

- Fundación del laboratorio (Protocolo de Autocontención §5): 5 archivos mínimos creados.

## Lo que quedó abierto

- Primera corrida verificada del caso de uso.
- Calibración empírica de umbrales.

## Errores a documentar

- (ninguno aún)

## Bloque de relectura para la próxima sesión

1. SPECS_aetheria.md
2. METODOLOGIA_aetheria.md
3. INFORME_VIVO_aetheria.md
4. Este hand-off
"""


def fundar_lab(
    directorio: Path | str | None = None,
    fecha: str | None = None,
    autor: str = "3Él (blancoeco@gmail.com)",
    sobrescribir: bool = False,
) -> Dict[str, Path]:
    """Funda el laboratorio creando los 5 archivos mínimos (BR0 §5, axioma F.4).

    Args:
        directorio: Directorio destino. Por defecto, ``archivos_lab/`` del paquete.
        fecha: Fecha del hand-off (ISO). Por defecto, hoy.
        autor: Autor declarado del hand-off.
        sobrescribir: Si False, no sobrescribe archivos existentes (preserva memoria).

    Returns:
        Diccionario {nombre_archivo: ruta} de los archivos gestionados.

    Ejemplos:
        >>> import tempfile, pathlib
        >>> d = pathlib.Path(tempfile.mkdtemp())
        >>> archivos = fundar_lab(d, fecha="2026-06-04")
        >>> len(archivos)
        5
        >>> all(p.exists() for p in archivos.values())
        True
    """
    base = Path(directorio) if directorio is not None else _ARCHIVOS_LAB
    base.mkdir(parents=True, exist_ok=True)
    f = fecha or datetime.date.today().isoformat()

    contenidos: Dict[str, str] = {
        "SPECS_aetheria.md": _specs(),
        "METODOLOGIA_aetheria.md": _metodologia(),
        "INFORME_VIVO_aetheria.md": _informe_vivo(),
        "CEMENTERIO_HIPOTESIS_aetheria.md": _cementerio(),
        nombre_handoff(f): _handoff(f, autor),
    }

    rutas: Dict[str, Path] = {}
    for nombre, contenido in contenidos.items():
        ruta = base / nombre
        if ruta.exists() and not sobrescribir:
            rutas[nombre] = ruta
            continue
        ruta.write_text(contenido, encoding="utf-8")
        rutas[nombre] = ruta
    return rutas


def verificar_lab(
    directorio: Path | str | None = None,
) -> Dict[str, object]:
    """Verifica que el laboratorio esté correctamente fundado.

    Comprueba la presencia de los 4 archivos fijos + al menos un hand-off, y que
    cada archivo fijo contenga sus secciones mínimas obligatorias.

    Args:
        directorio: Directorio a verificar. Por defecto, ``archivos_lab/``.

    Returns:
        Diccionario con:
            - fundado: bool (True si todo está presente y completo)
            - faltantes: lista de archivos ausentes
            - secciones_faltantes: {archivo: [secciones ausentes]}
            - handoffs: lista de hand-offs encontrados

    Ejemplos:
        >>> import tempfile, pathlib
        >>> d = pathlib.Path(tempfile.mkdtemp())
        >>> _ = fundar_lab(d, fecha="2026-06-04")
        >>> r = verificar_lab(d)
        >>> r['fundado']
        True
        >>> r['faltantes']
        []
    """
    base = Path(directorio) if directorio is not None else _ARCHIVOS_LAB
    faltantes: List[str] = []
    secciones_faltantes: Dict[str, List[str]] = {}

    for nombre, secciones in _SECCIONES_REQUERIDAS.items():
        ruta = base / nombre
        if not ruta.exists():
            faltantes.append(nombre)
            continue
        contenido = ruta.read_text(encoding="utf-8")
        ausentes = [s for s in secciones if s not in contenido]
        if ausentes:
            secciones_faltantes[nombre] = ausentes

    handoffs = sorted(
        p.name for p in base.glob("HANDOFF_SESION_*.md")
    ) if base.exists() else []
    if not handoffs:
        faltantes.append("HANDOFF_SESION_<fecha>.md")

    fundado = not faltantes and not secciones_faltantes
    return {
        "fundado": fundado,
        "faltantes": faltantes,
        "secciones_faltantes": secciones_faltantes,
        "handoffs": handoffs,
    }
