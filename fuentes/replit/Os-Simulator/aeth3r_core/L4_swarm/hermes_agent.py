"""
HERMES AGENT - Agente Negociador Fiat ÆTH3R v6.4
=================================================
El Puente entre Economía Soberana y Sistema Fiat.

No vende tokens; vende TIEMPO DE SOBERANÍA.
1 PULSE = 1 Segundo de Vida Soberana Protegida por DATAKAI.

AXIOMA DE GARANTÍA 100%:
- El valor Fiat se ajusta para igualar el estándar de vida, no al revés.
- Tasa basada en uso real (Soberanía), no especulación.

多维经济管理器 - Gestor Económico Multidimensional
Con acceso a mercados FOREX y crypto en pareo DeFi-centrado.
"""

import time
import math
import hashlib
import random
from decimal import Decimal, getcontext, ROUND_HALF_UP
from typing import Dict, Tuple, List, Optional
from dataclasses import dataclass, field
from enum import Enum

getcontext().prec = 28

PHI = Decimal('1.618033988749894848204586834')
KLEIN_RATE = Decimal('0.23')
KLEIN_THRESHOLD = Decimal('100')


class ExchangeDirection(Enum):
    TO_FIAT = "to_fiat"
    TO_CRYPTO = "to_crypto"
    INTERNAL = "internal"


class MarketType(Enum):
    FOREX = "forex"
    CRYPTO = "crypto"
    INTERNAL = "internal"


@dataclass
class MarketRate:
    """Tasa de mercado en tiempo real"""
    pair: str
    rate: Decimal
    source: str
    timestamp: float
    volatility: Decimal = Decimal('0')
    volume_24h: Decimal = Decimal('0')


@dataclass
class ExchangeResult:
    success: bool
    from_amount: Decimal
    from_currency: str
    to_amount: Decimal
    to_currency: str
    rate: Decimal
    fee: Decimal
    transaction_id: str
    kronos_sync: float
    phase: str
    timestamp: float
    metadata: Dict = field(default_factory=dict)


class HermesAgent:
    """
    Agente de Arbitraje Ontológico.
    Convención: 1 PULSE = 1 segundo de existencia soberana verificada.
    """
    
    BASE_RATES = {
        'PULSE_USD': Decimal('0.01'),
        'AIR_USD': Decimal('0.10'),
        'GLOW_USD': Decimal('1.00'),
        'KLEIN_USD': Decimal('0.05'),
        'ROOT_USD': Decimal('0.50'),
        'LINK_USD': Decimal('0.03'),
    }
    
    FOREX_PAIRS = {
        'EUR_USD': Decimal('1.08'),
        'GBP_USD': Decimal('1.27'),
        'JPY_USD': Decimal('0.0067'),
        'CHF_USD': Decimal('1.13'),
        'MXN_USD': Decimal('0.058'),
        'BRL_USD': Decimal('0.20'),
    }
    
    CRYPTO_PAIRS = {
        'BTC_USD': Decimal('67000'),
        'ETH_USD': Decimal('3500'),
        'SOL_USD': Decimal('145'),
        'USDT_USD': Decimal('1.0'),
        'USDC_USD': Decimal('1.0'),
    }
    
    def __init__(self, kronos_instance, akashic_instance=None):
        self.kronos = kronos_instance
        self.akashic = akashic_instance
        
        self.fiat_reserves = {
            'USD': Decimal('100000'),
            'EUR': Decimal('50000'),
            'GBP': Decimal('30000'),
            'MXN': Decimal('500000'),
        }
        
        self.crypto_reserves = {
            'USDT': Decimal('50000'),
            'USDC': Decimal('50000'),
        }
        
        self.resonance_pool = Decimal('0')
        self.transaction_log: List[ExchangeResult] = []
        
        self.fee_rate = Decimal('0.01')
        self.min_exchange = Decimal('0.001')
        
        self.statistics = {
            'total_exchanges': 0,
            'volume_to_fiat': Decimal('0'),
            'volume_to_crypto': Decimal('0'),
            'volume_internal': Decimal('0'),
            'fees_collected': Decimal('0'),
            'klein_redistributed': Decimal('0')
        }
        
        print("[HERMES] Agente negociador inicializado - Puente Fiat activo")
    
    def _simulate_market_data(self, pair: str, market_type: MarketType) -> MarketRate:
        """Obtiene datos de mercado - usa API real cuando está disponible"""
        try:
            from aeth3r_core.L4_swarm.real_market_data import get_market_data
            market_provider = get_market_data()
            
            if market_type == MarketType.CRYPTO:
                parts = pair.split('_')
                if len(parts) >= 1:
                    crypto_price = market_provider.get_crypto_price(parts[0])
                    if crypto_price:
                        return MarketRate(
                            pair=pair,
                            rate=crypto_price.price_usd,
                            source=crypto_price.source,
                            timestamp=crypto_price.last_update,
                            volatility=abs(crypto_price.change_24h),
                            volume_24h=Decimal('0')
                        )
            
            elif market_type == MarketType.FOREX:
                parts = pair.split('_')
                if len(parts) >= 2:
                    from_curr, to_curr = parts[0], parts[1]
                    from_rate = market_provider.get_forex_rate(from_curr)
                    to_rate = market_provider.get_forex_rate(to_curr)
                    
                    if from_rate and to_rate:
                        if to_rate.price_usd != 0:
                            rate = from_rate.price_usd / to_rate.price_usd
                        else:
                            rate = from_rate.price_usd
                        
                        return MarketRate(
                            pair=pair,
                            rate=rate,
                            source=f"{from_rate.source}/{to_rate.source}",
                            timestamp=max(from_rate.last_update, to_rate.last_update),
                            volatility=abs(from_rate.change_24h + to_rate.change_24h) / 2,
                            volume_24h=Decimal('0')
                        )
                elif len(parts) == 1:
                    forex_rate = market_provider.get_forex_rate(parts[0])
                    if forex_rate:
                        return MarketRate(
                            pair=pair,
                            rate=forex_rate.price_usd,
                            source=forex_rate.source,
                            timestamp=forex_rate.last_update,
                            volatility=abs(forex_rate.change_24h),
                            volume_24h=Decimal('0')
                        )
        except Exception as e:
            print(f"[HERMES] Real market data error: {e}, using fallback")
        
        if market_type == MarketType.FOREX:
            base_rate = self.FOREX_PAIRS.get(pair, Decimal('1.0'))
        elif market_type == MarketType.CRYPTO:
            base_rate = self.CRYPTO_PAIRS.get(pair, Decimal('1.0'))
        else:
            base_rate = self.BASE_RATES.get(pair, Decimal('0.01'))
        
        volatility = Decimal(str(random.uniform(0.001, 0.02)))
        fluctuation = Decimal('1') + (volatility * Decimal(str(random.choice([-1, 1]))))
        
        return MarketRate(
            pair=pair,
            rate=base_rate * fluctuation,
            source='HERMES_SIMULATED',
            timestamp=time.time(),
            volatility=volatility,
            volume_24h=Decimal(str(random.uniform(1000000, 50000000)))
        )
    
    def get_forex_rate(self, from_currency: str, to_currency: str) -> Decimal:
        """Obtiene tasa FOREX"""
        pair = f"{from_currency}_{to_currency}"
        reverse_pair = f"{to_currency}_{from_currency}"
        
        if pair in self.FOREX_PAIRS:
            market = self._simulate_market_data(pair, MarketType.FOREX)
            return market.rate
        elif reverse_pair in self.FOREX_PAIRS:
            market = self._simulate_market_data(reverse_pair, MarketType.FOREX)
            return Decimal('1') / market.rate
        
        if to_currency == 'USD':
            return Decimal('1.0')
        
        return Decimal('1.0')
    
    def get_crypto_rate(self, symbol: str) -> Decimal:
        """Obtiene tasa crypto en USD"""
        pair = f"{symbol}_USD"
        if pair in self.CRYPTO_PAIRS:
            market = self._simulate_market_data(pair, MarketType.CRYPTO)
            return market.rate
        return Decimal('0')
    
    def calculate_ontological_rate(self, from_currency: str, to_currency: str) -> Tuple[Decimal, Dict]:
        """
        Calcula tasa ontológica basada en:
        1. Tasa base del mercado
        2. Factor de sincronía Kr0noSync
        3. Fase cristalina actual
        """
        kronos_state = self.kronos.get_state()
        sync_factor = kronos_state.sync_factor
        
        internal_currencies = ['AIR', 'PULSE', 'GLOW', 'KLEIN', 'ROOT', 'LINK']
        fiat_currencies = ['USD', 'EUR', 'GBP', 'MXN', 'BRL', 'JPY', 'CHF']
        crypto_currencies = ['BTC', 'ETH', 'SOL', 'USDT', 'USDC']
        
        if from_currency in internal_currencies and to_currency in fiat_currencies:
            base_pair = f"{from_currency}_{to_currency}"
            if to_currency != 'USD':
                usd_rate = self.BASE_RATES.get(f"{from_currency}_USD", Decimal('0.01'))
                forex_rate = self.get_forex_rate('USD', to_currency)
                base_rate = usd_rate * forex_rate
            else:
                base_rate = self.BASE_RATES.get(base_pair, Decimal('0.01'))
        
        elif from_currency in fiat_currencies and to_currency in internal_currencies:
            base_pair = f"{to_currency}_USD"
            base_internal_rate = self.BASE_RATES.get(base_pair, Decimal('0.01'))
            if from_currency != 'USD':
                forex_rate = self.get_forex_rate(from_currency, 'USD')
                base_rate = forex_rate / base_internal_rate
            else:
                base_rate = Decimal('1') / base_internal_rate
        
        elif from_currency in crypto_currencies or to_currency in crypto_currencies:
            if from_currency in crypto_currencies:
                crypto_rate = self.get_crypto_rate(from_currency)
                if to_currency in internal_currencies:
                    internal_rate = self.BASE_RATES.get(f"{to_currency}_USD", Decimal('0.01'))
                    base_rate = crypto_rate / internal_rate
                else:
                    base_rate = crypto_rate
            else:
                crypto_rate = self.get_crypto_rate(to_currency)
                if from_currency in internal_currencies:
                    internal_rate = self.BASE_RATES.get(f"{from_currency}_USD", Decimal('0.01'))
                    base_rate = internal_rate / crypto_rate
                else:
                    base_rate = Decimal('1') / crypto_rate
        
        else:
            base_rate = Decimal('1.0')
        
        rate_multiplier = self.kronos.get_optimal_rate_multiplier()
        adjusted_rate = base_rate * rate_multiplier
        
        if kronos_state.phase.name == 'PORTAL':
            adjusted_rate = base_rate
        elif kronos_state.phase.name == 'INFRASONIDO':
            adjusted_rate = base_rate / PHI
        
        metadata = {
            'base_rate': float(base_rate),
            'adjusted_rate': float(adjusted_rate),
            'sync_factor': float(sync_factor),
            'phase': kronos_state.phase.name,
            'quality': kronos_state.quality.value,
            'rate_multiplier': float(rate_multiplier)
        }
        
        return adjusted_rate, metadata
    
    def _apply_klein_law(self, amount: Decimal) -> Tuple[Decimal, Decimal]:
        """
        Aplica Ley de Klein: derrame 23% sobre cantidades > 100.
        El derrame va al Fondo Común Universal.
        """
        if amount > KLEIN_THRESHOLD:
            derrame = (amount - KLEIN_THRESHOLD) * KLEIN_RATE
            net_amount = amount - derrame
            self.statistics['klein_redistributed'] += derrame
            return net_amount, derrame
        return amount, Decimal('0')
    
    def exchange(self, amount: Decimal, from_currency: str, to_currency: str,
                 apply_klein: bool = True) -> ExchangeResult:
        """
        Ejecuta intercambio entre divisas.
        El acto de cambio es un acto de consentimiento.
        """
        from_currency = from_currency.upper()
        to_currency = to_currency.upper()
        
        is_valid, validation = self.kronos.validate_moment('exchange')
        if not is_valid:
            return ExchangeResult(
                success=False,
                from_amount=amount,
                from_currency=from_currency,
                to_amount=Decimal('0'),
                to_currency=to_currency,
                rate=Decimal('0'),
                fee=Decimal('0'),
                transaction_id='',
                kronos_sync=validation['sync_factor'],
                phase=validation['phase'],
                timestamp=time.time(),
                metadata={'error': 'Momento temporal no óptimo', 'validation': validation}
            )
        
        if amount < self.min_exchange:
            return ExchangeResult(
                success=False,
                from_amount=amount,
                from_currency=from_currency,
                to_amount=Decimal('0'),
                to_currency=to_currency,
                rate=Decimal('0'),
                fee=Decimal('0'),
                transaction_id='',
                kronos_sync=validation['sync_factor'],
                phase=validation['phase'],
                timestamp=time.time(),
                metadata={'error': f'Monto mínimo: {self.min_exchange}'}
            )
        
        net_amount = amount
        klein_derrame = Decimal('0')
        if apply_klein:
            net_amount, klein_derrame = self._apply_klein_law(amount)
        
        rate, rate_metadata = self.calculate_ontological_rate(from_currency, to_currency)
        
        gross_result = net_amount * rate
        fee = gross_result * self.fee_rate
        net_result = gross_result - fee
        
        self.resonance_pool += fee
        self.statistics['fees_collected'] += fee
        
        tx_id = hashlib.sha256(
            f"{time.time()}{amount}{from_currency}{to_currency}".encode()
        ).hexdigest()[:16]
        
        self.statistics['total_exchanges'] += 1
        
        internal_currencies = ['AIR', 'PULSE', 'GLOW', 'KLEIN', 'ROOT', 'LINK']
        if from_currency in internal_currencies:
            self.statistics['volume_to_fiat'] += net_result
        elif to_currency in internal_currencies:
            self.statistics['volume_to_crypto'] += amount
        else:
            self.statistics['volume_internal'] += amount
        
        result = ExchangeResult(
            success=True,
            from_amount=amount,
            from_currency=from_currency,
            to_amount=net_result,
            to_currency=to_currency,
            rate=rate,
            fee=fee,
            transaction_id=f"HERMES_{tx_id}",
            kronos_sync=validation['sync_factor'],
            phase=validation['phase'],
            timestamp=time.time(),
            metadata={
                **rate_metadata,
                'klein_derrame': float(klein_derrame),
                'gross_result': float(gross_result),
                'net_amount_after_klein': float(net_amount)
            }
        )
        
        self.transaction_log.append(result)
        
        return result
    
    def get_market_overview(self) -> Dict:
        """Vista general de mercados"""
        kronos_state = self.kronos.get_state()
        
        internal_rates = {}
        for pair, base_rate in self.BASE_RATES.items():
            rate, _ = self.calculate_ontological_rate(
                pair.split('_')[0], 
                pair.split('_')[1]
            )
            internal_rates[pair] = {
                'base': float(base_rate),
                'adjusted': float(rate),
                'delta_pct': float((rate - base_rate) / base_rate * 100)
            }
        
        forex_rates = {}
        for pair, base_rate in self.FOREX_PAIRS.items():
            market = self._simulate_market_data(pair, MarketType.FOREX)
            forex_rates[pair] = {
                'rate': float(market.rate),
                'volatility': float(market.volatility),
                'volume_24h': float(market.volume_24h)
            }
        
        crypto_rates = {}
        for pair, base_rate in self.CRYPTO_PAIRS.items():
            market = self._simulate_market_data(pair, MarketType.CRYPTO)
            crypto_rates[pair] = {
                'rate': float(market.rate),
                'volatility': float(market.volatility),
                'volume_24h': float(market.volume_24h)
            }
        
        return {
            'kronos': {
                'sync_factor': float(kronos_state.sync_factor),
                'phase': kronos_state.phase.name,
                'quality': kronos_state.quality.value,
                'optimal_for_exchange': kronos_state.optimal_for_exchange
            },
            'internal_markets': internal_rates,
            'forex_markets': forex_rates,
            'crypto_markets': crypto_rates,
            'reserves': {
                'fiat': {k: float(v) for k, v in self.fiat_reserves.items()},
                'crypto': {k: float(v) for k, v in self.crypto_reserves.items()}
            },
            'statistics': {
                k: float(v) if isinstance(v, Decimal) else v 
                for k, v in self.statistics.items()
            }
        }
    
    def get_quote(self, amount: Decimal, from_currency: str, to_currency: str) -> Dict:
        """Obtiene cotización sin ejecutar"""
        rate, metadata = self.calculate_ontological_rate(from_currency.upper(), to_currency.upper())
        net_amount, klein = self._apply_klein_law(amount)
        gross = net_amount * rate
        fee = gross * self.fee_rate
        net = gross - fee
        
        is_valid, validation = self.kronos.validate_moment('exchange')
        
        return {
            'from_amount': float(amount),
            'from_currency': from_currency.upper(),
            'to_amount': float(net),
            'to_currency': to_currency.upper(),
            'rate': float(rate),
            'fee': float(fee),
            'fee_rate': float(self.fee_rate),
            'klein_derrame': float(klein),
            'is_optimal_moment': is_valid,
            'kronos': validation,
            'rate_metadata': metadata
        }
    
    def get_transaction_history(self, limit: int = 20) -> List[Dict]:
        """Historial de transacciones"""
        return [
            {
                'tx_id': tx.transaction_id,
                'from': f"{float(tx.from_amount)} {tx.from_currency}",
                'to': f"{float(tx.to_amount):.6f} {tx.to_currency}",
                'rate': float(tx.rate),
                'fee': float(tx.fee),
                'phase': tx.phase,
                'sync': tx.kronos_sync,
                'timestamp': tx.timestamp
            }
            for tx in self.transaction_log[-limit:]
        ]


_global_hermes = None

def get_hermes() -> HermesAgent:
    """Obtiene instancia global del agente Hermes"""
    global _global_hermes
    if _global_hermes is None:
        from aeth3r_core.L4_swarm.kronosync import get_kronos
        _global_hermes = HermesAgent(get_kronos())
    return _global_hermes
