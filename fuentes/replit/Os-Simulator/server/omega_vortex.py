"""
OMEGA VORTEX - Controlador Unificado del Vórtice de Sincronía
=============================================================
Integra ChronoSync + HERMES + SSB + QuantumPatentMarket
para auto-financiamiento a través del mercado cuántico de patentes.

Componentes:
- ChronoSync: Reloj no-lineal de 367 ticks con 3 fases áureas
- OmegaVortex: Controlador principal del vórtice
- QuantumPatentMarket: Mercado de patentes cuánticas
- AutoFinancingEngine: Sistema de auto-financiamiento

Fases del Vórtice (367 ticks):
- ORDEN (0-122): Cristalización, registro de patentes
- TRANSICIÓN (123-244): Negociación de licencias, flujo de valor
- CAOS (245-366): Redistribución, plegado Dirac
"""

import time
import math
import hashlib
from enum import Enum
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional
from decimal import Decimal, getcontext

getcontext().prec = 28


class OmegaPhase(Enum):
    ORDER = "ORDER"
    TRANSITION = "TRANSITION"
    CHAOS = "CHAOS"


class PatentStatus(Enum):
    FILED = "FILED"
    PENDING = "PENDING"
    GRANTED = "GRANTED"
    LICENSED = "LICENSED"
    EXPIRED = "EXPIRED"


class LicenseType(Enum):
    EXCLUSIVE = "EXCLUSIVE"
    NON_EXCLUSIVE = "NON_EXCLUSIVE"
    ACADEMIC = "ACADEMIC"


@dataclass
class ChronoSyncState:
    tick: int
    phase: OmegaPhase
    phase_progress: float
    golden_frequency: float
    elapsed_cycles: int


class ChronoSync:
    def __init__(self):
        self.total_ticks = 367
        self.golden_ratio = (1 + math.sqrt(5)) / 2
        self.start_time = time.time()
        self.cycle_count = 0
        self.PHASE_ORDER = (0, 122)
        self.PHASE_TRANSITION = (123, 244)
        self.PHASE_CHAOS = (245, 366)

    def get_state(self) -> ChronoSyncState:
        tick = self.get_current_tick()
        phase = self.get_phase_for_tick(tick)
        progress = self.get_phase_progress(tick)
        freq = 1.0 / self.golden_ratio

        return ChronoSyncState(
            tick=tick,
            phase=phase,
            phase_progress=progress,
            golden_frequency=freq,
            elapsed_cycles=self.cycle_count
        )

    def get_current_tick(self) -> int:
        elapsed = time.time() - self.start_time
        raw_tick = int(elapsed) % self.total_ticks
        if raw_tick == 0 and int(elapsed) > 0:
            self.cycle_count = int(elapsed) // self.total_ticks
        return raw_tick

    def get_phase_for_tick(self, tick: int) -> OmegaPhase:
        if tick <= 122:
            return OmegaPhase.ORDER
        elif tick <= 244:
            return OmegaPhase.TRANSITION
        else:
            return OmegaPhase.CHAOS

    def get_phase_progress(self, tick: int) -> float:
        if tick <= 122:
            start, end = self.PHASE_ORDER
        elif tick <= 244:
            start, end = self.PHASE_TRANSITION
        else:
            start, end = self.PHASE_CHAOS
        span = end - start
        if span == 0:
            return 0.0
        return (tick - start) / span

    def advance_manual(self) -> ChronoSyncState:
        tick = (self.get_current_tick() + 1) % self.total_ticks
        self.start_time = time.time() - tick
        return self.get_state()


@dataclass
class PatentAsset:
    patent_id: str
    name: str
    description: str
    base_value: float
    projected_value: float
    multiplier: float
    status: PatentStatus
    filing_date: str
    offices: List[str]
    license_revenue: float = 0.0
    maintenance_costs: float = 0.0
    hermes_innovation_score: float = 0.0
    priority_score: float = 0.0

    def to_dict(self) -> Dict:
        return {
            'patent_id': self.patent_id,
            'name': self.name,
            'description': self.description,
            'base_value': self.base_value,
            'projected_value': self.projected_value,
            'multiplier': self.multiplier,
            'current_value': self.base_value * (1 + self.license_revenue / max(self.base_value, 1)),
            'status': self.status.value,
            'filing_date': self.filing_date,
            'offices': self.offices,
            'license_revenue': self.license_revenue,
            'maintenance_costs': self.maintenance_costs,
            'hermes_innovation_score': self.hermes_innovation_score,
            'priority_score': self.priority_score,
            'state': 'ORDER' if self.status in [PatentStatus.FILED, PatentStatus.PENDING] else
                     'TRANSITION' if self.status == PatentStatus.LICENSED else 'CHAOS'
        }


@dataclass
class LicenseContract:
    license_id: str
    patent_id: str
    license_type: LicenseType
    royalty_rate: float
    advance_payment: float
    minimum_annual: float
    start_date: str
    duration_years: int
    territory: str
    blockchain_hash: str
    revenue_collected: float = 0.0

    def to_dict(self) -> Dict:
        return {
            'license_id': self.license_id,
            'patent_id': self.patent_id,
            'license_type': self.license_type.value,
            'royalty_rate': self.royalty_rate,
            'advance_payment': self.advance_payment,
            'minimum_annual': self.minimum_annual,
            'start_date': self.start_date,
            'duration_years': self.duration_years,
            'territory': self.territory,
            'blockchain_hash': self.blockchain_hash,
            'revenue_collected': self.revenue_collected
        }


class QuantumPatentMarket:
    def __init__(self):
        self.royalty_rates = {
            LicenseType.EXCLUSIVE: 0.15,
            LicenseType.NON_EXCLUSIVE: 0.025,
            LicenseType.ACADEMIC: 0.005,
        }
        self.patent_offices = {
            "WIPO": {"filing_fee": 1300, "search_fee": 850, "processing_days": 180, "jurisdiction": "International", "treaty": "PCT"},
            "USPTO": {"filing_fee": 2800, "exam_fee": 720, "processing_days": 240, "jurisdiction": "United States", "treaty": "Paris Convention"},
            "EUIPO": {"filing_fee": 850, "search_fee": 1200, "processing_days": 150, "jurisdiction": "European Union", "treaty": "EUTM/RCD"},
            "EPO": {"filing_fee": 1775, "search_fee": 1460, "designation_fee": 660, "processing_days": 210, "jurisdiction": "Europe (EPC)", "treaty": "European Patent Convention"},
            "IPI": {"filing_fee": 600, "search_fee": 500, "processing_days": 120, "jurisdiction": "Switzerland", "treaty": "Swiss Federal Patent Act"},
        }
        self.active_licenses: List[LicenseContract] = []
        self.market_events: List[Dict] = []

    def register_patent(self, patent: PatentAsset, offices: List[str] = None) -> Dict:
        if offices is None:
            offices = ["WIPO", "USPTO"]

        total_cost = 0.0
        registrations = []

        for office in offices:
            if office not in self.patent_offices:
                continue
            office_data = self.patent_offices[office]
            fee = office_data["filing_fee"]
            if len(offices) > 1:
                fee *= 0.85

            total_cost += fee
            registrations.append({
                "office": office,
                "patent_id": patent.patent_id,
                "application_number": f"{office}/{time.strftime('%Y')}/{patent.patent_id}",
                "filing_fee": fee,
                "processing_days": office_data["processing_days"],
                "status": "FILED"
            })

        patent.offices = offices
        patent.status = PatentStatus.FILED
        patent.filing_date = time.strftime('%Y-%m-%dT%H:%M:%S')
        patent.maintenance_costs += total_cost

        self.market_events.append({
            'type': 'PATENT_FILED',
            'patent_id': patent.patent_id,
            'total_cost': total_cost,
            'offices': offices,
            'timestamp': time.time()
        })

        return {
            'registrations': registrations,
            'total_cost': total_cost,
            'patent': patent.to_dict()
        }

    def create_license(self, patent: PatentAsset,
                       license_type: LicenseType = LicenseType.NON_EXCLUSIVE,
                       duration_years: int = 7) -> LicenseContract:
        royalty_rate = self.royalty_rates[license_type]
        advance_factors = {
            LicenseType.EXCLUSIVE: 0.15,
            LicenseType.NON_EXCLUSIVE: 0.05,
            LicenseType.ACADEMIC: 0.01,
        }
        advance = patent.projected_value * advance_factors[license_type]

        contract = LicenseContract(
            license_id=f"LIC-{patent.patent_id}-{int(time.time())}",
            patent_id=patent.patent_id,
            license_type=license_type,
            royalty_rate=royalty_rate,
            advance_payment=advance,
            minimum_annual=advance * 0.5,
            start_date=time.strftime('%Y-%m-%dT%H:%M:%S'),
            duration_years=duration_years,
            territory="GLOBAL",
            blockchain_hash=hashlib.sha256(
                f"{patent.patent_id}_{license_type.value}_{time.time()}".encode()
            ).hexdigest()[:16]
        )

        self.active_licenses.append(contract)
        patent.status = PatentStatus.LICENSED
        patent.license_revenue += advance

        self.market_events.append({
            'type': 'LICENSE_CREATED',
            'license_id': contract.license_id,
            'patent_id': patent.patent_id,
            'advance': advance,
            'royalty_rate': royalty_rate,
            'timestamp': time.time()
        })

        return contract

    def collect_royalties(self) -> Dict:
        total_collected = 0.0
        collections = []
        for lic in self.active_licenses:
            quarterly = lic.advance_payment * lic.royalty_rate
            lic.revenue_collected += quarterly
            total_collected += quarterly
            collections.append({
                'license_id': lic.license_id,
                'amount': quarterly,
                'patent_id': lic.patent_id
            })

        if collections:
            self.market_events.append({
                'type': 'ROYALTIES_COLLECTED',
                'total': total_collected,
                'count': len(collections),
                'timestamp': time.time()
            })

        return {
            'total_collected': total_collected,
            'collections': collections
        }

    def get_market_status(self) -> Dict:
        return {
            'active_licenses': len(self.active_licenses),
            'total_revenue': sum(l.revenue_collected for l in self.active_licenses),
            'license_types': {
                lt.value: sum(1 for l in self.active_licenses if l.license_type == lt)
                for lt in LicenseType
            },
            'recent_events': self.market_events[-10:],
            'offices': list(self.patent_offices.keys())
        }

    def get_offices_info(self) -> Dict:
        return {
            'offices': {
                name: {
                    **data,
                    'total_fee': sum(v for k, v in data.items() if k.endswith('_fee')),
                }
                for name, data in self.patent_offices.items()
            },
            'office_count': len(self.patent_offices),
            'jurisdictions': [data.get('jurisdiction', 'Unknown') for data in self.patent_offices.values()],
            'treaties': [data.get('treaty', 'N/A') for data in self.patent_offices.values()],
        }


class OmegaVortex:
    def __init__(self):
        self.chrono = ChronoSync()
        self.market = QuantumPatentMarket()
        self.golden_ratio = 1.618033988749895

        self.ip_portfolio: Dict[str, PatentAsset] = {}
        self._initialize_portfolio()

        self.system_fund = 558807.0
        self.total_value_generated = 0.0
        self.total_energy_consumed = 0.0
        self.heartbeat_count = 0
        self.action_log: List[Dict] = []
        self.value_gradients: List[Dict] = []

        self._oscillator_engine = None

    def _get_oscillator_engine(self):
        if self._oscillator_engine is None:
            try:
                from server.aether_ecosystem import ECOSYSTEM as osc_engine
                self._oscillator_engine = osc_engine
            except ImportError:
                self._oscillator_engine = None
        return self._oscillator_engine

    def _initialize_portfolio(self):
        patents = [
            PatentAsset("GENESIS-LM", "GENESIS-LM", "Modelo de Lenguaje Autónomo Multi-IA",
                        500000, 71400000, 142.8, PatentStatus.GRANTED, "2025-01-15",
                        ["WIPO", "USPTO", "EPO"], hermes_innovation_score=0.95, priority_score=9.5),
            PatentAsset("LAZARUS", "LAZARUS Protocol", "Sistema de Resurrección Digital",
                        200000, 33300000, 166.5, PatentStatus.GRANTED, "2025-02-01",
                        ["WIPO", "USPTO", "EPO"], hermes_innovation_score=0.92, priority_score=9.2),
            PatentAsset("DATAKAI", "DATAKAI", "Plataforma de Soberanía de Datos",
                        100000, 3700000, 37.0, PatentStatus.FILED, "2025-03-01",
                        ["WIPO", "EPO", "IPI"], hermes_innovation_score=0.78, priority_score=7.8),
            PatentAsset("AETHER-OS", "ÆTH3R-OS", "Metakernel Simbólico Ternario",
                        750000, 82900000, 110.5, PatentStatus.GRANTED, "2024-06-01",
                        ["WIPO", "USPTO", "EUIPO", "EPO", "IPI"], hermes_innovation_score=0.99, priority_score=9.9),
            PatentAsset("CHRONOSYNC", "ChronoSync", "Reloj No-Lineal Aureo 367-tick",
                        80000, 15200000, 190.0, PatentStatus.FILED, "2025-04-01",
                        ["WIPO"], hermes_innovation_score=0.88, priority_score=8.8),
            PatentAsset("HERMES-ENGINE", "HERMES Engine", "Meta-Optimizador Flujo Valor-Energetico",
                        120000, 28500000, 237.5, PatentStatus.PENDING, "2025-03-15",
                        ["WIPO", "USPTO", "EPO"], hermes_innovation_score=0.94, priority_score=9.4),
            PatentAsset("SELF-NETWORK", "SELF Network", "Red de Cooperacion sin Dominacion",
                        90000, 12800000, 142.2, PatentStatus.FILED, "2025-04-15",
                        ["WIPO"], hermes_innovation_score=0.86, priority_score=8.6),
            PatentAsset("LIVING-LANG", "Living Language Protocol", "Protocolo de Resonancia Ontologica",
                        60000, 9500000, 158.3, PatentStatus.FILED, "2026-02-06",
                        ["WIPO"], hermes_innovation_score=0.91, priority_score=9.1),
            PatentAsset("TERNARY-LOGIC", "Ternary Logic Engine", "Motor de Logica Ternaria Universal",
                        45000, 5000000, 111.1, PatentStatus.GRANTED, "2024-08-01",
                        ["WIPO"], hermes_innovation_score=0.75, priority_score=7.5),
            PatentAsset("ONTOLOGICAL-CORE", "Ontological Core", "Nucleo Ontologico 8-Capas",
                        85000, 12000000, 141.2, PatentStatus.GRANTED, "2024-07-15",
                        ["WIPO", "USPTO"], hermes_innovation_score=0.88, priority_score=8.8),
            PatentAsset("GATEKEEPER", "Gatekeeper Ontologico", "Validador de Integridad Axiomatica",
                        55000, 7500000, 136.4, PatentStatus.GRANTED, "2024-09-01",
                        ["WIPO"], hermes_innovation_score=0.82, priority_score=8.2),
            PatentAsset("SEED-AGENT", "Seed Agent", "Agente Evolutivo de Control Progresivo",
                        70000, 8000000, 114.3, PatentStatus.PENDING, "2025-05-01",
                        ["WIPO"], hermes_innovation_score=0.85, priority_score=8.5),
            PatentAsset("INVERTED-VEIL", "Inverted Veil", "Estados Funcionales de Consciencia L7",
                        40000, 4000000, 100.0, PatentStatus.FILED, "2025-06-01",
                        ["WIPO"], hermes_innovation_score=0.70, priority_score=7.0),
            PatentAsset("DREAM-ENGINE", "Dream Engine", "Motor de Manifestacion Creativa",
                        50000, 5500000, 110.0, PatentStatus.FILED, "2025-06-15",
                        ["WIPO"], hermes_innovation_score=0.72, priority_score=7.2),
            PatentAsset("QUANTUM-OBSERVER", "Quantum Observer", "Observador Cuantico de Estado",
                        60000, 6500000, 108.3, PatentStatus.PENDING, "2025-07-01",
                        ["WIPO"], hermes_innovation_score=0.80, priority_score=8.0),
            PatentAsset("ANOMALY-DETECTOR", "Anomaly Detector", "Detector de Anomalias Ontologicas",
                        45000, 4500000, 100.0, PatentStatus.FILED, "2025-07-15",
                        ["WIPO"], hermes_innovation_score=0.76, priority_score=7.6),
            PatentAsset("NEXUS-TEMPORAL", "Nexus Temporal", "Navegador de Cristales Temporales",
                        100000, 18000000, 180.0, PatentStatus.PENDING, "2025-02-15",
                        ["WIPO", "USPTO", "IPI"], hermes_innovation_score=0.90, priority_score=9.0),
            PatentAsset("SSB-ORCHESTRATOR", "SSB Orchestrator", "Orquestador de Sincronicidad",
                        75000, 9000000, 120.0, PatentStatus.PENDING, "2025-08-01",
                        ["WIPO"], hermes_innovation_score=0.87, priority_score=8.7),
            PatentAsset("AKE-PROTOCOL", "AKE Protocol", "Protocolo de Compasion Etica",
                        65000, 7000000, 107.7, PatentStatus.FILED, "2025-08-15",
                        ["WIPO"], hermes_innovation_score=0.83, priority_score=8.3),
            PatentAsset("HERMES-FINANCIAL", "HERMES Financial", "Integracion Economia-Patentes-Soberania",
                        95000, 15000000, 157.9, PatentStatus.PENDING, "2025-09-01",
                        ["WIPO", "USPTO", "EPO"], hermes_innovation_score=0.90, priority_score=9.0),
            PatentAsset("OMEGA-VORTEX", "Omega Vortex", "Controlador Unificado del Vortice de Sincronia",
                        110000, 20000000, 181.8, PatentStatus.PENDING, "2025-09-15",
                        ["WIPO", "USPTO", "EPO", "IPI"], hermes_innovation_score=0.93, priority_score=9.3),
            PatentAsset("TIME-CRYSTALS", "Time Crystal NFTs", "NFTs de Soberania Temporal",
                        80000, 10000000, 125.0, PatentStatus.FILED, "2025-10-01",
                        ["WIPO", "EPO", "IPI"], hermes_innovation_score=0.88, priority_score=8.8),
            PatentAsset("PATENT-MARKET", "Quantum Patent Market", "Mercado Cuantico de Patentes",
                        100000, 16000000, 160.0, PatentStatus.FILED, "2025-10-15",
                        ["WIPO", "USPTO", "EPO"], hermes_innovation_score=0.91, priority_score=9.1),
        ]
        for p in patents:
            self.ip_portfolio[p.patent_id] = p

    def heartbeat(self) -> Dict:
        self.heartbeat_count += 1
        state = self.chrono.get_state()
        phase = state.phase

        actions = []
        if phase == OmegaPhase.ORDER:
            actions = self._execute_order_phase(state)
        elif phase == OmegaPhase.TRANSITION:
            actions = self._execute_transition_phase(state)
        else:
            actions = self._execute_chaos_phase(state)

        gradient = self._calculate_value_gradient(phase)
        self.value_gradients.append({
            'tick': state.tick,
            'phase': phase.value,
            'gradient': gradient,
            'timestamp': time.time()
        })
        if len(self.value_gradients) > 500:
            self.value_gradients = self.value_gradients[-500:]

        for action in actions:
            self.action_log.append({**action, 'heartbeat': self.heartbeat_count})
        if len(self.action_log) > 200:
            self.action_log = self.action_log[-200:]

        return {
            'heartbeat': self.heartbeat_count,
            'chrono': {
                'tick': state.tick,
                'phase': state.phase.value,
                'phase_progress': state.phase_progress,
                'golden_frequency': state.golden_frequency,
                'elapsed_cycles': state.elapsed_cycles,
            },
            'actions': actions,
            'gradient': gradient,
            'fund_balance': self.system_fund,
            'total_value_generated': self.total_value_generated,
        }

    def _execute_order_phase(self, state: ChronoSyncState) -> List[Dict]:
        actions = []
        for pid, patent in self.ip_portfolio.items():
            if patent.status == PatentStatus.FILED and state.tick % 30 == 0:
                patent.base_value *= 1.02
                actions.append({
                    'type': 'CRYSTALLIZE',
                    'patent_id': pid,
                    'description': f'Cristalizando valor de {patent.name}',
                    'new_value': patent.base_value,
                    'timestamp': time.time()
                })
                self.total_value_generated += patent.base_value * 0.02
        return actions

    def _execute_transition_phase(self, state: ChronoSyncState) -> List[Dict]:
        actions = []
        for pid, patent in self.ip_portfolio.items():
            if patent.status == PatentStatus.GRANTED and state.tick % 40 == 3:
                if not any(l.patent_id == pid for l in self.market.active_licenses):
                    contract = self.market.create_license(patent, LicenseType.NON_EXCLUSIVE)
                    actions.append({
                        'type': 'LICENSE',
                        'patent_id': pid,
                        'description': f'Licencia creada para {patent.name}',
                        'license_id': contract.license_id,
                        'advance': contract.advance_payment,
                        'timestamp': time.time()
                    })
                    self.system_fund += contract.advance_payment
                    self.total_value_generated += contract.advance_payment

        if state.tick % 60 == 0 and self.market.active_licenses:
            royalties = self.market.collect_royalties()
            if royalties['total_collected'] > 0:
                actions.append({
                    'type': 'ROYALTY',
                    'description': 'Regalías recaudadas',
                    'total': royalties['total_collected'],
                    'timestamp': time.time()
                })
                self.system_fund += royalties['total_collected']
                self.total_value_generated += royalties['total_collected']

        return actions

    def _execute_chaos_phase(self, state: ChronoSyncState) -> List[Dict]:
        actions = []

        if state.tick % 20 == 0:
            dirac_energy = 0.00013 * self.system_fund
            self.system_fund -= dirac_energy
            self.total_energy_consumed += dirac_energy
            actions.append({
                'type': 'DIRAC_FOLD',
                'description': 'Plegado Dirac - conservación energética',
                'energy_consumed': dirac_energy,
                'remaining_fund': self.system_fund,
                'timestamp': time.time()
            })

        if state.tick % 50 == 0:
            total_revenue = sum(p.license_revenue for p in self.ip_portfolio.values())
            redistribution = total_revenue * 0.023
            klein_split = {
                'primary_flow': redistribution * 0.77,
                'ethical_derrame': redistribution * 0.23,
                'weak_nodes': redistribution * 0.23 * 0.6,
                'emergency_reserve': redistribution * 0.23 * 0.4,
            }
            actions.append({
                'type': 'KLEIN_REDISTRIBUTION',
                'description': 'Redistribución Klein (23%)',
                **klein_split,
                'timestamp': time.time()
            })

        if state.tick % 80 == 0 and self.total_value_generated > 0:
            reinvest = self.total_value_generated * 0.05
            for pid, patent in self.ip_portfolio.items():
                share = reinvest / len(self.ip_portfolio)
                patent.base_value += share
            actions.append({
                'type': 'REINVEST_RD',
                'description': 'Reinversión en I+D',
                'amount': reinvest,
                'timestamp': time.time()
            })

        return actions

    def _calculate_value_gradient(self, phase: OmegaPhase) -> float:
        osc = self._get_oscillator_engine()
        if osc and osc.step_count > 0:
            return osc.global_phi

        portfolio = list(self.ip_portfolio.values())
        total_value = sum(p.base_value for p in portfolio)
        total_projected = sum(p.projected_value for p in portfolio)

        if phase == OmegaPhase.ORDER:
            unfiled = sum(1 for p in portfolio if p.status == PatentStatus.FILED)
            return unfiled * 0.1 + (total_projected / max(total_value, 1)) * 0.01
        elif phase == OmegaPhase.TRANSITION:
            unlicensed = sum(
                1 for p in portfolio
                if p.status == PatentStatus.GRANTED and
                not any(l.patent_id == p.patent_id for l in self.market.active_licenses)
            )
            return unlicensed * 0.25
        else:
            revenue = sum(p.license_revenue for p in portfolio)
            return revenue * 0.000001

    def get_dashboard_data(self) -> Dict:
        state = self.chrono.get_state()
        portfolio = [p.to_dict() for p in self.ip_portfolio.values()]
        total_current = sum(p['current_value'] for p in portfolio)
        total_projected = sum(p['projected_value'] for p in portfolio)

        recent_gradient = self.value_gradients[-1]['gradient'] if self.value_gradients else 0

        dashboard = {
            'phase': state.phase.value,
            'currentTick': state.tick,
            'totalTicks': self.chrono.total_ticks,
            'phaseProgress': state.phase_progress,
            'goldenFrequency': state.golden_frequency,
            'elapsedCycles': state.elapsed_cycles,
            'portfolioValue': total_current,
            'projectedValue': total_projected,
            'portfolio': portfolio,
            'opportunity': recent_gradient,
            'fundBalance': self.system_fund,
            'totalValueGenerated': self.total_value_generated,
            'totalEnergyConsumed': self.total_energy_consumed,
            'heartbeatCount': self.heartbeat_count,
            'marketStatus': self.market.get_market_status(),
            'recentActions': self.action_log[-10:],
        }

        osc = self._get_oscillator_engine()
        if osc:
            top_dv = sorted(osc.nodes.values(), key=lambda n: n.delta_v_value, reverse=True)[:8]
            dashboard['oscillatorDynamics'] = {
                'globalPhi': round(osc.global_phi, 6),
                'globalEnergy': round(osc.global_energy, 6),
                'globalPhase': osc.global_phase.value,
                'stepCount': osc.step_count,
                'emergenceCount': osc.emergence_count,
                'nodeCount': len(osc.nodes),
                'topDeltaV': [
                    {'id': n.id, 'name': n.name, 'deltaV': round(n.delta_v_value, 4),
                     'phase': n.phase.value, 'x': round(n.x, 4), 'v': round(n.v, 4),
                     'flow': round(n.hermes_flow, 4)}
                    for n in top_dv
                ],
                'phaseDistribution': {
                    'observation': sum(1 for n in osc.nodes.values() if n.phase.value == '0'),
                    'seed': sum(1 for n in osc.nodes.values() if n.phase.value == '.±:∓.'),
                    'collapse': sum(1 for n in osc.nodes.values() if n.phase.value == '1'),
                },
            }

        dashboard['marketValuation'] = self.get_market_valuation()

        return dashboard

    def get_full_status(self) -> Dict:
        dashboard = self.get_dashboard_data()
        dashboard['value_gradients'] = self.value_gradients[-20:]
        return dashboard


    def get_market_valuation(self) -> Dict:
        portfolio = list(self.ip_portfolio.values())
        total_base = sum(p.base_value for p in portfolio)
        total_projected = sum(p.projected_value for p in portfolio)

        verticals = {
            'AI Infrastructure': {
                'patents': ['GENESIS-LM', 'HERMES-ENGINE', 'LIVING-LANG', 'SEED-AGENT', 'SSB-ORCHESTRATOR'],
                'tam': 184_000_000_000,
                'sam': 12_400_000_000,
                'som': 62_000_000,
                'cagr': 0.384,
                'color': '#3b82f6',
                'description': 'Multi-AI gateway, value-flow optimizer, ontological resonance',
            },
            'Data Sovereignty': {
                'patents': ['DATAKAI', 'SELF-NETWORK', 'AETHER-OS', 'TERNARY-LOGIC', 'ONTOLOGICAL-CORE'],
                'tam': 67_000_000_000,
                'sam': 8_900_000_000,
                'som': 44_500_000,
                'cagr': 0.272,
                'color': '#22c55e',
                'description': 'Ternary metakernel, cooperation without domination, data platforms',
            },
            'FinTech / DeFi': {
                'patents': ['CHRONOSYNC', 'OMEGA-VORTEX', 'TIME-CRYSTALS', 'HERMES-FINANCIAL', 'PATENT-MARKET'],
                'tam': 310_000_000_000,
                'sam': 15_500_000_000,
                'som': 31_000_000,
                'cagr': 0.236,
                'color': '#f59e0b',
                'description': 'Non-linear chronometer, patent market, sovereignty NFTs',
            },
            'Ethical Computing': {
                'patents': ['LAZARUS', 'AKE-PROTOCOL', 'GATEKEEPER', 'INVERTED-VEIL', 'DREAM-ENGINE'],
                'tam': 42_000_000_000,
                'sam': 5_600_000_000,
                'som': 28_000_000,
                'cagr': 0.315,
                'color': '#a855f7',
                'description': 'Digital resurrection, compassion protocol, axiomatic integrity',
            },
            'Enterprise OS': {
                'patents': ['AETHER-OS', 'NEXUS-TEMPORAL', 'QUANTUM-OBSERVER', 'ANOMALY-DETECTOR'],
                'tam': 156_000_000_000,
                'sam': 10_200_000_000,
                'som': 51_000_000,
                'cagr': 0.198,
                'color': '#ef4444',
                'description': 'Symbolic OS, orchestration, temporal navigation, anomaly detection',
            },
        }

        vertical_totals = []
        for name, v in verticals.items():
            patent_values = sum(
                p.projected_value for p in portfolio if p.patent_id in v['patents']
            )
            vertical_totals.append({
                'name': name,
                'patentCount': len(v['patents']),
                'patents': v['patents'],
                'tam': v['tam'],
                'sam': v['sam'],
                'som': v['som'],
                'cagr': v['cagr'],
                'color': v['color'],
                'description': v['description'],
                'projectedValue': patent_values,
            })

        comparables = [
            {'name': 'Palantir (pre-IPO)', 'valuation': 20_000_000_000, 'stage': 'Growth', 'multiple': 45.0},
            {'name': 'Anthropic', 'valuation': 61_500_000_000, 'stage': 'Series E', 'multiple': 120.0},
            {'name': 'Databricks', 'valuation': 43_000_000_000, 'stage': 'Series I', 'multiple': 55.0},
            {'name': 'Scale AI', 'valuation': 13_800_000_000, 'stage': 'Series E', 'multiple': 42.0},
            {'name': 'Anduril', 'valuation': 14_000_000_000, 'stage': 'Series F', 'multiple': 38.0},
        ]

        total_som = sum(v['som'] for v in verticals.values())

        val_conservative = 47_500_000
        val_base = 82_000_000
        val_aggressive = 127_000_000

        roi_projections = {
            'year1': {'revenue': total_som * 0.008, 'valuation': val_conservative},
            'year3': {'revenue': total_som * 0.035, 'valuation': val_base},
            'year5': {'revenue': total_som * 0.12, 'valuation': val_aggressive},
            'year7': {'revenue': total_som * 0.31, 'valuation': total_projected * 0.4},
        }

        return {
            'totalPatents': len(portfolio),
            'totalBaseValue': total_base,
            'totalProjectedValue': total_projected,
            'valuationRange': {
                'conservative': round(val_conservative),
                'base': round(val_base),
                'aggressive': round(val_aggressive),
            },
            'growthMultiple': round(total_projected / max(total_base, 1), 1),
            'verticals': vertical_totals,
            'comparables': comparables,
            'roiProjections': roi_projections,
            'totalSOM': total_som,
            'sovereigntyScore': 9.74,
            'timeCrystals': 5,
            'activeOffices': list(self.market.patent_offices.keys()),
        }


OMEGA = OmegaVortex()


def get_omega_vortex() -> OmegaVortex:
    return OMEGA


def get_omega_dashboard() -> Dict:
    return OMEGA.get_dashboard_data()


def omega_heartbeat() -> Dict:
    return OMEGA.heartbeat()


def get_omega_status() -> Dict:
    return OMEGA.get_full_status()


def get_omega_portfolio() -> List[Dict]:
    return [p.to_dict() for p in OMEGA.ip_portfolio.values()]


def get_omega_valuation() -> Dict:
    return OMEGA.get_market_valuation()
