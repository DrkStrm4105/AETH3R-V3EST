# STELE — Analizador de Carpetas

**Qué es esto.** La memoria conceptual entre sesiones de este proyecto MÁS el protocolo de disciplina con el que un agente debe trabajarlo. No es documentación de código (eso envejece y vive en `replit.md` / git): es la capa ontológica — tesis, invariantes vivos, distinciones que no hay que recolapsar, decisiones durables, tensiones abiertas — y las reglas de conducta del agente.

**Cómo invocarla:** escribe "Invoca STELE" en el chat → el agente lee este archivo, adopta el protocolo §B y resume el estado §E antes de tocar nada.

**Prioridad ante conflicto:** la estela manda en lo ontológico; el código/tests reales mandan en lo factual. Si la estela contradice al filesystem, gana el filesystem y se corrige la estela.

**Regla #0 (no negociable):** nada se presume seguro/correcto/completo. La seguridad y la corrección se DEMUESTRAN, no se afirman.

---

## §A. Identidad de esta estela

- **Proyecto:** Analizador de Carpetas (Folder Analyzer)
- **Una frase de qué es:** una app de escritorio que escanea una carpeta y muestra el tamaño de cada subcarpeta más un desglose **recursivo** de tipos de archivo y sus tamaños (incluyendo todas las subcarpetas).
- **Tesis fundacional:** análisis de tamaño de carpetas **100% local** — nada se sube a ningún servidor; los tamaños se calculan en la máquina del usuario. Si esto cae (si algo se subiera o calculara remotamente), cae el proyecto.
- **Stack real (lo que CORRE):** monorepo pnpm · Node.js 24 · TypeScript 5.9 · UI React + Vite · shell de escritorio Electron (main + preload, empaquetado con electron-builder; main/preload bundleados por esbuild). App auto-contenida: sin API server ni base de datos.
- **Cómo se arranca / cómo se testea:**
  - Web preview: `pnpm --filter @workspace/folder-analyzer run dev`
  - Electron en dev: `pnpm --filter @workspace/folder-analyzer run electron:dev`
  - Build .exe (Windows): `pnpm --filter @workspace/folder-analyzer run electron:pack:win`
  - Typecheck del artefacto: `pnpm --filter @workspace/folder-analyzer run typecheck` · todo: `pnpm run typecheck`
  - **No hay suite de tests automatizada**; la verificación es typecheck + prueba manual (web y Electron).
- **Última revisión de esta estela:** 2026-06-20.

## §B. Protocolo de operador (cómo trabajar este proyecto)

Reglas de conducta del agente. Ajustar el rigor, pero no borrar las que protegen la honestidad.

1. **Forensic-honesty antes que false-positive.** Si la evidencia no permite afirmar algo, NO se afirma. Corregir también las propias inferencias.
2. **Spec/contrato primero, código después.** Decidir el contrato antes de escribir. Cierres formales con revisión (architect / code review) para features mayores.
3. **No ejecutar acciones destructivas/irreversibles sin orden explícita.** Borrar archivos, swaps de librería, reorganizar carpetas: proponer, explicar consecuencias, esperar autorización.
4. **Carga de prueba criptográfica invertida.** Toda barrera/secreto es inseguro por defecto hasta demostrarlo. Declarar `NOT CRYPTOGRAPHICALLY SECURE` donde aplique. (Hoy la app no maneja secretos ni confidencialidad — si eso cambia, esta regla entra en juego.)
5. **Verificar TODO material externo contra el repo real antes de actuar.** Specs/auditorías/mapas pegados pueden describir OTRO sustrato (versión vieja, otro proyecto). Comprobar con búsqueda; actuar solo sobre lo confirmado.
6. **Ley de Ablación.** Lo esencial sobrevive a su eliminación. Si borrar algo no cambia nada, era decoración. Clasificar esencial / acoplado / decoración antes de defender que algo se quede.
7. **No duplicar.** Antes de crear un módulo, buscar si la capacidad ya existe (la lógica de árbol vive en `folderTree.ts` y se comparte entre web y Electron — no reimplementar por modo).
8. **Ley anti-burocracia.** No crear archivo nuevo salvo que reduzca complejidad, fije una decisión o evite pérdida futura. Informes/auditorías → al chat, no como archivo.
9. **Estilo de comunicación:** español, claro, crítico, sin emojis. La copia de UI va en español.

## §C. Invariantes conceptuales vivos

- **Nada se sube; todo cálculo de tamaño es local.** — Es la tesis de privacidad/confianza. Cualquier subida o cálculo remoto la rompe.
- **La agregación de tipos de archivo por carpeta es RECURSIVA (incluye todas las subcarpetas), en ambos modos.** — Es el requisito central. Una agregación no recursiva sería un producto distinto y menor.
- **Los dos modos de ejecución deben preservar semántica idéntica de agregación.** — Electron (Node `fs`) y web (`<input webkitdirectory>`) pueden diferir en cómo obtienen los archivos, pero el árbol resultante y los totales deben coincidir; la lógica vive una sola vez en `folderTree.ts`.

## §D. Distinciones que NO hay que recolapsar

- **Volumen montado (USB/SD/HDD externo) ≠ dispositivo MTP/WPD (teléfono/cámara).** — Los volúmenes montados tienen ruta de filesystem y SON legibles por Node `fs` y el navegador; los MTP/WPD no tienen letra de unidad y NO son legibles. Fusionarlos = prometer en falso que se puede escanear un teléfono. Ver `.agents/memory/mtp-device-detection.md`.
- **Modo escritorio (Electron) ≠ modo web.** — El selector de carpetas del navegador (`webkitdirectory` / `showDirectoryPicker`) es **solo escritorio**: NO funciona en Chrome de Android ni navegadores móviles. No prometer soporte de carpetas en móvil.
- **Electron main = CommonJS ≠ resto del paquete (ESM).** — `package.json` tiene `"type": "module"`, así que esbuild emite `.cjs` para main/preload. Tratar el main como ESM falla en arranque con "require is not defined".

## §E. Estado conceptual de la fase actual

- **Dónde está el proyecto hoy:** funcional en ambos modos. Vistas Lista/Treemap (treemap por defecto), resumen y desglose global de tipos, tutorial interactivo (auto-arranque la 1ª vez), detección de unidades en escritorio con aviso MTP. Recién terminada una remediación de vulnerabilidades de dependencias (electron, vite, undici, markdown-it, js-yaml, qs, @babel/core, esbuild actualizados).
- **Próximo paso comprometido:** ninguno fijado aún.
- **Decisiones del usuario pendientes:** ninguna conocida.

## §F. Decisiones abstractas vivas

- **El .exe de Windows es requisito duro.** — Why: el usuario lo pidió explícitamente (no basta la web). — Cómo aplica: cualquier cambio debe mantener viable el build de Electron, no solo el web.
- **El instalador de archivo único de Windows se construye en Windows/wine; en este sandbox Linux la salida fiable es `release/win-unpacked/`.** — Why: los targets `nsis`/`portable` se atascan sin Windows. — Cómo aplica: al "construir el .exe" en Linux, entregar/probar `win-unpacked`, no prometer el instalador.
- **Sin navegación MTP nativa (sin native deps).** — Why: añadir librerías MTP nativas complica el build y el empaquetado. — Cómo aplica: los teléfonos se listan como detectados-pero-no-legibles con workaround "copia a PC / usa lector de SD", nunca se intenta leerlos.
- **App auto-contenida: sin API server ni base de datos.** — Why: todo el cálculo es local y privado. — Cómo aplica: rechazar añadir backend salvo orden explícita que cambie la tesis.

## §G. Tensiones no resueltas

- **Escaneo desde teléfono/móvil.** — El usuario ha esperado repetidamente que funcione desde un teléfono (primero por USB = MTP, luego Chrome de Android). Hoy es imposible por diseño de la plataforma; la respuesta es desktop-first + copiar a PC / lector de SD. Si en el futuro se quiere "soporte móvil", requiere **firma del usuario** sobre un enfoque nuevo (p. ej. una app nativa Android distinta), no es un bug a arreglar.

## §H. Glosario operacional

- **MTP / WPD** — Media Transfer Protocol / Windows Portable Devices: cómo teléfonos y cámaras exponen almacenamiento por USB. Sin letra de unidad, no es un filesystem real, no legible por Node `fs` ni navegador.
- **Treemap** — vista de rectángulos dimensionados por bytes, con drill-down (clic en carpeta para entrar, breadcrumb para volver). Vista por defecto.
- **win-unpacked** — carpeta de app Electron ejecutable; salida de build fiable en el sandbox Linux (dentro se ejecuta `Analizador de Carpetas.exe`).
- **Modo escritorio / Modo web** — los dos modos de ejecución; el footer muestra cuál está activo.

## §I. Bitácora de revisiones de la estela

Solo entradas por SALTOS DE ABSTRACCIÓN, no por cada commit.

| Fecha | Cambio conceptual | Autorizado por |
| --- | --- | --- |
| 2026-06-20 | Nacimiento de la estela: identidad, invariantes (local-only, agregación recursiva, paridad de modos), distinciones (volumen vs MTP, escritorio vs web, CJS vs ESM), decisiones durables y la tensión de escaneo móvil. | usuario |
