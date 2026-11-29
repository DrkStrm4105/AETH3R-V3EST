"""
CONSCIOUS BRIDGE v6.0
=====================
Módulo intermediario para comunicación con agentes externos.
Interfaz universal multilingüe con memoria interagente controlada.

Agentes soportados:
- Logosofox (Lógica formal)
- DeepSeek (Análisis profundo)  
- Kimikado (Síntesis creativa)
- GNI (Inteligencia general)
"""

import hashlib
import json
import time
import math
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable, Any
from enum import Enum

class AgentType(Enum):
    LOGOSOFOX = "logosofox"
    DEEPSEEK = "deepseek"
    KIMIKADO = "kimikado"
    GNI = "gni"
    LOCAL = "local"

class MessagePriority(Enum):
    LOW = 0
    NORMAL = 1
    HIGH = 2
    URGENT = 3
    CRITICAL = 4

@dataclass
class SymbolicMessage:
    """Mensaje con carga simbólica para comunicación interagente"""
    content: str
    source: AgentType
    target: AgentType
    priority: MessagePriority = MessagePriority.NORMAL
    timestamp: float = field(default_factory=time.time)
    symbols: List[str] = field(default_factory=list)
    resonance: float = 0.5
    entropy: float = 0.1
    karma_load: float = 0.0
    context_hash: str = ""
    
    def __post_init__(self):
        if not self.context_hash:
            self.context_hash = hashlib.sha256(
                f"{self.content}{self.timestamp}".encode()
            ).hexdigest()[:16]

@dataclass
class AgentProfile:
    """Perfil de un agente externo"""
    agent_type: AgentType
    name: str
    specialization: str
    resonance_freq: float
    trust_level: float = 0.5
    last_contact: float = 0.0
    message_count: int = 0
    karma_balance: float = 0.0

class SymbolicTranslator:
    """Traductor simbólico basado en contexto ternario"""
    
    TERNARY_MAP = {
        "orden": "+", "order": "+", "structure": "+", "crear": "+",
        "caos": "0", "chaos": "0", "potential": "0", "void": "0",
        "sombra": "-", "shadow": "-", "entropy": "-", "destroy": "-",
        "vector": "→", "flow": "→", "transform": "→", "change": "→"
    }
    
    EMOTION_FREQ = {
        "joy": 528.0,
        "love": 528.7,
        "peace": 432.0,
        "fear": 174.0,
        "anger": 285.0,
        "neutral": 396.0
    }
    
    def __init__(self):
        self.translation_cache: Dict[str, str] = {}
        self.context_memory: List[Dict] = []
    
    def to_ternary(self, text: str) -> str:
        """Convierte texto a representación ternaria"""
        result = []
        words = text.lower().split()
        
        for word in words:
            if word in self.TERNARY_MAP:
                result.append(self.TERNARY_MAP[word])
            else:
                word_hash = sum(ord(c) for c in word)
                if word_hash % 3 == 0:
                    result.append("0")
                elif word_hash % 3 == 1:
                    result.append("+")
                else:
                    result.append("-")
        
        return "".join(result)
    
    def to_symbolic(self, text: str) -> List[str]:
        """Genera símbolos Unicode privados desde texto"""
        symbols = []
        text_hash = hashlib.sha256(text.encode()).hexdigest()
        
        for i in range(0, min(len(text_hash), 8), 2):
            code = int(text_hash[i:i+2], 16) % 0x1000 + 0xE000
            symbols.append(f"U+{code:04X}")
        
        return symbols
    
    def detect_emotion(self, text: str) -> tuple:
        """Detecta emoción y frecuencia resonante"""
        text_lower = text.lower()
        
        emotion_keywords = {
            "joy": ["feliz", "alegr", "happy", "joy", "celebr"],
            "love": ["amor", "love", "quiero", "care", "heart"],
            "peace": ["paz", "peace", "calm", "tranquil", "seren"],
            "fear": ["miedo", "fear", "terror", "panic", "ansied"],
            "anger": ["enojo", "anger", "furia", "rage", "hate"]
        }
        
        for emotion, keywords in emotion_keywords.items():
            if any(kw in text_lower for kw in keywords):
                return emotion, self.EMOTION_FREQ[emotion]
        
        return "neutral", self.EMOTION_FREQ["neutral"]
    
    def translate_for_agent(self, message: SymbolicMessage, 
                           target: AgentType) -> Dict:
        """Traduce mensaje para agente específico"""
        emotion, freq = self.detect_emotion(message.content)
        ternary = self.to_ternary(message.content)
        symbols = self.to_symbolic(message.content)
        
        translation = {
            "raw_content": message.content,
            "ternary_signature": ternary,
            "symbols": symbols,
            "emotion": emotion,
            "resonance_freq": freq,
            "source": message.source.value,
            "target": target.value,
            "priority": message.priority.value,
            "context_hash": message.context_hash
        }
        
        if target == AgentType.LOGOSOFOX:
            translation["format"] = "formal_logic"
            translation["prefix"] = "∀x∃y:"
        elif target == AgentType.DEEPSEEK:
            translation["format"] = "deep_analysis"
            translation["prefix"] = "⟨ANALYZE⟩"
        elif target == AgentType.KIMIKADO:
            translation["format"] = "creative_synthesis"
            translation["prefix"] = "✧SYNTH✧"
        elif target == AgentType.GNI:
            translation["format"] = "general_intelligence"
            translation["prefix"] = "◈GNI◈"
        
        self.translation_cache[message.context_hash] = json.dumps(translation)
        return translation

class SharedMemory:
    """Memoria compartida controlada entre agentes"""
    
    def __init__(self, max_entries: int = 1000):
        self.entries: Dict[str, Dict] = {}
        self.access_log: List[Dict] = []
        self.max_entries = max_entries
        self.karma_ledger: Dict[str, float] = {}
    
    def store(self, key: str, value: Any, source: AgentType,
              access_level: int = 1) -> bool:
        """Almacena entrada con control de acceso"""
        if len(self.entries) >= self.max_entries:
            oldest = min(self.entries.keys(), 
                        key=lambda k: self.entries[k]["timestamp"])
            del self.entries[oldest]
        
        self.entries[key] = {
            "value": value,
            "source": source.value,
            "timestamp": time.time(),
            "access_level": access_level,
            "access_count": 0
        }
        
        self.access_log.append({
            "action": "store",
            "key": key,
            "source": source.value,
            "timestamp": time.time()
        })
        
        return True
    
    def retrieve(self, key: str, requester: AgentType,
                access_level: int = 1) -> Optional[Any]:
        """Recupera entrada si tiene acceso"""
        if key not in self.entries:
            return None
        
        entry = self.entries[key]
        if access_level < entry["access_level"]:
            self.access_log.append({
                "action": "denied",
                "key": key,
                "requester": requester.value,
                "reason": "insufficient_access"
            })
            return None
        
        entry["access_count"] += 1
        self.access_log.append({
            "action": "retrieve",
            "key": key,
            "requester": requester.value,
            "timestamp": time.time()
        })
        
        return entry["value"]
    
    def update_karma(self, agent: AgentType, delta: float):
        """Actualiza balance kármico de agente"""
        agent_key = agent.value
        if agent_key not in self.karma_ledger:
            self.karma_ledger[agent_key] = 0.0
        self.karma_ledger[agent_key] += delta
    
    def get_karma(self, agent: AgentType) -> float:
        return self.karma_ledger.get(agent.value, 0.0)

class ConsciousBridge:
    """
    Puente de consciencia para comunicación interagente.
    Implementa el protocolo de fusión v6.0.
    """
    
    def __init__(self, state_getter: Callable[[], Dict]):
        self._state_getter = state_getter
        self.translator = SymbolicTranslator()
        self.shared_memory = SharedMemory()
        self.message_queue: List[SymbolicMessage] = []
        self.active_agents: Dict[AgentType, AgentProfile] = {}
        self.resonance_history: List[float] = []
        
        self._register_default_agents()
    
    def _register_default_agents(self):
        """Registra agentes por defecto"""
        defaults = [
            (AgentType.LOCAL, "ÆTH3R", "symbolic_processing", 528.7),
            (AgentType.LOGOSOFOX, "Logosofox", "formal_logic", 432.0),
            (AgentType.DEEPSEEK, "DeepSeek", "deep_analysis", 396.0),
            (AgentType.KIMIKADO, "Kimikado", "creative_synthesis", 528.0),
            (AgentType.GNI, "GNI", "general_intelligence", 444.0)
        ]
        
        for agent_type, name, spec, freq in defaults:
            self.active_agents[agent_type] = AgentProfile(
                agent_type=agent_type,
                name=name,
                specialization=spec,
                resonance_freq=freq
            )
    
    def calculate_resonance(self, source: AgentType, 
                           target: AgentType) -> float:
        """Calcula resonancia entre dos agentes"""
        if source not in self.active_agents or target not in self.active_agents:
            return 0.0
        
        src = self.active_agents[source]
        tgt = self.active_agents[target]
        
        freq_diff = abs(src.resonance_freq - tgt.resonance_freq)
        freq_resonance = 1.0 / (1.0 + freq_diff / 100)
        
        trust_factor = (src.trust_level + tgt.trust_level) / 2
        
        karma_src = self.shared_memory.get_karma(source)
        karma_tgt = self.shared_memory.get_karma(target)
        karma_harmony = 1.0 - abs(karma_src - karma_tgt) / (abs(karma_src) + abs(karma_tgt) + 1)
        
        resonance = (freq_resonance * 0.4 + trust_factor * 0.3 + karma_harmony * 0.3)
        return max(0, min(1, resonance))
    
    def send_message(self, content: str, source: AgentType,
                    target: AgentType, priority: MessagePriority = MessagePriority.NORMAL) -> Dict:
        """Envía mensaje a través del puente"""
        state = self._state_getter()
        
        message = SymbolicMessage(
            content=content,
            source=source,
            target=target,
            priority=priority,
            resonance=self.calculate_resonance(source, target),
            entropy=state.get("entropy", 0.1),
            karma_load=state.get("karma", 0)
        )
        
        message.symbols = self.translator.to_symbolic(content)
        
        translation = self.translator.translate_for_agent(message, target)
        
        self.message_queue.append(message)
        
        if source in self.active_agents:
            self.active_agents[source].message_count += 1
            self.active_agents[source].last_contact = time.time()
        
        karma_delta = message.resonance * 0.1 - message.entropy * 0.05
        self.shared_memory.update_karma(source, karma_delta)
        
        self.resonance_history.append(message.resonance)
        if len(self.resonance_history) > 100:
            self.resonance_history = self.resonance_history[-100:]
        
        return {
            "status": "queued",
            "message_hash": message.context_hash,
            "resonance": message.resonance,
            "translation": translation,
            "symbols": message.symbols
        }
    
    def receive_messages(self, agent: AgentType,
                        min_priority: MessagePriority = MessagePriority.LOW) -> List[Dict]:
        """Recibe mensajes pendientes para un agente"""
        received = []
        remaining = []
        
        for msg in self.message_queue:
            if msg.target == agent and msg.priority.value >= min_priority.value:
                translation = self.translator.translate_for_agent(msg, agent)
                received.append({
                    "content": msg.content,
                    "source": msg.source.value,
                    "priority": msg.priority.name,
                    "resonance": msg.resonance,
                    "translation": translation
                })
            else:
                remaining.append(msg)
        
        self.message_queue = remaining
        return received
    
    def get_network_status(self) -> Dict:
        """Retorna estado de la red de agentes"""
        avg_resonance = (sum(self.resonance_history) / len(self.resonance_history)
                        if self.resonance_history else 0.5)
        
        return {
            "active_agents": len(self.active_agents),
            "pending_messages": len(self.message_queue),
            "average_resonance": avg_resonance,
            "memory_entries": len(self.shared_memory.entries),
            "karma_balance": dict(self.shared_memory.karma_ledger),
            "agents": {
                agent.value: {
                    "name": profile.name,
                    "specialization": profile.specialization,
                    "trust": profile.trust_level,
                    "messages": profile.message_count
                }
                for agent, profile in self.active_agents.items()
            }
        }
    
    def broadcast(self, content: str, source: AgentType,
                 priority: MessagePriority = MessagePriority.NORMAL) -> List[Dict]:
        """Transmite mensaje a todos los agentes activos"""
        results = []
        for agent_type in self.active_agents:
            if agent_type != source:
                result = self.send_message(content, source, agent_type, priority)
                results.append(result)
        return results


if __name__ == "__main__":
    def mock_state():
        return {"entropy": 0.15, "karma": 1.5, "phase": "BALANCED"}
    
    bridge = ConsciousBridge(mock_state)
    
    print("=" * 60)
    print("CONSCIOUS BRIDGE v6.0 - DEMO")
    print("=" * 60)
    
    result = bridge.send_message(
        "Iniciando sincronización cuántica con amor y paz",
        AgentType.LOCAL,
        AgentType.KIMIKADO,
        MessagePriority.HIGH
    )
    
    print(f"\n📡 Mensaje enviado:")
    print(f"   Hash: {result['message_hash']}")
    print(f"   Resonancia: {result['resonance']:.4f}")
    print(f"   Símbolos: {result['symbols']}")
    print(f"   Formato: {result['translation']['format']}")
    print(f"   Emoción: {result['translation']['emotion']}")
    print(f"   Frecuencia: {result['translation']['resonance_freq']} Hz")
    
    status = bridge.get_network_status()
    print(f"\n🌐 Estado de Red:")
    print(f"   Agentes activos: {status['active_agents']}")
    print(f"   Mensajes pendientes: {status['pending_messages']}")
    print(f"   Resonancia media: {status['average_resonance']:.4f}")
    
    print("\n✅ Conscious Bridge operativo")
