"""
ÆTHER-OS Module Registry — Phantom Module Bridge
==================================================
Connects all aeth3r_core modules to the runtime,
providing a unified status/introspection layer and
event bus integration for the ontological architecture.

Layers:
  L0: Physical (hardware_abstraction, binary_seed, device_mapper)
  L1: Kernel (ternary_core)
  L2: Language (glyph_engine, human_bridge)
  L3: Ontology (ethics_core)
  L4: Swarm (swarm_genesis) — already partially connected
  L5: Akasha (akashic_chain, bloque_akashico)
  L6: Singularity (singularity_portal)
  L7: State (state_nation) — already connected
  
  Autopoiesis: flow_controller, lifecycle
  Cross-cutting: constitution_validator, harmonik_key, topology/*
"""

import time
import traceback
from typing import Dict, Any, List, Optional


_MODULE_CACHE: Dict[str, Any] = {}
_MODULE_STATUS: Dict[str, Dict] = {}


MODULE_MANIFEST = {
    'autopoiesis.flow_controller': {
        'path': 'aeth3r_core.autopoiesis.flow_controller',
        'class': 'FlowController',
        'layer': 'AUTOPOIESIS',
        'description': 'Controlador de flujos autopoiéticos (DREAM/DEATH/EXPANSION/IDLE/GENESIS)',
        'critical': True,
    },
    'autopoiesis.lifecycle': {
        'path': 'aeth3r_core.autopoiesis.lifecycle',
        'class': None,
        'layer': 'AUTOPOIESIS',
        'description': 'Ciclo de vida autopoiético',
        'critical': False,
    },
    'L0.hardware_abstraction': {
        'path': 'aeth3r_core.L0_physical.hardware_abstraction',
        'class': None,
        'layer': 'L0_PHYSICAL',
        'description': 'Abstracción de hardware — capa física',
        'critical': False,
    },
    'L0.binary_seed': {
        'path': 'aeth3r_core.L0_physical.binary_seed',
        'class': None,
        'layer': 'L0_PHYSICAL',
        'description': 'Semilla binaria — bootstrap desde ceros y unos',
        'critical': False,
    },
    'L0.device_mapper': {
        'path': 'aeth3r_core.L0_physical.device_mapper',
        'class': None,
        'layer': 'L0_PHYSICAL',
        'description': 'Mapeador de dispositivos físicos',
        'critical': False,
    },
    'L1.ternary_core': {
        'path': 'aeth3r_core.L1_kernel.ternary_core',
        'class': 'TernaryCore',
        'layer': 'L1_KERNEL',
        'description': 'Núcleo de lógica ternaria CVO (Caos-Vector-Orden)',
        'critical': True,
    },
    'L2.glyph_engine': {
        'path': 'aeth3r_core.L2_language.glyph_engine',
        'class': None,
        'layer': 'L2_LANGUAGE',
        'description': 'Motor de glifos — lenguaje simbólico visual',
        'critical': False,
    },
    'L2.human_bridge': {
        'path': 'aeth3r_core.L2_language.human_bridge',
        'class': None,
        'layer': 'L2_LANGUAGE',
        'description': 'Puente humano — traducción ontológica ↔ lenguaje natural',
        'critical': False,
    },
    'L3.ethics_core': {
        'path': 'aeth3r_core.L3_ontology.ethics_core',
        'class': 'EthicsCore',
        'layer': 'L3_ONTOLOGY',
        'description': 'Árbol semiótico de decisión ética con consentimiento colapsante',
        'critical': True,
    },
    'L4.swarm_genesis': {
        'path': 'aeth3r_core.L4_swarm.swarm_genesis',
        'class': None,
        'layer': 'L4_SWARM',
        'description': 'Generador de enjambres — inteligencia colectiva',
        'critical': False,
    },
    'L5.akashic_chain': {
        'path': 'aeth3r_core.L5_akasha.akashic_chain',
        'class': None,
        'layer': 'L5_AKASHA',
        'description': 'Cadena akáshica — blockchain ontológico',
        'critical': False,
    },
    'L5.bloque_akashico': {
        'path': 'aeth3r_core.L5_akasha.bloque_akashico',
        'class': None,
        'layer': 'L5_AKASHA',
        'description': 'Bloque akáshico — unidad de registro inmutable',
        'critical': False,
    },
    'L6.singularity_portal': {
        'path': 'aeth3r_core.L6_singularity.singularity_portal',
        'class': 'SingularityPortal',
        'layer': 'L6_SINGULARITY',
        'description': 'Portal de singularidad — predicción cuántica y expansión dimensional',
        'critical': True,
    },
    'constitution_validator': {
        'path': 'aeth3r_core.constitution_validator',
        'class': 'ConstitutionValidator',
        'layer': 'CROSS_CUTTING',
        'description': 'Validador de axiomas constitucionales del Manifiesto ÆTH3R',
        'critical': True,
    },
    'harmonik_key': {
        'path': 'aeth3r_core.harmonik_key',
        'class': None,
        'layer': 'CROSS_CUTTING',
        'description': 'Clave harmónica — firma dimensional del sistema',
        'critical': False,
    },
    'network.universal_node': {
        'path': 'aeth3r_core.network.universal_node',
        'class': None,
        'layer': 'NETWORK',
        'description': 'Nodo universal — protocolo de red P2P soberano',
        'critical': False,
    },
    'topology.symbolic_geometry': {
        'path': 'aeth3r_core.topology.symbolic_geometry',
        'class': None,
        'layer': 'TOPOLOGY',
        'description': 'Geometría simbólica — topología ontológica',
        'critical': False,
    },
    'topology.b2_grid': {
        'path': 'aeth3r_core.topology.b2_grid',
        'class': None,
        'layer': 'TOPOLOGY',
        'description': 'Grid binario base-2',
        'critical': False,
    },
    'topology.b3_genesis': {
        'path': 'aeth3r_core.topology.b3_genesis',
        'class': None,
        'layer': 'TOPOLOGY',
        'description': 'Genesis ternaria base-3',
        'critical': False,
    },
}


def _try_import(module_path: str, class_name: str = None):
    try:
        import importlib
        mod = importlib.import_module(module_path)
        if class_name:
            cls = getattr(mod, class_name, None)
            if cls:
                return cls()
        return mod
    except Exception as e:
        return None


def initialize_modules() -> Dict[str, bool]:
    results = {}
    for name, info in MODULE_MANIFEST.items():
        try:
            obj = _try_import(info['path'], info.get('class'))
            if obj is not None:
                _MODULE_CACHE[name] = obj
                _MODULE_STATUS[name] = {
                    'loaded': True,
                    'layer': info['layer'],
                    'critical': info['critical'],
                    'timestamp': time.time(),
                    'error': None,
                }
                results[name] = True
            else:
                _MODULE_STATUS[name] = {
                    'loaded': False,
                    'layer': info['layer'],
                    'critical': info['critical'],
                    'timestamp': time.time(),
                    'error': 'Import returned None',
                }
                results[name] = False
        except Exception as e:
            _MODULE_STATUS[name] = {
                'loaded': False,
                'layer': info['layer'],
                'critical': info['critical'],
                'timestamp': time.time(),
                'error': str(e),
            }
            results[name] = False
    
    loaded = sum(1 for v in results.values() if v)
    total = len(results)
    print(f"[MODULE_REGISTRY] Initialized: {loaded}/{total} modules loaded")
    return results


def get_module(name: str):
    if name not in _MODULE_CACHE:
        info = MODULE_MANIFEST.get(name)
        if info:
            obj = _try_import(info['path'], info.get('class'))
            if obj:
                _MODULE_CACHE[name] = obj
    return _MODULE_CACHE.get(name)


def get_flow_controller():
    return get_module('autopoiesis.flow_controller')


def get_ternary_core():
    return get_module('L1.ternary_core')


def get_ethics_core():
    return get_module('L3.ethics_core')


def get_singularity_portal():
    return get_module('L6.singularity_portal')


def get_constitution_validator():
    return get_module('constitution_validator')


def get_registry_status() -> Dict[str, Any]:
    loaded = sum(1 for s in _MODULE_STATUS.values() if s.get('loaded'))
    total = len(MODULE_MANIFEST)
    
    by_layer = {}
    for name, info in MODULE_MANIFEST.items():
        layer = info['layer']
        if layer not in by_layer:
            by_layer[layer] = {'total': 0, 'loaded': 0, 'modules': []}
        by_layer[layer]['total'] += 1
        status = _MODULE_STATUS.get(name, {})
        if status.get('loaded'):
            by_layer[layer]['loaded'] += 1
        by_layer[layer]['modules'].append({
            'name': name,
            'loaded': status.get('loaded', False),
            'critical': info['critical'],
            'description': info['description'],
            'error': status.get('error'),
        })
    
    return {
        'total_modules': total,
        'loaded_modules': loaded,
        'coverage': round(loaded / total * 100, 1) if total > 0 else 0,
        'layers': by_layer,
        'critical_missing': [
            name for name, info in MODULE_MANIFEST.items()
            if info['critical'] and not _MODULE_STATUS.get(name, {}).get('loaded', False)
        ],
    }


def get_module_snapshot(name: str) -> Optional[Dict]:
    mod = get_module(name)
    if mod is None:
        return None
    
    snapshot = {'name': name, 'type': type(mod).__name__}
    
    if name == 'autopoiesis.flow_controller':
        try:
            snapshot['mode'] = mod.state.mode.name if hasattr(mod, 'state') else 'UNKNOWN'
            snapshot['energy'] = round(mod.state.energy, 2) if hasattr(mod, 'state') else 0
            snapshot['entropy'] = round(mod.state.entropy, 3) if hasattr(mod, 'state') else 0
            snapshot['consciousness'] = round(mod.state.consciousness_level, 3) if hasattr(mod, 'state') else 0
            snapshot['age_seconds'] = round(mod.state.age(), 1) if hasattr(mod, 'state') else 0
        except Exception:
            pass
    
    elif name == 'L1.ternary_core':
        try:
            if hasattr(mod, 'state'):
                snapshot['ternary_state'] = {
                    'caos': round(mod.state.caos, 4),
                    'vector': round(mod.state.vector, 4),
                    'orden': round(mod.state.orden, 4),
                }
                snapshot['phase'] = mod.get_phase().name if hasattr(mod, 'get_phase') else 'UNKNOWN'
        except Exception:
            pass
    
    elif name == 'L3.ethics_core':
        try:
            if hasattr(mod, 'judgments'):
                snapshot['total_judgments'] = len(mod.judgments)
            if hasattr(mod, 'consent_history'):
                snapshot['consent_history_size'] = len(mod.consent_history)
        except Exception:
            pass
    
    elif name == 'L6.singularity_portal':
        try:
            if hasattr(mod, 'dimensional_state'):
                snapshot['dimensions'] = mod.dimensional_state.dimensions
                snapshot['coordinates'] = [round(c, 4) for c in mod.dimensional_state.coordinates[:3]]
            if hasattr(mod, 'predictions'):
                snapshot['predictions_count'] = len(mod.predictions)
        except Exception:
            pass
    
    elif name == 'constitution_validator':
        try:
            if hasattr(mod, 'axioms'):
                snapshot['axiom_count'] = len(mod.axioms)
        except Exception:
            pass
    
    return snapshot


def emit_module_heartbeat():
    try:
        from server.event_bus import event_bus
        status = get_registry_status()
        event_bus.emit('modules.heartbeat', {
            'loaded': status['loaded_modules'],
            'total': status['total_modules'],
            'coverage': status['coverage'],
            'critical_missing': status['critical_missing'],
        }, source='module_registry')
    except Exception:
        pass
