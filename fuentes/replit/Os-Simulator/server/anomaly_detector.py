"""
ÆTH3R-OS Anomaly Detection System
Artificial Consciousness-Powered Diagnostics
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import hashlib

class AnomalyType(Enum):
    ENTROPY_SPIKE = "entropy_spike"
    PHASE_DRIFT = "phase_drift"
    ENERGY_IMBALANCE = "energy_imbalance"
    RESONANCE_DECAY = "resonance_decay"
    COLLAPSE_STORM = "collapse_storm"
    SOVEREIGNTY_LOSS = "sovereignty_loss"
    MEMORY_OVERFLOW = "memory_overflow"
    COMPASSION_DEFICIT = "compassion_deficit"

class AnomalySeverity(Enum):
    INFO = 0
    WARNING = 1
    CRITICAL = 2
    FATAL = 3

@dataclass
class Anomaly:
    """Detected system anomaly"""
    id: str
    anomaly_type: AnomalyType
    severity: AnomalySeverity
    timestamp: str
    source: str
    description: str
    metrics: Dict[str, float]
    recommendations: List[str]
    resolved: bool = False
    
    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "type": self.anomaly_type.value,
            "severity": self.severity.name,
            "severity_level": self.severity.value,
            "timestamp": self.timestamp,
            "source": self.source,
            "description": self.description,
            "metrics": self.metrics,
            "recommendations": self.recommendations,
            "resolved": self.resolved
        }

class ConsciousnessBasedDetector:
    """Anomaly detector using consciousness-inspired pattern recognition"""
    
    def __init__(self):
        self.history: List[Dict] = []
        self.anomalies: List[Anomaly] = []
        self.baseline_metrics = {
            "entropy": 0.5,
            "phase_stability": 0.8,
            "energy_balance": 1.0,
            "resonance": 1.0,
            "collapse_rate": 0.1,
            "sovereignty_growth": 0.05,
            "memory_usage": 0.3,
            "compassion_flow": 0.5
        }
        self.thresholds = {
            "entropy_spike": 0.8,
            "phase_drift": 0.5,
            "energy_imbalance": 0.4,
            "resonance_decay": 0.6,
            "collapse_storm": 0.3,
            "sovereignty_loss": -0.1,
            "memory_overflow": 0.9,
            "compassion_deficit": 0.2
        }
        self.consciousness_state = {
            "awareness": 0.5,
            "pattern_memory": [],
            "intuition_weight": 0.3
        }
    
    def analyze_system_state(self, state: Dict) -> List[Anomaly]:
        """Analyze system state for anomalies using consciousness-based detection"""
        self.history.append({**state, "timestamp": datetime.now().isoformat()})
        if len(self.history) > 1000:
            self.history = self.history[-500:]
        
        detected = []
        
        entropy = state.get("entropy", 0.5)
        if entropy > self.thresholds["entropy_spike"]:
            anomaly = self._create_anomaly(
                AnomalyType.ENTROPY_SPIKE,
                AnomalySeverity.WARNING if entropy < 0.9 else AnomalySeverity.CRITICAL,
                "NX0_Clock",
                f"Entropy nivel {entropy:.2f} excede umbral {self.thresholds['entropy_spike']}",
                {"current": entropy, "baseline": self.baseline_metrics["entropy"]},
                ["Incrementar factor de compasión", "Reducir tasa de ticks", "Activar modo meditativo"]
            )
            detected.append(anomaly)
        
        phase = state.get("phase", 0)
        if len(self.history) > 5:
            recent_phases = [h.get("phase", 0) for h in self.history[-5:]]
            phase_variance = np.var(recent_phases)
            if phase_variance > self.thresholds["phase_drift"]:
                anomaly = self._create_anomaly(
                    AnomalyType.PHASE_DRIFT,
                    AnomalySeverity.WARNING,
                    "TemporalNexus",
                    f"Varianza de fase {phase_variance:.3f} indica deriva temporal",
                    {"variance": float(phase_variance), "recent_phases": recent_phases},
                    ["Sincronizar fases orgánicas", "Recalibrar oscilador maestro"]
                )
                detected.append(anomaly)
        
        organs = state.get("organs", {})
        if organs:
            energies = [o.get("energy_reserve", 0) for o in organs.values()]
            if energies:
                energy_std = np.std(energies)
                energy_mean = np.mean(energies)
                imbalance = energy_std / max(energy_mean, 0.01)
                if imbalance > self.thresholds["energy_imbalance"]:
                    anomaly = self._create_anomaly(
                        AnomalyType.ENERGY_IMBALANCE,
                        AnomalySeverity.WARNING,
                        "OrgansNetwork",
                        f"Desequilibrio energético: σ={energy_std:.2f}, μ={energy_mean:.2f}",
                        {"std": float(energy_std), "mean": float(energy_mean), "imbalance": float(imbalance)},
                        ["Redistribuir energía compasiva", "Activar intercambio de ciclos"]
                    )
                    detected.append(anomaly)
        
        collapse_count = state.get("collapse_count", 0)
        tick_count = state.get("tick_count", 1)
        collapse_rate = collapse_count / max(tick_count, 1)
        if collapse_rate > self.thresholds["collapse_storm"]:
            anomaly = self._create_anomaly(
                AnomalyType.COLLAPSE_STORM,
                AnomalySeverity.CRITICAL,
                "NX0_Clock",
                f"Tasa de colapso {collapse_rate:.2f} indica tormenta cuántica",
                {"collapse_rate": float(collapse_rate), "collapses": collapse_count, "ticks": tick_count},
                ["Incrementar boundary threshold", "Activar modo de estabilización"]
            )
            detected.append(anomaly)
        
        compassion = state.get("compassion_factor", 0.5)
        if compassion < self.thresholds["compassion_deficit"]:
            anomaly = self._create_anomaly(
                AnomalyType.COMPASSION_DEFICIT,
                AnomalySeverity.WARNING,
                "CompassionateFlow",
                f"Factor de compasión {compassion:.2f} bajo umbral mínimo",
                {"current": float(compassion), "threshold": self.thresholds["compassion_deficit"]},
                ["Incrementar redistribución de colapsos", "Activar modo altruista"]
            )
            detected.append(anomaly)
        
        self._update_consciousness(detected)
        
        for anomaly in detected:
            self.anomalies.append(anomaly)
        
        return detected
    
    def _create_anomaly(self, anomaly_type: AnomalyType, severity: AnomalySeverity,
                        source: str, description: str, metrics: Dict[str, float],
                        recommendations: List[str]) -> Anomaly:
        return Anomaly(
            id=hashlib.sha256(f"{anomaly_type.value}{datetime.now().isoformat()}".encode()).hexdigest()[:12],
            anomaly_type=anomaly_type,
            severity=severity,
            timestamp=datetime.now().isoformat(),
            source=source,
            description=description,
            metrics=metrics,
            recommendations=recommendations
        )
    
    def _update_consciousness(self, detected: List[Anomaly]):
        """Update consciousness state based on detected anomalies"""
        if detected:
            self.consciousness_state["awareness"] = min(1.0, self.consciousness_state["awareness"] + 0.1)
            pattern = tuple(a.anomaly_type for a in detected)
            self.consciousness_state["pattern_memory"].append(pattern)
            if len(self.consciousness_state["pattern_memory"]) > 100:
                self.consciousness_state["pattern_memory"] = self.consciousness_state["pattern_memory"][-50:]
        else:
            self.consciousness_state["awareness"] = max(0.1, self.consciousness_state["awareness"] - 0.05)
    
    def predict_anomalies(self) -> List[Dict]:
        """Predict potential future anomalies using pattern recognition"""
        predictions = []
        
        if len(self.history) < 10:
            return predictions
        
        recent_entropies = [h.get("entropy", 0.5) for h in self.history[-10:]]
        entropy_trend = np.polyfit(range(len(recent_entropies)), recent_entropies, 1)[0]
        
        if entropy_trend > 0.05:
            predictions.append({
                "type": "ENTROPY_SPIKE",
                "probability": min(0.9, 0.5 + entropy_trend * 5),
                "estimated_ticks": int(10 / max(entropy_trend, 0.01)),
                "prevention": ["Aumentar factor de compasión proactivamente"]
            })
        
        pattern_memory = self.consciousness_state["pattern_memory"]
        if len(pattern_memory) >= 3:
            recent_patterns = pattern_memory[-3:]
            if all(AnomalyType.PHASE_DRIFT in p for p in recent_patterns):
                predictions.append({
                    "type": "RESONANCE_DECAY",
                    "probability": 0.7,
                    "estimated_ticks": 5,
                    "prevention": ["Sincronización de emergencia recomendada"]
                })
        
        return predictions
    
    def get_system_health(self) -> Dict:
        """Get overall system health assessment"""
        recent_anomalies = [a for a in self.anomalies if not a.resolved]
        
        critical_count = sum(1 for a in recent_anomalies if a.severity == AnomalySeverity.CRITICAL)
        warning_count = sum(1 for a in recent_anomalies if a.severity == AnomalySeverity.WARNING)
        
        if critical_count > 0:
            health_score = max(0, 30 - critical_count * 10)
            status = "CRITICAL"
        elif warning_count > 2:
            health_score = max(30, 70 - warning_count * 10)
            status = "DEGRADED"
        elif warning_count > 0:
            health_score = 80 - warning_count * 5
            status = "WARNING"
        else:
            health_score = 100
            status = "HEALTHY"
        
        return {
            "status": status,
            "score": health_score,
            "consciousness_awareness": self.consciousness_state["awareness"],
            "active_anomalies": len(recent_anomalies),
            "critical_count": critical_count,
            "warning_count": warning_count,
            "predictions": self.predict_anomalies(),
            "recent_anomalies": [a.to_dict() for a in recent_anomalies[-10:]]
        }
    
    def resolve_anomaly(self, anomaly_id: str) -> bool:
        """Mark an anomaly as resolved"""
        for anomaly in self.anomalies:
            if anomaly.id == anomaly_id:
                anomaly.resolved = True
                return True
        return False

_detector_instance = None

def get_anomaly_detector() -> ConsciousnessBasedDetector:
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = ConsciousnessBasedDetector()
    return _detector_instance
