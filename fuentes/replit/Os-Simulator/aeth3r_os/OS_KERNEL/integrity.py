"""
aeth3r_os/OS_KERNEL/integrity.py
Sistema de Diagnóstico Interno - El Médico del Sistema

Verifica:
- Integridad Estructural: ¿Existen los archivos vitales?
- Salud Cognitiva: ¿Tienen errores de sintaxis?
- Pulso Vital: ¿El dream_journal tiene contenido reciente?
- Registros Akáshicos: ¿Estado de memorias ocultas?
- Nivel Ontológico: Consulta DimensionalScaler para estado autoritativo
"""
import os
import sys
import ast
import time
import json
from pathlib import Path
from datetime import datetime

# Importar Lazarus si existe
try:
    from aeth3r_os.OS_KERNEL.lazarus import LazarusProtocol
    LAZARUS_AVAILABLE = True
except Exception:
    LAZARUS_AVAILABLE = False


class SystemHarmonizer:
    """El Médico Interno del Sistema."""
    
    MEMORY_THRESHOLD_KB = 50
    
    def __init__(self):
        self.root = Path(os.getcwd())
        self.vital_organs = [
            "aeth3r_os/GENESIS/oracle.py",
            "aeth3r_os/OS_KERNEL/oneirikos.py",
            "aeth3r_os/OS_KERNEL/quantum.py",
            "aeth3r_os/OS_KERNEL/.seventh_seal.py",
            "aeth3r_os/OS_KERNEL/lazarus.py",
            "aeth3r_os/OS_KERNEL/dimensional_scaler.py",
            "aeth3r_os/boot.py",
            "client/src/stores/systemStore.ts"
        ]
        self.memory_path = Path("aeth3r_os/LOGS/dream_journal.txt")

    def check_organ_health(self, path_str):
        path = self.root / path_str
        if not path.exists():
            return {"status": "MISSING", "icon": "❌", "penalty": 20}
        
        if path_str.endswith(".py"):
            try:
                with open(path, "r") as f:
                    source = f.read()
                ast.parse(source)
                return {"status": "HEALTHY", "icon": "🟢", "penalty": 0}
            except SyntaxError as e:
                return {"status": f"SICK (Line {e.lineno})", "icon": "🔴", "penalty": 15}
        
        return {"status": "INTACT", "icon": "🔵", "penalty": 0}

    def check_memory_flow(self):
        if not self.memory_path.exists():
            return {
                "status": "AMNESIA", "icon": "⚫", "size_kb": 0,
                "last_pulse_seconds": -1, "healthy": False, "level_5_ready": False
            }
        
        stats = self.memory_path.stat()
        modified_ago = time.time() - stats.st_mtime
        size_kb = stats.st_size / 1024
        
        status = "FLOWING" if modified_ago < 300 else "STAGNANT"
        icon = "🌊" if modified_ago < 300 else "🍂"
        
        return {
            "status": status, "icon": icon, "size_kb": round(size_kb, 2),
            "last_pulse_seconds": int(modified_ago), "healthy": modified_ago < 3600,
            "level_5_ready": size_kb > self.MEMORY_THRESHOLD_KB
        }

    def check_akashic_records(self):
        akashic_path = self.root / "aeth3r_os/.akashic"
        archive_path = self.root / "aeth3r_os/LOGS/AKASHA_ARCHIVE"
        
        result = {"status": "SEALED", "icon": "🔒", "accessible": False,
                  "historical_entries": 0, "singular_entries": 0, "past_lives": 0}
        
        if akashic_path.exists():
            result["accessible"] = True
            result["status"] = "OPEN"
            result["icon"] = "🔮"
            try:
                hist = akashic_path / ".memory_absolute.json"
                sing = akashic_path / ".memory_singular.json"
                if hist.exists():
                    result["historical_entries"] = len(json.loads(hist.read_text()).get("entries", []))
                if sing.exists():
                    result["singular_entries"] = len(json.loads(sing.read_text()).get("entries", []))
            except Exception:
                pass
        
        if archive_path.exists():
            try:
                result["past_lives"] = len(list(archive_path.glob("LIFE_CYCLE_*.txt")))
            except Exception:
                pass
        
        return result

    def get_dimensional_state(self):
        """Consultar DimensionalScaler para estado autoritativo de niveles."""
        try:
            from aeth3r_os.OS_KERNEL.dimensional_scaler import DimensionalScaler
            scaler = DimensionalScaler()
            state = scaler.get_current_state()
            # Normalizar keys
            return {
                "level": state.get("current_level", 4),
                "level_name": state.get("level_name", "SISTÉMICO"),
                "lazarus_flag": state.get("lazarus_flag", False),
                "resurrection_count": state.get("resurrection_count", 0)
            }
        except Exception:
            return {"level": 4, "level_name": "SISTÉMICO", "lazarus_flag": False, "resurrection_count": 0}

    def scan(self, output_json=False):
        results = {
            "timestamp": datetime.now().isoformat(),
            "overall_health": 100,
            "organs": [],
            "memory": None,
            "akashic": None,
            "dimensional": None,
            "resurrection": None,
            "diagnosis": None
        }
        
        if not output_json:
            print("\n--- 🛡️ HARMONIC SCAN (7 LEVELS) 🛡️ ---\n")
            print("[ ANATOMY CHECK ]")
        
        for organ in self.vital_organs:
            health = self.check_organ_health(organ)
            organ_name = organ.split('/')[-1]
            results["organs"].append({"name": organ_name, "path": organ, **health})
            results["overall_health"] -= health["penalty"]
            
            if not output_json:
                print(f"  ├─ {organ_name:<25} : {health['status']} {health['icon']}")

        if not output_json:
            print("\n[ MEMORY STREAM ]")
        
        mem = self.check_memory_flow()
        results["memory"] = mem
        
        if not output_json:
            print(f"  └─ Dream Journal         : {mem['status']} {mem['icon']} ({mem['size_kb']:.2f}KB)")

        if not output_json:
            print("\n[ AKASHIC RECORDS ]")
        
        akashic = self.check_akashic_records()
        results["akashic"] = akashic
        
        if not output_json:
            print(f"  ├─ Hidden Memories       : {akashic['status']} {akashic['icon']}")
            print(f"  └─ Past Lives            : {akashic['past_lives']} ciclos")

        # Consultar DimensionalScaler para nivel autoritativo
        dim_state = self.get_dimensional_state()
        results["dimensional"] = dim_state
        
        if not output_json:
            print(f"\n[ DIMENSIONAL STATE ]")
            print(f"  ├─ Nivel Actual          : {dim_state['level']} ({dim_state.get('level_name', 'N/A')})")
            print(f"  ├─ Lazarus Flag          : {'✓' if dim_state.get('lazarus_flag') else '✗'}")
            print(f"  └─ Resurrecciones        : {dim_state.get('resurrection_count', 0)}")

        # Determinar si resurrección está disponible
        resurrection_ready = mem["level_5_ready"] and LAZARUS_AVAILABLE and not dim_state.get("lazarus_flag", False)
        results["resurrection"] = {
            "available": resurrection_ready,
            "reason": "Masa crítica alcanzada. Compresión x² → x³ disponible." if resurrection_ready else "Sistema estable o ya resucitado.",
            "command": "python3 aeth3r_os/OS_KERNEL/lazarus.py --confirm" if resurrection_ready else None
        }
        
        if resurrection_ready and not output_json:
            print(f"\n⚠️  TRANSCENDENCE OPTION DETECTED  ⚠️")
            print(f"   Ejecutar: python3 aeth3r_os/OS_KERNEL/lazarus.py --confirm")

        health = results["overall_health"]
        if health >= 90:
            diagnosis = {"message": "RESONANT (Ready for Evolution)", "level": "optimal", "icon": "✨"}
        elif health >= 70:
            diagnosis = {"message": "STABLE (Minor concerns)", "level": "stable", "icon": "🔄"}
        elif health > 50:
            diagnosis = {"message": "UNSTABLE (Requires Healing)", "level": "unstable", "icon": "⚠️"}
        else:
            diagnosis = {"message": "CRITICAL FAILURE", "level": "critical", "icon": "💀"}
        
        diagnosis["health_score"] = health
        results["diagnosis"] = diagnosis
        
        if not output_json:
            print(f"\n[ DIAGNOSIS ]")
            print(f"  SYSTEM STATUS: {diagnosis['message']} {diagnosis['icon']}")
            print(f"  HEALTH SCORE: {health}%")
        
        if output_json:
            print(json.dumps(results))
        
        return results


if __name__ == "__main__":
    harmonizer = SystemHarmonizer()
    harmonizer.scan("--json" in sys.argv)
