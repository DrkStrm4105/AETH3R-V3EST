from flask import Blueprint, request, jsonify, current_app

bp = Blueprint('ecosystem', __name__)


def _get_db():
    return getattr(current_app, '_db_persist', None), getattr(current_app, '_db_available', False)

def _emit_event(event_type, data, source="ecosystem"):
    try:
        from server.event_bus import event_bus
        event_bus.emit(event_type, data, source)
    except Exception:
        pass


@bp.route('/api/ecosystem/status', methods=['GET'])
def ecosystem_status():
    try:
        from server.aether_ecosystem import get_ecosystem_status
        return jsonify(get_ecosystem_status())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/api/ecosystem/step', methods=['POST'])
def ecosystem_step_route():
    try:
        from server.aether_ecosystem import ecosystem_step
        data = request.json or {}
        eta = data.get('eta_total', 1.0)
        result = ecosystem_step(float(eta))
        db_persist, DB_AVAILABLE = _get_db()
        if DB_AVAILABLE and result.get('tick', 0) % 10 == 0:
            try:
                db_persist.save_ecosystem_snapshot(
                    tick=result.get('tick', 0),
                    global_phi=result.get('global_phi', 0),
                    global_energy=result.get('global_energy', 0),
                    triadic_phase=result.get('triadic_phase', '0'),
                    oscillator_data=result.get('top_oscillators', {}),
                    resonance_matrix=result.get('phase_distribution', {})
                )
            except Exception:
                pass
        _emit_event('ecosystem.step', {
            'tick': result.get('tick', 0),
            'global_phi': result.get('global_phi', 0),
            'global_energy': result.get('global_energy', 0),
            'triadic_phase': result.get('triadic_phase', '0'),
            'node_count': result.get('node_count', 25)
        })
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/ecosystem/run', methods=['POST'])
def ecosystem_run_route():
    try:
        from server.aether_ecosystem import ecosystem_run
        data = request.json or {}
        n_steps = min(data.get('n_steps', 10), 100)
        eta = data.get('eta_total', 1.0)
        result = ecosystem_run(n_steps, float(eta))
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/ecosystem/deltav', methods=['GET'])
def ecosystem_deltav():
    try:
        from server.aether_ecosystem import get_delta_v_ranking
        return jsonify({'ranking': get_delta_v_ranking()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/api/ecosystem/witness', methods=['GET'])
def ecosystem_witness():
    try:
        from server.aether_ecosystem import get_witness
        return jsonify(get_witness())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/api/ecosystem/perturb', methods=['POST'])
def ecosystem_perturb():
    try:
        from server.aether_ecosystem import inject_perturbation
        data = request.json or {}
        node_id = data.get('node_id', '')
        impulse = float(data.get('impulse', 0.5))
        result = inject_perturbation(node_id, impulse)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
