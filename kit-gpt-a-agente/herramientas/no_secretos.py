"""Filtro previo de secretos, claves, tokens y datos bancarios (v1.1).

Uso:
  python -I herramientas/no_secretos.py RUTA [RUTA ...] [--estricto]

Qué mira: texto legible, miembros de texto dentro de .zip y, de forma PARCIAL, el texto
de los PDF (solo flujos sin comprimir o comprimidos con Flate; el texto con fuentes
codificadas no se ve). Lo demás (imágenes, otros binarios) se lista como no escaneado.

Qué NO es: una garantía. Busca patrones conocidos. «SIN COINCIDENCIAS» significa que no
encontró nada en lo que pudo leer, no que el material sea seguro para enviarlo fuera.
Códigos de salida: 0 sin coincidencias · 1 coincidencias · 4 (--estricto) hay material sin escanear.
"""
import io
import pathlib
import re
import sys
import zipfile
import zlib

PATRONES = [
    ("clave OpenAI", re.compile(r"\bsk-(?:proj-|svcacct-|admin-)?[A-Za-z0-9_\-]{20,}")),
    ("clave Anthropic", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{20,}")),
    ("token Bearer", re.compile(r"\bBearer\s+[A-Za-z0-9\-._~+/]{16,}=*")),
    ("clave AWS", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("token GitHub", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("clave privada", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("asignación de secreto", re.compile(
        r"(?i)\b(?:api[_-]?key|secret|password|passwd|contraseña|access[_-]?token)\b\s*[:=]\s*['\"]?([A-Za-z0-9\-._/+]{12,})")),
]
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){3,7}(?:[ ]?[A-Z0-9]{1,3})?\b")
TARJETA = re.compile(r"(?<![\w-])(?:\d[ -]?){12,18}\d(?![\w-])")
FLUJO_PDF = re.compile(rb"stream\r?\n(.*?)\r?\nendstream", re.S)


def _iban_valido(s):
    s = s.replace(" ", "")
    if not 15 <= len(s) <= 34:
        return False
    r = s[4:] + s[:4]
    return int("".join(str(int(ch, 36)) for ch in r)) % 97 == 1


def _luhn(digitos):
    total, par = 0, False
    for d in reversed(digitos):
        n = int(d)
        if par:
            n = n * 2 - 9 if n * 2 > 9 else n * 2
        total += n
        par = not par
    return total % 10 == 0


def _mascara(v):
    v = v.strip()
    return v[:4] + "…" + v[-2:] if len(v) > 8 else "…"


def buscar(texto):
    hallazgos = []
    for nombre, pat in PATRONES:
        for m in pat.finditer(texto):
            hallazgos.append((nombre, m.start(), _mascara(m.group(0))))
    for m in IBAN.finditer(texto):
        if _iban_valido(m.group(0)):
            hallazgos.append(("IBAN", m.start(), _mascara(m.group(0))))
    for m in TARJETA.finditer(texto):
        dig = re.sub(r"\D", "", m.group(0))
        if 13 <= len(dig) <= 19 and _luhn(dig):
            hallazgos.append(("número de tarjeta", m.start(), _mascara(dig)))
    return hallazgos


def texto_pdf_parcial(datos: bytes) -> str:
    trozos = []
    for m in FLUJO_PDF.finditer(datos):
        bruto = m.group(1)
        try:
            trozos.append(zlib.decompress(bruto).decode("latin-1"))
        except zlib.error:
            trozos.append(bruto.decode("latin-1"))
    return "\n".join(trozos)


def leer(nombre: str, datos: bytes):
    """Devuelve (texto, modo): modo 'texto', 'pdf-parcial' o None si no se puede leer."""
    if nombre.lower().endswith(".pdf") or datos[:5] == b"%PDF-":
        return texto_pdf_parcial(datos), "pdf-parcial"
    try:
        return datos.decode("utf-8"), "texto"
    except UnicodeDecodeError:
        return None, None


def _archivos(rutas):
    for r in rutas:
        p = pathlib.Path(r)
        if p.is_file():
            yield p
        elif p.is_dir():
            for q in sorted(p.rglob("*")):
                if q.is_file() and ".git" not in q.parts:
                    yield q


def _unidades(p: pathlib.Path):
    """(etiqueta, nombre, bytes) del archivo y, si es .zip, de cada miembro."""
    datos = p.read_bytes()
    if zipfile.is_zipfile(io.BytesIO(datos)):
        with zipfile.ZipFile(io.BytesIO(datos)) as z:
            for info in z.infolist():
                if not info.is_dir():
                    yield f"{p}!{info.filename}", info.filename, z.read(info)
        return
    yield str(p), p.name, datos


def main(argv):
    estricto = "--estricto" in argv
    rutas = [a for a in argv if a != "--estricto"]
    if not rutas:
        print(__doc__)
        return 2
    encontrados, sin_escanear, parciales = 0, [], []
    for p in _archivos(rutas):
        for etiqueta, nombre, datos in _unidades(p):
            texto, modo = leer(nombre, datos)
            if texto is None:
                sin_escanear.append(etiqueta)
                continue
            if modo == "pdf-parcial":
                parciales.append(etiqueta)
            for tipo, pos, mascara in buscar(texto):
                linea = texto.count("\n", 0, pos) + 1
                print(f"{etiqueta}:{linea}: {tipo} ({mascara})")
                encontrados += 1
    if parciales:
        print(f"PDF escaneados solo en parte (texto legible de sus flujos): {len(parciales)}")
        for e in parciales:
            print(f"  {e}")
    if sin_escanear:
        print(f"Sin escanear (revisar a mano): {len(sin_escanear)}")
        for e in sin_escanear:
            print(f"  {e}")
    if encontrados:
        print(f"ENCONTRADOS: {encontrados}")
        return 1
    print("SIN COINCIDENCIAS en lo escaneado. No es garantía: solo patrones conocidos y texto legible.")
    if estricto and (sin_escanear or parciales):
        print("--estricto: hay material sin escanear o escaneado en parte.")
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
