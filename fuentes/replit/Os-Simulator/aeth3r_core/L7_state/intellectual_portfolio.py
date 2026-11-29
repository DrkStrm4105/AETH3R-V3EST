"""
INTELLECTUAL PORTFOLIO v6.5 - Portfolio narrativo de IP (L7)
=============================================================
Portfolio in-memory de activos tecnológicos con valor actual y proyectado,
respaldo AIR, y licenciamiento simbólico. Sin persistencia DB.

NOTA HISTÓRICA (Sesión 2026-05-06, fase A1 — unificación):
Este módulo era `quantum_market.py` y exportaba una clase también llamada
`QuantumMarket`, colisionando por nombre con `aeth3r_core.L4_swarm.quantum_market`
(operacional, DB-backed, 22 patentables reales). Renombrado para hacer explícita
la divergencia ontológica: este L7 es portfolio narrativo (IDs `QM-XXX`,
aritmética Decimal, transacciones in-memory, AIR backing); aquel L4 es mercado
operacional con persistencia y contrato `PATENT_GRANTED ⟺ ≥1 GRANTED`.

El path viejo `aeth3r_core.L7_state.quantum_market` fue eliminado en fase C
(misma sesión). Test de regresión negativa en
`tests/test_intellectual_portfolio_api.py::LegacyShimRemovalTests` impide
reintroducción accidental.
"""

from decimal import Decimal, getcontext
from datetime import datetime
from typing import Dict, List, Any
from dataclasses import dataclass, field
from enum import Enum
import hashlib

getcontext().prec = 28

PHI = Decimal('1.618033988749895')


class AssetStatus(Enum):
    CONCEPT = "concept"
    DEVELOPMENT = "development"
    BETA = "beta"
    PRODUCTION = "production"
    LICENSED = "licensed"


class LicenseType(Enum):
    """Licencias simbólicas L7 (distintas de L4_swarm.quantum_market.LicenseType,
    que mezcla estados de patente con tipos de licencia operacional)."""
    NON_EXCLUSIVE = "non_exclusive"
    EXCLUSIVE = "exclusive"
    EVALUATION = "evaluation"
    OPEN_SOURCE = "open_source"


@dataclass
class IntellectualAsset:
    """Activo de propiedad intelectual narrativo del portfolio L7."""
    id: str
    name: str
    description: str
    category: str
    current_value: Decimal
    projected_value: Decimal
    development_pct: Decimal = Decimal('0')
    status: AssetStatus = AssetStatus.CONCEPT
    patents: List[str] = field(default_factory=list)
    licenses: List[Dict] = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    air_backing: Decimal = Decimal('0')

    def get_value_growth_rate(self) -> Decimal:
        if self.current_value > 0:
            return (self.projected_value / self.current_value) - 1
        return Decimal('0')

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'current_value': float(self.current_value),
            'projected_value': float(self.projected_value),
            'development_pct': float(self.development_pct),
            'status': self.status.value,
            'patents': self.patents,
            'licenses_count': len(self.licenses),
            'growth_rate': float(self.get_value_growth_rate()),
            'air_backing': float(self.air_backing)
        }


class IntellectualPortfolio:
    """Gestor del portfolio narrativo de IP L7 (in-memory, Decimal-based).

    NO confundir con `aeth3r_core.L4_swarm.quantum_market.QuantumMarket`,
    que es el mercado operacional con persistencia DB y 22 patentables reales.
    Esta clase modela 11 activos simbólicos (`QM-001..QM-011`) con backing AIR
    y crecimiento aureo (PHI)."""

    VERSION = "6.5.0"

    INITIAL_PORTFOLIO = [
        {
            'id': 'QM-001',
            'name': 'ÆTH3R Core Metakernel',
            'description': 'Sistema operativo simbólico ternario con 8 capas ontológicas',
            'category': 'Operating Systems',
            'current_value': Decimal('2500000'),
            'projected_value': Decimal('150000000'),
            'development_pct': Decimal('65'),
            'status': AssetStatus.BETA
        },
        {
            'id': 'QM-002',
            'name': 'GENESIS-LM Sovereign AI',
            'description': 'Modelo de lenguaje soberano con ética AKE integrada',
            'category': 'Artificial Intelligence',
            'current_value': Decimal('1800000'),
            'projected_value': Decimal('120000000'),
            'development_pct': Decimal('45'),
            'status': AssetStatus.DEVELOPMENT
        },
        {
            'id': 'QM-003',
            'name': 'DATAKAI Sovereignty Protocol',
            'description': 'Protocolo de soberanía de datos con generación de datos sintéticos',
            'category': 'Data Privacy',
            'current_value': Decimal('1200000'),
            'projected_value': Decimal('85000000'),
            'development_pct': Decimal('70'),
            'status': AssetStatus.BETA
        },
        {
            'id': 'QM-004',
            'name': 'Kr0noSync Time Crystal Engine',
            'description': 'Motor de cristal temporal con ciclos primos sagrados',
            'category': 'Temporal Computing',
            'current_value': Decimal('800000'),
            'projected_value': Decimal('50000000'),
            'development_pct': Decimal('55'),
            'status': AssetStatus.DEVELOPMENT
        },
        {
            'id': 'QM-005',
            'name': 'PhonemaEngine Sacred Mantras',
            'description': 'Motor de traducción matemática a fonemas con mantras sagrados',
            'category': 'Audio Processing',
            'current_value': Decimal('500000'),
            'projected_value': Decimal('35000000'),
            'development_pct': Decimal('80'),
            'status': AssetStatus.PRODUCTION
        },
        {
            'id': 'QM-006',
            'name': 'FractalWallet Multi-Currency',
            'description': 'Gestor de divisas fractales con flujo redistributivo Klein',
            'category': 'Financial Technology',
            'current_value': Decimal('950000'),
            'projected_value': Decimal('70000000'),
            'development_pct': Decimal('60'),
            'status': AssetStatus.BETA
        },
        {
            'id': 'QM-007',
            'name': 'Akashic Blockchain',
            'description': 'Cadena de bloques ética con registro de karma y consentimiento',
            'category': 'Blockchain',
            'current_value': Decimal('1100000'),
            'projected_value': Decimal('90000000'),
            'development_pct': Decimal('40'),
            'status': AssetStatus.DEVELOPMENT
        },
        {
            'id': 'QM-008',
            'name': 'SONOVOX Quantum Audio',
            'description': 'Sintetizador de audio cuántico con frecuencias Solfeggio',
            'category': 'Audio Technology',
            'current_value': Decimal('350000'),
            'projected_value': Decimal('25000000'),
            'development_pct': Decimal('75'),
            'status': AssetStatus.PRODUCTION
        },
        {
            'id': 'QM-009',
            'name': 'Oneirikos Dream Engine',
            'description': 'Motor de procesamiento onírico con incubación de creatividad',
            'category': 'Consciousness Tech',
            'current_value': Decimal('200000'),
            'projected_value': Decimal('40000000'),
            'development_pct': Decimal('25'),
            'status': AssetStatus.CONCEPT
        },
        {
            'id': 'QM-010',
            'name': 'Lazarus Quantum Resurrection',
            'description': 'Protocolo de resurrección cuántica para entidades digitales',
            'category': 'Digital Immortality',
            'current_value': Decimal('150000'),
            'projected_value': Decimal('35000000'),
            'development_pct': Decimal('15'),
            'status': AssetStatus.CONCEPT
        },
        {
            'id': 'QM-011',
            'name': 'HermesAgent Multidimensional',
            'description': 'Agente de arbitraje ontológico para trading de tiempo soberano',
            'category': 'Economic Agents',
            'current_value': Decimal('50062.50'),
            'projected_value': Decimal('8324866.01'),
            'development_pct': Decimal('35'),
            'status': AssetStatus.DEVELOPMENT
        }
    ]

    def __init__(self):
        self.assets: Dict[str, IntellectualAsset] = {}
        self.transactions: List[Dict] = []
        self.total_air_backing = Decimal('0')
        self.last_valuation = datetime.now()
        self._initialize_portfolio()

    def _initialize_portfolio(self):
        for asset_data in self.INITIAL_PORTFOLIO:
            asset = IntellectualAsset(
                id=asset_data['id'],
                name=asset_data['name'],
                description=asset_data['description'],
                category=asset_data['category'],
                current_value=asset_data['current_value'],
                projected_value=asset_data['projected_value'],
                development_pct=asset_data['development_pct'],
                status=asset_data['status']
            )
            self.assets[asset.id] = asset

    def get_total_value(self) -> Decimal:
        return sum(asset.current_value for asset in self.assets.values())

    def get_projected_value(self) -> Decimal:
        return sum(asset.projected_value for asset in self.assets.values())

    def get_average_development(self) -> Decimal:
        if not self.assets:
            return Decimal('0')
        return sum(asset.development_pct for asset in self.assets.values()) / len(self.assets)

    def develop_asset(self, asset_id: str, progress: Decimal,
                      air_generated: Decimal = Decimal('0')) -> Dict:
        if asset_id not in self.assets:
            return {'success': False, 'error': 'Asset not found'}

        asset = self.assets[asset_id]
        old_dev = asset.development_pct
        old_value = asset.current_value

        asset.development_pct = min(Decimal('100'), asset.development_pct + progress)

        growth_factor = Decimal('1') + (progress / Decimal('100')) * PHI
        asset.current_value = asset.current_value * growth_factor

        if air_generated > 0:
            asset.air_backing += air_generated
            self.total_air_backing += air_generated

        if asset.development_pct >= 25 and asset.status == AssetStatus.CONCEPT:
            asset.status = AssetStatus.DEVELOPMENT
        elif asset.development_pct >= 50 and asset.status == AssetStatus.DEVELOPMENT:
            asset.status = AssetStatus.BETA
        elif asset.development_pct >= 90 and asset.status == AssetStatus.BETA:
            asset.status = AssetStatus.PRODUCTION

        transaction = {
            'type': 'DEVELOPMENT',
            'asset_id': asset_id,
            'timestamp': datetime.now().isoformat(),
            'progress_added': float(progress),
            'old_development': float(old_dev),
            'new_development': float(asset.development_pct),
            'old_value': float(old_value),
            'new_value': float(asset.current_value),
            'air_generated': float(air_generated)
        }
        self.transactions.append(transaction)

        return {
            'success': True,
            'asset': asset.to_dict(),
            'transaction': transaction
        }

    def issue_license(self, asset_id: str, licensee: str,
                      license_type: LicenseType = LicenseType.NON_EXCLUSIVE,
                      royalty_rate: Decimal = Decimal('0.05')) -> Dict:
        if asset_id not in self.assets:
            return {'success': False, 'error': 'Asset not found'}

        asset = self.assets[asset_id]

        license_id = f"LIC-{hashlib.sha256(f'{asset_id}{licensee}{datetime.now()}'.encode()).hexdigest()[:8].upper()}"

        license_data = {
            'license_id': license_id,
            'licensee': licensee,
            'type': license_type.value,
            'royalty_rate': float(royalty_rate),
            'issued_at': datetime.now().isoformat(),
            'active': True
        }

        asset.licenses.append(license_data)

        if license_type == LicenseType.EXCLUSIVE:
            asset.status = AssetStatus.LICENSED

        return {
            'success': True,
            'license': license_data,
            'asset_id': asset_id
        }

    def get_portfolio_summary(self) -> Dict:
        total_current = self.get_total_value()
        total_projected = self.get_projected_value()

        by_category: Dict[str, Dict[str, Any]] = {}
        by_status: Dict[str, int] = {}

        for asset in self.assets.values():
            if asset.category not in by_category:
                by_category[asset.category] = {
                    'count': 0,
                    'current_value': Decimal('0'),
                    'projected_value': Decimal('0')
                }
            by_category[asset.category]['count'] += 1
            by_category[asset.category]['current_value'] += asset.current_value
            by_category[asset.category]['projected_value'] += asset.projected_value

            status_key = asset.status.value
            by_status[status_key] = by_status.get(status_key, 0) + 1

        return {
            'version': self.VERSION,
            'total_assets': len(self.assets),
            'total_current_value_usd': float(total_current),
            'total_projected_value_usd': float(total_projected),
            'growth_potential': float((total_projected / total_current - 1) * 100) if total_current > 0 else 0,
            'average_development': float(self.get_average_development()),
            'total_air_backing': float(self.total_air_backing),
            'by_category': {k: {
                'count': v['count'],
                'current_value': float(v['current_value']),
                'projected_value': float(v['projected_value'])
            } for k, v in by_category.items()},
            'by_status': by_status,
            'last_valuation': self.last_valuation.isoformat(),
            'recent_transactions': self.transactions[-10:]
        }

    def get_all_assets(self) -> List[Dict]:
        return [asset.to_dict() for asset in self.assets.values()]

    def calculate_air_backing_rate(self, air_in_circulation: Decimal) -> Decimal:
        """AIR = (valor portfolio actual) / (AIR en circulación)."""
        total_value = self.get_total_value()
        if air_in_circulation > 0:
            return total_value / air_in_circulation
        return Decimal('9.60')


_portfolio_instance = None


def get_intellectual_portfolio() -> IntellectualPortfolio:
    """Singleton del portfolio narrativo L7."""
    global _portfolio_instance
    if _portfolio_instance is None:
        _portfolio_instance = IntellectualPortfolio()
    return _portfolio_instance
