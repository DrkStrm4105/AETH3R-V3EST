"""
MULTIBASE CONSENT INTEGRATOR v3.0
═════════════════════════════════

Conecta el sistema de consentimiento multinivel con DimensionalScaler existente.

Cada base representa una capa de realidad con reglas de consentimiento diferentes:
- Base 2:  Nivel 0 (Hardware) - Físico (si/no)
- Base 3:  Nivel 1 (Kernel) - Ternario (-1, 0, +1)
- Base 5:  Nivel 2 (Lenguaje) - Bio-señales
- Base 7:  Nivel 3 (Ontología) - Estados trivíticos
- Base 8:  Nivel 4 (Colectivo) - Consenso distribuido
- Base 13: Nivel 5 (Akasha) - Karma histórico
- Base 17: Nivel 6 (Resurrección) - Sello místico

Si UNA base rechaza, el comando es bloqueado.
"""

import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional

sys.path.insert(0, str(Path(__file__).parent))


class MultibaseConsent:
    """
    Consentimiento multinivel integrado con arquitectura dimensional existente.
    """
    
    MYSTIC_SEAL = 'MN3m027nE;'
    PROGENITOR_SEAL = 'iILog8xSop0x'
    
    def __init__(self, system_state_ref: Callable[[], Dict], dimensional_scaler=None):
        self._state_ref = system_state_ref
        self._scaler = dimensional_scaler
        
        self.base_rules = {
            2: ('hardware', self._base2_hardware_consent),
            3: ('kernel', self._base3_kernel_consent),
            5: ('bio', self._base5_bio_consent),
            7: ('ontology', self._base7_ontology_consent),
            8: ('collective', self._base8_collective_consent),
            13: ('akasha', self._base13_akasha_consent),
            17: ('mystic', self._base17_mystic_consent),
        }
    
    def state(self) -> Dict:
        return self._state_ref()
    
    @property
    def scaler(self):
        if self._scaler is None:
            try:
                from dimensional_scaler import DimensionalScaler
                self._scaler = DimensionalScaler()
            except ImportError:
                self._scaler = None
        return self._scaler
    
    def _base2_hardware_consent(self, cmd: str) -> Dict:
        """
        Base 2: ¿El hardware permite esta operación?
        
        Verifica recursos del sistema (CPU, memoria, disco).
        """
        try:
            import psutil
            cpu_ok = psutil.cpu_percent(interval=0.1) < 95
            mem_ok = psutil.virtual_memory().percent < 95
            disk_ok = psutil.disk_usage('/').percent < 95
            
            approved = cpu_ok and mem_ok and disk_ok
            
            return {
                "base": 2,
                "name": "hardware",
                "approved": approved,
                "reason": "Resources available" if approved else "System resources critical"
            }
        except ImportError:
            return {"base": 2, "name": "hardware", "approved": True, "reason": "psutil not available, assuming OK"}
    
    def _base3_kernel_consent(self, cmd: str) -> Dict:
        """
        Base 3: ¿El kernel está en estado permitido?
        
        w_s determina el estado:
        - w_s > 0.8: Durmiendo (no ejecutar destructivos)
        - w_s < 0.2: Alerta máxima
        - 0.2 <= w_s <= 0.8: Normal
        """
        w_s = self.state().get('silence_weight', 0.1)
        
        is_destructive = any(kw in cmd.lower() for kw in ['rm', 'delete', 'destroy', 'kill'])
        
        if w_s > 0.8 and is_destructive:
            return {
                "base": 3,
                "name": "kernel",
                "approved": False,
                "reason": f"System sleeping (w_s={w_s:.2f}), destructive commands blocked"
            }
        
        return {
            "base": 3,
            "name": "kernel",
            "approved": True,
            "reason": f"Kernel state normal (w_s={w_s:.2f})"
        }
    
    def _base5_bio_consent(self, cmd: str) -> Dict:
        """
        Base 5: ¿El comando respeta la bio-señal?
        
        Verifica si el comando modifica archivos sensibles del biomonitor.
        """
        bio_sensitive_paths = ['biomonitor', 'heartbeat', 'pulse', 'vital']
        
        is_bio_access = any(path in cmd.lower() for path in bio_sensitive_paths)
        
        if is_bio_access and not cmd.endswith('!'):
            return {
                "base": 5,
                "name": "bio",
                "approved": False,
                "reason": "Bio-sensitive path access requires explicit consent (!)"
            }
        
        return {
            "base": 5,
            "name": "bio",
            "approved": True,
            "reason": "Bio-signals respected"
        }
    
    def _base7_ontology_consent(self, cmd: str) -> Dict:
        """
        Base 7: ¿El comando es coherente con los 7 estados ontológicos?
        
        Estados: ⊗ (conflicto), ⊢ (inferencia), .0 (vacío), -1, +1, +2, -2
        """
        R = self.state().get('resonance', 0.0)
        
        in_conflict = abs(R) > 0.9
        
        if in_conflict and not cmd.endswith('!'):
            return {
                "base": 7,
                "name": "ontology",
                "approved": False,
                "reason": f"System in ontological conflict (R={R:.2f}), '!' required"
            }
        
        return {
            "base": 7,
            "name": "ontology",
            "approved": True,
            "reason": f"Ontological state coherent (R={R:.2f})"
        }
    
    def _base8_collective_consent(self, cmd: str) -> Dict:
        """
        Base 8: ¿Hay consenso colectivo?
        
        Delega a DistributedSovereignty para voto trivítico.
        """
        try:
            from quantum_consent import DistributedSovereignty
            sovereignty = DistributedSovereignty(self._state_ref)
            result = sovereignty.check_consensus(cmd)
            
            return {
                "base": 8,
                "name": "collective",
                "approved": result['approved'],
                "reason": result['reason'],
                "details": result.get('details', [])
            }
        except ImportError:
            return {
                "base": 8,
                "name": "collective",
                "approved": True,
                "reason": "Sovereignty module not available, assuming consent"
            }
    
    def _base13_akasha_consent(self, cmd: str) -> Dict:
        """
        Base 13: ¿El karma permite esto?
        
        Si la blockchain tiene karma muy negativo, bloquear destructivos.
        """
        try:
            from quantum_consent import DistributedSovereignty
            sovereignty = DistributedSovereignty(self._state_ref)
            karma = sovereignty._calculate_karma()
            
            is_destructive = any(kw in cmd.lower() for kw in ['rm', 'delete', 'destroy', 'kill', 'drop'])
            
            if karma < -0.5 and is_destructive:
                return {
                    "base": 13,
                    "name": "akasha",
                    "approved": False,
                    "reason": f"Karma too negative ({karma:.2f}), destructive actions blocked"
                }
            
            return {
                "base": 13,
                "name": "akasha",
                "approved": True,
                "reason": f"Karma acceptable ({karma:.2f})"
            }
        except ImportError:
            return {"base": 13, "name": "akasha", "approved": True, "reason": "Akasha not available"}
    
    def _base17_mystic_consent(self, cmd: str) -> Dict:
        """
        Base 17: ¿El comando está sellado místicamente?
        
        Para operaciones de nivel 5+, requiere sello MN3m027nE;
        """
        if self.scaler:
            current_level = self.scaler.get_current_state().get('current_level', 4)
            
            if current_level >= 5:
                if self.MYSTIC_SEAL not in cmd and self.PROGENITOR_SEAL not in cmd:
                    return {
                        "base": 17,
                        "name": "mystic",
                        "approved": False,
                        "reason": f"Level {current_level} requires mystic seal"
                    }
        
        return {
            "base": 17,
            "name": "mystic",
            "approved": True,
            "reason": "Mystic seal not required or present"
        }
    
    def multilayer_consent(self, cmd: str) -> Dict:
        """
        Consentimiento atraviesa todas las bases.
        Si UNA base rechaza, el comando es bloqueado.
        
        Returns:
            {
                "approved": bool,
                "rejections": list of bases that rejected,
                "approvals": list of bases that approved,
                "details": full results per base
            }
        """
        results = []
        approvals = []
        rejections = []
        
        for base, (name, consent_func) in self.base_rules.items():
            try:
                result = consent_func(cmd)
                results.append(result)
                
                if result['approved']:
                    approvals.append(f"Base{base}:{name}")
                else:
                    rejections.append(f"Base{base}:{name} - {result['reason']}")
            except Exception as e:
                results.append({
                    "base": base,
                    "name": name,
                    "approved": True,
                    "reason": f"Error checking consent: {str(e)}, defaulting to approve"
                })
                approvals.append(f"Base{base}:{name} (error-pass)")
        
        all_approved = len(rejections) == 0
        
        return {
            "approved": all_approved,
            "approvals": approvals,
            "rejections": rejections,
            "details": results
        }
    
    def get_consent_summary(self, cmd: str) -> str:
        """Resumen legible del estado de consentimiento."""
        result = self.multilayer_consent(cmd)
        
        lines = [
            "╔═══════════════════════════════════════╗",
            "║    MULTIBASE CONSENT ANALYSIS         ║",
            "╠═══════════════════════════════════════╣",
        ]
        
        for detail in result['details']:
            icon = "✅" if detail['approved'] else "❌"
            lines.append(f"║  {icon} Base{detail['base']:2d} ({detail['name']:8s}): {detail['reason'][:30]:<30} ║")
        
        lines.append("╠═══════════════════════════════════════╣")
        
        if result['approved']:
            lines.append("║  🌟 QUANTUM CONSENT ACHIEVED          ║")
        else:
            lines.append("║  ⛔ CONSENT DENIED                    ║")
        
        lines.append("╚═══════════════════════════════════════╝")
        
        return '\n'.join(lines)


if __name__ == "__main__":
    test_state = {'resonance': 0.2, 'silence_weight': 0.3}
    
    multibase = MultibaseConsent(lambda: test_state)
    
    print("=== MULTIBASE CONSENT TEST ===\n")
    
    print(multibase.get_consent_summary("echo 'hello'"))
    print()
    
    print(multibase.get_consent_summary("rm -rf /tmp/test !"))
