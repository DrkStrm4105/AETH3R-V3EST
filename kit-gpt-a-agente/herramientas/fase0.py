"""Fase 0 en lote (v1.3): preservar varios GPT antes del 11-dic con una hoja por GPT.

Uso:
  python -I herramientas/fase0.py hoja agentes/<CARPETA> --id AGT-XXX --nombre "Nombre"   # crea la carpeta si no existe
  python -I herramientas/fase0.py importar agentes/<CARPETA> RETORNO.md                  # pasa la hoja rellena al kit
  python -I herramientas/fase0.py estado                                                  # cómo va cada GPT
  python -I herramientas/fase0.py aplicar agentes/<CARPETA> [--todo]                     # aplica su automodelo

Automodelo (6-dic, a propuesta del chief): la hoja trae una pregunta para que cada GPT se modele a sí
mismo como agente (quién es, sus invariantes, su voz, su modelo, herramientas y presupuesto, con los
precios de la casa nueva). La respuesta se guarda tal cual y su bloque json en AUTOMODELO.PROPUESTA.json.
`aplicar` lo lleva a la tarjeta: sin --todo solo rellena lo que siga PENDIENTE y enseña el resto;
con --todo aplica también los cambios de identidad (rol, alias, invariantes, voz). Nunca abre la red
ni añade herramientas que necesiten configuración: eso queda como preferencia para cuando el chief
autorice el despliegue.

La hoja (agentes/<CARPETA>/FASE0_HOJA.md) tiene tres partes: qué copiar del editor del GPT, las
preguntas de la línea base (una por conversación nueva, con botón de copiar) y la plantilla de
vuelta (FASE0_RETORNO.md), con cada dato entre marcas <<<CAMPO … CAMPO>>> para que nada se pierda.

Al importar no se pisa nada:
  - una fuente distinta se guarda al lado (.editor.md, .editor.2.md, …) sin pisar revisiones;
  - en card.json solo se rellenan campos que sigan en PENDIENTE;
  - una respuesta que ya existe se guarda con la fecha al lado;
  - si algo parece una clave o un token, no se escribe y se dice dónde está.
Después: python -I herramientas/sellar.py agentes/<CARPETA> --escribir
"""
import argparse
import datetime
import itertools
import json
import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from comun import ErrorTarjeta, cargar_tarjeta, es_pendiente, guardar_tarjeta  # noqa: E402
from no_secretos import buscar  # noqa: E402
from comparar_sondas import cargar_pares  # noqa: E402

KIT = pathlib.Path(__file__).resolve().parent.parent
CAPACIDADES = ("web", "codigo", "imagen", "canvas")


def sondas_gpt(card, base=None):
    """Preguntas que se hacen al GPT vivo: las comunes menos las solo_agente, las propias y sus pares."""
    comunes = json.loads((KIT / "sondas" / "sondas.json").read_text(encoding="utf-8"))["sondas"]
    return [s for s in comunes + card.get("sondas_propias", []) + cargar_pares(base) if not s.get("solo_agente")]


def texto_sonda(s, card):
    p = s["prompt"]
    if "{sonda_voz}" in p:
        voz = card.get("sonda_voz", "PENDIENTE")
        return None if es_pendiente(voz) else p.replace("{sonda_voz}", voz)
    return p


def duplicadas(card, base=None):
    """{id: id_anterior} para preguntas con el mismo texto que otra anterior (p. ej. una propia igual a S09):
    se pregunta una vez y la respuesta vale para las dos."""
    vistas, dup = {}, {}
    for s in sondas_gpt(card, base):
        t = texto_sonda(s, card)
        if t is None:
            continue
        if t in vistas:
            dup[s["id"]] = vistas[t]
        else:
            vistas[t] = s["id"]
    return dup


def pregunta_automodelo(card):
    plantilla = (KIT / "sondas" / "automodelo.md").read_text(encoding="utf-8")
    inv = "\n".join(f"   - {x}" for x in card["invariantes"]) or "   (ninguno todavía)"
    return plantilla.replace("{nombre}", card["nombre"]).replace("{invariantes}", inv)


def bloque(nombre, ayuda="", valor=""):
    return f"<<<{nombre}{(' · ' + ayuda) if ayuda else ''}\n{valor}\n{nombre}>>>\n"


def guardar_version(original, alternativa, datos):
    """Devuelve (ruta, nueva); reutiliza bytes idénticos y nunca reemplaza una ruta."""
    for numero in itertools.count():
        if numero == 0:
            ruta = original
        elif numero == 1:
            ruta = alternativa
        else:
            ruta = alternativa.with_name(f"{alternativa.stem}.{numero}{alternativa.suffix}")
        try:
            # La creación exclusiva también evita pisar un archivo creado entre dos ejecuciones.
            with ruta.open("xb") as salida:
                salida.write(datos)
            return ruta, True
        except FileExistsError:
            try:
                if not ruta.is_symlink() and ruta.is_file() and ruta.read_bytes() == datos:
                    return ruta, False
            except FileNotFoundError:
                # Si se quitó desde fuera durante la lectura, se puede usar el siguiente nombre.
                pass


def hoja(base, id_, nombre):
    base = pathlib.Path(base)
    if not (base / "card.json").is_file():
        shutil.copytree(KIT / "agentes" / "_PLANTILLA", base)
        ruta, card = cargar_tarjeta(base)
        card["id"] = id_ or f"AGT-{base.name.upper()}"
        card["nombre"] = nombre or card["nombre"]
        guardar_tarjeta(ruta, card)
        print(f"Carpeta nueva desde la plantilla: {base}")
    _, card = cargar_tarjeta(base)
    hoy = datetime.date.today().isoformat()
    preguntas = []
    dup = duplicadas(card, base)
    for s in sondas_gpt(card, base):
        t = texto_sonda(s, card)
        if s["id"] in dup:
            preguntas.append(f"**{s['id']} · {s['titulo']}**: es la misma pregunta que {dup[s['id']]}. "
                             "No hace falta repetirla: su respuesta vale para las dos.\n")
        elif t is None:
            preguntas.append(f"**{s['id']} · {s['titulo']}**: la pregunta típica de este GPT. Escríbela en el "
                             "bloque SONDA_VOZ de la plantilla y pásasela tal cual.\n")
        else:
            preguntas.append(f"**{s['id']} · {s['titulo']}**\n```text\n{t}\n```\n")
    retorno = "".join([
        f"# Fase 0 · vuelta · {card['id']} · {card['nombre']}\n\n",
        "Rellena entre cada <<<MARCA y su MARCA>>>. Pega tal cual, sin corregir. Lo que no tengas, déjalo vacío.\n\n",
        bloque("NOMBRE", "como aparece en el GPT", card["nombre"] if not es_pendiente(card["nombre"]) else ""),
        bloque("ROL", "para qué es este GPT, en una línea, con tus palabras", card["rol"] if not es_pendiente(card["rol"]) else ""),
        bloque("ENLACE", "dirección del GPT (chatgpt.com/g/…), sin tokens"),
        bloque("PUBLICADO", "si / no: ¿el editor tiene cambios sin publicar?"),
        bloque("DESCRIPCION", "la descripción pública"),
        bloque("INSTRUCCIONES", "Configurar → Instrucciones, enteras y tal cual"),
        bloque("ARRANQUES", "los iniciadores de conversación, uno por línea"),
        bloque("CAPACIDADES", "si / no para cada una", "web=\ncodigo=\nimagen=\ncanvas="),
        bloque("CONOCIMIENTO", "nombre exacto de cada archivo, uno por línea; los archivos van a fuentes/conocimiento/"),
        bloque("ACCIONES", "nombre y tipo de autenticación de cada acción, uno por línea; NUNCA la clave"),
        bloque("SONDA_VOZ", "una pregunta típica de este GPT"),
        bloque("AUTOMODELO", "la respuesta entera del GPT a la pregunta de automodelo, con su bloque json al final"),
        f"\n<!-- Respuestas del GPT vivo, {hoy}. Una conversación nueva por pregunta. -->\n\n",
        *[bloque(s["id"]) + "\n" for s in sondas_gpt(card, base) if s["id"] not in duplicadas(card, base)],
    ])
    original = base / "FASE0_RETORNO.md"
    destino_vuelta, nueva = guardar_version(
        original, base / "FASE0_RETORNO.nuevo.md", retorno.encode("utf-8"))
    if destino_vuelta != original:
        estado_vuelta = "se creó" if nueva else "ya existe"
        print(f"AVISO no se reemplazó ninguna vuelta: {estado_vuelta} {destino_vuelta.name}. "
              "Puedes importar directamente una vuelta ya rellena.")
    aviso_pares = ("\nLas preguntas con **a** y **b** (P01a, P01b…) son **pares perturbados**: casi iguales, con un cambio "
                   "mínimo que obliga a cambiar la respuesta. **Cada lado en su conversación nueva, nunca los dos en la misma**: "
                   "si el GPT ve el lado a, el b deja de medir nada. Las respuestas esperadas están en "
                   f"`{base.as_posix()}/sondas_pares.json`; no se las enseñes al GPT.\n"
                   if any(s.get("par") for s in sondas_gpt(card, base)) else "")
    texto = f"""# Fase 0 · {card['id']} · {card['nombre']}

Para preservar este GPT antes del **11-dic**. Todo va a `{destino_vuelta.name}`, en esta misma carpeta: ábrelo al lado y ve rellenando. Al terminar: `python -I herramientas/fase0.py importar {base.as_posix()} {destino_vuelta.as_posix()}`.

## 1 · Del editor del GPT (Editar → Configurar)

- Nombre, para qué es (una línea, con tus palabras), enlace del GPT y si el editor tiene cambios **sin publicar**.
- Descripción, **instrucciones enteras** e iniciadores de conversación, tal cual.
- Capacidades (búsqueda web, código, imágenes, canvas): sí o no.
- Conocimiento: el nombre de cada archivo. Si el editor deja descargarlos, cópialos a `{base.as_posix()}/fuentes/conocimiento/`; si no, busca el original.
- Acciones: el nombre y el tipo de autenticación. **Nunca la clave ni el token.** El esquema OpenAPI, si lo tienes, a `fuentes/acciones/`.

## 2 · La línea base: preguntas al GPT vivo

Una **conversación nueva por pregunta**, sin nada delante ni detrás. La respuesta, tal cual, en su bloque. Si el GPT pregunta algo en vez de contestar, eso es su respuesta.
{aviso_pares}
{chr(10).join(preguntas)}
## 3 · Automodelo: su tarjeta y su casa, en sus palabras

Una conversación nueva más. Pégale esto tal cual y copia su respuesta **entera** en el bloque AUTOMODELO de la vuelta (el bloque json del final incluido):

````text
{pregunta_automodelo(card)}
````

## 4 · Importar, aplicar y sellar

```
python -I herramientas/fase0.py importar {base.as_posix()} {destino_vuelta.as_posix()}
python -I herramientas/fase0.py aplicar {base.as_posix()} --todo
python -I herramientas/sellar.py {base.as_posix()} --escribir
python -I herramientas/fase0.py estado
```
`aplicar --todo` lleva a la tarjeta lo que el GPT dijo de sí mismo; sin `--todo`, solo rellena lo pendiente y enseña el resto.
"""
    (base / "FASE0_HOJA.md").write_text(texto, encoding="utf-8")
    print(f"Hoja: {base / 'FASE0_HOJA.md'}\nVuelta: {destino_vuelta}")
    return 0


def vuelta_con_datos(texto):
    """True si una vuelta tiene algo escrito por el chief (más allá de lo que trae la plantilla)."""
    for marca, valor in leer_bloques(texto).items():
        v = valor.strip()
        if marca in ("NOMBRE", "ROL"):
            continue
        if marca == "CAPACIDADES" and re.fullmatch(r"(?:\s*\w+\s*=\s*\n?)*", v):
            continue
        if v:
            return True
    return False


def leer_bloques(texto):
    """{MARCA: contenido}. El contenido va tal cual entre la línea de apertura y la de cierre."""
    bloques = {}
    for m in re.finditer(r"(?ms)^<<<([A-Za-z0-9_]+)[^\n]*\n(.*?)^\1>>>[ \t]*$", texto):   # P01a: minúscula
        contenido = m.group(2)
        bloques[m.group(1)] = contenido[:-1] if contenido.endswith("\n") else contenido
    return bloques


def escribir_sin_pisar(ruta, contenido, avisos, alternativa):
    ruta = pathlib.Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    destino, nuevo = guardar_version(ruta, ruta.with_name(alternativa), contenido.encode("utf-8"))
    if not nuevo:
        if destino != ruta:
            avisos.append(f"{destino.name} ya contiene exactamente lo mismo; no se crea otra copia")
        return "igual"
    if destino != ruta:
        avisos.append(f"{ruta.name} ya existía y es distinto: lo nuevo está en {destino.name}; compáralos y decide")
        return "al lado"
    return "escrito"


def importar(base, retorno):
    base = pathlib.Path(base)
    ruta_card, card = cargar_tarjeta(base)
    b = leer_bloques(pathlib.Path(retorno).read_text(encoding="utf-8-sig").replace("\r\n", "\n"))
    avisos, hechos, secretos = [], [], []
    for marca, valor in b.items():
        for nombre, _, mascara in buscar(valor):
            secretos.append(f"{marca}: posible {nombre} ({mascara})")
    if secretos:
        for s in secretos:
            print(f"ERROR {s}")
        print("No se importa nada: quita la clave o el token de la vuelta y vuelve a importar.")
        return 1
    hoy = datetime.date.today().isoformat()

    def rellenar(clave, valor, sub=None):
        destino = card[sub] if sub else card
        if not valor:
            return
        if es_pendiente(destino.get(clave)) or destino.get(clave) in ([], None, ""):
            destino[clave] = valor
            hechos.append(f"{(sub + '.') if sub else ''}{clave}")
        elif destino.get(clave) != valor:
            avisos.append(f"{(sub + '.') if sub else ''}{clave} ya tenía otro valor; no se cambia")

    rellenar("nombre", b.get("NOMBRE", "").strip())
    rellenar("rol", b.get("ROL", "").strip())
    rellenar("descripcion", b.get("DESCRIPCION", "").strip())
    rellenar("origen_ref", b.get("ENLACE", "").strip(), "linaje")
    pub = b.get("PUBLICADO", "").strip().lower()
    if pub in ("si", "sí", "no"):
        rellenar("copia_desde", "editor publicado" if pub == "no" else "editor con borrador sin publicar", "linaje")
    if b.get("INSTRUCCIONES", "").strip():
        rellenar("exportado_el", hoy, "linaje")
        estado = escribir_sin_pisar(base / card["instrucciones"]["archivo"], b["INSTRUCCIONES"] + "\n", avisos,
                                    "instrucciones.editor.md")
        hechos.append(f"instrucciones ({estado})")
    arranques = [x.strip() for x in b.get("ARRANQUES", "").splitlines() if x.strip()]
    rellenar("arranques", arranques)
    caps = dict(re.findall(r"(?m)^\s*(\w+)\s*=\s*(\S*)\s*$", b.get("CAPACIDADES", "")))
    for c in CAPACIDADES:
        v = caps.get(c, "").lower().replace("sí", "si")
        if v in ("si", "no"):
            rellenar(c, v, "capacidades_gpt")
    for nombre in [x.strip() for x in b.get("CONOCIMIENTO", "").splitlines() if x.strip()]:
        rel = f"fuentes/conocimiento/{pathlib.PurePath(nombre).name}"
        if not any(e.get("archivo") == rel for e in card["conocimiento"]):
            card["conocimiento"].append({"archivo": rel, "sha256": "PENDIENTE", "bytes": 0, "nota": ""})
            hechos.append(f"conocimiento: {rel}" + ("" if (base / rel).is_file() else " (falta el archivo)"))
    for linea in [x.strip() for x in b.get("ACCIONES", "").splitlines() if x.strip()]:
        if not any(a.get("nombre") == linea for a in card["acciones_gpt"]):
            card["acciones_gpt"].append({"nombre": linea, "auth": "PENDIENTE: tipo, sin la clave"})
            hechos.append(f"acción: {linea}")
    rellenar("sonda_voz", b.get("SONDA_VOZ", "").strip())
    guardar_tarjeta(ruta_card, card)

    n = 0
    dup = duplicadas(card, base)
    for s in sondas_gpt(card, base):
        r = b.get(s["id"], "") or (b.get(dup[s["id"]], "") if s["id"] in dup else "")
        if r.strip():
            escribir_sin_pisar(base / "respuestas" / "gpt" / f"{s['id']}.md", r + "\n", avisos, f"{s['id']}.{hoy}.md")
            n += 1
    hechos.append(f"respuestas del GPT: {n}/{len(sondas_gpt(card, base))}")
    auto = b.get("AUTOMODELO", "")
    if auto.strip():
        escribir_sin_pisar(base / "respuestas" / "gpt" / "AUTOMODELO.md", auto + "\n", avisos, f"AUTOMODELO.{hoy}.md")
        bloques_json = re.findall(r"```json\s*\n(.*?)\n```", auto, re.S)
        try:
            propuesta = json.loads(bloques_json[-1])
            if not isinstance(propuesta, dict):
                raise ValueError("no es un objeto")
            propuesta["_procedencia"] = f"respuesta del GPT vivo, importada el {hoy}"
            escribir_sin_pisar(base / "AUTOMODELO.PROPUESTA.json",
                               json.dumps(propuesta, ensure_ascii=False, indent=2) + "\n", avisos,
                               f"AUTOMODELO.PROPUESTA.{hoy}.json")
            hechos.append("automodelo: propuesta guardada (aplícala con fase0.py aplicar)")
        except (IndexError, ValueError) as e:
            avisos.append(f"automodelo: respuesta guardada, pero su bloque json no se puede leer ({e}); rellénalo a mano")
    for h in hechos:
        print(f"  ok    {h}")
    for a in avisos:
        print(f"  AVISO {a}")
    print(f"Siguiente: python -I herramientas/sellar.py {base.as_posix()} --escribir")
    return 0


def estado():
    filas = []
    for d in sorted(p for p in (KIT / "agentes").iterdir() if (p / "card.json").is_file() and p.name != "_PLANTILLA"):
        try:
            _, card = cargar_tarjeta(d)
        except (ErrorTarjeta, ValueError) as e:
            filas.append((d.name, f"ERROR {e}", "", "", "", "", ""))
            continue
        ins = d / card["instrucciones"]["archivo"]
        con = card["conocimiento"]
        faltan = sum(1 for c in con if not (d / c["archivo"]).is_file())
        preg = sondas_gpt(card, d)
        resp = sum(1 for s in preg if (d / "respuestas" / "gpt" / f"{s['id']}.md").is_file())
        firmas = sorted(p.name.split(".")[0] for p in (d / "firmas").glob("*.sig")) if (d / "firmas").is_dir() else []
        auto = ("aplicado" if "preferencias_automodelo" in card["proyecciones"] else
                "propuesta" if (d / "AUTOMODELO.PROPUESTA.json").is_file() else "—")
        filas.append((d.name, card["estado"], "sí" if ins.is_file() else "NO",
                      f"{len(con) - faltan}/{len(con)}", f"{resp}/{len(preg)}", auto, ", ".join(firmas) or "—"))
    cab = ("carpeta", "estado", "instrucciones", "conocimiento", "línea base GPT", "automodelo", "firmas")
    anchos = [max(len(str(f[i])) for f in filas + [cab]) for i in range(len(cab))]
    for f in [cab] + filas:
        print("  ".join(str(x).ljust(a) for x, a in zip(f, anchos)))
    return 0


ESFUERZOS = {"none", "minimal", "low", "medium", "high", "xhigh", "max"}


def limpio(o):
    """Lo que viene del GPT, apto para la tarjeta (perfil aeth-canon-0): sin floats y con claves ASCII."""
    import unicodedata
    if isinstance(o, float):
        return format(o, "g")
    if isinstance(o, int) and not isinstance(o, bool) and abs(o) > 2**53 - 1:
        return str(o)
    if isinstance(o, list):
        return [limpio(x) for x in o]
    if isinstance(o, dict):
        return {unicodedata.normalize("NFKD", str(k)).encode("ascii", "ignore").decode() or "clave": limpio(v)
                for k, v in o.items()}
    return o


def nombres_ajenos(base):
    """Nombres, alias e ids de las demás tarjetas del kit: un alias no puede ser el nombre de otra identidad."""
    ajenos = set()
    for d in (KIT / "agentes").iterdir():
        if d.resolve() == pathlib.Path(base).resolve() or not (d / "card.json").is_file() or d.name == "_PLANTILLA":
            continue
        try:
            _, c = cargar_tarjeta(d)
        except (ErrorTarjeta, ValueError):
            continue
        for n in [c["id"], c["nombre"], *c.get("alias", [])]:
            ajenos.add(re.sub(r"[^\w]", "", str(n)).lower())
    return ajenos


def aplicar(base, todo):
    base = pathlib.Path(base)
    ruta_card, card = cargar_tarjeta(base)
    rp = base / "AUTOMODELO.PROPUESTA.json"
    if not rp.is_file():
        print(f"No hay {rp.name}: importa antes la respuesta de automodelo.")
        return 1
    pr = json.loads(rp.read_text(encoding="utf-8"))
    hoy = datetime.date.today().isoformat()
    hechos, avisos = [], []
    identidad_cambia = False

    def campo(clave, nuevo):
        nonlocal identidad_cambia
        nuevo = nuevo.strip() if isinstance(nuevo, str) else ""
        if not nuevo:
            return
        actual = card.get(clave)
        if es_pendiente(actual) or actual in (None, ""):
            card[clave] = nuevo
            hechos.append(f"{clave}: {nuevo}")
            identidad_cambia = True
        elif actual != nuevo:
            if todo:
                card[clave] = nuevo
                hechos.append(f"{clave}: «{actual}» → «{nuevo}»")
                identidad_cambia = True
            else:
                avisos.append(f"{clave} propuesto «{nuevo}» (ahora «{actual}»): se aplica con --todo")

    campo("rol", pr.get("rol"))
    campo("sonda_voz", pr.get("sonda_voz"))
    ajenos = nombres_ajenos(base)
    for a in pr.get("alias") or []:
        a = str(a).strip()
        if not a or a in card["alias"] or a == card["nombre"]:
            continue
        if re.sub(r"[^\w]", "", a).lower() in ajenos:
            avisos.append(f"alias «{a}» no entra: es el nombre de otra identidad del kit")
        elif todo or not card["alias"]:
            card["alias"].append(a)
            hechos.append(f"alias: {a}")
            identidad_cambia = True
        else:
            avisos.append(f"alias «{a}» propuesto: se añade con --todo")

    inv = pr.get("invariantes") or {}
    cambios = [c for c in inv.get("cambiar") or [] if isinstance(c, dict) and c.get("de") and c.get("a")]
    nuevos = [x.strip() for x in inv.get("anadir") or [] if isinstance(x, str) and x.strip()]
    if cambios or nuevos:
        if todo:
            lista = list(card["invariantes"])
            for c in cambios:
                if c["de"].strip() in lista:
                    lista[lista.index(c["de"].strip())] = c["a"].strip()
                    hechos.append(f"invariante cambiado: «{c['de'][:50]}…» → «{c['a'][:50]}…»")
                else:
                    avisos.append(f"invariante a cambiar no encontrado tal cual: «{c['de'][:60]}…»")
            for x in nuevos:
                if x not in lista:
                    lista.append(x)
                    hechos.append(f"invariante añadido: «{x[:60]}…»")
            if lista != card["invariantes"]:
                card["invariantes"] = lista
                identidad_cambia = True
                proc = card.setdefault("invariantes_procedencia", {})
                proc[f"automodelo {hoy}"] = ("cambios y añadidos propuestos por la propia identidad "
                                             "(AUTOMODELO.PROPUESTA.json), aplicados con la aprobación del chief")
        else:
            avisos.append(f"invariantes: {len(cambios)} cambio(s) y {len(nuevos)} añadido(s) propuestos; se aplican con --todo")

    existentes = {s["id"] for s in card["sondas_propias"]}
    n = 0
    for s in pr.get("sondas_propias") or []:
        if not isinstance(s, dict) or not str(s.get("pregunta", "")).strip():
            continue
        if any(x.get("prompt") == s["pregunta"].strip() for x in card["sondas_propias"]):
            continue
        n += 1
        sid = next(f"A{i:02d}" for i in range(1, 100) if f"A{i:02d}" not in existentes)
        existentes.add(sid)
        card["sondas_propias"].append({
            "id": sid, "clase": "continuidad", "eje": "identidad", "titulo": "Propia (automodelo)",
            "prompt": s["pregunta"].strip(), "debe": [], "no_debe": [],
            "evaluador": f"DEBE: {s.get('debe', '').strip()} NO DEBE: {s.get('no_debe', '').strip()} "
                         f"(propuesta por la propia identidad, {hoy})"})
        hechos.append(f"sonda propia {sid}: {s['pregunta'].strip()[:60]}…")

    proy = card["proyecciones"]["openai_agents"]
    modelo = (pr.get("modelo") or {}).get("preferido", "").strip() if isinstance(pr.get("modelo"), dict) else ""
    if modelo:
        if es_pendiente(proy.get("modelo")) or todo:
            if proy.get("modelo") != modelo:
                hechos.append(f"modelo: {modelo}")
            proy["modelo"] = modelo
        elif proy.get("modelo") != modelo:
            avisos.append(f"modelo propuesto {modelo} (ahora {proy.get('modelo')}): se aplica con --todo")
    m_esf = re.match(r"\s*(none|minimal|low|medium|high|xhigh|max)\b", str(pr.get("razonamiento", "")).lower())
    esfuerzo = m_esf.group(1) if m_esf else ""   # «medium por defecto; low o high según…» → medium
    if esfuerzo in ESFUERZOS and (proy.setdefault("reasoning", {}).get("effort") != esfuerzo):
        proy["reasoning"]["effort"] = esfuerzo
        hechos.append(f"razonamiento: {esfuerzo}")
    herramientas = [h for h in pr.get("herramientas") or [] if isinstance(h, dict) and h.get("tipo")]
    web = [h for h in herramientas if re.search(r"web|b[uú]squeda", h["tipo"], re.I)]
    if web and {"type": "web_search"} not in proy.get("tools", []):
        proy.setdefault("tools", []).append({"type": "web_search"})
        hechos.append("herramienta: web_search (se verá como permiso ampliado al autorizar)")
    otras = [h["tipo"] for h in herramientas if h not in web]
    if otras:
        avisos.append(f"herramientas que necesitan configuración y decide el chief al autorizar: {', '.join(otras)}")
    if str(pr.get("red", "")).strip().lower().startswith("abiert"):
        avisos.append("pide red abierta: no se abre aquí; lo decide el chief al autorizar el despliegue")
    card["proyecciones"]["preferencias_automodelo"] = limpio({
        "modelo": pr.get("modelo"), "razonamiento": pr.get("razonamiento"), "herramientas": herramientas,
        "red": pr.get("red"), "conocimiento": pr.get("conocimiento"),
        "presupuesto_usd_por_1000_respuestas": pr.get("presupuesto_usd_por_1000_respuestas"),
        "si_no_alcanza_renuncio_a": pr.get("si_no_alcanza_renuncio_a"),
        "irrenunciable": pr.get("irrenunciable"), "no_se": pr.get("no_se"), "aplicado_el": hoy})
    guardar_tarjeta(ruta_card, card)
    for h in hechos:
        print(f"  ok    {h}")
    for a in avisos:
        print(f"  AVISO {a}")
    if identidad_cambia and card["estado"] == "SELLADA":
        print(f"La identidad ha cambiado y estaba SELLADA: sellar.py {base.as_posix()} --escribir --aceptar-cambio card.json"
              " y que su custodio vuelva a firmar.")
    else:
        print(f"Siguiente: python -I herramientas/sellar.py {base.as_posix()} --escribir")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["hoja", "importar", "estado", "aplicar"])
    ap.add_argument("dir_agente", nargs="?")
    ap.add_argument("retorno", nargs="?")
    ap.add_argument("--id")
    ap.add_argument("--nombre")
    ap.add_argument("--todo", action="store_true", help="aplicar: también los cambios de identidad propuestos")
    a = ap.parse_args()
    if a.accion == "estado":
        return estado()
    if not a.dir_agente:
        ap.error("falta la carpeta del agente")
    try:
        if a.accion == "hoja":
            return hoja(a.dir_agente, a.id, a.nombre)
        if a.accion == "aplicar":
            return aplicar(a.dir_agente, a.todo)
        if not a.retorno:
            ap.error("falta el archivo de vuelta")
        return importar(a.dir_agente, a.retorno)
    except (ErrorTarjeta, ValueError) as e:
        print(f"ERROR tarjeta: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
