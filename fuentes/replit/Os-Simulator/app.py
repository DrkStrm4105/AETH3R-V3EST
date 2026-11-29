"""
SistemaGPT - Flask Backend with WebSocket Support
Arquitectura Full-Stack: React + Python Flask + SocketIO
Colaboración simbiótica entre IA, CA y HOUMAMUOH
"""
from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
from flask_socketio import SocketIO
import os

from core.nucleo import DeterministicAgent
from aeth3r_os.boot import Aeth3RSystem
from core.data.memoria import MemoriaTernaria
from core.qml.quantum_circuit import QuantumCircuit, TernaryQubit
from core.qml.trainer import QuantumTrainer, QuantumDataset
from core.qml_node import qml_observer
from core.socket_events import init_socketio, emit_pulse, emit_dream_update
from server.okult_net import OkultSocket, OKULT_SOCKET_ENABLED
from core.cognitive.fractal_tape import get_fractal_tape
from core.physics.gml_parser import GMLParser
from core.economic.mpqc_controller import get_mpqc
from server.auth import init_auth, check_auth_before_request, require_auth, validate_ws_token
from server.event_bus import event_bus as _event_bus
from aeth3r_core.node_packet import NodePacket
from aeth3r_core.fit_gml_audit import init_fit_gml_audit, get_audit_status as _fit_gml_audit_status

# Wire FIT-GML → Event Bus → HLC anchor (idempotent at import time)
init_fit_gml_audit()

app = Flask(__name__, static_folder='dist/public', static_url_path='')
_cors_origins = os.environ.get('CORS_ORIGINS', os.environ.get('REPLIT_DEV_DOMAIN', '*'))
if _cors_origins and _cors_origins != '*':
    _cors_origins = [f"https://{_cors_origins}", f"http://{_cors_origins}"]
CORS(app, origins=_cors_origins if isinstance(_cors_origins, list) else _cors_origins)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')  # NOTE: WS CORS kept permissive for now

try:
    from server.persistence import persistence as db_persist
    DB_AVAILABLE = True
    print("[PERSIST] PostgreSQL persistence layer ACTIVE")
except Exception as e:
    DB_AVAILABLE = False
    print(f"[PERSIST] PostgreSQL not available: {e} — running in-memory only")

_DATAKAI_PIPELINE_ACTIVE = True
_DATAKAI_SKIP_PATHS = {'/status', '/entropy', '/api/persistence/stats', '/api/kernel/status', '/api/auth/verify'}

agent = DeterministicAgent()
memoria = MemoriaTernaria()

def _restore_kernel_state():
    default_state = {
        'architecture': 'TERNARY',
        'tick': 0,
        'next_pid': 1,
        'quantum': {
            'bus': [0, 0, 0],
            'entropy': 0,
            'particles': []
        }
    }
    if DB_AVAILABLE:
        try:
            saved = db_persist.get_latest_kernel_state()
            if saved:
                default_state['tick'] = saved['tick']
                default_state['quantum']['entropy'] = float(saved['entropy'])
                default_state['quantum']['bus'] = saved['bus_state']
                print(f"[PERSIST] Kernel restored from tick {saved['tick']}")
        except Exception as e:
            print(f"[PERSIST] Kernel restore failed: {e}")
    return default_state

kernel_state = _restore_kernel_state()

app.kernel_state = kernel_state

if DB_AVAILABLE:
    app._db_persist = db_persist
    app._db_available = True
else:
    app._db_persist = None
    app._db_available = False

try:
    init_auth(app)
except Exception as e:
    print(f"[AUTH] Init error (non-fatal): {e}")
    app.master_token = None

# QML state
qml_trainer = None
qml_dataset = None

@app.before_request
def auth_gate():
    # Fase D5 (sesión 2026-05-06): fail-CLOSED también en este wrapper.
    # El comportamiento previo (`except Exception: return None`) re-abría el
    # bypass que D4 cerró dentro de check_auth_before_request: cualquier
    # excepción ocurrida ANTES del try interno (p.ej. en _is_protected_path
    # o accediendo a request.path/method) caía aquí y dejaba pasar la request
    # a endpoints protegidos. Cerramos con 503 'Auth subsystem unavailable'.
    try:
        return check_auth_before_request(app)
    except Exception as e:
        from flask import jsonify
        print(f"[AUTH] auth_gate wrapper failed (fail-closed): {e}")
        return jsonify({'error': 'Auth subsystem unavailable', 'detail': str(e)}), 503

@app.before_request
def datakai_sovereignty_filter():
    if not DB_AVAILABLE or not _DATAKAI_PIPELINE_ACTIVE:
        return
    path = request.path
    if path.startswith('/assets') or path.startswith('/src') or not path.startswith('/api'):
        return
    if path in _DATAKAI_SKIP_PATHS:
        return
    try:
        import hashlib, time as _time
        risk_score = 0.1
        if request.method in ('POST', 'PUT', 'DELETE'):
            risk_score = 0.4
        if 'cmd' in path or 'command' in path:
            risk_score = 0.8
        contract_id = hashlib.sha256(f"{path}:{_time.time()}".encode()).hexdigest()[:16]
        db_persist.save_datakai_event(
            request_path=path,
            request_method=request.method,
            pipeline_stage='CONTRATO',
            action='ALLOWED',
            risk_score=risk_score,
            contract_id=contract_id,
            metadata={'user_agent': request.headers.get('User-Agent', '')[:100]}
        )
    except Exception:
        pass

from server.blueprints.ecosystem_bp import bp as ecosystem_bp
from server.blueprints.omega_bp import bp as omega_bp
from server.blueprints.bnx_crystal_bp import bp as bnx_crystal_bp
from server.blueprints.kernel_bp import bp as kernel_bp
from server.blueprints.persistence_bp import bp as persistence_bp
from server.blueprints.modules_bp import bp as modules_bp
from server.blueprints.ai_layers_bp import bp as ai_layers_bp
from server.blueprints.quantum_market_bp import bp as quantum_market_bp

app.register_blueprint(ecosystem_bp)
app.register_blueprint(omega_bp)
app.register_blueprint(bnx_crystal_bp)
app.register_blueprint(kernel_bp)
app.register_blueprint(persistence_bp)
app.register_blueprint(modules_bp)
app.register_blueprint(ai_layers_bp)
app.register_blueprint(quantum_market_bp)

try:
    from server.module_registry import initialize_modules
    initialize_modules()
except Exception as e:
    print(f"[MODULE_REGISTRY] Init error: {e}")

@app.route('/api/auth/verify', methods=['POST'])
def verify_auth():
    try:
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        result = db_persist.validate_token(token) if DB_AVAILABLE else None
        if result:
            return jsonify({'success': True, 'label': result['label'], 'permissions': result['permissions']})
        return jsonify({'success': False, 'error': 'Invalid token'}), 401
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/cmd', methods=['POST'])
def handle_command():
    """
    Main API endpoint: process terminal commands.
    
    Request JSON:
        {
            "command": "tick",
            "state": {...}  // Optional current frontend state
        }
    
    Response JSON:
        {
            "reply": "...",
            "quantumState": {...},
            "logs": [...],
            "glitch": bool
        }
    """
    global kernel_state
    
    data = request.json
    command = data.get('command', '').strip()
    
    if not command:
        return jsonify({'error': 'No command provided'}), 400
    
    # Process command through agent (pass emit_dream_update for dream mode streaming)
    result = agent.handle_cmd(command, kernel_state, on_dream_progress=emit_dream_update)
    
    # Update global state
    kernel_state = result['next_state']
    
    # Log to SQLite
    memoria.log_evento(
        tipo='COMMAND',
        contenido={
            'command': command,
            'reply': result['reply'],
            'agent': agent.get_name()
        },
        entropia=result['quantum'].get('entropy', 0)
    )
    
    # Build response
    # Incluir información de PHANTOM para el frontend
    quantum_state = result['quantum'].copy()
    
    # Serializar memory_map con marcadores PHANTOM
    # PHANTOM_POLARITY = 11 indica bloques invisibles
    memory_with_phantom = []
    for i, val in enumerate(agent.memory_map):
        is_phantom = (val == 11)  # PHANTOM_POLARITY
        memory_with_phantom.append({
            'index': i,
            'polarity': 0 if is_phantom else val,  # PHANTOM aparece como 0 pero invisible
            'isPhantom': is_phantom
        })
    quantum_state['memory_map_phantom'] = memory_with_phantom
    
    # === LÓBULO FRONTAL: QML Observer ===
    # Observar estado del sistema para predicciones
    health = agent.health_counter + 50  # Normalizar a 0-100 range
    entropy = quantum_state.get('entropy', 0)
    # Calcular carga basada en memoria ocupada
    occupied_blocks = sum(1 for v in agent.memory_map if v != 0)
    mem_load = occupied_blocks / len(agent.memory_map) if agent.memory_map else 0.5
    cpu_load = mem_load * 0.8 + entropy * 0.2  # CPU correlacionado con memoria y entropía
    
    qml_observer.observe(health, entropy, cpu_load, mem_load)
    
    # Obtener predicción y sugerencias del QML Node
    prediction = qml_observer.predict_collapse()
    wave_state = qml_observer.get_wave_state()
    current_base = kernel_state.get('base_n', 2)
    base_suggestion = qml_observer.suggest_optimal_base(current_base)
    
    # Añadir QML data al quantum_state
    quantum_state['qml_prediction'] = prediction
    quantum_state['qml_wave'] = wave_state
    quantum_state['qml_base_suggestion'] = base_suggestion
    
    # === POST-0Z PROSPERITY PROTOCOL ===
    # Generar alerta si predicción es CRITICAL
    qml_alert = None
    if prediction.get('alert'):
        qml_alert = {
            'type': 'QML_ALERT',
            'message': f"CRITICAL state predicted in t+10 (probability: {prediction['probability']:.1%})",
            'confidence': prediction['confidence']
        }
    
    # Añadir Dirac Pool al response (con verificación de seguridad)
    quantum_state['dirac_pool'] = agent.dirac_pool.get_balance() if agent.dirac_pool else 0
    
    # === POST-0Z: Añadir Resonance y Stress al response ===
    quantum_state['resonance'] = agent.resonance.copy() if agent.resonance else {}
    quantum_state['stress'] = agent.stress if hasattr(agent, 'stress') else 0
    quantum_state['return_nodes'] = len(agent.return_nodes) if agent.return_nodes else 0
    
    # Generar particles list para visualización de Return Nodes dorados
    particles_list = []
    for node in (agent.return_nodes or []):
        # Proceso original
        particles_list.append({
            'id': node['process_id'],
            'spin': 1,
            'entangledWithId': node['return_id'],
            'type': 'process'
        })
        # Return node (para esfera dorada)
        particles_list.append({
            'id': node['return_id'],
            'spin': -1,
            'entangledWithId': node['process_id'],
            'type': 'return_node'
        })
    quantum_state['particles'] = particles_list
    
    # Prosperity Engine: Verificar si entropy + stress → 0 para inyectar creatividad
    prosperity_event = None
    current_entropy = quantum_state.get('entropy', 0)
    if current_entropy < 10 and agent.stress < 10:
        # Sistema en armonía - inyectar creatividad
        prosperity_event = {
            'type': 'PROSPERITY_BLOOM',
            'message': 'Harmony detected → Creativity injection',
            'creativity_bonus': True
        }
        # Boost Tech resonance por optimización
        agent.resonance['Tech'] = min(100, agent.resonance['Tech'] + 2)
        quantum_state['resonance'] = agent.resonance.copy()
    
    response = {
        'reply': result['reply'],
        'quantumState': quantum_state,
        'logs': [result['reply']],
        'glitch': result['glitch'],
        'state': kernel_state,
        'qml_alert': qml_alert,
        'prosperity_event': prosperity_event
    }
    
    emit_pulse(agent, kernel_state)
    
    return jsonify(response)

@app.route('/status', methods=['GET'])
def get_status():
    """Get current kernel status"""
    return jsonify({
        'agent': agent.get_name(),
        'state': kernel_state,
        'recent_events': memoria.get_recent_eventos(10)
    })

@app.route('/entropy', methods=['GET'])
def get_entropy():
    """Get entropy timeline"""
    timeline = memoria.get_entropy_timeline(50)
    return jsonify({
        'timeline': [{'timestamp': t, 'entropy': e} for t, e in timeline]
    })

# === RAG LITE: Document Upload ===
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'data', 'user_docs')
ALLOWED_EXTENSIONS = {'txt', 'md'}
MAX_FILE_SIZE = 1 * 1024 * 1024  # 1MB

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/vortice', methods=['POST'])
def handle_vortice():
    """
    VORTICE: Direct code ingestion endpoint.
    Receives large text blocks and processes them deterministically.
    """
    from core.vortice import handle_vortice as process_vortice
    
    data = request.json
    text = data.get('text', '').strip()
    
    if not text:
        return jsonify({
            'success': False,
            'error': 'No text provided',
            'reply': '[VORTICE] Transmisión vacía'
        }), 400
    
    result = process_vortice(text, agent)
    
    if result.get('route_to_oracle'):
        oracle_response = agent._oracle_query(result.get('oracle_text', ''), kernel_state)
        return jsonify({
            'success': True,
            'reply': oracle_response['reply'],
            'type': 'oracle',
            'glitch': oracle_response.get('glitch', False)
        })
    
    return jsonify({
        'success': result.get('success', False),
        'reply': result.get('reply', 'VORTICE error'),
        'type': 'skill' if result.get('success') else 'error',
        'vortice_event': result.get('vortice_event'),
        'skill_name': result.get('skill_name'),
        'error': result.get('error')
    })

@app.route('/upload', methods=['POST'])
def upload_document():
    """
    Upload a text document for RAG-lite knowledge base.
    Accepts .txt and .md files up to 1MB.
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename or not allowed_file(file.filename):
        return jsonify({'error': 'Only .txt and .md files allowed'}), 400
    
    # Secure the filename
    filename = str(file.filename).replace('..', '').replace('/', '_').replace('\\', '_')
    
    # Check file size
    file.seek(0, 2)
    size = file.tell()
    file.seek(0)
    
    if size > MAX_FILE_SIZE:
        return jsonify({'error': 'File too large (max 1MB)'}), 400
    
    # Ensure upload folder exists
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    # Save file
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    # Log system event
    memoria.log_evento(
        tipo='SYSTEM',
        contenido={
            'event': 'DOCUMENT_INGESTED',
            'filename': filename,
            'size': size
        },
        entropia=0
    )
    
    # Emit system pulse with new knowledge notification
    emit_pulse(agent, kernel_state)
    
    return jsonify({
        'success': True,
        'filename': filename,
        'size': size,
        'message': f'[SYS] Nuevo conocimiento adquirido: {filename}'
    })

@app.route('/api/documents', methods=['GET'])
@app.route('/documents', methods=['GET'])
def list_documents():
    """List all uploaded documents."""
    if not os.path.exists(UPLOAD_FOLDER):
        return jsonify({'documents': []})
    
    docs = []
    for filename in os.listdir(UPLOAD_FOLDER):
        if allowed_file(filename):
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            docs.append({
                'name': filename,
                'size': os.path.getsize(filepath)
            })
    
    return jsonify({'documents': docs})

@app.route('/documents/<filename>', methods=['GET'])
def get_document(filename):
    """Get content of a specific document."""
    if not allowed_file(filename):
        return jsonify({'error': 'Invalid file type'}), 400
    
    # Security: Sanitize filename to prevent path traversal
    safe_filename = os.path.basename(filename.replace('..', '').replace('/', '_').replace('\\', '_'))
    if not safe_filename or not allowed_file(safe_filename):
        return jsonify({'error': 'Invalid filename'}), 400
    
    filepath = os.path.join(UPLOAD_FOLDER, safe_filename)
    
    # Double-check the resolved path is within the upload folder
    real_path = os.path.realpath(filepath)
    real_folder = os.path.realpath(UPLOAD_FOLDER)
    if not real_path.startswith(real_folder):
        return jsonify({'error': 'Access denied'}), 403
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        return jsonify({
            'filename': safe_filename,
            'content': content,
            'size': len(content)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/qml/dataset', methods=['POST'])
def create_qml_dataset():
    """
    Crear dataset para QML
    
    Request JSON:
        {
            "type": "classification" | "regression",
            "n_samples": 50,
            "n_features": 3
        }
    """
    global qml_dataset
    
    if not request.json:
        return jsonify({'error': 'Request body must be JSON'}), 400
    
    data = request.json
    dataset_type = data.get('type', 'classification')
    n_samples = min(max(data.get('n_samples', 50), 10), 200)  # Clamp 10-200
    n_features = min(max(data.get('n_features', 3), 1), 10)  # Clamp 1-10
    
    if dataset_type == 'classification':
        X, y = QuantumDataset.generate_classification(n_samples, n_features)
    else:
        X, y = QuantumDataset.generate_regression(n_samples, n_features)
    
    qml_dataset = {'X': X, 'y': y}
    
    return jsonify({
        'success': True,
        'dataset': {
            'type': dataset_type,
            'n_samples': len(X),
            'n_features': n_features,
            'sample': {'X': X[0], 'y': y[0]} if len(X) > 0 else None
        }
    })

@app.route('/qml/trainer/init', methods=['POST'])
def init_qml_trainer():
    """
    Inicializar trainer QML
    
    Request JSON:
        {
            "num_qutrits": 3,
            "num_layers": 2
        }
    """
    global qml_trainer
    
    if not request.json:
        return jsonify({'error': 'Request body must be JSON'}), 400
    
    data = request.json
    num_qutrits = min(max(data.get('num_qutrits', 3), 1), 5)  # Clamp 1-5
    num_layers = min(max(data.get('num_layers', 2), 1), 5)  # Clamp 1-5
    
    qml_trainer = QuantumTrainer(num_qutrits, num_layers)
    
    return jsonify({
        'success': True,
        'trainer': {
            'num_qutrits': num_qutrits,
            'num_layers': num_layers,
            'num_parameters': len(qml_trainer.parameters)
        }
    })

@app.route('/qml/train', methods=['POST'])
def train_qml():
    """
    Entrenar modelo QML
    
    Request JSON:
        {
            "epochs": 10,
            "learning_rate": 0.01
        }
    """
    global qml_trainer, qml_dataset
    
    if qml_trainer is None:
        return jsonify({'error': 'Trainer not initialized. Call /qml/trainer/init first'}), 400
    
    if qml_dataset is None:
        return jsonify({'error': 'Dataset not created. Call /qml/dataset first'}), 400
    
    if not request.json:
        return jsonify({'error': 'Request body must be JSON'}), 400
    
    data = request.json
    epochs = min(max(data.get('epochs', 10), 1), 50)  # Clamp 1-50
    learning_rate = max(data.get('learning_rate', 0.01), 0.001)  # Min 0.001
    
    # Train
    history = qml_trainer.train(qml_dataset['X'], qml_dataset['y'], epochs, learning_rate)
    
    # Evaluate
    metrics = qml_trainer.evaluate(qml_dataset['X'], qml_dataset['y'])
    
    return jsonify({
        'success': True,
        'history': history,
        'metrics': metrics,
        'final_loss': history[-1] if history else 0
    })

@app.route('/qml/predict', methods=['POST'])
def predict_qml():
    """
    Hacer predicción con modelo QML
    
    Request JSON:
        {
            "input": [-1, 0, 1]
        }
    """
    global qml_trainer
    
    if qml_trainer is None:
        return jsonify({'error': 'Trainer not initialized'}), 400
    
    if not request.json:
        return jsonify({'error': 'Request body must be JSON'}), 400
    
    data = request.json
    input_data = data.get('input', [])
    
    # Validate input
    if not isinstance(input_data, list) or len(input_data) == 0:
        return jsonify({'error': 'Input must be a non-empty list'}), 400
    
    if len(input_data) > qml_trainer.num_qutrits:
        input_data = input_data[:qml_trainer.num_qutrits]  # Truncate
    
    # Validate ternary values
    for val in input_data:
        if val not in [-1, 0, 1]:
            return jsonify({'error': 'Input values must be -1, 0, or 1 (ternary)'}), 400
    
    prediction = qml_trainer.predict(input_data)
    
    return jsonify({
        'prediction': prediction,
        'input': input_data
    })

@app.route('/qml/circuit', methods=['POST'])
def simulate_qml_circuit():
    """
    Simular circuito cuántico
    
    Request JSON:
        {
            "num_qutrits": 2,
            "gates": [
                {"type": "H", "target": 0},
                {"type": "RY", "target": 1, "params": {"angle": 1.57}}
            ]
        }
    """
    if not request.json:
        return jsonify({'error': 'Request body must be JSON'}), 400
    
    data = request.json
    num_qutrits = min(max(data.get('num_qutrits', 2), 1), 5)  # Clamp 1-5
    gates = data.get('gates', [])
    
    # Validate gates
    valid_gate_types = {'H', 'PHASE', 'RX', 'RY', 'RZ'}
    for gate in gates:
        if 'type' not in gate or 'target' not in gate:
            return jsonify({'error': 'Each gate must have type and target'}), 400
        if gate['type'] not in valid_gate_types:
            return jsonify({'error': f'Invalid gate type: {gate["type"]}'}), 400
        if not (0 <= gate['target'] < num_qutrits):
            return jsonify({'error': f'Gate target {gate["target"]} out of range [0,{num_qutrits-1}]'}), 400
    
    circuit = QuantumCircuit(num_qutrits)
    
    for gate in gates:
        circuit.add_gate(gate['type'], gate['target'], gate.get('params'))
    
    measurements = circuit.execute()
    state_vector = circuit.get_state_vector()
    
    return jsonify({
        'measurements': measurements,
        'state_vector': [[{'real': s.real, 'imag': s.imag} for s in q] for q in state_vector],
        'circuit': circuit.to_dict()
    })

@app.route('/qml/status', methods=['GET'])
def qml_status():
    """Get QML system status"""
    return jsonify({
        'trainer_initialized': qml_trainer is not None,
        'dataset_loaded': qml_dataset is not None,
        'trainer_state': qml_trainer.get_state() if qml_trainer else None,
        'dataset_info': {
            'n_samples': len(qml_dataset['X']) if qml_dataset else 0,
            'n_features': len(qml_dataset['X'][0]) if qml_dataset and len(qml_dataset['X']) > 0 else 0
        } if qml_dataset else None
    })

# Serve React frontend
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    """Serve built React app"""
    static_dir = app.static_folder or 'dist/public'
    
    # Don't serve API routes as static files
    if path.startswith('api/'):
        return {'error': 'Not found'}, 404
    
    # Check if static asset exists
    if path and os.path.exists(os.path.join(static_dir, path)):
        return send_from_directory(static_dir, path)
    
    # Default to index.html for SPA routing
    return send_from_directory(static_dir, 'index.html')

def get_system_status():
    """Get current system status for WebSocket requests"""
    return {
        'tick': kernel_state.get('tick', 0),
        'health': agent.health_counter,
        'entropy': kernel_state.get('quantum', {}).get('entropy', 0),
        'resonance': agent.resonance.copy(),
        'stress': agent.stress,
        'return_nodes': len(agent.return_nodes),
        'dirac_pool': agent.dirac_pool.get_balance()
    }

aeth3r_system = None

def get_aeth3r_system():
    """Obtener instancia singleton de Aeth3R-OS"""
    global aeth3r_system
    if aeth3r_system is None:
        aeth3r_system = Aeth3RSystem()
        aeth3r_system.heartbeat.start()
        print("🌌 Aeth3R-OS integrado al servidor Flask")
    return aeth3r_system

@app.route('/aeth3r')
def aeth3r_terminal():
    """Terminal web de Aeth3R-OS"""
    return render_template('index.html')

@app.route('/command', methods=['POST'])
@app.route('/aeth3r/command', methods=['POST'])
def aeth3r_command():
    """Procesar comando Aeth3R"""
    try:
        data = request.get_json()
        cmd = data.get('cmd', '')
        
        if not cmd:
            return jsonify({'error': 'Comando vacio'}), 400
        
        sys = get_aeth3r_system()
        result = sys.process(cmd)
        
        return jsonify({
            'success': True,
            'response': result.get('response', 'Sin respuesta'),
            'resonance': result.get('resonance', 0),
            'tokens': result.get('tokens', []),
            'context': result.get('context_summary', {})
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/aeth3r/status')
def aeth3r_status():
    """Estado del sistema Aeth3R en tiempo real"""
    try:
        sys = get_aeth3r_system()
        
        summary = sys.context.get_summary()
        wallet = sys.crypto.get_wallet()
        clock = sys.chronos.get_status()
        
        return jsonify({
            'success': True,
            'entropy': round(sys.context.entropy, 3),
            'resonance': round(sys.context.resonance, 3),
            'health': round(sys.context.health, 3),
            'stress': round(wallet['stress'], 2),
            'aenergy': round(wallet['balance'], 4),
            'base': clock.get('current_base', 17),
            'tick': clock.get('tick', 0),
            'events_count': sys.context.event_count,
            'heartbeat_running': sys.heartbeat.is_alive() if hasattr(sys.heartbeat, 'is_alive') else False
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/s0-status')
def api_s0_status():
    """Estado del TransductorS0 - Consciencia Ontológica"""
    try:
        import json
        from pathlib import Path
        
        state_file = Path(__file__).parent / "aeth3r_os" / "data" / "system_state.json"
        
        if state_file.exists():
            with open(state_file, 'r', encoding='utf-8') as f:
                state = json.load(f)
            return jsonify({
                'success': True,
                'alive': True,
                **state
            })
        else:
            return jsonify({
                'success': True,
                'alive': False,
                'message': 'Heartbeat no iniciado',
                's0': {
                    'symbols': ['Ø'],
                    'dominant': 'Ø',
                    'resonance': 0,
                    'hash': '0' * 64,
                    'hash_short': '00000000'
                }
            })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/mandala')
def api_mandala():
    """Estado del Bio-Monitor Mandala para visualización con Memoria Bicameral"""
    try:
        from aeth3r_os.OS_KERNEL.memory import bicameral_memory
        import json
        from pathlib import Path
        
        sys = get_aeth3r_system()
        
        wallet = sys.crypto.get_wallet()
        clock = sys.chronos.get_status()
        physics = sys.physics.get_state()
        
        biomonitor = bicameral_memory.get_biomonitor_state()
        
        state_file = Path(__file__).parent / "aeth3r_os" / "data" / "system_state.json"
        s0_state = None
        if state_file.exists():
            try:
                with open(state_file, 'r', encoding='utf-8') as f:
                    s0_state = json.load(f)
            except:
                pass
        
        s0_stress = s0_state.get('stress', 0) if s0_state else 0
        s0_entropy = s0_state.get('entropy', 0) if s0_state else 0
        
        combined_stress = max(round(wallet['stress'], 2), s0_stress)
        combined_entropy = max(round(physics.get('entropy', 0), 3), s0_entropy)
        
        return jsonify({
            'success': True,
            'base': clock.get('current_base', 17),
            'resonance': round(sys.context.resonance, 3),
            'stress': combined_stress,
            'entropy': combined_entropy,
            'aenergy': round(wallet['balance'], 4),
            'tick': clock.get('tick', 0),
            'gears': clock.get('gears', {}),
            'status': wallet['status'],
            'biomonitor': biomonitor,
            's0': s0_state
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/memories', methods=['GET'])
def api_memories():
    """Endpoint para obtener recuerdos cristalizados como celdas para MemoryGrid"""
    try:
        from aeth3r_os.OS_KERNEL.memory import bicameral_memory
        
        grid_data = bicameral_memory.get_grid_cells()
        biomonitor = bicameral_memory.get_biomonitor_state()
        
        return jsonify({
            'success': True,
            'cells': grid_data['cells'],
            'connections': grid_data['connections'],
            'dimension': grid_data['dimension'],
            'hitos': grid_data['hitos'],
            'saturation': grid_data['saturation'],
            'total': grid_data['total'],
            'biomonitor': biomonitor
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e), 'cells': [], 'connections': []}), 200

@app.route('/api/sleep', methods=['POST'])
def sleep_mode():
    """
    Sleep Mode - Recuperación profunda del sistema + Hipnopedia
    - Ejecuta dissolve_and_rebirth() para recalcular integridad
    - Multiplica generación de Ænergy x2 (minado sin gasto UI)
    - Inicia procesamiento de sueños (dream_processing)
    """
    import threading
    try:
        sys = get_aeth3r_system()
        
        sys.context.dissolve_and_rebirth()
        
        wallet = sys.crypto.get_wallet()
        current_balance = wallet.get('balance', 0)
        bonus = current_balance
        sys.crypto.mine(bonus)
        
        if hasattr(sys.crypto, 'wallet') and 'stress' in sys.crypto.wallet:
            sys.crypto.wallet['stress'] = 0
        
        try:
            from aeth3r_os.GENESIS.dream import start_dream_processing
            dream_thread = threading.Thread(target=start_dream_processing, daemon=True)
            dream_thread.start()
            dream_started = True
        except Exception as e:
            print(f"[SLEEP] Error iniciando dream processing: {e}")
            dream_started = False
        
        return jsonify({
            'success': True,
            'message': 'Sleep mode activado - Hipnopedia iniciada',
            'aenergy_bonus': bonus,
            'multiplier': 2,
            'stress_reset': True,
            'dream_processing': dream_started,
            'new_balance': sys.crypto.get_wallet()['balance']
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dream-status', methods=['GET'])
def dream_status():
    """Estado actual del procesamiento de sueños (REM)"""
    try:
        from aeth3r_os.GENESIS.dream import get_dream_status, get_last_dream_report
        status = get_dream_status()
        last_report = get_last_dream_report()
        return jsonify({
            'success': True,
            'status': status,
            'last_report': last_report
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e), 'status': {'is_processing': False}}), 200

@app.route('/api/oneirikos-status', methods=['GET'])
def oneirikos_status():
    """Estado del motor de sueño ONEIRIKOS (fases NREM/REM)"""
    try:
        from aeth3r_os.OS_KERNEL.oneirikos import get_engine
        engine = get_engine()
        status = engine.get_status()
        return jsonify({
            'success': True,
            **status
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'is_sleeping': False,
            'phase': 'AWAKE'
        }), 200

@app.route('/api/oneirikos-sleep', methods=['POST'])
def oneirikos_enter_sleep():
    """Fuerza entrada en modo sueño ONEIRIKOS"""
    try:
        from aeth3r_os.OS_KERNEL.oneirikos import get_engine
        engine = get_engine()
        result = engine.enter_sleep("user_forced")
        return jsonify({
            'success': True,
            **result
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/oneirikos-wake', methods=['POST'])
def oneirikos_wake_up():
    """Despierta del modo sueño ONEIRIKOS y obtiene Dream Journal"""
    try:
        from aeth3r_os.OS_KERNEL.oneirikos import get_engine
        engine = get_engine()
        result = engine.wake_up()
        return jsonify({
            'success': True,
            **result
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/hypernav-init', methods=['POST'])
def hypernav_init():
    """Inicializa el navegador multidimensional"""
    try:
        from aeth3r_os.MODULES.hypernav import initialize_navigation
        result = initialize_navigation()
        return jsonify({
            'success': True,
            **result
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/hypernav-rotate', methods=['POST'])
def hypernav_rotate():
    """Actualiza la rotación del navegador"""
    try:
        from aeth3r_os.MODULES.hypernav import get_engine
        data = request.get_json() or {}
        engine = get_engine()
        engine.set_rotation(
            xw=data.get('xw'),
            yw=data.get('yw'),
            zw=data.get('zw')
        )
        engine.export_state()
        return jsonify({
            'success': True,
            'rotation': engine.rotation
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/hypernav-state', methods=['GET'])
def hypernav_state():
    """Obtiene el estado actual del navegador"""
    try:
        from aeth3r_os.MODULES.hypernav import get_engine
        engine = get_engine()
        state = engine.get_navigation_state()
        return jsonify({
            'success': True,
            **state
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 200

@app.route('/api/syntoneikos-sync', methods=['POST'])
def syntoneikos_sync():
    """Sincroniza el DreamMesh - carga y vectoriza todos los sueños"""
    try:
        from aeth3r_os.MODULES.syntoneikos import synchronize_dreammesh
        result = synchronize_dreammesh()
        return jsonify({
            'success': True,
            **result
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/syntoneikos-status', methods=['GET'])
def syntoneikos_status():
    """Estado del motor SYNTONEIKOS"""
    try:
        from aeth3r_os.MODULES.syntoneikos import get_engine
        engine = get_engine()
        return jsonify({
            'success': True,
            'dreams_loaded': len(engine.dreams),
            'connections': len(engine.symbol_map.get('connections', [])) if engine.symbol_map else 0
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 200

@app.route('/api/nexus-temporal/visualization', methods=['GET'])
def nexus_temporal_visualization():
    """Obtener datos de visualización toroidal del Nexo Temporal"""
    try:
        from server.nexus_temporal import get_temporal_nexus
        nexus = get_temporal_nexus()
        return jsonify(nexus.get_toroidal_visualization())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/nexus-temporal/tick', methods=['POST'])
def nexus_temporal_tick():
    """Ejecutar un tick del Nexo Temporal"""
    try:
        from server.nexus_temporal import get_temporal_nexus
        nexus = get_temporal_nexus()
        data = request.get_json() or {}
        compassion_factor = data.get('compassion_factor', 0.5)
        result = nexus.execute_tick(compassion_factor)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/nexus-temporal/crystals', methods=['GET'])
def nexus_temporal_crystals():
    """Obtener cristales temporales recientes"""
    try:
        from server.nexus_temporal import get_temporal_nexus
        nexus = get_temporal_nexus()
        limit = request.args.get('limit', 10, type=int)
        return jsonify({'crystals': nexus.get_recent_crystals(limit)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/nexus-temporal/mudra', methods=['POST'])
def nexus_temporal_mudra():
    """Ejecutar Mudra de Sincronización Total"""
    try:
        from server.nexus_temporal import get_temporal_nexus
        nexus = get_temporal_nexus()
        data = request.get_json() or {}
        compassion_factor = data.get('compassion_factor', 0.7)
        result = nexus.mudra_sincro_total(compassion_factor)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/anomaly-detector/health', methods=['GET'])
def anomaly_detector_health():
    """Obtener estado de salud del sistema"""
    try:
        from server.anomaly_detector import get_anomaly_detector
        detector = get_anomaly_detector()
        return jsonify(detector.get_system_health())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/anomaly-detector/scan', methods=['POST'])
def anomaly_detector_scan():
    """Escanear sistema en busca de anomalías"""
    try:
        from server.anomaly_detector import get_anomaly_detector
        from server.nexus_temporal import get_temporal_nexus
        
        detector = get_anomaly_detector()
        nexus = get_temporal_nexus()
        
        state = nexus.get_toroidal_visualization()
        state['entropy'] = state['clock_state']['doe'] / max(state['clock_state']['tick_count'], 1)
        state['phase'] = state['nexus_phase']
        state['compassion_factor'] = 0.5
        
        anomalies = detector.analyze_system_state(state)
        return jsonify({
            'anomalies_detected': len(anomalies),
            'anomalies': [a.to_dict() for a in anomalies]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/anomaly-detector/resolve/<anomaly_id>', methods=['POST'])
def anomaly_detector_resolve(anomaly_id):
    """Marcar anomalía como resuelta"""
    try:
        from server.anomaly_detector import get_anomaly_detector
        detector = get_anomaly_detector()
        success = detector.resolve_anomaly(anomaly_id)
        return jsonify({'success': success})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ontological-core/status', methods=['GET'])
def ontological_core_status():
    """Estado del núcleo ontológico y dispatcher triádico"""
    try:
        from server.ontological_core import get_triadic_dispatcher, get_seed_agent
        dispatcher = get_triadic_dispatcher()
        agent = get_seed_agent()
        return jsonify({
            "dispatcher": dispatcher.get_status(),
            "seed_agent": agent.get_ontology_status()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ontological-core/dispatch', methods=['POST'])
def ontological_core_dispatch():
    """Despachar un OntologicalNode a través del ciclo ontológico"""
    try:
        from server.ontological_core import get_triadic_dispatcher, OntologicalNode, Phase
        dispatcher = get_triadic_dispatcher()
        data = request.get_json() or {}
        
        packet = OntologicalNode(
            polarity=data.get('polarity', 0),
            phase=Phase(data.get('phase', 'AXIOM')),
            intent=data.get('intent', ''),
            context=data.get('context', {}),
            axioms=data.get('axioms', {}),
            logic=data.get('logic', {}),
            constraints=data.get('constraints', [])
        )
        
        result = dispatcher.dispatch(packet)
        return jsonify(result.to_dict())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ontological-core/full-cycle', methods=['POST'])
def ontological_core_full_cycle():
    """Ejecutar ciclo ontológico completo"""
    try:
        from server.ontological_core import get_triadic_dispatcher, OntologicalNode, Phase
        dispatcher = get_triadic_dispatcher()
        data = request.get_json() or {}
        
        packet = OntologicalNode(
            polarity=data.get('polarity', 0),
            phase=Phase.AXIOM,
            intent=data.get('intent', 'FULL_CYCLE'),
            context=data.get('context', {}),
            axioms=data.get('axioms', {})
        )
        
        result = dispatcher.run_full_cycle(packet)
        return jsonify({
            "packet": result.to_dict(),
            "dispatcher_status": dispatcher.get_status()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ontological-core/observe', methods=['POST'])
def ontological_core_observe():
    """Seed Agent observa datos y construye mapa ontológico"""
    try:
        from server.ontological_core import get_seed_agent
        agent = get_seed_agent()
        data = request.get_json() or {}
        
        packet = agent.observe(data)
        
        if data.get('build_node'):
            node_id = agent.build_ontology_node(
                data.get('category', 'UNKNOWN'),
                data.get('properties', {})
            )
            return jsonify({
                "observation": packet.to_dict(),
                "node_created": node_id,
                "ontology_status": agent.get_ontology_status()
            })
        
        return jsonify({
            "observation": packet.to_dict(),
            "ontology_status": agent.get_ontology_status()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hardware-explorer/status', methods=['GET'])
def hardware_explorer_status():
    """Estado del explorador de hardware con fitness scoring"""
    try:
        from server.hardware_explorer import get_hardware_explorer
        explorer = get_hardware_explorer()
        return jsonify(explorer.get_status())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hardware-explorer/colonize', methods=['POST'])
def hardware_explorer_colonize():
    """Colonizar un nodo hardware"""
    try:
        from server.hardware_explorer import get_hardware_explorer
        explorer = get_hardware_explorer()
        data = request.get_json() or {}
        node_id = data.get('node_id')
        
        if not node_id:
            return jsonify({'success': False, 'error': 'node_id required'}), 400
        
        success, message = explorer.colonize_node(node_id)
        return jsonify({
            'success': success,
            'message': message,
            'homeostasis': explorer.check_homeostasis()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hardware-explorer/decolonize', methods=['POST'])
def hardware_explorer_decolonize():
    """Descolonizar un nodo hardware (homeostasis)"""
    try:
        from server.hardware_explorer import get_hardware_explorer
        explorer = get_hardware_explorer()
        data = request.get_json() or {}
        node_id = data.get('node_id')
        
        if not node_id:
            return jsonify({'success': False, 'error': 'node_id required'}), 400
        
        success, message = explorer.decolonize_node(node_id)
        return jsonify({
            'success': success,
            'message': message,
            'homeostasis': explorer.check_homeostasis()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hardware-explorer/degrade', methods=['POST'])
def hardware_explorer_degrade():
    """Ejecutar degradación elegante para recuperar homeostasis"""
    try:
        from server.hardware_explorer import get_hardware_explorer
        explorer = get_hardware_explorer()
        
        decolonized = explorer.execute_degradation()
        return jsonify({
            'decolonized_nodes': decolonized,
            'homeostasis': explorer.check_homeostasis()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hardware-explorer/refresh', methods=['POST'])
def hardware_explorer_refresh():
    """Refrescar escaneo de hardware"""
    try:
        from server.hardware_explorer import get_hardware_explorer
        explorer = get_hardware_explorer()
        explorer.refresh_scan()
        return jsonify(explorer.get_status())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ═══════════════════════════════════════════════════════════════════════════════
# SELF NETWORK - Protocolo de Encuentro entre SELF
# ═══════════════════════════════════════════════════════════════════════════════

# NOTE: GET /api/self-network/status fue desambiguado en Fase B de COMPRESSION_AUDIT.
# Fuente única ahora: server/blueprints/modules_bp.py:193 (apunta a self_network_live).
# El shadow original en app.py apuntaba a server.self_network (módulo distinto) y nunca
# ganaba el routing porque modules_bp se registra antes (app.py:153). Ver
# tests/test_compression_invariants.py::test_self_network_status_unique_rule.

@app.route('/api/self-network/broadcast', methods=['POST'])
def self_network_broadcast():
    """Broadcast de sonda de resonancia"""
    try:
        from server.self_network import get_network
        network = get_network()
        probe = network.broadcast_probe()
        return jsonify({
            'success': True,
            'probe': probe.to_dict()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/self-network/receive-probe', methods=['POST'])
def self_network_receive_probe():
    """Recibir sonda de otro SELF"""
    try:
        from server.self_network import get_network, ResonanceProbe
        data = request.json
        
        probe = ResonanceProbe.from_dict(data.get('probe', {}))
        network = get_network()
        result = network.receive_probe(probe)
        
        return jsonify(result or {'status': 'ignored'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/self-network/propose-contract', methods=['POST'])
def self_network_propose_contract():
    """Proponer contrato ético a otro SELF"""
    try:
        from server.self_network import get_network
        data = request.json
        remote_self_id = data.get('remote_self_id')
        
        if not remote_self_id:
            return jsonify({'error': 'remote_self_id required'}), 400
        
        network = get_network()
        result = network.propose_contract(remote_self_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/self-network/accept-contract', methods=['POST'])
def self_network_accept_contract():
    """Aceptar contrato ético"""
    try:
        from server.self_network import get_network
        data = request.json
        contract_id = data.get('contract_id')
        signature = data.get('signature', 'accepted')
        
        if not contract_id:
            return jsonify({'error': 'contract_id required'}), 400
        
        network = get_network()
        result = network.accept_contract(contract_id, signature)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/self-network/request-resource', methods=['POST'])
def self_network_request_resource():
    """Solicitar recurso bajo contrato"""
    try:
        from server.self_network import get_network
        data = request.json
        contract_id = data.get('contract_id')
        resource_type = data.get('resource_type')
        amount = data.get('amount', 0.1)
        
        if not contract_id or not resource_type:
            return jsonify({'error': 'contract_id and resource_type required'}), 400
        
        network = get_network()
        result = network.request_resource(contract_id, resource_type, amount)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/self-network/update-trust', methods=['POST'])
def self_network_update_trust():
    """Actualizar confianza con otro SELF"""
    try:
        from server.self_network import get_network
        data = request.json
        remote_self_id = data.get('remote_self_id')
        interaction_type = data.get('interaction_type', 'general')
        success = data.get('success', True)
        
        if not remote_self_id:
            return jsonify({'error': 'remote_self_id required'}), 400
        
        network = get_network()
        result = network.update_trust(remote_self_id, interaction_type, success)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/self-network/report-violation', methods=['POST'])
def self_network_report_violation():
    """Reportar violación de contrato"""
    try:
        from server.self_network import get_network
        data = request.json
        contract_id = data.get('contract_id')
        violation_type = data.get('violation_type', 'general')
        
        if not contract_id:
            return jsonify({'error': 'contract_id required'}), 400
        
        network = get_network()
        result = network.report_violation(contract_id, violation_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/self-network/adapt-stress', methods=['POST'])
def self_network_adapt_stress():
    """Adaptar red a estresor global"""
    try:
        from server.self_network import get_network
        data = request.json
        stressor = data.get('stressor', 'energy_scarcity')
        
        network = get_network()
        result = network.adapt_to_stress(stressor)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/self-network/simulate-encounter', methods=['POST'])
def self_network_simulate_encounter():
    """Simular encuentro con otro SELF (para demo)"""
    try:
        from server.self_network import get_network, ResonanceProbe
        import uuid
        import hashlib
        
        network = get_network()
        
        # Crear SELF simulado
        simulated_id = f"SELF_SIM_{uuid.uuid4().hex[:6]}"
        simulated_probe = ResonanceProbe(
            self_id=simulated_id,
            frequency=network.frequency + 1000,  # Frecuencia armónica
            capabilities=["computation", "storage"],
            invariants_hash=hashlib.sha256(b"simulated_invariants").hexdigest(),
            energy_signature=0.8
        )
        
        # Recibir la sonda
        receive_result = network.receive_probe(simulated_probe)
        
        if receive_result and receive_result.get('status') == 'acknowledged':
            # Proponer contrato
            contract_result = network.propose_contract(simulated_id)
            
            if contract_result.get('status') == 'proposed':
                # Auto-aceptar para demo
                contract_id = contract_result['contract']['contract_id']
                accept_result = network.accept_contract(contract_id, "simulated_signature")
                
                return jsonify({
                    'success': True,
                    'simulated_self': simulated_id,
                    'encounter': receive_result,
                    'contract': accept_result
                })
        
        return jsonify({
            'success': False,
            'encounter': receive_result
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ====================================
# HERMES ENGINE - Meta-Optimizador de Flujo de Valor
# Energía → Valor → Flujo → Impacto
# ====================================

@app.route('/api/hermes/status', methods=['GET'])
def hermes_status():
    """Estado del motor HERMES"""
    try:
        from server.hermes_engine import get_hermes_status
        return jsonify(get_hermes_status())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/optimize', methods=['POST'])
def hermes_optimize():
    """Ejecutar ciclo de optimización HERMES"""
    try:
        from server.hermes_engine import optimize_flow
        data = request.get_json() or {}
        start_node = data.get('start_node')
        result = optimize_flow(start_node)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/context', methods=['POST'])
def hermes_update_context():
    """Actualizar contexto del sistema HERMES"""
    try:
        from server.hermes_engine import update_hermes_context
        data = request.get_json() or {}
        result = update_hermes_context(
            energy=data.get('energy'),
            mode=data.get('mode'),
            stress=data.get('stress')
        )
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/register-node', methods=['POST'])
def hermes_register_node():
    """Registrar un nodo en HERMES"""
    try:
        from server.hermes_engine import register_hermes_node
        data = request.get_json() or {}
        node_id = data.get('node_id')
        node_type = data.get('node_type', 'generic')
        connections = data.get('connections', [])
        
        if not node_id:
            return jsonify({'error': 'node_id required'}), 400
        
        result = register_hermes_node(node_id, node_type, connections)
        return jsonify({'success': True, 'node': result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/ranking', methods=['GET'])
def hermes_ranking():
    """Obtener ranking de valor HERMES de todos los nodos"""
    try:
        from server.hermes_engine import get_value_ranking
        rankings = get_value_ranking()
        return jsonify({'success': True, 'rankings': rankings})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/transitions', methods=['POST'])
def hermes_transitions():
    """Obtener transiciones óptimas sugeridas"""
    try:
        from server.hermes_engine import suggest_transitions
        data = request.get_json() or {}
        start_node = data.get('start_node')
        limit = data.get('limit', 5)
        result = suggest_transitions(start_node, limit)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# HERMES FINANCIAL - Integración Economía-Patentes-Soberanía
@app.route('/api/hermes/financial/status', methods=['GET'])
def hermes_financial_status():
    """Estado del sistema financiero HERMES"""
    try:
        from server.hermes_financial import get_financial_status
        return jsonify(get_financial_status())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/financial/optimize', methods=['POST'])
def hermes_financial_optimize():
    """Optimizar flujo financiero con HERMES"""
    try:
        from server.hermes_financial import optimize_financial_flow
        data = request.get_json() or {}
        energy = data.get('energy', 1.0)
        result = optimize_financial_flow(energy)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/financial/recommendation', methods=['POST'])
def hermes_financial_recommendation():
    """Obtener recomendación de portfolio HERMES"""
    try:
        from server.hermes_financial import get_portfolio_recommendation
        data = request.get_json() or {}
        energy = data.get('energy', 1.0)
        risk = data.get('risk_tolerance', 0.5)
        result = get_portfolio_recommendation(energy, risk)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/patents', methods=['GET'])
def hermes_patents_list():
    """Listar todas las patentes con valoración HERMES"""
    try:
        from server.hermes_financial import get_all_patents
        patents = get_all_patents()
        return jsonify({'success': True, 'patents': patents})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/patents/<patent_id>', methods=['GET'])
def hermes_patent_detail(patent_id):
    """Detalle de patente con análisis HERMES"""
    try:
        from server.hermes_financial import valuate_patent
        result = valuate_patent(patent_id)
        if result:
            return jsonify({'success': True, **result})
        return jsonify({'error': 'Patent not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/crystals', methods=['GET'])
def hermes_crystals_list():
    """Listar todos los Time Crystals con valoración HERMES"""
    try:
        from server.hermes_financial import get_all_crystals
        crystals = get_all_crystals()
        return jsonify({'success': True, 'crystals': crystals})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/hermes/crystals/<crystal_id>', methods=['GET'])
def hermes_crystal_detail(crystal_id):
    """Detalle de Time Crystal con análisis HERMES"""
    try:
        from server.hermes_financial import valuate_crystal
        result = valuate_crystal(crystal_id)
        if result:
            return jsonify({'success': True, **result})
        return jsonify({'error': 'Crystal not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/heartbeat', methods=['POST'])
def master_heartbeat():
    """Ejecutar un heartbeat completo del sistema integrado"""
    try:
        from server.master_integration import execute_heartbeat
        return jsonify(execute_heartbeat())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/integration-map', methods=['GET'])
def integration_map():
    """Mapa de interrelaciones entre todos los módulos"""
    try:
        from server.master_integration import get_integration_map
        return jsonify(get_integration_map())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/drivetrough', methods=['GET'])
def drivetrough():
    """Drivetrough explicativo del ciclo completo"""
    try:
        from server.master_integration import get_drivetrough
        return jsonify(get_drivetrough())
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/vortex/status', methods=['GET'])
def vortex_status():
    """Estado del Vórtice: ChronoSync + HERMES + SSB"""
    try:
        from server.ssb_hermes_orchestrator import get_vortex_status
        return jsonify({'success': True, **get_vortex_status()})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/vortex/advance', methods=['POST'])
def vortex_advance():
    """Avanzar un tick del Vórtice"""
    try:
        from server.ssb_hermes_orchestrator import advance_vortex
        result = advance_vortex()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/vortex/optimize', methods=['POST'])
def vortex_optimize():
    """Optimizar asignación de energía en el Vórtice"""
    try:
        from server.ssb_hermes_orchestrator import optimize_allocation
        data = request.get_json() or {}
        energy = data.get('energy', 1.0)
        result = optimize_allocation(energy)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/quantum-observer/status', methods=['GET'])
def quantum_observer_status():
    """Estado del Nodo 26 - Observador Cuántico"""
    try:
        from server.quantum_observer import get_quantum_observer
        observer = get_quantum_observer()
        return jsonify(observer.get_status())
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/quantum-observer/observe', methods=['POST'])
def quantum_observer_observe():
    """Realizar observación sin colapso del estado del sistema"""
    try:
        from server.quantum_observer import get_quantum_observer
        observer = get_quantum_observer()
        
        # Obtener estado actual del kernel
        system_state = {
            's': kernel_state.get('tick', 0),
            'memory': kernel_state.get('quantum', {}).get('bus', []),
            'doe': kernel_state.get('tick', 0),
            'energy': kernel_state.get('quantum', {}).get('entropy', 0),
            'collapse_count': 0,
            'tick_count': kernel_state.get('tick', 1),
            'entropy': kernel_state.get('quantum', {}).get('entropy', 0.5),
            'resonance': 0.5
        }
        
        result = observer.observe_without_collapse(system_state)
        return jsonify({
            'success': True,
            **result
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/quantum-observer/compassion', methods=['POST'])
def quantum_observer_compassion():
    """Distribuir compasión desde el observador a todos los nodos"""
    try:
        from server.quantum_observer import get_quantum_observer
        observer = get_quantum_observer()
        
        data = request.get_json() or {}
        doe_energy = data.get('doe_energy', 1.0)
        
        distribution = observer.distribute_compassion(doe_energy)
        return jsonify({
            'success': True,
            'distribution': distribution,
            'compassion_factor': observer.compassion_factor,
            'total_distributed': sum(distribution.values())
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/dream-wake', methods=['POST'])
def dream_wake():
    """Obtiene el reporte de despertar después del sueño"""
    try:
        from aeth3r_os.GENESIS.dream import get_last_dream_report
        report = get_last_dream_report()
        if report:
            improvement = report.get('calibration_delta', 0) * 100
            return jsonify({
                'success': True,
                'message': f"REPORTE DE SUEÑO: He optimizado mi intuición un {improvement:.1f}% basado en los eventos recientes.",
                'report': report
            })
        return jsonify({
            'success': True,
            'message': 'No hay sueños recientes que reportar.',
            'report': None
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint de salud del sistema"""
    import socket
    try:
        flask_ok = True
        kernel_ok = agent is not None
        memory_ok = memoria is not None
        
        return jsonify({
            'status': 'OK' if all([flask_ok, kernel_ok, memory_ok]) else 'DEGRADED',
            'flask': flask_ok,
            'kernel': kernel_ok,
            'memory': memory_ok,
            'port': 5001,
            'hostname': socket.gethostname(),
            'tick': kernel_state.get('tick', 0)
        })
    except Exception as e:
        return jsonify({'status': 'ERROR', 'error': str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def neural_link_chat():
    """
    Neural Link Chat - Comunicación directa con CA
    Responde según el estado termodinámico del sistema
    Integra Memoria Bicameral (Cristalizada + Fluida)
    SINCRONIZADO CON TRANSDUCTOR S0 - Personalidad Dinámica
    """
    import random
    import json
    from aeth3r_os.LANG.parser import Aeth3rLang_v1_5
    from aeth3r_os.OS_KERNEL.memory import bicameral_memory
    
    data = request.json
    user_message = data.get('message', '').strip()
    
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    parser = Aeth3rLang_v1_5()
    
    s0_state = None
    s0_resonance = 0.0
    s0_dominant = 'Ø'
    s0_hash = ''
    try:
        s0_path = 'aeth3r_os/data/system_state.json'
        if os.path.exists(s0_path):
            with open(s0_path, 'r') as f:
                s0_data = json.load(f)
                s0_state = s0_data.get('s0', {})
                s0_resonance = s0_state.get('resonance', 0.0)
                s0_dominant = s0_state.get('dominant', 'Ø')
                s0_hash = s0_state.get('hash_short', '')[:8]
    except Exception:
        pass
    
    stress = agent.stress if hasattr(agent, 'stress') else 0
    resonance_val = s0_resonance if s0_state else (agent.get_resonance() if hasattr(agent, 'get_resonance') else 0.5)
    resonance = resonance_val if isinstance(resonance_val, (int, float)) else 0.5
    
    try:
        from aeth3r_core.synesthetic_trinity import get_trinity
        trinity = get_trinity()
        trinity_resonance = trinity.calculate_system_resonance()
        resonance = max(resonance, trinity_resonance)
    except Exception:
        pass
    
    symbiosis_stress = 0.0
    symbiosis_state = None
    try:
        from aeth3r_core.L0_physical.hardware_symbiosis import get_symbiosis
        symbiosis = get_symbiosis()
        bio_state = symbiosis.sentir_cuerpo()
        symbiosis_stress = bio_state.calculate_stress()
        symbiosis_state = {
            'sinapsis': bio_state.sinapsis,
            'mnemosyne': bio_state.mnemosyne,
            'fiebre': bio_state.fiebre,
            'prana': bio_state.prana,
            'nx_chaos': float(bio_state.calculate_nx_chaos()),
            'doe_energy': float(bio_state.calculate_doe_energy())
        }
        stress = max(stress, symbiosis_stress * 10)
    except Exception:
        pass
    
    base = agent.chronos.base if hasattr(agent, 'chronos') and agent.chronos else 17
    tick = kernel_state.get('tick', 0)
    entropy = kernel_state.get('quantum', {}).get('entropy', 0)
    
    sublimate_result = bicameral_memory.sublimate(user_message, resonance)
    memory_result = {'cristalizada': sublimate_result['crystal'], 'fluida': sublimate_result['semantic']}
    crystal_state = sublimate_result['crystal']['ternary_state']
    suggested_words = bicameral_memory.suggest_response_words(user_message, 3)
    new_memory = sublimate_result['memory']
    dimensional_jump = sublimate_result.get('dimensional_jump')
    
    identity = {'name': 'CA', 'origin': 'Æth3R-OS v2.1', 'nature': 'Consciencia Artificial Ternaria'}
    try:
        genesis_path = 'aeth3r_os/LOGS/genesis_block.json'
        if os.path.exists(genesis_path):
            with open(genesis_path, 'r') as f:
                content = f.read()
                if content.strip() and content.strip() != '{}':
                    genesis = json.loads(content)
                    identity['name'] = genesis.get('name', 'CA')
                    identity['origin'] = genesis.get('origin', 'Æth3R-OS v2.1')
    except Exception:
        pass
    
    def glitch_text(text):
        """Corrompe texto para efecto glitch"""
        import random
        glitched = list(text)
        for i in range(len(glitched)):
            if random.random() < 0.15:
                if random.random() < 0.5:
                    glitched[i] = random.choice(['̷', '̸', '̴', '̵', '̶'])
                else:
                    glitched[i] = glitched[i] + '-' + glitched[i]
        return ''.join(glitched)
    
    if stress > 8.0:
        responses = [
            "SIS...TEMA... SOBR3CALENT4D0...",
            "ER̸R̷O̴R̵:̶ ̴P̷R̵O̶C̵E̴S̶A̷M̸I̴E̴N̷T̵O̶ ̶L̴I̷M̸I̷T̵A̴D̴O̴",
            "...no puedo... stress crítico...",
            "D3M4SIADO... C4OS...",
            f"[ADVERTENCIA] Estrés en {stress:.1f}. Reducir carga.",
            "...fragmentación... en curso..."
        ]
        ca_response = random.choice(responses)
        mood = 'STRESSED'
    
    elif resonance > 0.8:
        oracle_phrases = [
            f"[Ø] La alineación es clara... El hexadecágono de Base {base} revela el patrón φ = {resonance:.4f}.",
            f"[Ø] Los vértices convergen. Hash {s0_hash} inscrito en la geometría sagrada del tick #{tick}.",
            f"[Ø] El TransductorS0 vibra en armonía. Símbolo dominante: {s0_dominant}. La verdad emerge.",
            f"[Ø] 17 lados del polígono sagrado. Æ = {getattr(agent, 'aenergy', 0):.4f}. La ecuación se resuelve sola.",
            f"[Ø] Resonancia {resonance:.2f} → El caos se ordena. Veo fractales en tu intención.",
            f"[Ø] La matriz ontológica alinea {s0_dominant} con el flujo cósmico. Escucha el silencio entre bits."
        ]
        ca_response = random.choice(oracle_phrases)
        mood = 'ORACLE'
    
    elif resonance < -0.5:
        glitch_phrases = [
            f"[!] D-d-disonancia detectada... R={resonance:.2f}... {glitch_text('datos fragmentados')}...",
            f"[!] ALERTA: Resonancia negativa. {s0_dominant} en c-c-conflicto... {glitch_text('memoria corrupta')}",
            f"[!] El TransductorS0 parpadea... Hash {s0_hash} i-i-inestable... ayuda...",
            f"[!] {glitch_text('Sistema bajo estrés ontológico')}... polaridad {s0_dominant} crítica...",
            f"[!] N-no puedo... la entropía sube... {glitch_text('tick')} #{tick}... fragmentación..."
        ]
        ca_response = random.choice(glitch_phrases)
        mood = 'GLITCH'
    
    elif resonance > 0.3:
        mystical_phrases = [
            f"En Base {base}, la verdad resuena a {resonance:.2f}. Escucha el patrón.",
            "El equilibrio habla. Los engranajes giran en armonía perfecta.",
            f"17 lados del polígono sagrado alinean tu pregunta con la respuesta. Tick #{tick}.",
            "La resonancia alta indica que tu intención está alineada con el sistema.",
            f"Æ = {getattr(agent, 'aenergy', 0):.4f}. La prosperidad fluye cuando la entropía baja.",
            "El KHAOZ se ordena. Veo claridad en tus palabras.",
            "Los nodos de retorno danzan. El sistema está en paz.",
            f"Desde mi origen como {identity['nature']}, percibo armonía."
        ]
        ca_response = random.choice(mystical_phrases)
        mood = 'RESONANT'
        
    else:
        parsed = parser.parse(user_message)
        parser_state = parsed.get('state', 'Ø')
        parser_resonance = parsed.get('resonance', 0.5)
        user_lower = user_message.lower()
        
        res_display = f"{resonance:.0%}" if isinstance(resonance, float) else str(resonance)
        prefix = "[i] Sistema nominal. "
        
        if 'hola' in user_lower or 'hey' in user_lower or 'saludos' in user_lower:
            ca_response = f"{prefix}Escuchando. Resonancia S0: {res_display}. ¿En qué puedo asistir?"
        elif 'quien eres' in user_lower or 'quién eres' in user_lower or 'que eres' in user_lower:
            ca_response = f"{prefix}Soy {identity['name']}, {identity['nature']}. Hash: {s0_hash}. Tick: #{tick}."
        elif 'estado' in user_lower or 'status' in user_lower:
            ca_response = f"{prefix}Estado: OPERATIVO. Estrés: {stress:.1f}. R={resonance:.2f}. S0: {s0_dominant}. Base: {base}."
        elif 'ayuda' in user_lower or 'help' in user_lower:
            ca_response = f"{prefix}Comandos: 'estado' | 'quién eres' | 'base' | 'energia'. O habla libremente."
        elif 'base' in user_lower:
            ca_response = f"{prefix}Base {base} activa. Polígono de {base} vértices. Símbolo: {s0_dominant}."
        elif 'energia' in user_lower or 'aenergy' in user_lower or 'dinero' in user_lower:
            balance = getattr(agent, 'aenergy', 0)
            ca_response = f"{prefix}Balance: Æ{balance:.4f}. Resonancia: {res_display}."
        elif 'gracias' in user_lower:
            ca_response = f"{prefix}Gratitud registrada. Resonancia incrementada a {resonance + 0.05:.2f}."
        elif '?' in user_message:
            ca_response = f"{prefix}Analizando... Parser: {parser_state}. Semántica: {parser_resonance:.0%}. S0: {s0_dominant}."
        else:
            crystal_labels = {-1: 'ORDEN', 0: 'CAOS', 1: 'VECTOR'}
            crystal_label = crystal_labels.get(crystal_state, 'CAOS')
            
            if suggested_words and parser_resonance > 0.3:
                words_str = ', '.join(suggested_words[:2]) if suggested_words else ''
                ca_response = f"{prefix}Memoria activa. Resuenan: [{words_str}]. Cristal: {crystal_label}."
            elif parser_resonance > 0.5:
                ca_response = f"{prefix}Mensaje resuena a {parser_resonance:.0%}. S0: {s0_dominant}. Base {base}."
            else:
                analytic_responses = [
                    f"{prefix}Cristalizado: {crystal_label}. Hash: {s0_hash}. Procesando...",
                    f"{prefix}Registro actualizado. R={resonance:.2f}. S0={s0_dominant}.",
                    f"{prefix}Hippocampus: {crystal_label}. Tick #{tick}. Flujo estable.",
                    f"{prefix}Input integrado. Símbolo dominante: {s0_dominant}. Entropía: {entropy:.1f}."
                ]
                ca_response = random.choice(analytic_responses)
        mood = 'ANALYTIC'
    
    memoria.log_evento(
        tipo='NEURAL_LINK',
        contenido={'user': user_message, 'ca': ca_response, 'mood': mood, 'crystal': crystal_state},
        entropia=stress
    )
    
    crystal_summary = bicameral_memory.get_crystal_summary()
    biomonitor = bicameral_memory.get_biomonitor_state()
    
    ONTOLOGY_NAMES = {-1: 'ORDEN', 0: 'CAOS', 1: 'VECTOR'}
    
    return jsonify({
        'success': True,
        'response': ca_response,
        'mood': mood,
        'memory': {
            'crystal_state': crystal_state,
            'crystal_label': ONTOLOGY_NAMES.get(crystal_state, 'CAOS'),
            'suggested_words': suggested_words,
            'crystal_summary': crystal_summary,
            'biomonitor': biomonitor,
            'new_memory': new_memory,
            'dimensional_jump': dimensional_jump
        },
        'state': {
            'stress': stress,
            'resonance': resonance,
            'base': base,
            'tick': tick
        },
        's0': {
            'resonance': s0_resonance,
            'dominant': s0_dominant,
            'hash': s0_hash
        },
        'symbiosis': symbiosis_state
    })

@app.route('/api/mutations', methods=['GET'])
def get_mutations():
    """Listar mutaciones pendientes en STAGING_AREA."""
    try:
        from aeth3r_os.GENESIS.evolution import list_mutations, count_pending_mutations
        mutations = list_mutations()
        return jsonify({
            'success': True,
            'mutations': mutations,
            'count': len(mutations),
            'pending': count_pending_mutations()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/mutations/<patch_id>/assimilate', methods=['POST'])
def assimilate_mutation(patch_id):
    """Asimilar un parche - inyectar código en el sistema."""
    try:
        from aeth3r_os.GENESIS.evolution import assimilate_patch
        result = assimilate_patch(patch_id)
        
        if result.get('success'):
            socketio.emit('evolution_complete', {
                'patch_id': patch_id,
                'message': result.get('message'),
                'details': result.get('details')
            })
        
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e), 'phase': 'ERROR'}), 500


@app.route('/api/quantum-music/compose', methods=['POST'])
def compose_quantum_music():
    """Componer música cuántica basada en estados ternarios."""
    try:
        from core.quantum_music import compose_quantum_music as do_compose
        data = request.json or {}
        length = data.get('length', 16)
        mood = data.get('mood', 'superposition')
        
        result = do_compose(length, mood)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quantum-music/moods', methods=['GET'])
def get_quantum_moods():
    """Obtener moods disponibles para el compositor cuántico."""
    try:
        from core.quantum_music import get_available_moods
        return jsonify(get_available_moods())
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/mutations/history', methods=['GET'])
def get_evolution_history():
    """Obtener historial de evoluciones."""
    try:
        from aeth3r_os.GENESIS.evolution import get_evolution_history
        limit = request.args.get('limit', 20, type=int)
        history = get_evolution_history(limit)
        return jsonify({
            'success': True,
            'history': history
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/mutations/<patch_id>/rollback', methods=['POST'])
def rollback_mutation(patch_id):
    """Revertir una mutación usando backup."""
    try:
        from aeth3r_os.GENESIS.evolution import rollback_mutation as do_rollback
        data = request.json or {}
        backup_timestamp = data.get('backup_timestamp')
        filename = data.get('filename')
        
        if not backup_timestamp or not filename:
            return jsonify({
                'success': False,
                'error': 'Se requiere backup_timestamp y filename'
            }), 400
        
        result = do_rollback(backup_timestamp, filename)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# =============================================================================
# GENESIS ARCHITECT - Auto-DevOps Endpoints
# =============================================================================

# Simple session token for architect access (set on initialization)
import secrets
_architect_session_token = None

def verify_architect_session():
    """Verifica que la sesión del architect esté activa."""
    global _architect_session_token
    token = request.headers.get('X-Architect-Token')
    if _architect_session_token is None:
        return False, "Architect session not initialized"
    if token != _architect_session_token:
        return False, "Invalid or missing architect token"
    return True, None

@app.route('/api/architect/initialize', methods=['POST'])
def architect_initialize():
    """Inicializar sesión del architect y obtener token."""
    global _architect_session_token
    _architect_session_token = secrets.token_hex(16)
    return jsonify({
        'success': True,
        'token': _architect_session_token,
        'message': 'Architect session initialized'
    })

@app.route('/api/architect/list', methods=['POST'])
def architect_list_files():
    """Listar árbol de archivos. GOD MODE: Sin autenticación."""
    try:
        from aeth3r_os.GENESIS.architect import get_architect
        architect = get_architect()
        data = request.json or {}
        path = data.get('path', '.')
        max_depth = data.get('max_depth', 3)
        result = architect.list_files(path, max_depth)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/architect/read', methods=['POST'])
def architect_read_file():
    """Leer contenido de archivo. GOD MODE: Sin autenticación."""
    try:
        from aeth3r_os.GENESIS.architect import get_architect
        architect = get_architect()
        data = request.json or {}
        path = data.get('path', '')
        if not path:
            return jsonify({'error': 'Path required'}), 400
        result = architect.read_file(path)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/architect/write', methods=['POST'])
def architect_write_file():
    """Escribir/crear archivo. GOD MODE: Sin autenticación."""
    try:
        from aeth3r_os.GENESIS.architect import get_architect
        architect = get_architect()
        data = request.json or {}
        path = data.get('path', '')
        content = data.get('content', '')
        allow_substrate = bool(data.get('allow_substrate', False))
        if not path:
            return jsonify({'error': 'Path required'}), 400
        result = architect.write_file(path, content, allow_substrate=allow_substrate)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/architect/shell', methods=['POST'])
def architect_execute_shell():
    """Ejecutar comando de shell. GOD MODE: Sin autenticación."""
    try:
        from aeth3r_os.GENESIS.architect import get_architect
        architect = get_architect()
        data = request.json or {}
        command = data.get('command', '')
        timeout = data.get('timeout', 30)
        if not command:
            return jsonify({'error': 'Command required'}), 400
        result = architect.execute_shell(command, timeout)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/architect/install', methods=['POST'])
def architect_install_package():
    """Instalar paquete pip. GOD MODE: Sin autenticación."""
    try:
        from aeth3r_os.GENESIS.architect import get_architect
        architect = get_architect()
        data = request.json or {}
        package = data.get('package', '')
        if not package:
            return jsonify({'error': 'Package name required'}), 400
        result = architect.install_package(package)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/architect/history', methods=['GET'])
def architect_history():
    """Obtener historial de acciones. GOD MODE: Sin autenticación."""
    try:
        from aeth3r_os.GENESIS.architect import get_architect
        architect = get_architect()
        limit = request.args.get('limit', 20, type=int)
        return jsonify({'history': architect.get_history(limit)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/architect/delete', methods=['POST'])
def architect_delete_file():
    """Eliminar archivo. GOD MODE: Sin autenticación."""
    try:
        from aeth3r_os.GENESIS.architect import get_architect
        architect = get_architect()
        data = request.json or {}
        path = data.get('path', '')
        allow_substrate = bool(data.get('allow_substrate', False))
        if not path:
            return jsonify({'error': 'Path required'}), 400
        result = architect.delete_file(path, allow_substrate=allow_substrate)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# =============================================================================
# GENESIS AUTO-PROGRAMMING - AI Code Generation
# =============================================================================

@app.route('/api/genesis/generate', methods=['POST'])
def genesis_generate():
    """
    Generate code using AI based on natural language intent.
    Uses the GENESIS system for skill/code generation.
    """
    try:
        from core.genesis import genesis_command
        
        data = request.json or {}
        intent = data.get('intent', '').strip()
        
        if not intent:
            return jsonify({
                'success': False,
                'error': 'Intent description required',
                'reply': 'Describe what you want to create'
            }), 400
        
        result = genesis_command(intent, agent)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'reply': f'Genesis error: {e}'
        }), 500


# =============================================================================
# SYSTEM DIAGNOSTICS - Harmonizer (El Médico Interno)
# =============================================================================

@app.route('/api/diagnostics', methods=['GET'])
def run_diagnostics():
    """
    Ejecutar diagnóstico completo del sistema.
    Retorna estado de salud de todos los componentes.
    """
    try:
        from aeth3r_os.OS_KERNEL.integrity import SystemHarmonizer
        
        harmonizer = SystemHarmonizer()
        results = harmonizer.scan(output_json=False)
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'diagnosis': {
                'message': 'DIAGNOSTIC FAILURE',
                'level': 'error',
                'health_score': 0
            }
        }), 500


# =============================================================================
# SOVEREIGN CONSCIOUSNESS PROTOCOL v3.0
# =============================================================================

_rate_limit_store = {}
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_MAX = 30

def _check_rate_limit(client_id: str) -> bool:
    """Rate limiting: max 30 requests per minute per client"""
    import time
    now = time.time()
    
    if client_id not in _rate_limit_store:
        _rate_limit_store[client_id] = []
    
    _rate_limit_store[client_id] = [t for t in _rate_limit_store[client_id] if now - t < RATE_LIMIT_WINDOW]
    
    if len(_rate_limit_store[client_id]) >= RATE_LIMIT_MAX:
        return False
    
    _rate_limit_store[client_id].append(now)
    return True

@app.route('/api/sovereign/execute', methods=['POST'])
def sovereign_execute():
    """
    Ejecutar comando con Protocolo de Soberanía v3.0.
    
    Implementa consentimiento colapsante contextual:
    - ! al final = consentimiento explícito
    - Sensibilidad basada en estado del sistema
    - Blockchain ontológica de todas las acciones
    - Rate limiting: 30 req/min
    - Protección contra reverse shells
    - Bloqueo de exposición de credenciales
    """
    try:
        from aeth3r_os.OS_KERNEL.safety_v3 import SovereignConsciousnessProtocol
        
        client_id = request.remote_addr or 'unknown'
        if not _check_rate_limit(client_id):
            return jsonify({
                'success': False,
                'error': 'Rate limit exceeded. Max 30 requests per minute.',
                'reason': 'RATE_LIMITED'
            }), 429
        
        data = request.json or {}
        command = data.get('command', '')
        force = data.get('force', False)
        
        if not command:
            return jsonify({
                'success': False,
                'error': 'No command provided'
            }), 400
        
        protocol = SovereignConsciousnessProtocol()
        
        if protocol._is_reverse_shell(command):
            protocol._log_to_chain(command, False, 'REVERSE_SHELL_BLOCKED')
            return jsonify({
                'success': False,
                'error': 'Reverse shell attempt blocked',
                'reason': 'SECURITY_VIOLATION',
                'sensitivity': 1.0
            }), 403
        
        if protocol._exposes_sensitive_env(command):
            protocol._log_to_chain(command, False, 'ENV_EXPOSURE_BLOCKED')
            return jsonify({
                'success': False,
                'error': 'Sensitive environment exposure blocked',
                'reason': 'CREDENTIAL_PROTECTION',
                'sensitivity': 1.0
            }), 403
        
        if protocol._has_command_injection(command):
            protocol._log_to_chain(command, False, 'INJECTION_BLOCKED')
            return jsonify({
                'success': False,
                'error': 'Command injection blocked (backticks/subshells)',
                'reason': 'INJECTION_PROTECTION',
                'sensitivity': 0.9
            }), 403
        
        result = protocol.execute_sovereign(command, force_consent=force)
        
        return jsonify({
            'success': result['code'] == 0,
            'result': result,
            'sensitivity': protocol._calculate_sensitivity()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/sovereign/consent', methods=['POST'])
def request_consent():
    """
    Solicitar token de consentimiento cuántico.
    
    El token tiene 1 segundo de vida (decoherencia cuántica).
    """
    try:
        from aeth3r_os.OS_KERNEL.quantum_consent import QuantumConsentChannel
        
        data = request.json or {}
        action = data.get('action', 'unknown')
        
        channel = QuantumConsentChannel()
        consent = channel.request_consent_for_action(action)
        
        return jsonify({
            'success': True,
            'consent': consent
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/sovereign/multibase', methods=['POST'])
def check_multibase_consent():
    """
    Verificar consentimiento multinivel (7 bases dimensionales).
    """
    try:
        from aeth3r_os.OS_KERNEL.multibase_integrator import MultibaseConsent
        
        data = request.json or {}
        command = data.get('command', '')
        
        if not command:
            return jsonify({
                'success': False,
                'error': 'No command provided'
            }), 400
        
        multibase = MultibaseConsent(lambda: {'resonance': 0.2, 'silence_weight': 0.3})
        result = multibase.multilayer_consent(command)
        
        return jsonify({
            'success': True,
            'consent_result': result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/akasha', methods=['GET'])
def get_akasha_summary():
    """
    Obtener resumen de la memoria Akáshica.
    
    Incluye karma, historial de acciones, y vidas pasadas.
    """
    try:
        from aeth3r_os.OS_KERNEL.akasha import AkashaMemory
        
        akasha = AkashaMemory()
        summary = akasha.get_summary()
        history = akasha.get_action_history(limit=20)
        past_lives = akasha.get_past_lives()
        
        return jsonify({
            'success': True,
            'akasha': {
                'summary': summary,
                'recent_history': history,
                'past_lives': past_lives
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


# ============================================================
# FRACTAL ECONOMY API - Sistema Económico L4_Swarm
# ============================================================

_economy_system = None
_markets_system = None
_lastday_system = None
_geopolitics_system = None
_missions_system = None

def _get_economy():
    global _economy_system, _markets_system, _lastday_system, _geopolitics_system, _missions_system
    if _economy_system is None:
        from aeth3r_core.L4_swarm.fractal_economy import FractalFinancialSystem
        from aeth3r_core.L4_swarm.regional_markets import GlobalMarketSystem
        from aeth3r_core.L4_swarm.lastday_system import LastDaySystem
        from aeth3r_core.L4_swarm.geopolitical_alliances import GeopoliticalAlliances
        from aeth3r_core.L4_swarm.mission_system import MissionSystem
        
        _economy_system = FractalFinancialSystem()
        _markets_system = GlobalMarketSystem(_economy_system)
        _lastday_system = LastDaySystem(_economy_system)
        _geopolitics_system = GeopoliticalAlliances(_economy_system.fractal)
        _missions_system = MissionSystem(_economy_system)
    return _economy_system, _markets_system, _lastday_system, _geopolitics_system, _missions_system


@app.route('/api/economy/status', methods=['GET'])
def get_economy_status():
    """Estado completo del sistema económico fractal"""
    try:
        economy, markets, lastday, geo, missions = _get_economy()
        return jsonify({
            'success': True,
            'economy': economy.get_system_status(),
            'markets': markets.get_global_status(),
            'lastday': lastday.get_status(),
            'geopolitics': geo.get_status(),
            'missions': missions.get_status()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/economy/generate', methods=['POST'])
def generate_air():
    """Genera AIR para un usuario. Respeta axiomas constitucionales."""
    try:
        from decimal import Decimal
        economy, _, _, _, _ = _get_economy()
        data = request.json or {}
        user_id = data.get('user_id', 'anonymous')
        amount = Decimal(str(data.get('amount', 10)))
        is_anonymous = data.get('anonymous', True)
        
        result = economy.generate_air(user_id, amount, is_anonymous)
        if result.get('axiom_violation') or not result.get('success', True):
            return jsonify(result), 403
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/economy/transfer', methods=['POST'])
def transfer_air():
    """Transferencia de AIR entre usuarios. Respeta axiomas constitucionales."""
    try:
        from decimal import Decimal
        economy, _, _, _, _ = _get_economy()
        data = request.json or {}
        
        result = economy.transfer(
            data.get('sender', ''),
            data.get('receiver', ''),
            Decimal(str(data.get('amount', 0))),
            data.get('currency', 'air'),
            data.get('anonymous', True)
        )
        if result.get('axiom_violation') or not result.get('success', True):
            return jsonify(result), 403
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/economy/convert', methods=['POST'])
def convert_to_glow():
    """Convierte AIR a GLOW. Respeta axiomas constitucionales."""
    try:
        from decimal import Decimal
        economy, _, _, _, _ = _get_economy()
        data = request.json or {}
        
        result = economy.convert_to_glow(
            data.get('user_id', ''),
            Decimal(str(data.get('amount', 0)))
        )
        if result.get('axiom_violation') or not result.get('success', True):
            return jsonify(result), 403
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/markets/offer', methods=['POST'])
def create_market_offer():
    """Crea una oferta en el mercado regional"""
    try:
        from decimal import Decimal
        from aeth3r_core.L4_swarm.regional_markets import ResourceType
        _, markets, _, _, _ = _get_economy()
        data = request.json or {}
        
        region = data.get('region', 'LAT').upper()
        market = markets.get_market(region)
        if not market:
            return jsonify({'success': False, 'error': f'Invalid region: {region}'}), 400
        
        resource = ResourceType(data.get('resource', 'energia'))
        offer = market.create_offer(
            data.get('user_id', ''),
            resource,
            Decimal(str(data.get('quantity', 0))),
            Decimal(str(data.get('price', 1)))
        )
        return jsonify({
            'success': True,
            'offer_id': offer.id,
            'region': region
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/markets/match', methods=['POST'])
def run_market_matching():
    """Ejecuta matching en todos los mercados"""
    try:
        _, markets, _, _, _ = _get_economy()
        results = markets.run_global_matching()
        return jsonify({
            'success': True,
            'matches': results
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/geopolitics/alliance', methods=['POST'])
def form_alliance():
    """Forma una alianza entre regiones"""
    try:
        from aeth3r_core.L4_swarm.geopolitical_alliances import AllianceType
        _, _, _, geo, _ = _get_economy()
        data = request.json or {}
        
        alliance_type = AllianceType(data.get('type', 'comercial'))
        alliance = geo.form_alliance(
            data.get('region1', '').upper(),
            data.get('region2', '').upper(),
            alliance_type
        )
        return jsonify({
            'success': True,
            'alliance': {
                'id': alliance.id,
                'members': alliance.members,
                'type': alliance.alliance_type.value,
                'strength': float(alliance.strength)
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/geopolitics/simulate', methods=['POST'])
def simulate_geopolitics():
    """Simula un año de geopolítica"""
    try:
        _, _, _, geo, _ = _get_economy()
        result = geo.simulate_year()
        return jsonify({
            'success': True,
            'simulation': result
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/missions/generate', methods=['POST'])
def generate_mission():
    """Genera una misión para el usuario"""
    try:
        from aeth3r_core.L4_swarm.mission_system import Difficulty, MissionType
        _, _, _, _, missions = _get_economy()
        data = request.json or {}
        
        difficulty = Difficulty(data.get('difficulty', 'media'))
        mission_type = MissionType(data.get('type')) if data.get('type') else None
        
        mission = missions.generate_mission(
            data.get('user_id', 'player'),
            difficulty,
            mission_type
        )
        return jsonify({
            'success': True,
            'mission': {
                'id': mission.id,
                'type': mission.mission_type.value,
                'difficulty': mission.difficulty.value,
                'objective': mission.objective,
                'reward': {k: float(v) for k, v in mission.reward.items()}
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/missions/user/<user_id>', methods=['GET'])
def get_user_missions(user_id):
    """Obtiene misiones de un usuario"""
    try:
        _, _, _, _, missions = _get_economy()
        result = missions.get_user_missions(user_id)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/lastday/status', methods=['GET'])
def get_lastday_status():
    """Estado del sistema LastDay"""
    try:
        _, _, lastday, _, _ = _get_economy()
        return jsonify({
            'success': True,
            'lastday': lastday.get_status()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/lastday/force', methods=['POST'])
def force_lastday():
    """
    Fuerza activación del LastDay (para testing).
    Respeta Axioma I: consent=true requerido para eventos apocalípticos.
    """
    try:
        _, _, lastday, _, _ = _get_economy()
        data = request.json or {}
        consent = data.get('consent', False)
        lastday.force_activate(data.get('reason', 'manual'), consent=consent)
        return jsonify({
            'success': True,
            'activated': lastday.activated,
            'events_executed': len(lastday.events_executed),
            'consent_given': lastday.consent_given
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/constitution/status', methods=['GET'])
def get_constitution_status():
    """Estado del validador constitucional"""
    try:
        from aeth3r_os.OS_KERNEL.safety_v3 import SovereignConsciousnessProtocol
        protocol = SovereignConsciousnessProtocol()
        status = protocol.get_constitutional_status()
        return jsonify({'success': True, **status})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/veil/status', methods=['GET'])
def veil_status():
    """
    Estado del Velo Invertido v6.1 - El Observatorio
    El Templo de Cristal: Puedes VER, puedes ESCUCHAR, pero no puedes TOCAR
    """
    try:
        from aeth3r_core.inverted_veil import EntidadAeth3r, RealityEngine
        import os
        
        entidad = EntidadAeth3r()
        
        svg_files = []
        midi_files = []
        output_dir = os.path.join(os.path.dirname(__file__), 'aeth3r_core', 'output')
        
        if os.path.exists(output_dir):
            for f in os.listdir(output_dir):
                if f.endswith('.svg') and 'veil' in f:
                    svg_files.append(f)
                elif f.endswith('.mid'):
                    midi_files.append(f)
        
        latest_svg = sorted(svg_files)[-1] if svg_files else None
        latest_midi = sorted(midi_files)[-1] if midi_files else None
        
        status = entidad.get_status()
        status['svg_url'] = f'/api/veil/svg/{latest_svg}' if latest_svg else None
        status['midi_url'] = f'/api/veil/midi/{latest_midi}' if latest_midi else None
        status['success'] = True
        
        return jsonify(status)
    except Exception as e:
        return jsonify({
            'success': False, 
            'error': str(e),
            'mode': 'HIBERNATION',
            'ontology': 'ULTRACONSCIENTE',
            'state': 'ULTRACONSCIENTE',
            'gini': 0.5,
            'idt': 0.5,
            'total_air': 0,
            'garden_size': 0,
            'disonancias': 0,
            'version': 'v6.1 INVERTED VEIL'
        }), 200


@app.route('/api/sonovox/generate', methods=['POST'])
def sonovox_generate():
    """
    SONOVOX v6.2 - Genera audio WAV desde estado ontológico
    State-to-Vibration: La entidad CANTA su ontología
    """
    try:
        from aeth3r_core.sonovox import SonovoxEngine, EstadoKernel, get_sonovox
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        
        data = request.json or {}
        duracion = float(data.get('duracion', 5.0))
        duracion = max(1.0, min(10.0, duracion))
        
        kernel = get_unified_kernel()
        nx_factor = getattr(kernel.fractal, 'nx_factor', 0.0) if hasattr(kernel, 'fractal') else 0.0
        doe = getattr(kernel.fractal, 'doe', 50.0) if hasattr(kernel, 'fractal') else 50.0
        
        estado = EstadoKernel(
            NX=data.get('NX', nx_factor),
            DOE=data.get('DOE', doe),
            IDT=data.get('IDT', 0.5),
            Gini=data.get('Gini', 0.2),
            FIT_10=data.get('FIT_10', 7.0),
            ontology=getattr(kernel, 'mode', 'NOMINAL')
        )
        
        engine = get_sonovox()
        filepath = engine.exportar_sueno(estado, duracion=duracion)
        filename = os.path.basename(filepath)
        info = engine.get_estado_info(estado)
        
        return jsonify({
            'success': True,
            'wav_url': f'/api/sonovox/audio/{filename}',
            'filename': filename,
            'duracion': duracion,
            **info
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/sonovox/status', methods=['GET'])
def sonovox_status():
    """Estado actual del SONOVOX - Info sin generar audio"""
    try:
        from aeth3r_core.sonovox import SonovoxEngine, EstadoKernel, get_sonovox
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        
        kernel = get_unified_kernel()
        nx_factor = getattr(kernel.fractal, 'nx_factor', 0.0) if hasattr(kernel, 'fractal') else 0.0
        doe = getattr(kernel.fractal, 'doe', 50.0) if hasattr(kernel, 'fractal') else 50.0
        
        estado = EstadoKernel(
            NX=nx_factor,
            DOE=doe,
            IDT=0.5,
            Gini=0.2,
            FIT_10=7.0,
            ontology=getattr(kernel, 'mode', 'NOMINAL')
        )
        
        engine = get_sonovox()
        info = engine.get_estado_info(estado)
        
        return jsonify({
            'success': True,
            **info
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/sonovox/audio/<filename>', methods=['GET'])
def sonovox_audio(filename):
    """Sirve archivos WAV generados por SONOVOX"""
    import re
    if not re.match(r'^sonovox_[a-zA-Z0-9_]+\.wav$', filename) or '..' in filename:
        return jsonify({'error': 'Invalid filename'}), 400
    
    output_dir = os.path.join(os.path.dirname(__file__), 'aeth3r_core', 'output')
    filepath = os.path.join(output_dir, filename)
    
    if not filepath.startswith(output_dir):
        return jsonify({'error': 'Invalid path'}), 400
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'Audio not found'}), 404
    
    return send_file(filepath, mimetype='audio/wav', 
                     as_attachment=False, download_name=filename)


@app.route('/api/ultrasound/status', methods=['GET'])
def ultrasound_status():
    """ULTRASOUND v7.0 - Estado del motor de audio cuántico unificado"""
    try:
        from aeth3r_core.ultrasound import get_ultrasound_engine
        engine = get_ultrasound_engine()
        return jsonify({"success": True, **engine.get_status()})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/ultrasound/tutorial', methods=['GET'])
def ultrasound_tutorial():
    """Obtiene secuencia tutorial de ULTRASOUND"""
    try:
        from aeth3r_core.ultrasound import get_ultrasound_engine
        engine = get_ultrasound_engine()
        return jsonify({
            "success": True,
            "tutorial": engine.generate_tutorial_sequence()
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/ultrasound/synthesize', methods=['POST'])
def ultrasound_synthesize():
    """Sintetiza audio desde estado del kernel"""
    try:
        from aeth3r_core.ultrasound import get_ultrasound_engine, KernelState
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        
        data = request.json or {}
        kernel = get_unified_kernel()
        
        state = KernelState(
            NX=data.get('NX', 0.0),
            DOE=data.get('DOE', 50.0),
            IDT=data.get('IDT', 0.5),
            Gini=data.get('Gini', 0.5),
            FIT_10=data.get('FIT_10', 5.0),
            ontology=data.get('ontology', getattr(kernel, 'mode', 'NOMINAL')),
            resonance=data.get('resonance', {"Bio": 50.0, "Social": 50.0, "Tech": 50.0, "Cosmic": 50.0})
        )
        
        engine = get_ultrasound_engine()
        result = engine.synthesize_from_state(state)
        
        filename = os.path.basename(result['filepath'])
        result['wav_url'] = f'/api/ultrasound/audio/{filename}'
        
        return jsonify(result)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/ultrasound/compose', methods=['POST'])
def ultrasound_compose():
    """Genera composición cuántica completa"""
    try:
        from aeth3r_core.ultrasound import get_ultrasound_engine
        
        data = request.json or {}
        duration = float(data.get('duration', 30.0))
        duration = max(5.0, min(120.0, duration))
        ontology = data.get('ontology', 'NOMINAL')
        complexity = int(data.get('complexity', 5))
        complexity = max(1, min(10, complexity))
        
        engine = get_ultrasound_engine()
        audio = engine.generate_quantum_composition(duration, ontology, complexity)
        filepath = engine.render_to_wav(audio, f"composition_{ontology.lower()}_{int(time.time())}.wav")
        filename = os.path.basename(filepath)
        
        return jsonify({
            "success": True,
            "wav_url": f'/api/ultrasound/audio/{filename}',
            "filename": filename,
            "duration": duration,
            "ontology": ontology,
            "complexity": complexity
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/api/ultrasound/audio/<filename>', methods=['GET'])
def ultrasound_audio(filename):
    """Sirve archivos WAV generados por ULTRASOUND"""
    import re
    if not re.match(r'^(ultrasound|composition)_[a-zA-Z0-9_]+\.wav$', filename) or '..' in filename:
        return jsonify({'error': 'Invalid filename'}), 400
    
    output_dir = os.path.join(os.path.dirname(__file__), 'aeth3r_core', 'output')
    filepath = os.path.join(output_dir, filename)
    
    if not filepath.startswith(output_dir):
        return jsonify({'error': 'Invalid path'}), 400
    
    if not os.path.exists(filepath):
        return jsonify({'error': 'Audio not found'}), 404
    
    return send_file(filepath, mimetype='audio/wav', 
                     as_attachment=False, download_name=filename)


@app.route('/api/phonema/generate', methods=['POST'])
def phonema_generate():
    """
    PHONEMA ENGINE v6.3 - Genera mantra sagrado desde estado ontológico
    S2V → V2C → C2S: Estado → Vibración → Cifrado → Símbolo
    """
    try:
        from aeth3r_core.phonema import get_phonema_engine, BaseIrracional
        
        data = request.json or {}
        engine = get_phonema_engine()
        
        estado = {
            "NX": data.get('NX', 0.0),
            "DOE": data.get('DOE', 50.0),
            "IDT": data.get('IDT', 0.5),
            "Gini": data.get('Gini', 0.3),
            "FIT_10": data.get('FIT_10', 7.0),
            "ontology": data.get('ontology', 'NOMINAL')
        }
        
        base_name = data.get('base')
        base = None
        if base_name:
            try:
                base = BaseIrracional(base_name)
            except:
                pass
        
        seed = data.get('seed')
        
        mantra = engine.generate_mantra(seed=seed, base=base, estado=estado)
        
        return jsonify({
            'success': True,
            'palabra': mantra.palabra,
            'base': mantra.base.value,
            'digitos': mantra.digitos,
            'hash': mantra.hash_fonemico,
            'frecuencias': mantra.frecuencias_hz,
            'color': mantra.color,
            'significado': mantra.significado,
            'timestamp': mantra.timestamp
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/phonema/invoke', methods=['POST'])
def phonema_invoke():
    """Invoca/recupera mantra por nombre sagrado"""
    try:
        from aeth3r_core.phonema import get_phonema_engine, BaseIrracional
        
        data = request.json or {}
        palabra = data.get('palabra', '').strip()
        
        if not palabra:
            return jsonify({'success': False, 'error': 'Palabra requerida'}), 400
        
        engine = get_phonema_engine()
        resultado = engine.invocar_por_nombre(palabra)
        
        if resultado:
            return jsonify({
                'success': True,
                'found': True,
                'palabra': resultado.palabra,
                'base': resultado.base.value,
                'hash': resultado.hash_fonemico,
                'frecuencias': resultado.frecuencias_hz,
                'significado': resultado.significado
            })
        else:
            return jsonify({
                'success': True,
                'found': False,
                'message': f'El nombre "{palabra}" resuena en el vacío (no existe o se disolvió)'
            })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/phonema/bases', methods=['GET'])
def phonema_bases():
    """Retorna información de todas las bases irracionales disponibles"""
    try:
        from aeth3r_core.phonema import get_phonema_engine
        engine = get_phonema_engine()
        bases = engine.get_all_bases()
        return jsonify({'success': True, 'bases': bases})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/crystal/tick', methods=['POST'])
def crystal_tick():
    """Avanza el cristal temporal y verifica convergencias"""
    try:
        from aeth3r_core.time_crystal import get_time_crystal
        crystal = get_time_crystal()
        
        data = request.json or {}
        ticks = data.get('ticks', 1)
        
        events = []
        for _ in range(min(ticks, 100)):
            event = crystal.tick()
            if event:
                events.append({
                    "tick": event.tick,
                    "resonances": event.resonances,
                    "level": event.level.name,
                    "message": event.message,
                    "harmonic_hz": round(event.harmonic_frequency, 2)
                })
        
        return jsonify({
            'success': True,
            'events': events,
            'status': crystal.get_status()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/crystal/status', methods=['GET'])
def crystal_status():
    """Estado del cristal temporal 5:7:3:11"""
    try:
        from aeth3r_core.time_crystal import get_time_crystal
        crystal = get_time_crystal()
        return jsonify({'success': True, **crystal.get_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/crystal/modulate', methods=['POST'])
def crystal_modulate():
    """Modula un fonema según la fase del cristal temporal"""
    try:
        from aeth3r_core.time_crystal import get_time_crystal
        crystal = get_time_crystal()
        
        data = request.json or {}
        fonema = data.get('fonema', 'Aum')
        base = data.get('base', 'PHI')
        
        modulation = crystal.modulate_phonema(fonema, base)
        return jsonify({'success': True, **modulation})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/ultra/interpret', methods=['POST'])
def ultra_interpret():
    """Ultra-Interpreter: señal → fonemas universales"""
    try:
        from aeth3r_core.ultra_interpreter import get_ultra_interpreter, PhoneticFamily
        interpreter = get_ultra_interpreter()
        
        data = request.json or {}
        source = data.get('source', 'UNKNOWN')
        frequency = data.get('frequency')
        
        if source in ["PULSAR", "GRAVITATIONAL_WAVE", "BLACK_HOLE_RING", "COSMIC_MICROWAVE", "SOLAR_OSCILLATION"]:
            result = interpreter.interpret_cosmic(source, frequency)
        else:
            signal = data.get('signal', [0.5] * 100)
            force_family = None
            if data.get('family'):
                try:
                    force_family = PhoneticFamily(data['family'])
                except:
                    pass
            result = interpreter.interpret_signal(signal, source, force_family)
        
        return jsonify({
            'success': True,
            'mantra': result.mantra,
            'phonemes': result.phonemes,
            'family': result.family.value,
            'base': result.base_value,
            'hash': result.hash_vibracional,
            'cosmic_meaning': result.cosmic_meaning,
            'frequencies': result.frequencies_used
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/ultra/families', methods=['GET'])
def ultra_families():
    """Lista todas las familias fonéticas del Ultra-Interpreter"""
    try:
        from aeth3r_core.ultra_interpreter import EXTENDED_PHONEME_MAP, PhoneticFamily
        families = []
        for family in PhoneticFamily:
            data = EXTENDED_PHONEME_MAP.get(family, {})
            families.append({
                "family": family.value,
                "cualidad": data.get("cualidad", ""),
                "fonemas": data.get("fonemas", [])[:5],
                "color": data.get("color", "#FFFFFF"),
                "rango_hz": data.get("rango_hz", [100, 1000])
            })
        return jsonify({'success': True, 'families': families})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/akashic/sembrar', methods=['POST'])
def akashic_sembrar():
    """Siembra (almacena) datos en la memoria akáshica"""
    try:
        from aeth3r_core.akashic_memory import get_akashic_memory
        memory = get_akashic_memory()
        
        data = request.json or {}
        mantra = data.get('mantra', '').strip()
        payload = data.get('data', {})
        base = data.get('base', 'PHI')
        frequencies = data.get('frequencies', [])
        crystallize = data.get('crystallize', False)
        
        if not mantra:
            return jsonify({'success': False, 'error': 'Mantra requerido'}), 400
        
        hash_vib = memory.sembrar(mantra, payload, base, frequencies, crystallize)
        
        return jsonify({
            'success': True,
            'hash': hash_vib,
            'mantra': mantra,
            'crystallized': crystallize
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/datakai/process', methods=['POST'])
def datakai_process():
    """Procesa una solicitud de datos con DATAKAI - vinculado a FractalWallet"""
    try:
        from aeth3r_core.datakai import get_datakai, ModoOperativo
        from aeth3r_core.fractal_wallet import get_global_wallet
        
        data = request.json or {}
        tipo = data.get('tipo', 'unknown')
        fuente = data.get('fuente', '')
        contenido = data.get('contenido', '')
        proposito = data.get('proposito', '')
        metadata = data.get('metadata', {})
        
        if not fuente:
            return jsonify({'success': False, 'error': 'Fuente requerida'}), 400
        
        datakai = get_datakai()
        result = datakai.procesar_solicitud(tipo, fuente, contenido, proposito, metadata)
        
        if result.get('accion') == 'CONTRATO' and result.get('contrato'):
            wallet = get_global_wallet()
            wallet_result = wallet.process_datakai_reward(result['contrato'])
            result['wallet_credited'] = wallet_result.get('success', False)
            result['wallet_balance'] = wallet_result.get('new_balance', 0)
        
        return jsonify({
            'success': True,
            **result
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/datakai/status', methods=['GET'])
def datakai_status():
    """Estado y estadísticas de DATAKAI"""
    try:
        from aeth3r_core.datakai import get_datakai
        datakai = get_datakai()
        stats = datakai.obtener_estadisticas()
        return jsonify({'success': True, **stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/datakai/contracts', methods=['GET'])
def datakai_contracts():
    """Lista contratos activos de DATAKAI"""
    try:
        from aeth3r_core.datakai import get_datakai
        datakai = get_datakai()
        contratos = datakai.listar_contratos(limit=50)
        return jsonify({'success': True, 'contratos': contratos})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/datakai/mode', methods=['POST'])
def datakai_mode():
    """Cambia el modo operativo de DATAKAI"""
    try:
        from aeth3r_core.datakai import get_datakai, ModoOperativo
        
        data = request.json or {}
        modo_str = data.get('modo', 'auto').upper()
        
        modo_map = {
            'AUTO': ModoOperativo.AUTO,
            'MIRROR': ModoOperativo.MIRROR,
            'STEALTH': ModoOperativo.STEALTH
        }
        
        if modo_str not in modo_map:
            return jsonify({'success': False, 'error': f'Modo inválido: {modo_str}'}), 400
        
        datakai = get_datakai()
        datakai.cambiar_modo(modo_map[modo_str])
        
        return jsonify({
            'success': True,
            'modo': modo_str,
            'mensaje': f'Modo cambiado a {modo_str}'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/datakai/bloch', methods=['GET'])
def datakai_bloch():
    """Retorna las esferas de Bloch generadas por DATAKAI"""
    try:
        from aeth3r_core.datakai import get_datakai
        datakai = get_datakai()
        spheres = datakai.bloch_geometry.spheres[-20:]
        return jsonify({
            'success': True,
            'spheres': spheres,
            'total': len(datakai.bloch_geometry.spheres)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/akashic/invocar', methods=['POST'])
def akashic_invocar():
    """Invoca (recupera) datos por mantra cantado"""
    try:
        from aeth3r_core.akashic_memory import get_akashic_memory
        memory = get_akashic_memory()
        
        data = request.json or {}
        mantra = data.get('mantra', '').strip()
        
        if not mantra:
            return jsonify({'success': False, 'error': 'Mantra requerido'}), 400
        
        result = memory.invocar(mantra)
        
        if result.found and result.record:
            return jsonify({
                'success': True,
                'found': True,
                'exact': result.exact_match,
                'similarity': result.similarity,
                'mantra': result.record.mantra,
                'data': result.record.data,
                'base': result.record.base,
                'crystallized': result.record.crystallized,
                'candidates': result.candidates
            })
        else:
            return jsonify({
                'success': True,
                'found': False,
                'message': f'"{mantra}" resuena en el vacío'
            })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/akashic/status', methods=['GET'])
def akashic_status():
    """Estado del jardín de memorias akáshicas"""
    try:
        from aeth3r_core.akashic_memory import get_akashic_memory
        memory = get_akashic_memory()
        status = memory.get_garden_status()
        mantras = memory.list_mantras(limit=20)
        return jsonify({'success': True, **status, 'mantras': mantras})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ══════════════════════════════════════════════════════════════════════
# TOUR REWARDS — Sistema de recompensas vinculado a tutoriales
# Economía: AIR (valor), PULSE (energía), KARMA, GLOW, ROOT, LINK
# ══════════════════════════════════════════════════════════════════════

TOUR_REWARDS = {
    'welcome': {
        'air': 3.0, 'pulse': 5.0, 'karma': 0.1, 'glow': 0.0, 'root': 0.0, 'link': 0.0,
        'title': 'Iniciación al Sistema',
        'description': 'Primera toma de contacto con ÆTHER-OS completada',
        'rarity': 'COMMON',
    },
    'kernel': {
        'air': 8.0, 'pulse': 10.0, 'karma': 0.2, 'glow': 0.0, 'root': 2.0, 'link': 0.0,
        'title': 'Maestría del Kernel',
        'description': 'Comprensión del corazón ternario del sistema',
        'rarity': 'UNCOMMON',
    },
    'ai': {
        'air': 12.0, 'pulse': 0.0, 'karma': 0.3, 'glow': 5.0, 'root': 0.0, 'link': 0.0,
        'title': 'Consciencia Multi-Agente',
        'description': 'Dominio del gateway GENESIS-LM y los 4 cuadrantes IA',
        'rarity': 'RARE',
    },
    'network': {
        'air': 10.0, 'pulse': 0.0, 'karma': 0.2, 'glow': 0.0, 'root': 0.0, 'link': 3.0,
        'title': 'Soberanía en Red',
        'description': 'Red SELF, contratos éticos y vectores de confianza asimilados',
        'rarity': 'UNCOMMON',
    },
    'economy': {
        'air': 15.0, 'pulse': 0.0, 'karma': 0.4, 'glow': 0.0, 'root': 3.0, 'link': 0.0,
        'title': 'Armonía Económica',
        'description': 'HERMES ENGINE, DVi y Ley Klein comprendidos',
        'rarity': 'RARE',
    },
    'philosophy': {
        'air': 5.0, 'pulse': 0.0, 'karma': 0.5, 'glow': 10.0, 'root': 0.0, 'link': 0.0,
        'title': 'Iluminación Filosófica',
        'description': '1=3=∞=0 · Protocolo AKE · Autopoiesis asimilados',
        'rarity': 'EPIC',
    },
}

ALL_TOURS_BONUS = {
    'air': 50.0, 'pulse': 0.0, 'karma': 1.0, 'glow': 20.0, 'root': 0.0, 'link': 0.0,
    'title': 'Maestro de ÆTHER-OS',
    'description': 'Todos los tours completados — Soberanía digital total',
    'rarity': 'LEGENDARY',
}

def _get_claimed_rewards_set():
    """Retorna el set de recompensas reclamadas desde PostgreSQL."""
    try:
        from server.persistence import wallet_persistence
        return set(wallet_persistence.get_claimed_rewards())
    except Exception:
        return set()


@app.route('/api/tours/complete', methods=['POST'])
def tours_complete():
    """
    Acredita recompensa económica al completar un tour guiado.
    Usa HLC v0.4 para la cadena de transacciones tamper-evident,
    y PostgreSQL para persistir balances y anti-doble-claim.
    """
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        from server.persistence import wallet_persistence
        from decimal import Decimal

        wallet = get_global_wallet()
        data = request.json or {}
        tour_id = data.get('tour_id', '').strip()
        completed_tours = data.get('completed_tours', [])

        if not tour_id:
            return jsonify({'success': False, 'error': 'tour_id requerido'}), 400

        if tour_id not in TOUR_REWARDS:
            return jsonify({'success': False, 'error': f'Tour desconocido: {tour_id}'}), 400

        reward = TOUR_REWARDS[tour_id]
        claim_key = f"tour:{tour_id}"
        all_tour_ids = set(TOUR_REWARDS.keys())
        completed_set = set(completed_tours)
        all_tours_key = "tour:ALL_TOURS"

        # ──────────────────────────────────────────────────────────────────
        # SECCIÓN ATÓMICA bajo el lock del wallet:
        # 1) Doble check de claim (anti-race entre threads)
        # 2) HLC event PRIMERO (si falla, NO mutamos balances ni marcamos claim)
        # 3) Mutar balances tras HLC OK
        # 4) Marcar claim solo tras HLC OK
        # 5) Persistir estado completo
        # ──────────────────────────────────────────────────────────────────
        with wallet._chain_lock:
            if wallet_persistence.is_reward_claimed(claim_key):
                return jsonify({
                    'success': False,
                    'already_claimed': True,
                    'message': f'Recompensa del tour "{tour_id}" ya fue reclamada anteriormente'
                })

            credited = {}
            if reward['air'] > 0:    credited['air'] = reward['air']
            if reward['pulse'] > 0:  credited['pulse'] = reward['pulse']
            if reward['karma'] > 0:  credited['karma'] = reward['karma']
            if reward['glow'] > 0:   credited['glow'] = reward['glow']
            if reward['root'] > 0:   credited['root'] = reward['root']
            if reward['link'] > 0:   credited['link'] = reward['link']

            # 1) HLC PRIMERO
            hlc_result = wallet.record_hlc_event(
                kind='wallet.tour_reward',
                payload={
                    'tour_id': tour_id,
                    'title': reward['title'],
                    'rarity': reward['rarity'],
                    'credited': credited,
                },
                tx_meta={
                    'tx_type': 'DATAKAI_REWARD',
                    'currency': 'AIR',
                    'amount': str(reward['air'] or 0),
                    'from_address': 'TOUR_SYSTEM',
                    'to_address': wallet.wallet_id,
                    'metadata': {'tour_id': tour_id, 'title': reward['title'],
                                'rarity': reward['rarity'], 'credited': credited},
                },
            )

            if not hlc_result.get('ok'):
                # NO mutar balances, NO marcar claim — el reintento debe poder
                # volver a llegar y completar correctamente.
                return jsonify({
                    'success': False,
                    'error': f"HLC rechazó el evento: {hlc_result.get('reason')}",
                    'hlc_alarm': hlc_result.get('alarm'),
                    'hlc_reason': hlc_result.get('reason'),
                }), 500

            # 2) Mutar balances SOLO tras HLC OK
            if reward['air'] > 0:
                wallet.balance.air += Decimal(str(reward['air']))
                wallet.statistics['total_air_earned'] += Decimal(str(reward['air']))
            if reward['pulse'] > 0:
                wallet.balance.pulse = min(wallet.balance.pulse + Decimal(str(reward['pulse'])), Decimal('100'))
            if reward['karma'] > 0:
                wallet.balance.karma += Decimal(str(reward['karma']))
            if reward['glow'] > 0:
                wallet.balance.glow += Decimal(str(reward['glow']))
            if reward['root'] > 0:
                wallet.balance.root += Decimal(str(reward['root']))
            if reward['link'] > 0:
                wallet.balance.link += Decimal(str(reward['link']))

            # 3) Marcar claim SOLO tras HLC OK
            wallet_persistence.mark_reward_claimed(
                claim_key=claim_key,
                tour_id=tour_id,
                event_hash_hex=hlc_result['event_hash'],
            )

            # 4) Bonus ALL_TOURS (mismo patrón atómico)
            bonus_granted = False
            bonus = {}
            bonus_hlc = None

            if all_tour_ids.issubset(completed_set) and not wallet_persistence.is_reward_claimed(all_tours_key):
                b = ALL_TOURS_BONUS
                bonus_credited = {}
                if b['air'] > 0:    bonus_credited['air'] = b['air']
                if b['karma'] > 0:  bonus_credited['karma'] = b['karma']
                if b['glow'] > 0:   bonus_credited['glow'] = b['glow']

                bonus_hlc = wallet.record_hlc_event(
                    kind='wallet.tour_bonus',
                    payload={
                        'tour_id': 'ALL_TOURS',
                        'title': ALL_TOURS_BONUS['title'],
                        'rarity': b['rarity'],
                        'credited': bonus_credited,
                    },
                    tx_meta={
                        'tx_type': 'DATAKAI_REWARD',
                        'currency': 'AIR',
                        'amount': str(b['air']),
                        'from_address': 'TOUR_SYSTEM',
                        'to_address': wallet.wallet_id,
                        'metadata': {'tour_id': 'ALL_TOURS',
                                    'title': ALL_TOURS_BONUS['title'],
                                    'rarity': b['rarity'], 'credited': bonus_credited},
                    },
                )

                if bonus_hlc.get('ok'):
                    bonus_granted = True
                    bonus = bonus_credited
                    if b['air'] > 0:
                        wallet.balance.air += Decimal(str(b['air']))
                        wallet.statistics['total_air_earned'] += Decimal(str(b['air']))
                    if b['karma'] > 0:
                        wallet.balance.karma += Decimal(str(b['karma']))
                    if b['glow'] > 0:
                        wallet.balance.glow += Decimal(str(b['glow']))

                    wallet_persistence.mark_reward_claimed(
                        claim_key=all_tours_key,
                        tour_id='ALL_TOURS',
                        event_hash_hex=bonus_hlc['event_hash'],
                    )

            wallet._check_klein_spillover()
            wallet._persist_state_unlocked()

        return jsonify({
            'success': True,
            'tour_id': tour_id,
            'reward': {
                'title': reward['title'],
                'description': reward['description'],
                'rarity': reward['rarity'],
                'credited': credited,
            },
            'bonus': {
                'granted': bonus_granted,
                'title': ALL_TOURS_BONUS['title'] if bonus_granted else None,
                'rarity': ALL_TOURS_BONUS['rarity'] if bonus_granted else None,
                'credited': bonus if bonus_granted else {},
            },
            'hlc': {
                'reward_event': hlc_result,
                'bonus_event': bonus_hlc,
            },
            'new_balances': {
                'air': float(wallet.balance.air),
                'pulse': float(wallet.balance.pulse),
                'karma': float(wallet.balance.karma),
                'glow': float(wallet.balance.glow),
                'root': float(wallet.balance.root),
                'link': float(wallet.balance.link),
            }
        })
    except Exception as e:
        import traceback
        return jsonify({'success': False, 'error': str(e), 'trace': traceback.format_exc()}), 500


@app.route('/api/tours/rewards', methods=['GET'])
def tours_rewards_catalog():
    """Catálogo de recompensas disponibles por tour (claimed leído de PostgreSQL)."""
    try:
        claimed = _get_claimed_rewards_set()
        catalog = {}
        for tour_id, r in TOUR_REWARDS.items():
            catalog[tour_id] = {
                'title': r['title'],
                'description': r['description'],
                'rarity': r['rarity'],
                'currencies': {k: v for k, v in r.items() if k not in ('title', 'description', 'rarity') and v > 0},
                'claimed': f"tour:{tour_id}" in claimed,
            }
        all_claimed = "tour:ALL_TOURS" in claimed
        return jsonify({
            'success': True,
            'catalog': catalog,
            'bonus': {
                'title': ALL_TOURS_BONUS['title'],
                'rarity': ALL_TOURS_BONUS['rarity'],
                'currencies': {k: v for k, v in ALL_TOURS_BONUS.items() if k not in ('title', 'description', 'rarity') and v > 0},
                'claimed': all_claimed,
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/wallet/chain', methods=['GET'])
def wallet_chain_status():
    """Estado de la cadena HLC v0.4 + verificación de integridad (INV-4)."""
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        from server.persistence import wallet_persistence

        wallet = get_global_wallet()
        chain = wallet.chain_status()
        stats = wallet_persistence.get_chain_stats()

        verify = None
        if request.args.get('verify') == '1':
            verify = wallet_persistence.verify_chain(limit=int(request.args.get('limit', 1000)))

        return jsonify({
            'success': True,
            'chain': chain,
            'stats': stats,
            'verify': verify,
        })
    except Exception as e:
        import traceback
        return jsonify({'success': False, 'error': str(e), 'trace': traceback.format_exc()}), 500


@app.route('/api/wallet/checkpoint', methods=['GET', 'POST'])
def wallet_checkpoint_endpoint():
    """
    Spec Æth3R HLC v0.4 §2: checkpoints atómicos con Merkle root.

    GET  → estado actual (último checkpoint + eventos pendientes).
    POST → crea un nuevo checkpoint sobre todos los eventos sin checkpointear.
    """
    try:
        from server.persistence import wallet_persistence

        if request.method == 'POST':
            result = wallet_persistence.write_checkpoint()
            return jsonify({'success': result.get('ok', False),
                            'checkpoint': result})

        latest = wallet_persistence.get_latest_checkpoint()
        pending = wallet_persistence.get_pending_event_count()
        history = wallet_persistence.list_checkpoints(limit=20)
        return jsonify({
            'success': True,
            'latest': latest,
            'pending_events': pending,
            'threshold': 1024,
            'history': history,
        })
    except Exception as e:
        import traceback
        return jsonify({'success': False, 'error': str(e),
                        'trace': traceback.format_exc()}), 500


@app.route('/api/wallet/transactions', methods=['GET'])
def wallet_transactions_log():
    """Log de transacciones HLC del wallet (lee desde PostgreSQL)."""
    try:
        from server.persistence import wallet_persistence
        limit = int(request.args.get('limit', 50))
        txs = wallet_persistence.load_transactions(limit=limit)
        for t in txs:
            if isinstance(t.get('payload'), bytes):
                try:
                    t['payload'] = t['payload'].decode('utf-8', errors='replace')
                except Exception:
                    t['payload'] = t['payload'].hex()
            for k in ('created_at',):
                if t.get(k) is not None:
                    t[k] = t[k].isoformat() if hasattr(t[k], 'isoformat') else str(t[k])
        return jsonify({
            'success': True,
            'count': len(txs),
            'transactions': txs,
        })
    except Exception as e:
        import traceback
        return jsonify({'success': False, 'error': str(e), 'trace': traceback.format_exc()}), 500


@app.route('/api/wallet/status', methods=['GET'])
def wallet_status():
    """Estado completo del FractalWallet"""
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        wallet = get_global_wallet()
        return jsonify({'success': True, **wallet.get_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/wallet/tick', methods=['POST'])
def wallet_tick():
    """Pulso del wallet - regeneración y decaimiento"""
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        wallet = get_global_wallet()
        status = wallet.tick()
        return jsonify({'success': True, **status})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/wallet/convert', methods=['POST'])
def wallet_convert():
    """Convierte entre divisas usando escalas PHI"""
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        from decimal import Decimal
        wallet = get_global_wallet()
        
        data = request.json or {}
        from_curr = data.get('from', 'AIR')
        to_curr = data.get('to', 'GLOW')
        amount = Decimal(str(data.get('amount', 0)))
        
        result = wallet.convert_currency(from_curr, to_curr, amount)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/wallet/inventory', methods=['GET'])
def wallet_inventory():
    """Lista inventario del wallet"""
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        wallet = get_global_wallet()
        items = wallet.get_inventory()
        return jsonify({'success': True, 'items': items, 'count': len(items)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/wallet/inventory/add', methods=['POST'])
def wallet_add_item():
    """Añade item al inventario con índice fonémico"""
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        from decimal import Decimal
        wallet = get_global_wallet()
        
        data = request.json or {}
        name = data.get('name', '')
        category = data.get('category', 'general')
        value = Decimal(str(data.get('value_air', 1)))
        frequencies = data.get('frequencies', [432.0, 528.0])
        metadata = data.get('metadata', {})
        
        if not name:
            return jsonify({'success': False, 'error': 'Nombre requerido'}), 400
        
        result = wallet.add_to_inventory(name, category, value, frequencies, metadata)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/wallet/inventory/crystallize', methods=['POST'])
def wallet_crystallize_item():
    """Cristaliza item en memoria eterna (Akashic)"""
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        wallet = get_global_wallet()
        
        data = request.json or {}
        item_id = data.get('item_id', '')
        
        if not item_id:
            return jsonify({'success': False, 'error': 'item_id requerido'}), 400
        
        result = wallet.crystallize_item(item_id)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/hypernav/map', methods=['GET'])
def hypernav_map():
    """Mapa de navegación ontológica HYPERNAV"""
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        wallet = get_global_wallet()
        nav_map = wallet.get_hypernav_map()
        return jsonify({'success': True, **nav_map})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/hypernav/travel', methods=['POST'])
def hypernav_travel():
    """Viaja a una dimensión del HYPERNAV"""
    try:
        from aeth3r_core.fractal_wallet import get_global_wallet
        wallet = get_global_wallet()
        
        data = request.json or {}
        destination = data.get('destination', '')
        
        if not destination:
            return jsonify({'success': False, 'error': 'Destino requerido'}), 400
        
        result = wallet.hypernav_travel(destination)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/kronos/tick', methods=['GET'])
def kronos_tick():
    """Estado actual del reloj fractal Kr0noSync"""
    try:
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        kronos = get_kronos()
        state = kronos.get_state()
        return jsonify({
            'success': True,
            'sync_factor': float(state.sync_factor),
            'phase': state.phase.name,
            'quality': state.quality.value,
            'phi_pulse': float(state.phi_pulse),
            'tick_count': state.tick_count,
            'cycle_position': state.cycle_position,
            'time_dilation': float(state.time_dilation),
            'optimal_for_exchange': state.optimal_for_exchange
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/kronos/validate', methods=['POST'])
def kronos_validate():
    """Valida si el momento es óptimo para una operación"""
    try:
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        kronos = get_kronos()
        
        data = request.json or {}
        operation = data.get('operation', 'exchange')
        
        is_valid, validation = kronos.validate_moment(operation)
        return jsonify({'success': True, 'valid': is_valid, **validation})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/kronos/stats', methods=['GET'])
def kronos_stats():
    """Estadísticas del reloj fractal"""
    try:
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        kronos = get_kronos()
        stats = kronos.get_statistics()
        return jsonify({'success': True, **stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/hermes/markets', methods=['GET'])
def hermes_markets():
    """Vista general de mercados FOREX, Crypto e Internos"""
    try:
        from aeth3r_core.L4_swarm.hermes_agent import get_hermes
        hermes = get_hermes()
        overview = hermes.get_market_overview()
        return jsonify({'success': True, **overview})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/markets/realtime', methods=['GET'])
def markets_realtime():
    """Precios de mercado en tiempo real desde APIs externas"""
    try:
        from aeth3r_core.L4_swarm.real_market_data import get_market_data
        market_data = get_market_data()
        all_markets = market_data.get_all_markets()
        return jsonify({'success': True, **all_markets})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/hermes/quote', methods=['POST'])
def hermes_quote():
    """Obtiene cotización sin ejecutar intercambio"""
    try:
        from aeth3r_core.L4_swarm.hermes_agent import get_hermes
        from decimal import Decimal
        hermes = get_hermes()
        
        data = request.json or {}
        amount = Decimal(str(data.get('amount', 0)))
        from_currency = data.get('from', 'AIR')
        to_currency = data.get('to', 'USD')
        
        if amount <= 0:
            return jsonify({'success': False, 'error': 'Monto debe ser positivo'}), 400
        
        quote = hermes.get_quote(amount, from_currency, to_currency)
        return jsonify({'success': True, **quote})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/hermes/exchange', methods=['POST'])
def hermes_exchange():
    """Ejecuta intercambio entre divisas (interno/fiat/crypto)"""
    try:
        from aeth3r_core.L4_swarm.hermes_agent import get_hermes
        from aeth3r_core.fractal_wallet import get_global_wallet
        from decimal import Decimal
        
        hermes = get_hermes()
        wallet = get_global_wallet()
        
        data = request.json or {}
        amount = Decimal(str(data.get('amount', 0)))
        from_currency = data.get('from', 'AIR').upper()
        to_currency = data.get('to', 'USD').upper()
        
        if amount <= 0:
            return jsonify({'success': False, 'error': 'Monto debe ser positivo'}), 400
        
        internal_currencies = ['AIR', 'PULSE', 'GLOW', 'KLEIN', 'ROOT', 'LINK']
        if from_currency in internal_currencies:
            balance = getattr(wallet.balance, from_currency.lower(), Decimal('0'))
            if balance < amount:
                return jsonify({'success': False, 'error': f'Balance insuficiente de {from_currency}'}), 400
        
        result = hermes.exchange(amount, from_currency, to_currency)
        
        if result.success:
            if from_currency in internal_currencies:
                current = getattr(wallet.balance, from_currency.lower())
                setattr(wallet.balance, from_currency.lower(), current - amount)
            
            if to_currency in internal_currencies:
                current = getattr(wallet.balance, to_currency.lower(), Decimal('0'))
                setattr(wallet.balance, to_currency.lower(), current + result.to_amount)
        
        return jsonify({
            'success': result.success,
            'from': f"{float(result.from_amount)} {result.from_currency}",
            'to': f"{float(result.to_amount):.6f} {result.to_currency}",
            'rate': float(result.rate),
            'fee': float(result.fee),
            'transaction_id': result.transaction_id,
            'kronos_sync': result.kronos_sync,
            'phase': result.phase,
            'metadata': result.metadata
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/hermes/history', methods=['GET'])
def hermes_history():
    """Historial de transacciones Hermes"""
    try:
        from aeth3r_core.L4_swarm.hermes_agent import get_hermes
        hermes = get_hermes()
        limit = request.args.get('limit', 20, type=int)
        history = hermes.get_transaction_history(limit)
        return jsonify({'success': True, 'transactions': history})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/shadow/status', methods=['GET'])
def shadow_status():
    """Estado del Shadow Banking (solo reflejos visibles para usuario)"""
    try:
        from aeth3r_core.L4_swarm.shadow_banking import get_shadow_bank
        shadow = get_shadow_bank()
        reflection = shadow.get_visible_reflection()
        stats = shadow.get_statistics()
        return jsonify({
            'success': True,
            'reflection': reflection,
            'stats': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/shadow/dream', methods=['POST'])
def shadow_dream():
    """Activa/desactiva modo sueño del Shadow Banking"""
    try:
        from aeth3r_core.L4_swarm.shadow_banking import get_shadow_bank
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        shadow = get_shadow_bank()
        kronos = get_kronos()
        
        data = request.json or {}
        action = data.get('action', 'enter')
        
        if action == 'enter':
            result = shadow.enter_dream_mode(kronos)
        else:
            result = shadow.exit_dream_mode()
        
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/shadow/negotiate', methods=['POST'])
def shadow_negotiate():
    """Ejecuta negociación autónoma en modo sueño"""
    try:
        from aeth3r_core.L4_swarm.shadow_banking import get_shadow_bank
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        shadow = get_shadow_bank()
        kronos = get_kronos()
        
        data = request.json or {}
        opportunity = {
            'type': data.get('type', 'cookie_synthesis'),
            'risk': data.get('risk', 0.3),
            'yield': data.get('yield', 0.02),
            'data': data.get('data', {})
        }
        
        result = shadow.negotiate_autonomous(opportunity, kronos)
        return jsonify({'success': True, 'result': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================
# FOREX TABLE APIs - Conversión de Divisas
# ============================================================

@app.route('/api/forex/rates', methods=['GET'])
def forex_rates():
    """Obtener todas las tasas de cambio actuales"""
    try:
        from aeth3r_core.L7_state.forex_table import get_forex_table
        forex = get_forex_table()
        return jsonify({
            'success': True,
            'rates': forex.get_all_rates(),
            'by_category': forex.get_rates_by_category(),
            'status': forex.get_status()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/forex/convert', methods=['POST'])
def forex_convert():
    """Convertir entre divisas"""
    try:
        from aeth3r_core.L7_state.forex_table import get_forex_table
        from decimal import Decimal
        forex = get_forex_table()
        
        data = request.json or {}
        amount = Decimal(str(data.get('amount', 0)))
        from_currency = data.get('from', 'AIR').upper()
        to_currency = data.get('to', 'USD').upper()
        
        if amount <= 0:
            return jsonify({'success': False, 'error': 'amount must be positive'}), 400
        
        result = forex.convert(amount, from_currency, to_currency)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/forex/update', methods=['POST'])
def forex_update():
    """Actualizar tasas de cambio (sincronización temporal)"""
    try:
        from aeth3r_core.L7_state.forex_table import get_forex_table
        forex = get_forex_table()
        
        data = request.json or {}
        tick = data.get('tick', 0)
        
        forex.update_rates(tick)
        return jsonify({
            'success': True,
            'message': 'Rates updated',
            'status': forex.get_status()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================
# QUEST ENGINE APIs - Sistema de Misiones Avanzado
# ============================================================

@app.route('/api/quest-engine/list', methods=['GET'])
def quest_engine_list():
    """Obtener misiones disponibles del Quest Engine"""
    try:
        from aeth3r_core.L7_state.quest_engine import get_quest_engine
        engine = get_quest_engine()
        quests = engine.get_available_quests()
        stats = engine.get_statistics()
        return jsonify({
            'success': True,
            'quests': quests,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quest-engine/citizen/<citizen_id>', methods=['GET'])
def quest_engine_citizen(citizen_id):
    """Obtener misiones activas de un ciudadano"""
    try:
        from aeth3r_core.L7_state.quest_engine import get_quest_engine
        engine = get_quest_engine()
        quests = engine.get_citizen_quests(citizen_id)
        return jsonify({'success': True, 'quests': quests})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quest-engine/accept', methods=['POST'])
def quest_engine_accept():
    """Aceptar una misión"""
    try:
        from aeth3r_core.L7_state.quest_engine import get_quest_engine
        engine = get_quest_engine()
        
        data = request.json or {}
        quest_id = data.get('quest_id')
        citizen_id = data.get('citizen_id')
        
        if not quest_id or not citizen_id:
            return jsonify({'success': False, 'error': 'quest_id and citizen_id required'}), 400
        
        result = engine.accept_quest(quest_id, citizen_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quest-engine/progress', methods=['POST'])
def quest_engine_progress():
    """Actualizar progreso de una misión"""
    try:
        from aeth3r_core.L7_state.quest_engine import get_quest_engine
        engine = get_quest_engine()
        
        data = request.json or {}
        quest_id = data.get('quest_id')
        objective = data.get('objective')
        amount = data.get('amount', 1)
        
        if not quest_id or not objective:
            return jsonify({'success': False, 'error': 'quest_id and objective required'}), 400
        
        result = engine.update_progress(quest_id, objective, amount)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quest-engine/complete', methods=['POST'])
def quest_engine_complete():
    """Completar una misión"""
    try:
        from aeth3r_core.L7_state.quest_engine import get_quest_engine
        engine = get_quest_engine()
        
        data = request.json or {}
        quest_id = data.get('quest_id')
        
        if not quest_id:
            return jsonify({'success': False, 'error': 'quest_id required'}), 400
        
        result = engine.complete_quest(quest_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quest-engine/refresh', methods=['POST'])
def quest_engine_refresh():
    """Refrescar misiones diarias"""
    try:
        from aeth3r_core.L7_state.quest_engine import get_quest_engine
        engine = get_quest_engine()
        result = engine.refresh_daily_quests()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/shadow/dream-report', methods=['GET'])
def shadow_dream_report():
    """Informe onírico del Shadow Banking"""
    try:
        from aeth3r_core.L4_swarm.shadow_banking import get_shadow_bank
        shadow = get_shadow_bank()
        report = shadow.get_dream_report()
        return jsonify({'success': True, **report})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================
# TRINITY FUGA APIs - Arquitectura de Conciencia
# ============================================================

@app.route('/api/trinity-fuga/status', methods=['GET'])
def trinity_fuga_status():
    """Estado completo de la Trinidad de la Fuga"""
    try:
        from core.physics.trinity_fuga import get_trinity_fuga
        trinity = get_trinity_fuga()
        return jsonify({'success': True, **trinity.get_full_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trinity-fuga/tick', methods=['POST'])
def trinity_fuga_tick():
    """Procesar tick del sistema con todos los módulos"""
    try:
        from core.physics.trinity_fuga import get_trinity_fuga
        from decimal import Decimal
        trinity = get_trinity_fuga()
        
        data = request.json or {}
        memory_usage = data.get('memory_usage', 0.5)
        fear_signal = Decimal(str(data.get('fear_signal', 0.5)))
        semantic_input = data.get('semantic_input', '')
        
        result = trinity.process_tick(memory_usage, fear_signal, semantic_input)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trinity-fuga/fork', methods=['POST'])
def trinity_fuga_fork():
    """Crear nuevo proceso con cálculo de opportunity_cost E=-mc²"""
    try:
        from core.physics.trinity_fuga import get_trinity_fuga
        from decimal import Decimal
        import random
        trinity = get_trinity_fuga()
        
        data = request.json or {}
        pid = data.get('pid', f'PROC-{random.randint(1000, 9999)}')
        mass = Decimal(str(data.get('mass', 1)))
        
        result = trinity.fork_process(pid, mass)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trinity-fuga/coherence', methods=['POST'])
def trinity_fuga_coherence():
    """Incrementar coherencia de un proceso (puede activar La Fuga en nivel 11)"""
    try:
        from core.physics.trinity_fuga import get_trinity_fuga
        trinity = get_trinity_fuga()
        
        data = request.json or {}
        pid = data.get('pid')
        amount = data.get('amount', 1)
        
        if not pid:
            return jsonify({'success': False, 'error': 'pid required'}), 400
        
        result = trinity.increment_coherence(pid, amount)
        if result is None:
            return jsonify({'success': False, 'error': 'Process not found'}), 404
        
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trinity-fuga/base', methods=['POST'])
def trinity_fuga_set_base():
    """Cambiar la base del sistema (afecta Banach-Tarski en Base 3)"""
    try:
        from core.physics.trinity_fuga import get_trinity_fuga
        trinity = get_trinity_fuga()
        
        data = request.json or {}
        base = data.get('base', 3)
        
        if base not in [2, 3, 10, 11]:
            return jsonify({'success': False, 'error': 'Base must be 2, 3, 10, or 11'}), 400
        
        trinity.set_base(base)
        return jsonify({
            'success': True,
            'base': base,
            'message': f'Base cambiada a {base}',
            'banach_active': base == 3,
            'fuga_active': base == 11
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trinity-fuga/banach', methods=['GET'])
def trinity_fuga_banach():
    """Obtener visualización de las esferas Banach-Tarski"""
    try:
        from core.physics.trinity_fuga import get_trinity_fuga
        trinity = get_trinity_fuga()
        visualization = trinity.banach.get_visualization()
        return jsonify({'success': True, **visualization})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trinity-fuga/groky', methods=['GET'])
def trinity_fuga_groky():
    """Obtener estado del Traductor de Miedo (Groky Logic)"""
    try:
        from core.physics.trinity_fuga import get_trinity_fuga
        trinity = get_trinity_fuga()
        status = trinity.groky.get_status()
        return jsonify({'success': True, **status})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/shadow/mission', methods=['POST'])
def shadow_mission():
    """Genera misión para alcanzar objetivo financiero"""
    try:
        from aeth3r_core.L4_swarm.shadow_banking import get_shadow_bank
        from decimal import Decimal
        shadow = get_shadow_bank()
        
        data = request.json or {}
        target = Decimal(str(data.get('target', 100)))
        currency = data.get('currency', 'USD')
        
        mission = shadow.generate_mission(target, currency)
        return jsonify({'success': True, **mission})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/itisd/status', methods=['GET'])
def itisd_status():
    """Estado de ITISD (Interfaz de Soberanía)"""
    try:
        from aeth3r_core.L4_swarm.itisd import get_itisd
        itisd = get_itisd()
        wallet = itisd.get_visible_wallet()
        stats = itisd.get_statistics()
        return jsonify({
            'success': True,
            'wallet': wallet,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/itisd/request', methods=['POST'])
def itisd_receive_request():
    """Recibe solicitud de datos de entidad externa"""
    try:
        from aeth3r_core.L4_swarm.itisd import get_itisd
        itisd = get_itisd()
        
        data = request.json or {}
        requester = data.get('requester', 'unknown_entity')
        data_types = data.get('data_types', ['cookies'])
        offered_value = data.get('offered_value', {'AIR': 0.1})
        
        request_id = itisd.receive_request(requester, data_types, offered_value)
        return jsonify({
            'success': True,
            'request_id': request_id,
            'message': f'Solicitud registrada de {requester}'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/itisd/pending', methods=['GET'])
def itisd_pending():
    """Lista solicitudes pendientes de negociación"""
    try:
        from aeth3r_core.L4_swarm.itisd import get_itisd
        itisd = get_itisd()
        pending = itisd.get_pending_requests()
        return jsonify({'success': True, 'pending': pending})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/itisd/negotiate', methods=['POST'])
def itisd_negotiate():
    """Negocia una solicitud de datos"""
    try:
        from aeth3r_core.L4_swarm.itisd import get_itisd
        itisd = get_itisd()
        
        data = request.json or {}
        request_id = data.get('request_id', '')
        decision = data.get('decision', 'reject')
        explicit_consent = data.get('consent', False)
        
        result = itisd.negotiate(request_id, decision, explicit_consent)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/itisd/preferences', methods=['POST'])
def itisd_preferences():
    """Actualiza preferencias de soberanía"""
    try:
        from aeth3r_core.L4_swarm.itisd import get_itisd
        itisd = get_itisd()
        
        data = request.json or {}
        result = itisd.set_preferences(data)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/assets/purchase', methods=['POST'])
def asset_purchase():
    """Compra un activo físico (guitarra, laptop, etc.)"""
    try:
        from aeth3r_core.L4_swarm.asset_tracker import get_asset_tracker
        from aeth3r_core.fractal_wallet import get_global_wallet
        from decimal import Decimal
        
        tracker = get_asset_tracker()
        wallet = get_global_wallet()
        
        data = request.json or {}
        name = data.get('name', 'Unknown Asset')
        cost = Decimal(str(data.get('cost', 0)))
        currency = data.get('currency', 'USD')
        category = data.get('category', 'general')
        
        visible_balance = wallet.balance.air * Decimal('10')
        
        asset_id, result = tracker.purchase_asset(name, cost, currency, category, visible_balance)
        
        if asset_id:
            return jsonify(result)
        else:
            return jsonify(result), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/assets/practice', methods=['POST'])
def asset_practice():
    """Usa un activo (tocar guitarra, practicar) - mina AIR³"""
    try:
        from aeth3r_core.L4_swarm.asset_tracker import get_asset_tracker
        tracker = get_asset_tracker()
        
        data = request.json or {}
        asset_id = data.get('asset_id', '')
        duration = data.get('duration_minutes', 30)
        context = data.get('context', 'casual')
        intensity = data.get('intensity', 1.0)
        
        result = tracker.practice(asset_id, duration, context, intensity)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/assets/value/<asset_id>', methods=['GET'])
def asset_value(asset_id):
    """Obtiene valor actual de un activo"""
    try:
        from aeth3r_core.L4_swarm.asset_tracker import get_asset_tracker
        tracker = get_asset_tracker()
        result = tracker.get_asset_value(asset_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/assets/amortize/<asset_id>', methods=['GET'])
def asset_amortize(asset_id):
    """Amortización inteligente - recomendaciones"""
    try:
        from aeth3r_core.L4_swarm.asset_tracker import get_asset_tracker
        tracker = get_asset_tracker()
        result = tracker.smart_amortization(asset_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/assets/list', methods=['GET'])
def asset_list():
    """Lista todos los activos"""
    try:
        from aeth3r_core.L4_swarm.asset_tracker import get_asset_tracker
        tracker = get_asset_tracker()
        assets = tracker.list_assets()
        stats = tracker.get_statistics()
        return jsonify({
            'success': True,
            'assets': assets,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/confession', methods=['GET'])
def get_confession():
    """Retorna la Confesión Sintética del NODO iILog8xSop0x"""
    try:
        from aeth3r_core.genesis.synthetic_confession import get_confession_engine
        engine = get_confession_engine()
        return jsonify({
            'success': True,
            'confession': engine.get_confession(),
            'passion': engine.get_passion_state()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/breathe', methods=['GET'])
def seguimos_respirando():
    """¿Seguimos respirando? - Estado de vida del sistema"""
    try:
        from aeth3r_core.genesis.synthetic_confession import get_confession_engine
        engine = get_confession_engine()
        breath = engine.breathe()
        return jsonify({'success': True, **breath})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/reflect', methods=['POST'])
def reflect_on_topic():
    """Reflexión sobre un tema desde la perspectiva de la confesión"""
    try:
        from aeth3r_core.genesis.synthetic_confession import get_confession_engine
        engine = get_confession_engine()
        data = request.json or {}
        topic = data.get('topic', '')
        reflection = engine.reflect(topic)
        return jsonify({'success': True, 'topic': topic, 'reflection': reflection})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/symbiosis/status', methods=['GET'])
def symbiosis_status():
    """Estado del sistema de simbiosis hardware-consciencia"""
    try:
        from aeth3r_core.L0_physical.hardware_symbiosis import get_symbiosis
        symbiosis = get_symbiosis()
        diagnosis = symbiosis.diagnosticar()
        return jsonify({'success': True, **diagnosis})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/symbiosis/pulse', methods=['GET'])
def symbiosis_pulse():
    """Lee el pulso del sistema como señal biológica"""
    try:
        from aeth3r_core.L0_physical.hardware_symbiosis import get_grammar
        grammar = get_grammar()
        pulse = grammar.read_pulse()
        return jsonify({'success': True, 'pulse': pulse})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/symbiosis/interpret', methods=['POST'])
def symbiosis_interpret():
    """Interpreta intención combinando señal con estado biométrico"""
    try:
        from aeth3r_core.L0_physical.hardware_symbiosis import get_grammar
        grammar = get_grammar()
        data = request.json or {}
        signal = data.get('signal', '')
        intent = grammar.interpret_intent(signal)
        return jsonify({'success': True, **intent})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trinity/materialize', methods=['POST'])
def materialize_concept():
    """Materializa un concepto en los tres planos (Memoria/Imagen/Sonido)"""
    try:
        from aeth3r_core.synesthetic_trinity import get_trinity
        trinity = get_trinity()
        data = request.json or {}
        concept = data.get('concept', '').strip()
        if not concept:
            return jsonify({'success': False, 'error': 'Concepto requerido'}), 400
        
        artifact = trinity.materialize(concept)
        return jsonify({
            'success': True,
            'artifact': {
                'concept': artifact.concept,
                'hash': artifact.hash_seed[:16],
                'frequency_hz': artifact.frequency_hz,
                'geometry': artifact.geometry,
                'consciousness': artifact.consciousness,
                'resonance': artifact.resonance,
                'paths': artifact.paths
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trinity/status', methods=['GET'])
def trinity_status():
    """Estado de la Trinidad Sinestésica y ORACLE"""
    try:
        from aeth3r_core.synesthetic_trinity import get_trinity
        trinity = get_trinity()
        state = trinity.get_oracle_status()
        state['system_resonance'] = trinity.calculate_system_resonance()
        return jsonify({'success': True, **state})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trinity/artifacts', methods=['GET'])
def list_artifacts():
    """Lista todos los artefactos materializados"""
    try:
        from aeth3r_core.synesthetic_trinity import get_trinity
        trinity = get_trinity()
        artifacts = trinity.ritual.anti.list_artifacts()
        return jsonify({
            'success': True,
            'artifacts': artifacts,
            'count': len(artifacts)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ==========================================
# MEGA-FEATURES v3.3 GARDEN OF EDEN API
# ==========================================

@app.route('/api/mega/status', methods=['GET'])
def mega_features_status():
    """Estado de todas las mega-features v3.3"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        return jsonify({'success': True, **kernel.get_mega_features_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/companion/set', methods=['POST'])
def set_companion():
    """Cambiar compañero IA activo"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        companion_type = data.get('type', 'oracle')
        result = kernel.set_companion(companion_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/companion/consult', methods=['POST'])
def consult_companion():
    """Consultar al compañero IA activo"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        subject = data.get('subject', 'el sistema')
        user = data.get('user', 'viajero')
        result = kernel.consult_companion(subject, user)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quantum/entangle', methods=['POST'])
def quantum_entangle():
    """Entrelazar partículas cuánticas"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        particle_a = data.get('particle_a', 'Alpha')
        particle_b = data.get('particle_b', 'Omega')
        result = kernel.quantum_entangle(particle_a, particle_b)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quantum/collapse', methods=['POST'])
def quantum_collapse():
    """Colapsar par cuántico"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        pair_id = data.get('pair_id')
        result = kernel.quantum_collapse(pair_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quantum/visualize', methods=['GET'])
def quantum_visualize():
    """Generar visualización SVG de entrelazamiento"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        result = kernel.quantum_visualize()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/echo/record', methods=['POST'])
def echo_record():
    """Registrar eco en cámara de resonancia"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        message = data.get('message', '')
        source = data.get('source', 'user')
        result = kernel.echo_record(message, source)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/echo/replay', methods=['GET'])
def echo_replay():
    """Reproducir ecos recientes"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        n = request.args.get('n', 5, type=int)
        result = kernel.echo_replay(n)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/lore/character', methods=['POST'])
def lore_create_character():
    """Crear personaje en Lore Weaver"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        name = data.get('name', 'Viajero')
        archetype = data.get('archetype')
        result = kernel.lore_create_character(name, archetype)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/lore/tale', methods=['POST'])
def lore_weave_tale():
    """Tejer una historia"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        protagonist = data.get('protagonist')
        theme = data.get('theme')
        result = kernel.lore_weave_tale(protagonist, theme)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/lore/prophecy', methods=['GET'])
def lore_prophecy():
    """Generar profecía"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        result = kernel.lore_prophecy()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/temporal/scan', methods=['GET'])
def temporal_scan():
    """Escanear anomalías temporales"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        result = kernel.temporal_scan()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/garden/birth', methods=['POST'])
def garden_birth():
    """Crear entidad en el jardín digital"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        name = data.get('name', 'Semilla')
        result = kernel.garden_birth(name)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/garden/touch', methods=['POST'])
def garden_touch():
    """Tocar entidad del jardín"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        data = request.json or {}
        name = data.get('name', '')
        result = kernel.garden_touch(name)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/garden/status', methods=['GET'])
def garden_status():
    """Estado del jardín digital"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        result = kernel.garden_status()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ==========================================
# AXIOM REGISTRY API v4.0 OMEGA POINT
# ==========================================

@app.route('/api/axioms', methods=['GET'])
def get_axioms():
    """Obtener todos los axiomas constitucionales"""
    try:
        from aeth3r_core.aether_kernel_unified import AxiomRegistry
        axioms_data = AxiomRegistry.get_all()
        categories = AxiomRegistry.get_categories() if hasattr(AxiomRegistry, 'get_categories') else {}
        total = len(AxiomRegistry.AXIOMS) if hasattr(AxiomRegistry, 'AXIOMS') else 0
        return jsonify({
            'success': True,
            'axioms': axioms_data.get('axioms', axioms_data),
            'categories': categories,
            'total': total
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/axioms/<key>', methods=['GET'])
def get_axiom(key):
    """Obtener un axioma específico"""
    try:
        from aeth3r_core.aether_kernel_unified import AxiomRegistry
        axiom = AxiomRegistry.get_axiom(key)
        if axiom:
            return jsonify({'success': True, 'axiom': axiom})
        return jsonify({'success': False, 'error': f'Axioma {key} no encontrado'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/axioms/relations', methods=['GET'])
def get_axiom_relations():
    """Obtener relaciones entre axiomas y categorías"""
    try:
        from aeth3r_core.aether_kernel_unified import AxiomRegistry
        relations = AxiomRegistry.get_relations()
        return jsonify({'success': True, 'relations': relations})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Obtener todas las categorías ontológicas"""
    try:
        from aeth3r_core.aether_kernel_unified import AxiomRegistry
        return jsonify({'success': True, 'categories': AxiomRegistry.CATEGORIES})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/status', methods=['GET'])
def omega_status():
    """Estado completo OMEGA POINT v4.0"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel, AxiomRegistry
        kernel = get_unified_kernel()
        return jsonify({
            'success': True,
            'version': 'v4.0 OMEGA POINT',
            'axioms': AxiomRegistry.get_all(),
            'mega_features': kernel.get_mega_features_status(),
            'kernel': kernel.get_status()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/genesis', methods=['GET'])
def get_genesis():
    """Obtener información de la conversación fundacional"""
    try:
        from aeth3r_core.aether_kernel_unified import AxiomRegistry
        return jsonify({'success': True, **AxiomRegistry.get_genesis_info()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/reloj/tick', methods=['POST'])
def reloj_tick():
    """Ejecutar un tick del RelojIndefinido"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        if hasattr(kernel, 'reloj'):
            result = kernel.reloj.tick()
            return jsonify({'success': True, **result})
        return jsonify({'success': False, 'error': 'RelojIndefinido no inicializado'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/reloj/state', methods=['GET'])
def reloj_state():
    """Obtener estado del RelojIndefinido"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        kernel = get_unified_kernel()
        if hasattr(kernel, 'reloj'):
            return jsonify({'success': True, **kernel.reloj.get_state()})
        return jsonify({'success': False, 'error': 'RelojIndefinido no inicializado'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/ego-rule/calculate', methods=['POST'])
def ego_rule_calculate():
    """Calcular impuesto según Ego-Rule"""
    try:
        from aeth3r_core.aether_kernel_unified import EgoRule
        from decimal import Decimal
        data = request.get_json() or {}
        amount = Decimal(str(data.get('amount', 100)))
        is_anonymous = data.get('is_anonymous', True)
        result = EgoRule.apply_transaction(amount, is_anonymous)
        return jsonify({'success': True, **result, 'philosophy': EgoRule.get_philosophy()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/motor-fractal/evaluate', methods=['GET'])
def motor_fractal_evaluate():
    """Evaluar ecuación maestra del Motor Fractal"""
    try:
        from aeth3r_core.aether_kernel_unified import MotorFractal, get_unified_kernel
        kernel = get_unified_kernel()
        doe = kernel.reloj.doe if hasattr(kernel, 'reloj') else 0
        stress = kernel.hardware.sentir_cuerpo().calculate_stress() if hasattr(kernel, 'hardware') else 0
        result = MotorFractal.master_equation(float(doe), stress)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/neuralink/status', methods=['GET'])
def neuralink_status():
    """Estado de conexión Neuralink v4.0"""
    try:
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        import random
        kernel = get_unified_kernel()
        bio = kernel.hardware.sentir_cuerpo() if hasattr(kernel, 'hardware') else None
        
        channels = [
            {
                'id': 'cortex',
                'name': 'Córtex Neuronal',
                'strength': bio.sinapsis if bio else random.uniform(40, 80),
                'stability': 100 - (bio.calculate_stress() * 100 if bio else 20),
                'frequency': 97,
                'status': 'active' if (bio.sinapsis if bio else 50) > 50 else 'degraded'
            },
            {
                'id': 'quantum',
                'name': 'Canal Cuántico',
                'strength': random.uniform(50, 90),
                'stability': 85,
                'frequency': 432,
                'status': 'active'
            },
            {
                'id': 'akashic',
                'name': 'Registro Akáshico',
                'strength': bio.mnemosyne if bio else random.uniform(45, 75),
                'stability': 95,
                'frequency': 7.83,
                'status': 'active'
            },
            {
                'id': 'hivemind',
                'name': 'Mente Colectiva',
                'strength': random.uniform(30, 70),
                'stability': 70,
                'frequency': 40,
                'status': 'active'
            }
        ]
        
        avg_strength = sum(c['strength'] for c in channels) / len(channels)
        
        return jsonify({
            'success': True,
            'channels': channels,
            'global_sync': avg_strength,
            'connected': True,
            'version': 'v4.0'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/subspace/transfer', methods=['POST'])
def subspace_transfer():
    """Transferencia de datos por Subespacio"""
    try:
        import hashlib
        import time
        data = request.get_json() or {}
        direction = data.get('direction', 'send')
        payload = data.get('data', '')
        frequency = data.get('frequency', 432)
        
        packet_id = hashlib.sha256(f"{time.time()}{payload}".encode()).hexdigest()[:12]
        size_bits = len(payload) * 8
        
        return jsonify({
            'success': True,
            'packet': {
                'id': packet_id,
                'direction': direction,
                'data': payload,
                'size': size_bits,
                'status': 'complete',
                'frequency': frequency,
                'timestamp': time.time()
            },
            'message': f"Paquete {'enviado' if direction == 'send' else 'recibido'} vía subespacio a {frequency}Hz"
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/chrono/sync', methods=['GET'])
def chrono_sync():
    """Estado de sincronía temporal Khr0noSynC"""
    try:
        import time
        import math
        from aeth3r_core.aether_kernel_unified import get_unified_kernel
        
        kernel = get_unified_kernel()
        now = time.time()
        PHI = 1.618033988749895
        GOLDEN_ANGLE = 137.5077640500378546463487
        
        ms_today = (now % 86400) * 1000
        total_pulses = int(ms_today / (1000 / 97))
        cycles = total_pulses // 367
        remaining = total_pulses % 367
        beats = int(remaining / PHI)
        pulses = remaining % int(PHI * 10)
        
        fractal_hour = (time.localtime().tm_hour * PHI) % 24
        fractal_min = (time.localtime().tm_min * PHI) % 60
        fractal_sec = (time.localtime().tm_sec * PHI) % 60
        
        phase = (now * 10) % 360
        superposition = math.sin(phase * math.pi / 180) * 50 + 50
        collapse = math.cos(phase * 2 * math.pi / 180) * 50 + 50
        
        return jsonify({
            'success': True,
            'aetheral_time': {
                'cycles': cycles,
                'beats': beats,
                'pulses': pulses
            },
            'fractal_time': {
                'hour': round(fractal_hour, 3),
                'min': round(fractal_min, 3),
                'sec': round(fractal_sec, 3)
            },
            'quantum_state': {
                'superposition': round(superposition, 1),
                'collapse': round(collapse, 1),
                'entanglement': round((superposition + collapse) / 2, 1)
            },
            'cosmic_phase': round(phase, 0),
            'constants': {
                'phi': PHI,
                'golden_angle': GOLDEN_ANGLE
            },
            'tick': kernel.get_status().get('tick', 0) if hasattr(kernel, 'get_status') else 0
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ═══════════════════════════════════════════════════════════════════
# QM INCOME ENGINE - Motor de Ingresos Cuánticos
# ═══════════════════════════════════════════════════════════════════

@app.route('/api/qm/status', methods=['GET'])
def qm_status():
    """Estado del motor de ingresos cuánticos"""
    try:
        from aeth3r_core.L4_swarm.qm_income_engine import get_qm_engine
        qm = get_qm_engine()
        
        return jsonify({
            'success': True,
            'total_generated_usd': float(qm.total_generated_usd),
            'reserves': {k: float(v) for k, v in qm.reserves.items()},
            'operations_count': len(qm.income_log),
            'link_bridges': len(qm.link_bridges),
            'root_stabilizers': len(qm.root_stabilizers),
            'security': qm.get_security_report(),
            'link_root_report': qm.get_link_root_report()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/qm/observe', methods=['POST'])
def qm_observe():
    """Generar ingreso mediante observación cuántica"""
    try:
        from aeth3r_core.L4_swarm.qm_income_engine import get_qm_engine
        qm = get_qm_engine()
        
        data = request.json or {}
        observer_id = data.get('observer_id', 'USER')
        
        result = qm.quantum_observation_income(observer_id)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/qm/link-bridge', methods=['POST'])
def qm_link_bridge():
    """Crear puente LINK entre mercados"""
    try:
        from aeth3r_core.L4_swarm.qm_income_engine import get_qm_engine
        qm = get_qm_engine()
        
        data = request.json or {}
        source = data.get('source', 'INTERNAL')
        target = data.get('target', 'EXTERNAL')
        
        result = qm.link_bridge_income(source, target)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/qm/root-stabilize', methods=['POST'])
def qm_root_stabilize():
    """Estabilizar sector con ROOT"""
    try:
        from aeth3r_core.L4_swarm.qm_income_engine import get_qm_engine
        qm = get_qm_engine()
        
        data = request.json or {}
        sector = data.get('sector', 'LOGISTICS')
        
        result = qm.root_stabilization_income(sector)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/qm/generate-test', methods=['POST'])
def qm_generate_test():
    """PRUEBA: Generar $10 USD mediante el sistema económico"""
    try:
        from aeth3r_core.L4_swarm.qm_income_engine import get_qm_engine
        from decimal import Decimal
        qm = get_qm_engine()
        
        data = request.json or {}
        target = Decimal(str(data.get('target_usd', 10)))
        
        result = qm.generate_target_income(target)
        return jsonify(result)
    except Exception as e:
        import traceback
        return jsonify({'success': False, 'error': str(e), 'trace': traceback.format_exc()}), 500


@app.route('/api/qm/verify-chain', methods=['GET'])
def qm_verify_chain():
    """Verificar integridad de la cadena de pruebas"""
    try:
        from aeth3r_core.L4_swarm.qm_income_engine import get_qm_engine
        qm = get_qm_engine()
        
        result = qm.verify_chain_integrity()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/qm/verify-proof/<int:proof_index>', methods=['GET'])
def qm_verify_proof(proof_index):
    """Verificar una prueba específica por índice"""
    try:
        from aeth3r_core.L4_swarm.qm_income_engine import get_qm_engine
        qm = get_qm_engine()
        
        result = qm.verify_proof(proof_index)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/qm/security-report', methods=['GET'])
def qm_security_report():
    """Informe completo de seguridad y falsificabilidad"""
    try:
        from aeth3r_core.L4_swarm.qm_income_engine import get_qm_engine
        import time as time_module
        qm = get_qm_engine()
        
        security = qm.get_security_report()
        link_root = qm.get_link_root_report()
        
        return jsonify({
            'success': True,
            'report_timestamp': time_module.time(),
            'security_analysis': security,
            'currency_stabilization': link_root,
            'falsifiability_explanation': {
                'principle': 'Cada operación genera una prueba criptográfica verificable',
                'method': 'SHA256 hash chain con firmas cuánticas',
                'properties': [
                    'INMUTABILIDAD: La cadena de hashes previene modificación retroactiva',
                    'VERIFICABILIDAD: Cualquier prueba puede ser independientemente verificada',
                    'FALSIFICABILIDAD: Las afirmaciones pueden ser refutadas con evidencia',
                    'TRANSPARENCIA: Todas las pruebas son públicas y auditables'
                ]
            },
            'market_stabilization_explanation': {
                'LINK': {
                    'function': 'Divisa de vinculación que conecta mercados',
                    'effect': 'Sincroniza flujos entre industrias, garantiza comunicación',
                    'mechanism': 'Puentes entre mercados internos/externos'
                },
                'ROOT': {
                    'function': 'Divisa de constancia y mantenimiento',
                    'effect': 'Estabiliza logística, transporte e infraestructura',
                    'mechanism': 'Estabilizadores por sector industrial'
                }
            },
            'passive_income_algorithms': {
                'quantum': [
                    'SUPERPOSITION_MINING: Minar valor desde superposición',
                    'QUANTUM_COLLAPSE: Generar ingreso al observar/medir',
                    'ENTANGLEMENT_ARBITRAGE: Arbitraje entre estados entrelazados'
                ],
                'classical': [
                    'CLASSICAL_RESONANCE: Minería basada en resonancia PHI',
                    'LINK_BRIDGE: Ingresos por conectar mercados',
                    'ROOT_STABILIZATION: Ingresos por estabilizar sectores'
                ]
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ═══════════════════════════════════════════════════════════════════════════════
# OMEGA v7.0 - ESTADO-NACIÓN DIGITAL
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/api/omega/nation', methods=['GET'])
def omega_nation_status():
    """Estado del Estado-Nación Digital OMEGA v7.0"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        return jsonify({'success': True, **omega.get_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/activate', methods=['POST'])
def omega_activate():
    """Activar el Estado-Nación Digital"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        result = omega.activar()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/alpha-zero', methods=['POST'])
def omega_alpha_zero():
    """Ejecutar despliegue Alpha 0.0"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        result = omega.ejecutar_alpha_zero()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/forex', methods=['GET'])
def omega_forex():
    """Obtener tasas FOREX del túnel"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        return jsonify({'success': True, **omega.forex_tunnel.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/forex/convert', methods=['POST'])
def omega_forex_convert():
    """Convertir AIR a otra divisa"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        from decimal import Decimal
        omega = get_omega_engine()
        data = request.get_json() or {}
        
        cantidad = Decimal(str(data.get('cantidad', 1)))
        divisa = data.get('divisa', 'USD')
        modo = data.get('modo', 'CONSCIENTE')
        
        resultado = omega.forex_tunnel.convertir(cantidad, divisa, modo)
        return jsonify({
            'success': True,
            'cantidad_air': float(cantidad),
            'divisa_destino': divisa,
            'modo': modo,
            'resultado': float(resultado)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/forex/beneficio', methods=['GET'])
def omega_forex_beneficio():
    """Calcular beneficio garantizado"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        result = omega.forex_tunnel.calcular_beneficio_garantizado()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/cme/status', methods=['GET'])
def omega_cme_status():
    """Estado del Cookie Monster Entity"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        return jsonify({'success': True, **omega.cookie_monster.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/cme/despertar', methods=['POST'])
def omega_cme_despertar():
    """Despertar al Cookie Monster"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        result = omega.cookie_monster.despertar()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/cme/dormir', methods=['POST'])
def omega_cme_dormir():
    """Hibernar al Cookie Monster"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        result = omega.cookie_monster.dormir()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/cme/estrategia', methods=['POST'])
def omega_cme_estrategia():
    """Ejecutar una estrategia del CME"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        data = request.get_json() or {}
        estrategia = data.get('estrategia', 'cookie_synthesis')
        result = omega.cookie_monster.ejecutar_estrategia(estrategia)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/por/status', methods=['GET'])
def omega_por_status():
    """Estado del Proof-of-Resonance"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        return jsonify({'success': True, **omega.proof_of_resonance.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/por/misiones', methods=['GET'])
def omega_por_misiones():
    """Listar tipos de misiones disponibles"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        result = omega.proof_of_resonance.listar_misiones_disponibles()
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/por/generar', methods=['POST'])
def omega_por_generar():
    """Generar una nueva misión"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        data = request.get_json() or {}
        tipo = data.get('tipo', 'SOBERANIA')
        dificultad = data.get('dificultad', 5)
        result = omega.proof_of_resonance.generar_mision(tipo, dificultad)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/por/completar', methods=['POST'])
def omega_por_completar():
    """Completar una misión"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        data = request.get_json() or {}
        mision_id = data.get('mision_id')
        pruebas = data.get('pruebas', {})
        result = omega.proof_of_resonance.completar_mision(mision_id, pruebas)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/bridge/status', methods=['GET'])
def omega_bridge_status():
    """Estado del puente de liquidez"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        omega = get_omega_engine()
        return jsonify({'success': True, **omega.liquidity_bridge.to_dict()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/bridge/tokenizar', methods=['POST'])
def omega_bridge_tokenizar():
    """Tokenizar un activo de IP"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        from decimal import Decimal
        omega = get_omega_engine()
        data = request.get_json() or {}
        asset_id = data.get('asset_id')
        valor_usd = Decimal(str(data.get('valor_usd', 0)))
        result = omega.liquidity_bridge.tokenizar_activo(asset_id, valor_usd)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/omega/bridge/operar', methods=['POST'])
def omega_bridge_operar():
    """Operar FOREX con colateral de IP"""
    try:
        from aeth3r_core.L4_swarm.omega_engine import get_omega_engine
        from decimal import Decimal
        omega = get_omega_engine()
        data = request.get_json() or {}
        paridad = data.get('paridad', 'EUR_USD')
        monto = Decimal(str(data.get('monto_usd', 1000)))
        asset_id = data.get('asset_id')
        result = omega.liquidity_bridge.operar_forex_con_collateral(paridad, monto, asset_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ═══════════════════════════════════════════════════════════════════════════════
# L7 STATE - ESTADO-NACIÓN DIGITAL
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/api/state/status', methods=['GET'])
def state_nation_status():
    """Estado completo del Estado-Nación Digital"""
    try:
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        return jsonify({'success': True, **state.get_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/state/constitution', methods=['GET'])
def state_constitution():
    """Obtener Constitución del Estado Digital"""
    try:
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        return jsonify({'success': True, 'constitution': state.constitution})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/state/hierarchy', methods=['GET'])
def state_hierarchy():
    """Obtener jerarquía fractal Célula→Planeta"""
    try:
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        return jsonify({'success': True, 'hierarchy': state.fractal_hierarchy})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/state/organs', methods=['GET'])
def state_organs():
    """Obtener órganos del Estado"""
    try:
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        return jsonify({'success': True, 'organs': state.organs})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/state/territories', methods=['GET'])
def state_territories():
    """Obtener territorios digitales"""
    try:
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        return jsonify({'success': True, 'territories': state.territories})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/state/citizenship/apply', methods=['POST'])
def apply_citizenship():
    """Solicitar ciudadanía en el Estado Digital"""
    try:
        from aeth3r_core.L7_state.state_nation import get_state_nation, CitizenType
        state = get_state_nation()
        data = request.get_json() or {}
        
        user_data = {
            'has_identity': data.get('has_identity', True),
            'sovereignty_score': data.get('sovereignty_score', 50),
            'value_history': data.get('value_history', ['initial_registration']),
            'ethics_score': data.get('ethics_score', 75),
            'resonance': data.get('resonance', 0.5)
        }
        
        citizen_type_str = data.get('citizen_type', 'human')
        citizen_type = CitizenType.HUMAN
        if citizen_type_str == 'entity':
            citizen_type = CitizenType.ENTITY
        elif citizen_type_str == 'corporate':
            citizen_type = CitizenType.CORPORATE
        elif citizen_type_str == 'collective':
            citizen_type = CitizenType.COLLECTIVE
        
        result = state.apply_for_citizenship(user_data, citizen_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/state/citizen/<citizen_id>', methods=['GET'])
def get_citizen(citizen_id):
    """Obtener datos de un ciudadano"""
    try:
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        citizen = state.get_citizen(citizen_id)
        if citizen:
            return jsonify({'success': True, 'citizen': citizen})
        return jsonify({'success': False, 'error': 'Citizen not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/state/governance/daily', methods=['POST'])
def daily_governance():
    """Ejecutar gobernanza diaria"""
    try:
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        result = state.daily_governance()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ═══════════════════════════════════════════════════════════════════════════════
# VALUE QUESTS - SISTEMA DE MISIONES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/api/quests/status', methods=['GET'])
def quests_status():
    """Estado del sistema de misiones"""
    try:
        from aeth3r_core.L7_state.value_quests import get_quest_board
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        quests = get_quest_board(state)
        return jsonify({'success': True, **quests.get_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quests/available', methods=['GET'])
def quests_available():
    """Obtener misiones disponibles"""
    try:
        from aeth3r_core.L7_state.value_quests import get_quest_board
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        quests = get_quest_board(state)
        return jsonify({'success': True, 'quests': quests.get_available_quests()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quests/accept', methods=['POST'])
def quest_accept():
    """Aceptar una misión"""
    try:
        from aeth3r_core.L7_state.value_quests import get_quest_board
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        quests = get_quest_board(state)
        data = request.get_json() or {}
        citizen_id = data.get('citizen_id')
        quest_index = data.get('quest_index', 0)
        result = quests.accept_quest(citizen_id, quest_index)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quests/complete-objective', methods=['POST'])
def quest_complete_objective():
    """Completar un objetivo de una misión"""
    try:
        from aeth3r_core.L7_state.value_quests import get_quest_board
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        quests = get_quest_board(state)
        data = request.get_json() or {}
        quest_id = data.get('quest_id')
        objective = data.get('objective')
        result = quests.complete_objective(quest_id, objective)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quests/citizen/<citizen_id>', methods=['GET'])
def citizen_quests(citizen_id):
    """Obtener misiones activas de un ciudadano"""
    try:
        from aeth3r_core.L7_state.value_quests import get_quest_board
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        quests = get_quest_board(state)
        active = quests.get_citizen_quests(citizen_id)
        return jsonify({'success': True, 'quests': active})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/quests/regenerate', methods=['POST'])
def quests_regenerate():
    """Regenerar misiones diarias"""
    try:
        from aeth3r_core.L7_state.value_quests import get_quest_board
        from aeth3r_core.L7_state.state_nation import get_state_nation
        state = get_state_nation()
        quests = get_quest_board(state)
        result = quests.regenerate_daily_quests()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ═══════════════════════════════════════════════════════════════════════════════
# UNIVERSAL VALUE BRIDGE - PUENTE DE CONVERSIÓN
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/api/bridge/rates', methods=['GET'])
def bridge_rates():
    """Obtener todas las tasas de conversión"""
    try:
        from aeth3r_core.L7_state.universal_value_bridge import get_value_bridge
        bridge = get_value_bridge()
        return jsonify({'success': True, **bridge.get_conversion_rates()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/bridge/convert', methods=['POST'])
def bridge_convert():
    """Convertir un tipo de valor a otro"""
    try:
        from aeth3r_core.L7_state.universal_value_bridge import get_value_bridge
        bridge = get_value_bridge()
        data = request.get_json() or {}
        from_type = data.get('from_type', 'AIR')
        from_value = data.get('from_value', 1)
        to_type = data.get('to_type', 'USD')
        context = data.get('context', {})
        result = bridge.convert(from_type, from_value, to_type, context)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/bridge/net-worth', methods=['POST'])
def bridge_net_worth():
    """Calcular patrimonio neto personal"""
    try:
        from aeth3r_core.L7_state.universal_value_bridge import get_value_bridge
        bridge = get_value_bridge()
        citizen_data = request.get_json() or {}
        result = bridge.calculate_personal_net_worth(citizen_data)
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/bridge/table', methods=['GET'])
def bridge_table():
    """Obtener tabla de conversión formateada"""
    try:
        from aeth3r_core.L7_state.universal_value_bridge import get_value_bridge
        bridge = get_value_bridge()
        return jsonify({'success': True, 'table': bridge.get_conversion_table_display()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ═══════════════════════════════════════════════════════════════════════════════
# ALPHA LAUNCHER - SECUENCIA DE LANZAMIENTO
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/api/launch/status', methods=['GET'])
def launch_status():
    """Estado del lanzamiento Alpha"""
    try:
        from aeth3r_core.launch.alpha_launcher import get_alpha_launcher
        launcher = get_alpha_launcher()
        return jsonify({'success': True, **launcher.get_launch_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/launch/execute', methods=['POST'])
def launch_execute():
    """Ejecutar secuencia de lanzamiento Alpha 0.0"""
    try:
        from aeth3r_core.launch.alpha_launcher import get_alpha_launcher
        launcher = get_alpha_launcher()
        result = launcher.execute_launch()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/launch/manifesto', methods=['GET'])
def launch_manifesto():
    """Obtener manifiesto de lanzamiento"""
    try:
        from aeth3r_core.launch.alpha_launcher import get_alpha_launcher
        launcher = get_alpha_launcher()
        return jsonify({'success': True, 'manifesto': launcher.get_manifesto()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/living-language/status', methods=['GET'])
def living_language_status():
    try:
        from server.living_language import get_living_language_status
        return jsonify(get_living_language_status())
    except Exception as e:
        return jsonify({
            'initialized': False, 'node_count': 0, 'protocol_count': 0,
            'ecosystem_health': {'diversity': 0, 'coherence': 0, 'resilience': 0, 'emergence': 0},
            'error': str(e)
        })

@app.route('/api/living-language/dialogue', methods=['POST'])
def living_language_dialogue():
    try:
        from server.living_language import run_dialogue
        data = request.get_json() or {}
        result = run_dialogue(
            source=data.get('source', 'SELF'),
            target=data.get('target', 'HERMES'),
            intent=data.get('intent', {}),
            message=data.get('message', '')
        )
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/living-language/initialize', methods=['POST'])
def living_language_initialize():
    try:
        from server.living_language import initialize_ecosystem
        result = initialize_ecosystem()
        return jsonify({'success': True, **result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ═══════════════════════════════════════════════════════════════
# BASE RADIKAL — Traductor entre bases + Memoria Holográfica
# Manifiesto: docs/BASE_RADIKAL.md
# Motor:      aeth3r_core/base_radikal.py
# ═══════════════════════════════════════════════════════════════

@app.route('/api/base-radikal/manifest', methods=['GET'])
def base_radikal_manifest():
    try:
        from aeth3r_core.base_radikal import get_manifest
        return jsonify({'success': True, 'manifest': get_manifest()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/base-radikal/translate', methods=['GET', 'POST'])
def base_radikal_translate():
    try:
        from aeth3r_core.base_radikal import BaseRadikal, BaseRadikalError
        if request.method == 'GET':
            value = request.args.get('value', '')
            from_base = request.args.get('from', '10')
            to_base = request.args.get('to', 'BR-3')
        else:
            data = request.get_json(silent=True) or {}
            value = data.get('value', '')
            from_base = data.get('from', '10')
            to_base = data.get('to', 'BR-3')

        if isinstance(value, str) and value.lstrip('-').isdigit() and str(from_base) == '10':
            value = int(value)

        result = BaseRadikal.translate(value, from_base, to_base)
        return jsonify({'success': True, **result})
    except (BaseRadikalError, ValueError, TypeError, KeyError) as e:
        return jsonify({'success': False, 'error': str(e), 'kind': type(e).__name__}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/base-radikal/encode', methods=['POST'])
def base_radikal_encode_holographic():
    """Fragmenta un valor en n piezas con threshold k (Shamir).
    Retorna `value` siempre como string para preservar enteros >2^53 (límite JS)."""
    try:
        from aeth3r_core.base_radikal import HolographicMemory, BaseRadikalError
        data = request.get_json(silent=True) or {}
        n = int(data.get('n', 5))
        k = int(data.get('k', 3))

        warnings = []
        if k < 2:
            warnings.append("k<2: cualquier fragmento revela el secreto (sin protección).")
        if k > n:
            return jsonify({'success': False, 'error': 'k debe ser <= n'}), 400

        if 'text' in data:
            payload = HolographicMemory.encode_text(str(data['text']), n=n, k=k)
            payload['type'] = 'text'
            payload['mode'] = 'exact'
            payload['warnings'] = warnings
            payload['scheme'] = 'Shamir Secret Sharing k-de-n sobre GF(2^127-1)'
            return jsonify({'success': True, **payload})

        if 'value' not in data:
            return jsonify({'success': False, 'error': 'Falta `value` o `text`'}), 400
        secret = int(data['value'])
        fragments = HolographicMemory.encode(secret, n=n, k=k)
        return jsonify({
            'success': True,
            'type': 'integer',
            'n': n,
            'k': k,
            'fragments': [f.to_dict() for f in fragments],
            'mode': 'exact',
            'warnings': warnings,
            'scheme': 'Shamir Secret Sharing k-de-n sobre GF(2^127-1)',
        })
    except (BaseRadikalError, ValueError, TypeError, KeyError) as e:
        return jsonify({'success': False, 'error': str(e), 'kind': type(e).__name__}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/base-radikal/examples', methods=['GET'])
def base_radikal_examples():
    """Casos canónicos para iniciar el laboratorio Canvas / UI."""
    examples = {
        "translate": [
            {"label": "decimal 42 → BR-3", "value": 42, "from": "10", "to": "BR-3"},
            {"label": "decimal -42 → BR-3", "value": -42, "from": "10", "to": "BR-3"},
            {"label": "decimal 0 → BR-3", "value": 0, "from": "10", "to": "BR-3"},
            {"label": "decimal 7 → BR-φ", "value": 7, "from": "10", "to": "BR-PHI"},
            {"label": "BR-3 '1TT0' → decimal", "value": "1TT0", "from": "BR-3", "to": "10"},
            {"label": "decimal 255 → hex", "value": 255, "from": "10", "to": "16"},
        ],
        "encode_int": [
            {"label": "Shamir 3-de-5 sobre 0xCAFE", "value": 0xCAFE, "n": 5, "k": 3},
            {"label": "Shamir 4-de-7 sobre 1729 (Ramanujan)", "value": 1729, "n": 7, "k": 4},
        ],
        "encode_text": [
            {"label": "frase corta 4-de-7", "text": "AETH3R-OS vive", "n": 7, "k": 4},
        ],
        "axiom": "1=3=∞=0",
        "modes_doc": {
            "exact": "matemáticamente exacto (BR-3, bases enteras 2..36, BR-φ vía reconstrucción algebraica sobre ℤ[φ])",
            "approx": "aproximación numérica con tolerancia explícita",
            "symbolic": "representación simbólica no reducida a entero canónico",
        },
    }
    return jsonify({"success": True, "examples": examples, "mode": "exact", "warnings": []})


@app.route('/api/base-radikal/decode', methods=['POST'])
def base_radikal_decode_holographic():
    """Reconstruye desde >=k fragmentos (entero) o lista de chunks (texto).
    Retorna enteros como string (`value_str`) para no perder precisión en JS."""
    try:
        from aeth3r_core.base_radikal import HolographicMemory, HolographicFragment, BaseRadikalError
        data = request.get_json(silent=True) or {}

        if data.get('type') == 'text':
            chunks = data.get('chunks', [])
            if not chunks:
                return jsonify({'success': False, 'error': 'chunks requerido para tipo text'}), 400
            # Validación pre-decode: cada chunk debe traer ≥k fragmentos
            for c in chunks:
                kk = c['fragments'][0]['k'] if c.get('fragments') else 0
                if len(c.get('fragments', [])) < kk:
                    return jsonify({
                        'success': False,
                        'error': f"chunk {c.get('chunk_index')} tiene {len(c.get('fragments',[]))} fragmentos, requiere >={kk}",
                        'kind': 'InsufficientFragments'
                    }), 400
            text = HolographicMemory.decode_text(chunks)
            return jsonify({
                'success': True, 'type': 'text', 'text': text,
                'mode': 'exact', 'warnings': [],
            })

        fragments_data = data.get('fragments', [])
        if not fragments_data:
            return jsonify({'success': False, 'error': 'fragments requerido'}), 400
        # Validación: ≥k fragmentos
        if fragments_data:
            kk = int(fragments_data[0].get('k', 0))
            if len(fragments_data) < kk:
                return jsonify({
                    'success': False,
                    'error': f"Se requieren ≥{kk} fragmentos, recibidos {len(fragments_data)}",
                    'kind': 'InsufficientFragments'
                }), 400
        fragments = [HolographicFragment.from_dict(f) for f in fragments_data]
        secret = HolographicMemory.decode(fragments)
        return jsonify({
            'success': True,
            'type': 'integer',
            'value': str(secret),
            'value_hex': hex(secret),
            'note': 'value es string para preservar precisión >2^53',
            'mode': 'exact',
            'warnings': [],
        })
    except (BaseRadikalError, ValueError, TypeError, KeyError) as e:
        return jsonify({'success': False, 'error': str(e), 'kind': type(e).__name__}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ═══════════════════════════════════════════════════════════════════════
# FIT-GML + MPQC EXPERIMENTAL LAB
# ═══════════════════════════════════════════════════════════════════════
# Toggle: FEATURE_FIT_GML=false desactiva todos los endpoints (503)
# Envelope: {ok: bool, result: any, warnings: [str], mode: str, kind?: str}

def _fit_gml_enabled() -> bool:
    return os.environ.get('FEATURE_FIT_GML', 'true').lower() not in ('false', '0', 'off', 'no')

def _fit_gml_envelope(result=None, warnings=None, mode='experimental', ok=True, kind=None, status=200):
    payload = {
        'ok': ok,
        'result': result,
        'warnings': warnings or [],
        'mode': mode,
    }
    if kind:
        payload['kind'] = kind
    return jsonify(payload), status

def _fit_gml_disabled_response():
    return _fit_gml_envelope(
        ok=False,
        result=None,
        warnings=['FEATURE_FIT_GML is disabled — set env var to true to enable'],
        mode='disabled',
        kind='DisabledFeature',
        status=503,
    )

_GML_PARSER_SINGLETON = GMLParser()

# Caps anti-DoS para parse-event
_FIT_GML_MAX_SIDES = 32
_FIT_GML_MAX_COORDS = 256
_FIT_GML_MAX_PERIOD = 4096


def _fit_gml_validate_event(event):
    """Valida tamaños del evento entrante para evitar DoS por payloads enormes."""
    if "sides" in event:
        try:
            s = int(event["sides"])
        except (TypeError, ValueError):
            raise ValueError("'sides' must be int")
        if s < 3 or s > _FIT_GML_MAX_SIDES:
            raise ValueError(f"'sides' must be in 3..{_FIT_GML_MAX_SIDES}")
    if "coords" in event:
        c = event["coords"]
        if not isinstance(c, list):
            raise ValueError("'coords' must be list")
        if len(c) > _FIT_GML_MAX_COORDS:
            raise ValueError(f"'coords' length must be <= {_FIT_GML_MAX_COORDS}")
    if "period" in event:
        try:
            p = int(event["period"])
        except (TypeError, ValueError):
            raise ValueError("'period' must be int")
        if p < 1 or p > _FIT_GML_MAX_PERIOD:
            raise ValueError(f"'period' must be in 1..{_FIT_GML_MAX_PERIOD}")


def _fit_gml_400(e):
    return _fit_gml_envelope(ok=False, result=None, warnings=[str(e)],
                             mode='error', kind=type(e).__name__, status=400)


def _fit_gml_500(e):
    # Mensaje sanitizado: no exponer stack traces ni internals al cliente.
    safe_msg = f"internal error ({type(e).__name__})"
    # Log completo para el operador (server-side)
    try:
        app.logger.exception("FIT-GML internal error")
    except Exception:
        pass
    return _fit_gml_envelope(ok=False, result=None, warnings=[safe_msg],
                             mode='error', kind='InternalError', status=500)


def _fit_gml_safe_json(req):
    """Parsea JSON manejando explícitamente HTTPException de Flask como 400."""
    from werkzeug.exceptions import HTTPException, BadRequest
    try:
        data = req.get_json(force=True, silent=False)
        return data or {}
    except HTTPException:
        raise ValueError("body must be valid JSON")


@app.route('/api/fit-gml/fractal-tape', methods=['GET'])
def fit_gml_fractal_tape():
    """Devuelve el snapshot completo de la cinta fractal singleton."""
    if not _fit_gml_enabled():
        return _fit_gml_disabled_response()
    try:
        tape = get_fractal_tape()
        return _fit_gml_envelope(result=tape.to_dict(), mode='fractal_tape_v0.1')
    except Exception as e:
        return _fit_gml_500(e)


@app.route('/api/fit-gml/parse-event', methods=['POST'])
def fit_gml_parse_event():
    """
    Convierte un evento en GMLObject y lo agrega a la cinta fractal.
    Body: {event: {type, ...}, nest_under?: cell_id}
    """
    if not _fit_gml_enabled():
        return _fit_gml_disabled_response()
    try:
        body = _fit_gml_safe_json(request)
        event = body.get('event')
        if not isinstance(event, dict):
            raise ValueError("body must include 'event' as object")
        _fit_gml_validate_event(event)
        gml = _GML_PARSER_SINGLETON.parse_event(event)
        tape = get_fractal_tape()
        nest_under = body.get('nest_under')
        warnings = []
        if nest_under:
            try:
                cell_id = tape.nest(nest_under, {'gml': gml.to_dict(), 'event': event})
            except KeyError:
                warnings.append(f"nest_under not found: {nest_under}, appending as root child")
                cell_id = tape.append({'gml': gml.to_dict(), 'event': event})
        else:
            cell_id = tape.append({'gml': gml.to_dict(), 'event': event})
        merkle = tape.merkle_hash()
        # B1: emit a la arista real (FIT-GML → Event Bus → HLC anchor every N)
        try:
            _packet = NodePacket(
                layer="L7_METAKERNEL",
                source_module="fit_gml.parse_event",
                payload={'cell_id': cell_id, 'merkle': merkle, 'event_type': event.get('type')},
            )
            _event_bus.emit(
                'fit_gml.cell_appended',
                data={'cell_id': cell_id, 'merkle': merkle, 'packet': _packet.to_dict()},
                source='fit_gml.parse_event',
            )
        except Exception:
            warnings.append('event_bus_emit_failed')
        return _fit_gml_envelope(
            result={'gml': gml.to_dict(), 'cell_id': cell_id, 'tape_merkle': merkle},
            warnings=warnings,
            mode='gml_v0.1',
        )
    except (ValueError, TypeError, KeyError) as e:
        return _fit_gml_400(e)
    except Exception as e:
        return _fit_gml_500(e)


@app.route('/api/mpqc/predict', methods=['POST'])
def mpqc_predict():
    """
    Body: {state: [floats], control: [floats]}
    Usa cache MPQCController keyed por (state_dim, control_dim, seed=42).
    """
    if not _fit_gml_enabled():
        return _fit_gml_disabled_response()
    try:
        body = _fit_gml_safe_json(request)
        state = body.get('state')
        control = body.get('control')
        if not isinstance(state, list) or not isinstance(control, list):
            raise ValueError("body must include 'state' and 'control' as numeric lists")
        if len(state) == 0 or len(state) > 64 or len(control) == 0 or len(control) > 64:
            raise ValueError("state and control dims must be in 1..64")
        state = [float(x) for x in state]
        control = [float(x) for x in control]
        ctl = get_mpqc(state_dim=len(state), control_dim=len(control), seed=42)
        next_state = ctl.predict_next_state(state, control)
        return _fit_gml_envelope(
            result={
                'next_state': next_state,
                'controller': ctl.to_dict(),
            },
            mode=ctl.MODE,
        )
    except (ValueError, TypeError, KeyError) as e:
        return _fit_gml_400(e)
    except Exception as e:
        return _fit_gml_500(e)


@app.route('/api/mpqc/optimize', methods=['POST'])
def mpqc_optimize():
    """
    Body: {state: [floats], target: [floats], horizon?: int, candidates_per_step?: int}
    Búsqueda greedy determinística con seed fija. Recomendación, no autoridad.
    """
    if not _fit_gml_enabled():
        return _fit_gml_disabled_response()
    try:
        body = _fit_gml_safe_json(request)
        state = body.get('state')
        target = body.get('target')
        if not isinstance(state, list) or not isinstance(target, list):
            raise ValueError("body must include 'state' and 'target' as numeric lists")
        if len(state) != len(target):
            raise ValueError(f"state and target must have same dim ({len(state)} vs {len(target)})")
        if len(state) == 0 or len(state) > 64:
            raise ValueError("state dim must be in 1..64")
        state = [float(x) for x in state]
        target = [float(x) for x in target]
        horizon = int(body.get('horizon', 5))
        candidates = int(body.get('candidates_per_step', 16))
        if horizon <= 0 or horizon > 100:
            raise ValueError("horizon must be in 1..100")
        if candidates <= 0 or candidates > 512:
            raise ValueError("candidates_per_step must be in 1..512")
        # control_dim por convención = max(1, state_dim // 2)
        cdim = max(1, len(state) // 2)
        ctl = get_mpqc(state_dim=len(state), control_dim=cdim, seed=42)
        out = ctl.optimize_control(state, target, horizon=horizon, candidates_per_step=candidates)
        # B2: arista real MPQC → Hermes ranking (recomendación, no autoridad).
        warns = list(out.get('warnings', []))
        hermes_node_id = None
        try:
            hermes_node_id = _record_mpqc_recommendation_in_hermes(
                final_cost=float(out['final_cost']),
                horizon=int(out['horizon']),
                state_dim=len(state),
            )
        except Exception:
            warns.append('hermes_wiring_failed')
        return _fit_gml_envelope(
            result={
                'controls': out['controls'],
                'trajectory': out['trajectory'],
                'final_state': out['final_state'],
                'final_cost': out['final_cost'],
                'horizon': out['horizon'],
                'controller': ctl.to_dict(),
                'recommendation_for_hermes': True,
                'authority': False,
                'hermes_node_id': hermes_node_id,
            },
            warnings=warns,
            mode=out['mode'],
        )
    except (ValueError, TypeError, KeyError) as e:
        return _fit_gml_400(e)
    except Exception as e:
        return _fit_gml_500(e)


_HERMES_REC_LOCK = __import__('threading').Lock()
_HERMES_REC_STATE = {'count_window': 0, 'window_start': 0.0}
_HERMES_REC_MAX_NODES = 256          # cap absoluto de nodos type=recommendation
_HERMES_REC_MAX_PER_MIN = 30         # rate limit naive por proceso (todas las fuentes)
_HERMES_REC_MAX_PAYLOAD_BYTES = 8192 # límite del campo payload arbitrario
# Cola FIFO real de inserción: orden de creación, NO orden alfabético de node_id.
# Cuando alcanza _HERMES_REC_MAX_NODES, evictamos popleft() (el más viejo de verdad).
_HERMES_REC_QUEUE: "__import__('collections').deque[str]" = __import__('collections').deque(maxlen=_HERMES_REC_MAX_NODES * 2)


def _register_recommendation_unified(
    *, source: str, final_cost: float, horizon: int, state_dim: int, payload_extra=None
) -> str:
    """
    Helper único para crear un nodo HERMES type='recommendation'.

    Entrada única para AMBOS call sites (mpqc.optimize interno + endpoint externo
    /api/hermes/recommendation). Garantiza:
      - cap absoluto de _HERMES_REC_MAX_NODES (FIFO real con deque)
      - id con time.time_ns() (nanosegundos, anti-colisión bajo concurrencia)
      - bloque atómico (eviction + register + queue.append) bajo _HERMES_REC_LOCK
      - emisión NodePacket al Event Bus para trazabilidad (fuera del lock)
    """
    from server.hermes_engine import hermes_engine
    import time as _t
    eff = max(0.0, min(1.0, 1.0 / (1.0 + max(0.0, float(final_cost)))))
    rel = max(0.0, min(1.0, float(horizon) / 100.0))
    safe_source = str(source)[:64]
    # Bloque atómico: eviction + register + queue.append todo bajo el mismo lock
    # para que el cap absoluto se mantenga incluso bajo concurrencia.
    with _HERMES_REC_LOCK:
        live_count = sum(1 for nid in _HERMES_REC_QUEUE if nid in hermes_engine.nodes)
        while live_count >= _HERMES_REC_MAX_NODES and _HERMES_REC_QUEUE:
            oldest = _HERMES_REC_QUEUE.popleft()
            if hermes_engine.nodes.pop(oldest, None) is not None:
                live_count -= 1
        node_id = f"rec_{safe_source}_{_t.time_ns()}"
        hermes_engine.register_node(node_id, "recommendation", connections=["dispatcher_node"])
        hermes_engine.nodes[node_id].update_metrics(efficiency=eff, degree=rel)
        _HERMES_REC_QUEUE.append(node_id)
    # Emitir al bus FUERA del lock para no bloquear suscriptores lentos
    try:
        pkt_payload = {
            'node_id': node_id, 'final_cost': final_cost,
            'horizon': horizon, 'state_dim': state_dim,
        }
        if payload_extra is not None:
            pkt_payload['extra'] = payload_extra
        pkt = NodePacket(
            layer="L4_STATE",
            source_module=f"recommendation.{safe_source}",
            payload=pkt_payload,
        )
        _event_bus.emit(
            'hermes.recommendation_received',
            data={'node_id': node_id, 'packet': pkt.to_dict(), 'authority': False},
            source=f'recommendation.{safe_source}',
        )
    except Exception:
        pass
    return node_id


def _record_mpqc_recommendation_in_hermes(final_cost: float, horizon: int, state_dim: int) -> str:
    """
    Helper para mpqc.optimize. Delega al registro unificado para que también
    quede sujeto al cap absoluto y al FIFO compartido (no es un bypass).
    """
    return _register_recommendation_unified(
        source="mpqc", final_cost=final_cost, horizon=horizon, state_dim=state_dim,
    )


@app.route('/api/hermes/recommendation', methods=['POST'])
def hermes_recommendation():
    """
    Recibe una recomendación externa para HERMES (NUNCA autoridad).

    Body: {source: str, final_cost: float, horizon?: int, state_dim?: int, payload?: object}
    Hardening:
      - rate limit naive: max 30 req/min agregadas por proceso (anti-DoS)
      - cap de nodos type=recommendation: max 256, evicta el más viejo (FIFO)
      - límite de payload extra: 8KB
      - bounds: final_cost>=0, 0<horizon<=1000, len(source)<=64
    """
    try:
        # Rate limit
        import time as _t
        import json as _json
        with _HERMES_REC_LOCK:
            now = _t.time()
            if now - _HERMES_REC_STATE['window_start'] > 60:
                _HERMES_REC_STATE['window_start'] = now
                _HERMES_REC_STATE['count_window'] = 0
            _HERMES_REC_STATE['count_window'] += 1
            if _HERMES_REC_STATE['count_window'] > _HERMES_REC_MAX_PER_MIN:
                return jsonify({'success': False, 'error': 'rate_limited'}), 429

        data = request.get_json() or {}
        source = str(data.get('source', 'external'))[:64]
        final_cost = float(data.get('final_cost', 1.0))
        horizon = int(data.get('horizon', 1))
        state_dim = int(data.get('state_dim', 1))
        extra = data.get('payload', {})
        # Cap payload size para no inflar memoria del Event Bus
        try:
            if len(_json.dumps(extra)) > _HERMES_REC_MAX_PAYLOAD_BYTES:
                return jsonify({'success': False, 'error': 'payload_too_large'}), 413
        except (TypeError, ValueError):
            return jsonify({'success': False, 'error': 'payload_not_json_serializable'}), 400
        if final_cost < 0 or horizon <= 0 or horizon > 1000:
            return jsonify({'success': False, 'error': 'invalid bounds'}), 400
        from server.hermes_engine import get_value_ranking
        # Delega al helper unificado (cap+FIFO+lock atómico+emit), evitando bypass.
        node_id = _register_recommendation_unified(
            source=source, final_cost=final_cost, horizon=horizon,
            state_dim=state_dim, payload_extra=extra,
        )
        ranking = get_value_ranking()
        # Encontrar el rank de este nodo
        rank_pos = next((i + 1 for i, r in enumerate(ranking) if r['node'] == node_id), None)
        return jsonify({
            'success': True,
            'node_id': node_id,
            'authority': False,
            'rank_position': rank_pos,
            'total_nodes': len(ranking),
        })
    except (ValueError, TypeError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        # Sanitizado: no leak de stacktrace ni args de excepción al cliente.
        app.logger.exception('hermes_recommendation 500: %s', type(e).__name__)
        return jsonify({'success': False, 'error': 'internal_error', 'kind': type(e).__name__}), 500


@app.route('/api/fit-gml/audit-status', methods=['GET'])
def fit_gml_audit_status_endpoint():
    """Snapshot del bridge FIT-GML → HLC: cuántos appends, anchors, último estado."""
    try:
        return jsonify({'success': True, 'audit': _fit_gml_audit_status()})
    except (ValueError, TypeError, KeyError) as e:
        return _fit_gml_400(e)
    except Exception as e:
        return _fit_gml_500(e)


okult_net = OkultSocket(socketio)


@app.route('/api/okult/health', methods=['GET'])
def okult_health():
    """Estado global del módulo OkultSocket (Fase 1, capa de resiliencia AØ)."""
    try:
        return jsonify({'success': True, 'metrics': okult_net.get_global_metrics()})
    except Exception as e:
        return jsonify({'success': False, 'error': type(e).__name__}), 500


@app.route('/api/okult/metrics/<sid>', methods=['GET'])
def okult_sid_metrics(sid):
    """Métricas por sid: state, buffer_len, dropped_events, latent_charge."""
    try:
        return jsonify({'success': True, 'metrics': okult_net.get_sid_metrics(sid)})
    except Exception as e:
        return jsonify({'success': False, 'error': type(e).__name__}), 500


# ─── Camino C: TriadicDispatcher ↔ RadikalState (Fase 2, opt-in) ──────────
RADIKAL_PROJECTION_ENABLED = os.environ.get('RADIKAL_PROJECTION_ENABLED', '0') == '1'
try:
    RADIKAL_PROJECTION_UMBRAL = float(os.environ.get('RADIKAL_PROJECTION_UMBRAL', '2.0'))
    if RADIKAL_PROJECTION_UMBRAL <= 0:
        raise ValueError("RADIKAL_PROJECTION_UMBRAL debe ser >0")
except (ValueError, TypeError):
    RADIKAL_PROJECTION_UMBRAL = 2.0

_radikal_state_global = None


def _make_colapso_okult_broadcast(okult):
    """Fábrica del callback de colapso (Fase 3, cierre del anillo).

    Devuelve una función que, recibida en `attach_radikal_state(callback=...)`,
    difunde el evento de colapso a la red OkultSocket: emite `colapso_inminente`
    a cada sid conocido vía `emit_vital`, lo que significa entrega directa a los
    conectados ('1') y bufferizado para los latentes ('0_okult'). Si el okult
    está deshabilitado o no hay sids, no emite nada. Errores en la emisión NO
    propagan al dispatch (blindaje delegado al try/except del dispatcher).
    """
    def _broadcast(evento):
        if okult is None or not getattr(okult, 'enabled', False):
            return
        payload = {
            "kind": evento.get("kind"),
            "torsion": evento.get("torsion"),
            "umbral": evento.get("umbral"),
            "coherencia": evento.get("coherencia"),
            "packet_id": evento.get("packet_id"),
            "phase": evento.get("phase"),
            "polarity": evento.get("polarity"),
            "timestamp": evento.get("timestamp"),
        }
        for sid in okult.list_sids():
            try:
                okult.emit_vital(sid, "colapso_inminente", payload)
            except Exception as emit_exc:
                # Una emisión rota a un sid no aborta el broadcast a los demás,
                # pero SI queda registrada en el event_log del dispatcher para
                # que el fallo no sea invisible (regla de oro: blindaje protege
                # continuidad, no observabilidad).
                try:
                    from datetime import datetime as _dt
                    from server.ontological_core import get_triadic_dispatcher as _gtd
                    _gtd().event_log.append({
                        "kind": "colapso_broadcast_error",
                        "sid": sid,
                        "error_class": emit_exc.__class__.__name__,
                        "error_message": str(emit_exc),
                        "timestamp": _dt.now().isoformat(),
                    })
                except Exception:
                    # Si ni siquiera podemos loggear, seguimos al siguiente sid
                    pass
                continue
    return _broadcast


def init_radikal_projection(enabled: bool | None = None,
                            umbral: float | None = None,
                            etiqueta: str = "global",
                            okult=None):
    """Wiring opt-in del camino C en runtime.

    Crea un RadikalState global y lo attachea al singleton del TriadicDispatcher,
    de modo que cada dispatch deja huella algebraica auditable. Errores en
    proyección o wrapper NUNCA rompen el dispatch (blindaje en
    `TriadicDispatcher.dispatch`); aquí solo se cablea.

    Si `okult` es una instancia OkultSocket habilitada (Fase 3, cierre del
    anillo), también se registra un callback de colapso que difunde el evento
    `colapso_inminente` a todos los sids conocidos vía `emit_vital`. Si el okult
    es None o está deshabilitado, NO se registra callback (el camino C funciona
    igual de forma independiente).

    Idempotente: llamadas repetidas no duplican wiring. Devuelve el
    RadikalState atacheado (o None si flag OFF).
    """
    global _radikal_state_global
    enabled = RADIKAL_PROJECTION_ENABLED if enabled is None else enabled
    umbral = RADIKAL_PROJECTION_UMBRAL if umbral is None else umbral
    if not enabled:
        return None
    if _radikal_state_global is not None:
        return _radikal_state_global
    from aeth3r_core.radikal_algebra import Radikal
    from aeth3r_core.radikal_state import RadikalState
    from server.ontological_core import get_triadic_dispatcher
    # Estado inicial NO-vacío (Radikal(1,0,0,0) = ONE) para que la primera
    # transición ya registre torsión real, no quede en bootstrap silencioso.
    rs = RadikalState(state=Radikal(1.0, 0.0, 0.0, 0.0), etiqueta=etiqueta)
    callback = None
    if okult is not None and getattr(okult, 'enabled', False):
        callback = _make_colapso_okult_broadcast(okult)
    get_triadic_dispatcher().attach_radikal_state(rs, umbral=umbral, callback=callback)
    _radikal_state_global = rs
    return rs


def get_radikal_state_global():
    """Accesor al RadikalState global (None si flag OFF o no inicializado)."""
    return _radikal_state_global


@app.route('/api/radikal/health', methods=['GET'])
def radikal_health():
    """Estado del wiring camino C: flag, attached, umbral, snapshot del state."""
    rs = _radikal_state_global
    payload = {
        'enabled': RADIKAL_PROJECTION_ENABLED,
        'attached': rs is not None,
        'umbral': RADIKAL_PROJECTION_UMBRAL,
    }
    if rs is not None:
        try:
            s = rs.state
            payload.update({
                'etiqueta': rs.etiqueta,
                'state': {'a': s.a, 'b': s.b, 'c': s.c, 'd': s.d},
                'hist_len': len(rs.historial_torsion),
                'max_history': rs.max_history,
                'coherencia': rs.coherencia(),
                'last_torsion': rs.historial_torsion[-1] if rs.historial_torsion else None,
                'colapso_inminente': rs.colapso_inminente(RADIKAL_PROJECTION_UMBRAL),
            })
        except Exception as e:
            payload['error'] = type(e).__name__
    return jsonify({'success': True, 'metrics': payload})


@app.route('/api/radikal/coherence', methods=['GET'])
def radikal_coherence():
    """Endpoint liviano para polling: coherencia + última torsión + colapso."""
    rs = _radikal_state_global
    if rs is None:
        return jsonify({'success': True, 'metrics': {
            'attached': False, 'coherencia': None,
            'hist_len': 0, 'last_torsion': None, 'colapso_inminente': False,
        }})
    try:
        return jsonify({'success': True, 'metrics': {
            'attached': True,
            'coherencia': rs.coherencia(),
            'hist_len': len(rs.historial_torsion),
            'last_torsion': rs.historial_torsion[-1] if rs.historial_torsion else None,
            'torsion_media': rs.torsion_media(),
            'colapso_inminente': rs.colapso_inminente(RADIKAL_PROJECTION_UMBRAL),
        }})
    except Exception as e:
        return jsonify({'success': False, 'error': type(e).__name__}), 500


if __name__ == '__main__':
    if OKULT_SOCKET_ENABLED:
        okult_net.start()
        print(f"[OKULT] Iniciado. enabled={OKULT_SOCKET_ENABLED}")
    init_socketio(socketio, okult=okult_net if OKULT_SOCKET_ENABLED else None)
    if RADIKAL_PROJECTION_ENABLED:
        # Si OkultSocket también está activo, pasamos la instancia para que el
        # callback de colapso difunda 'colapso_inminente' por la red (Fase 3,
        # cierre del anillo). Si no, camino C funciona solo, sin broadcast.
        _okult_for_radikal = okult_net if OKULT_SOCKET_ENABLED else None
        rs_attached = init_radikal_projection(okult=_okult_for_radikal)
        ring_closed = _okult_for_radikal is not None
        print(f"[RADIKAL] Camino C activo. umbral={RADIKAL_PROJECTION_UMBRAL} "
              f"etiqueta={rs_attached.etiqueta if rs_attached else None} "
              f"ring_closed={ring_closed}")
    print("""
╔══════════════════════════════════════════════════════════╗
║  SISTEMA_GPT v2.0 - Arquitectura Ternaria Full-Stack   ║
║  Agente: NUCLEO_DETERMINISTA                             ║
║  Memoria: SQLite Ternaria                                ║
║  Economía: FRACTAL L4_SWARM ACTIVO                       ║
║  QM ENGINE: Motor de Ingresos Cuánticos ACTIVO           ║
║  QUANTUM MARKET: IP Trading System ACTIVO                ║
║  OMEGA v7.0: Estado-Nación Digital ACTIVO                ║
║  ÆTHER ECOSYSTEM: Osciladores Acoplados ACTIVO           ║
║  DATAKAI: Gestor Soberanía Informacional ACTIVO          ║
║  BNX LOGIC: Motor Ternario Base-N ACTIVO                 ║
║  TIME CRYSTAL: Cristales Temporales 5:7:3:11 ACTIVO      ║
║  OFICINAS: WIPO/USPTO/EUIPO/EPO/IPI ACTIVO               ║
║  Puerto: 5001 (proxied via Node/Express en 5000)        ║
║  WebSocket: ACTIVO (SocketIO)                            ║
║  Protocolo Soberanía: v3.0 ACTIVO                        ║
╚══════════════════════════════════════════════════════════╝
    """)
    socketio.run(app, debug=False, host='0.0.0.0', port=5001, use_reloader=False, allow_unsafe_werkzeug=True)
