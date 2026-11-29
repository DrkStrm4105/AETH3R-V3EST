"""
ÆTHER-OS Event Bus — Internal Pub/Sub System
=============================================
Replaces pure polling with event-driven propagation.
Components emit events → bus distributes to subscribers → cascading effects.

Event Types:
  - ecosystem.step      — oscillator state changed
  - crystal.tick        — time crystal advanced
  - kernel.tick         — kernel state changed  
  - emergence.detected  — emergence threshold crossed
  - datakai.processed   — sovereignty pipeline processed request
  - omega.update        — omega vortex state changed
  - bnx.operate         — ternary operation performed
  - system.boot         — system started
  - system.error        — error occurred
"""

import copy
import json
import time
import threading
from collections import defaultdict
from typing import Callable, Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class Event:
    type: str
    data: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)
    source: str = "unknown"
    propagation_count: int = 0


class EventBus:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._subscribers: Dict[str, List[Callable]] = defaultdict(list)
        self._wildcard_subscribers: List[Callable] = []
        self._event_log: List[Event] = []
        self._max_log_size = 500
        self._cascade_rules: Dict[str, List[Dict]] = {}
        self._metrics = {
            'events_emitted': 0,
            'events_delivered': 0,
            'cascades_triggered': 0,
            'errors': 0,
            'snapshot_degraded': 0
        }
        self._running = True
        print("[EVENT_BUS] Initialized — pub/sub event system ACTIVE")

    def subscribe(self, event_type: str, callback: Callable):
        self._subscribers[event_type].append(callback)
        
    def subscribe_all(self, callback: Callable):
        self._wildcard_subscribers.append(callback)

    def add_cascade(self, trigger_event: str, target_event: str, 
                    transform: Callable = None, condition: Callable = None):
        if trigger_event not in self._cascade_rules:
            self._cascade_rules[trigger_event] = []
        self._cascade_rules[trigger_event].append({
            'target': target_event,
            'transform': transform or (lambda d: d),
            'condition': condition or (lambda d: True)
        })

    def _forensic_snapshot(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Copia aislada del `data` para el registro forense (G6GEM-02).

        Degradación honesta: deepcopy -> JSON roundtrip -> shallow (+métrica).
        Si recurre a shallow, lo declara en `snapshot_degraded` (get_metrics).
        """
        try:
            return copy.deepcopy(data)
        except Exception:
            pass
        try:
            return json.loads(json.dumps(data, default=str))
        except Exception:
            self._metrics['snapshot_degraded'] += 1
            try:
                return dict(data)
            except Exception:
                return {}

    def emit(self, event_type: str, data: Dict[str, Any] = None, source: str = "system"):
        if not self._running:
            return

        live_data = data if data is not None else {}
        event = Event(
            type=event_type,
            data=live_data,
            source=source
        )

        self._metrics['events_emitted'] += 1

        # Forensic hardening (G6GEM-02): el _event_log guarda un SNAPSHOT
        # independiente, no la referencia viva. Ni la mutación posterior del
        # emisor ni un subscriber pueden reescribir lo ya registrado.
        # Los subscribers/cascadas siguen recibiendo el `event` vivo.
        log_event = Event(
            type=event_type,
            data=self._forensic_snapshot(live_data),
            timestamp=event.timestamp,
            source=source
        )
        self._event_log.append(log_event)
        if len(self._event_log) > self._max_log_size:
            self._event_log = self._event_log[-self._max_log_size:]

        for callback in self._subscribers.get(event_type, []):
            try:
                callback(event)
                self._metrics['events_delivered'] += 1
            except Exception as e:
                self._metrics['errors'] += 1

        for callback in self._wildcard_subscribers:
            try:
                callback(event)
                self._metrics['events_delivered'] += 1
            except Exception:
                self._metrics['errors'] += 1

        if event.propagation_count < 3:
            for rule in self._cascade_rules.get(event_type, []):
                try:
                    if rule['condition'](event.data):
                        cascade_data = rule['transform'](event.data)
                        cascade_event = Event(
                            type=rule['target'],
                            data=cascade_data,
                            source=f"cascade:{event_type}",
                            propagation_count=event.propagation_count + 1
                        )
                        self._metrics['cascades_triggered'] += 1
                        self._deliver(cascade_event)
                except Exception:
                    self._metrics['errors'] += 1

    def _deliver(self, event: Event):
        for callback in self._subscribers.get(event.type, []):
            try:
                callback(event)
                self._metrics['events_delivered'] += 1
            except Exception:
                self._metrics['errors'] += 1

    def get_recent_events(self, limit: int = 50, event_type: str = None) -> List[Dict]:
        events = self._event_log
        if event_type:
            events = [e for e in events if e.type == event_type]
        return [{
            'type': e.type,
            'source': e.source,
            'timestamp': e.timestamp,
            'data_keys': list(e.data.keys()),
            'propagation': e.propagation_count
        } for e in events[-limit:]]

    def get_metrics(self) -> Dict:
        return {
            **self._metrics,
            'subscribers': {k: len(v) for k, v in self._subscribers.items()},
            'wildcard_subscribers': len(self._wildcard_subscribers),
            'cascade_rules': {k: len(v) for k, v in self._cascade_rules.items()},
            'event_log_size': len(self._event_log),
            'running': self._running
        }

    def shutdown(self):
        self._running = False
        print("[EVENT_BUS] Shutdown")


event_bus = EventBus()


def setup_default_cascades():
    event_bus.add_cascade(
        'ecosystem.step',
        'emergence.check',
        transform=lambda d: {
            'phi': d.get('global_phi', 0),
            'energy': d.get('global_energy', 0),
            'tick': d.get('tick', 0)
        },
        condition=lambda d: d.get('global_phi', 0) > 0.35
    )

    event_bus.add_cascade(
        'crystal.tick',
        'crystal.convergence',
        transform=lambda d: d,
        condition=lambda d: d.get('event_level') is not None and d.get('event_level') != 'MINOR'
    )

    event_bus.add_cascade(
        'kernel.tick',
        'system.entropy_shift',
        transform=lambda d: {'entropy': d.get('entropy', 0), 'tick': d.get('tick', 0)},
        condition=lambda d: d.get('entropy', 0) > 0.8 or d.get('entropy', 0) < 0.1
    )

    print("[EVENT_BUS] Default cascades configured")


setup_default_cascades()
