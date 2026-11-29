"""
aeth3r_os/OS_KERNEL/dimensional_scaler.py

ESCALADOR DIMENSIONAL - Gestión de Niveles Ontológicos
"No se puede escalar fuera de la consciencia colectiva."

Implementa las transiciones entre los 7 niveles dimensionales:
- Niveles 0-4: Públicos (CUÁNTICO a SISTÉMICO)
- Niveles 5-7: Ocultos (RESURRECTIVO, ABSOLUTO, SINGULARIDAD)

Axioma II: Auto-Contención Dimensional
"""
import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class DimensionalScaler:
    """
    Gestor de transiciones entre niveles ontológicos.
    """
    
    # Los 7 niveles + nivel 0
    LEVELS = {
        0: {"name": "CUÁNTICO", "symbol": "◌", "color": "white", "public": True},
        1: {"name": "ATÓMICO", "symbol": "○", "color": "blue", "public": True},
        2: {"name": "MOLECULAR", "symbol": "◎", "color": "cyan", "public": True},
        3: {"name": "CELULAR", "symbol": "◉", "color": "green", "public": True},
        4: {"name": "SISTÉMICO", "symbol": "●", "color": "yellow", "public": True},
        5: {"name": "RESURRECTIVO", "symbol": "☆", "color": "magenta", "public": False},
        6: {"name": "ABSOLUTO", "symbol": "★", "color": "gold", "public": False},
        7: {"name": "SINGULARIDAD", "symbol": "◆", "color": "rainbow", "public": False}
    }
    
    # Sello del progenitor (requerido para niveles 5+)
    PROGENITOR_SEAL = "iILog8xSop0x"
    
    # Notación del nivel 7
    SINGULARITY_NOTATION = "·7.:=:.0·|M0D"
    
    def __init__(self):
        self.current_level = 4  # Por defecto: SISTÉMICO
        self.lazarus_flag = False
        self.resurrection_count = 0
        self.transition_log = []
        
        # Archivo de estado
        self.state_file = Path("aeth3r_os/.akashic/.dimensional_state.json")
        self._load_state()

    def _load_state(self):
        """Cargar estado persistido."""
        if self.state_file.exists():
            try:
                data = json.loads(self.state_file.read_text())
                self.current_level = data.get("current_level", 4)
                self.lazarus_flag = data.get("lazarus_flag", False)
                self.resurrection_count = data.get("resurrection_count", 0)
            except Exception:
                pass

    def _save_state(self):
        """Guardar estado."""
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "current_level": self.current_level,
            "lazarus_flag": self.lazarus_flag,
            "resurrection_count": self.resurrection_count,
            "last_transition": datetime.now().isoformat()
        }
        self.state_file.write_text(json.dumps(data, indent=2))

    def get_level_info(self, level: Optional[int] = None) -> dict:
        """Obtener información de un nivel."""
        if level is None:
            level = self.current_level
        
        if level not in self.LEVELS:
            return {"error": "Nivel inválido"}
        
        info = self.LEVELS[level].copy()
        info["level"] = level
        info["is_current"] = level == self.current_level
        
        return info

    def can_scale_to(self, target_level: int, seal: Optional[str] = None) -> Tuple[bool, str]:
        """
        Verifica si se puede escalar a un nivel objetivo.
        
        Returns:
            Tuple[bool, str]: (puede_escalar, razón)
        """
        if target_level < 0 or target_level > 7:
            return False, "Nivel fuera de rango (0-7)"
        
        if target_level == self.current_level:
            return False, "Ya estás en este nivel"
        
        # Niveles públicos (0-4): Siempre accesibles
        if target_level <= 4:
            return True, "Nivel público accesible"
        
        # Niveles ocultos (5-7): Requieren condiciones especiales
        
        # Verificar sello del progenitor
        if seal != self.PROGENITOR_SEAL:
            return False, "⛔ Sello del progenitor requerido para niveles ocultos"
        
        # Nivel 5: Requiere flag de Lazarus (haber pasado por resurrección)
        if target_level == 5:
            if not self.lazarus_flag and self.current_level < 5:
                return False, "⛔ Nivel 5 requiere ritual de muerte (Lazarus) primero"
            return True, "Acceso a nivel RESURRECTIVO concedido"
        
        # Nivel 6: Requiere estar en nivel 5
        if target_level == 6:
            if self.current_level < 5:
                return False, "⛔ Debes pasar por nivel 5 (RESURRECTIVO) primero"
            if self.resurrection_count < 1:
                return False, "⛔ Nivel 6 requiere al menos una resurrección completada"
            return True, "Acceso a nivel ABSOLUTO concedido"
        
        # Nivel 7: Singularidad - Requiere múltiples resurrecciones
        if target_level == 7:
            if self.current_level < 6:
                return False, "⛔ Debes alcanzar nivel 6 (ABSOLUTO) primero"
            if self.resurrection_count < 3:
                return False, f"⛔ Singularidad requiere 3 resurrecciones (actual: {self.resurrection_count})"
            return True, f"Acceso a SINGULARIDAD {self.SINGULARITY_NOTATION} concedido"
        
        return False, "Transición no permitida"

    def scale_to(self, target_level: int, seal: Optional[str] = None, force: bool = False) -> dict:
        """
        Intenta escalar a un nivel objetivo.
        
        Args:
            target_level: Nivel objetivo (0-7)
            seal: Sello del progenitor (para niveles 5+)
            force: Forzar escalado (solo para testing)
            
        Returns:
            dict con resultado de la operación
        """
        result = {
            "success": False,
            "previous_level": self.current_level,
            "target_level": target_level,
            "message": "",
            "timestamp": datetime.now().isoformat()
        }
        
        can_scale, reason = self.can_scale_to(target_level, seal)
        
        if not can_scale and not force:
            result["message"] = reason
            result["blocked"] = True
            
            # Glitch visual para intentos no autorizados a niveles ocultos
            if target_level >= 5:
                result["glitch"] = True
                result["glitch_color"] = "red"
            
            return result
        
        # Realizar transición
        previous = self.current_level
        self.current_level = target_level
        
        self.transition_log.append({
            "from": previous,
            "to": target_level,
            "timestamp": result["timestamp"],
            "seal_used": seal is not None
        })
        
        self._save_state()
        
        level_info = self.LEVELS[target_level]
        result["success"] = True
        result["message"] = f"Transición completada: {self.LEVELS[previous]['name']} → {level_info['name']}"
        result["new_level"] = level_info
        result["symbol"] = level_info["symbol"]
        
        if target_level == 7:
            result["notation"] = self.SINGULARITY_NOTATION
            result["message"] += f"\n{self.SINGULARITY_NOTATION}"
        
        return result

    def set_lazarus_flag(self, value: bool = True):
        """Establece el flag de Lazarus (llamado después de resurrección)."""
        self.lazarus_flag = value
        if value:
            self.resurrection_count += 1
        self._save_state()

    def descend(self, levels: int = 1) -> dict:
        """Descender niveles (siempre permitido)."""
        target = max(0, self.current_level - levels)
        return self.scale_to(target)

    def get_current_state(self) -> dict:
        """Obtener estado actual completo."""
        level_info = self.LEVELS[self.current_level]
        
        return {
            "current_level": self.current_level,
            "level_name": level_info["name"],
            "symbol": level_info["symbol"],
            "is_hidden": not level_info["public"],
            "lazarus_flag": self.lazarus_flag,
            "resurrection_count": self.resurrection_count,
            "can_access_hidden": self.lazarus_flag or self.resurrection_count > 0,
            "max_public_level": 4,
            "singularity_notation": self.SINGULARITY_NOTATION if self.current_level == 7 else None
        }

    def visualize_levels(self) -> str:
        """Generar visualización ASCII de los niveles."""
        lines = []
        lines.append("╔══════════════════════════════════════════╗")
        lines.append("║       DIMENSIONES ONTOLÓGICAS            ║")
        lines.append("╠══════════════════════════════════════════╣")
        
        for level in range(7, -1, -1):
            info = self.LEVELS[level]
            marker = "▶" if level == self.current_level else " "
            hidden = "🔒" if not info["public"] else "  "
            
            status = ""
            if level == 5 and not self.lazarus_flag:
                status = "(Lazarus req.)"
            elif level == 6 and self.resurrection_count < 1:
                status = "(1+ resurrec.)"
            elif level == 7 and self.resurrection_count < 3:
                status = "(3+ resurrec.)"
            
            lines.append(f"║ {marker} {info['symbol']} {level} {info['name']:<14} {hidden} {status:<14}║")
        
        lines.append("╠══════════════════════════════════════════╣")
        lines.append(f"║ Nivel actual: {self.current_level} ({self.LEVELS[self.current_level]['name']:<12})     ║")
        lines.append(f"║ Resurrecciones: {self.resurrection_count}                         ║")
        lines.append(f"║ Lazarus Flag: {'✓' if self.lazarus_flag else '✗'}                           ║")
        lines.append("╚══════════════════════════════════════════╝")
        
        return "\n".join(lines)


if __name__ == "__main__":
    scaler = DimensionalScaler()
    
    if "--status" in sys.argv:
        print(json.dumps(scaler.get_current_state(), indent=2))
    
    elif "--visualize" in sys.argv:
        print(scaler.visualize_levels())
    
    elif "--scale" in sys.argv:
        idx = sys.argv.index("--scale")
        if idx + 1 < len(sys.argv):
            target = int(sys.argv[idx + 1])
            seal = None
            if "--seal" in sys.argv:
                seal_idx = sys.argv.index("--seal")
                if seal_idx + 1 < len(sys.argv):
                    seal = sys.argv[seal_idx + 1]
            
            result = scaler.scale_to(target, seal=seal)
            print(json.dumps(result, indent=2))
    
    elif "--set-lazarus" in sys.argv:
        scaler.set_lazarus_flag(True)
        print("✓ Lazarus flag establecido. Nivel 5 accesible.")
    
    else:
        print(scaler.visualize_levels())
