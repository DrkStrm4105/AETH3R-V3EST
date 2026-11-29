from flask import Blueprint, jsonify, request, current_app

bp = Blueprint('persistence', __name__)


def _get_db():
    return getattr(current_app, '_db_persist', None), getattr(current_app, '_db_available', False)


@bp.route('/api/persistence/stats', methods=['GET'])
def persistence_stats():
    db_persist, DB_AVAILABLE = _get_db()
    if not DB_AVAILABLE:
        return jsonify({'success': False, 'message': 'Persistence not available'})
    try:
        stats = db_persist.get_system_stats()
        return jsonify({'success': True, **stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/persistence/emergence', methods=['GET'])
def persistence_emergence_history():
    db_persist, DB_AVAILABLE = _get_db()
    if not DB_AVAILABLE:
        return jsonify({'success': False, 'events': []})
    try:
        events = db_persist.get_emergence_history()
        return jsonify({'success': True, 'events': events})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/event-bus/metrics', methods=['GET'])
def event_bus_metrics():
    try:
        from server.event_bus import event_bus
        return jsonify({'success': True, **event_bus.get_metrics()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@bp.route('/api/event-bus/events', methods=['GET'])
def event_bus_events():
    try:
        from server.event_bus import event_bus
        limit = request.args.get('limit', 50, type=int)
        event_type = request.args.get('type', None)
        return jsonify({
            'success': True,
            'events': event_bus.get_recent_events(limit, event_type)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
