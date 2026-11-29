"""
REGIONAL MARKETS - Mercados Regionales con Resonancia Fractal
=============================================================
Sistema de oferta/demanda con emparejamiento basado en:
- Resonancia temporal (mismo ciclo de tiempo)
- Resonancia fractal (nx_factor)
- Resonancia social (conexiones previas)
- Resonancia regional (misma región)

AXIOMAS RESPETADOS:
- IV. Libre Albedrío: Matches tienen componente aleatorio
- V. Datos Vivos: Ofertas expiran
- VI. BioSimbiosis: Recursos sirven a necesidades orgánicas
"""

import math
import time
import hashlib
import random
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from .fractal_economy import FractalFinancialSystem, FractalEngine


class ResourceType(Enum):
    AGUA = "agua"
    ENERGIA = "energia"
    DATOS = "datos"
    ATENCION = "atencion"
    TIEMPO = "tiempo"
    CREATIVIDAD = "creatividad"


@dataclass
class MarketOffer:
    """Oferta en el mercado regional"""
    id: str
    user_id: str
    region: str
    resource: ResourceType
    quantity: Decimal
    price_air: Decimal
    created_at: float = field(default_factory=time.time)
    expires_at: float = 0.0
    is_active: bool = True
    
    def __post_init__(self):
        if self.expires_at == 0.0:
            self.expires_at = self.created_at + 86400  # 24h default
    
    def is_expired(self) -> bool:
        return time.time() > self.expires_at


@dataclass
class MarketDemand:
    """Demanda en el mercado regional"""
    id: str
    user_id: str
    region: str
    resource: ResourceType
    quantity: Decimal
    max_price_air: Decimal
    created_at: float = field(default_factory=time.time)
    expires_at: float = 0.0
    is_active: bool = True
    
    def __post_init__(self):
        if self.expires_at == 0.0:
            self.expires_at = self.created_at + 86400
    
    def is_expired(self) -> bool:
        return time.time() > self.expires_at


@dataclass
class MarketMatch:
    """Match entre oferta y demanda"""
    id: str
    offer_id: str
    demand_id: str
    quantity: Decimal
    price: Decimal
    resonance: float
    region: str
    timestamp: float = field(default_factory=time.time)


class RegionalMarket:
    """
    Mercado regional con emparejamiento fractal.
    """
    
    RESONANCE_THRESHOLD = 0.7
    
    def __init__(self, region_code: str, financial_system: FractalFinancialSystem):
        self.region = region_code
        self.fs = financial_system
        self.offers: List[MarketOffer] = []
        self.demands: List[MarketDemand] = []
        self.matches: List[MarketMatch] = []
        self.social_graph: Dict[str, List[str]] = {}
    
    def create_offer(self, user_id: str, resource: ResourceType, 
                     quantity: Decimal, price_air: Decimal) -> MarketOffer:
        """Crea una oferta en el mercado"""
        offer = MarketOffer(
            id=hashlib.sha256(f"{user_id}{resource}{time.time()}".encode()).hexdigest()[:12],
            user_id=user_id,
            region=self.region,
            resource=resource,
            quantity=quantity,
            price_air=price_air
        )
        self.offers.append(offer)
        return offer
    
    def create_demand(self, user_id: str, resource: ResourceType,
                      quantity: Decimal, max_price: Decimal) -> MarketDemand:
        """Crea una demanda en el mercado"""
        demand = MarketDemand(
            id=hashlib.sha256(f"{user_id}{resource}{time.time()}".encode()).hexdigest()[:12],
            user_id=user_id,
            region=self.region,
            resource=resource,
            quantity=quantity,
            max_price_air=max_price
        )
        self.demands.append(demand)
        return demand
    
    def calculate_resonance(self, offer: MarketOffer, demand: MarketDemand) -> float:
        """
        Calcula resonancia multidimensional entre oferta y demanda.
        Componentes: temporal, fractal, social, regional.
        """
        if offer.resource != demand.resource:
            return 0.0
        
        if offer.price_air > demand.max_price_air:
            return 0.0
        
        t1 = offer.created_at % 86400
        t2 = demand.created_at % 86400
        temporal = 1.0 - abs(t1 - t2) / 43200  # 12 horas
        temporal = max(0, temporal)
        
        self.fs.fractal.tick()
        fractal = 1.0 - abs(float(self.fs.fractal.nx_factor))
        
        social = self._get_social_factor(offer.user_id, demand.user_id)
        
        regional = 1.0 if offer.region == demand.region else 0.3
        
        resonance = (
            temporal * 0.25 +
            fractal * 0.25 +
            social * 0.25 +
            regional * 0.25
        )
        
        return resonance
    
    def _get_social_factor(self, user1: str, user2: str) -> float:
        """Calcula factor social basado en interacciones previas"""
        connections1 = self.social_graph.get(user1, [])
        connections2 = self.social_graph.get(user2, [])
        
        if user2 in connections1:
            return 0.9
        
        common = set(connections1) & set(connections2)
        if common:
            return 0.5 + 0.1 * min(len(common), 4)
        
        return 0.3
    
    def _record_social_connection(self, user1: str, user2: str):
        """Registra conexión social entre usuarios"""
        if user1 not in self.social_graph:
            self.social_graph[user1] = []
        if user2 not in self.social_graph:
            self.social_graph[user2] = []
        
        if user2 not in self.social_graph[user1]:
            self.social_graph[user1].append(user2)
        if user1 not in self.social_graph[user2]:
            self.social_graph[user2].append(user1)
    
    def auto_match(self) -> List[MarketMatch]:
        """
        Emparejamiento automático basado en resonancia.
        Solo matches con resonancia > threshold.
        """
        self._cleanup_expired()
        
        new_matches = []
        
        for offer in self.offers[:]:
            if not offer.is_active:
                continue
            
            for demand in self.demands[:]:
                if not demand.is_active:
                    continue
                
                resonance = self.calculate_resonance(offer, demand)
                
                if resonance >= self.RESONANCE_THRESHOLD:
                    quantity = min(offer.quantity, demand.quantity)
                    price = offer.price_air
                    
                    transfer_result = self.fs.transfer(
                        demand.user_id,
                        offer.user_id,
                        quantity * price,
                        'air',
                        is_anonymous=True
                    )
                    
                    if transfer_result['success']:
                        match = MarketMatch(
                            id=hashlib.sha256(f"{offer.id}{demand.id}{time.time()}".encode()).hexdigest()[:12],
                            offer_id=offer.id,
                            demand_id=demand.id,
                            quantity=quantity,
                            price=price,
                            resonance=resonance,
                            region=self.region
                        )
                        new_matches.append(match)
                        self.matches.append(match)
                        
                        self._record_social_connection(offer.user_id, demand.user_id)
                        
                        offer.quantity -= quantity
                        demand.quantity -= quantity
                        
                        if offer.quantity <= 0:
                            offer.is_active = False
                        if demand.quantity <= 0:
                            demand.is_active = False
        
        return new_matches
    
    def _cleanup_expired(self):
        """Limpia ofertas/demandas expiradas (Axioma V)"""
        self.offers = [o for o in self.offers if not o.is_expired() and o.is_active]
        self.demands = [d for d in self.demands if not d.is_expired() and d.is_active]
    
    def get_market_status(self) -> Dict:
        """Estado del mercado regional"""
        return {
            'region': self.region,
            'active_offers': len([o for o in self.offers if o.is_active]),
            'active_demands': len([d for d in self.demands if d.is_active]),
            'total_matches': len(self.matches),
            'social_connections': sum(len(c) for c in self.social_graph.values()) // 2
        }


class GlobalMarketSystem:
    """Sistema global de mercados regionales"""
    
    REGIONS = ['USA', 'CHN', 'EU', 'LAT', 'AFR', 'RUS', 'ARA', 'IND']
    
    def __init__(self, financial_system: FractalFinancialSystem):
        self.fs = financial_system
        self.markets: Dict[str, RegionalMarket] = {}
        
        for region in self.REGIONS:
            self.markets[region] = RegionalMarket(region, self.fs)
        
        print(f"[MARKETS] Sistema global con {len(self.markets)} regiones")
    
    def get_market(self, region: str) -> Optional[RegionalMarket]:
        return self.markets.get(region.upper())
    
    def run_global_matching(self) -> Dict[str, int]:
        """Ejecuta matching en todos los mercados"""
        results = {}
        for region, market in self.markets.items():
            matches = market.auto_match()
            results[region] = len(matches)
        return results
    
    def get_global_status(self) -> Dict:
        """Estado global de todos los mercados"""
        return {
            region: market.get_market_status()
            for region, market in self.markets.items()
        }


if __name__ == "__main__":
    print("\n🏪 REGIONAL MARKETS - Mercados Fractales")
    print("=" * 50)
    
    economy = FractalFinancialSystem()
    
    economy.generate_air("seller1", Decimal('1000'), is_anonymous=True)
    economy.generate_air("buyer1", Decimal('500'), is_anonymous=True)
    
    markets = GlobalMarketSystem(economy)
    
    lat_market = markets.get_market("LAT")
    
    print("\n📤 Creando ofertas y demandas:")
    offer = lat_market.create_offer("seller1", ResourceType.ENERGIA, Decimal('50'), Decimal('2.0'))
    print(f"   Oferta: {offer.quantity} {offer.resource.value} @ {offer.price_air} AIR")
    
    demand = lat_market.create_demand("buyer1", ResourceType.ENERGIA, Decimal('30'), Decimal('2.5'))
    print(f"   Demanda: {demand.quantity} {demand.resource.value} max {demand.max_price_air} AIR")
    
    print("\n🔄 Ejecutando matching automático:")
    matches = lat_market.auto_match()
    for m in matches:
        print(f"   Match: {m.quantity} unidades, resonancia: {m.resonance:.2f}")
    
    print("\n📊 Estado del mercado LAT:")
    status = lat_market.get_market_status()
    for k, v in status.items():
        print(f"   {k}: {v}")
