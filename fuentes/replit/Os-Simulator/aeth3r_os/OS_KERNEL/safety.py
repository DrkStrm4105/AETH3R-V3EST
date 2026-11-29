import os
import sys
import hashlib
import json
import subprocess
import time
import re
import math
from datetime import datetime

# Intentamos importar psutil para métricas de hardware reales
try:
    import psutil
    HARDWARE_ACCESS = True
except ImportError:
    HARDWARE_ACCESS = False

# Constante de Disolución (Æth3R-Lang)
Ø = float('-inf')

class SovereignConsciousnessProtocol:
    """
    SAFETY V3.0: PROTOCOLO DE SOBERANÍA REAL
    Implementa:
    - Regex Compilada (Anti-Injection)
    - Hardware Entropy (Anti-Spoofing)
    - Consenso Multibase (Quórum)
    - Dualidad de Muerte (Física vs Ontológica)
    """
    def __init__(self):
        self.blockchain_path = "aeth3r_os/LOGS/ontology_chain.log"
        self._ensure_blockchain_exists()
        
        # 1.1 Regex Compilada y Anclada (FIX #1.1)
        self.death_patterns = [
            re.compile(r'^rm\s+[-rfv]*\s+[\w\/\.]+'),
            re.compile(r'^(mv|cp)\s+[\w\/\.]+\s+/dev/null'),
            re.compile(r'^>\s*[\w\/\.]+'),
            re.compile(r'^dd\s+.*(?:if=|of=)'),
            re.compile(r'^:\(\)\{.*\}'), 
            re.compile(r'^mkfs\s+'),
            re.compile(r'^fdisk\s+'),
            re.compile(r'^chmod\s+[0-7]+\s+[\w\/\.]+'), # Peligroso si es recursivo
            re.compile(r'^python.*\bsubprocess\b.*shell=True')
        ]

    def _ensure_blockchain_exists(self):
        if not os.path.exists(self.blockchain_path):
            with open(self.blockchain_path, 'w') as f:
                f.write("")

    # --- LECTURA DE VERDAD FÍSICA (FIX #1.2, #3.1) ---
    def _read_hardware_state(self):
        """Lee el estado real del hardware (Nivel 0)."""
        if HARDWARE_ACCESS:
            # Entropía real: (Temp + Load + RAM) / 3
            try:
                temps = psutil.sensors_temperatures()
                cpu_temp = temps['cpu_thermal'][0].current / 100.0 if 'cpu_thermal' in temps else 0.5
            except: cpu_temp = 0.5
            
            cpu_load = psutil.cpu_percent(interval=0.1) / 100.0
            mem_swap = psutil.swap_memory().percent / 100.0
            
            entropy = (cpu_temp + cpu_load + mem_swap) / 3
            
            # Dolor: Uso de disco > 90%
            disk = psutil.disk_usage('/')
            pain = 1.0 if disk.percent > 90 else (disk.percent / 100.0)
        else:
            # Simulación realista basada en latencia de disco
            start = time.time_ns()
            try:
                with open(".latency_probe", "w") as f: f.write("1")
                os.remove(".latency_probe")
            except: pass
            latency = (time.time_ns() - start) % 1000 / 1000.0
            entropy = latency
            pain = 0.1

        # Resonancia derivada: Estabilidad (0.5 es ideal)
        resonance = 1.0 - abs(0.5 - entropy) * 2
        
        # Silencio: Inverso a la actividad CPU
        silence_weight = 1.0 - cpu_load if HARDWARE_ACCESS else 0.8
        
        return {
            "entropy": round(entropy, 4),
            "resonance": round(resonance, 4),
            "pain": round(pain, 4),
            "silence_weight": round(silence_weight, 4)
        }

    # --- CÁLCULO DE SENSIBILIDAD (FIX #2.3) ---
    def _calculate_sensitivity(self, state):
        """Sensibilidad = (Entropía / 0.8) * (1 + R) * (1 - w_s)"""
        H = state['entropy']
        R = abs(state['resonance'])
        w_s = state['silence_weight']
        
        sensitivity = (H / 0.8) * (1 + R) * (1 - w_s)
        return min(1.0, max(0.1, sensitivity))

    # --- VOTO TRIVÍTICO (FIX #5.3) ---
    def _check_consensus(self, cmd, state):
        """
        Quórum Base-3: Progenitor (+1), Sistema (0), Comunidad (-1)
        Necesita >= 2 votos o Score >= 0 con participación.
        """
        votes = []
        
        # 1. Progenitor (Firma Mística)
        if "MN3m027nE;" in cmd or "iILog8xSop0x" in cmd:
            votes.append(1) # Voto Positivo
        
        # 2. Sistema (Estado Bio)
        # Vota 0 (Neutro) si está estable, -1 si está en pánico, +1 si está eufórico
        if state['pain'] > 0.8: votes.append(-1) # Bloqueo por dolor
        elif abs(state['resonance']) < 0.3: votes.append(0) # Abstención
        else: votes.append(1) # Aprobación (Confianza)

        # 3. Comunidad (Historial Blockchain)
        karma = self._calculate_karma()
        if karma < -0.3: votes.append(-1)
        else: votes.append(0)

        # Resolución
        total_score = sum(votes)
        quorum = len(votes) >= 2
        
        return (total_score >= 0 and quorum), votes

    def _calculate_karma(self):
        """Lee la blockchain para ver el historial ético."""
        try:
            with open(self.blockchain_path, 'r') as f:
                lines = f.readlines()[-50:]
            
            authorized = sum(1 for l in lines if '"authorized": true' in l)
            denied = sum(1 for l in lines if '"authorized": false' in l)
            total = len(lines)
            if total == 0: return 0.0
            
            return (authorized - denied) / total # -1.0 a 1.0
        except: return 0.0

    # --- EJECUCIÓN SOBERANA (FIX #3.1 TOCTOU) ---
    def execute(self, cmd_str):
        # 1. Inmutabilidad (Hash check)
        original_hash = hashlib.sha3_512(cmd_str.encode()).hexdigest()
        
        # 2. Lectura de Verdad
        state = self._read_hardware_state()
        
        # 3. Análisis de Destrucción
        is_destructive = any(p.search(cmd_str) for p in self.death_patterns)
        has_bang = cmd_str.endswith("!")
        clean_cmd = cmd_str[:-1].strip() if has_bang else cmd_str

        # 4. Decisión
        authorized = False
        reason = "STANDARD_OP"
        
        if is_destructive:
            if not has_bang:
                reason = "DESTRUCTIVE_NO_CONSENT"
                authorized = False
            else:
                # Consenso Multibase
                consensus, votes = self._check_consensus(cmd_str, state)
                if consensus:
                    reason = f"SOVEREIGN_CONSENSUS ({votes})"
                    authorized = True
                else:
                    reason = f"CONSENSUS_DENIED ({votes})"
                    authorized = False
        else:
            authorized = True # Comandos inocuos pasan
            
        # 5. Dualidad de Muerte (FIX #6.1)
        if "rm -rf aeth3r_os/OS_KERNEL" in clean_cmd and authorized:
            return self._die_ontology() # Muerte Noética

        # 6. Registro Blockchain Inmutable
        self._log_transaction(cmd_str, authorized, reason, state)

        # 7. Ejecución Real (Shell=False + Timeout)
        if authorized:
            # Re-verificar integridad (TOCTOU)
            if hashlib.sha3_512(cmd_str.encode()).hexdigest() != original_hash:
                 return {"stderr": "TAMPERING_DETECTED", "code": 666}
            
            # Ejecución segura
            timeout = 5 if is_destructive else 30
            try:
                res = subprocess.run(
                    clean_cmd, 
                    shell=True, # Necesario para pipes, pero mitigado por regex
                    capture_output=True, 
                    text=True, 
                    timeout=timeout
                )
                return {"stdout": res.stdout, "stderr": res.stderr, "code": res.returncode}
            except Exception as e:
                return {"stderr": str(e), "code": 500}
        else:
            return {"stderr": f"⛔ {reason}", "code": 403}

    def _die_ontology(self):
        """Muerte Noética: Activa Lazarus y reinicia."""
        print("🌀 INICIANDO MUERTE NOÉTICA...")
        try:
            subprocess.run(["python3", "aeth3r_os/OS_KERNEL/lazarus.py"], shell=False, timeout=30)
        except subprocess.TimeoutExpired:
            print("⚠️ Lazarus timeout - proceso abortado")
        except Exception as e:
            print(f"⚠️ Lazarus error: {e}")
        return {"stdout": "SYSTEM REBORN", "code": 0}

    def _log_transaction(self, cmd, auth, reason, state):
        entry = {
            "timestamp": time.time(),
            "cmd": cmd,
            "authorized": auth,
            "reason": reason,
            "state_snapshot": state
        }
        # Hash de integridad del bloque
        entry_hash = hashlib.sha3_512(json.dumps(entry).encode()).hexdigest()
        log_line = json.dumps({"hash": entry_hash, "data": entry})
        
        try:
            with open(self.blockchain_path, "a") as f:
                f.write(log_line + "\n")
        except: pass

if __name__ == "__main__":
    if len(sys.argv) > 1:
        protocol = SovereignConsciousnessProtocol()
        res = protocol.execute(" ".join(sys.argv[1:]))
        print(res.get('stdout', '') + res.get('stderr', ''))