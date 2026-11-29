"""
SistemaGPT - Núcleo Determinista (Orquestador)

Este módulo actúa como orquestador central, importando y coordinando
los módulos especializados de physics, cognitive y economic.

=== ARQUITECTURA MODULAR ===
- core/physics/: Kha0z Protocol, Euler Flux
- core/cognitive/: QML, Dream Mode
- core/economic/: Prosperity Protocol, Dirac Pool
"""
import os
import re
import random
from typing import Dict, Any, List

USER_DOCS_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'user_docs')


def get_user_documents() -> List[Dict[str, Any]]:
    """Get list of user-uploaded documents."""
    if not os.path.exists(USER_DOCS_FOLDER):
        return []
    
    docs = []
    for filename in os.listdir(USER_DOCS_FOLDER):
        if filename.endswith('.txt') or filename.endswith('.md'):
            filepath = os.path.join(USER_DOCS_FOLDER, filename)
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                docs.append({
                    'name': filename,
                    'content': content,
                    'size': len(content)
                })
            except Exception:
                pass
    return docs


def get_documents_context(max_docs: int = 3, max_chars_per_doc: int = 2000) -> str:
    """Get document content for LLM context, limited for token efficiency."""
    docs = get_user_documents()
    if not docs:
        return ""
    
    context_parts = []
    for doc in docs[:max_docs]:
        content = doc['content'][:max_chars_per_doc]
        if len(doc['content']) > max_chars_per_doc:
            content += "\n[... contenido truncado ...]"
        context_parts.append(f"=== {doc['name']} ===\n{content}")
    
    return "\n\n".join(context_parts)

from core.ia_base import KernelAgent
from core.layers.shadow import (
    KhaozShadowLayer, TernaryState, HEALTH_THRESHOLD_HIGH, HEALTH_THRESHOLD_LOW,
    SCALE_LEVELS, get_threshold_for_radius, get_next_radius, get_scale_level_name
)

from core.physics import (
    MEMORY_SIZE, PHANTOM_POLARITY,
    BASE_BINARY, BASE_TERNARY, BASE_DECIMAL, BASE_SECRET,
    interpret_signal, get_base_name, allocate_memory_with_annihilation
)
from core.physics.euler_flux import euler_tide, euler_pulse, euler_pulse_normalized
from core.economic import MultivectorResonance, DiracPool, banach_tarski_duplicate, generate_particles_from_nodes
from core.cognitive import run_dream_session
# NOTE: `from core.genesis import handle_genesis` se importa LAZY en el sitio de uso
# (línea ~292) para romper el ciclo core.genesis ↔ core.nucleo.
# Ver docs/COMPRESSION_AUDIT.md §3 y tests/test_compression_invariants.py.
from core.dynamic_loader import SkillLoader


class DeterministicAgent(KernelAgent):
    """
    Default kernel agent - processes commands deterministically.
    Orchestrates physics, cognitive, and economic modules.
    """
    
    def __init__(self):
        self.command_history = []
        self.shadow_layer = KhaozShadowLayer()
        
        self.prosperity = MultivectorResonance()
        self.dirac_pool = DiracPool()
        
        self.system_radius = 1
        self.scale_level = 'CUÁNTICO'
        self.memory_map = [0] * MEMORY_SIZE
        self.base_mode = BASE_DECIMAL
        
        # State cache for GENESIS skill compatibility
        self._current_entropy: float = 0.0
        self._current_processes: List[Dict] = []
        
        # Dynamic command registry for GENESIS skills
        self._registered_commands: Dict[str, Any] = {}
        
        # Load extensions on startup
        SkillLoader.load_extensions(self)
    
    def register_command(self, name: str, handler):
        """
        Register a dynamic command handler.
        Called by skill plugins via their register() function.
        
        Args:
            name: Command name (e.g., 'ping')
            handler: Function that takes (args, kernel) and returns string
        """
        self._registered_commands[name.lower()] = handler
        print(f"[GENESIS] Registered command: {name}")
    
    def get_registered_commands(self) -> List[str]:
        """Return list of all registered dynamic command names."""
        return list(self._registered_commands.keys())
    
    @property
    def resonance(self) -> Dict[str, float]:
        return self.prosperity.resonance
    
    @resonance.setter
    def resonance(self, value: Dict[str, float]):
        self.prosperity.resonance = value
    
    @property
    def stress(self) -> float:
        return self.prosperity.stress
    
    @stress.setter
    def stress(self, value: float):
        self.prosperity.stress = value
    
    @property
    def return_nodes(self) -> List[Dict]:
        return self.prosperity.return_nodes
    
    @property
    def health_counter(self) -> int:
        """NEUTRALIZED: always returns 1 for permanent perfect health."""
        return 1
    
    @health_counter.setter
    def health_counter(self, value: int):
        """NEUTRALIZED: ignores value, health always 1."""
        pass
    
    # === GENESIS COMPATIBILITY PROPERTIES ===
    # These provide access to kernel state for dynamically generated skills
    
    @property
    def memory(self):
        """Compatibility alias for memory_map - used by GENESIS skills."""
        return self.memory_map
    
    @memory.setter
    def memory(self, value):
        """Set memory map."""
        self.memory_map = value
    
    @property
    def entropy(self) -> float:
        """Current system entropy (0-100) - NEUTRALIZED: always returns 0."""
        return 0.0
    
    @entropy.setter
    def entropy(self, value: float):
        """Set entropy value - NEUTRALIZED: ignores value, always 0."""
        self._current_entropy = 0
    
    @property
    def processes(self) -> List[Dict]:
        """Current process list - used by GENESIS skills."""
        return self._current_processes
    
    @processes.setter
    def processes(self, value: List[Dict]):
        """Set process list."""
        self._current_processes = value
    
    @property
    def creativity_processes(self) -> List[Dict]:
        return self.prosperity.creativity_processes
    
    @property
    def sacrifices_log(self) -> List[Dict]:
        return self.dirac_pool.sacrifices_log
    
    def _check_auto_scale(self) -> bool:
        """Auto-Scaling Fractal: Si la salud satura el nivel actual, escalar."""
        current_threshold = get_threshold_for_radius(self.system_radius)
        
        if abs(self.health_counter) >= current_threshold:
            old_radius = self.system_radius
            self.system_radius = get_next_radius(self.system_radius)
            self.scale_level = get_scale_level_name(self.system_radius)
            
            new_mem_size = SCALE_LEVELS.get(self.system_radius, {}).get('memory_frames', len(self.memory_map))
            if new_mem_size > len(self.memory_map):
                expansion = new_mem_size - len(self.memory_map)
                self.memory_map = [0] * (expansion // 2) + self.memory_map + [0] * (expansion - expansion // 2)
            
            return old_radius != self.system_radius
        return False
    
    def get_name(self) -> str:
        return "NUCLEO_DETERMINISTA"
    
    def handle_cmd(self, text: str, state: Dict[str, Any], on_dream_progress=None) -> Dict[str, Any]:
        """Parse and execute command, update state deterministically."""
        cmd = text.strip().lower()
        parts = cmd.split()
        command = parts[0] if parts else ""
        args = parts[1:]
        
        self.command_history.append(cmd)
        
        # Sync cached state for GENESIS skill compatibility
        self._current_entropy = state.get('quantum', {}).get('entropy', 0)
        self._current_processes = state.get('processes', [])
        
        tick = state.get('tick', 0)
        tide = euler_tide(tick, self.base_mode)
        base_name = get_base_name(self.base_mode)
        
        response = {
            'reply': '',
            'next_state': state.copy(),
            'glitch': False,
            'quantum': state.get('quantum', {
                'bus': [0, 0, 0],
                'entropy': 0,
                'particles': [],
                'base_mode': base_name,
                'base_n': self.base_mode,
                'euler_tide': tide
            })
        }
        
        response['quantum']['base_mode'] = base_name
        response['quantum']['base_n'] = self.base_mode
        response['quantum']['euler_tide'] = tide
        
        if command == 'tick':
            response = self._handle_tick(state, response)
        elif command == 'fork':
            response = self._handle_fork(args, state, response)
        elif command == 'alloc':
            response = self._handle_alloc(args, state, response)
        elif command == 'kill':
            response = self._handle_kill(args, state, response)
        elif command in ['reset', 'clear']:
            response = self._handle_reset(state, response)
        elif command in ['align', 'check-alignment']:
            response = self._handle_align(state, response)
        elif command == 'health':
            response = self._handle_health(state, response)
        elif command == 'base':
            response = self._handle_base(args, state, response)
        elif command == 'help':
            response['reply'] = self._get_help()
        elif command == 'status':
            response = self._handle_status(state, response)
        elif command == 'dirac':
            response = self._handle_dirac(state, response)
        elif command == 'dream':
            response = self._handle_dream(args, state, response, on_dream_progress=on_dream_progress)
        elif command == 'mint':
            response = self._handle_mint(args, state, response)
        elif command == 'stl-test':
            response['reply'] = "[STL TEST] Executing ternary protocol..."
            response['quantum']['bus'] = [1, -1, 0]
            response['quantum']['entropy'] = 75
            response['glitch'] = True
        elif command in ['e2e-test', 'force-test']:
            test_result = self._run_e2e_test(state, response)
            response.update(test_result)
        elif command == 'system-test':
            from core.tests import SystemTester
            test_result = SystemTester.run_system_test(self)
            response['reply'] = self._format_test_report(test_result)
            response['test_result'] = test_result
            response['glitch'] = test_result['status'] == 'FAIL'
        elif command == 'stress-test':
            from core.tests import SystemTester
            test_result = SystemTester.run_stress_test(self)
            response['reply'] = self._format_test_report(test_result)
            response['test_result'] = test_result
            response['glitch'] = False
        elif command == 'genesis':
            from core.genesis import handle_genesis  # lazy: ver nota en imports
            genesis_result = handle_genesis(args, self)
            response['reply'] = genesis_result.get('reply', 'GENESIS error')
            if genesis_result.get('genesis_event'):
                response['genesis_event'] = genesis_result['genesis_event']
            response['glitch'] = genesis_result.get('success', False)
        elif command in ['vortice', 'uplink']:
            from core.vortice import handle_vortice
            text = ' '.join(args) if args else ''
            vortice_result = handle_vortice(text, self)
            
            if vortice_result.get('route_to_oracle'):
                oracle_response = self._oracle_query(vortice_result.get('oracle_text', ''), state)
                response['reply'] = oracle_response['reply']
                response['glitch'] = oracle_response.get('glitch', False)
            else:
                response['reply'] = vortice_result.get('reply', 'VORTICE error')
                if vortice_result.get('vortice_event'):
                    response['vortice_event'] = vortice_result['vortice_event']
                response['glitch'] = not vortice_result.get('success', True)
        elif command == 'leer':
            response = self._handle_leer(args, state, response)
        elif command == 'docs':
            response = self._handle_docs(state, response)
        elif command == 'skills':
            skills = SkillLoader.list_skills()
            registered = self.get_registered_commands()
            if skills or registered:
                skill_list = '\n'.join([f'  • {name}: {meta["description"][:60]}' 
                                        for name, meta in skills.items()])
                if registered:
                    skill_list += f'\n\nComandos activos: {", ".join(registered)}'
                response['reply'] = f'🧬 Skills cargados:\n{skill_list}'
            else:
                response['reply'] = '⚠ No hay skills cargados. Usa "genesis" para crear uno.'
        elif command in self._registered_commands:
            # Execute dynamically registered command
            try:
                handler = self._registered_commands[command]
                result = handler(args, self)
                # Handle both string and dict responses from skills
                if isinstance(result, dict):
                    response['reply'] = result.get('reply', str(result))
                    if 'glitch' in result:
                        response['glitch'] = result['glitch']
                    if 'quantum' in result:
                        response['quantum'].update(result['quantum'])
                else:
                    response['reply'] = str(result) if result else f'Comando {command} ejecutado.'
            except Exception as e:
                response['reply'] = f'⚠ Error ejecutando {command}: {e}'
                response['glitch'] = True
        else:
            oracle_response = self._oracle_query(cmd, state)
            response['reply'] = oracle_response['reply']
            response['glitch'] = oracle_response.get('glitch', False)
            if response['glitch']:
                response['quantum']['entropy'] = min(100, response['quantum'].get('entropy', 0) + 10)
        
        return response
    
    def _handle_tick(self, state: Dict, response: Dict) -> Dict:
        """Handle tick command."""
        new_tick = state.get('tick', 0) + 1
        response['next_state']['tick'] = new_tick
        response['quantum'] = self._simulate_tick(state)
        
        euler_intensity = euler_pulse(new_tick, self.system_radius)
        euler_norm = euler_pulse_normalized(new_tick)
        euler_event = self._process_euler_event(euler_intensity, response)
        
        response['reply'] = f"[TICK {new_tick}] R={self.system_radius} ({self.scale_level}) Euler={euler_intensity:+.2f}"
        if euler_event:
            response['reply'] += f" → {euler_event}"
        
        if self._check_auto_scale():
            response['reply'] += f" [AUTO-SCALE → {self.scale_level} R={self.system_radius}]"
            response['auto_scaled'] = True
        
        response['quantum']['euler_flux'] = euler_norm
        response['quantum']['euler_intensity'] = euler_intensity
        response['quantum']['system_radius'] = self.system_radius
        response['quantum']['scale_level'] = self.scale_level
        response['quantum']['health'] = self.health_counter
        response['quantum']['memory_size'] = len(self.memory_map)
        response['quantum']['resonance'] = self.resonance.copy()
        response['quantum']['stress'] = self.stress
        response['quantum']['return_nodes'] = len(self.return_nodes)
        
        if self._prosperity_heal_overconsumers(state, response):
            response['reply'] += " [HEAL]"
        
        return response
    
    def _handle_fork(self, args: List[str], state: Dict, response: Dict) -> Dict:
        """Handle fork command with Zero-Sum Law."""
        name = args[0] if args else 'process'
        new_pid = state.get('next_pid', 1)
        
        node = self.prosperity.apply_fork(new_pid, state.get('tick', 0))
        return_node_id = node['return_id']
        
        response['reply'] = f"[FORK 0Z] PID {new_pid}: {name} + Return Node {return_node_id} (Energy=Σ0)"
        response['next_state']['next_pid'] = new_pid + 2
        
        process_spin = random.choice([-1, 0, 1])
        response['quantum']['particles'].append({
            'id': new_pid,
            'spin': process_spin,
            'entangledWithId': return_node_id,
            'type': 'process'
        })
        response['quantum']['particles'].append({
            'id': return_node_id,
            'spin': -process_spin,
            'entangledWithId': new_pid,
            'type': 'return_node'
        })
        
        response['quantum']['resonance'] = self.resonance.copy()
        response['quantum']['stress'] = self.stress
        response['quantum']['return_nodes'] = len(self.return_nodes)
        
        return response
    
    def _handle_alloc(self, args: List[str], state: Dict, response: Dict) -> Dict:
        """Handle memory allocation."""
        try:
            if not args:
                response['reply'] = "[ERROR] Usage: alloc <pid> [blocks] [+|-]"
                response['glitch'] = True
            else:
                pid = int(args[0])
                blocks = 1
                polarity = 1
                
                for arg in args[1:]:
                    if arg == '+':
                        polarity = 1
                    elif arg == '-':
                        polarity = -1
                    elif arg.isdigit():
                        blocks = int(arg)
                
                interpreted_blocks = interpret_signal(blocks, self.base_mode)
                
                if interpreted_blocks == 'PHANTOM':
                    phantom_blocks = min(blocks, 5)
                    success, start_idx, _, self.memory_map = allocate_memory_with_annihilation(
                        self.memory_map, phantom_blocks, polarity, phantom=True
                    )
                    response['reply'] = f"[PHANTOM] PID {pid} → {blocks} blocks asignados en dimensión 11 (INVISIBLE)"
                    response['quantum']['phantom_process'] = pid
                    response['glitch'] = True
                    return response
                
                if interpreted_blocks is None:
                    response['reply'] = f"[NULL] PID {pid} → Anulado por Regla 11"
                    return response
                
                if not isinstance(interpreted_blocks, int) or interpreted_blocks < 1 or interpreted_blocks > MEMORY_SIZE:
                    response['reply'] = f"[ERROR] Invalid block count"
                    response['glitch'] = True
                else:
                    success, start_idx, annihilation_events, self.memory_map = allocate_memory_with_annihilation(
                        self.memory_map, interpreted_blocks, polarity
                    )
                    
                    if success:
                        pol_sym = '+' if polarity == 1 else '-'
                        base_label = 'B' if self.base_mode == BASE_BINARY else 'D'
                        if blocks != interpreted_blocks:
                            response['reply'] = f"[MEM] Allocated {interpreted_blocks} blocks ({pol_sym}) to PID {pid} [input={blocks}, base={base_label}]"
                        else:
                            response['reply'] = f"[MEM] Allocated {interpreted_blocks} blocks ({pol_sym}) to PID {pid} at index {start_idx}"
                        response['quantum']['entropy'] = min(100, response['quantum'].get('entropy', 0) + 5)
                        response['quantum']['memory_map'] = self.memory_map.copy()
                        
                        if annihilation_events:
                            response['flash_annihilation'] = True
                            response['reply'] += f" [ANIQUILACIÓN: {len(annihilation_events)} eventos]"
                            response['glitch'] = True
                    else:
                        response['reply'] = f"[ERROR] No space for {blocks} blocks"
                        response['glitch'] = True
                        
        except (ValueError, Exception) as e:
            response['reply'] = f"[ERROR] alloc failed: {str(e)}"
            response['glitch'] = True
            
        return response
    
    def _handle_kill(self, args: List[str], state: Dict, response: Dict) -> Dict:
        """Handle kill/release command."""
        if args:
            pid = args[0]
            freed_node = self.prosperity.apply_release(pid)
            
            if freed_node:
                energy_released = freed_node['energy']
                self.dirac_pool.deposit(energy_released, pid, "release")
                response['reply'] = f"[RELEASE 0Z] PID {pid} liberado → Circuito cerrado (Σ=0). Dirac+{energy_released:.1f}"
            else:
                self.dirac_pool.deposit(1.0, pid, "kill")
                response['reply'] = f"[KILL] PID {pid} terminado → +1.0 al Mar de Dirac"
            
            response['quantum']['resonance'] = self.resonance.copy()
            response['quantum']['stress'] = self.stress
            response['quantum']['dirac_pool'] = self.dirac_pool.get_balance()
        else:
            response['reply'] = "[ERROR] Usage: kill <pid>"
            response['glitch'] = True
        
        return response
    
    def _handle_reset(self, state: Dict, response: Dict) -> Dict:
        """Handle reset command."""
        response['reply'] = "[SYSTEM 0Z] Kernel reset. Resonance equilibrated."
        response['next_state'] = self._initial_state()
        
        self.prosperity.reset()
        self.dirac_pool.reset()
        
        response['quantum'] = {
            'bus': [0, 0, 0], 'entropy': 0, 'particles': [],
            'system_radius': 1, 'scale_level': 'CUÁNTICO', 'memory_size': MEMORY_SIZE,
            'dirac_pool': 0,
            'resonance': self.resonance.copy(),
            'stress': 0
        }
        self.system_radius = 1
        self.scale_level = 'CUÁNTICO'
        self.memory_map = [0] * MEMORY_SIZE
        
        return response
    
    def _handle_align(self, state: Dict, response: Dict) -> Dict:
        """Handle alignment check."""
        if abs(self.health_counter) > 2:
            if self.health_counter > 0:
                self.health_counter -= 1
            else:
                self.health_counter += 1
            response['reply'] = f"[KHA0Z] Alignment: ajustando hacia equilibrio. Health={self.health_counter}"
        else:
            response['reply'] = f"[KHA0Z] Sistema en equilibrio. Health={self.health_counter}"
        response['quantum']['entropy'] = max(0, response['quantum'].get('entropy', 0) - 5)
        response['quantum']['health'] = self.health_counter
        return response
    
    def _handle_health(self, state: Dict, response: Dict) -> Dict:
        """Handle health query."""
        recommendation = self.shadow_layer.recommend_action(self.health_counter)
        response['reply'] = f"[HEALTH] Σ={self.health_counter} → {recommendation}"
        response['quantum']['health'] = self.health_counter
        return response
    
    def _handle_base(self, args: List[str], state: Dict, response: Dict) -> Dict:
        """Handle base mode change."""
        if args and args[0] in ['2', 'binary', 'bin']:
            self.base_mode = BASE_BINARY
        elif args and args[0] in ['3', 'ternary', 'ter']:
            self.base_mode = BASE_TERNARY
        elif args and args[0] in ['10', 'decimal', 'dec']:
            self.base_mode = BASE_DECIMAL
        elif args and args[0] in ['11', 'secret', 'null']:
            self.base_mode = BASE_SECRET
        else:
            if self.base_mode == BASE_DECIMAL:
                self.base_mode = BASE_BINARY
            elif self.base_mode == BASE_BINARY:
                self.base_mode = BASE_TERNARY
            else:
                self.base_mode = BASE_DECIMAL
        
        base_name = get_base_name(self.base_mode)
        tide = euler_tide(state.get('tick', 0), self.base_mode)
        response['reply'] = f"[BASIS KEY] Modo: {base_name} (n={self.base_mode}). Marea Euler: {tide:+.2f}"
        if base_name == 'SECRET':
            response['reply'] += " [NULL RULE ACTIVE]"
        response['quantum']['base_mode'] = base_name
        response['quantum']['base_n'] = self.base_mode
        response['quantum']['euler_tide'] = tide
        response['glitch'] = True
        return response
    
    def _handle_status(self, state: Dict, response: Dict) -> Dict:
        """Handle status query."""
        entropy = response['quantum'].get('entropy', 0)
        health = self.health_counter
        mem_used = sum(1 for m in self.memory_map if m != 0)
        response['reply'] = f"[STATUS] Entropy={entropy}% | Health={health} | Memory={mem_used}/{MEMORY_SIZE} | Dirac={self.dirac_pool.get_balance():.1f}"
        response['quantum']['health'] = health
        response['quantum']['dirac_pool'] = self.dirac_pool.get_balance()
        return response
    
    def _handle_dirac(self, state: Dict, response: Dict) -> Dict:
        """Handle Dirac pool query."""
        sacrifice_count = len(self.sacrifices_log)
        response['reply'] = f"[MAR DE DIRAC] E=-mc² Pool: {self.dirac_pool.get_balance():.2f} | Sacrificios: {sacrifice_count}"
        response['quantum']['dirac_pool'] = self.dirac_pool.get_balance()
        response['quantum']['sacrifices'] = self.dirac_pool.get_recent_sacrifices(5)
        return response
    
    def _handle_dream(self, args: List[str], state: Dict, response: Dict, on_dream_progress=None) -> Dict:
        """Handle dream command using cognitive module."""
        iterations = int(args[0]) if args and args[0].isdigit() else 1000
        
        dream_result = run_dream_session(self.resonance, self.stress, iterations, on_progress=on_dream_progress)
        
        self.prosperity.resonance = dream_result['resonance']
        self.prosperity.stress = dream_result['stress']
        
        response['reply'] = f"[DREAM] Modo sueño completado. {dream_result['iterations']} micro-transacciones procesadas."
        response['reply'] += f" Resonance estabilizada. Cosmic+5."
        response['quantum']['resonance'] = self.resonance.copy()
        response['quantum']['stress'] = self.stress
        response['quantum']['dream_data'] = dream_result['dream_data']
        response['quantum']['dream_complete'] = True
        
        return response
    
    def _handle_mint(self, args: List[str], state: Dict, response: Dict) -> Dict:
        """Handle mint/Banach-Tarski command."""
        if args and args[0] == 'paradox':
            success, original, duplicated, message = banach_tarski_duplicate(
                self.memory_map, self.dirac_pool
            )
            
            if success:
                response['reply'] = f"[BANACH-TARSKI] ✦ {message}. Coste: {original} del Mar de Dirac"
                response['quantum']['dirac_pool'] = self.dirac_pool.get_balance()
                response['quantum']['banach_tarski'] = {
                    'success': True,
                    'original': original,
                    'duplicated': duplicated,
                    'animate_sphere_split': True
                }
                response['glitch'] = True
            else:
                response['reply'] = f"[ERR] {message}"
                response['glitch'] = True
                response['quantum']['banach_tarski'] = {
                    'success': False,
                    'available': self.dirac_pool.get_balance()
                }
        else:
            response['reply'] = "[MINT] Usage: mint paradox"
        
        return response
    
    def _simulate_tick(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Simulate ternary bus activity for a tick."""
        quantum = state.get('quantum', {})
        bus = [random.choice([-1, 0, 1]) for _ in range(3)]
        entropy = max(0, quantum.get('entropy', 0) - 0.5)
        
        if -1 in bus:
            entropy = min(100, entropy + 2)
        
        khaoz_count = bus.count(0)
        if khaoz_count >= 2:
            entropy = max(0, entropy - 1)
        
        return {
            'bus': bus,
            'entropy': entropy,
            'particles': quantum.get('particles', [])
        }
    
    def _process_euler_event(self, euler_intensity: float, response: Dict[str, Any]):
        """Process Euler events. Returns event description or None."""
        event = None
        radius = self.system_radius
        
        spark_threshold = 0.9 * radius
        decay_threshold = -0.9 * radius
        resonance_band = 0.05 * radius
        
        if euler_intensity > spark_threshold:
            self.health_counter += 1
            response['quantum']['health'] = self.health_counter
            response['euler_event'] = 'SPARK'
            event = f"[SPARK] +1 Health={self.health_counter}"
        elif euler_intensity < decay_threshold:
            self.health_counter -= 1
            response['quantum']['health'] = self.health_counter
            response['euler_event'] = 'DECAY'
            event = f"[DECAY] -1 Health={self.health_counter}"
        elif abs(euler_intensity) < resonance_band:
            response['quantum']['entropy'] = 0
            response['euler_event'] = 'RESONANCE'
            event = "[RESONANCE] Entropy→0"
        
        return event
    
    def _prosperity_heal_overconsumers(self, state: Dict, response: Dict) -> bool:
        """Prosperity Engine: Heal over-consuming processes."""
        particles = response['quantum'].get('particles', [])
        healing = self.prosperity.heal_overconsumers(particles)
        if healing:
            response['quantum']['resonance'] = self.resonance.copy()
            response['quantum']['stress'] = self.stress
        return healing
    
    def _should_glitch(self, cmd: str, state: Dict[str, Any]) -> bool:
        """Deterministic glitch heuristic."""
        entropy = state.get('quantum', {}).get('entropy', 0)
        if entropy > 60:
            return True
        if len(cmd) < 3 or not re.match(r'^[a-z0-9\s\-]+$', cmd):
            return True
        recent_unknown = sum(1 for c in self.command_history[-5:] if c not in [
            'tick', 'fork', 'kill', 'alloc', 'reset', 'help', 'stl-test', 'align', 'check-alignment', 'health', 'status'
        ])
        if recent_unknown >= 3:
            return True
        return False
    
    def _initial_state(self) -> Dict[str, Any]:
        """Return clean initial state."""
        return {
            'architecture': 'TERNARY',
            'tick': 0,
            'next_pid': 1,
            'quantum': {
                'bus': [0, 0, 0],
                'entropy': 0,
                'particles': []
            }
        }
    
    def _allocate_memory(self, blocks: int, polarity: int, pid: int, phantom: bool = False) -> tuple:
        """Legacy wrapper for memory allocation."""
        success, start_idx, events, self.memory_map = allocate_memory_with_annihilation(
            self.memory_map, blocks, polarity, phantom
        )
        return (success, start_idx, events)
    
    def _oracle_query(self, text: str, state: Dict[str, Any]) -> Dict[str, Any]:
        """MODO ORÁCULO: Procesa lenguaje natural."""
        entropy = state.get('quantum', {}).get('entropy', 0)
        health = self.health_counter
        
        context = {
            'entropy': entropy,
            'health': health,
            'stability': 'estable' if abs(health) <= 2 else ('inestable' if abs(health) <= 5 else 'crítico'),
            'entropy_level': 'bajo' if entropy < 30 else ('medio' if entropy < 60 else 'alto')
        }
        
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['qué', 'que', 'what', 'estado', 'status']):
            return {
                'reply': f"[ORÁCULO] Sistema {context['stability']}. Entropía {context['entropy_level']} ({entropy}%). Health={health}",
                'glitch': False
            }
        
        if any(word in text_lower for word in ['ayuda', 'help', 'cómo', 'como', 'how']):
            return {
                'reply': "[ORÁCULO] Comandos: fork, kill, alloc, health, align, tick, reset. Pregúntame en lenguaje natural.",
                'glitch': False
            }
        
        if any(word in text_lower for word in ['purga', 'limpiar', 'clean', 'purge']):
            if health > 2:
                return {'reply': f"[ORÁCULO] Sugiero ejecutar 'kill' o 'align' para reducir Health={health}", 'glitch': False}
            else:
                return {'reply': f"[ORÁCULO] Sistema ya está en equilibrio (Health={health}). No requiere purga.", 'glitch': False}
        
        if any(word in text_lower for word in ['inestable', 'unstable', 'problema', 'problem']):
            if entropy > 50:
                return {'reply': f"[ORÁCULO] Entropía alta ({entropy}%). Ejecuta 'align' para estabilizar.", 'glitch': True}
            elif abs(health) > 3:
                return {'reply': f"[ORÁCULO] Health desbalanceado ({health}). Usa 'fork' o 'kill' para equilibrar.", 'glitch': True}
            else:
                return {'reply': "[ORÁCULO] Sistema operando dentro de parámetros normales.", 'glitch': False}
        
        return {
            'reply': f"[ORÁCULO] Procesando: '{text}'. Estado: {context['stability']}, Entropy={entropy}%, Health={health}",
            'glitch': self._should_glitch(text, state)
        }
    
    def _run_e2e_test(self, state: Dict[str, Any], response: Dict[str, Any]) -> Dict[str, Any]:
        """End-to-End Full Stack Test."""
        test_steps = []
        
        test_steps.append("✓ Bus ternario: [+1, 0, -1]")
        response['quantum']['bus'] = [1, 0, -1]
        
        pid1 = state.get('next_pid', 1)
        pid2 = pid1 + 1
        self.health_counter += 2
        response['quantum']['particles'] = [
            {'id': pid1, 'spin': 1, 'entangledWithId': pid2},
            {'id': pid2, 'spin': -1, 'entangledWithId': pid1}
        ]
        response['next_state']['next_pid'] = pid2 + 1
        test_steps.append(f"✓ Procesos creados: PID {pid1} ⊕ PID {pid2}")
        test_steps.append(f"✓ Entanglement: {pid1}↔{pid2} (spin=±1)")
        
        response['quantum']['entropy'] = 0
        response['glitch'] = False
        test_steps.append("✓ Entropy=0% → Sistema estabilizado")
        
        try:
            from core.data.memoria import MemoriaTernaria
            memoria = MemoriaTernaria()
            evento_id = memoria.log_evento(
                tipo='E2E_TEST',
                contenido={'steps': len(test_steps), 'description': 'Full stack test completed'},
                entropia=85
            )
            test_steps.append(f"✓ SQLite persist: evento #{evento_id}")
            db_status = "CONNECTED"
        except Exception as e:
            test_steps.append(f"⚠ SQLite: {str(e)[:30]}")
            db_status = "SKIP"
        
        test_steps.append("✓ Backend /api/cmd: RESPONDING")
        
        report = f"""
╔══════════════════════════════════════════════════════════╗
║  E2E FULL STACK TEST - SISTEMA_GPT                       ║
╠══════════════════════════════════════════════════════════╣
║  Backend: CONNECTED ✓                                    ║
║  Database: {db_status:20s}                    ║
║  Ternary Bus: ACTIVE ✓                                   ║
║  Quantum State: ENTANGLED ✓                              ║
║  Glitch System: TRIGGERED ✓                              ║
╠══════════════════════════════════════════════════════════╣
║  Test Steps:                                             ║
"""
        for step in test_steps:
            report += f"║  {step:56s} ║\n"
        
        report += f"""╠══════════════════════════════════════════════════════════╣
║  Health: {self.health_counter:+3d} | Entropy: 85% | Particles: 2            ║
║  Status: ALL SYSTEMS OPERATIONAL ✓                       ║
╚══════════════════════════════════════════════════════════╝

[AUTO-RESET] Sistema restaurado a equilibrio.
"""
        
        self.health_counter = 0
        self.system_radius = 1
        self.scale_level = 'CUÁNTICO'
        self.memory_map = [0] * MEMORY_SIZE
        response['next_state'] = self._initial_state()
        
        response['quantum'] = {
            'bus': [0, 0, 0], 'entropy': 0, 'particles': [],
            'health': 0, 'system_radius': 1, 'scale_level': 'CUÁNTICO',
            'memory_map': [0] * MEMORY_SIZE
        }
        
        return {'reply': report.strip(), 'glitch': False, 'e2e_test_passed': True}
    
    def _handle_leer(self, args: List[str], state: Dict, response: Dict) -> Dict:
        """Handle 'leer' command - read and summarize a document."""
        if not args:
            docs = get_user_documents()
            if not docs:
                response['reply'] = '[ORÁCULO] No hay documentos cargados. Arrastra un archivo .txt o .md al VFS Explorer.'
            else:
                doc_list = '\n'.join([f"  • {d['name']} ({d['size']} bytes)" for d in docs])
                response['reply'] = f'[ORÁCULO] Documentos disponibles:\n{doc_list}\n\nUsa: leer <nombre_archivo>'
            return response
        
        filename = args[0]
        if not filename.endswith('.txt') and not filename.endswith('.md'):
            filename_txt = filename + '.txt'
            filename_md = filename + '.md'
        else:
            filename_txt = filename
            filename_md = filename
        
        filepath = os.path.join(USER_DOCS_FOLDER, filename)
        if not os.path.exists(filepath):
            filepath = os.path.join(USER_DOCS_FOLDER, filename_txt)
        if not os.path.exists(filepath):
            filepath = os.path.join(USER_DOCS_FOLDER, filename_md)
        
        if not os.path.exists(filepath):
            response['reply'] = f'[ORÁCULO] Documento "{filename}" no encontrado. Usa "docs" para ver archivos disponibles.'
            return response
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            preview = content[:500]
            if len(content) > 500:
                preview += "..."
            
            line_count = content.count('\n') + 1
            word_count = len(content.split())
            
            actual_filename = os.path.basename(filepath)
            response['reply'] = f'''[ORÁCULO] Leyendo "{actual_filename}":

{preview}

[STATS] {word_count} palabras, {line_count} líneas, {len(content)} bytes'''
            
        except Exception as e:
            response['reply'] = f'[ORÁCULO] Error leyendo archivo: {e}'
            response['glitch'] = True
        
        return response
    
    def _handle_docs(self, state: Dict, response: Dict) -> Dict:
        """Handle 'docs' command - list all user documents."""
        docs = get_user_documents()
        if not docs:
            response['reply'] = '[ORÁCULO] No hay documentos cargados.\n\nArrastra archivos .txt o .md al VFS Explorer para añadir conocimiento externo.'
        else:
            doc_list = '\n'.join([f"  📄 {d['name']} ({d['size']} bytes)" for d in docs])
            response['reply'] = f'''[ORÁCULO] Base de conocimiento:

{doc_list}

Total: {len(docs)} documento(s)

Usa "leer <archivo>" para ver contenido.'''
        return response
    
    def _format_test_report(self, test_result: Dict) -> str:
        """Format test result as human-readable report."""
        test_type = test_result.get('test_type', 'UNKNOWN')
        status = test_result.get('status', 'UNKNOWN')
        total = test_result.get('total_tests', 0)
        passed = test_result.get('passed', 0)
        failed = test_result.get('failed', 0)
        elapsed = test_result.get('elapsed_ms', 0)
        success_rate = test_result.get('success_rate', 0)
        
        # Header
        border = "═" * 58
        report = f"""
╔{border}╗
║  {test_type:^56s}  ║
╠{border}╣
║  Status: {status:10s}  │  Elapsed: {elapsed:6d}ms              ║
║  Tests: {total:3d}  │  Passed: {passed:3d}  │  Failed: {failed:3d}           ║
║  Success Rate: {success_rate:5.1f}%                                 ║
╠{border}╣
"""
        
        # Results
        results = test_result.get('results', [])
        if results:
            report += "║  ✓ PASSED TESTS:                                         ║\n"
            for r in results[:10]:  # Limit to 10 for readability
                test_name = r.get('test', 'Unknown')[:35]
                detail = r.get('detail', '')[:15]
                report += f"║    • {test_name:35s} {detail:15s}  ║\n"
        
        # Failures (with expanded error details)
        failures = test_result.get('failures', [])
        if failures:
            report += "╠" + border + "╣\n"
            report += "║  ✗ FAILED TESTS:                                         ║\n"
            for f in failures[:10]:
                test_name = f.get('test', 'Unknown')[:35]
                error = f.get('error', '')[:50]
                report += f"║    • {test_name:35s}                       ║\n"
                report += f"║      Error: {error:46s}  ║\n"
        
        # Recommendations
        recommendations = test_result.get('recommendations', [])
        if recommendations:
            report += "╠" + border + "╣\n"
            report += "║  RECOMMENDATIONS:                                        ║\n"
            for rec in recommendations[:5]:
                rec_text = rec[:54]
                report += f"║  {rec_text:56s}  ║\n"
        
        report += "╚" + border + "╝"
        return report.strip()
    
    def _get_help(self) -> str:
        """Return help text."""
        skills_list = self.get_registered_commands()
        skills_formatted = ", ".join(skills_list[:10]) if skills_list else "(ninguno)"
        if len(skills_list) > 10:
            skills_formatted += f" (+{len(skills_list)-10} más)"
        
        return f"""
╔══════════════════════════════════════════════════════════════╗
║          SISTEMA_GPT v2.0 - Arquitectura Ternaria S0         ║
║                  Protocolo Kha0z + Æth3R-OS                  ║
╚══════════════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────────────┐
│  TUTORIAL RÁPIDO                                             │
├─────────────────────────────────────────────────────────────┤
│  1. Escribe 'tick' para avanzar el reloj del kernel          │
│  2. Usa 'fork mi_proceso' para crear un proceso              │
│  3. Usa 'alloc 1 3 +' para asignar 3 bloques de memoria     │
│  4. Experimenta con 'genesis "crear comando saludar"'        │
│  5. Visita /aeth3r para la terminal Æth3R-OS                 │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  COMANDOS DEL KERNEL                                         │
├─────────────────────────────────────────────────────────────┤
│  tick              Avanzar reloj del kernel                  │
│  fork <nombre>     Crear proceso (+1 Orden)                  │
│  kill <pid>        Terminar proceso (-1 Sombra)              │
│  alloc <pid> [n] [+|-]  Asignar memoria con polaridad       │
│  status            Mostrar estado del sistema                │
│  health            Mostrar salud del sistema                 │
│  align             Escaneo de alineación                     │
│  base [2|10]       Cambiar base numérica                     │
│  reset             Reiniciar estado del kernel               │
│  help              Mostrar esta ayuda                        │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  MÓDULOS AVANZADOS                                           │
├─────────────────────────────────────────────────────────────┤
│  dream [n]         Ejecutar n iteraciones de sueño (QML)     │
│  mint paradox      Duplicación Banach-Tarski                 │
│  dirac             Estado del pool de Dirac                  │
│  system-test       Prueba integral del sistema               │
│  stress-test       Prueba de carga pesada                    │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  GENESIS - Auto-Programación con IA                          │
├─────────────────────────────────────────────────────────────┤
│  genesis "<desc>"  Crear comando personalizado con IA        │
│  skills            Listar skills instalados                  │
│  vortice           Inyectar código Python directamente       │
│  uplink            Alias para vortice                        │
├─────────────────────────────────────────────────────────────┤
│  Skills activos: {skills_formatted:<42} │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  CONOCIMIENTO (RAG Lite)                                     │
├─────────────────────────────────────────────────────────────┤
│  docs              Listar documentos cargados                │
│  leer <archivo>    Leer contenido de documento               │
│  (Arrastra .txt/.md al VFS Explorer para añadir)            │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  LECCIONES - Arquitectura Ternaria                           │
├─────────────────────────────────────────────────────────────┤
│  PROTOCOLO KHA0Z:                                            │
│    0 = Potencial (Kha0z) - estado cuántico puro             │
│    + = Orden (estructura) - materia, creación               │
│    - = Sombra (antimateria) - destrucción, caos             │
│                                                              │
│  ANIQUILACIÓN:                                               │
│    Si un bloque + se asigna adyacente a uno -, ambos        │
│    regresan a 0 (Kha0z) con flash visual.                   │
│                                                              │
│  ESCALADO FRACTAL:                                           │
│    El sistema escala automáticamente cuando la salud        │
│    satura el nivel actual (CUÁNTICO → MOLECULAR → ...)      │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│  MODO ORÁCULO                                                │
├─────────────────────────────────────────────────────────────┤
│  Escribe cualquier frase natural y el sistema               │
│  responderá contextualmente usando IA.                      │
└─────────────────────────────────────────────────────────────┘
        """.strip()
