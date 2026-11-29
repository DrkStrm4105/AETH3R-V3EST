"""
FOREX TABLE - Sistema de Conversión de Divisas
==============================================
Maneja las tasas de cambio entre AIR y divisas FIAT/Crypto.
Actualizado por Kr0noSync según ciclos temporales fractales.
"""

from decimal import Decimal, getcontext
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
import math
import random

getcontext().prec = 28

PHI = Decimal('1.618033988749895')
SACRED_PRIMES = [3, 5, 7, 11, 13, 17, 23]


@dataclass
class CurrencyRate:
    """Tasa de cambio para una divisa"""
    code: str
    name: str
    rate_to_air: Decimal
    change_24h: Decimal = Decimal('0')
    volume_24h: Decimal = Decimal('0')
    last_updated: str = ""
    
    def to_dict(self) -> Dict:
        return {
            'code': self.code,
            'name': self.name,
            'rate': float(self.rate_to_air),
            'change_24h': float(self.change_24h),
            'volume_24h': float(self.volume_24h),
            'last_updated': self.last_updated
        }


class ForexTable:
    """
    Tabla de conversión de divisas con actualizaciones fractales.
    Sincroniza con Kr0noSync para ajustes temporales.
    """
    
    VERSION = "1.0.0"
    
    BASE_RATES = {
        'AIR': {'name': 'ÆTH3R AIR', 'rate': Decimal('1.0')},
        'PULSE': {'name': 'Pulse Energy', 'rate': Decimal('0.1')},
        'GLOW': {'name': 'Glow Knowledge', 'rate': PHI},
        'KLEIN': {'name': 'Klein Flow', 'rate': Decimal('0.5')},
        'ROOT': {'name': 'Root Access', 'rate': Decimal('2.0')},
        'LINK': {'name': 'Link Connections', 'rate': Decimal('0.3')},
        'USD': {'name': 'US Dollar', 'rate': Decimal('9.60')},
        'EUR': {'name': 'Euro', 'rate': Decimal('8.80')},
        'GBP': {'name': 'British Pound', 'rate': Decimal('7.50')},
        'JPY': {'name': 'Japanese Yen', 'rate': Decimal('1400')},
        'CNY': {'name': 'Chinese Yuan', 'rate': Decimal('68.50')},
        'CHF': {'name': 'Swiss Franc', 'rate': Decimal('8.20')},
        'COP': {'name': 'Colombian Peso', 'rate': Decimal('36660')},
        'BRL': {'name': 'Brazilian Real', 'rate': Decimal('52.80')},
        'MXN': {'name': 'Mexican Peso', 'rate': Decimal('168.00')},
        'ARS': {'name': 'Argentine Peso', 'rate': Decimal('8500')},
        'BTC': {'name': 'Bitcoin', 'rate': Decimal('0.00023')},
        'ETH': {'name': 'Ethereum', 'rate': Decimal('0.0038')},
        'SOL': {'name': 'Solana', 'rate': Decimal('0.096')},
        'USDT': {'name': 'Tether', 'rate': Decimal('9.60')},
        'USDC': {'name': 'USD Coin', 'rate': Decimal('9.60')},
        'XAU': {'name': 'Gold (oz)', 'rate': Decimal('0.0046')},
        'XAG': {'name': 'Silver (oz)', 'rate': Decimal('0.38')},
    }
    
    def __init__(self, kronosync=None):
        self.kronosync = kronosync
        self.rates: Dict[str, CurrencyRate] = {}
        self.history: List[Dict] = []
        self.volatility_factor = Decimal('0.02')
        self.last_sync = datetime.now()
        
        self._initialize_rates()
    
    def _initialize_rates(self):
        """Inicializar tasas base"""
        for code, data in self.BASE_RATES.items():
            self.rates[code] = CurrencyRate(
                code=code,
                name=data['name'],
                rate_to_air=data['rate'],
                last_updated=datetime.now().isoformat()
            )
    
    def get_temporal_factor(self) -> Decimal:
        """Obtener factor temporal de Kr0noSync"""
        if self.kronosync:
            try:
                fractal_time = self.kronosync.get_fractal_time()
                return Decimal(str(fractal_time.get('sync_factor', 1.0)))
            except:
                pass
        
        hour = datetime.now().hour
        minute = datetime.now().minute
        
        phi_mod = Decimal(str((hour * 60 + minute) % 137.5)) / Decimal('137.5')
        return Decimal('0.9') + phi_mod * Decimal('0.2')
    
    def update_rates(self, tick: int = 0):
        """
        Actualizar todas las tasas con variación fractal.
        Llamado periódicamente o por Kr0noSync.
        """
        temporal_factor = self.get_temporal_factor()
        now = datetime.now().isoformat()
        
        for code, currency in self.rates.items():
            if code in ['AIR']:
                continue
            
            noise = Decimal(str(random.gauss(0, 0.005)))
            prime_adjustment = Decimal('0')
            for prime in SACRED_PRIMES:
                if tick % prime == 0:
                    prime_adjustment += Decimal(str(0.001 * (1 if random.random() > 0.5 else -1)))
            
            adjustment = (Decimal('1') + noise + prime_adjustment) * temporal_factor
            base_rate = self.BASE_RATES[code]['rate']
            
            new_rate = base_rate * adjustment
            
            if currency.rate_to_air > 0:
                change = ((new_rate - currency.rate_to_air) / currency.rate_to_air) * 100
            else:
                change = Decimal('0')
            
            currency.rate_to_air = new_rate
            currency.change_24h = change
            currency.volume_24h = Decimal(str(random.uniform(10000, 1000000)))
            currency.last_updated = now
        
        self.last_sync = datetime.now()
        
        snapshot = {
            'timestamp': now,
            'tick': tick,
            'temporal_factor': float(temporal_factor),
            'rates_count': len(self.rates)
        }
        self.history.append(snapshot)
        
        if len(self.history) > 100:
            self.history = self.history[-100:]
    
    def convert(self, amount: Decimal, from_currency: str, to_currency: str) -> Dict:
        """Convertir entre cualquier par de divisas"""
        if from_currency not in self.rates:
            return {'success': False, 'error': f'Unknown currency: {from_currency}'}
        if to_currency not in self.rates:
            return {'success': False, 'error': f'Unknown currency: {to_currency}'}
        
        from_rate = self.rates[from_currency].rate_to_air
        to_rate = self.rates[to_currency].rate_to_air
        
        if from_currency == 'AIR':
            air_amount = amount
        else:
            air_amount = amount / from_rate
        
        if to_currency == 'AIR':
            result = air_amount
        else:
            result = air_amount * to_rate
        
        temporal_factor = self.get_temporal_factor()
        bonus = Decimal('0')
        if temporal_factor > Decimal('1.05'):
            bonus = result * (temporal_factor - Decimal('1')) * Decimal('0.1')
            result += bonus
        
        return {
            'success': True,
            'from': {
                'currency': from_currency,
                'amount': float(amount),
                'rate': float(from_rate)
            },
            'to': {
                'currency': to_currency,
                'amount': float(result),
                'rate': float(to_rate)
            },
            'air_intermediate': float(air_amount),
            'temporal_factor': float(temporal_factor),
            'temporal_bonus': float(bonus),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_rates_by_category(self) -> Dict:
        """Obtener tasas organizadas por categoría"""
        internal = {}
        fiat = {}
        crypto = {}
        commodities = {}
        
        internal_codes = ['AIR', 'PULSE', 'GLOW', 'KLEIN', 'ROOT', 'LINK']
        fiat_codes = ['USD', 'EUR', 'GBP', 'JPY', 'CNY', 'CHF', 'COP', 'BRL', 'MXN', 'ARS']
        crypto_codes = ['BTC', 'ETH', 'SOL', 'USDT', 'USDC']
        commodity_codes = ['XAU', 'XAG']
        
        for code, currency in self.rates.items():
            rate_dict = {
                'rate': float(currency.rate_to_air),
                'change_24h': float(currency.change_24h)
            }
            
            if code in internal_codes:
                internal[code] = rate_dict
            elif code in fiat_codes:
                fiat[code] = rate_dict
            elif code in crypto_codes:
                crypto[code] = rate_dict
            elif code in commodity_codes:
                commodities[code] = rate_dict
        
        return {
            'internal': internal,
            'forex': fiat,
            'crypto': crypto,
            'commodities': commodities
        }
    
    def get_all_rates(self) -> Dict[str, Dict]:
        """Obtener todas las tasas actuales"""
        return {code: currency.to_dict() for code, currency in self.rates.items()}
    
    def get_air_value_in(self, currency: str, air_amount: Decimal = Decimal('1')) -> Decimal:
        """Obtener valor de AIR en una divisa específica"""
        if currency not in self.rates:
            return Decimal('0')
        return air_amount * self.rates[currency].rate_to_air
    
    def get_status(self) -> Dict:
        """Obtener estado del sistema Forex"""
        return {
            'version': self.VERSION,
            'currencies_count': len(self.rates),
            'last_sync': self.last_sync.isoformat(),
            'temporal_factor': float(self.get_temporal_factor()),
            'volatility_factor': float(self.volatility_factor),
            'history_length': len(self.history),
            'air_usd_rate': float(self.rates['USD'].rate_to_air),
            'air_btc_rate': float(self.rates['BTC'].rate_to_air)
        }


_forex_table_instance = None

def get_forex_table(kronosync=None) -> ForexTable:
    """Obtener instancia singleton de ForexTable"""
    global _forex_table_instance
    if _forex_table_instance is None:
        _forex_table_instance = ForexTable(kronosync)
    return _forex_table_instance
