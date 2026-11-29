# Puente L0 — GCS (L0-GCS-Φ-001)

Nota forense del cruce **autenticación → autorización** del Funtor P_T
(`hermes-pt`) contra la Capa 0 real (Google Cloud Storage).
Fecha: 2026-06-21. Sello: `forensic_honesty` · `NOT_CRYPTOGRAPHICALLY_SECURE`
(la integridad de la credencial la garantiza GCP, no este repo).

## 0. Qué es y qué NO es

- **ES**: registro auditable de que una service account del proyecto puede
  autenticarse y escribir en GCS, y de cómo se acotó su capacidad sin riesgo.
- **NO es**: un servicio en producción, ni parte del tick/kernel, ni una capa
  con persistencia propia. Son tres scripts de verificación puntual. Ablación:
  borrarlos no cambia el comportamiento del metakernel (son decoración
  operativa, no esencial al sustrato) — pero documentan un hecho real.

## 1. Identidad

| Campo | Valor |
|---|---|
| Service account | `hermes-pt@aetheria-core-500100.iam.gserviceaccount.com` |
| Proyecto GCP | `aetheria-core-500100` |
| Credencial | Secret `GOOGLE_APPLICATION_CREDENTIALS_JSON` (cifrado, NUNCA archivo) |
| `private_key_id` activo | `85d5c457...` (rotado) |
| `private_key_id` quemado | `fefb76cb...` (revocado en GCP; inerte; sigue en historial git como ruido, decisión usuario 2026-06-21) |

## 2. Autenticación (prueba de vida) — `prueba_funtor.py`

Cargar el JSON **no valida nada** (solo parsea). La validación real es
`credentials.refresh(Request())`, que cruza la red al `token_uri` de OAuth2 y
obtiene la firma de Google.

```
token valido ANTES del refresh: False   <- cargar != validar
[NODE ALIVE] token emitido por OAuth2, expira ~1h
```

Esto prueba **autenticación** (la identidad existe y firma). NO prueba
autorización.

## 3. Autorización (escritura en L0) — `ping_funtor_gcs.py`

Prueba escalonada de menor a mayor privilegio. Resultado 2026-06-21:

```
[200] storage.buckets.list    OK -> 0 buckets
[200] storage.buckets.create  OK -> gs://aetheria-core-500100-funtor-ping
[200] storage.objects.create  OK -> .../ping_funtor.txt
```

Los **tres** pasos pasaron, incluido `buckets.create` (operación de admin) ⇒ la
cuenta tiene un Role amplio (`roles/editor`/`owner` o `storage.admin`), **NO es
de mínimo privilegio**.

Mapa permission→role usado en el reporte de fallos (por si en el futuro falla):

| Permission denegada | Role mínimo que la concede |
|---|---|
| `storage.buckets.list` | `roles/storage.admin` |
| `storage.buckets.create` | `roles/storage.admin` |
| `storage.objects.create` | `roles/storage.objectCreator` (o `objectAdmin`) |
| `storage.objects.get` / `.list` | `roles/storage.objectViewer` |

## 4. Mínimo privilegio (capa credencial) — `least_priv_y_cleanup.py`

Demostración **segura y reversible**: la misma SA pedida con scope
`devstorage.read_only` lee pero no escribe.

```
[200] list_buckets con scope read_only OK
[BLOQUEADO ESPERADO] Forbidden 403 .../upload/... -> escritura denegada
```

**Scope ≠ Role** (distinción crítica, no la borres):
- **Scope OAuth2**: acota qué puede hacer *este token*. Lo controlas al pedir la
  credencial. Reversible, cero riesgo. Es lo que demostramos.
- **Role IAM**: acota qué puede hacer *la cuenta* en el proyecto. Es el control
  duradero. Recortarlo desde el propio runtime con la propia SA puede
  **autobloquearla** (si pierde `setIamPolicy`). Por eso NO se hace por API aquí.

## 5. Recomendación de seguridad (pendiente, lado GCP)

Reducir el blast radius: en consola GCP → IAM & Admin → IAM → `hermes-pt` →
quitar el rol amplio y conceder `roles/storage.objectCreator` sobre el bucket
concreto que vaya a usar. Si una clave vuelve a filtrarse, el daño máximo es un
bucket, no el proyecto entero. (La clave vieja ya está contenida por revocación,
pero el patrón estructural sigue siendo over-privileged.)

## 6. Higiene aplicada

- `.gitignore` blinda `GOOGLE_APPLICATION_CREDENTIALS*.json`, `*service-account*.json`,
  `*-key.json`, `*.pem`, `*.p12`.
- Árbol sin `private_key` en texto plano (verificado por grep).
- Los tres scripts cargan desde el Secret, nunca de archivo, y no imprimen token
  ni clave.

## 7. Artefactos

| Script | Rol |
|---|---|
| `prueba_funtor.py` | Autenticación (token refresh real) |
| `ping_funtor_gcs.py` | Autorización (list/create/upload escalonado, mapa de roles) |
| `least_priv_y_cleanup.py` | Mínimo privilegio via scope + limpieza del bucket de prueba |
