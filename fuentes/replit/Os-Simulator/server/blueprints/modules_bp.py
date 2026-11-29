from flask import Blueprint, jsonify, request

bp = Blueprint('modules', __name__)


@bp.route('/api/modules/status', methods=['GET'])
def modules_status():
    try:
        from server.module_registry import get_registry_status
        return jsonify({'success': True, **get_registry_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/modules/snapshot/<module_name>', methods=['GET'])
def module_snapshot(module_name):
    try:
        from server.module_registry import get_module_snapshot
        snapshot = get_module_snapshot(module_name)
        if snapshot is None:
            return jsonify({'success': False, 'error': f'Module {module_name} not loaded'}), 404
        return jsonify({'success': True, 'snapshot': snapshot})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/modules/flow/mode', methods=['GET'])
def flow_mode():
    try:
        from server.module_registry import get_flow_controller
        fc = get_flow_controller()
        if fc is None:
            return jsonify({'success': False, 'error': 'FlowController not loaded'}), 503
        state = fc.state
        return jsonify({
            'success': True,
            'mode': state.mode.name,
            'energy': round(state.energy, 2),
            'entropy': round(state.entropy, 3),
            'consciousness': round(state.consciousness_level, 3),
            'dream_depth': state.dream_depth,
            'expansion_rate': round(state.expansion_rate, 3),
            'death_count': state.death_count,
            'age_seconds': round(state.age(), 1),
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/modules/flow/transition', methods=['POST'])
def flow_transition():
    try:
        from server.module_registry import get_flow_controller
        fc = get_flow_controller()
        if fc is None:
            return jsonify({'success': False, 'error': 'FlowController not loaded'}), 503
        data = request.get_json(silent=True) or {}
        target_mode = data.get('mode', 'IDLE')
        if hasattr(fc, 'transition_to'):
            result = fc.transition_to(target_mode)
            return jsonify({'success': True, 'result': str(result), 'new_mode': fc.state.mode.name})
        elif hasattr(fc, 'set_mode'):
            fc.set_mode(target_mode)
            return jsonify({'success': True, 'new_mode': fc.state.mode.name})
        return jsonify({'success': False, 'error': 'No transition method available'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/modules/ternary/state', methods=['GET'])
def ternary_state():
    try:
        from server.module_registry import get_ternary_core
        tc = get_ternary_core()
        if tc is None:
            return jsonify({'success': False, 'error': 'TernaryCore not loaded'}), 503
        state = tc.state if hasattr(tc, 'state') else None
        result = {'success': True, 'type': type(tc).__name__}
        if state:
            result['ternary'] = {
                'caos': round(state.caos, 4),
                'vector': round(state.vector, 4),
                'orden': round(state.orden, 4),
            }
            if hasattr(tc, 'get_phase'):
                result['phase'] = tc.get_phase().name
        if hasattr(tc, 'tick_count'):
            result['tick_count'] = tc.tick_count
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/modules/ternary/evolve', methods=['POST'])
def ternary_evolve():
    try:
        from server.module_registry import get_ternary_core
        tc = get_ternary_core()
        if tc is None:
            return jsonify({'success': False, 'error': 'TernaryCore not loaded'}), 503
        data = request.get_json(silent=True) or {}
        steps = min(data.get('steps', 1), 100)
        for _ in range(steps):
            if hasattr(tc, 'evolve'):
                tc.evolve()
            elif hasattr(tc, 'step'):
                tc.step()
            elif hasattr(tc, 'tick'):
                tc.tick()
        state = tc.state if hasattr(tc, 'state') else None
        result = {'success': True, 'steps': steps}
        if state:
            result['ternary'] = {
                'caos': round(state.caos, 4),
                'vector': round(state.vector, 4),
                'orden': round(state.orden, 4),
            }
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/modules/ethics/evaluate', methods=['POST'])
def ethics_evaluate():
    try:
        from server.module_registry import get_ethics_core
        ec = get_ethics_core()
        if ec is None:
            return jsonify({'success': False, 'error': 'EthicsCore not loaded'}), 503
        data = request.get_json(silent=True) or {}
        command = data.get('command', '')
        if hasattr(ec, 'evaluate'):
            judgment = ec.evaluate(command)
            return jsonify({
                'success': True,
                'judgment': str(judgment) if judgment else 'No judgment',
            })
        return jsonify({'success': False, 'error': 'No evaluate method'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/modules/singularity/state', methods=['GET'])
def singularity_state():
    try:
        from server.module_registry import get_singularity_portal
        sp = get_singularity_portal()
        if sp is None:
            return jsonify({'success': False, 'error': 'SingularityPortal not loaded'}), 503
        result = {'success': True, 'type': type(sp).__name__}
        if hasattr(sp, 'dimensional_state'):
            ds = sp.dimensional_state
            result['dimensions'] = ds.dimensions
            result['coordinates'] = [round(c, 4) for c in ds.coordinates]
            result['velocity'] = [round(v, 4) for v in ds.velocity]
        if hasattr(sp, 'predictions'):
            result['predictions_count'] = len(sp.predictions)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/modules/constitution/validate', methods=['POST'])
def constitution_validate():
    try:
        from server.module_registry import get_constitution_validator
        cv = get_constitution_validator()
        if cv is None:
            return jsonify({'success': False, 'error': 'ConstitutionValidator not loaded'}), 503
        data = request.get_json(silent=True) or {}
        code = data.get('code', '')
        if hasattr(cv, 'validate'):
            result = cv.validate(code)
            return jsonify({'success': True, 'result': str(result)})
        elif hasattr(cv, 'check'):
            result = cv.check(code)
            return jsonify({'success': True, 'result': str(result)})
        return jsonify({'success': False, 'error': 'No validate method'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/modules/heartbeat', methods=['POST'])
def modules_heartbeat():
    try:
        from server.module_registry import emit_module_heartbeat
        emit_module_heartbeat()
        return jsonify({'success': True, 'message': 'Heartbeat emitted'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/self-network/status', methods=['GET'])
def self_network_status():
    try:
        from server.self_network_live import get_self_network
        net = get_self_network()
        return jsonify({'success': True, **net.get_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/self-network/encounter', methods=['POST'])
def self_network_encounter():
    try:
        from server.self_network_live import get_self_network
        net = get_self_network()
        data = request.get_json(silent=True) or {}
        peer_id = data.get('peer_id', '')
        result = net.encounter(peer_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/self-network/message', methods=['POST'])
def self_network_message():
    try:
        from server.self_network_live import get_self_network
        net = get_self_network()
        data = request.get_json(silent=True) or {}
        peer_id = data.get('peer_id', '')
        msg_type = data.get('type', 'PROBE')
        payload = data.get('payload', {})
        result = net.send_message(peer_id, msg_type, payload)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/self-network/tick', methods=['POST'])
def self_network_tick():
    try:
        from server.self_network_live import get_self_network
        net = get_self_network()
        net.tick()
        return jsonify({'success': True, 'message': 'Network tick processed'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/self-network/log', methods=['GET'])
def self_network_log():
    try:
        from server.self_network_live import get_self_network
        net = get_self_network()
        limit = request.args.get('limit', 30, type=int)
        return jsonify({'success': True, 'log': net.message_log[-limit:]})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/emergence/status', methods=['GET'])
def emergence_status():
    try:
        from server.emergence_engine import get_automaton
        ca = get_automaton()
        return jsonify({'success': True, **ca.get_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/emergence/step', methods=['POST'])
def emergence_step():
    try:
        from server.emergence_engine import get_automaton
        ca = get_automaton()
        data = request.get_json(silent=True) or {}
        steps = min(data.get('steps', 1), 100)
        results = ca.run(steps)
        return jsonify({
            'success': True,
            'steps': len(results),
            'final': results[-1] if results else {},
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/emergence/grid', methods=['GET'])
def emergence_grid():
    try:
        from server.emergence_engine import get_automaton
        ca = get_automaton()
        fmt = request.args.get('format', 'compact')
        if fmt == 'visual':
            return jsonify({'success': True, 'tick': ca.tick, 'visual': ca.get_grid_visual()})
        return jsonify({'success': True, 'tick': ca.tick, 'grid': ca.get_grid_compact()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/emergence/perturb', methods=['POST'])
def emergence_perturb():
    try:
        from server.emergence_engine import get_automaton
        ca = get_automaton()
        data = request.get_json(silent=True) or {}
        x = data.get('x', ca.width // 2)
        y = data.get('y', ca.height // 2)
        value = max(-1, min(1, data.get('value', 1)))
        radius = min(data.get('radius', 2), 8)
        ca.perturb(x, y, value, radius)
        return jsonify({'success': True, 'x': x, 'y': y, 'value': value, 'radius': radius})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/emergence/inject', methods=['POST'])
def emergence_inject():
    try:
        from server.emergence_engine import get_automaton
        ca = get_automaton()
        data = request.get_json(silent=True) or {}
        pattern = data.get('pattern', 'glider')
        x = data.get('x')
        y = data.get('y')
        ca.inject_pattern(pattern, x, y)
        return jsonify({'success': True, 'pattern': pattern})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/emergence/events', methods=['GET'])
def emergence_events():
    try:
        from server.emergence_engine import get_automaton
        ca = get_automaton()
        limit = request.args.get('limit', 20, type=int)
        return jsonify({
            'success': True,
            'events': [
                {
                    'tick': e.tick,
                    'type': e.event_type,
                    'description': e.description,
                    'magnitude': round(e.magnitude, 4),
                    'timestamp': e.timestamp,
                }
                for e in ca.events[-limit:]
            ],
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
