"""
WebSocket Events for Real-Time Communication
Replaces polling with push-based updates for Autopoiesis and Dream Mode
"""
from flask_socketio import emit
import time
import uuid

socketio = None
connected_clients = set()

def init_socketio(sio, okult=None):
    """Initialize socketio reference.

    Optional `okult`: instancia de server.okult_net.OkultSocket. Si se pasa,
    los handlers connect/disconnect notifican mark_connect/mark_disconnect
    con el request.sid real. Si es None, comportamiento idéntico al previo.
    """
    global socketio
    socketio = sio
    
    @sio.on('connect')
    def handle_connect():
        client_id = str(uuid.uuid4())[:8]
        connected_clients.add(client_id)
        if okult is not None:
            try:
                from flask import request
                okult.mark_connect(request.sid)
            except Exception as e:
                print(f"[OKULT] mark_connect failed: {type(e).__name__}: {e}")
        emit('connected', {
            'status': 'ok',
            'message': 'Conexión establecida con SistemaGPT',
            'clients': len(connected_clients)
        })
        print(f"[WebSocket] Cliente conectado ({client_id}). Total: {len(connected_clients)}")
    
    @sio.on('disconnect')
    def handle_disconnect():
        if connected_clients:
            connected_clients.pop()
        if okult is not None:
            try:
                from flask import request
                okult.mark_disconnect(request.sid)
            except Exception as e:
                print(f"[OKULT] mark_disconnect failed: {type(e).__name__}: {e}")
        print(f"[WebSocket] Cliente desconectado. Total: {len(connected_clients)}")
    
    @sio.on('request_system_status')
    def handle_status_request():
        from app import get_system_status
        status = get_system_status()
        emit('system_status', status)


def emit_pulse(agent, kernel_state):
    """
    Emit current system state to all connected clients.
    Called after each tick or significant state change.
    Includes full Post-0Z Prosperity Protocol data.
    """
    if socketio is None:
        return
    
    from core.qml_node import qml_observer
    prediction = qml_observer.predict_collapse()
    
    # Build active processes list with return_node flags
    active_processes = []
    kernel_processes = kernel_state.get('processes', [])
    for proc in kernel_processes:
        proc_data = {
            'id': proc.get('id', 0),
            'name': proc.get('name', 'unknown'),
            'state': proc.get('state', 'READY'),
            'type': 'return_node' if proc.get('is_return_node', False) else 'standard',
            'energy': proc.get('energy', 0),
            'entangled_with': proc.get('entangled_with', None)
        }
        active_processes.append(proc_data)
    
    # Add return nodes from prosperity system as special processes
    for rn in agent.return_nodes:
        active_processes.append({
            'id': rn.get('id', 0),
            'name': f"ReturnNode_{rn.get('id', 0)}",
            'state': 'BALANCED',
            'type': 'return_node',
            'energy': rn.get('energy', 0),
            'entangled_with': rn.get('entangled_with', None)
        })
    
    pulse_data = {
        'timestamp': time.time(),
        'tick': kernel_state.get('tick', 0),
        'health': agent.health_counter,
        'entropy': kernel_state.get('quantum', {}).get('entropy', 0),
        # Full Resonance object with all 4 dimensions
        'resonance': {
            'bio': agent.resonance.get('Bio', 50),
            'social': agent.resonance.get('Social', 50),
            'tech': agent.resonance.get('Tech', 50),
            'cosmic': agent.resonance.get('Cosmic', 50)
        },
        'stress': agent.stress,
        'return_nodes_count': len(agent.return_nodes),
        'dirac_pool': agent.dirac_pool.get_balance(),
        'bus': kernel_state.get('quantum', {}).get('bus', [0, 0, 0]),
        # Active processes with type flags
        'active_processes': active_processes,
        'qml': {
            'prediction': prediction.get('prediction') if prediction else None,
            'probability': prediction.get('probability', 0) if prediction else 0,
            'confidence': prediction.get('confidence', 0) if prediction else 0
        }
    }
    
    socketio.emit('system_pulse', pulse_data)


def emit_dream_update(dream_data):
    """
    Emit dream mode training updates during passive QML training.
    Provides continuous feedback without polling.
    """
    if socketio is None:
        return
    
    socketio.emit('qml_dream', {
        'timestamp': time.time(),
        'epoch': dream_data.get('epoch', 0),
        'loss': dream_data.get('loss', 0),
        'accuracy': dream_data.get('accuracy', 0),
        'patterns_learned': dream_data.get('patterns', []),
        'dream_state': dream_data.get('state', 'active')
    })


def emit_event(event_type, data):
    """
    Generic event emitter for custom events.
    """
    if socketio is None:
        return
    
    socketio.emit(event_type, {
        'timestamp': time.time(),
        **data
    })


def get_connected_count():
    """Return number of connected clients"""
    return len(connected_clients)
