from flask import Blueprint, request, jsonify

import functools
import hmac
import os

bp = Blueprint('omega', __name__)


# --- P10 (2026-10-26, 0p13 por encargo de 3El) -------------------------------
# /api/omega/heartbeat es el UNICO endpoint mutante de este blueprint (POST) y
# estaba SIN autenticacion de ningun tipo. Cierre en dos capas:
#
#   1. server.auth.require_auth, que ya existia en el proyecto (auth.py:149) y
#      no lo usaba NADIE (grep: solo su definicion).
#   2. Una comprobacion estricta ADICIONAL, porque require_auth tiene un camino
#      fail-OPEN que no cubre este caso:
#
#          if not db_available or not db_persist:
#              return f(*args, **kwargs)        # <- pasa SIN auth
#
#      Los comentarios de "Fase D4" cerraron el camino de EXCEPCION pero dejaron
#      abierto el de BD-no-disponible. Para un endpoint que MUTA estado, eso no
#      basta: si la BD se cae, el heartbeat queda abierto al mundo.
#
# No se modifica auth.py a proposito: cambiar require_auth afectaria a cualquier
# endpoint que lo adopte en el futuro, y esa es decision de 3El (ver P10 en
# PROPUESTAS_AUDITADAS_2026-10-26.md). Aqui se cierra solo esta puerta.
#
# Para operar el endpoint: definir el secreto OMEGA_HEARTBEAT_TOKEN en los
# Secrets del Repl y enviar la cabecera  X-Omega-Token: <valor>.
# Si el secreto NO esta definido, el endpoint responde 503 y NO ejecuta nada
# (fail-closed de verdad). Revertir = restaurar omega_bp.py.bak-20261026.

def _strict_write_guard(f):
    """Cierre fail-CLOSED para endpoints que mutan estado.

    Se aplica ENCIMA de require_auth. Exige un secreto compartido y, si no
    esta configurado, deniega: nunca deja pasar por falta de configuracion.
    """
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        esperado = os.environ.get('OMEGA_HEARTBEAT_TOKEN', '')
        if not esperado:
            return jsonify({
                'success': False,
                'error': 'Endpoint cerrado: falta configurar OMEGA_HEARTBEAT_TOKEN',
            }), 503
        recibido = request.headers.get('X-Omega-Token', '')
        if not hmac.compare_digest(recibido, esperado):
            return jsonify({'success': False, 'error': 'Token invalido o ausente'}), 401
        return f(*args, **kwargs)
    return decorated


try:
    from server.auth import require_auth
except Exception:  # pragma: no cover - si auth no carga, no se abre la puerta
    def require_auth(f):
        @functools.wraps(f)
        def decorated(*args, **kwargs):
            return jsonify({
                'success': False,
                'error': 'Subsistema de auth no disponible',
            }), 503
        return decorated
# -----------------------------------------------------------------------------


@bp.route('/api/omega/dashboard', methods=['GET'])
def omega_vortex_dashboard():
    try:
        from server.omega_vortex import get_omega_dashboard
        return jsonify(get_omega_dashboard())
    except Exception as e:
        return jsonify({
            'phase': 'ORDER', 'currentTick': 0, 'totalTicks': 367,
            'phaseProgress': 0, 'goldenFrequency': 1.618,
            'elapsedCycles': 0, 'portfolioValue': 558807,
            'projectedValue': 11350000, 'portfolio': [],
            'opportunity': 0, 'fundBalance': 558807,
            'totalValueGenerated': 0, 'totalEnergyConsumed': 0,
            'heartbeatCount': 0, 'recentActions': [],
            'error': str(e)
        })

@bp.route('/api/omega/heartbeat', methods=['POST'])
@require_auth
@_strict_write_guard
def omega_vortex_heartbeat():
    try:
        from server.omega_vortex import omega_heartbeat as do_heartbeat
        result = do_heartbeat()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/omega/portfolio', methods=['GET'])
def omega_vortex_portfolio():
    try:
        from server.omega_vortex import get_omega_portfolio
        return jsonify({'success': True, 'portfolio': get_omega_portfolio()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e), 'portfolio': []}), 500

@bp.route('/api/omega/valuation', methods=['GET'])
def omega_vortex_valuation():
    try:
        from server.omega_vortex import get_omega_valuation
        return jsonify(get_omega_valuation())
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/omega/offices', methods=['GET'])
def omega_offices():
    try:
        from server.omega_vortex import get_omega_vortex
        vortex = get_omega_vortex()
        offices_info = vortex.market.get_offices_info()
        coverage = {}
        for pid, patent in vortex.ip_portfolio.items():
            for office in patent.offices:
                if office not in coverage:
                    coverage[office] = []
                coverage[office].append(pid)
        return jsonify({
            'success': True,
            **offices_info,
            'patent_coverage': coverage,
            'total_filings': sum(len(p.offices) for p in vortex.ip_portfolio.values()),
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

