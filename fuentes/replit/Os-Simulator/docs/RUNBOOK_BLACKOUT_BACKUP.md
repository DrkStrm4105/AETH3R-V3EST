# RUNBOOK — Backup ante Blackout Masivo

**Barcode:** RUNBOOK-BLACKOUT-Φ-001
**Relacionado con:** BLACKOUT-Φ-001 (`docs/PROMPT_MAESTRO_REPLICACION.md`)
**Script:** `scripts/blackout_backup.py`
**Fecha:** 2026-08-15

---

## 0. Por que existe este runbook

`PROMPT_MAESTRO_REPLICACION.md` (BLACKOUT-Φ-001) es una semilla de reconstruccion
por invariantes y specs. Su §0 advierte explicitamente que NO es un backup: los 1145
tests, el codigo exacto y las cicatrices no se recuperan de un prompt.

Este runbook materializa la preservacion real: artefactos fisicos que permiten
restaurar el sistema a un estado operativo conocido sin depender de Replit ni de
ningun prompt de reconstruccion.

---

## 1. Que genera el script

El script `scripts/blackout_backup.py` produce tres artefactos en un directorio
de salida con timestamp:

| Artefacto | Contenido |
|---|---|
| `aeth3r_db.dump` | Dump completo de PostgreSQL en formato custom (comprimido, restaurable con `pg_restore`). |
| `aeth3r_repo.bundle` | Bundle git con TODA la historia de ramas y tags. Restaurable con `git clone` o `git bundle unbundle`. |
| `secrets_manifest.txt` / `.json` | Inventario de secretos: SOLO nombres y proposito. NUNCA valores. |
| `SHA256SUMS` | Checksums SHA-256 de `aeth3r_db.dump` y `aeth3r_repo.bundle`. Verificar con `sha256sum -c SHA256SUMS` tras cualquier transferencia. |
| `INDICE_BACKUP.txt` | Resumen del backup: timestamp, artefactos y tamanos. |

---

## 2. Pre-requisitos

- `pg_dump` y `pg_restore` instalados y en PATH (paquete `postgresql-client`).
- Variable de entorno `DATABASE_URL` definida con la cadena de conexion PostgreSQL.
- El directorio de trabajo debe ser un repositorio git valido.
- Python 3.10 o superior.

El script es fail-closed: aborta con error explicito si cualquiera de estas
condiciones no se cumple. No hay fallbacks silenciosos.

`pg_restore` es obligatorio (igual que `pg_dump`): el script necesita
`pg_restore --list` para verificar la integridad del dump recien generado.
Ambos suelen incluirse en el mismo paquete `postgresql-client`.

---

## 3. Ejecucion

### Forma basica (directorio de salida con timestamp automatico)

```bash
python3 scripts/blackout_backup.py
```

Genera: `./backup_blackout_20260815T120000Z/`

### Con directorio de salida especifico

```bash
python3 scripts/blackout_backup.py --output-dir /ruta/a/backup_seguro/
```

### Verificacion de integridad automatica

El script ejecuta **automaticamente** dos verificaciones justo tras generar los artefactos:

1. `pg_restore --list aeth3r_db.dump` — confirma que el dump PostgreSQL es legible.
2. `git bundle verify aeth3r_repo.bundle` — confirma que el bundle git es valido.

Si cualquiera de las dos falla:
- El script aborta con un mensaje de error explicito.
- **Elimina el directorio de salida completo** para no dejar artefactos silenciosamente corruptos.
- El operador debe investigar la causa antes de volver a intentarlo.

Un backup que pasa estas dos verificaciones es fiable para restaurar. Uno que las falla no debe usarse.

### Verificacion rapida tras la ejecucion

```bash
ls -lh backup_blackout_*/
cat backup_blackout_*/INDICE_BACKUP.txt
```

### Verificar checksums tras una transferencia

El script escribe un archivo `SHA256SUMS` en el directorio de backup cubriendo
`aeth3r_db.dump` y `aeth3r_repo.bundle`. Tras copiar los artefactos a
almacenamiento externo, verificar que la transferencia fue fiel:

```bash
cd backup_blackout_<timestamp>/
sha256sum -c SHA256SUMS
```

Resultado esperado (ambas lineas deben terminar en `OK`):

```
aeth3r_db.dump: OK
aeth3r_repo.bundle: OK
```

Cualquier linea que termine en `FAILED` indica corrupcion o transferencia
incompleta — no usar esos artefactos para restaurar.

### Verificar integridad manualmente (si es necesario)

Normalmente innecesario porque el script ya lo hace. Util para comprobar
artefactos generados por versiones anteriores del script:

```bash
pg_restore --list backup_blackout_*/aeth3r_db.dump
git bundle verify backup_blackout_*/aeth3r_repo.bundle
```

Ambos deben responder sin errores.

---

## 4. Donde guardar los artefactos

Los artefactos generados deben copiarse a almacenamiento EXTERNO a Replit.
Replit no es almacenamiento de backup: un blackout que afecta al entorno
Replit puede afectar a los artefactos que solo viven en el. Opciones recomendadas
(en orden de preferencia):

1. **Almacenamiento cifrado local**: disco externo cifrado (VeraCrypt, LUKS).
   Transferir con `scp` o descarga directa desde Replit.
2. **Repositorio privado externo** (GitHub, GitLab, Gitea propio): el bundle git
   puede subirse como release asset o como archivo adjunto a un tag.
3. **Almacenamiento en la nube con cifrado en reposo**: S3, GCS, Backblaze B2.
   El dump de PostgreSQL contiene datos sensibles — cifrar antes de subir
   (p. ej. `gpg --symmetric aeth3r_db.dump`).
4. **Copia en frio**: imprimir o guardar en USB el manifiesto de secretos
   (recordar que solo contiene nombres, no valores).

Frecuencia recomendada: antes de cambios estructurales grandes, tras cada
sprint importante, y como minimo una vez al mes.

---

## 5. Restauracion desde los artefactos

> **REGLA DE ORO:** no ejecutar `pg_restore --dbname` directamente.
> Usar siempre `scripts/blackout_restore.py`, que verifica la integridad
> del dump **antes** de modificar la base de datos destino.
> Un dump corrupto detectado aqui evita una BD corrupta irrecuperable.

### 5.0 Verificar integridad antes del restore (OBLIGATORIO)

El script `scripts/blackout_restore.py` encapsula los pasos 5.1 y 5.2
en el orden correcto: verificacion primero, restore despues.

```bash
# Restore verificado (BD nueva)
createdb aeth3r_db_restored
python3 scripts/blackout_restore.py \
    --dump-file /ruta/al/aeth3r_db.dump \
    --dbname aeth3r_db_restored

# Restore verificado (BD existente, limpiar antes)
python3 scripts/blackout_restore.py \
    --dump-file /ruta/al/aeth3r_db.dump \
    --dbname aeth3r_db_restored \
    --clean

# Con verificacion del bundle git ademas del dump
python3 scripts/blackout_restore.py \
    --dump-file /ruta/al/aeth3r_db.dump \
    --dbname aeth3r_db_restored \
    --bundle-file /ruta/al/aeth3r_repo.bundle
```

El script aborta con error explicito si `pg_restore --list` falla sobre
el dump. La base de datos NO se modifica en ese caso.

### 5.1 Restaurar el repositorio git

```bash
# Verificar integridad del bundle antes de usarlo
git bundle verify /ruta/al/aeth3r_repo.bundle

# Opcion A: clonar directamente desde el bundle
git clone aeth3r_repo.bundle aeth3r-os-restored/

# Opcion B: iniciar repo vacio y aplicar el bundle
mkdir aeth3r-os-restored && cd aeth3r-os-restored
git init
git bundle unbundle /ruta/al/aeth3r_repo.bundle
git checkout main
```

### 5.2 Restaurar la base de datos PostgreSQL

**Usar `scripts/blackout_restore.py` (ver §5.0).** No invocar
`pg_restore --dbname` directamente sin verificar la integridad primero.

Si por alguna razon se necesita la invocacion manual, ejecutar siempre
`pg_restore --list` primero y no continuar si falla:

```bash
# 1. Verificar integridad (OBLIGATORIO)
pg_restore --list aeth3r_db.dump

# 2. Solo si el paso anterior tiene exito, restaurar
createdb aeth3r_db_restored
pg_restore --dbname=aeth3r_db_restored --no-password aeth3r_db.dump

# Verificar
psql aeth3r_db_restored -c "\dt"
```

### 5.3 Re-emitir los secretos

Consultar `secrets_manifest.txt` (o `secrets_manifest.json`) para ver la lista
de secretos que deben volver a configurarse. El manifiesto indica el nombre, el
proposito y si el secreto es obligatorio para operar.

Los valores de los secretos NO estan en ningun artefacto de backup. Deben
obtenerse de la fuente original (proveedor de API, generacion nueva de clave, etc.)
y configurarse en el nuevo entorno Replit como Secrets.

Secretos obligatorios para arrancar el sistema:

- `DATABASE_URL` — cadena de conexion a la BD restaurada.
- `SESSION_SECRET` — clave nueva o la misma si se conservo fuera de banda.

Secretos opcionales (degradan funcionalidad si faltan, no impiden arranque):

- `AI_INTEGRATIONS_OPENAI_API_KEY`
- `AI_INTEGRATIONS_OPENAI_BASE_URL`
- `AI_INTEGRATIONS_GEMINI_API_KEY`
- `AI_INTEGRATIONS_GEMINI_BASE_URL`
- `AI_INTEGRATIONS_OPENROUTER_API_KEY`
- `AI_INTEGRATIONS_OPENROUTER_BASE_URL`

### 5.4 Verificar el sistema restaurado

Una vez configurados los secretos y la BD:

```bash
# Instalar dependencias
npm install
pip install -r requirements.txt  # o el mecanismo vigente

# Ejecutar la suite completa de tests
bash -lc 'export LD_LIBRARY_PATH=$(gcc --print-file-name=libstdc++.so.6 | xargs dirname); python3 -m unittest discover -s tests -p "test_*.py"'
```

Resultado esperado: 1145 OK, 1 skipped (segun estado 2026-08-15).
Si el numero difiere, consultar `docs/STELE_MEMORY.md` y `replit.md` para
entender cambios posteriores al ultimo backup.

### 5.5 Arrancar la aplicacion

```bash
npm run dev
```

---

## 6. Errores comunes y solucion

| Error | Causa | Solucion |
|---|---|---|
| `pg_dump no encontrado en PATH` | postgresql-client no instalado | `sudo apt-get install postgresql-client` o equivalente nix |
| `DATABASE_URL no esta definida` | Variable de entorno ausente | Definir `DATABASE_URL` en el entorno o en `.env` |
| `no es un repositorio git valido` | Ejecutar desde fuera del repo | Ejecutar desde la raiz del proyecto |
| `pg_dump: error de autenticacion` | URL incorrecta o BD caida | Verificar que la BD este activa y la URL sea correcta |
| `git bundle verify` falla | Bundle corrupto o transferencia incompleta | Repetir la transferencia; verificar checksum del archivo |

---

## 7. Notas de seguridad

- El dump de PostgreSQL puede contener datos sensibles de usuarios. Cifrar
  antes de almacenar externamente.
- El bundle git incluye el historial completo, incluyendo cualquier dato que
  alguna vez haya estado en el repo. Tratar con el mismo cuidado que el dump.
- El manifiesto de secretos es el unico artefacto seguro para almacenar sin
  cifrado adicional: solo contiene nombres, nunca valores.
- NUNCA ejecutar `scripts/blackout_backup.py` con redireccion a un log publico
  o compartido: aunque el script no vuelca valores, los mensajes de error de
  herramientas externas (pg_dump) podrian filtrar fragmentos de la URL.

---

## 8. Mantenimiento del runbook

Actualizar este runbook cuando:

- Cambie el esquema de la BD de forma incompatible hacia atras.
- Se añadan o eliminen secretos obligatorios.
- Cambie la version minima de Python o PostgreSQL requerida.
- El numero de tests esperados cambie significativamente.

Referencia cruzada: `docs/SPEC_INDEX.md` fila RUNBOOK-BLACKOUT-Φ-001.

---

## 9. Automatizacion pre-merge

El backup se ejecuta automaticamente antes de crear merge commits mediante
un **hook git `pre-merge-commit`** instalado localmente en el repositorio.

### 9.1 Como funciona el hook

El hook `pre-merge-commit` es una capacidad nativa de git >= 2.24.
Git lo ejecuta automáticamente justo antes de crear un merge commit.
Si el hook termina con exit != 0, git aborta el merge — merge gate real,
sin depender de la memoria del operador.

```
git merge <rama>
  └─ git invoca .git/hooks/pre-merge-commit
       └─ scripts/pre_merge_backup.sh
            ├─ scripts/blackout_backup.py   (dump + bundle + manifiesto)
            └─ scripts/upload_backup_to_gcs.py  (si GCS configurado)
```

Nota: fast-forward merges no crean un merge commit y no disparan el hook.
Para merges importantes usar siempre `git merge --no-ff <rama>`.

### 9.2 Instalacion del hook (activacion obligatoria)

```bash
# Instalar (o actualizar) el hook en este repositorio
bash scripts/install_pre_merge_hook.sh
```

El script es idempotente: si el hook ya está instalado y actualizado,
no hace nada. `scripts/post-merge.sh` lo llama automaticamente tras
cada tarea del agente, por lo que el hook se mantiene actualizado.

Verificar que el hook está activo:

```bash
ls -la .git/hooks/pre-merge-commit
# Debe existir y ser ejecutable
```

### 9.3 Que hace el orquestador pre_merge_backup.sh

| Paso | Script | Obligatorio |
|---|---|---|
| 1. Genera backup local (dump + bundle + manifiesto) | `blackout_backup.py` | Siempre |
| 2. Verifica integridad (pg_restore --list, git bundle verify) | dentro de blackout_backup.py | Siempre |
| 3. Sube artefactos a GCS | `upload_backup_to_gcs.py` | Solo si `GOOGLE_APPLICATION_CREDENTIALS_JSON` está definida |

Disciplina fail-closed: cualquier fallo en los pasos 1-2 aborta con `exit 1`
y el merge es cancelado. El paso 3 también es fail-closed cuando la
credencial está presente.
Si la credencial NO está configurada, el script emite una advertencia y
continua con exit 0 — el backup local es válido pero solo vive en Replit.

### 9.4 Variables de entorno para la automatizacion

| Variable | Obligatoria | Proposito |
|---|---|---|
| `DATABASE_URL` | Sí | Cadena de conexion PostgreSQL para pg_dump |
| `GOOGLE_APPLICATION_CREDENTIALS_JSON` | No | JSON completo de la service account GCS; activa la subida remota |
| `BLACKOUT_BUCKET` | No (default: `aetheria-core-500100-backups`) | Nombre del bucket GCS destino (debe existir previamente) |
| `BLACKOUT_PREFIX` | No (default: `blackout/`) | Prefijo de ruta dentro del bucket |
| `BLACKOUT_KEEP_LOCAL` | No (default: `2`) | Cuántos directorios `backup_blackout_*` locales conservar tras una subida GCS exitosa. `0` = conservar todos. Solo aplica cuando GCS está configurado; ver §9.10. |

### 9.5 Configurar GOOGLE_APPLICATION_CREDENTIALS_JSON y el bucket GCS

El bucket de destino debe existir antes de ejecutar la subida.
El uploader no intenta crear el bucket: si no existe o los permisos
son insuficientes, aborta con error claro.

La service account (`hermes-pt@aetheria-core-500100.iam.gserviceaccount.com`,
documentada en `docs/L0_GCS_BRIDGE.md`) necesita solo
`roles/storage.objectCreator` sobre el bucket de destino.
No requiere `storage.admin` ni privilegios de creacion de buckets.

```bash
# Preparar el bucket (una vez, desde consola GCP o gcloud)
gcloud storage buckets create gs://aetheria-core-500100-backups \
    --location=us-central1 --uniform-bucket-level-access

gcloud storage buckets add-iam-policy-binding gs://aetheria-core-500100-backups \
    --member="serviceAccount:hermes-pt@aetheria-core-500100.iam.gserviceaccount.com" \
    --role="roles/storage.objectCreator"

# En Replit: Secrets → añadir GOOGLE_APPLICATION_CREDENTIALS_JSON
# Valor: JSON completo de la service account (nunca en archivo)
```

### 9.6 Ejecucion manual (cuando el hook no está activo o en CI)

```bash
# Forma basica (requiere DATABASE_URL en el entorno)
bash scripts/pre_merge_backup.sh

# Con bucket GCS alternativo
BLACKOUT_BUCKET=mi-bucket bash scripts/pre_merge_backup.sh

# Patron pre-merge manual (si no se usa el hook)
bash scripts/pre_merge_backup.sh && git merge --no-ff <rama-origen>
```

### 9.7 Estructura de los artefactos en GCS

```
gs://<bucket>/blackout/backup_blackout_<timestamp>/
    aeth3r_db.dump
    aeth3r_repo.bundle
    secrets_manifest.json
    secrets_manifest.txt
    SHA256SUMS
    INDICE_BACKUP.txt
```

El uploader usa una precondición de creación (`if_generation_match=0`) para cada
objeto. Si el destino ya existe, la subida falla explícitamente y no reemplaza el
backup anterior; vuelve a ejecutar con un nombre de backup o prefijo nuevo.

### 9.8 Cadencia recomendada

| Evento | Accion |
|---|---|
| Merge estructural (refactor, cambio de BD) | Hook dispara automaticamente con `git merge --no-ff` |
| Merge de sprint importante | Hook dispara automaticamente con `git merge --no-ff` |
| Mantenimiento mensual sin merges | `bash scripts/pre_merge_backup.sh` manual |
| Cambio en secretos obligatorios | `bash scripts/pre_merge_backup.sh` preventivo |

### 9.9 Scripts relevantes

| Script | Descripcion |
|---|---|
| `scripts/install_pre_merge_hook.sh` | Instala el hook en `.git/hooks/` (idempotente) |
| `scripts/hooks/pre-merge-commit` | Fuente versionada del hook git (invoca pre_merge_backup.sh) |
| `scripts/pre_merge_backup.sh` | Orquestador: backup local + subida GCS opcional + limpieza de retención |
| `scripts/blackout_backup.py` | Genera los artefactos locales (dump + bundle + manifiesto) |
| `scripts/upload_backup_to_gcs.py` | Sube artefactos a bucket GCS pre-existente (objectCreator) |
| `scripts/blackout_restore.py` | Restaura desde los artefactos (ver §5) |

---

### 9.10 Política de retención local (prevención de llenado de disco)

Cada ejecución de `pre_merge_backup.sh` crea un directorio `backup_blackout_<timestamp>/`
en la raíz del repositorio. Sin una política de retención, estos directorios se acumulan
con el tiempo y pueden agotar el espacio disponible.

**Comportamiento por defecto:** tras una subida GCS exitosa, el script conserva los
**2 directorios más recientes** y elimina el resto.

**La limpieza solo se activa cuando GCS está configurado.** Si
`GOOGLE_APPLICATION_CREDENTIALS_JSON` no está definida (subida omitida), no se
elimina ningún directorio local — el operador debe gestionar el almacenamiento
manualmente.

#### Configuración

| Mecanismo | Ejemplo | Efecto |
|---|---|---|
| Flag `--keep-local N` | `bash scripts/pre_merge_backup.sh --keep-local 3` | Conservar los 3 directorios más recientes |
| Env var `BLACKOUT_KEEP_LOCAL` | `BLACKOUT_KEEP_LOCAL=5 bash scripts/pre_merge_backup.sh` | Conservar los 5 directorios más recientes |
| `BLACKOUT_KEEP_LOCAL=0` | `BLACKOUT_KEEP_LOCAL=0 bash scripts/pre_merge_backup.sh` | Desactivar limpieza — conservar todos |
| Sin configurar (defecto) | `bash scripts/pre_merge_backup.sh` | Conservar los 2 más recientes |

El flag `--keep-local` tiene precedencia sobre la variable de entorno si ambos se especifican.

#### Ejemplos

```bash
# Defecto (keep-local=2): conserva los 2 más recientes tras subida GCS
bash scripts/pre_merge_backup.sh

# Conservar los últimos 5 directorios locales
bash scripts/pre_merge_backup.sh --keep-local 5

# Via variable de entorno (útil en cron)
BLACKOUT_KEEP_LOCAL=3 bash scripts/pre_merge_backup.sh

# Sin limpieza local (el operador gestiona el espacio manualmente)
BLACKOUT_KEEP_LOCAL=0 bash scripts/pre_merge_backup.sh
```

#### Orden de eliminación

Los directorios se ordenan alfabéticamente por nombre (el timestamp ISO-8601 en el
nombre garantiza orden cronológico). Se eliminan primero los más antiguos hasta que
solo queden N.

#### Cron con retención automática

Ejemplo de entrada crontab para backup diario con retención de 3 copias locales:

```cron
0 2 * * * DATABASE_URL=... GOOGLE_APPLICATION_CREDENTIALS_JSON=... BLACKOUT_KEEP_LOCAL=3 bash /ruta/al/repo/scripts/pre_merge_backup.sh >> /var/log/blackout_backup.log 2>&1
```

> **Nota de seguridad:** no incluir valores de secretos directamente en el crontab.
> Usar un fichero de entorno cifrado o el mecanismo de secretos del sistema operativo.
