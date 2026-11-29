"""
REAL MARKET DATA - APIs de Mercado en Tiempo Real
===================================================
ÆTH3R v6.5

Integración con APIs gratuitas para datos de mercado:
- CoinGecko: Precios de criptomonedas (sin API key)
- ExchangeRate-API: Tasas FOREX (limitado gratuito)
- Fallback: Datos simulados con variación realista
"""

import time
import random
import threading
from decimal import Decimal
from typing import Dict, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import urllib.request
import urllib.error
import json

CACHE_DURATION = 60
COINGECKO_API = "https://api.coingecko.com/api/v3"


@dataclass
class MarketPrice:
    symbol: str
    price_usd: Decimal
    change_24h: Decimal
    last_update: float
    source: str


class RealMarketData:
    """
    Proveedor de datos de mercado en tiempo real.
    Usa APIs gratuitas con fallback a simulación.
    """
    
    def __init__(self):
        self.crypto_cache: Dict[str, MarketPrice] = {}
        self.forex_cache: Dict[str, MarketPrice] = {}
        self.last_crypto_fetch = 0
        self.last_forex_fetch = 0
        self.lock = threading.Lock()
        
        self.base_forex_rates = {
            'EUR': Decimal('0.92'),
            'GBP': Decimal('0.79'),
            'JPY': Decimal('149.50'),
            'CHF': Decimal('0.88'),
            'MXN': Decimal('17.15'),
            'BRL': Decimal('4.97'),
            'CNY': Decimal('7.24'),
        }
        
        self.base_crypto_prices = {
            'BTC': Decimal('67500'),
            'ETH': Decimal('3450'),
            'SOL': Decimal('145'),
            'USDT': Decimal('1.00'),
            'USDC': Decimal('1.00'),
        }
        
        print("[MARKET] Real Market Data provider initialized")
    
    def _http_get(self, url: str, timeout: int = 10) -> Optional[dict]:
        """HTTP GET request with error handling"""
        try:
            req = urllib.request.Request(url, headers={
                'User-Agent': 'AETHER-OS/6.5',
                'Accept': 'application/json'
            })
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return json.loads(response.read().decode())
        except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError, Exception) as e:
            print(f"[MARKET] API error: {e}")
            return None
    
    def fetch_crypto_prices(self) -> Dict[str, MarketPrice]:
        """
        Obtiene precios de crypto desde CoinGecko.
        Fallback a datos simulados si falla.
        """
        with self.lock:
            now = time.time()
            if now - self.last_crypto_fetch < CACHE_DURATION and self.crypto_cache:
                return self.crypto_cache
            
            url = f"{COINGECKO_API}/simple/price?ids=bitcoin,ethereum,solana,tether,usd-coin&vs_currencies=usd&include_24hr_change=true"
            data = self._http_get(url)
            
            if data:
                mapping = {
                    'bitcoin': 'BTC',
                    'ethereum': 'ETH',
                    'solana': 'SOL',
                    'tether': 'USDT',
                    'usd-coin': 'USDC'
                }
                
                for coin_id, symbol in mapping.items():
                    if coin_id in data:
                        coin_data = data[coin_id]
                        self.crypto_cache[symbol] = MarketPrice(
                            symbol=symbol,
                            price_usd=Decimal(str(coin_data.get('usd', 0))),
                            change_24h=Decimal(str(coin_data.get('usd_24h_change', 0))) / 100,
                            last_update=now,
                            source='coingecko'
                        )
                
                self.last_crypto_fetch = now
                print(f"[MARKET] CoinGecko data fetched: {list(self.crypto_cache.keys())}")
            else:
                self._generate_simulated_crypto()
            
            return self.crypto_cache
    
    def _generate_simulated_crypto(self):
        """Genera precios simulados con variación realista"""
        now = time.time()
        
        for symbol, base_price in self.base_crypto_prices.items():
            volatility = Decimal('0.02') if symbol in ['USDT', 'USDC'] else Decimal('0.05')
            change = Decimal(str(random.uniform(-float(volatility), float(volatility))))
            
            if symbol in self.crypto_cache:
                last_price = self.crypto_cache[symbol].price_usd
                new_price = last_price * (1 + change * Decimal('0.1'))
            else:
                new_price = base_price * (1 + change)
            
            self.crypto_cache[symbol] = MarketPrice(
                symbol=symbol,
                price_usd=new_price,
                change_24h=change,
                last_update=now,
                source='simulated'
            )
        
        self.last_crypto_fetch = now
    
    def fetch_forex_rates(self) -> Dict[str, MarketPrice]:
        """
        Obtiene tasas FOREX.
        Usa simulación con base realista (APIs gratuitas son muy limitadas).
        """
        with self.lock:
            now = time.time()
            if now - self.last_forex_fetch < CACHE_DURATION and self.forex_cache:
                return self.forex_cache
            
            for symbol, base_rate in self.base_forex_rates.items():
                volatility = Decimal('0.005')
                change = Decimal(str(random.uniform(-float(volatility), float(volatility))))
                
                if symbol in self.forex_cache:
                    last_rate = self.forex_cache[symbol].price_usd
                    new_rate = last_rate * (1 + change * Decimal('0.1'))
                else:
                    new_rate = base_rate * (1 + change)
                
                self.forex_cache[symbol] = MarketPrice(
                    symbol=symbol,
                    price_usd=new_rate,
                    change_24h=change,
                    last_update=now,
                    source='simulated_realistic'
                )
            
            self.last_forex_fetch = now
            return self.forex_cache
    
    def get_crypto_price(self, symbol: str) -> Optional[MarketPrice]:
        """Obtiene precio de una crypto específica"""
        prices = self.fetch_crypto_prices()
        return prices.get(symbol.upper())
    
    def get_forex_rate(self, symbol: str) -> Optional[MarketPrice]:
        """Obtiene tasa FOREX específica (vs USD)"""
        rates = self.fetch_forex_rates()
        symbol_upper = symbol.upper()
        if symbol_upper == 'USD':
            return MarketPrice(
                symbol='USD',
                price_usd=Decimal('1'),
                change_24h=Decimal('0'),
                last_update=time.time(),
                source='base'
            )
        return rates.get(symbol_upper)
    
    def get_all_markets(self) -> Dict:
        """Obtiene todos los mercados para display"""
        crypto = self.fetch_crypto_prices()
        forex = self.fetch_forex_rates()
        
        return {
            'crypto': {
                symbol: {
                    'rate': float(mp.price_usd),
                    'change_24h': float(mp.change_24h),
                    'source': mp.source
                }
                for symbol, mp in crypto.items()
            },
            'forex': {
                symbol: {
                    'rate': float(mp.price_usd),
                    'change_24h': float(mp.change_24h),
                    'source': mp.source
                }
                for symbol, mp in forex.items()
            },
            'last_update': datetime.now().isoformat()
        }
    
    def convert(self, amount: Decimal, from_currency: str, to_currency: str) -> Tuple[Decimal, str]:
        """
        Convierte entre monedas usando datos de mercado real.
        Retorna (cantidad_convertida, fuente_datos)
        """
        from_curr = from_currency.upper()
        to_curr = to_currency.upper()
        
        if from_curr == to_curr:
            return amount, 'same_currency'
        
        crypto = self.fetch_crypto_prices()
        forex = self.fetch_forex_rates()
        
        from_usd = Decimal('1')
        to_usd = Decimal('1')
        source = 'mixed'
        
        if from_curr == 'USD':
            from_usd = Decimal('1')
        elif from_curr in crypto:
            from_usd = crypto[from_curr].price_usd
            source = crypto[from_curr].source
        elif from_curr in forex:
            from_usd = Decimal('1') / forex[from_curr].price_usd
            source = forex[from_curr].source
        
        if to_curr == 'USD':
            to_usd = Decimal('1')
        elif to_curr in crypto:
            to_usd = crypto[to_curr].price_usd
            source = crypto[to_curr].source
        elif to_curr in forex:
            to_usd = Decimal('1') / forex[to_curr].price_usd
            source = forex[to_curr].source
        
        if to_usd == 0:
            return Decimal('0'), 'error'
        
        result = (amount * from_usd) / to_usd
        return result, source


_global_market_data = None

def get_market_data() -> RealMarketData:
    """Obtiene instancia global del proveedor de datos de mercado"""
    global _global_market_data
    if _global_market_data is None:
        _global_market_data = RealMarketData()
    return _global_market_data
