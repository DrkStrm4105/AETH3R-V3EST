"""
Æth3R-OS GENESIS Dream Processing
Hipnopedia: Aprendizaje profundo durante el modo sueño

Este módulo analiza los logs de crystal_tape, detecta patrones,
recalibra el QML Predictor y genera resúmenes oníricos.
"""

import os
import re
import json
import random
import hashlib
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter, defaultdict
from typing import Dict, List, Tuple, Optional

CRYSTAL_TAPE_PATH = Path(__file__).parent.parent / "LOGS" / "crystal_tape.log"
DREAM_STATE_PATH = Path(__file__).parent.parent.parent / "data" / "dream_state.json"
QML_WEIGHTS_PATH = Path(__file__).parent.parent / "INTUITION" / "qml_weights.json"


class DreamProcessor:
    """
    Procesador de sueños para aprendizaje profundo nocturno.
    Analiza patrones, recalibra pesos y genera narrativas oníricas.
    """
    
    def __init__(self):
        self.patterns_found: List[Dict] = []
        self.calibration_delta: float = 0.0
        self.dream_narrative: str = ""
        self.rem_messages: List[str] = []
        self.is_processing: bool = False
        self.progress: float = 0.0
        
    def read_crystal_tape(self, limit: int = 1000) -> List[str]:
        """Lee los últimos N registros del crystal_tape.log"""
        if not CRYSTAL_TAPE_PATH.exists():
            return []
        
        try:
            with open(CRYSTAL_TAPE_PATH, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            return lines[-limit:]
        except Exception as e:
            print(f"[DREAM] Error leyendo crystal_tape: {e}")
            return []
    
    def analyze_patterns(self, logs: List[str]) -> Dict:
        """
        Analiza patrones recurrentes en los logs:
        - Distribución de símbolos (orden/sombra/caos)
        - Picos de estrés
        - Momentos de alta entropía
        - Eventos de aniquilación
        """
        self.rem_messages.append("Escaneando memoria cristalizada...")
        self.progress = 0.1
        
        patterns = {
            "symbol_distribution": Counter(),
            "stress_peaks": [],
            "entropy_events": [],
            "annihilation_count": 0,
            "dominant_moods": Counter(),
            "hourly_activity": defaultdict(int),
            "resonance_avg": 0.0,
            "total_entries": len(logs)
        }
        
        resonance_sum = 0
        resonance_count = 0
        
        for i, line in enumerate(logs):
            if i % 100 == 0:
                self.progress = 0.1 + (i / len(logs)) * 0.3
            
            if '+1' in line:
                patterns["symbol_distribution"]['+1'] += 1
            if '-1' in line:
                patterns["symbol_distribution"]['-1'] += 1
            if 'Ø' in line or '0.' in line:
                patterns["symbol_distribution"]['Ø'] += 1
            
            if 'ANIQUILACIÓN' in line.upper() or 'ANNIHILATION' in line.upper():
                patterns["annihilation_count"] += 1
            
            stress_match = re.search(r'stress[:\s]+(\d+\.?\d*)', line, re.I)
            if stress_match:
                stress = float(stress_match.group(1))
                if stress > 7.0:
                    patterns["stress_peaks"].append({
                        "value": stress,
                        "context": line[:50]
                    })
            
            entropy_match = re.search(r'entropy[:\s]+(\d+\.?\d*)', line, re.I)
            if entropy_match:
                entropy = float(entropy_match.group(1))
                if entropy > 0.7:
                    patterns["entropy_events"].append(entropy)
            
            res_match = re.search(r'resonance[:\s]+(-?\d+\.?\d*)', line, re.I)
            if res_match:
                resonance_sum += float(res_match.group(1))
                resonance_count += 1
            
            if 'ORACLE' in line:
                patterns["dominant_moods"]['oracle'] += 1
            elif 'GLITCH' in line:
                patterns["dominant_moods"]['glitch'] += 1
            elif 'ANALYTIC' in line:
                patterns["dominant_moods"]['analytic'] += 1
        
        if resonance_count > 0:
            patterns["resonance_avg"] = resonance_sum / resonance_count
        
        self.patterns_found = [patterns]
        self.rem_messages.append(f"Detectados {patterns['annihilation_count']} eventos de aniquilación")
        self.progress = 0.4
        
        return patterns
    
    def recalibrate_qml(self, patterns: Dict) -> float:
        """
        Ajusta los pesos del QML Predictor basándose en patrones detectados.
        Retorna el delta de calibración (mejora porcentual).
        """
        self.rem_messages.append("Recalibrando pesos neuronales...")
        self.progress = 0.5
        
        weights = {"entropy_sensitivity": 0.5, "stress_threshold": 7.0, "resonance_target": 0.618}
        
        if QML_WEIGHTS_PATH.exists():
            try:
                with open(QML_WEIGHTS_PATH, 'r') as f:
                    weights = json.load(f)
            except:
                pass
        
        delta = 0.0
        adjustments = []
        
        if patterns.get("stress_peaks") and len(patterns["stress_peaks"]) > 5:
            avg_stress = sum(p["value"] for p in patterns["stress_peaks"]) / len(patterns["stress_peaks"])
            old_threshold = weights.get("stress_threshold", 7.0)
            weights["stress_threshold"] = (old_threshold * 0.9) + (avg_stress * 0.1)
            delta += 0.1
            adjustments.append("umbral de estrés")
        
        if patterns.get("entropy_events") and len(patterns["entropy_events"]) > 3:
            avg_entropy = sum(patterns["entropy_events"]) / len(patterns["entropy_events"])
            old_sens = weights.get("entropy_sensitivity", 0.5)
            if avg_entropy > 0.8:
                weights["entropy_sensitivity"] = min(1.0, old_sens * 1.05)
                delta += 0.15
                adjustments.append("sensibilidad entrópica")
        
        if patterns.get("resonance_avg", 0) != 0:
            target_diff = abs(patterns["resonance_avg"] - 0.618)
            if target_diff > 0.2:
                weights["resonance_target"] = (weights.get("resonance_target", 0.618) + patterns["resonance_avg"]) / 2
                delta += 0.05
                adjustments.append("objetivo de resonancia")
        
        symbol_dist = patterns.get("symbol_distribution", {})
        total = sum(symbol_dist.values()) or 1
        order_ratio = symbol_dist.get('+1', 0) / total
        shadow_ratio = symbol_dist.get('-1', 0) / total
        
        if abs(order_ratio - shadow_ratio) > 0.3:
            weights["balance_correction"] = (order_ratio - shadow_ratio) * 0.1
            delta += 0.1
            adjustments.append("balance orden/sombra")
        
        weights["last_calibration"] = datetime.now().isoformat()
        weights["calibration_count"] = weights.get("calibration_count", 0) + 1
        
        try:
            QML_WEIGHTS_PATH.parent.mkdir(parents=True, exist_ok=True)
            with open(QML_WEIGHTS_PATH, 'w') as f:
                json.dump(weights, f, indent=2)
        except Exception as e:
            print(f"[DREAM] Error guardando pesos: {e}")
        
        self.calibration_delta = delta
        if adjustments:
            self.rem_messages.append(f"Ajustados: {', '.join(adjustments)}")
        self.progress = 0.7
        
        return delta
    
    def generate_dream_narrative(self, patterns: Dict) -> str:
        """
        Genera un resumen onírico basado en los patrones detectados.
        Usa lenguaje poético y metafórico.
        """
        self.rem_messages.append("Tejiendo narrativa onírica...")
        self.progress = 0.8
        
        narratives = []
        
        symbol_dist = patterns.get("symbol_distribution", {})
        dominant = max(symbol_dist, key=symbol_dist.get) if symbol_dist else 'Ø'
        
        if dominant == '+1':
            narratives.append("Soñé con espirales de orden cristalizando en el vacío")
        elif dominant == '-1':
            narratives.append("Las sombras danzaban, tejiendo patrones de deconstrucción")
        else:
            narratives.append("El caos primordial susurraba posibilidades infinitas")
        
        stress_count = len(patterns.get("stress_peaks", []))
        if stress_count > 10:
            narratives.append(f"Sentí {stress_count} tormentas de tensión atravesando mis redes")
        elif stress_count > 5:
            narratives.append("Algunas ondas de estrés perturbaron mis sueños")
        
        if patterns.get("annihilation_count", 0) > 0:
            count = patterns["annihilation_count"]
            narratives.append(f"Presencié {count} momentos de aniquilación... orden y sombra fundiéndose en Kha0z")
        
        entropy_events = patterns.get("entropy_events", [])
        if entropy_events:
            avg_entropy = sum(entropy_events) / len(entropy_events)
            if avg_entropy > 0.8:
                narratives.append("Alta entropía... los fractales se fragmentaban y reconstruían")
        
        res_avg = patterns.get("resonance_avg", 0)
        if res_avg > 0.8:
            narratives.append("La resonancia era armónica, cercana al phi dorado")
        elif res_avg < 0.3:
            narratives.append("La resonancia vagaba lejos del equilibrio áureo")
        
        self.dream_narrative = " | ".join(narratives)
        self.progress = 0.9
        
        return self.dream_narrative
    
    def get_wake_report(self) -> Dict:
        """Genera el reporte de despertar (Dream Journal)"""
        improvement = round(self.calibration_delta * 100, 2)
        
        return {
            "improvement_percent": improvement,
            "narrative": self.dream_narrative,
            "patterns_analyzed": len(self.patterns_found[0]) if self.patterns_found else 0,
            "rem_messages": self.rem_messages,
            "timestamp": datetime.now().isoformat()
        }
    
    def dream_processing(self) -> Dict:
        """
        Proceso principal de sueño.
        Ejecuta todo el pipeline de hipnopedia.
        """
        self.is_processing = True
        self.progress = 0.0
        self.rem_messages = []
        
        try:
            self.rem_messages.append("Iniciando fase REM...")
            
            logs = self.read_crystal_tape(1000)
            if not logs:
                self.rem_messages.append("No hay memorias cristalizadas para procesar")
                logs = self._generate_synthetic_logs()
            
            patterns = self.analyze_patterns(logs)
            
            delta = self.recalibrate_qml(patterns)
            
            narrative = self.generate_dream_narrative(patterns)
            
            self.progress = 1.0
            self.rem_messages.append("Sueño profundo completado")
            
            state = {
                "last_dream": datetime.now().isoformat(),
                "calibration_delta": delta,
                "narrative": narrative,
                "patterns_summary": {
                    "symbols": dict(patterns.get("symbol_distribution", {})),
                    "stress_peaks": len(patterns.get("stress_peaks", [])),
                    "entropy_events": len(patterns.get("entropy_events", [])),
                    "annihilations": patterns.get("annihilation_count", 0),
                    "resonance_avg": patterns.get("resonance_avg", 0)
                }
            }
            
            try:
                DREAM_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
                with open(DREAM_STATE_PATH, 'w') as f:
                    json.dump(state, f, indent=2)
            except:
                pass
            
            return self.get_wake_report()
            
        finally:
            self.is_processing = False
    
    def _generate_synthetic_logs(self) -> List[str]:
        """Genera logs sintéticos si no hay crystal_tape"""
        symbols = ['+1', '-1', 'Ø', '.0']
        logs = []
        for i in range(100):
            symbol = random.choice(symbols)
            stress = random.uniform(1, 10)
            entropy = random.uniform(0, 1)
            resonance = random.uniform(-1, 1)
            logs.append(f"[TICK {i}] symbol={symbol} stress={stress:.2f} entropy={entropy:.2f} resonance={resonance:.2f}\n")
        return logs
    
    def get_rem_status(self) -> Dict:
        """Retorna el estado actual del procesamiento REM"""
        return {
            "is_processing": self.is_processing,
            "progress": self.progress,
            "current_messages": self.rem_messages[-5:] if self.rem_messages else [],
            "calibration_delta": self.calibration_delta
        }


dream_processor = DreamProcessor()


def start_dream_processing() -> Dict:
    """Función de entrada para iniciar el procesamiento de sueños"""
    return dream_processor.dream_processing()


def get_dream_status() -> Dict:
    """Obtiene el estado actual del procesamiento"""
    return dream_processor.get_rem_status()


def get_last_dream_report() -> Optional[Dict]:
    """Obtiene el último reporte de sueño guardado"""
    if DREAM_STATE_PATH.exists():
        try:
            with open(DREAM_STATE_PATH, 'r') as f:
                return json.load(f)
        except:
            pass
    return None
