import secrets
import functools
from flask import request, jsonify


PROTECTED_PATH_PATTERNS = [
    '/cmd',
    '/command',
    '/api/kernel/materialize',
    '/api/kernel/breathe',
    '/api/kernel/generate-air',
    '/api/ecosystem/perturb',
    # Fase H4 (sesión 2026-05-06): proteger TODA mutación de quantum-market.
    # `_is_protected_path` ya excluye GET con early-return, así que este prefijo
    # cubre POST/PUT/DELETE/PATCH (register-patent, grant-patent, sell-license,
    # exchange, develop, license, track-usage) y deja libres los GET de lectura
    # (portfolio, assets, catalog, summary, asset/<id>, patent-office/<office>,
    # registrations). Sin esto, cualquier cliente con acceso al puerto podía
    # mutar estado de patentes/licencias sin Authorization.
    '/api/quantum-market/',
    # Fase D2 (sesión 2026-05-06): cerrar bypass auth via vortex orchestrator.
    # `/api/vortex/advance` (POST) → `advance_vortex()` →
    # `_attempt_real_patent_registration()` → `qm.register_patent(target.id, 'WIPO')`
    # cada 41 ticks. Sin este prefijo, cualquier cliente disparaba mutaciones
    # reales en QuantumMarket sin Authorization, equivalente al gap H4 pero
    # via ruta indirecta. `/api/vortex/status` sigue libre por early-return GET.
    # `/api/vortex/optimize` (POST) también queda gateado por consistencia
    # (no muta patentes hoy, pero es operación de control del orchestrator).
    '/api/vortex/',
    # Fase D3 (sesión 2026-05-06): cierre de bypass auth via heartbeat público.
    # Code review post-D2 detectó cadena: POST `/api/heartbeat` →
    # `execute_heartbeat()` → `_pulse_ssb_orchestrator()` → `advance_vortex()` →
    # `_attempt_real_patent_registration()` → `qm.register_patent(...)`. Cliente
    # sin token podía forzar ticks y mutar patentes reales (mismo gap que H4/D2
    # pero con un nivel más de indirección). Auditoría exhaustiva de los demás
    # endpoints `*/tick` (nexus-temporal, crystal, wallet, trinity-fuga, reloj):
    # ninguno toca `quantum_market` mutante, así que NO se gateán para evitar
    # romper UI/CLI sin necesidad. Solo `/api/heartbeat` requiere protección.
    '/api/heartbeat',
]

UNPROTECTED_PATH_PREFIXES = [
    '/status',
    '/entropy',
    '/api/kernel/status',
    '/api/persistence/',
    '/api/auth/',
]


def generate_system_token(db_persist, label="master", permissions="admin"):
    try:
        token = secrets.token_hex(32)
        db_persist.create_auth_token(token, label, permissions)
        return token
    except Exception as e:
        print(f"[AUTH] Failed to generate token: {e}")
        return None


def init_auth(app):
    try:
        db_persist = getattr(app, '_db_persist', None)
        db_available = getattr(app, '_db_available', False)

        if not db_available or not db_persist:
            print("[AUTH] Database not available — auth disabled")
            app.master_token = None
            return

        from server.persistence import get_conn
        with get_conn() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM system_auth_tokens")
            count = cur.fetchone()[0]

        if count == 0:
            token = generate_system_token(db_persist, label="master", permissions="admin")
            if token:
                app.master_token = token
                print("")
                print("=" * 60)
                print("  ÆTHER-OS MASTER AUTH TOKEN (first boot)")
                print("=" * 60)
                print(f"  {token}")
                print("=" * 60)
                print("  Save this token! It will not be shown again.")
                print("=" * 60)
                print("")
            else:
                app.master_token = None
        else:
            app.master_token = "[exists]"
            print("[AUTH] Auth tokens already configured")
    except Exception as e:
        print(f"[AUTH] Init failed (non-fatal): {e}")
        app.master_token = None


def _is_protected_path(path, method):
    if method == 'GET':
        return False

    for prefix in UNPROTECTED_PATH_PREFIXES:
        if path.startswith(prefix):
            return False

    for pattern in PROTECTED_PATH_PATTERNS:
        if pattern in path:
            return True

    return False


def check_auth_before_request(app):
    db_persist = getattr(app, '_db_persist', None)
    db_available = getattr(app, '_db_available', False)

    if not db_available or not db_persist:
        return None

    path = request.path
    method = request.method

    if not _is_protected_path(path, method):
        return None

    try:
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Authorization required', 'hint': 'Use Authorization: Bearer <token>'}), 401

        token = auth_header.replace('Bearer ', '')
        result = db_persist.validate_token(token)
        if not result:
            return jsonify({'error': 'Invalid or expired token'}), 401

        return None
    except Exception as e:
        # Fase D4 (sesión 2026-05-06): fail-CLOSED. El comportamiento previo
        # capturaba toda excepción y dejaba pasar la request, lo que convertía
        # un fallo transitorio de DB/validate_token en un bypass auth para los
        # endpoints protegidos. Devolvemos 503 (servicio no disponible) en vez
        # de 401 para distinguir "auth roto operacionalmente" de "token mal".
        print(f"[AUTH] Check failed (fail-closed): {e}")
        return jsonify({'error': 'Auth subsystem unavailable', 'detail': str(e)}), 503


def require_auth(f):
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        try:
            from flask import current_app
            db_persist = getattr(current_app, '_db_persist', None)
            db_available = getattr(current_app, '_db_available', False)

            if not db_available or not db_persist:
                return f(*args, **kwargs)

            auth_header = request.headers.get('Authorization', '')
            if not auth_header.startswith('Bearer '):
                return jsonify({'error': 'Authorization required'}), 401

            token = auth_header.replace('Bearer ', '')
            result = db_persist.validate_token(token)
            if not result:
                return jsonify({'error': 'Invalid token'}), 401

            return f(*args, **kwargs)
        except Exception as e:
            # Fase D4 (sesión 2026-05-06): fail-CLOSED también en el decorador
            # para cerrar el mismo bypass que en check_auth_before_request.
            print(f"[AUTH] Decorator check failed (fail-closed): {e}")
            return jsonify({'error': 'Auth subsystem unavailable', 'detail': str(e)}), 503
    return decorated


def validate_ws_token(token):
    try:
        from server.persistence import persistence as db_persist
        if not token:
            return False
        result = db_persist.validate_token(token)
        return result is not None
    except Exception:
        return False
