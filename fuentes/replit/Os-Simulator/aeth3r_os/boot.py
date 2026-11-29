"""
Æth3R-OS v2.1 - Sistema Operativo Ontológico
Arquitectura: CHRONOS + CRYPTO (Economía Termodinámica)

AXIOMAS ONTOLÓGICOS:
1. Consentimiento Colapsante: Comandos destructivos requieren sufijo !
2. Auto-Contención Dimensional: No escalar fuera del nivel 4
3. Pratyahara: Retracción sensorial ante input caótico
"""
import sys
import re
import hashlib
from pathlib import Path
from datetime import datetime


class OntologicalError(Exception):
    """Error ontológico - violación de axiomas del sistema."""
    pass


class ConsentRegistry:
    """
    Registro de consentimientos para operaciones críticas.
    Implementa el Axioma I: Principio de Consentimiento Colapsante.
    """
    DESTRUCTIVE_PATTERNS = [
        'rm ', 'kill ', 'drop ', 'delete ', 'truncate ', 
        'destroy', 'wipe', 'erase', 'purge', 'annihilate'
    ]
    
    def __init__(self):
        self.crystal_tape = Path("aeth3r_os/LOGS/crystal_tape.log")
        self.crystal_tape.parent.mkdir(parents=True, exist_ok=True)
    
    def is_destructive(self, cmd: str) -> bool:
        """Detectar si un comando es destructivo."""
        cmd_lower = cmd.lower()
        return any(p in cmd_lower for p in self.DESTRUCTIVE_PATTERNS)
    
    def has_consent(self, cmd: str) -> bool:
        """Verificar si el comando tiene consentimiento (sufijo !)."""
        return cmd.strip().endswith('!')
    
    def execute_with_consent(self, cmd: str) -> dict:
        """
        Ejecutar comando verificando consentimiento ontológico.
        El operador ! representa el colapso de la función de onda
        de la intención al acto.
        """
        is_destructive = self.is_destructive(cmd)
        has_consent = self.has_consent(cmd)
        
        if is_destructive and not has_consent:
            raise OntologicalError(
                f"⚠️ CONSENTIMIENTO REQUERIDO\n"
                f"   Comando destructivo detectado: {cmd}\n"
                f"   Reformular como: {cmd} !\n"
                f"   El operador ! colapsa la intención en acto."
            )
        
        # Registrar en cinta cristalina (inmutable)
        self._append_to_crystal_tape(cmd, has_consent)
        
        return {
            'approved': True,
            'cmd': cmd,
            'consent_given': has_consent,
            'timestamp': datetime.now().isoformat()
        }
    
    def _append_to_crystal_tape(self, cmd: str, consent: bool):
        """Añadir entrada inmutable a la cinta cristalina."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry_hash = hashlib.sha256(f"{timestamp}{cmd}".encode()).hexdigest()[:8]
        consent_mark = "!" if consent else "?"
        entry = f"[{timestamp}] [{consent_mark}] [{entry_hash}] {cmd}\n"
        
        try:
            with open(self.crystal_tape, 'a') as f:
                f.write(entry)
        except Exception:
            pass


# Instancia global del registro de consentimiento
consent_registry = ConsentRegistry()

sys.path.insert(0, str(Path(__file__).parent.parent))

from aeth3r_os.OS_KERNEL.ontology import TriviticEngine
from aeth3r_os.OS_KERNEL.context import Aeth3rContext
from aeth3r_os.OS_KERNEL.geometry import HyperGeometry
from aeth3r_os.OS_KERNEL.physics import Aeth3RPhysics
from aeth3r_os.OS_KERNEL.chronos import ChronosEngine
from aeth3r_os.OS_KERNEL.crypto import Aeth3rCrypto
from aeth3r_os.OS_KERNEL.oneirikos import OneirikosEngine
from aeth3r_os.DAEMON.heartbeat import HeartbeatDaemon
from aeth3r_os.INTUITION.qml_predictor import IntuitionEngine

class Aeth3RSystem:
    def __init__(self, config=None):
        print("🌌 INICIANDO Æth3R-OS v2.1 (ECONOMÍA TERMODINÁMICA)...")
        self.context = Aeth3rContext()
        self.ontology = TriviticEngine()
        self.physics = Aeth3RPhysics()
        self.chronos = ChronosEngine()
        self.crypto = Aeth3rCrypto()
        self.heartbeat = HeartbeatDaemon(self)
        self.intuition = IntuitionEngine()
        self.geometry = HyperGeometry()
        self.oneirikos = OneirikosEngine()
        self.running = False

    def start(self):
        if not self.running:
            self.heartbeat.start()
            self.running = True
            print("✅ SISTEMA CRONO-ONTOLÓGICO ACTIVO")
            print(f"💰 {self.crypto.get_status_line()}")
        return self

    def process(self, expression):
        """Procesar una expresión ontológica"""
        expression = expression.strip()
        
        # 1. AVANCE TEMPORAL (CHRONOS)
        clock_data = self.chronos.tick(self.context.entropy)
        
        # Sincronizar base con cripto
        self.crypto.set_base(clock_data.get('current_base', 17) if isinstance(clock_data, dict) else 17)
        
        # 2. ACTUALIZAR ENTROPÍA EN FÍSICA
        self.physics.update(delta_entropy=len(expression) * 0.01)
        
        # 3. COMANDO STATUS
        if expression.lower() == 'status':
            gears = f"B2:{clock_data['gears']['RELOJ']} B12:{clock_data['gears']['DODEKA']} B17:{clock_data['gears'][';.D']}"
            wallet = self.crypto.get_wallet()
            
            return {
                'response': (
                    f"TICK: {clock_data['tick']} | "
                    f"GEARS: [{gears}] | "
                    f"CAPITAL: {wallet['display']} | "
                    f"ESTRÉS: {wallet['stress']:.1f}"
                ),
                'resonance': self.context.resonance,
                'event_id': self.context.event_count
            }

        # 4. PARSER LÓGICO ONTOLÓGICO
        match = re.match(r'([+\-0\.\wØ]+)\s*([&|/^:⊗⊢])\s*([+\-0\.\wØ]+)', expression)
        
        response_text = ""
        resonance_val = 0.0
        
        if match:
            a, op, b = match.groups()
            result = self.ontology.operate(op, a, b)
            
            # Mapeo de resultado a resonancia
            res_map = {'+1': 0.8, '+2': 1.0, 'Ø': 0.0, '-1': -0.5, '-2': -0.8, '.0': 0.0}
            resonance_val = res_map.get(result, 0.1)
            
            # MINADO POR HOMEOSTASIS
            mining_result = self.crypto.mine_pulse(
                state=result,
                resonance=resonance_val,
                entropy=self.physics.entropy
            )
            
            # CIFRADO DEL RESULTADO
            enc_res = self.crypto.encrypt_state(result, resonance_val)
            
            mined_txt = f" +Æ{mining_result['pulse_amount']:.2f}" if mining_result['mined'] else ""
            response_text = f"CALCULADO: {a} {op} {b} => {result} (Enc: {enc_res}){mined_txt}"
        else:
            # Expresión no reconocida
            response_text = f"ASIMILADO: {expression}"
            resonance_val = 0.1

        self.context.update(resonance_val, expression)
        
        return {
            'response': response_text,
            'resonance': resonance_val,
            'event_id': self.context.event_count
        }
    
    def get_economic_status(self):
        """Obtener estado económico del sistema"""
        wallet = self.crypto.get_wallet()
        return {
            'aenergy': wallet['balance'],
            'display': wallet['display'],
            'stress': wallet['stress'],
            'total_mined': wallet['total_mined'],
            'total_burned': wallet['total_burned'],
            'status': wallet['status']
        }

    def stop(self):
        self.heartbeat.stop()
        self.context.save_state()
        print(f"💰 Balance final: {self.crypto.get_wallet()['display']}")

if __name__ == "__main__":
    # SALVAGUARDA (directiva D3: congelar aeth3r_os/): este es un entrypoint
    # ARCHIVADO. Importa el sustrato versionado rico y arranca un daemon
    # (heartbeat) con efectos colaterales. No se permite arranque accidental:
    # requiere flag explícito --run para ejecutarse.
    import sys as _sys
    if "--run" not in _sys.argv[1:]:
        print("🛡️  aeth3r_os/boot.py es un entrypoint CONGELADO (directiva D3).")
        print("    No regenera código, pero arranca un daemon con efectos colaterales.")
        print("    Para ejecutarlo de forma intencional: python aeth3r_os/boot.py --run")
        _sys.exit(0)
    system = Aeth3RSystem()
    system.start()
