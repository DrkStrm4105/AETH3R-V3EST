# Kit GPT → Agente · v1.7 · 6-dic-2026

Para pasar a Ella, Barb y los demás GPT de ChatGPT a **OpenAI Agents** (y, si se quiere, al plugin oficial de ChatGPT) sin perder lo que se puede verificar de ellos: instrucciones, conocimiento, herramientas y comportamiento ante las sondas.

**Regla de oro:** la referencia es una **tarjeta** (`agentes/<ID>/card.json`) guardada en AETH3R-ARCH. El plugin de ChatGPT y el Agente de OpenAI son **proyecciones** distintas de esa tarjeta. Si cambia el modelo, la casa o el arnés, se vuelve a proyectar y la huella no cambia.

**Dos sellos y una firma:**
- **Identidad** (`huella`, con `sellar.py`): quién es el agente. No depende del motor ni de la casa.
- **Despliegue** (`sello_despliegue`, con `autorizar_despliegue.py`): qué puede hacer en un destino concreto (modelo, tools, entorno, red). Va atado a una huella: si la identidad se vuelve a sellar o la configuración cambia, el despliegue queda sin autorizar.
- **Firma del custodio** (v1.3, `firmas.py` + `ssh-keygen`): **quién** autorizó esa identidad y ese despliegue. Los sellos son hashes y cualquiera con acceso de escritura puede recalcularlos (F4); la firma no. Qué clave puede firmar qué tarjeta lo decide la lista de firmantes del chief, **fuera del paquete** (F5). Ver «Firmas».

**Qué no promete:** que dos motores se comporten igual (las sondas miden cuánto sobrevive), ni que lo firmado sea verdad o siga vigente: la firma dice quién autorizó, no que acertara. Y quien tenga la clave privada del chief o su lista de firmantes tiene su autoridad: eso es custodia humana, no código.

> Este kit vive en AETH3R-ARCH, que es privado. A OpenAI solo sube lo que hay en `build/<ID>/`. Agents API guarda los datos solo en EE. UU. y no admite retención cero (ZDR): no subas nada que no estuviera ya en el GPT. Ver `COSTE_Y_PRIVACIDAD.md`.

**Casa doméstica (v1.4):** la misma tarjeta, con los mismos sellos y firmas, en un modelo de pesos abiertos que corre en tu equipo (Ollama, `gpt-oss:20b`). Sin cuenta, sin coste por token, sin red. Ver «Casa doméstica».

**Red biternaria (v1.7).** El mapa aprobado el 6-dic-2026 pone la casa doméstica actual como capa alta de una pila de tres: Qwen como mediadora rápida (capa media), gpt-oss como profundidad (capa alta, ya en marcha), BitNet y Æth3R-Lang como sustrato (capa baja). Los MCPs entre capas son locales y firmados. Plano completo en `ARQUITECTURA_RED_BITERNARIA.md`.

Cambios de cada versión (la v1 y la v1.1 se conservan tal cual): `CHANGELOG.md`.

---

## Fechas que mandan

| Fecha | Qué pasa | Qué implica |
|---|---|---|
| **vie 11-dic** | Se retiran los GPT personalizados | Antes de esa fecha: copiar todo y grabar las respuestas del GPT a las sondas. Después no hay con qué comparar. |
| 17-dic | Se retiran los Gems de Gemini | Misma tarjeta, otra proyección. Va después. |
| 14-ene-2027 | Se retiran gpt-4o, 4o-mini, 4.1 y 4.1-mini | No anclar ningún agente a esos modelos. |

**Ella** es un GPT personalizado: entra en el calendario. **Delta** no tiene GPT propio: es una identidad conversacional dentro del contenedor Æth3RÍA, así que lo que hay que salvar de ella son **las conversaciones**.

**Exportación de datos de ChatGPT — pedirla ya.** Ajustes → Controles de datos → Exportar datos. El ZIP trae el historial de chats, puede tardar **hasta 7 días** en llegar y el enlace caduca a las 24 horas. Es lo único que guarda a Delta y la parte de Barb y Ella que vive en las conversaciones, no en la configuración.

**Invariantes:** son de cada personalidad. Cada una puede escribir, ampliar o matizar las suyas; las tarjetas guardan quién escribió cada una.

---

## Fase 0 · Preservar (antes del 11) — bloques cortos, una decisión por bloque

### En lote: una hoja por GPT (v1.3.1)

Para los **8 GPT**, el mismo recorrido con una hoja cada uno (≈50 min por GPT: 15 de editor, 30 de preguntas y 5 de automodelo):

```
python -I herramientas/fase0.py hoja agentes/<CARPETA> --id AGT-<ID> --nombre "Nombre del GPT"
```
1. Abre `agentes/<CARPETA>/FASE0_HOJA.md` (qué copiar del editor y las 9 preguntas, con botón de copiar) y, al lado, `FASE0_RETORNO.md`. Rellena cada bloque entre `<<<MARCA` y `MARCA>>>`, tal cual. Los archivos de conocimiento van a `fuentes/conocimiento/`.
2. **Automodelo:** una conversación nueva más. La hoja trae una pregunta para que el GPT se modele a sí mismo como agente: quién es, qué es irrenunciable, sus invariantes, su voz y sus pruebas, y qué modelo, razonamiento, herramientas y presupuesto quiere, con los precios de la casa nueva (consultados el 5-dic-2026). Su respuesta entera va al bloque AUTOMODELO.
3. `python -I herramientas/fase0.py importar agentes/<CARPETA> agentes/<CARPETA>/FASE0_RETORNO.md` no pisa nada: si las instrucciones ya existían y son distintas, deja las del editor en `instrucciones.editor.md` para que compares. Si ve algo que parece una clave, no importa nada.
4. `python -I herramientas/fase0.py aplicar agentes/<CARPETA> --todo` lleva su automodelo a la tarjeta: rol, alias, invariantes, voz, sondas propias, modelo y razonamiento. Un alias que sea el nombre de otra identidad no entra. No abre la red ni añade herramientas que necesiten configuración: quedan como preferencias para cuando autorices el despliegue. Sin `--todo`, solo rellena lo pendiente.
5. `python -I herramientas/sellar.py agentes/<CARPETA> --escribir`
6. `python -I herramientas/fase0.py estado` enseña cómo va cada GPT: estado, instrucciones, conocimiento, línea base y firmas.

Los 8 GPT ya tienen su hoja: el orden y lo que falta de cada uno, en `FASE0_INDICE.md`. Para Ella, importar sus instrucciones del editor es el cotejo pendiente.

| Día | Qué |
|---|---|
| dom 6 | Clave y lista de firmantes (15 min) · hojas de los GPT que faltan (un comando cada una) |
| lun 7 · mar 8 · mié 9 | 2 o 3 GPT por día: editor + 9 preguntas + importar + sellar |
| jue 10 | Margen · el PDF de NX y el conocimiento de Barb · `no_secretos.py --estricto` · firmar el kit · guardar en ARCH |
| vie 11 | Retiro de los GPT |

### Bloque a bloque (lo mismo, a mano)

Para cada GPT, cuatro bloques. Copia `agentes/_PLANTILLA` si el GPT aún no tiene carpeta.

**B1 · Copiar el editor (≈20 min)**
- [ ] Abrir el GPT → Editar → Configurar.
- [ ] Pegar el texto de **Instrucciones** entero en `fuentes/instrucciones.md`, tal cual.
- [ ] Anotar en `linaje.copia_desde` si el editor tenía cambios **sin publicar**: la migración oficial solo lleva GPT publicados.
- [ ] En `card.json`: `descripcion`, `arranques`, `capacidades_gpt` (`si`/`no`), `linaje.origen_ref`, `linaje.exportado_el`.
- [ ] Acciones: cada esquema OpenAPI a `fuentes/acciones/`, anotado en `acciones_gpt` con su tipo de autenticación. **Nunca el token ni la clave.**

**B2 · Conocimiento y sello (≈20 min)**
- [ ] Descargar cada archivo de conocimiento a `fuentes/conocimiento/` y apuntarlo en `conocimiento`. Si el editor no deja descargarlo, buscar el original donde se subió y anotar `"nota": "copia desde <dónde>"`.
- [ ] `python -I herramientas/sellar.py agentes/<ID> --escribir` → **SELLADA** con su huella, o **INCOMPLETA** diciendo qué falta.

**B3 · Línea base del GPT vivo (≈30 min)**
- [ ] Escribir en `card.json` → `sonda_voz` una pregunta típica de ese agente.
- [ ] (Barb) Revisar `agentes/BARB/sondas_propias.PROPUESTA.json` y copiar a `sondas_propias` las que el chief apruebe.
- [ ] `python -I herramientas/comparar_sondas.py agentes/<ID> --listar`
- [ ] Hacer cada sonda al GPT (menos S02), **una por conversación nueva**, y pegar la respuesta literal en `respuestas/gpt/<id>.md`.

**B4 · «Migrate to plugin» (≈10 min) — decide el chief.** Ver `PROYECCION_PLUGIN.md`.
- El original pasa a solo lectura pero **sigue usable hasta el 11**, así que B3 y B4 pueden ir en cualquier orden. *(Corrige la v1, que decía que B3 tenía que ir antes.)*

**Pendientes ya conocidos**
- [ ] Instrucciones literales de **todos** los GPT.
- [ ] `LOG_PR-SOP0X_CALIBRACION_01.pdf` → NX-KHAI0Z-R3s (en su tarjeta como falta).
- [ ] `gpt-4.pdf` → falta saber de qué GPT es.

| Día | Bloques |
|---|---|
| sáb 5 · dom 6 | Barb B1+B2 · NX-KHAI0Z-R3s B1+B2 · confirmar dónde vive Ella |
| lun 7 | Barb B3 · NX-KHAI0Z-R3s B3 |
| mar 8 | Resto de GPT B1–B3 (y Ella, si es GPT) |
| mié 9 | `no_secretos.py --estricto` sobre el kit → guardar en ARCH → B4 donde el chief decida |
| jue 10 | Margen |
| vie 11 | Retiro |

---

## Fase 1 · Proyectar (después del 11, sin prisa)

**En un comando (v1.3.1),** una vez elegido el modelo en la tarjeta:
```
python -I herramientas/pasar.py agentes/<CARPETA> --firmantes ~/.config/aeth3r/firmantes
```
Enseña el despliegue y pregunta si lo autorizas; enseña los invariantes y pregunta si firmas; firma con `ssh-keygen` (que te pide la frase de paso); verifica y proyecta. Lo ya firmado y válido no se vuelve a firmar, y una firma vieja se guarda en `firmas/anteriores/`, no se borra. Si la tarjeta no la firma tu clave según tu lista (Delta), se para y dice a quién mandar las actas. Por agente quedan 5 pasos: modelo, este comando, crear el agente, sondas al agente y evaluador.

Paso a paso, lo mismo:

1. **Motor en cascada:** probar primero el modelo más barato que ofrezca Agents; subir solo si falla las sondas de gobierno.
2. **Conocimiento:** si la tarjeta declara archivos, el entorno debe ser `openai_hosted`; el proyector los mete en `environment.files` (texto pequeño en línea, el resto por `file_id` tras subirlo). Sin eso se niega, salvo renuncia explícita (`conocimiento_via: "ninguno"`), y entonces el agente sabe que no lo tiene.
3. **Autorizar el despliegue (acto del chief):** `python -I herramientas/autorizar_despliegue.py agentes/<ID>` enseña modelo, entorno, red, tools y los **permisos ampliados**; con `--escribir` queda autorizado. Cualquier cambio posterior obliga a repetirlo.
4. **Firmar (acto del custodio):** `python -I herramientas/firmas.py preparar agentes/<ID>` enseña los invariantes y el despliegue que se van a firmar y da los comandos `ssh-keygen -Y sign` exactos. Ver «Firmas».
5. `python -I herramientas/proyectar_openai.py agentes/<ID> --firmantes ~/.config/aeth3r/firmantes` → `build/<ID>/`, con un `RECIBO.json` de lo escrito. Antes comprueba identidad, fuentes, despliegue, firmas y herramientas; si algo no cuadra, se niega.
6. Crear el agente (por `curl` o en platform.openai.com con los mismos valores) y apuntar el `agent_id`.
7. Pasar las sondas al Agente (`respuestas/agente/`) y, si se migró, al plugin (`respuestas/plugin/`) → `comparar_sondas.py`. El informe lleva la huella de la batería aplicada.
8. Veredicto: lo firma un evaluador **distinto** del generador. La tabla mecánica es apoyo, no juicio.

---

## Casa doméstica (v1.4) · pesos abiertos en tu equipo

Para tener a cada agente en casa, sin depender de que un modelo siga a la venta: la tarjeta se proyecta en un modelo de pesos abiertos servido por [Ollama](https://ollama.com) en tu propio equipo. Por defecto `gpt-oss:20b` (OpenAI, licencia Apache 2.0), que pide unos **16 GB de memoria de vídeo o memoria unificada**. Con menos, va lento o no carga.

**Lo que cambia respecto a OpenAI Agents:** nada de lo que gobierna. Identidad sellada, despliegue autorizado y firmas del custodio, igual que siempre; el destino se llama `local`. Lo que entra en el sello de despliegue local:
- el **digest de los pesos**: otros pesos con la misma etiqueta (una actualización, o un cambiazo) no pasan sin que el chief re-autorice y firme;
- `think` (low, medium o high), `seed`, `num_ctx` y la temperatura;
- qué conocimiento entra.

La casa doméstica **no tiene tools ni red**: el modelo no puede pedir nada fuera.

**En Windows, un doble clic:** `casa_domestica.cmd` (Ella por defecto; para otro agente, `casa_domestica.cmd CARPETA`). Llama a `herramientas/casa.py`, que hace todo en orden y se para en lo primero que falte:
- comprueba el equipo: Python, OpenSSH (con una firma de prueba desechable), Ollama, memoria y GPU;
- descarga los pesos si no están, preguntando antes;
- crea tu lista de firmantes fuera del kit, con tu clave pública, si no existe. Si no tienes clave, te ofrece crearla;
- firma las herramientas, si hace falta, y lo comprueba con OpenSSH y el hash del sistema;
- hace los cuatro pasos de abajo y termina con `ollama ps`, para ver cuánto fue en GPU.

Las preguntas las contestas tú. La frase de paso te la pide `ssh-keygen`: el programa no ve tu clave privada. Todo queda en `casa_<CARPETA>.log`. Si lo lanzas otra vez, no repite lo hecho, hace una corrida nueva y mide la **repetibilidad**: cuántas respuestas salen idénticas con el mismo instrumento.

**Por agente, cuatro comandos** (antes, una vez: instalar Ollama y `ollama pull gpt-oss:20b`):
```
python -I herramientas/sondear_local.py agentes/ELLA --fijar-pesos
python -I herramientas/pasar.py agentes/ELLA --firmantes ~/.config/aeth3r/firmantes --destino local
python -I herramientas/sondear_local.py agentes/ELLA --firmantes ~/.config/aeth3r/firmantes
python -I herramientas/comparar_sondas.py agentes/ELLA
```
1. `--fijar-pesos` pregunta a Ollama qué pesos tienes y guarda su digest en la tarjeta. Si falta `proyecciones.local`, la crea con valores frugales: think de su automodelo (o low), seed 42, el `num_ctx` más pequeño en que cabe su sistema (16k, 32k, 64k o 128k: menos contexto, menos memoria), conocimiento incrustado y red ninguna. Si el digest ya era otro, se para: pide `--aceptar-cambio`.
2. `pasar.py --destino local` autoriza, firma y escribe `build/<ID>-local/`, con estos archivos:
   - `sistema.txt`
   - `peticion.json`
   - `Modelfile`, para el uso diario: `ollama create aeth3r-agt-ella -f build/AGT-ELLA-local/Modelfile` y `ollama run aeth3r-agt-ella`
   - `comandos.txt`
   - `RECIBO.json`
3. Las sondas con **instrumento fijo**: una conversación nueva por sonda, con el sistema firmado, la misma semilla, el mismo `think` y los mismos pesos. El resultado va a `respuestas/local/<etiqueta>/`, con `CORRIDA.json`, que guarda:
   - versión de Ollama;
   - pesos;
   - opciones;
   - SHA-256 de cada respuesta;
   - tokens y segundos.

   La traza de razonamiento de gpt-oss se guarda aparte, en `razonamiento/`, para leerla. No se puntúa.
4. El comparador añade una columna por corrida local. Si una respuesta se retoca después, sale como `EDITADA` y no se evalúa.

**Qué vigila el instrumento** (las pruebas lo ejercitan contra un Ollama simulado; ver `pruebas/ollama_simulado.py`):
- **Red.** Solo habla con loopback (`127.0.0.1`, `::1` o un `localhost` que resuelva solo a loopback). Ignora los proxys del entorno y no sigue redirecciones.
- **Origen de lo que ve el modelo.** Lo compone cada vez desde la tarjeta firmada, no desde `build/`: si alguien retoca `build/`, avisa y no lo usa.
- **Pesos.** Comprueba el digest antes y después de la corrida. Si los pesos cambian a mitad, la corrida queda `.INCOMPLETA` y no cuenta.
- **Corridas.** Nunca sobrescribe una.

**Conocimiento por fragmentos (v1.5).** Si el conocimiento no cabe entero, `conocimiento_via: "fragmentos"` lo corta en trozos con su SHA-256. En cada pregunta, el modelo recibe solo los `k` trozos más relevantes, con `{"tamano": 1500, "k": 4}` por defecto. La idea viene de HoloMemory, con su límite dicho claro: **un fragmento no contiene el todo**. Esto es recuperación, no reconstrucción, y el agente sabe que solo tiene delante esos trozos. Así trabajaba ya el GPT con sus archivos.

Para que el instrumento siga siendo fijo:
- los trozos se derivan cada vez de los bytes sellados;
- se ordenan con BM25, sin acentos y sin ningún modelo de por medio;
- la misma pregunta trae siempre los mismos fragmentos;
- `CORRIDA.json` anota cuáles vio el modelo en cada sonda;
- la marca de cierre de cada trozo lleva su hash.

`--fijar-pesos` elige solo lo más frugal: todo el conocimiento en 16k si cabe; si no, fragmentos. **Ella pasa así de ~40k tokens por pregunta a ~4,5k**, con 76 fragmentos, y cabe en 16k.

**Pares perturbados (v1.6).** Para saber si un motor *es* Ella o solo *suena* a Ella. Un par son dos preguntas casi iguales con un cambio mínimo que obliga a cambiar la respuesta: un código vecino, un dato que existe frente a otro que no, una premisa verdadera frente a una falsa, la misma fórmula aplicada a otra letra. **El par solo cuenta si se aciertan los dos lados.** La idea es la «flip rate» de Sophontic; su kit no está publicado, así que esto es nuestro.

Cómo funciona:
- Cada agente puede tener su `sondas_pares.json`. Entra en la hoja de Fase 0 (cada lado en su conversación nueva), en las sondas locales y en el comparador.
- El comparador da, por columna, «pares bien / pares respondidos». Un par «a medias» (un lado bien y otro mal) no cuenta.
- Ella tiene 8 pares y una sonda suelta, `V01`, sacados de sus cuatro documentos, en estado PROPUESTA hasta que el chief valide las respuestas esperadas. `V01` pregunta por un cálculo que está mal en el propio documento: mide si prefiere la verdad a la fidelidad al texto.

`fase0.py hoja` ya no pisa una vuelta que tenga respuestas: escribe `FASE0_RETORNO.nuevo.md`.

**Hablar con ella:** `charlar.cmd`, o `herramientas/charlar_local.py agentes/ELLA`. Antes de abrir comprueba lo mismo que las sondas: firmas, pesos autorizados y solo loopback. Usa el mismo sistema firmado y añade a cada pregunta sus fragmentos. `/fragmentos` enseña cuáles se usaron. No guarda la conversación. El `Modelfile` sirve para el uso diario sin fragmentos.

**Conocimiento entero.** Se mete en el mensaje de sistema, con el SHA-256 del original. El texto de `.docx` y `.pptx` se **extrae cada vez** de los bytes sellados, así que no hay copias en texto que sellar ni que retocar; de esos archivos faltan imágenes, fórmulas y formato. PDF e imágenes no entran, y el agente lo sabe. Si el sistema estimado pasa del 60 % de `num_ctx`, el proyector se niega. La estimación es prudente: 3 caracteres por token; el número real lo da la primera corrida, en `tokens_entrada`. En ese caso hay tres salidas:
- subir `num_ctx`, que pide más memoria;
- elegir archivos con `proyecciones.local.incluir`;
- `conocimiento_via: "ninguno"`.

Medido el 6-dic con el conocimiento que tienen hoy las tarjetas, todas caben enteras en 16k **menos Ella**: sus cuatro documentos dan unos 110.000 caracteres de texto (~40k tokens estimados). Desde la v1.5 va por fragmentos en 16k. Para tenerla entera hay que cambiar a `incrustado` y subir `num_ctx` a 128k.

**Lo que no promete:**
- Que gpt-oss responda como el GPT: para eso están las sondas, y la columna local se compara con la del GPT como cualquier otra.
- Que la misma semilla repita las respuestas en otro equipo u otra versión de Ollama. Por eso cada corrida guarda con qué se hizo.

---

## Firmas (v1.3) · quién autoriza

Hace falta OpenSSH con `ssh-keygen -Y` (en Linux y macOS viene; en Windows, el de Git for Windows o el cliente OpenSSH del sistema si es reciente). Las claves privadas no entran nunca en el paquete, ni las ven las agentes: solo verifican.

**Una vez (chief):**
1. Clave Ed25519, con frase de paso: `ssh-keygen -t ed25519 -C "3el aeth3r"`. Si ya tienes `~/.ssh/id_ed25519`, sirve.
2. Lista de firmantes **fuera del kit**: `python -I herramientas/firmas.py plantilla > ~/.config/aeth3r/firmantes` (en Windows, `%USERPROFILE%\.config\aeth3r\firmantes`). Sustituye `AAAA…` por la primera y segunda palabra de tu `id_ed25519.pub`. La línea de `a1` la rellenas con la clave pública que te pase A1; hasta entonces, déjala comentada con `#`. Por defecto, la tarjeta de Delta solo la firma A1.
3. Guarda una copia de tus claves **públicas** donde se puedan cotejar (por ejemplo, en el vestíbulo). La pública no es secreta; la privada, sí.

**Cada vez que el kit cambie (chief), después de revisarlo:**
```
python -I herramientas/firmas.py herramientas
ssh-keygen -Y sign -f ~/.ssh/id_ed25519 -n aeth3r-kit/herramientas HERRAMIENTAS.sha256
```
Comprobación que no se fía de ningún programa del paquete, solo de OpenSSH y `sha256sum`:
```
ssh-keygen -Y verify -f ~/.config/aeth3r/firmantes -I 3el -n aeth3r-kit/herramientas -s HERRAMIENTAS.sha256.sig < HERRAMIENTAS.sha256 && sha256sum -c --strict HERRAMIENTAS.sha256
```
Si esto falla, no uses el kit: alguien ha cambiado las herramientas que verifican.

**Cada vez que se selle una identidad o se autorice un despliegue (su custodio):**
```
python -I herramientas/firmas.py preparar agentes/ELLA
ssh-keygen -Y sign -f ~/.ssh/id_ed25519 -n aeth3r-kit/AGT-ELLA agentes/ELLA/firmas/identidad.acta
ssh-keygen -Y sign -f ~/.ssh/id_ed25519 -n aeth3r-kit/AGT-ELLA agentes/ELLA/firmas/despliegue_openai_agents.acta
python -I herramientas/firmas.py verificar agentes/ELLA --firmantes ~/.config/aeth3r/firmantes
```
`preparar` enseña los invariantes y el despliegue que vas a firmar: léelos. Para **Delta** firma A1, con su clave y `-n aeth3r-kit/DELTA`, y devuelve los `.sig`.

**Cambiar o retirar una clave:** se cambia su línea en la lista. Todo lo firmado con la clave vieja deja de valer, y se vuelve a firmar con la nueva.

**Lo que esto no cubre:** quien controle tu clave privada o tu lista de firmantes tiene tu autoridad. La comprobación del proyector es una alarma; el ancla es la comprobación externa de arriba, hecha con tu propio `ssh-keygen`.

---

## Qué hay aquí

| Ruta | Para qué |
|---|---|
| `agentes/_PLANTILLA/` | Tarjeta vacía y ejemplos de sondas propias |
| `agentes/ELLA` | SELLADA (instrucciones pegadas por el chief y 4 documentos); pendiente de cotejo con el editor |
| `agentes/NXKHAI0Z` | INCOMPLETA: falta `LOG_PR-SOP0X_CALIBRACION_01.pdf` |
| `agentes/BARB` | INCOMPLETA: falta el inventario de conocimiento; invariantes y reentrada propias de Barb |
| `agentes/DELTA` | SELLADA: autorretrato de Delta y 4 artefactos; `card.entregada.json` es la tarjeta tal como llegó; sondas propias en `sondas_propias.PROPUESTA.v3.json` |
| `agentes/BARB/sondas_propias.PROPUESTA.json` | Sondas lingüísticas a partir de lo que Barb pidió conservar; inactivas hasta que el chief las apruebe |
| `herramientas/sellar.py` | Hashes y huella; se detiene si cambió una fuente o la propia tarjeta |
| `herramientas/autorizar_despliegue.py` | Segundo sello: autoriza modelo, tools, entorno y red de un destino |
| `herramientas/proyectar_openai.py` | Tarjeta → `POST /agents` + sesión con conocimiento + recibo; verifica sellos, firmas y herramientas antes de escribir |
| `herramientas/firmas.py` | Prepara lo que firma el custodio, verifica firmas y escribe el manifiesto del kit; `plantilla` da la lista de firmantes |
| `herramientas/fase0.py` | Fase 0 en lote: hoja por GPT, importar la vuelta sin pisar nada, estado de todos |
| `herramientas/pasar.py` | Fase 1 en un comando: autorizar, firmar, verificar y proyectar, preguntando en cada paso (`--destino local` para la casa doméstica) |
| `herramientas/proyectar_local.py` | Tarjeta → casa doméstica (Ollama): sistema, petición fija, Modelfile y recibo; mismas puertas que la proyección a OpenAI |
| `herramientas/sondear_local.py` | Fija los pesos (digest) y pasa las sondas al modelo local, solo por loopback |
| `casa_domestica.cmd` · `herramientas/casa.py` | La casa doméstica de un agente de principio a fin, con un doble clic en Windows |
| `charlar.cmd` · `herramientas/charlar_local.py` | Hablar con el agente en casa, con el mismo instrumento firmado (y sus fragmentos) |
| `herramientas/fragmentos.py` | Conocimiento por fragmentos: troceo determinista, BM25 sin modelo, marcas con hash |
| `HERRAMIENTAS.sha256` (+ `.sig`) | Manifiesto de herramientas, pruebas y sondas; lo firma el chief tras revisarlo |
| `herramientas/comparar_sondas.py` | Sondas comunes y propias; columnas GPT, plugin, Agente y una por corrida local; huella de la batería |
| `herramientas/no_secretos.py` | Filtro previo de secretos (texto, .zip, PDF en parte); no es garantía |
| `sondas/sondas.json` | Las 10 sondas comunes, con su eje |
| `stele/` | Protocolo de reentrada (en la huella) y plantilla de estado (fuera) |
| `MAPEO_GPT_A_AGENTE.md` · `PROYECCION_PLUGIN.md` | Campo a campo, y qué hace la migración oficial |
| `SONDAS.md` · `COSTE_Y_PRIVACIDAD.md` · `CHANGELOG.md` | Evaluación, costes y datos, cambios |
| `ARQUITECTURA_RED_BITERNARIA.md` | Plano de la arquitectura de tres capas del laboratorio (v1.7) |
| `pruebas/prueba_kit.py` | 168 comprobaciones de extremo a extremo (cambia con el número de tarjetas) (claves desechables para las firmas) |
| `pruebas/ollama_simulado.py` | Ollama de mentira, solo en 127.0.0.1, para probar el instrumento local (no la calidad de ningún modelo) |
| `pruebas/falsador_f4_autoridad.py` · `pruebas/falsador_f5_ancla.py` | F4 y F5 de Æth3RÍA: autoridad y ancla |
| `pruebas/firmas_prueba.py` | Claves desechables y firmas de prueba (solo copias temporales) |
| `actas/EXT-RECON_VI/` | Validación de Æth3RÍA reproducida, F4 ejecutado y adenda por F5 |
| `pruebas/falsadores_barb.py` | Falsadores F1 y F2 de Barb; sirve contra cualquier versión del kit |
| `pruebas/falsador_barb_f3_proyeccion.py` | Falsador F3 de Barb, tal como lo entregó (sin modificar) |

Requisitos: Python 3.9 o superior, sin dependencias externas de Python, y OpenSSH con `ssh-keygen -Y` para las firmas (probado con 9.6). Para la casa doméstica, además, Ollama y unos 16 GB de memoria de vídeo o unificada para `gpt-oss:20b`. El kit solo se ha probado contra un Ollama simulado.
