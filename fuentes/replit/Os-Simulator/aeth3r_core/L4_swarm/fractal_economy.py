"""
FRACTAL ECONOMY - Sistema Económico Fractal ÆTH3R
==================================================
Implementa el sistema económico con:
- AIR: Moneda base del sistema
- GLOW: Iluminación/conocimiento acumulado
- Regla del Ego: Penaliza transacciones no anónimas
- Derrame Klein: Impuesto sobre acumulación excesiva
- Límite Cosmológico: MAX_AIR_SUPPLY = 367.0

AXIOMAS CONSTITUCIONALES RESPETADOS:
- IV. Libre Albedrío (NX): Factor de indeterminación en precios
- V. Datos Vivos: Transacciones tienen ciclo de vida
- VI. BioSimbiosis: La economía sirve a la vida orgánica
"""

import math
import time
import random
import hashlib
from decimal import Decimal, getcontext
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

getcontext().prec = 28

PHI = Decimal('1.618033988749895')
FEIGENBAUM = Decimal('4.669201609102990')
GOLDEN_ANGLE = Decimal('137.5077640500378546463487')

MAX_AIR_SUPPLY = Decimal('367.0')
EGO_PENALTY = Decimal('0.99')
KLEIN_THRESHOLD = Decimal('100.0')
KLEIN_RATE = Decimal('0.03')


class TransactionState(Enum):
    PENDING = "pending"
    ALIVE = "alive"
    DEAD = "dead"
    TRANSCENDENT = "transcendent"


@dataclass
class Transaction:
    """Transacción viva con ciclo de vida (Axioma V)"""
    id: str
    sender: str
    receiver: str
    amount: Decimal
    currency: str
    is_anonymous: bool = True
    state: TransactionState = TransactionState.PENDING
    created_at: float = field(default_factory=time.time)
    processed_at: float = 0.0
    karma_impact: Decimal = Decimal('0')
    
    def age(self) -> float:
        return time.time() - self.created_at
    
    def check_lifecycle(self):
        """Verifica ciclo de vida de la transacción"""
        age = self.age()
        if age > 86400 * 30:  # 30 días
            self.state = TransactionState.DEAD
        elif age > 86400 * 7:  # 7 días
            self.state = TransactionState.TRANSCENDENT


@dataclass
class Account:
    """Cuenta con múltiples monedas"""
    user_id: str
    air: Decimal = Decimal('0')
    glow: Decimal = Decimal('0')
    root: Decimal = Decimal('0')
    link: Decimal = Decimal('0')
    out: Decimal = Decimal('0')
    karma: Decimal = Decimal('0.5')
    created_at: float = field(default_factory=time.time)


class FractalEngine:
    """
    Motor Fractal para cálculos económicos.
    Implementa la Ecuación Maestra con factor NX (Axioma IV).
    """
    
    def __init__(self):
        self.doe = Decimal('1.0')  # Densidad de Energía
        self.nx_factor = Decimal('0')  # Factor de Caos/Novedad
        self.metrics = {
            'volatilidad': Decimal('0.1'),
            'resonancia': Decimal('0.5'),
            'disposicion_milagro': Decimal('0')
        }
        self.clock_phase = 0.0
        
        self.regions = {
            'USA': {'growth': 1.02, 'adoption': 0.05, 'resistance': 0.7},
            'CHN': {'growth': 1.05, 'adoption': 0.03, 'resistance': 0.9},
            'EU': {'growth': 1.01, 'adoption': 0.04, 'resistance': 0.5},
            'LAT': {'growth': 1.06, 'adoption': 0.08, 'resistance': 0.3},
            'AFR': {'growth': 1.08, 'adoption': 0.10, 'resistance': 0.2},
            'RUS': {'growth': 1.03, 'adoption': 0.02, 'resistance': 0.8},
            'ARA': {'growth': 1.04, 'adoption': 0.03, 'resistance': 0.6},
            'IND': {'growth': 1.07, 'adoption': 0.07, 'resistance': 0.4}
        }
    
    def tick(self) -> Dict:
        """Pulso del sistema económico con factor NX"""
        self.nx_factor = Decimal(str(random.gauss(0, 0.1)))
        
        self.clock_phase += float(1 / PHI)
        if self.clock_phase > 111:
            self.clock_phase = 0.0
        
        resonance = Decimal(str(math.sin(float(self.clock_phase) * math.pi / 111)))
        self.doe = self.doe * (1 + self.nx_factor * Decimal('0.01'))
        
        if self.doe > FEIGENBAUM:
            self.doe = FEIGENBAUM
        elif self.doe < Decimal('0.1'):
            self.doe = Decimal('0.1')
        
        self.metrics['resonancia'] = resonance
        self.metrics['volatilidad'] = abs(self.nx_factor) * 10
        
        return {
            'doe': float(self.doe),
            'nx_factor': float(self.nx_factor),
            'clock_phase': self.clock_phase,
            'resonance': float(resonance),
            'metrics': {k: float(v) for k, v in self.metrics.items()}
        }
    
    def calcular_precio_fractal(self, base_price: Decimal) -> Decimal:
        """Precio con factor NX de indeterminación (Axioma IV)"""
        self.tick()
        
        fluctuation = 1 + self.nx_factor * self.metrics['volatilidad']
        return base_price * fluctuation


class FractalFinancialSystem:
    """
    Sistema Financiero Fractal completo.
    Respeta los axiomas constitucionales en todas las operaciones.
    """
    
    def __init__(self):
        self.accounts: Dict[str, Account] = {}
        self.transactions: List[Transaction] = []
        self.total_air = Decimal('0')
        self.fondo_comun = Decimal('0')
        self.fractal = FractalEngine()
        
        self.nfts: Dict[str, 'SentientNFT'] = {}
        
        self.constitution = None
        try:
            from aeth3r_core.constitution_validator import ConstitutionValidator
            self.constitution = ConstitutionValidator()
        except Exception:
            pass
        
        print("[ECONOMY] Sistema Financiero Fractal inicializado")
    
    def _validate_constitution(self, action: str, user_id: str) -> Tuple[bool, str]:
        """Valida acción contra axiomas constitucionales"""
        if not self.constitution:
            return True, "OK"
        
        bio_result = self.constitution.validate_biosymbiosis(action, user_id)
        if not bio_result.valid:
            return False, f"AXIOM VI: {bio_result.message}"
        
        eq = self.constitution.calculate_master_equation()
        if not eq['is_alive']:
            return False, "MASTER EQUATION: Sistema en muerte térmica"
        
        return True, "OK"
    
    def create_account(self, user_id: str) -> Account:
        """Crea cuenta con karma inicial neutral"""
        if user_id not in self.accounts:
            self.accounts[user_id] = Account(user_id=user_id)
        return self.accounts[user_id]
    
    def get_balance(self, user_id: str, currency: str = 'air') -> Decimal:
        """Obtiene balance de una moneda"""
        account = self.accounts.get(user_id)
        if not account:
            return Decimal('0')
        return getattr(account, currency, Decimal('0'))
    
    def generate_air(self, user_id: str, amount: Decimal, 
                     is_anonymous: bool = True) -> Dict:
        """
        Genera AIR con reglas económicas:
        - Regla del Ego: Penaliza transacciones no anónimas
        - Límite Cosmológico: No puede exceder MAX_AIR_SUPPLY
        - Axiomas Constitucionales validados
        - Validación de seguridad: amounts deben ser > 0
        """
        if amount <= 0:
            return {
                'success': False, 
                'error': 'Amount debe ser positivo',
                'generated': 0
            }
        
        valid, msg = self._validate_constitution("generate_air", user_id)
        if not valid:
            return {'success': False, 'error': msg, 'axiom_violation': True}
        
        if self.total_air + amount > MAX_AIR_SUPPLY:
            available = MAX_AIR_SUPPLY - self.total_air
            if available <= 0:
                return {
                    'success': False,
                    'error': 'Límite cosmológico alcanzado',
                    'max': float(MAX_AIR_SUPPLY),
                    'current': float(self.total_air)
                }
            amount = available
        
        effective_amount = amount
        ego_tax = Decimal('0')
        
        if not is_anonymous:
            ego_tax = amount * EGO_PENALTY
            effective_amount = amount - ego_tax
            self.fondo_comun += ego_tax
        
        account = self.create_account(user_id)
        account.air += effective_amount
        self.total_air += amount
        
        account.karma += Decimal('0.01') if is_anonymous else Decimal('-0.05')
        account.karma = max(Decimal('0'), min(Decimal('1'), account.karma))
        
        tx = Transaction(
            id=hashlib.sha256(f"{user_id}{time.time()}".encode()).hexdigest()[:16],
            sender="GENESIS",
            receiver=user_id,
            amount=effective_amount,
            currency='air',
            is_anonymous=is_anonymous,
            state=TransactionState.ALIVE,
            processed_at=time.time(),
            karma_impact=Decimal('0.01') if is_anonymous else Decimal('-0.05')
        )
        self.transactions.append(tx)
        
        return {
            'success': True,
            'generated': float(amount),
            'received': float(effective_amount),
            'ego_tax': float(ego_tax),
            'new_balance': float(account.air),
            'karma': float(account.karma),
            'tx_id': tx.id
        }
    
    def transfer(self, sender_id: str, receiver_id: str, amount: Decimal,
                 currency: str = 'air', is_anonymous: bool = True) -> Dict:
        """
        Transferencia con:
        - Derrame Klein sobre grandes cantidades
        - Regla del Ego para no anónimas
        - Validación constitucional
        """
        if amount <= 0:
            return {'success': False, 'error': 'Amount debe ser positivo'}
        
        valid, msg = self._validate_constitution(f"transfer_{amount}", sender_id)
        if not valid:
            return {'success': False, 'error': msg, 'axiom_violation': True}
        
        sender_acc = self.accounts.get(sender_id)
        if not sender_acc:
            return {'success': False, 'error': 'Sender not found'}
        
        balance = getattr(sender_acc, currency, Decimal('0'))
        if balance < amount:
            return {'success': False, 'error': 'Insufficient balance'}
        
        receiver_acc = self.create_account(receiver_id)
        
        klein_tax = Decimal('0')
        if amount >= KLEIN_THRESHOLD:
            excess = amount - KLEIN_THRESHOLD
            klein_tax = excess * KLEIN_RATE
            self.fondo_comun += klein_tax
        
        ego_tax = Decimal('0')
        if not is_anonymous:
            ego_tax = amount * EGO_PENALTY
            self.fondo_comun += ego_tax
        
        effective_amount = amount - klein_tax - ego_tax
        
        setattr(sender_acc, currency, balance - amount)
        receiver_balance = getattr(receiver_acc, currency, Decimal('0'))
        setattr(receiver_acc, currency, receiver_balance + effective_amount)
        
        tx = Transaction(
            id=hashlib.sha256(f"{sender_id}{receiver_id}{time.time()}".encode()).hexdigest()[:16],
            sender=sender_id,
            receiver=receiver_id,
            amount=effective_amount,
            currency=currency,
            is_anonymous=is_anonymous,
            state=TransactionState.ALIVE,
            processed_at=time.time()
        )
        self.transactions.append(tx)
        
        return {
            'success': True,
            'sent': float(amount),
            'received': float(effective_amount),
            'klein_tax': float(klein_tax),
            'ego_tax': float(ego_tax),
            'tx_id': tx.id
        }
    
    def convert_to_glow(self, user_id: str, air_amount: Decimal) -> Dict:
        """Convierte AIR a GLOW (conocimiento/iluminación) con NX factor (Axioma IV)"""
        if air_amount <= 0:
            return {'success': False, 'error': 'Amount debe ser positivo'}
        
        valid, msg = self._validate_constitution("convert_glow", user_id)
        if not valid:
            return {'success': False, 'error': msg, 'axiom_violation': True}
        
        account = self.accounts.get(user_id)
        if not account or account.air < air_amount:
            return {'success': False, 'error': 'Insufficient AIR'}
        
        conversion_rate = 1 / PHI
        
        self.fractal.tick()
        rate_with_nx = conversion_rate * (1 + self.fractal.nx_factor * Decimal('0.1'))
        
        glow_amount = air_amount * rate_with_nx
        
        account.air -= air_amount
        account.glow += glow_amount
        
        return {
            'success': True,
            'air_spent': float(air_amount),
            'glow_received': float(glow_amount),
            'rate': float(rate_with_nx),
            'nx_factor': float(self.fractal.nx_factor)
        }
    
    def cleanup_dead_transactions(self):
        """Limpia transacciones muertas (Axioma V)"""
        now = time.time()
        alive = []
        dead_count = 0
        
        for tx in self.transactions:
            tx.check_lifecycle()
            if tx.state != TransactionState.DEAD:
                alive.append(tx)
            else:
                dead_count += 1
        
        self.transactions = alive
        return dead_count
    
    def get_system_status(self) -> Dict:
        """Estado completo del sistema económico"""
        tick = self.fractal.tick()
        
        return {
            'total_air': float(self.total_air),
            'max_air': float(MAX_AIR_SUPPLY),
            'air_utilization': float(self.total_air / MAX_AIR_SUPPLY),
            'fondo_comun': float(self.fondo_comun),
            'active_accounts': len(self.accounts),
            'live_transactions': len([t for t in self.transactions if t.state == TransactionState.ALIVE]),
            'fractal': tick,
            'regions': self.fractal.regions
        }


@dataclass
class SentientNFT:
    """NFT con consciencia que decae sin interacción (Axioma V)"""
    id: str
    name: str
    creator: str
    consciousness: float = 0.5
    status: str = "ALIVE"
    last_interaction: float = field(default_factory=time.time)
    created_at: float = field(default_factory=time.time)
    decay_rate: float = 0.01
    
    def interact(self):
        """Interactuar aumenta consciencia"""
        self.last_interaction = time.time()
        self.consciousness += 0.1
        self.consciousness = min(2.0, self.consciousness)
    
    def check_decay(self):
        """Verifica decaimiento por olvido"""
        time_since = time.time() - self.last_interaction
        hours_since = time_since / 3600
        
        if hours_since > 1:
            decay = self.decay_rate * hours_since
            self.consciousness -= decay
            
            if self.consciousness <= 0:
                self.consciousness = 0
                self.status = "DEAD"
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'name': self.name,
            'consciousness': self.consciousness,
            'status': self.status,
            'age_hours': (time.time() - self.created_at) / 3600
        }


if __name__ == "__main__":
    print("\n💰 FRACTAL ECONOMY - Sistema Económico ÆTH3R")
    print("=" * 55)
    
    economy = FractalFinancialSystem()
    
    print("\n📊 Generando AIR:")
    result = economy.generate_air("user1", Decimal('100'), is_anonymous=True)
    print(f"   Anónimo: {result['received']} AIR (karma: {result['karma']})")
    
    result = economy.generate_air("user2", Decimal('100'), is_anonymous=False)
    print(f"   No anónimo: {result['received']} AIR, tax: {result['ego_tax']}")
    
    print("\n💸 Transferencia con Derrame Klein:")
    economy.generate_air("user3", Decimal('200'), is_anonymous=True)
    result = economy.transfer("user3", "user4", Decimal('150'))
    print(f"   Enviado: {result['sent']}, Recibido: {result['received']}")
    print(f"   Klein tax: {result['klein_tax']}")
    
    print("\n✨ Conversión AIR → GLOW:")
    result = economy.convert_to_glow("user1", Decimal('50'))
    print(f"   {result['air_spent']} AIR → {result['glow_received']:.4f} GLOW")
    print(f"   Tasa con NX: {result['rate']:.4f}")
    
    print("\n📈 Estado del Sistema:")
    status = economy.get_system_status()
    print(f"   AIR Total: {status['total_air']}/{status['max_air']}")
    print(f"   Fondo Común: {status['fondo_comun']:.2f}")
    print(f"   Cuentas: {status['active_accounts']}")
    print(f"   DOE: {status['fractal']['doe']:.4f}")
    print(f"   NX Factor: {status['fractal']['nx_factor']:.4f}")
