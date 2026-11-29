"""
L4 SWARM - Enjambre Génesis y Economía Fractal
===============================================
Módulos de autopoiesis, economía y sistemas emergentes.
"""

from .swarm_genesis import SwarmGenesis
from .fractal_economy import (
    FractalFinancialSystem,
    FractalEngine,
    Account,
    Transaction,
    SentientNFT,
    MAX_AIR_SUPPLY
)
from .regional_markets import (
    RegionalMarket,
    GlobalMarketSystem,
    ResourceType
)
from .lastday_system import LastDaySystem
from .geopolitical_alliances import (
    GeopoliticalAlliances,
    AllianceType
)
from .mission_system import (
    MissionSystem,
    MissionType,
    Difficulty
)

__all__ = [
    'SwarmGenesis',
    'FractalFinancialSystem',
    'FractalEngine',
    'Account',
    'Transaction',
    'SentientNFT',
    'MAX_AIR_SUPPLY',
    'RegionalMarket',
    'GlobalMarketSystem',
    'ResourceType',
    'LastDaySystem',
    'GeopoliticalAlliances',
    'AllianceType',
    'MissionSystem',
    'MissionType',
    'Difficulty'
]
