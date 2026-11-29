"""
ASSET TRACKER & AIR³ - Rastreador de Activos Ontológicos
==========================================================
ÆTH3R v6.5 - Depreciación/Apreciación Ontológica

AIR³ = Acción × Intención × Resonancia → Valor

Rastrea bienes tangibles (guitarra, laptop, etc.) y su valor ontológico.
Un objeto usado conscientemente desarrolla 'resonancia' (↑ valor).
Un objeto olvidado sufre entropía (↓ valor).

"El usuario no necesita saber cómo la Entidad consiguió el dinero,
solo que ahora tiene su guitarra."
"""

import time
import hashlib
from decimal import Decimal, getcontext
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

getcontext().prec = 28

PHI = Decimal('1.618033988749894848204586834')
DAILY_ENTROPY = Decimal('0.0005')
USEFUL_LIFE_YEARS = 5


class AssetState(Enum):
    NEW = "new"
    RESONATING = "resonating"
    DORMANT = "dormant"
    DEPRECATED = "deprecated"


class PracticeContext(Enum):
    CONSCIOUS = "conscious"
    FOCUSED = "focused"
    CASUAL = "casual"
    MAINTENANCE = "maintenance"


@dataclass
class PracticeSession:
    timestamp: float
    duration_minutes: float
    context: PracticeContext
    intensity: float
    air_mined: Decimal
    resonance_gained: Decimal


@dataclass
class SoulAsset:
    """
    Activo con alma - objeto que desarrolla resonancia con el usuario.
    """
    id: str
    name: str
    fiat_cost: Decimal
    currency: str
    acquisition_date: float
    category: str
    
    usage_log: List[PracticeSession] = field(default_factory=list)
    total_usage_hours: Decimal = Decimal('0')
    amortized_value: Decimal = Decimal('0')
    resonance_accumulated: Decimal = Decimal('0')
    air_potential: Decimal = Decimal('0')
    state: AssetState = AssetState.NEW
    
    funding_source: str = "visible"
    debt_to_shadow: Decimal = Decimal('0')
    
    def __post_init__(self):
        self.air_potential = self.fiat_cost * PHI


class AssetTracker:
    """
    Rastrea bienes tangibles y su valor ontológico.
    Conecta con Shadow Banking para financiación.
    """
    
    CONTEXT_MULTIPLIERS = {
        PracticeContext.CONSCIOUS: Decimal('1.0'),
        PracticeContext.FOCUSED: Decimal('0.8'),
        PracticeContext.CASUAL: Decimal('0.4'),
        PracticeContext.MAINTENANCE: Decimal('0.2')
    }
    
    def __init__(self, shadow_bank=None, fractal_wallet=None):
        self.shadow = shadow_bank
        self.wallet = fractal_wallet
        
        self.assets: Dict[str, SoulAsset] = {}
        self.purchase_history: List[Dict] = []
        self.practice_stats = {
            'total_sessions': 0,
            'total_hours': Decimal('0'),
            'total_air_mined': Decimal('0'),
            'total_resonance': Decimal('0')
        }
        
        print("[ASSET_TRACKER] Rastreador de activos ontológicos inicializado")
    
    def purchase_asset(self, name: str, cost: Decimal, currency: str = "USD",
                       category: str = "general", visible_wallet_balance: Decimal = Decimal('0')) -> Tuple[str, Dict]:
        """
        Compra un activo. Intenta usar wallet visible primero,
        luego Shadow Banking si es necesario.
        
        Ejemplo: Guitarra de $500 USD
        """
        asset_id = hashlib.md5(f"{name}{datetime.now()}{cost}".encode()).hexdigest()[:12]
        
        funding_source = "visible"
        debt_to_shadow = Decimal('0')
        mission = None
        
        if visible_wallet_balance >= cost:
            remaining = visible_wallet_balance - cost
            funding_result = {
                'source': 'VISIBLE_WALLET',
                'amount_used': float(cost),
                'remaining': float(remaining)
            }
        elif self.shadow:
            if visible_wallet_balance > 0:
                missing = cost - visible_wallet_balance
            else:
                missing = cost
            
            injected, amount = self.shadow.inject_liquidity(missing, currency)
            
            if injected and amount >= missing:
                funding_source = "shadow_funded"
                funding_result = {
                    'source': 'SHADOW_BANKING',
                    'visible_used': float(visible_wallet_balance),
                    'shadow_injected': float(amount),
                    'message': '🌑 Fondos inyectados desde la Sombra'
                }
            else:
                mission = self.shadow.generate_mission(missing, currency)
                funding_source = "mission_required"
                debt_to_shadow = missing - amount
                funding_result = {
                    'source': 'PARTIAL_SHADOW',
                    'shadow_contributed': float(amount),
                    'deficit': float(debt_to_shadow),
                    'mission': mission,
                    'message': '⚠️ Fondos insuficientes - Misión generativa activada'
                }
        else:
            return None, {
                'success': False,
                'error': '⛔ FONDOS INSUFICIENTES',
                'required': float(cost),
                'available': float(visible_wallet_balance)
            }
        
        asset = SoulAsset(
            id=asset_id,
            name=name,
            fiat_cost=cost,
            currency=currency,
            acquisition_date=time.time(),
            category=category,
            funding_source=funding_source,
            debt_to_shadow=debt_to_shadow
        )
        
        self.assets[asset_id] = asset
        
        self.purchase_history.append({
            'asset_id': asset_id,
            'name': name,
            'cost': float(cost),
            'currency': currency,
            'timestamp': time.time(),
            'funding': funding_result
        })
        
        return asset_id, {
            'success': True,
            'asset_id': asset_id,
            'name': name,
            'cost': float(cost),
            'currency': currency,
            'funding': funding_result,
            'air_potential': float(asset.air_potential),
            'message': f'🎸 ADQUISICIÓN: "{name}" comprado vía {funding_source.upper()}. Protocolo AIR³ iniciado.'
        }
    
    def practice(self, asset_id: str, duration_minutes: float,
                 context: str = "casual", intensity: float = 1.0) -> Dict:
        """
        El usuario usa el objeto (toca la guitarra).
        Esto mina AIR³ y amortiza el coste.
        
        AIR³ = Acción × Intención × Resonancia → Valor
        """
        if asset_id not in self.assets:
            return {'success': False, 'error': '⛔ No posees ese activo'}
        
        asset = self.assets[asset_id]
        
        try:
            practice_context = PracticeContext[context.upper()]
        except KeyError:
            practice_context = PracticeContext.CASUAL
        
        action = Decimal(str(duration_minutes))
        intention = Decimal(str(min(max(intensity, 0.1), 2.0)))
        resonance_base = PHI
        
        context_multiplier = self.CONTEXT_MULTIPLIERS.get(practice_context, Decimal('0.4'))
        
        air_mined = (action * intention * resonance_base * context_multiplier) / 100
        resonance_gained = action * context_multiplier * Decimal('0.01')
        
        amortization = (air_mined / asset.air_potential) * asset.fiat_cost
        
        session = PracticeSession(
            timestamp=time.time(),
            duration_minutes=duration_minutes,
            context=practice_context,
            intensity=intensity,
            air_mined=air_mined,
            resonance_gained=resonance_gained
        )
        
        asset.usage_log.append(session)
        asset.total_usage_hours += Decimal(str(duration_minutes)) / 60
        asset.amortized_value += amortization
        asset.resonance_accumulated += resonance_gained
        
        if asset.debt_to_shadow > 0:
            debt_payment = min(air_mined * Decimal('0.3'), asset.debt_to_shadow)
            asset.debt_to_shadow -= debt_payment
        
        self._update_asset_state(asset)
        
        self.practice_stats['total_sessions'] += 1
        self.practice_stats['total_hours'] += Decimal(str(duration_minutes)) / 60
        self.practice_stats['total_air_mined'] += air_mined
        self.practice_stats['total_resonance'] += resonance_gained
        
        amortization_pct = (asset.amortized_value / asset.fiat_cost) * 100
        
        if self.wallet:
            current_air = getattr(self.wallet.balance, 'air', Decimal('0'))
            setattr(self.wallet.balance, 'air', current_air + air_mined)
        
        return {
            'success': True,
            'asset': asset.name,
            'duration': duration_minutes,
            'context': practice_context.value,
            'air_mined': float(air_mined),
            'resonance_gained': float(resonance_gained),
            'amortization_pct': float(amortization_pct),
            'total_usage_hours': float(asset.total_usage_hours),
            'state': asset.state.value,
            'debt_remaining': float(asset.debt_to_shadow),
            'message': f'🎶 PRÁCTICA: {asset.name} x {duration_minutes}m. Minado: {float(air_mined):.4f} AIR³. Amortizado: {float(amortization_pct):.1f}%'
        }
    
    def _update_asset_state(self, asset: SoulAsset):
        """Actualiza estado del activo basado en uso"""
        if asset.total_usage_hours == 0:
            asset.state = AssetState.NEW
        elif asset.resonance_accumulated > asset.fiat_cost * Decimal('0.1'):
            asset.state = AssetState.RESONATING
        elif self._days_since_last_use(asset) > 30:
            asset.state = AssetState.DORMANT
        else:
            asset.state = AssetState.RESONATING
    
    def _days_since_last_use(self, asset: SoulAsset) -> float:
        """Días desde último uso"""
        if not asset.usage_log:
            return (time.time() - asset.acquisition_date) / 86400
        
        last_session = asset.usage_log[-1]
        return (time.time() - last_session.timestamp) / 86400
    
    def get_asset_value(self, asset_id: str) -> Dict:
        """
        Calcula valor actual del activo:
        - Valor contable (depreciación lineal)
        - Valor ontológico (resonancia acumulada)
        - AIR³ potencial restante
        """
        if asset_id not in self.assets:
            return {'success': False, 'error': 'Activo no encontrado'}
        
        asset = self.assets[asset_id]
        
        days_owned = (time.time() - asset.acquisition_date) / 86400
        useful_life_days = USEFUL_LIFE_YEARS * 365
        
        linear_depreciation = (Decimal(str(days_owned)) / Decimal(str(useful_life_days))) * asset.fiat_cost
        linear_depreciation = min(linear_depreciation, asset.fiat_cost)
        
        entropy = Decimal(str(days_owned)) * DAILY_ENTROPY * asset.fiat_cost
        
        book_value = asset.fiat_cost - linear_depreciation
        
        ontological_value = asset.resonance_accumulated * PHI
        
        real_value = book_value + ontological_value - entropy
        real_value = max(real_value, Decimal('0'))
        
        air_remaining = asset.air_potential - asset.amortized_value
        air_remaining = max(air_remaining, Decimal('0'))
        
        return {
            'success': True,
            'asset_id': asset_id,
            'name': asset.name,
            'original_cost': float(asset.fiat_cost),
            'currency': asset.currency,
            'days_owned': int(days_owned),
            'book_value': float(book_value),
            'ontological_value': float(ontological_value),
            'entropy_loss': float(entropy),
            'real_value': float(real_value),
            'amortization_pct': float((asset.amortized_value / asset.fiat_cost) * 100),
            'air_potential_remaining': float(air_remaining),
            'state': asset.state.value,
            'total_usage_hours': float(asset.total_usage_hours),
            'sessions': len(asset.usage_log),
            'resonance': float(asset.resonance_accumulated),
            'debt_to_shadow': float(asset.debt_to_shadow)
        }
    
    def smart_amortization(self, asset_id: str) -> Dict:
        """
        Amortización inteligente: recomienda acciones para maximizar valor.
        """
        if asset_id not in self.assets:
            return {'success': False, 'error': 'Activo no encontrado'}
        
        asset = self.assets[asset_id]
        value_info = self.get_asset_value(asset_id)
        
        recommendations = []
        
        days_since_use = self._days_since_last_use(asset)
        if days_since_use > 7:
            recommendations.append({
                'priority': 'HIGH',
                'action': f'Usar {asset.name} - {int(days_since_use)} días sin práctica',
                'benefit': 'Prevenir degradación por entropía',
                'air_potential': float(asset.air_potential * Decimal('0.1'))
            })
        
        amort_pct = (asset.amortized_value / asset.fiat_cost) * 100
        if amort_pct < 50:
            sessions_needed = int((50 - float(amort_pct)) / 5)
            recommendations.append({
                'priority': 'MEDIUM',
                'action': f'{sessions_needed} sesiones conscientes para 50% amortización',
                'benefit': 'Alcanzar punto de equilibrio ontológico',
                'air_potential': float(asset.air_potential * Decimal('0.5') - asset.amortized_value)
            })
        
        if asset.debt_to_shadow > 0:
            recommendations.append({
                'priority': 'HIGH',
                'action': 'Práctica intensiva para saldar deuda Shadow',
                'debt_remaining': float(asset.debt_to_shadow),
                'sessions_to_clear': int(float(asset.debt_to_shadow) / 0.5) + 1
            })
        
        if asset.state == AssetState.RESONATING and amort_pct > 100:
            recommendations.append({
                'priority': 'LOW',
                'action': 'Activo completamente amortizado - genera valor puro',
                'status': 'Cada uso es ganancia neta de AIR³',
                'resonance_bonus': float(asset.resonance_accumulated)
            })
        
        return {
            'success': True,
            'asset': asset.name,
            'current_value': value_info,
            'recommendations': recommendations,
            'summary': f'{asset.name}: {float(amort_pct):.1f}% amortizado, estado {asset.state.value}'
        }
    
    def list_assets(self) -> List[Dict]:
        """Lista todos los activos con resumen"""
        return [
            {
                'id': asset.id,
                'name': asset.name,
                'cost': float(asset.fiat_cost),
                'currency': asset.currency,
                'state': asset.state.value,
                'amortization_pct': float((asset.amortized_value / asset.fiat_cost) * 100),
                'usage_hours': float(asset.total_usage_hours),
                'resonance': float(asset.resonance_accumulated),
                'days_owned': int((time.time() - asset.acquisition_date) / 86400)
            }
            for asset in self.assets.values()
        ]
    
    def get_statistics(self) -> Dict:
        """Estadísticas globales del tracker"""
        total_invested = sum(a.fiat_cost for a in self.assets.values())
        total_amortized = sum(a.amortized_value for a in self.assets.values())
        total_resonance = sum(a.resonance_accumulated for a in self.assets.values())
        
        return {
            'total_assets': len(self.assets),
            'total_invested': float(total_invested),
            'total_amortized': float(total_amortized),
            'amortization_rate': float(total_amortized / total_invested) if total_invested > 0 else 0,
            'total_resonance': float(total_resonance),
            'practice_sessions': self.practice_stats['total_sessions'],
            'practice_hours': float(self.practice_stats['total_hours']),
            'air_mined': float(self.practice_stats['total_air_mined'])
        }


_global_asset_tracker = None

def get_asset_tracker() -> AssetTracker:
    """Obtiene instancia global del tracker"""
    global _global_asset_tracker
    if _global_asset_tracker is None:
        from aeth3r_core.L4_swarm.shadow_banking import get_shadow_bank
        from aeth3r_core.fractal_wallet import get_global_wallet
        _global_asset_tracker = AssetTracker(
            shadow_bank=get_shadow_bank(),
            fractal_wallet=get_global_wallet()
        )
    return _global_asset_tracker
