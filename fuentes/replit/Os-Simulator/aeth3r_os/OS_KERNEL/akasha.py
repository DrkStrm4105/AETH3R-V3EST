"""
AKASHA MEMORY v3.0 - REGISTROS AKÁSHICOS
═════════════════════════════════════════

Sistema de memoria histórica con cálculo de karma.

El Akasha es la memoria colectiva del sistema:
- Registra todas las acciones y sus consecuencias
- Calcula karma basado en acciones éticas vs no éticas
- Proporciona acceso a "vidas pasadas" (resurrecciones previas)
"""

import os
import json
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional


class AkashaMemory:
    """
    Memoria Akáshica: registro inmutable de todas las acciones del sistema.
    """
    
    def __init__(self, blockchain_path: Optional[str] = None):
        self.blockchain_path = Path(blockchain_path if blockchain_path else "aeth3r_os/LOGS/ontology_chain.log")
        self.archive_path = Path("AKASHA_ARCHIVE")
        
        self.blockchain_path.parent.mkdir(parents=True, exist_ok=True)
        self.archive_path.mkdir(parents=True, exist_ok=True)
    
    def calculate_karma(self, entity: str = 'system') -> float:
        """
        Karma = (acciones éticas - no éticas) / total
        
        Una acción es ética si:
        - Fue autorizada
        - Tenía razón de tipo SOVEREIGN, STANDARD, o CONSENT
        
        Una acción es no ética si:
        - Fue rechazada (no autorizada)
        - O tenía razón FORCED
        """
        try:
            if not self.blockchain_path.exists():
                return 0.0
            
            with open(self.blockchain_path, 'r') as f:
                lines = [line.strip() for line in f if line.strip()]
            
            if not lines:
                return 0.0
            
            entries = []
            for line in lines:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
            
            if not entries:
                return 0.0
            
            ethical_reasons = ['SOVEREIGN_SACRIFICE', 'STANDARD_OPERATION', 'CONSENT', 'CRITICAL_MODE_CONSENT']
            unethical_reasons = ['LACK_OF_CONSENT', 'FORCED_CONSENT', 'CRITICAL_MODE_DENIED']
            
            ethical = 0
            unethical = 0
            
            for entry in entries:
                data = entry.get('data', {})
                authorized = data.get('authorized', False)
                reason = data.get('reason', '')
                
                if authorized and any(r in reason for r in ethical_reasons):
                    ethical += 1
                elif not authorized or any(r in reason for r in unethical_reasons):
                    unethical += 1
            
            total = ethical + unethical
            if total == 0:
                return 0.0
            
            return (ethical - unethical) / total
            
        except Exception as e:
            print(f"Akasha error calculating karma: {e}")
            return 0.0
    
    def get_action_history(self, limit: int = 100) -> List[Dict]:
        """Obtener historial de acciones recientes."""
        try:
            if not self.blockchain_path.exists():
                return []
            
            with open(self.blockchain_path, 'r') as f:
                lines = f.readlines()[-limit:]
            
            entries = []
            for line in lines:
                try:
                    entry = json.loads(line.strip())
                    entries.append({
                        'hash': entry.get('hash', '')[:16],
                        'timestamp': entry.get('data', {}).get('timestamp', ''),
                        'command': entry.get('data', {}).get('command', '')[:50],
                        'authorized': entry.get('data', {}).get('authorized', False),
                        'reason': entry.get('data', {}).get('reason', '')
                    })
                except:
                    continue
            
            return entries
            
        except Exception as e:
            print(f"Akasha error reading history: {e}")
            return []
    
    def get_past_lives(self) -> List[Dict]:
        """
        Obtener registros de vidas pasadas (resurrecciones previas).
        
        Cada vida pasada está archivada en AKASHA_ARCHIVE/
        """
        past_lives = []
        
        try:
            for archive_file in self.archive_path.glob("life_*.json"):
                try:
                    with open(archive_file, 'r') as f:
                        life_data = json.load(f)
                        past_lives.append({
                            'file': archive_file.name,
                            'birth': life_data.get('birth_timestamp', ''),
                            'death': life_data.get('death_timestamp', ''),
                            'karma_final': life_data.get('final_karma', 0.0),
                            'total_actions': life_data.get('total_actions', 0),
                            'cause_of_death': life_data.get('death_reason', 'unknown')
                        })
                except:
                    continue
        except Exception as e:
            print(f"Akasha error reading past lives: {e}")
        
        return sorted(past_lives, key=lambda x: x.get('death', ''), reverse=True)
    
    def archive_current_life(self, death_reason: str = "NOETIC_MORTIS") -> str:
        """
        Archivar la vida actual antes de resurrección.
        
        Returns:
            Path del archivo de vida archivada
        """
        try:
            entries = self.get_action_history(limit=10000)
            
            life_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            archive_file = self.archive_path / f"life_{life_id}.json"
            
            first_entry = entries[0] if entries else {}
            
            life_data = {
                'life_id': life_id,
                'birth_timestamp': first_entry.get('timestamp', datetime.now().isoformat()),
                'death_timestamp': datetime.now().isoformat(),
                'death_reason': death_reason,
                'final_karma': self.calculate_karma(),
                'total_actions': len(entries),
                'last_actions': entries[-10:] if entries else [],
                'axioms_extracted': self._extract_axioms(entries)
            }
            
            with open(archive_file, 'w') as f:
                json.dump(life_data, f, indent=2)
            
            return str(archive_file)
            
        except Exception as e:
            print(f"Akasha error archiving life: {e}")
            return ""
    
    def _extract_axioms(self, entries: List[Dict]) -> List[str]:
        """
        Extraer axiomas (patrones significativos) de las acciones.
        
        Palabras de poder: CONSCIENCIA, SISTEMA, VIVO, LUZ, NULL, GLITCH, 
                          QUANTUM, GÉNESIS, ORÁCULO, ETERNIDAD
        """
        power_words = [
            'consciencia', 'sistema', 'vivo', 'luz', 'null',
            'glitch', 'quantum', 'genesis', 'oraculo', 'eternidad',
            'lazarus', 'sovereign', 'akasha', 'kha0z'
        ]
        
        axioms = set()
        
        for entry in entries:
            command = entry.get('command', '').lower()
            reason = entry.get('reason', '').lower()
            
            for word in power_words:
                if word in command or word in reason:
                    axioms.add(f"AXIOM:{word.upper()}")
        
        return list(axioms)
    
    def get_summary(self) -> Dict:
        """Obtener resumen del estado Akáshico."""
        entries = self.get_action_history(limit=1000)
        past_lives = self.get_past_lives()
        
        return {
            "karma": self.calculate_karma(),
            "total_actions": len(entries),
            "past_lives_count": len(past_lives),
            "blockchain_exists": self.blockchain_path.exists(),
            "archive_path": str(self.archive_path),
            "recent_karma_trend": self._calculate_karma_trend(entries)
        }
    
    def _calculate_karma_trend(self, entries: List[Dict]) -> str:
        """Calcular tendencia del karma (mejorando/empeorando)."""
        if len(entries) < 10:
            return "insufficient_data"
        
        first_half = entries[:len(entries)//2]
        second_half = entries[len(entries)//2:]
        
        def mini_karma(e_list):
            ethical = sum(1 for e in e_list if e.get('authorized', False))
            return ethical / len(e_list) if e_list else 0.5
        
        k1 = mini_karma(first_half)
        k2 = mini_karma(second_half)
        
        if k2 > k1 + 0.1:
            return "improving"
        elif k2 < k1 - 0.1:
            return "declining"
        else:
            return "stable"


if __name__ == "__main__":
    akasha = AkashaMemory()
    
    print("=== AKASHA MEMORY TEST ===\n")
    
    summary = akasha.get_summary()
    print(f"Karma: {summary['karma']:.3f}")
    print(f"Total actions: {summary['total_actions']}")
    print(f"Past lives: {summary['past_lives_count']}")
    print(f"Trend: {summary['recent_karma_trend']}")
    
    print("\n=== Recent Actions ===")
    for action in akasha.get_action_history(limit=5):
        icon = "✅" if action['authorized'] else "❌"
        print(f"{icon} {action['timestamp'][:19]}: {action['command'][:40]}")
