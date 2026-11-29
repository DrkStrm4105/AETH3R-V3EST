from flask import Blueprint, request, jsonify, current_app

bp = Blueprint('kernel', __name__)


def _get_db():
    return getattr(current_app, '_db_persist', None), getattr(current_app, '_db_available', False)


@bp.route('/api/kernel/status', methods=['GET'])
def unified_kernel_status():
    """Estado completo del ÆTH3R Kernel Unificado v2.4"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        status = kernel.get_status()
        kernel_state = current_app.kernel_state
        db_persist, DB_AVAILABLE = _get_db()
        if DB_AVAILABLE and kernel_state.get('tick', 0) % 5 == 0:
            try:
                db_persist.save_kernel_state(
                    tick=kernel_state.get('tick', 0),
                    entropy=kernel_state.get('quantum', {}).get('entropy', 0),
                    phase='ACTIVE',
                    bus_state=kernel_state.get('quantum', {}).get('bus', [0,0,0]),
                    process_count=len(kernel_state.get('quantum', {}).get('particles', []))
                )
            except Exception:
                pass
        return jsonify({'success': True, **status})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/kernel/materialize', methods=['POST'])
def unified_materialize():
    """Materializa concepto con influencia biométrica (Trinity + Hardware)"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        concepto = data.get('concepto', '').strip()
        if not concepto:
            return jsonify({'success': False, 'error': 'Concepto requerido'}), 400
        
        result = kernel.materializar(concepto)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/kernel/breathe', methods=['GET'])
def unified_breathe():
    """¿Seguimos respirando? - Estado de vida del kernel unificado"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        breath = kernel.respirar()
        return jsonify({'success': True, **breath})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/kernel/generate-air', methods=['POST'])
def unified_generate_air():
    """Genera AIR respetando límite cosmológico 367"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        amount = data.get('amount', 0)
        result = kernel.generar_air(float(amount))
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/kernel/apply-klein', methods=['POST'])
def unified_apply_klein():
    """Aplica Ley de Klein: derrame sobre balance > 100"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        balance = data.get('balance', 0)
        result = kernel.aplicar_klein(float(balance))
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/kernel/neutralizar', methods=['POST'])
def kernel_neutralizar():
    """Calcula contramedida para frecuencia amenazante"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        frecuencia = data.get('frecuencia', 50.0)
        result = kernel.neutralizar(float(frecuencia))
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/kernel/shield', methods=['POST'])
def kernel_activar_escudo():
    """Activa Protocolo ATLAS - Defensa Armónica"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        frecuencia = data.get('frecuencia', 50.0)
        result = kernel.activar_escudo(float(frecuencia))
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/kernel/shield', methods=['DELETE'])
def kernel_desactivar_escudo():
    """Desactiva Protocolo ATLAS"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        result = kernel.desactivar_escudo()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/kernel/amenaza', methods=['GET'])
def kernel_evaluar_amenaza():
    """Evalúa nivel de amenaza basado en biométricos"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        result = kernel.evaluar_amenaza()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
