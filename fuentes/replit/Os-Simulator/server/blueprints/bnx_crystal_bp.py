from flask import Blueprint, request, jsonify, current_app

bp = Blueprint('bnx_crystal', __name__)


def _get_db():
    return getattr(current_app, '_db_persist', None), getattr(current_app, '_db_available', False)

def _emit_event(event_type, data, source="bnx_crystal"):
    try:
        from server.event_bus import event_bus
        event_bus.emit(event_type, data, source)
    except Exception:
        pass


@bp.route('/api/bnx/status', methods=['GET'])
def bnx_status():
    try:
        from aeth3r_core.aeth3r_genesis import get_genesis
        genesis = get_genesis()
        mind = genesis.mind
        return jsonify({
            'success': True,
            'base': mind.current_base,
            'stasis': mind.stasis_active,
            'fear_signal': float(mind.fear_signal),
            'coherence': mind.compute_coherence(),
            'memory_size': len(mind.memory_trits),
            'shadow_size': len(mind.shadow_channel),
            'memory_distribution': {
                'order': mind.memory_trits.count(1),
                'vector': mind.memory_trits.count(0),
                'chaos': mind.memory_trits.count(-1),
            },
            'memory_snapshot': mind.memory_trits[:32],
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/bnx/operate', methods=['POST'])
def bnx_operate():
    try:
        from aeth3r_core.aeth3r_genesis import get_genesis
        genesis = get_genesis()
        data = request.get_json() or {}
        op = data.get('operation', 'add')
        a = int(data.get('a', 0))
        b = int(data.get('b', 0))
        result = genesis.mind.ternary_op(a, b, op)
        return jsonify({
            'success': True,
            'operation': op,
            'a': a, 'b': b,
            'result': result,
            'coherence': genesis.mind.compute_coherence(),
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/bnx/transduce', methods=['POST'])
def bnx_transduce():
    try:
        from aeth3r_core.aeth3r_genesis import get_genesis
        genesis = get_genesis()
        data = request.get_json() or {}
        input_text = data.get('input', 'ÆTH3R')
        trits = genesis.mind.transduce_binary_to_ternary(input_text.encode())
        for i, trit in enumerate(trits[:len(genesis.mind.memory_trits)]):
            genesis.mind.write_trit(i, trit)
        return jsonify({
            'success': True,
            'input': input_text,
            'trits': trits[:64],
            'trit_count': len(trits),
            'shadow_overflow': len(genesis.mind.shadow_channel),
            'coherence': genesis.mind.compute_coherence(),
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/bnx/breathe', methods=['POST'])
def bnx_breathe():
    try:
        from aeth3r_core.aeth3r_genesis import get_genesis
        genesis = get_genesis()
        result = genesis.breathe()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/time-crystal/status', methods=['GET'])
def time_crystal_status():
    try:
        from aeth3r_core.time_crystal import get_time_crystal
        crystal = get_time_crystal()
        return jsonify({'success': True, **crystal.get_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/time-crystal/tick', methods=['POST'])
def time_crystal_tick():
    try:
        from aeth3r_core.time_crystal import get_time_crystal
        crystal = get_time_crystal()
        event = crystal.tick()
        result = {
            'success': True,
            'event': {
                'tick': event.tick,
                'resonances': event.resonances,
                'level': event.level.name,
                'message': event.message,
                'harmonic_hz': round(event.harmonic_frequency, 2),
            } if event else None,
            'status': crystal.get_status(),
        }
        db_persist, DB_AVAILABLE = _get_db()
        if DB_AVAILABLE:
            try:
                status = result.get('status', {})
                db_persist.save_crystal_tick(
                    tick=status.get('tick', 0),
                    phases=status.get('phases', {}),
                    composite_phase=status.get('composite_phase', 0),
                    harmonic_hz=status.get('harmonic_hz', 0),
                    event_level=result.get('event', {}).get('level') if result.get('event') else None,
                    event_message=result.get('event', {}).get('message') if result.get('event') else None
                )
            except Exception:
                pass
        _emit_event('crystal.tick', {
            'tick': result.get('status', {}).get('tick', 0),
            'composite_phase': result.get('status', {}).get('composite_phase', 0),
            'harmonic_hz': result.get('status', {}).get('harmonic_hz', 0),
            'event_level': result.get('event', {}).get('level') if result.get('event') else None,
        })
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/time-crystal/events', methods=['GET'])
def time_crystal_events():
    try:
        from aeth3r_core.time_crystal import get_time_crystal
        crystal = get_time_crystal()
        limit = request.args.get('limit', 20, type=int)
        return jsonify({
            'success': True,
            'events': crystal.get_recent_events(limit),
            'total_events': len(crystal.crystal_log),
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/sovereignty/triad', methods=['GET'])
def sovereignty_triad():
    try:
        from aeth3r_core.datakai import get_datakai
        from aeth3r_core.time_crystal import get_time_crystal
        from aeth3r_core.aeth3r_genesis import get_genesis
        from server.omega_vortex import get_omega_vortex

        datakai = get_datakai()
        crystal = get_time_crystal()
        genesis = get_genesis()
        vortex = get_omega_vortex()

        datakai_data = datakai.obtener_estadisticas()
        db_persist, DB_AVAILABLE = _get_db()
        if DB_AVAILABLE:
            try:
                datakai_stats = db_persist.get_datakai_stats()
                datakai_data['total_procesadas'] = datakai_stats.get('total_processed', 0)
                datakai_data['bloqueadas'] = datakai_stats.get('blocked', 0)
                datakai_data['contratos_activos'] = datakai_stats.get('contracts', 0)
                datakai_data['requests_procesados'] = datakai_stats.get('total_processed', 0)
            except Exception:
                pass
        return jsonify({
            'success': True,
            'datakai': datakai_data,
            'timeCrystal': crystal.get_status(),
            'bnx': {
                'base': genesis.mind.current_base,
                'coherence': genesis.mind.compute_coherence(),
                'stasis': genesis.mind.stasis_active,
                'fear': float(genesis.mind.fear_signal),
                'shadow_size': len(genesis.mind.shadow_channel),
                'distribution': {
                    'order': genesis.mind.memory_trits.count(1),
                    'vector': genesis.mind.memory_trits.count(0),
                    'chaos': genesis.mind.memory_trits.count(-1),
                },
            },
            'offices': {
                'list': list(vortex.market.patent_offices.keys()),
                'count': len(vortex.market.patent_offices),
                'total_patents': len(vortex.ip_portfolio),
                'total_filings': sum(len(p.offices) for p in vortex.ip_portfolio.values()),
            },
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
