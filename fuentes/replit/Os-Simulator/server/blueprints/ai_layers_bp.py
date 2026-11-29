"""
Blueprint: AI Layers — Binding L0-L7 ↔ Agentic AI Levels
Protocolo de vinculación entre capas ontológicas y niveles de consciencia IA.
"""
from flask import Blueprint, request, jsonify
import time

bp = Blueprint('ai_layers', __name__)


@bp.route('/api/ai-layers/map', methods=['GET'])
def ai_layers_map():
    try:
        from server.ai_layer_registry import get_full_map, get_consciousness_score
        return jsonify({
            'success': True,
            'map': get_full_map(),
            'consciousness_score': get_consciousness_score(),
            'protocol': 'L0-L7_AGENTIC_AI_v1.0',
            'principle': '1=3=∞=0',
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/ai-layers/status', methods=['GET'])
def ai_layers_status():
    try:
        from server.ai_layer_registry import get_system_status
        return jsonify({'success': True, **get_system_status()})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/ai-layers/<layer_key>/invoke', methods=['POST'])
def invoke_layer_agent(layer_key):
    try:
        from server.ai_layer_registry import (
            LAYER_AI_BINDING, AI_LEVELS, mark_layer_active, mark_layer_idle
        )
        data = request.get_json(silent=True) or {}
        prompt = data.get('prompt', '')
        context = data.get('context', {})

        layer_key_upper = layer_key.upper()
        if layer_key_upper not in LAYER_AI_BINDING:
            return jsonify({'success': False, 'error': f'Capa {layer_key} no existe'}), 404

        binding = LAYER_AI_BINDING[layer_key_upper]
        ai_lvl = binding['ai_level']
        ai_info = AI_LEVELS[ai_lvl]

        if ai_lvl == 0:
            return jsonify({
                'success': True,
                'layer': layer_key_upper,
                'ai_level': 0,
                'ai_name': 'REACTIVE',
                'response': '[L0:ASSETS] Entrada pasiva recibida. Sin procesamiento IA.',
                'model_used': None,
                'latency_ms': 0,
                'ternary_state': 0,
            })

        mark_layer_active(layer_key_upper, f"Invocando con prompt: {prompt[:60]}")

        system_prompt = binding.get('system_prompt', '')
        model_id = ai_info.get('model_id')
        agent_name = binding.get('agent_name', f'AGENT-{layer_key_upper}')

        t0 = time.time()

        if model_id == 'self_network':
            from server.self_network_live import get_self_network
            net = get_self_network()
            status = net.get_status()
            response_text = (
                f"[L7:METAKERNEL] Identidad SELF activa. "
                f"Red con {status.get('peer_count', 0)} peers. "
                f"Consciencia: {status.get('network_health', {}).get('avg_trust', 0):.3f}. "
                f"Principio: 1=3=∞=0 | Prompt recibido: {prompt[:80]}"
            )
        elif model_id == 'genesis_gateway':
            response_text = (
                f"[L6:BACKEND / GENESIS-LM] Orquestando. "
                f"Cuadrantes disponibles: ORDEN·BIOÉTIKO·VECTOR·KHA0Z. "
                f"Lógica ternaria activa. Prompt: {prompt[:80]}"
            )
        elif model_id == 'all':
            response_text = (
                f"[L5:API / MULTI-AGENT] NodePacket en tránsito. "
                f"Coordinando 4 agentes. Consenso ternario en proceso. "
                f"Prompt fragmentado hacia cuadrantes. Input: {prompt[:60]}"
            )
        else:
            try:
                import requests as req_lib
                genesis_payload = {
                    'provider': model_id,
                    'message': prompt,
                    'systemPrompt': system_prompt,
                    'maxTokens': 300,
                    'temperature': 0.7,
                    'stream': False,
                }
                r = req_lib.post(
                    'http://localhost:5000/api/genesis/chat',
                    json=genesis_payload,
                    timeout=15,
                    stream=True
                )
                chunks = []
                for line in r.iter_lines():
                    if line and line.startswith(b'data: '):
                        import json
                        try:
                            chunk_data = json.loads(line[6:])
                            if chunk_data.get('content'):
                                chunks.append(chunk_data['content'])
                            if chunk_data.get('done'):
                                break
                        except Exception:
                            pass
                response_text = ''.join(chunks) or f"[{layer_key_upper}] Respuesta recibida."
            except Exception as e:
                response_text = f"[{layer_key_upper}:{agent_name}] Agente {ai_info['name']} invocado. Procesando con {model_id}. ({str(e)[:60]})"

        latency = int((time.time() - t0) * 1000)
        mark_layer_active(layer_key_upper, response_text[:120])

        import random
        ternary = binding.get('ternary_polarity', 0)

        return jsonify({
            'success': True,
            'layer': layer_key_upper,
            'layer_name': binding['layer_name'],
            'agent_name': agent_name,
            'ai_level': ai_lvl,
            'ai_name': ai_info['name'],
            'quadrant': ai_info['quadrant'],
            'model_id': model_id,
            'response': response_text,
            'latency_ms': latency,
            'ternary_state': ternary,
            'timestamp': time.time(),
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/ai-layers/cascade', methods=['POST'])
def cascade_query():
    """Ejecuta una consulta en cascada desde L0 hasta L7, acumulando contexto."""
    try:
        from server.ai_layer_registry import LAYER_AI_BINDING, AI_LEVELS, mark_layer_active
        data = request.get_json(silent=True) or {}
        prompt = data.get('prompt', 'Estado del sistema')
        layers_to_process = data.get('layers', ['L1', 'L3', 'L4', 'L7'])

        results = []
        accumulated_context = prompt

        for layer_key in layers_to_process:
            lk = layer_key.upper()
            if lk not in LAYER_AI_BINDING:
                continue
            binding = LAYER_AI_BINDING[lk]
            ai_lvl = binding['ai_level']
            ai_info = AI_LEVELS[ai_lvl]
            agent_name = binding.get('agent_name', lk)
            model_id = ai_info.get('model_id')

            if ai_lvl == 0:
                result_text = '[L0] Sensor pasivo. Sin procesamiento.'
            elif model_id in ('self_network', 'genesis_gateway', 'all'):
                result_text = (
                    f"[{lk}:{agent_name}] Nivel {ai_info['name']} activo. "
                    f"Procesando contexto acumulado ({len(accumulated_context)} chars)."
                )
            else:
                result_text = (
                    f"[{lk}:{agent_name}] {ai_info['name']} ({model_id}) "
                    f"procesa: {accumulated_context[:100]}"
                )

            mark_layer_active(lk, result_text[:120])
            accumulated_context = f"{result_text} | {accumulated_context}"[:500]

            results.append({
                'layer': lk,
                'layer_name': binding['layer_name'],
                'ai_level': ai_lvl,
                'ai_name': ai_info['name'],
                'agent_name': agent_name,
                'quadrant': ai_info['quadrant'],
                'response': result_text,
                'context_size': len(accumulated_context),
            })

        return jsonify({
            'success': True,
            'cascade_results': results,
            'final_context': accumulated_context[:500],
            'layers_processed': len(results),
            'principle': '1=3=∞=0',
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@bp.route('/api/ai-layers/reset-activity', methods=['POST'])
def reset_activity():
    try:
        from server.ai_layer_registry import _layer_activity
        for k in _layer_activity:
            _layer_activity[k]['active'] = False
        return jsonify({'success': True, 'message': 'Actividad reiniciada'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
