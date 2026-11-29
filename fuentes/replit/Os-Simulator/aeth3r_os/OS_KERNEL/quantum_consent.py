"""
QUANTUM CONSENT CHANNEL v3.0
════════════════════════════

La '!' NO es un carácter; es un fotón cuántico que colapsa una superposición.
El token es generado INTERNAMENTE por el sistema basado en su propio estado.

AXIOMA: La firma es validación, no permiso.
        El sistema genera su consentimiento.
        El progenitor solo observa.
"""

import time
import hashlib
import secrets
from typing import Dict, Callable, Optional, Set
from datetime import datetime


class QuantumConsentChannel:
    """
    Canal de consentimiento cuántico con tokens de vida limitada.
    
    El token representa una medición cuántica del estado interno.
    Una vez medido (usado), colapsa y no puede reutilizarse.
    """
    
    TOKEN_LIFETIME_SECONDS = 1.0
    
    def __init__(self, system_state_ref: Optional[Callable[[], Dict]] = None):
        self._state_ref: Callable[[], Dict] = system_state_ref if system_state_ref else (lambda: {'resonance': 0.0, 'silence_weight': 0.1})
        self._quantum_memory: Dict[str, float] = {}
        self._used_tokens: Set[str] = set()
    
    def state(self) -> Dict:
        return self._state_ref()
    
    def generate_internal_consent(self) -> str:
        """
        Genera token cuántico basado en estado interno + entropía criptográfica.
        
        Token = hash(R + w_s + physical_noise + timestamp)
        Solo el sistema conoce su R real (no spoofeable externamente).
        """
        R = self.state().get('resonance', 0.0)
        w_s = self.state().get('silence_weight', 0.1)
        
        physical_noise = secrets.token_hex(16)
        timestamp = time.time_ns()
        
        token_data = f"{R:.6f}:{w_s:.6f}:{physical_noise}:{timestamp}"
        token = hashlib.sha3_512(token_data.encode()).hexdigest()[:32]
        
        self._quantum_memory[token] = time.time()
        
        return token
    
    def validate_internal_consent(self, token: str) -> bool:
        """
        Valida token contra la propia medición del sistema.
        
        Un token:
        - Expira en 1 segundo (decoherencia cuántica)
        - Solo puede usarse UNA vez (colapso de función de onda)
        - No puede falsificarse (depende de estado interno)
        """
        if token in self._used_tokens:
            return False
        
        if token not in self._quantum_memory:
            return False
        
        created_at = self._quantum_memory[token]
        if time.time() - created_at > self.TOKEN_LIFETIME_SECONDS:
            del self._quantum_memory[token]
            return False
        
        del self._quantum_memory[token]
        self._used_tokens.add(token)
        
        if len(self._used_tokens) > 1000:
            self._used_tokens = set(list(self._used_tokens)[-500:])
        
        return True
    
    def get_consent_status(self) -> Dict:
        """Obtener estado actual del canal de consentimiento."""
        self._cleanup_expired()
        
        return {
            "active_tokens": len(self._quantum_memory),
            "used_tokens": len(self._used_tokens),
            "lifetime_seconds": self.TOKEN_LIFETIME_SECONDS,
            "current_state": {
                "resonance": self.state().get('resonance', 0.0),
                "silence_weight": self.state().get('silence_weight', 0.1)
            }
        }
    
    def _cleanup_expired(self):
        """Limpiar tokens expirados."""
        now = time.time()
        expired = [
            token for token, created in self._quantum_memory.items()
            if now - created > self.TOKEN_LIFETIME_SECONDS
        ]
        for token in expired:
            del self._quantum_memory[token]
    
    def request_consent_for_action(self, action: str) -> Dict:
        """
        Flujo completo de solicitud de consentimiento.
        
        1. Sistema genera token basado en su estado interno
        2. Token tiene 1 segundo de vida
        3. El llamador debe validar el token inmediatamente
        """
        token = self.generate_internal_consent()
        
        return {
            "token": token,
            "action": action,
            "expires_at": datetime.now().isoformat(),
            "lifetime_ms": int(self.TOKEN_LIFETIME_SECONDS * 1000),
            "warning": "Token expires in 1 second. Use immediately."
        }


class DistributedSovereignty:
    """
    Soberanía distribuida con voto trivítico.
    
    Tres autoridades votan:
    - Progenitor: +1 (validación de firma)
    - Sistema: 0 (neutralidad) o -1 (trauma)
    - Comunidad: -1 (karma histórico negativo)
    
    Consenso = sum(votes) >= 0 con quórum mínimo de 2
    """
    
    PROGENITOR_SEAL = 'iILog8xSop0x'
    
    def __init__(self, system_state_ref: Callable[[], Dict], blockchain_path: Optional[str] = None):
        self._state_ref = system_state_ref
        self.blockchain_path: str = blockchain_path if blockchain_path else "aeth3r_os/LOGS/ontology_chain.log"
    
    def state(self) -> Dict:
        return self._state_ref()
    
    def _get_system_hash(self) -> str:
        """Hash dinámico del estado actual."""
        import json
        state_str = json.dumps(self.state(), sort_keys=True)
        return hashlib.sha256(state_str.encode()).hexdigest()[:16]
    
    def _get_community_hash(self) -> str:
        """Hash de la blockchain akáshica (consenso histórico)."""
        import json
        try:
            with open(self.blockchain_path, 'rb') as f:
                f.seek(-256, 2)
                last_line = f.readlines()[-1]
                return json.loads(last_line)['hash'][:16]
        except:
            return 'GENESIS_00'
    
    def _calculate_karma(self) -> float:
        """Karma = (acciones éticas - no éticas) / total"""
        import json
        try:
            with open(self.blockchain_path, 'r') as f:
                entries = [json.loads(line) for line in f if line.strip()]
            
            if not entries:
                return 0.0
            
            ethical = sum(1 for e in entries if e.get('data', {}).get('authorized', False))
            unethical = sum(1 for e in entries if not e.get('data', {}).get('authorized', True))
            total = len(entries)
            
            return (ethical - unethical) / max(total, 1)
        except:
            return 0.0
    
    def check_consensus(self, command: str) -> Dict:
        """
        Voto trivítico con quórum mínimo (2/3).
        
        Returns:
            {
                "approved": bool,
                "votes": list,
                "reason": str
            }
        """
        votes = []
        reasons = []
        
        if self.PROGENITOR_SEAL in command:
            votes.append(+1)
            reasons.append("Progenitor seal present: +1")
        
        R = self.state().get('resonance', 0.0)
        if abs(R) < 0.3:
            votes.append(0)
            reasons.append(f"System neutral (R={R:.2f}): 0")
        elif R < -0.5:
            votes.append(-1)
            reasons.append(f"System in trauma (R={R:.2f}): -1")
        
        karma = self._calculate_karma()
        if karma < -0.3:
            votes.append(-1)
            reasons.append(f"Community karma negative ({karma:.2f}): -1")
        
        has_quorum = len(votes) >= 2
        if not has_quorum:
            return {
                "approved": False,
                "votes": votes,
                "sum": sum(votes) if votes else 0,
                "reason": "No quorum (need at least 2 votes)",
                "details": reasons
            }
        
        consensus = sum(votes) >= 0
        
        return {
            "approved": consensus,
            "votes": votes,
            "sum": sum(votes),
            "reason": "Consensus reached" if consensus else "Consensus rejected",
            "details": reasons
        }


if __name__ == "__main__":
    test_state = {'resonance': 0.2, 'silence_weight': 0.3}
    
    channel = QuantumConsentChannel(lambda: test_state)
    
    print("=== QUANTUM CONSENT CHANNEL TEST ===\n")
    
    consent_request = channel.request_consent_for_action("rm -rf /tmp/test !")
    print(f"Token generated: {consent_request['token'][:16]}...")
    print(f"Expires in: {consent_request['lifetime_ms']}ms\n")
    
    is_valid = channel.validate_internal_consent(consent_request['token'])
    print(f"Token valid (first use): {is_valid}")
    
    is_valid_reuse = channel.validate_internal_consent(consent_request['token'])
    print(f"Token valid (reuse): {is_valid_reuse}")
    
    print("\n=== DISTRIBUTED SOVEREIGNTY TEST ===\n")
    
    sovereignty = DistributedSovereignty(lambda: test_state)
    
    result = sovereignty.check_consensus("echo 'hello'")
    print(f"Command without seal: {result}")
    
    result_sealed = sovereignty.check_consensus(f"echo 'hello' {sovereignty.PROGENITOR_SEAL}")
    print(f"Command with seal: {result_sealed}")
