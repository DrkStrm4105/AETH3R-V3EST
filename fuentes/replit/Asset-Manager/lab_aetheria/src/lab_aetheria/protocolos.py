"""
Módulo de protocolos operativos (operational protocols): Π, Σ, Λ, Ξ.

Definiciones corregidas según BR0 §7:
    Π  — Protocolo de No-Colapso (non-collapse): dadas N≥2 posibilidades y un
         criterio de discriminación, evaluar cuáles sobreviven. Conservar las
         vivas (F.3); no colapsar prematuramente.
    Π-firma — instancia específica de Π: ¿el resultado sobrevive al enriquecimiento
         de la firma? Si cambia, era proyección (projection), no invariante.
    Σ  — Cementerio (cemetery): archivo de hipótesis falsadas con su falsador;
         revisión bajo firma nueva mediante solape léxico real.
    Λ  — Localización de régimen (regime localization): acota una afirmación a las
         cotas numéricas donde es válida, a partir de observaciones.
    Ξ  — Cambio de objeto (object change): cuando la pregunta central cambia, abre
         formalmente un proyecto sucesor con acta de herencia.

Castellano primero; términos técnicos en inglés entre paréntesis.
"""

from __future__ import annotations

import datetime
import re
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

_ARCHIVOS_LAB = Path(__file__).parent.parent.parent / "archivos_lab"


# ─────────────────────────────────────────────────────────────────
# Π — Protocolo de No-Colapso (Non-Collapse) — protocolo general
# ─────────────────────────────────────────────────────────────────

@dataclass
class Posibilidad:
    """Una posibilidad (possibility) candidata dentro de un protocolo Π.

    Args:
        nombre: Identificador corto de la posibilidad.
        descripcion: Hipótesis o afirmación que representa.
        evaluar: Función sin argumentos que devuelve la evidencia/resultado
            asociado a esta posibilidad (e.g. un conteo, una métrica, un bool).
    """

    nombre: str
    descripcion: str
    evaluar: Callable[[], Any]


def protocolo_pi(
    posibilidades: List[Posibilidad],
    criterio: Callable[[Any], bool],
) -> Dict[str, Any]:
    """Π — Protocolo de No-Colapso (non-collapse test) general.

    Dadas N≥2 posibilidades y un criterio de discriminación (discrimination
    criterion), evalúa cada posibilidad y reporta cuáles sobreviven al criterio.

    Conservación (F.3): mientras más de una posibilidad sobreviva, NO se colapsa.
    El colapso disciplinado solo ocurre cuando exactamente una sobrevive.

    Args:
        posibilidades: Lista de ≥2 posibilidades a evaluar.
        criterio: Función que, dado el resultado de ``evaluar``, devuelve True si
            la posibilidad sobrevive.

    Returns:
        Diccionario con:
            - resultados: {nombre: resultado_de_evaluar}
            - sobrevivientes: [nombres que pasan el criterio]
            - n_sobrevivientes: int
            - estado: "COLAPSO TOTAL" | "COLAPSO DISCIPLINADO" | "NO-COLAPSO"
            - diagnostico: descripción

    Raises:
        ValueError: Si se pasan menos de 2 posibilidades (no hay nada que no-colapsar).

    Ejemplos:
        >>> ps = [
        ...     Posibilidad("par", "el número es par", lambda: 4),
        ...     Posibilidad("impar", "el número es impar", lambda: 3),
        ... ]
        >>> r = protocolo_pi(ps, lambda x: x % 2 == 0)
        >>> r['sobrevivientes']
        ['par']
        >>> r['estado']
        'COLAPSO DISCIPLINADO'
    """
    if len(posibilidades) < 2:
        raise ValueError(
            "Π requiere ≥2 posibilidades: con una sola no hay colapso que evitar."
        )

    resultados = {p.nombre: p.evaluar() for p in posibilidades}
    sobrevivientes = [n for n, r in resultados.items() if criterio(r)]
    n = len(sobrevivientes)

    if n == 0:
        estado = "COLAPSO TOTAL"
        diagnostico = (
            "Ninguna posibilidad sobrevive el criterio. "
            "Revisar el criterio o las hipótesis: el colapso total sugiere "
            "que el criterio es demasiado restrictivo o que falta una posibilidad."
        )
    elif n == 1:
        estado = "COLAPSO DISCIPLINADO"
        diagnostico = (
            f"Una sola posibilidad ({sobrevivientes[0]}) sobrevive el criterio. "
            "Colapso justificado por los datos, no prematuro."
        )
    else:
        estado = "NO-COLAPSO"
        diagnostico = (
            f"{n} posibilidades siguen vivas: {sobrevivientes}. "
            "Conservar todas (F.3); no colapsar hasta que los datos lo fuercen."
        )

    return {
        "resultados": resultados,
        "sobrevivientes": sobrevivientes,
        "n_sobrevivientes": n,
        "estado": estado,
        "diagnostico": diagnostico,
    }


# ─────────────────────────────────────────────────────────────────
# Π-firma — instancia de Π sobre enriquecimiento de firma
# ─────────────────────────────────────────────────────────────────

def protocolo_pi_firma(
    operacion: Callable[..., Any],
    firma_basica: Tuple[Any, ...],
    firma_enriquecida: Tuple[Any, ...],
    *args: Any,
    **kwargs: Any,
) -> Dict[str, Any]:
    """Π-firma — instancia de Π: ¿el resultado sobrevive al enriquecimiento de firma?

    Caso específico de no-colapso con exactamente dos posibilidades: el resultado
    bajo firma básica (basic signature) y bajo firma enriquecida (enriched signature).
    Si difieren, la firma básica era una proyección (projection), no una invariante.

    Args:
        operacion: Función a evaluar; acepta una firma como primer(os) argumento(s).
        firma_basica: Argumentos de firma básica.
        firma_enriquecida: Argumentos de firma enriquecida.
        *args: Argumentos adicionales pasados a ``operacion``.
        **kwargs: Argumentos de palabra clave pasados a ``operacion``.

    Returns:
        Diccionario con resultado_basico, resultado_enriquecido, sobrevive, diagnostico.

    Ejemplos:
        >>> def f(*firma): return len(firma)
        >>> r = protocolo_pi_firma(f, (1,), (1, 2, 3))
        >>> r['sobrevive']
        False
        >>> r2 = protocolo_pi_firma(lambda *firma: firma[0], (5, 1), (5, 1, 9))
        >>> r2['sobrevive']
        True
    """
    resultado_basico = operacion(*firma_basica, *args, **kwargs)
    resultado_enriquecido = operacion(*firma_enriquecida, *args, **kwargs)
    sobrevive = resultado_basico == resultado_enriquecido

    if sobrevive:
        diagnostico = "INVARIANTE — sobrevive al enriquecimiento de firma"
    else:
        diagnostico = (
            "PROYECCIÓN — la firma básica colapsaba información; "
            "la firma enriquecida revela estructura distinta"
        )

    return {
        "resultado_basico": resultado_basico,
        "resultado_enriquecido": resultado_enriquecido,
        "sobrevive": sobrevive,
        "diagnostico": diagnostico,
    }


# ─────────────────────────────────────────────────────────────────
# Σ — Cementerio de Hipótesis (Hypothesis Cemetery)
# ─────────────────────────────────────────────────────────────────

def _tokenizar(texto: str) -> List[str]:
    """Tokeniza un texto en palabras minúsculas de ≥3 caracteres.

    Ejemplos:
        >>> _tokenizar("Base 13 con firma enriquecida")
        ['base', 'con', 'firma', 'enriquecida']
    """
    return [t for t in re.findall(r"\w+", texto.lower()) if len(t) >= 3]


class CementerioHipotesis:
    """Σ — Archivo de hipótesis demotadas (demoted hypotheses).

    Las hipótesis falsadas no se borran: se archivan con su prueba de democión
    (demotion proof), su lección, y una firma de rescate posible.

    Args:
        persist: Si True, persiste cada entrada en disco.
        archivos_lab: Directorio de persistencia (para aislar tests con tmp_path).

    Ejemplos:
        >>> c = CementerioHipotesis(persist=False)
        >>> _id = c.archivar("H: las clases son TP", "contraejemplo en B13")
        >>> len(c.entradas)
        1
    """

    def __init__(
        self,
        persist: bool = True,
        archivos_lab: Optional[Path] = None,
    ) -> None:
        self.entradas: List[Dict[str, Any]] = []
        self.persist = persist
        self.archivos_lab = archivos_lab

    def archivar(
        self,
        enunciado: str,
        prueba_democion: str,
        firma_rescate: Optional[str] = None,
        leccion: Optional[str] = None,
    ) -> str:
        """Archiva una hipótesis demotada.

        Args:
            enunciado: La hipótesis que se demota.
            prueba_democion: Descripción del contraejemplo o falsación.
            firma_rescate: Condición (texto) bajo la cual podría resucitar.
            leccion: Lección extraída de la democión.

        Returns:
            ID asignado a la entrada del cementerio.
        """
        entrada: Dict[str, Any] = {
            "id": f"D{len(self.entradas) + 1:03d}",
            "enunciado": enunciado,
            "prueba_democion": prueba_democion,
            "firma_rescate": firma_rescate,
            "leccion": leccion,
            "fecha": datetime.datetime.now().isoformat(timespec="seconds"),
        }
        self.entradas.append(entrada)
        if self.persist:
            self._persistir(entrada)
        return entrada["id"]

    def revisar_bajo_firma_nueva(self, firma_nueva: str) -> List[Dict[str, Any]]:
        """Revisa qué hipótesis podrían resucitar (resurrect) bajo una firma nueva.

        Compara la firma nueva con la firma_rescate de cada entrada mediante solape
        léxico real (lexical overlap), y ordena por relevancia descendente.

        Relevancia = |tokens compartidos| / |tokens de la firma_rescate|.
        Solo se devuelven entradas con relevancia > 0.

        Args:
            firma_nueva: Descripción de la nueva firma o resolución disponible.

        Returns:
            Lista de candidatas (entrada + 'tokens_compartidos' + 'relevancia'),
            ordenada por relevancia de mayor a menor.

        Ejemplos:
            >>> c = CementerioHipotesis(persist=False)
            >>> _ = c.archivar("H1", "falló en B11", firma_rescate="firma enriquecida 4 camaras")
            >>> _ = c.archivar("H2", "falló en B13", firma_rescate="operador M_skew distinto")
            >>> r = c.revisar_bajo_firma_nueva("ahora tenemos firma enriquecida con 4 camaras")
            >>> r[0]['enunciado']
            'H1'
            >>> r[0]['relevancia'] > 0
            True
        """
        tokens_nueva = set(_tokenizar(firma_nueva))
        candidatas: List[Dict[str, Any]] = []
        for e in self.entradas:
            rescate = e.get("firma_rescate")
            if not rescate:
                continue
            tokens_rescate = set(_tokenizar(rescate))
            if not tokens_rescate:
                continue
            compartidos = tokens_nueva & tokens_rescate
            if not compartidos:
                continue
            relevancia = len(compartidos) / len(tokens_rescate)
            candidatas.append({
                **e,
                "firma_nueva": firma_nueva,
                "tokens_compartidos": sorted(compartidos),
                "relevancia": relevancia,
            })
        candidatas.sort(key=lambda c: c["relevancia"], reverse=True)
        return candidatas

    def imprimir_cementerio(self) -> None:
        """Imprime el cementerio completo."""
        print("\n" + "=" * 70)
        print("CEMENTERIO DE HIPÓTESIS (Protocolo Σ)")
        print("=" * 70)
        for e in self.entradas:
            print(f"\n[{e['id']}] {e['enunciado']}")
            print(f"   Demotada por: {e['prueba_democion']}")
            if e.get("firma_rescate"):
                print(f"   Firma de rescate posible: {e['firma_rescate']}")
            if e.get("leccion"):
                print(f"   Lección: {e['leccion']}")

    def _persistir(self, entrada: Dict[str, Any]) -> None:
        """Persiste una entrada en <archivos_lab>/CEMENTERIO_HIPOTESIS_aetheria.md."""
        try:
            base = self.archivos_lab if self.archivos_lab is not None else _ARCHIVOS_LAB
            base.mkdir(parents=True, exist_ok=True)
            archivo = base / "CEMENTERIO_HIPOTESIS_aetheria.md"
            existente = archivo.read_text(encoding="utf-8") if archivo.exists() else ""
            if not existente.strip():
                existente = "# Cementerio de Hipótesis (Hypothesis Cemetery)\n\n"
            bloque = (
                f"## [{entrada['id']}] {entrada['enunciado']}\n\n"
                f"**Demotada por:** {entrada['prueba_democion']}\n\n"
                f"**Firma de rescate:** {entrada.get('firma_rescate') or '—'}\n\n"
                f"**Lección:** {entrada.get('leccion') or '—'}\n\n"
                f"**Fecha:** {entrada['fecha']}\n\n"
                f"---\n\n"
            )
            archivo.write_text(existente + bloque, encoding="utf-8")
        except OSError as exc:
            warnings.warn(
                f"No se pudo persistir la entrada {entrada['id']} en el cementerio "
                f"(traza BR0 incompleta): {exc}",
                RuntimeWarning,
                stacklevel=2,
            )


# ─────────────────────────────────────────────────────────────────
# Λ — Localización de Régimen (Regime Localization)
# ─────────────────────────────────────────────────────────────────

class LocalizacionRegimen:
    """Λ — Localiza una afirmación a las cotas numéricas donde es válida.

    En lugar de declarar una afirmación globalmente válida o globalmente falsa,
    Λ acumula observaciones (valor del parámetro, ¿válida?) y deriva el régimen
    contiguo de validez con cotas numéricas inferior y superior.

    Args:
        afirmacion: La afirmación a localizar.
        parametro: Nombre del parámetro de control (e.g. "p", "N").

    Ejemplos:
        >>> loc = LocalizacionRegimen("|Atlas| = (p^3+1)/2", parametro="p")
        >>> loc.observar(11, True)
        >>> loc.observar(13, True)
        >>> loc.observar(2, False)
        >>> reg = loc.regimen_valido()
        >>> reg['cota_inferior'], reg['cota_superior']
        (11, 13)
        >>> loc.es_valida_en(12)
        True
        >>> loc.es_valida_en(2)
        False
    """

    def __init__(self, afirmacion: str, parametro: str) -> None:
        self.afirmacion = afirmacion
        self.parametro = parametro
        self.observaciones: List[Tuple[float, bool]] = []

    def observar(self, valor: float, valida: bool) -> None:
        """Registra una observación: el parámetro tomó ``valor`` y fue ``valida``.

        Args:
            valor: Valor numérico del parámetro de control.
            valida: True si la afirmación se sostuvo en ese valor.
        """
        self.observaciones.append((valor, valida))

    def regimen_valido(self) -> Dict[str, Any]:
        """Deriva el régimen de validez a partir de las observaciones.

        Returns:
            Diccionario con:
                - cota_inferior, cota_superior: cotas numéricas del régimen válido
                  (None si no hay ninguna observación válida)
                - valores_validos / valores_invalidos: listas ordenadas
                - regimen_contiguo: True si no hay invalidos dentro de las cotas
        """
        validos = sorted(v for v, ok in self.observaciones if ok)
        invalidos = sorted(v for v, ok in self.observaciones if not ok)

        if not validos:
            return {
                "afirmacion": self.afirmacion,
                "parametro": self.parametro,
                "cota_inferior": None,
                "cota_superior": None,
                "valores_validos": [],
                "valores_invalidos": invalidos,
                "regimen_contiguo": False,
            }

        cota_inf, cota_sup = validos[0], validos[-1]
        contiguo = not any(cota_inf <= v <= cota_sup for v in invalidos)
        return {
            "afirmacion": self.afirmacion,
            "parametro": self.parametro,
            "cota_inferior": cota_inf,
            "cota_superior": cota_sup,
            "valores_validos": validos,
            "valores_invalidos": invalidos,
            "regimen_contiguo": contiguo,
        }

    def es_valida_en(self, valor: float) -> bool:
        """Indica si la afirmación es válida en ``valor`` según el régimen derivado.

        Para un valor ya observado, devuelve la observación directa.
        Para un valor no observado, lo extrapola dentro de las cotas válidas.

        Args:
            valor: Valor del parámetro a consultar.

        Returns:
            True si el valor cae en el régimen válido derivado.
        """
        for v, ok in self.observaciones:
            if v == valor:
                return ok
        reg = self.regimen_valido()
        if reg["cota_inferior"] is None:
            return False
        return reg["cota_inferior"] <= valor <= reg["cota_superior"]


# ─────────────────────────────────────────────────────────────────
# Ξ — Cambio de Objeto (Object Change) — apertura de proyecto sucesor
# ─────────────────────────────────────────────────────────────────

@dataclass
class ActaSucesion:
    """Acta formal de sucesión de proyecto generada por Ξ.

    Args:
        proyecto_predecesor: Nombre del proyecto que se cierra/continúa.
        proyecto_sucesor: Nombre del proyecto sucesor abierto.
        pregunta_original: Pregunta central del predecesor.
        pregunta_nueva: Pregunta central emergente que motiva la sucesión.
        razon: Por qué la pregunta cambió de objeto.
        herencia: Resultados/sellos que el sucesor hereda del predecesor.
        fecha: Fecha del acta.
    """

    proyecto_predecesor: str
    proyecto_sucesor: str
    pregunta_original: str
    pregunta_nueva: str
    razon: str
    herencia: List[str] = field(default_factory=list)
    fecha: str = field(
        default_factory=lambda: datetime.datetime.now().isoformat(timespec="seconds")
    )

    def texto(self) -> str:
        """Renderiza el acta de sucesión como texto legible."""
        herencia_str = "\n".join(f"   - {h}" for h in self.herencia) or "   - (sin herencia declarada)"
        return (
            f"ACTA DE SUCESIÓN DE PROYECTO (Protocolo Ξ)\n"
            f"Fecha: {self.fecha}\n\n"
            f"Predecesor: {self.proyecto_predecesor}\n"
            f"  Pregunta original: {self.pregunta_original}\n\n"
            f"Sucesor: {self.proyecto_sucesor}\n"
            f"  Pregunta nueva: {self.pregunta_nueva}\n\n"
            f"Razón del cambio de objeto:\n   {self.razon}\n\n"
            f"Herencia (resultados/sellos transferidos):\n{herencia_str}\n"
        )


def protocolo_xi(
    proyecto_predecesor: str,
    pregunta_original: str,
    pregunta_nueva: str,
    razon: str,
    herencia: Optional[List[str]] = None,
    proyecto_sucesor: Optional[str] = None,
) -> ActaSucesion:
    """Ξ — Cambio de objeto: abre formalmente un proyecto sucesor.

    Se activa cuando la pregunta central de la investigación ha cambiado de objeto
    (la pregunta nueva ya no es la original). En lugar de derivar silenciosamente,
    Ξ produce un acta de sucesión que declara la herencia y la nueva pregunta.

    Args:
        proyecto_predecesor: Proyecto del que se parte.
        pregunta_original: Pregunta central del predecesor.
        pregunta_nueva: Pregunta emergente que motiva la sucesión.
        razon: Justificación del cambio de objeto.
        herencia: Lista de resultados/sellos que el sucesor hereda.
        proyecto_sucesor: Nombre del sucesor; si None, se deriva del predecesor.

    Returns:
        ActaSucesion con el acta formal.

    Raises:
        ValueError: Si la pregunta nueva es idéntica a la original (no hay cambio
            de objeto que justifique sucesión).

    Ejemplos:
        >>> acta = protocolo_xi(
        ...     "atlas-antipodal",
        ...     "¿cuántas clases bajo M_off?",
        ...     "¿qué operadores preservan la estructura antipodal?",
        ...     "el conteo quedó cerrado; la pregunta viva es sobre operadores",
        ...     herencia=["S-001: |Atlas|=(p^3+1)/2 en tinta firme"],
        ... )
        >>> acta.proyecto_sucesor
        'atlas-antipodal-v2'
        >>> "Ξ" in acta.texto()
        True
    """
    if pregunta_nueva.strip() == pregunta_original.strip():
        raise ValueError(
            "Ξ requiere un cambio de objeto: la pregunta nueva es idéntica a la original."
        )
    sucesor = proyecto_sucesor or f"{proyecto_predecesor}-v2"
    return ActaSucesion(
        proyecto_predecesor=proyecto_predecesor,
        proyecto_sucesor=sucesor,
        pregunta_original=pregunta_original,
        pregunta_nueva=pregunta_nueva,
        razon=razon,
        herencia=herencia or [],
    )
