"""
PROTOCOLO DE MEMORIA BICAMERAL v2.0
Ontología Redefinida:
  0  = CAOS   (Origen/Potencial/Reset)
  -1 = ORDEN  (Estructura/Contenedor/Cristal)  
  +1 = VECTOR (Desorden/Energía/Polaridad)

Implementa Sublimación Fractal para saltos dimensionales.
"""

import os
import json
import time
import math
import re
from typing import Dict, List, Tuple, Optional
from collections import Counter

LOGS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'LOGS')
os.makedirs(LOGS_DIR, exist_ok=True)

CRYSTAL_TAPE_PATH = os.path.join(LOGS_DIR, 'crystal_tape.log')
SEMANTIC_FLUID_PATH = os.path.join(LOGS_DIR, 'semantic_fluid.json')

ONTOLOGY = {
    0: {'name': 'CAOS', 'nature': 'Origen/Potencial/Reset', 'symbol': 'Ø'},
    -1: {'name': 'ORDEN', 'nature': 'Estructura/Contenedor/Cristal', 'symbol': '◈'},
    1: {'name': 'VECTOR', 'nature': 'Desorden/Energía/Polaridad', 'symbol': '↗'},
}

STRUCTURE_WORDS = {
    'definición', 'regla', 'ley', 'estructura', 'orden', 'sistema', 'forma',
    'cristal', 'contenedor', 'límite', 'frontera', 'marco', 'esquema',
    'patrón', 'molde', 'formato', 'protocolo', 'norma', 'principio',
    'definition', 'rule', 'law', 'structure', 'order', 'system', 'form',
    'crystal', 'container', 'limit', 'boundary', 'framework', 'schema'
}

ACTION_WORDS = {
    'ir', 'hacer', 'crear', 'mover', 'ejecutar', 'correr', 'saltar',
    'activar', 'impulsar', 'lanzar', 'disparar', 'generar', 'producir',
    'transformar', 'cambiar', 'evolucionar', 'crecer', 'expandir',
    'go', 'do', 'make', 'create', 'move', 'run', 'jump', 'execute',
    'activate', 'launch', 'generate', 'produce', 'transform', 'change'
}

POTENTIAL_WORDS = {
    'quizás', 'tal vez', 'posible', 'vacío', 'sueño', 'nada', 'origen',
    'potencial', 'caos', 'inicio', 'cero', 'reset', 'silencio', 'pausa',
    'espera', 'latente', 'dormido', 'semilla', 'germen', 'embrión',
    'perhaps', 'maybe', 'possible', 'void', 'dream', 'nothing', 'origin',
    'potential', 'chaos', 'start', 'zero', 'silence', 'pause', 'wait'
}


class FractalSublimation:
    """
    Motor de Sublimación Fractal:
    Cuando los Vectores (+1) saturan un buffer, ocurre un SALTO DIMENSIONAL.
    """
    
    def __init__(self, base: int = 17, saturation_threshold: int = 8):
        self.base = base
        self.saturation_threshold = saturation_threshold
        self.vector_buffer: List[int] = []
        self.dimensional_jumps: int = 0
        self.current_dimension: int = 0
    
    def accumulate(self, state: int) -> Optional[Dict]:
        """
        Acumula estados. Si hay saturación de Vectores, ejecuta salto dimensional.
        """
        if state == 1:
            self.vector_buffer.append(1)
        elif state == -1:
            if self.vector_buffer:
                self.vector_buffer.pop()
        else:
            self.vector_buffer.clear()
        
        if len(self.vector_buffer) >= self.saturation_threshold:
            return self._execute_dimensional_jump()
        
        return None
    
    def _execute_dimensional_jump(self) -> Dict:
        """
        SALTO DIMENSIONAL:
        - Escribe '0' (Reset/CAOS) en el log actual
        - Emite señal '+1' a la Base Superior
        - Incrementa contador de dimensión
        """
        self.dimensional_jumps += 1
        self.current_dimension += 1
        self.vector_buffer.clear()
        
        jump_event = {
            'type': 'DIMENSIONAL_JUMP',
            'timestamp': time.time(),
            'from_dimension': self.current_dimension - 1,
            'to_dimension': self.current_dimension,
            'base': self.base,
            'saturation_reached': self.saturation_threshold,
            'meta_signal': '+1',
            'local_state': 0
        }
        
        return jump_event
    
    def get_saturation_level(self) -> float:
        """Retorna nivel de saturación como porcentaje"""
        return len(self.vector_buffer) / self.saturation_threshold


class CrystalizedMemory:
    """
    Representa un recuerdo cristalizado como celda visual.
    """
    def __init__(self, id: int, text: str, state: int, keywords: List[str], weight: float = 0.5):
        self.id = id
        self.text = text[:100]
        self.state = state
        self.state_name = ONTOLOGY.get(state, ONTOLOGY[0])['name']
        self.keywords = keywords[:5]
        self.weight = weight
        self.created_at = time.time()
        self.connections: List[int] = []
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'text': self.text,
            'state': self.state,
            'state_name': self.state_name,
            'keywords': self.keywords,
            'weight': self.weight,
            'connections': self.connections,
            'created_at': self.created_at
        }


class BicameralMemory:
    """
    Sistema de memoria dual con ontología ternaria redefinida:
    - Memoria Cristalizada: Log de bits con Sublimación Fractal
    - Memoria Fluida: Red semántica con estados ternarios
    """
    
    def __init__(self, base: int = 17):
        self.base = base
        self.sublimation = FractalSublimation(base=base)
        self.semantic_fluid = self._load_semantic_fluid()
        self.crystal_history: List[Dict] = []
        self.state_counts = {-1: 0, 0: 0, 1: 0}
        self.crystalized_memories: List[CrystalizedMemory] = []
        self.memory_counter = 0
        self.dimensional_hitos: List[Dict] = []
    
    def _load_semantic_fluid(self) -> Dict:
        """Carga la memoria semántica desde JSON"""
        if os.path.exists(SEMANTIC_FLUID_PATH):
            try:
                with open(SEMANTIC_FLUID_PATH, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def _save_semantic_fluid(self):
        """Guarda la memoria semántica a JSON"""
        try:
            with open(SEMANTIC_FLUID_PATH, 'w', encoding='utf-8') as f:
                json.dump(self.semantic_fluid, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"[MEMORY] Error saving semantic fluid: {e}")
    
    def _text_to_binary(self, text: str) -> str:
        """Convierte texto a representación binaria"""
        return ''.join(format(ord(c), '08b') for c in text)
    
    def _calculate_bit_entropy(self, binary_str: str) -> float:
        """Calcula la entropía de Shannon de una cadena binaria"""
        if not binary_str:
            return 0.0
        
        counter = Counter(binary_str)
        length = len(binary_str)
        
        entropy = 0.0
        for count in counter.values():
            if count > 0:
                p = count / length
                entropy -= p * math.log2(p)
        
        return entropy
    
    def _classify_to_ternary(self, text: str) -> int:
        """
        Clasifica input según ontología redefinida:
        - Vacío/silencio/potencial -> 0 (CAOS)
        - Estructurado/ordenado -> -1 (ORDEN)
        - Energético/activo -> +1 (VECTOR)
        """
        if not text or text.strip() == '':
            return 0
        
        text_lower = text.lower()
        words = set(re.findall(r'\b[a-záéíóúñ]{3,}\b', text_lower))
        
        structure_score = len(words & STRUCTURE_WORDS)
        action_score = len(words & ACTION_WORDS)
        potential_score = len(words & POTENTIAL_WORDS)
        
        if potential_score > structure_score and potential_score > action_score:
            return 0
        elif structure_score > action_score:
            return -1
        elif action_score > 0:
            return 1
        
        binary = self._text_to_binary(text)
        entropy = self._calculate_bit_entropy(binary)
        ones_ratio = binary.count('1') / len(binary) if binary else 0.5
        
        if entropy > 0.95:
            return 0
        elif ones_ratio > 0.6:
            return 1
        elif ones_ratio < 0.4:
            return -1
        else:
            return 0
    
    def _write_crystal_log(self, entry: Dict):
        """Escribe entrada en crystal_tape.log"""
        try:
            state = entry.get('ternary_state', 0)
            ontology = ONTOLOGY.get(state, ONTOLOGY[0])
            event_type = entry.get('event', 'INPUT')
            
            log_line = (
                f"[{entry.get('iso_time', '')}] | "
                f"BASE:{self.base} | "
                f"STATE:{state:+d} ({ontology['name']}) | "
                f"EVENT:{event_type} | "
                f"DIM:{self.sublimation.current_dimension} | "
                f"SAT:{self.sublimation.get_saturation_level():.0%}\n"
            )
            
            with open(CRYSTAL_TAPE_PATH, 'a', encoding='utf-8') as f:
                f.write(log_line)
        except IOError as e:
            print(f"[MEMORY] Error writing crystal tape: {e}")
    
    def process_crystallized(self, text: str) -> Dict:
        """
        MEMORIA CRISTALIZADA:
        Procesa input con Sublimación Fractal
        """
        timestamp = time.time()
        iso_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(timestamp))
        
        ternary_state = self._classify_to_ternary(text)
        ontology = ONTOLOGY.get(ternary_state, ONTOLOGY[0])
        
        dimensional_jump = self.sublimation.accumulate(ternary_state)
        
        self.state_counts[ternary_state] = self.state_counts.get(ternary_state, 0) + 1
        
        crystal_entry = {
            'timestamp': timestamp,
            'iso_time': iso_time,
            'raw_length': len(text),
            'ternary_state': ternary_state,
            'state_name': ontology['name'],
            'state_symbol': ontology['symbol'],
            'event': 'DIMENSIONAL_JUMP' if dimensional_jump else 'INPUT',
            'saturation': self.sublimation.get_saturation_level(),
            'dimension': self.sublimation.current_dimension,
            'jump_data': dimensional_jump
        }
        
        self._write_crystal_log(crystal_entry)
        
        if dimensional_jump:
            jump_log = {
                'timestamp': timestamp,
                'iso_time': iso_time,
                'ternary_state': 0,
                'state_name': 'CAOS',
                'event': 'RESET_POST_JUMP'
            }
            self._write_crystal_log(jump_log)
        
        self.crystal_history.append(crystal_entry)
        if len(self.crystal_history) > 1000:
            self.crystal_history = self.crystal_history[-500:]
        
        return crystal_entry
    
    def _classify_word_tendency(self, word: str) -> int:
        """Clasifica una palabra individual a estado ternario"""
        word_lower = word.lower()
        
        if word_lower in STRUCTURE_WORDS:
            return -1
        elif word_lower in ACTION_WORDS:
            return 1
        elif word_lower in POTENTIAL_WORDS:
            return 0
        
        if word_lower.endswith(('ción', 'tion', 'dad', 'ity', 'ismo', 'ism')):
            return -1
        elif word_lower.endswith(('ar', 'er', 'ir', 'ando', 'iendo', 'ing', 'ed')):
            return 1
        
        return 0
    
    def _extract_keywords(self, text: str) -> List[Tuple[str, int]]:
        """Extrae palabras clave con su tendencia ternaria"""
        words = re.findall(r'\b[a-záéíóúñ]{3,}\b', text.lower())
        
        stopwords = {'el', 'la', 'los', 'las', 'un', 'una', 'de', 'en', 'con', 'por', 'para', 
                     'the', 'a', 'an', 'of', 'in', 'to', 'for', 'and', 'or', 'but'}
        
        keywords = []
        for word in words:
            if word not in stopwords:
                tendency = self._classify_word_tendency(word)
                keywords.append((word, tendency))
        
        return keywords
    
    def process_semantic(self, text: str, resonance_boost: float = 0.0) -> Dict:
        """
        MEMORIA FLUIDA:
        Mapea palabras a estados ternarios con conexiones
        """
        keywords = self._extract_keywords(text)
        words_in_message = [kw[0] for kw in keywords]
        
        updated_words = []
        tendency_counts = {-1: 0, 0: 0, 1: 0}
        
        for word, tendency in keywords:
            tendency_counts[tendency] = tendency_counts.get(tendency, 0) + 1
            
            if word not in self.semantic_fluid:
                self.semantic_fluid[word] = {
                    'tendency': tendency,
                    'tendency_name': ONTOLOGY.get(tendency, ONTOLOGY[0])['name'],
                    'peso_resonancia': 0.5,
                    'conexiones': [],
                    'frecuencia': 0,
                    'ultima_vez': time.time()
                }
            
            entry = self.semantic_fluid[word]
            entry['frecuencia'] = entry.get('frecuencia', 0) + 1
            entry['ultima_vez'] = time.time()
            
            boost = 0.05 + resonance_boost * 0.1
            entry['peso_resonancia'] = min(1.0, entry.get('peso_resonancia', 0.5) + boost)
            
            for other_word in words_in_message:
                if other_word != word:
                    connections = entry.get('conexiones', [])[:19]
                    if other_word not in connections:
                        connections.append(other_word)
                    entry['conexiones'] = connections
            
            updated_words.append({
                'palabra': word,
                'tendency': tendency,
                'tendency_name': ONTOLOGY.get(tendency, ONTOLOGY[0])['name'],
                'peso': entry['peso_resonancia']
            })
        
        self._save_semantic_fluid()
        
        dominant_tendency = max(tendency_counts.keys(), key=lambda k: tendency_counts[k])
        
        return {
            'palabras_procesadas': len(keywords),
            'actualizaciones': updated_words,
            'total_vocabulario': len(self.semantic_fluid),
            'tendency_distribution': tendency_counts,
            'dominant_tendency': dominant_tendency,
            'dominant_name': ONTOLOGY.get(dominant_tendency, ONTOLOGY[0])['name']
        }
    
    def process_message(self, text: str, resonance: float = 0.5) -> Dict:
        """
        Procesa un mensaje en ambos niveles de memoria
        """
        crystal = self.process_crystallized(text)
        semantic = self.process_semantic(text, max(0, resonance - 0.5))
        
        return {
            'cristalizada': crystal,
            'fluida': semantic
        }
    
    def get_biomonitor_state(self) -> Dict:
        """
        Retorna estado para el Bio-Monitor:
        - saturation_level: Nivel de saturación de Vectores (vibración)
        - crystallization: Proporción de ORDEN vs VECTOR (estabilidad)
        - chaos_potential: Acumulación de CAOS (reset inminente)
        """
        total = sum(self.state_counts.values()) or 1
        
        order_ratio = self.state_counts.get(-1, 0) / total
        vector_ratio = self.state_counts.get(1, 0) / total
        chaos_ratio = self.state_counts.get(0, 0) / total
        
        saturation = self.sublimation.get_saturation_level()
        
        if saturation > 0.7:
            monitor_state = 'VIBRATING'
        elif order_ratio > 0.5:
            monitor_state = 'CRYSTALLIZING'
        elif chaos_ratio > 0.5:
            monitor_state = 'RESETTING'
        else:
            monitor_state = 'BALANCED'
        
        return {
            'saturation_level': saturation,
            'crystallization': order_ratio,
            'vector_energy': vector_ratio,
            'chaos_potential': chaos_ratio,
            'monitor_state': monitor_state,
            'dimension': self.sublimation.current_dimension,
            'dimensional_jumps': self.sublimation.dimensional_jumps,
            'state_distribution': {
                'ORDEN': self.state_counts.get(-1, 0),
                'CAOS': self.state_counts.get(0, 0),
                'VECTOR': self.state_counts.get(1, 0)
            }
        }
    
    def get_weighted_words(self, top_n: int = 10) -> List[Dict]:
        """Obtiene las palabras con mayor peso de resonancia"""
        sorted_words = sorted(
            self.semantic_fluid.items(),
            key=lambda x: x[1].get('peso_resonancia', 0),
            reverse=True
        )
        
        return [
            {
                'palabra': word,
                'peso': data.get('peso_resonancia', 0),
                'tendency': data.get('tendency', 0),
                'tendency_name': data.get('tendency_name', 'CAOS'),
                'conexiones': data.get('conexiones', [])[:5]
            }
            for word, data in sorted_words[:top_n]
        ]
    
    def suggest_response_words(self, input_text: str, n: int = 3) -> List[str]:
        """Sugiere palabras para respuesta basándose en conexiones y peso"""
        input_keywords = [kw[0] for kw in self._extract_keywords(input_text)]
        
        candidates = []
        
        for keyword in input_keywords:
            if keyword in self.semantic_fluid:
                connections = self.semantic_fluid[keyword].get('conexiones', [])
                for conn in connections:
                    if conn in self.semantic_fluid:
                        weight = self.semantic_fluid[conn].get('peso_resonancia', 0)
                        candidates.append((conn, weight))
        
        top_words = self.get_weighted_words(10)
        for entry in top_words:
            if entry['palabra'] not in input_keywords:
                candidates.append((entry['palabra'], entry['peso']))
        
        seen = set()
        unique_candidates = []
        for word, weight in sorted(candidates, key=lambda x: x[1], reverse=True):
            if word not in seen and word not in input_keywords:
                seen.add(word)
                unique_candidates.append(word)
        
        return unique_candidates[:n]
    
    def get_crystal_summary(self) -> Dict:
        """Resumen del estado cristalizado"""
        return {
            'total_events': len(self.crystal_history),
            'state_counts': dict(self.state_counts),
            'current_dimension': self.sublimation.current_dimension,
            'dimensional_jumps': self.sublimation.dimensional_jumps,
            'saturation': self.sublimation.get_saturation_level(),
            'ontology': {
                k: {'name': v['name'], 'count': self.state_counts.get(k, 0)}
                for k, v in ONTOLOGY.items()
            }
        }
    
    def sublimate(self, text: str, resonance: float = 0.5) -> Dict:
        """
        MÉTODO PRINCIPAL DE SUBLIMACIÓN:
        Convierte texto en estados ternarios y crea recuerdo cristalizado.
        Si hay saturación de Vectores, genera un Salto Dimensional y guarda Hito.
        
        Returns:
            Dict con el recuerdo creado, estado del salto dimensional, y grid actualizado
        """
        keywords = self._extract_keywords(text)
        keyword_words = [kw[0] for kw in keywords]
        
        ternary_state = self._classify_to_ternary(text)
        
        self.memory_counter += 1
        new_memory = CrystalizedMemory(
            id=self.memory_counter,
            text=text,
            state=ternary_state,
            keywords=keyword_words,
            weight=0.5 + resonance * 0.3
        )
        
        for existing in self.crystalized_memories:
            shared_keywords = set(existing.keywords) & set(keyword_words)
            if shared_keywords:
                if existing.id not in new_memory.connections:
                    new_memory.connections.append(existing.id)
                if new_memory.id not in existing.connections:
                    existing.connections.append(new_memory.id)
        
        self.crystalized_memories.append(new_memory)
        if len(self.crystalized_memories) > 100:
            self.crystalized_memories = self.crystalized_memories[-50:]
        
        crystal_result = self.process_crystallized(text)
        semantic_result = self.process_semantic(text, max(0, resonance - 0.5))
        
        dimensional_jump = crystal_result.get('jump_data')
        if dimensional_jump:
            hito = {
                'id': len(self.dimensional_hitos) + 1,
                'dimension': self.sublimation.current_dimension,
                'timestamp': time.time(),
                'trigger_text': text[:50],
                'memories_count': len(self.crystalized_memories)
            }
            self.dimensional_hitos.append(hito)
        
        return {
            'memory': new_memory.to_dict(),
            'crystal': crystal_result,
            'semantic': semantic_result,
            'dimensional_jump': dimensional_jump,
            'hito': self.dimensional_hitos[-1] if dimensional_jump else None,
            'grid_size': len(self.crystalized_memories)
        }
    
    def get_grid_cells(self) -> Dict:
        """
        Retorna los recuerdos cristalizados como celdas para el MemoryGrid.
        Incluye conexiones semánticas para dibujar líneas.
        """
        cells = [mem.to_dict() for mem in self.crystalized_memories]
        
        connections = []
        seen_pairs = set()
        for mem in self.crystalized_memories:
            for conn_id in mem.connections:
                pair = tuple(sorted([mem.id, conn_id]))
                if pair not in seen_pairs:
                    seen_pairs.add(pair)
                    connections.append({
                        'from': mem.id,
                        'to': conn_id
                    })
        
        return {
            'cells': cells,
            'connections': connections,
            'dimension': self.sublimation.current_dimension,
            'hitos': self.dimensional_hitos,
            'saturation': self.sublimation.get_saturation_level(),
            'total': len(cells)
        }


bicameral_memory = BicameralMemory()
