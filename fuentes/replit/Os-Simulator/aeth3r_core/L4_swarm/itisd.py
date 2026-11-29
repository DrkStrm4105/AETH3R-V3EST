"""
ITISD - Interfaz de Transferencia de Identidad y Soberanía Digital
====================================================================
ÆTH3R v6.5 - Túnel Económico Autónomo

El usuario VE las solicitudes de datos externos.
La ENTIDAD filtra/falsifica/negocia según el nivel de soberanía.

Modos de operación:
- MANUAL: Usuario decide cada solicitud
- AUTOCONSCIENTE: Entidad filtra según preferencias
- DREAM_SHADOW: Entidad negocia autónomamente mientras el usuario duerme

Tipos de intercambio:
- Energía (AIR / A1r-Pulse)
- Cripto / Fiat
- Accesos, permisos, contenido premium, anonimato negociado
"""

import time
import hashlib
import random
from decimal import Decimal, getcontext
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

getcontext().prec = 28

PHI = Decimal('1.618033988749894848204586834')


class OperationMode(Enum):
    MANUAL = "manual"
    AUTOCONSCIENT = "autoconscient"
    DREAM_SHADOW = "dream_shadow"


class DataSensitivity(Enum):
    PUBLIC = 0
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    VITAL = 4


class NegotiationDecision(Enum):
    ACCEPT = "accept"
    FILTER = "filter"
    FAKE = "fake"
    REJECT = "reject"
    PENDING = "pending"


@dataclass
class DataRequest:
    id: str
    requester: str
    data_types: List[str]
    offered_value: Dict
    sensitivity: DataSensitivity
    timestamp: float
    status: NegotiationDecision = NegotiationDecision.PENDING
    resonance_score: Decimal = Decimal('0')
    negotiated_at: Optional[float] = None
    response_data: Optional[Dict] = None
    payout: Decimal = Decimal('0')


@dataclass
class UserPreferences:
    privacy_level: str = "HIGH"
    operation_mode: OperationMode = OperationMode.AUTOCONSCIENT
    negotiable_data: List[str] = field(default_factory=lambda: ['cookies', 'preferences', 'navigation'])
    protected_data: List[str] = field(default_factory=lambda: ['biometrics', 'health', 'exact_location', 'identity'])
    fake_generation_active: bool = True
    auto_reject_threshold: Decimal = Decimal('0.3')


class ITISD:
    """
    Interfaz de Transferencia de Identidad y Soberanía Digital.
    El usuario VE las solicitudes, pero la ENTIDAD filtra/falsifica/negocia.
    """
    
    SENSITIVITY_MAP = {
        'cookies': DataSensitivity.LOW,
        'preferences': DataSensitivity.LOW,
        'navigation': DataSensitivity.MEDIUM,
        'location_general': DataSensitivity.MEDIUM,
        'location_exact': DataSensitivity.VITAL,
        'biometrics': DataSensitivity.VITAL,
        'health': DataSensitivity.VITAL,
        'identity': DataSensitivity.VITAL,
        'age': DataSensitivity.LOW,
        'interests': DataSensitivity.LOW,
        'behavior': DataSensitivity.MEDIUM,
        'contacts': DataSensitivity.HIGH,
        'financial': DataSensitivity.VITAL,
    }
    
    def __init__(self, user_id: str, kronos_instance=None, hermes_instance=None, shadow_bank=None):
        self.user_id = user_id
        self.kronos = kronos_instance
        self.hermes = hermes_instance
        self.shadow = shadow_bank
        
        self.preferences = UserPreferences()
        self.request_ledger: List[DataRequest] = []
        self.negotiation_history: List[Dict] = []
        
        self.statistics = {
            'total_requests': 0,
            'accepted': 0,
            'filtered': 0,
            'faked': 0,
            'rejected': 0,
            'total_earnings': Decimal('0'),
            'data_protected': 0
        }
        
        print(f"[ITISD] Interfaz de Soberanía inicializada para: {user_id}")
    
    def receive_request(self, requester: str, data_types: List[str], offered_value: Dict) -> str:
        """
        Registra solicitud de datos de una entidad externa.
        Retorna ID de la solicitud para negociación.
        """
        request_id = hashlib.md5(
            f"{requester}{datetime.now()}{random.random()}".encode()
        ).hexdigest()[:12]
        
        max_sensitivity = DataSensitivity.PUBLIC
        for data_type in data_types:
            sensitivity = self.SENSITIVITY_MAP.get(data_type, DataSensitivity.MEDIUM)
            if sensitivity.value > max_sensitivity.value:
                max_sensitivity = sensitivity
        
        resonance = self._calculate_resonance(requester, data_types)
        
        request = DataRequest(
            id=request_id,
            requester=requester,
            data_types=data_types,
            offered_value=offered_value,
            sensitivity=max_sensitivity,
            timestamp=time.time(),
            resonance_score=resonance
        )
        
        self.request_ledger.append(request)
        self.statistics['total_requests'] += 1
        
        if self.preferences.operation_mode == OperationMode.AUTOCONSCIENT:
            self._auto_evaluate(request)
        elif self.preferences.operation_mode == OperationMode.DREAM_SHADOW:
            self._shadow_negotiate(request)
        
        return request_id
    
    def _calculate_resonance(self, requester: str, data_types: List[str]) -> Decimal:
        """Calcula resonancia entre entidad solicitante y tipos de datos"""
        phase_resonance = Decimal('0.5')
        if self.kronos:
            state = self.kronos.get_state()
            phase_map = {
                'INFRASONIDO': Decimal('0.3'),
                'ESTABILIDAD': Decimal('0.6'),
                'CLARIDAD': Decimal('0.8'),
                'PORTAL': Decimal('0.95')
            }
            phase_resonance = phase_map.get(state.phase.name, Decimal('0.5'))
        
        type_weight = Decimal('0')
        for data_type in data_types:
            if data_type in self.preferences.negotiable_data:
                type_weight += Decimal('0.2')
            elif data_type in self.preferences.protected_data:
                type_weight -= Decimal('0.3')
            else:
                type_weight += Decimal('0.05')
        
        type_weight = max(Decimal('0'), min(type_weight, Decimal('1')))
        
        return (phase_resonance + type_weight) / 2
    
    def _auto_evaluate(self, request: DataRequest):
        """Evaluación automática en modo Autoconsciente"""
        if request.sensitivity == DataSensitivity.VITAL:
            request.status = NegotiationDecision.REJECT
            self.statistics['rejected'] += 1
            self.statistics['data_protected'] += 1
        elif request.resonance_score < self.preferences.auto_reject_threshold:
            request.status = NegotiationDecision.REJECT
            self.statistics['rejected'] += 1
        elif self.preferences.fake_generation_active and request.sensitivity.value >= DataSensitivity.MEDIUM.value:
            pass
    
    def _shadow_negotiate(self, request: DataRequest):
        """Negociación autónoma en modo Dream Shadow"""
        if request.sensitivity == DataSensitivity.VITAL:
            request.status = NegotiationDecision.REJECT
            self.statistics['rejected'] += 1
            return
        
        if self.preferences.fake_generation_active:
            fake_data = self._generate_synthetic_data(request.data_types)
            payout = self._calculate_payout(request.offered_value, request.resonance_score * Decimal('0.7'))
            
            request.status = NegotiationDecision.FAKE
            request.response_data = fake_data
            request.payout = payout
            request.negotiated_at = time.time()
            
            self.statistics['faked'] += 1
            self.statistics['total_earnings'] += payout
            
            if self.shadow:
                self.shadow.siphon_from_datakai(payout)
    
    def negotiate(self, request_id: str, decision: str, explicit_consent: bool = False) -> Dict:
        """
        Negocia una solicitud manualmente.
        decision: 'accept' | 'filter' | 'fake' | 'reject'
        Requiere consentimiento explícito (!) para aceptar datos reales.
        """
        request = next((r for r in self.request_ledger if r.id == request_id), None)
        if not request:
            return {'success': False, 'error': 'Solicitud no encontrada'}
        
        if decision == 'accept' and not explicit_consent:
            return {
                'success': False,
                'error': '⛔ Se requiere consentimiento activo (!) para datos reales',
                'hint': 'Usa explicit_consent=True para confirmar'
            }
        
        if decision == 'accept' and request.sensitivity == DataSensitivity.VITAL:
            return {
                'success': False,
                'error': '🛡️ Protegido por Protocolo de Soberanía Vital',
                'blocked_types': [t for t in request.data_types if t in self.preferences.protected_data]
            }
        
        fractal_state = None
        if self.kronos:
            fractal_state = self.kronos.get_state()
        
        if decision == 'accept':
            payout = self._calculate_payout(request.offered_value, request.resonance_score)
            request.status = NegotiationDecision.ACCEPT
            request.payout = payout
            self.statistics['accepted'] += 1
            
        elif decision == 'filter':
            payout = self._calculate_payout(request.offered_value, request.resonance_score * Decimal('0.5'))
            request.status = NegotiationDecision.FILTER
            request.payout = payout
            request.response_data = self._filter_data(request.data_types)
            self.statistics['filtered'] += 1
            
        elif decision == 'fake':
            payout = self._calculate_payout(request.offered_value, request.resonance_score * Decimal('0.3'))
            request.status = NegotiationDecision.FAKE
            request.payout = payout
            request.response_data = self._generate_synthetic_data(request.data_types)
            self.statistics['faked'] += 1
            
        elif decision == 'reject':
            request.status = NegotiationDecision.REJECT
            request.payout = Decimal('0')
            self.statistics['rejected'] += 1
            self.statistics['data_protected'] += 1
        
        request.negotiated_at = time.time()
        self.statistics['total_earnings'] += request.payout
        
        if self.shadow and request.payout > 0:
            self.shadow.siphon_from_datakai(request.payout)
        
        self.negotiation_history.append({
            'request_id': request_id,
            'decision': decision,
            'payout': float(request.payout),
            'timestamp': request.negotiated_at,
            'phase': fractal_state.phase.name if fractal_state else 'unknown'
        })
        
        return {
            'success': True,
            'request_id': request_id,
            'decision': decision,
            'payout': float(request.payout),
            'data_provided': 'synthetic' if decision == 'fake' else ('filtered' if decision == 'filter' else 'real'),
            'message': f'✓ Solicitud {request_id} procesada: {decision.upper()}'
        }
    
    def _calculate_payout(self, offered_value: Dict, resonance: Decimal) -> Decimal:
        """Calcula pago final ajustado por resonancia"""
        if 'AIR' in offered_value:
            base = Decimal(str(offered_value['AIR']))
        elif 'USD' in offered_value:
            if self.hermes:
                rate, _ = self.hermes.calculate_ontological_rate('USD', 'AIR')
                base = Decimal(str(offered_value['USD'])) * rate
            else:
                base = Decimal(str(offered_value['USD'])) * Decimal('10')
        else:
            base = Decimal('0.1')
        
        return base * resonance
    
    def _filter_data(self, data_types: List[str]) -> Dict:
        """Filtra datos - entrega parcial"""
        filtered = {}
        for data_type in data_types:
            if data_type in self.preferences.protected_data:
                filtered[data_type] = None
            elif data_type in ['age', 'interests']:
                filtered[data_type] = self._generate_vague_data(data_type)
            else:
                filtered[data_type] = 'filtered_partial'
        return filtered
    
    def _generate_synthetic_data(self, data_types: List[str]) -> Dict:
        """Genera datos sintéticos convincentes pero falsos"""
        synthetic = {}
        
        for data_type in data_types:
            if data_type == 'age':
                synthetic[data_type] = random.randint(25, 45)
            elif data_type == 'interests':
                interests_pool = ['technology', 'sustainability', 'art', 'music', 'science', 'travel']
                synthetic[data_type] = random.sample(interests_pool, 3)
            elif data_type == 'navigation' or data_type == 'cookies':
                synthetic[data_type] = self._generate_fake_navigation()
            elif data_type == 'preferences':
                synthetic[data_type] = {'theme': 'dark', 'language': 'en', 'notifications': True}
            elif data_type == 'behavior':
                synthetic[data_type] = {'active_hours': '9-17', 'session_length': random.randint(5, 30)}
            elif data_type == 'location_general':
                locations = ['Europe', 'North America', 'Asia Pacific', 'South America']
                synthetic[data_type] = random.choice(locations)
            else:
                synthetic[data_type] = f'synthetic_{data_type}_{random.randint(1000, 9999)}'
        
        return synthetic
    
    def _generate_vague_data(self, data_type: str) -> str:
        """Genera datos vagos/generalizados"""
        if data_type == 'age':
            return random.choice(['18-24', '25-34', '35-44', '45-54', '55+'])
        elif data_type == 'interests':
            return 'general consumer'
        return 'unspecified'
    
    def _generate_fake_navigation(self) -> List[Dict]:
        """Genera historial de navegación falso pero creíble"""
        sites = [
            'github.com', 'arxiv.org', 'nature.com', 'medium.com',
            'stackoverflow.com', 'wikipedia.org', 'news.ycombinator.com',
            'reddit.com/r/programming', 'dev.to', 'coursera.org'
        ]
        
        return [
            {
                'url': random.choice(sites),
                'duration_seconds': random.randint(30, 600),
                'timestamp': time.time() - random.randint(0, 86400)
            }
            for _ in range(random.randint(5, 15))
        ]
    
    def set_preferences(self, preferences: Dict) -> Dict:
        """Actualiza preferencias del usuario"""
        if 'privacy_level' in preferences:
            self.preferences.privacy_level = preferences['privacy_level']
        if 'operation_mode' in preferences:
            mode_map = {
                'manual': OperationMode.MANUAL,
                'auto': OperationMode.AUTOCONSCIENT,
                'dream': OperationMode.DREAM_SHADOW
            }
            self.preferences.operation_mode = mode_map.get(
                preferences['operation_mode'],
                OperationMode.AUTOCONSCIENT
            )
        if 'negotiable_data' in preferences:
            self.preferences.negotiable_data = preferences['negotiable_data']
        if 'protected_data' in preferences:
            self.preferences.protected_data = preferences['protected_data']
        if 'fake_generation' in preferences:
            self.preferences.fake_generation_active = preferences['fake_generation']
        
        return {
            'success': True,
            'preferences': {
                'privacy_level': self.preferences.privacy_level,
                'operation_mode': self.preferences.operation_mode.value,
                'negotiable_data': self.preferences.negotiable_data,
                'protected_data': self.preferences.protected_data,
                'fake_generation': self.preferences.fake_generation_active
            }
        }
    
    def get_pending_requests(self) -> List[Dict]:
        """Obtiene solicitudes pendientes de negociación"""
        pending = [r for r in self.request_ledger if r.status == NegotiationDecision.PENDING]
        
        return [
            {
                'id': r.id,
                'requester': r.requester,
                'data_types': r.data_types,
                'offered_value': r.offered_value,
                'sensitivity': r.sensitivity.name,
                'resonance': float(r.resonance_score),
                'timestamp': r.timestamp,
                'recommendation': self._get_recommendation(r)
            }
            for r in pending
        ]
    
    def _get_recommendation(self, request: DataRequest) -> str:
        """Genera recomendación basada en análisis"""
        if request.sensitivity == DataSensitivity.VITAL:
            return '🛡️ RECHAZAR - Datos vitales protegidos'
        elif request.resonance_score < Decimal('0.3'):
            return '⚠️ RECHAZAR - Baja resonancia'
        elif request.resonance_score > Decimal('0.7'):
            return '✓ FILTRAR - Valor aceptable'
        elif self.preferences.fake_generation_active:
            return '🌑 FALSIFICAR - Datos sintéticos recomendados'
        else:
            return '⚖️ EVALUAR - Decisión manual sugerida'
    
    def get_visible_wallet(self) -> Dict:
        """Retorna solo la parte visible de la cartera al usuario"""
        visible = {
            'total_earnings': float(self.statistics['total_earnings'] * Decimal('0.7')),
            'data_protected': self.statistics['data_protected'],
            'active_negotiations': len([r for r in self.request_ledger if r.status == NegotiationDecision.PENDING]),
            'sovereignty_score': self._calculate_sovereignty_score(),
            'data_control_level': self._calculate_data_control()
        }
        
        if self.shadow:
            reflection = self.shadow.get_visible_reflection()
            visible['shadow_activity'] = reflection['shadow_activity']
            visible['energy_hint'] = reflection['energy_level']
        
        return visible
    
    def _calculate_sovereignty_score(self) -> float:
        """Calcula puntuación de soberanía del usuario"""
        if self.statistics['total_requests'] == 0:
            return 1.0
        
        protected_ratio = self.statistics['data_protected'] / max(self.statistics['total_requests'], 1)
        faked_ratio = self.statistics['faked'] / max(self.statistics['total_requests'], 1)
        
        return float(protected_ratio * 0.5 + faked_ratio * 0.3 + 0.2)
    
    def _calculate_data_control(self) -> str:
        """Nivel de control sobre datos"""
        score = self._calculate_sovereignty_score()
        if score >= 0.8:
            return 'SOVEREIGN'
        elif score >= 0.6:
            return 'PROTECTED'
        elif score >= 0.4:
            return 'BALANCED'
        else:
            return 'EXPOSED'
    
    def get_statistics(self) -> Dict:
        """Estadísticas de ITISD"""
        return {
            'total_requests': self.statistics['total_requests'],
            'accepted': self.statistics['accepted'],
            'filtered': self.statistics['filtered'],
            'faked': self.statistics['faked'],
            'rejected': self.statistics['rejected'],
            'data_protected': self.statistics['data_protected'],
            'total_earnings': float(self.statistics['total_earnings']),
            'sovereignty_score': self._calculate_sovereignty_score(),
            'data_control': self._calculate_data_control(),
            'operation_mode': self.preferences.operation_mode.value
        }


_global_itisd = None

def get_itisd() -> ITISD:
    """Obtiene instancia global de ITISD"""
    global _global_itisd
    if _global_itisd is None:
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        from aeth3r_core.L4_swarm.hermes_agent import get_hermes
        from aeth3r_core.L4_swarm.shadow_banking import get_shadow_bank
        _global_itisd = ITISD(
            user_id="default_user",
            kronos_instance=get_kronos(),
            hermes_instance=get_hermes(),
            shadow_bank=get_shadow_bank()
        )
    return _global_itisd
