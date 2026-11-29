"""QuantumMarket Blueprint — APIs de Portfolio de Propiedad Intelectual.

Extraído de app.py (refactor para reducir tamaño del monolito).

Cubre dos módulos del core, ontológicamente distintos (fase A1, sesión 2026-05-06):
  - aeth3r_core.L7_state.intellectual_portfolio (IntellectualPortfolio):
    portfolio narrativo in-memory de 11 activos simbólicos (QM-001..QM-011),
    aritmética Decimal, AIR backing, crecimiento aureo PHI. 4 endpoints:
    /portfolio /assets /develop /license
  - aeth3r_core.L4_swarm.quantum_market (QuantumMarket):
    mercado operacional DB-backed de 22 patentables reales con persistencia
    Postgres, snapshot+rollback, contrato PATENT_GRANTED ⟺ ≥1 GRANTED.
    10 endpoints: /catalog /summary /asset/<id> /register-patent /grant-patent
    /sell-license /exchange /patent-office/<office> /track-usage /registrations

Proxies registrados en server/routes.ts → http://localhost:5001
"""
from flask import Blueprint, request, jsonify

bp = Blueprint('quantum_market', __name__)


# ============================================================
# INTELLECTUAL PORTFOLIO L7 — narrativo in-memory (11 activos QM-XXX)
# Fase A1 (2026-05-06): renombrado de QuantumMarket → IntellectualPortfolio
# para hacer explícita la divergencia ontológica respecto a L4_swarm.
# ============================================================

@bp.route('/api/quantum-market/portfolio', methods=['GET'])
def quantum_market_portfolio():
    """Resumen completo del portfolio narrativo L7 (11 activos QM-XXX)."""
    try:
        from aeth3r_core.L7_state.intellectual_portfolio import get_intellectual_portfolio
        portfolio = get_intellectual_portfolio()
        summary = portfolio.get_portfolio_summary()
        return jsonify({'success': True, **summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/assets', methods=['GET'])
def quantum_market_assets():
    """Todos los activos del portfolio narrativo L7."""
    try:
        from aeth3r_core.L7_state.intellectual_portfolio import get_intellectual_portfolio
        portfolio = get_intellectual_portfolio()
        assets = portfolio.get_all_assets()
        return jsonify({
            'success': True,
            'assets': assets,
            'total_value': float(portfolio.get_total_value()),
            'projected_value': float(portfolio.get_projected_value())
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/develop', methods=['POST'])
def quantum_market_develop():
    """Desarrollar un activo del portfolio narrativo L7 (crecimiento PHI)."""
    try:
        from aeth3r_core.L7_state.intellectual_portfolio import get_intellectual_portfolio
        from decimal import Decimal
        portfolio = get_intellectual_portfolio()

        data = request.json or {}
        asset_id = data.get('asset_id')
        progress = Decimal(str(data.get('progress', 1)))
        air_generated = Decimal(str(data.get('air_generated', 0)))

        if not asset_id:
            return jsonify({'success': False, 'error': 'asset_id required'}), 400

        result = portfolio.develop_asset(asset_id, progress, air_generated)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/license', methods=['POST'])
def quantum_market_license():
    """Emitir licencia simbólica L7 (NON_EXCLUSIVE/EXCLUSIVE/EVALUATION/OPEN_SOURCE).

    Distinto de /sell-license (L4) que registra licencias operacionales en DB."""
    try:
        from aeth3r_core.L7_state.intellectual_portfolio import (
            get_intellectual_portfolio, LicenseType,
        )
        from decimal import Decimal
        portfolio = get_intellectual_portfolio()

        data = request.json or {}
        asset_id = data.get('asset_id')
        licensee = data.get('licensee')
        license_type = data.get('type', 'non_exclusive')
        royalty_rate = Decimal(str(data.get('royalty_rate', 0.05)))

        if not asset_id or not licensee:
            return jsonify({'success': False, 'error': 'asset_id and licensee required'}), 400

        lt = LicenseType(license_type) if license_type in [e.value for e in LicenseType] else LicenseType.NON_EXCLUSIVE
        result = portfolio.issue_license(asset_id, licensee, lt, royalty_rate)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================
# QUANTUM MARKET L4 — Catálogo extendido de 22 patentables
# (proxies registrados en server/routes.ts líneas 332-339)
# ============================================================

@bp.route('/api/quantum-market/catalog', methods=['GET'])
def quantum_market_catalog():
    """Catálogo completo de 22 tecnologías patentables (L4 canónico)"""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        qm = get_quantum_market()
        return jsonify({'success': True, **qm.get_catalog()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/summary', methods=['GET'])
def quantum_market_summary():
    """Resumen de mercado: top 5, categorías, oficinas, royalties acumulados"""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        qm = get_quantum_market()
        return jsonify({'success': True, **qm.get_market_summary()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/asset/<asset_id>', methods=['GET'])
def quantum_market_asset_detail(asset_id):
    """Detalle de un activo específico del catálogo L4 (22 IDs disponibles)"""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        qm = get_quantum_market()
        asset = qm.get_asset(asset_id)
        if asset is None:
            return jsonify({'success': False, 'error': f'Asset not found: {asset_id}'}), 404
        return jsonify({'success': True, 'asset': asset})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


def _qm_status_for(result: dict) -> int:
    """Mapea error_kind del core a HTTP status: not_found→404, validation/conflict→400."""
    if result.get('success'):
        return 200
    kind = result.get('error_kind')
    if kind == 'not_found':
        return 404
    return 400


@bp.route('/api/quantum-market/register-patent', methods=['POST'])
def quantum_market_register_patent():
    """Registrar patente: { asset_id, office } - oficinas: IPI, USPTO, EPO, WIPO, OEPM, JPO, CNIPA"""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        qm = get_quantum_market()
        data = request.get_json() or {}
        asset_id = data.get('asset_id')
        office = data.get('office')
        if not asset_id or not office:
            return jsonify({'success': False, 'error': 'asset_id and office required'}), 400
        result = qm.register_patent(asset_id, office)
        return jsonify(result), _qm_status_for(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/grant-patent', methods=['POST'])
def quantum_market_grant_patent():
    """Marca patente como GRANTED: { asset_id, office } - cambia status PENDING→GRANTED
    y activa multiplicador ×1.5 sobre royalty_rate del asset."""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        qm = get_quantum_market()
        data = request.get_json() or {}
        asset_id = data.get('asset_id')
        office = data.get('office')
        if not asset_id or not office:
            return jsonify({'success': False, 'error': 'asset_id and office required'}), 400
        result = qm.grant_patent(asset_id, office)
        return jsonify(result), _qm_status_for(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/sell-license', methods=['POST'])
def quantum_market_sell_license():
    """Vender licencia: { asset_id, buyer, license_type? } - tipos: NONEXCLUSIVE, EXCLUSIVE"""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        qm = get_quantum_market()
        data = request.get_json() or {}
        asset_id = data.get('asset_id')
        buyer = data.get('buyer')
        license_type = data.get('license_type', 'NONEXCLUSIVE')
        if not asset_id or not buyer:
            return jsonify({'success': False, 'error': 'asset_id and buyer required'}), 400
        result = qm.sell_license(asset_id, buyer, license_type)
        return jsonify(result), _qm_status_for(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/exchange', methods=['POST'])
def quantum_market_exchange():
    """Intercambio: { our_asset_id, their_tech: {name, estimated_value_usd}, counterparty }"""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        qm = get_quantum_market()
        data = request.get_json() or {}
        our_asset_id = data.get('our_asset_id')
        their_tech = data.get('their_tech') or {}
        counterparty = data.get('counterparty')
        if not our_asset_id or not counterparty:
            return jsonify({'success': False, 'error': 'our_asset_id and counterparty required'}), 400
        result = qm.exchange_technology(our_asset_id, their_tech, counterparty)
        return jsonify(result), _qm_status_for(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/patent-office/<office>', methods=['GET'])
def quantum_market_patent_office(office):
    """Tarifas y moneda de una oficina (IPI/USPTO/EPO/WIPO/OEPM/JPO/CNIPA)"""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        qm = get_quantum_market()
        result = qm.get_patent_office_info(office)
        return jsonify(result), _qm_status_for(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/track-usage', methods=['POST'])
def quantum_market_track_usage():
    """Calcular royalties por uso externo: { license_id, usage_amount_usd }"""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        from decimal import Decimal, InvalidOperation
        qm = get_quantum_market()
        data = request.get_json() or {}
        license_id = data.get('license_id')
        usage_amount_usd = data.get('usage_amount_usd', 0)
        if not license_id:
            return jsonify({'success': False, 'error': 'license_id required'}), 400
        try:
            amount = Decimal(str(usage_amount_usd))
        except (InvalidOperation, ValueError):
            return jsonify({'success': False, 'error': 'usage_amount_usd must be numeric'}), 400
        result = qm.track_external_usage(license_id, amount)
        return jsonify(result), _qm_status_for(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/quantum-market/registrations', methods=['GET'])
def quantum_market_registrations():
    """Historial completo: registros de patente, licencias vendidas, intercambios"""
    try:
        from aeth3r_core.L4_swarm.quantum_market import get_quantum_market
        qm = get_quantum_market()
        return jsonify({
            'success': True,
            'patent_registrations': qm.patent_registrations,
            'external_licenses': qm.external_licenses,
            'technology_exchanges': qm.technology_exchanges,
            'total_patents_filed': len(qm.patent_registrations),
            'total_licenses_sold': len(qm.external_licenses),
            'total_exchanges': len(qm.technology_exchanges),
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
