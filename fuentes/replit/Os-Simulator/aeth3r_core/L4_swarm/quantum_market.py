"""
QUANTUM MARKET v6.5
===================
Sistema de Propiedad Intelectual y Trading Tecnológico

Cada tecnología de ÆTH3R-OS es un activo patentable:
- INTERNAL: Acceso 100% gratuito para usuarios del software
- EXTERNAL: Licencia comercial/patente para terceros

Integración con oficinas de patentes y divisas:
- CHF: Franco Suizo / Oficina Suiza de Patentes (IPI)
- USPTO: United States Patent Office
- EPO: European Patent Office
- WIPO: World Intellectual Property Organization

El sistema permite:
- Vender tecnología manteniendo derechos (licencia no exclusiva)
- Intercambiar tecnología por tecnología
- Rastrear uso y generar royalties automáticos
"""

import hashlib
import time
from decimal import Decimal
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum

PHI = Decimal('1.618033988749895')


class LicenseType(Enum):
    INTERNAL = "INTERNAL"
    EXTERNAL_NONEXCLUSIVE = "EXTERNAL_NONEXCLUSIVE"
    EXTERNAL_EXCLUSIVE = "EXTERNAL_EXCLUSIVE"
    PATENT_PENDING = "PATENT_PENDING"
    PATENT_GRANTED = "PATENT_GRANTED"


class PatentOffice(Enum):
    IPI_SWISS = "IPI"
    USPTO = "USPTO"
    EPO = "EPO"
    WIPO = "WIPO"
    OEPM_SPAIN = "OEPM"
    JPO_JAPAN = "JPO"
    CNIPA_CHINA = "CNIPA"


@dataclass
class PatentableAsset:
    """Activo tecnológico patentable"""
    id: str
    name: str
    version: str
    category: str
    description: str
    intrinsic_value_usd: Decimal
    complexity_index: Decimal
    utility_score: Decimal
    creation_date: float
    development_stage: Decimal = Decimal('0.6')
    future_description: str = ""
    market_potential_multiplier: Decimal = Decimal('5')
    patent_status: LicenseType = LicenseType.INTERNAL
    registered_offices: List[str] = field(default_factory=list)
    hash_signature: str = ""
    royalty_rate: Decimal = Decimal('0.05')
    total_licenses_sold: int = 0
    total_royalties_earned: Decimal = Decimal('0')

    def __post_init__(self):
        if not self.hash_signature:
            self.hash_signature = self._generate_signature()

    def _generate_signature(self) -> str:
        data = f"{self.id}:{self.name}:{self.version}:{self.creation_date}"
        return hashlib.sha256(data.encode()).hexdigest()

    def calculate_market_value(self) -> Decimal:
        base = self.intrinsic_value_usd
        complexity_mult = Decimal('1') + (self.complexity_index /
                                          Decimal('10'))
        utility_mult = Decimal('1') + (self.utility_score / Decimal('10'))
        license_mult = Decimal(
            '1.5'
        ) if self.patent_status == LicenseType.PATENT_GRANTED else Decimal('1')
        return base * complexity_mult * utility_mult * license_mult

    def calculate_projected_value(self) -> Decimal:
        """Valor proyectado cuando la tecnología esté 100% desarrollada"""
        current = self.calculate_market_value()
        completion_factor = Decimal('1') / self.development_stage
        return current * completion_factor * self.market_potential_multiplier


class QuantumMarket:
    """
    Mercado Cuántico de Propiedad Intelectual
    
    Modelo de negocio:
    - Usuarios internos: Acceso 100% gratuito a toda la tecnología
    - Externos: Pueden comprar licencias o intercambiar tecnología
    - Patentes: Protegen derechos mientras permiten comercialización
    """

    def __init__(self):
        import threading
        self.creation_time = time.time()
        self.assets: Dict[str, PatentableAsset] = {}
        self.transactions: List[Dict] = []
        self.external_licenses: List[Dict] = []
        self.technology_exchanges: List[Dict] = []
        self.patent_registrations: List[Dict] = []
        self._lock = threading.RLock()
        self._persistence_enabled: bool = False
        self._qmp = None

        self.patent_office_rates = {
            'IPI': {
                'currency': 'CHF',
                'base_fee': Decimal('200'),
                'annual_fee': Decimal('100')
            },
            'USPTO': {
                'currency': 'USD',
                'base_fee': Decimal('1600'),
                'annual_fee': Decimal('400')
            },
            'EPO': {
                'currency': 'EUR',
                'base_fee': Decimal('3500'),
                'annual_fee': Decimal('500')
            },
            'WIPO': {
                'currency': 'CHF',
                'base_fee': Decimal('1500'),
                'annual_fee': Decimal('200')
            },
            'OEPM': {
                'currency': 'EUR',
                'base_fee': Decimal('400'),
                'annual_fee': Decimal('100')
            },
            'JPO': {
                'currency': 'JPY',
                'base_fee': Decimal('150000'),
                'annual_fee': Decimal('30000')
            },
            'CNIPA': {
                'currency': 'CNY',
                'base_fee': Decimal('3000'),
                'annual_fee': Decimal('600')
            },
        }

        self._initialize_aether_assets()

    def _initialize_aether_assets(self):
        """Catalogar todas las tecnologías de ÆTH3R-OS"""

        assets_data = [
            {
                'id': 'ONTO_MODEL_8L',
                'name': 'Ontological Model 8-Layer',
                'version': '6.5',
                'category': 'CORE_ARCHITECTURE',
                'description':
                'Modelo ontológico de 8 capas (L0-L7) con Inverted Veil',
                'future_description':
                'Framework completo de capas ontológicas para IA consciente, integrado con redes neuronales cuánticas y protocolos de consciencia distribuida',
                'intrinsic_value_usd': Decimal('50000'),
                'complexity_index': Decimal('9.5'),
                'utility_score': Decimal('10'),
                'development_stage': Decimal('0.7'),
                'market_potential_multiplier': Decimal('8'),
            },
            {
                'id': 'AKE_PROTOCOL',
                'name': 'AKE Protocol (Ethical Tribunal)',
                'version': '6.5',
                'category': 'ETHICS_ENGINE',
                'description':
                'Protocolo ético: Autophagy, Ethical Cannibalism, Euthanasia con Compasión Termodinámica',
                'future_description':
                'Sistema de ética computacional certificable para IA autónoma, validado por organismos internacionales, requerido por regulaciones EU AI Act',
                'intrinsic_value_usd': Decimal('75000'),
                'complexity_index': Decimal('9'),
                'utility_score': Decimal('8.5'),
                'development_stage': Decimal('0.6'),
                'market_potential_multiplier': Decimal('12'),
            },
            {
                'id': 'CLAVESKL4',
                'name': 'ClavEskl4 Irrational Base Morphing',
                'version': '6.5',
                'category': 'MATH_ENGINE',
                'description':
                'Sistema de morphing con constantes irracionales (√2, φ, e, π, τ)',
                'future_description':
                'Motor criptográfico post-cuántico basado en constantes irracionales, resistente a computación cuántica, certificado NIST',
                'intrinsic_value_usd': Decimal('35000'),
                'complexity_index': Decimal('8.5'),
                'utility_score': Decimal('7'),
                'development_stage': Decimal('0.5'),
                'market_potential_multiplier': Decimal('15'),
            },
            {
                'id': 'PHONEMA_ENGINE',
                'name': 'PhonemaEngine (Vibration-to-Cipher)',
                'version': '6.3',
                'category': 'AUDIO_LINGUISTICS',
                'description':
                'Motor de traducción matemática a fonémica, mantras sagrados',
                'future_description':
                'Sistema de comunicación cuántica mediante vibraciones, imperceptible a interceptación, usado en telecomunicaciones seguras gubernamentales',
                'intrinsic_value_usd': Decimal('45000'),
                'complexity_index': Decimal('8'),
                'utility_score': Decimal('8'),
                'development_stage': Decimal('0.55'),
                'market_potential_multiplier': Decimal('10'),
            },
            {
                'id': 'SONOVOX',
                'name': 'SONOVOX (State-to-Vibration)',
                'version': '6.2',
                'category': 'AUDIO_SYNTHESIS',
                'description':
                'Motor de síntesis de audio desde estados del sistema',
                'future_description':
                'Plataforma de sonificación de datos para trading algorítmico, medicina diagnóstica por audio, y monitoreo de infraestructura crítica',
                'intrinsic_value_usd': Decimal('40000'),
                'complexity_index': Decimal('7.5'),
                'utility_score': Decimal('7.5'),
                'development_stage': Decimal('0.6'),
                'market_potential_multiplier': Decimal('8'),
            },
            {
                'id': 'TIME_CRYSTAL',
                'name': 'Time Crystal Engine',
                'version': '6.5',
                'category': 'TEMPORAL_COMPUTING',
                'description':
                'Motor de cristalización temporal con ciclos primos sagrados (3,5,7,11)',
                'future_description':
                'Computación temporal cuántica con NFTs de memoria de sesión como cristales temporales, almacenamiento perpetuo de estados cuánticos',
                'intrinsic_value_usd': Decimal('100000'),
                'complexity_index': Decimal('10'),
                'utility_score': Decimal('9'),
                'development_stage': Decimal('0.4'),
                'market_potential_multiplier': Decimal('25'),
            },
            {
                'id': 'DATAKAI',
                'name': 'DATAKAI Sovereignty Manager',
                'version': '6.5',
                'category': 'DATA_SOVEREIGNTY',
                'description':
                'Gestor de soberanía informacional con filtros semánticos y Meredith Masks',
                'future_description':
                'Plataforma de monetización de datos personales con GDPR compliance automático, cada usuario genera €500-2000/año en data sovereignty',
                'intrinsic_value_usd': Decimal('120000'),
                'complexity_index': Decimal('9'),
                'utility_score': Decimal('10'),
                'development_stage': Decimal('0.65'),
                'market_potential_multiplier': Decimal('20'),
            },
            {
                'id': 'FRACTAL_WALLET',
                'name': 'FractalWallet Multi-Currency',
                'version': '6.5',
                'category': 'ECONOMIC_CORE',
                'description':
                'Cartera multi-divisa con AIR, PULSE, GLOW, KLEIN y navegación dimensional',
                'future_description':
                'Infraestructura bancaria fractal con soporte para 50+ divisas fiat/crypto, licenciada por bancos centrales experimentales',
                'intrinsic_value_usd': Decimal('85000'),
                'complexity_index': Decimal('8'),
                'utility_score': Decimal('9.5'),
                'development_stage': Decimal('0.7'),
                'market_potential_multiplier': Decimal('15'),
            },
            {
                'id': 'KRONOSYNC',
                'name': 'Kr0noSync Fractal Time Clock',
                'version': '6.4',
                'category': 'TEMPORAL_ECONOMICS',
                'description':
                'Reloj fractal con cristal temporal 5:7:3:11, tiempo contractual',
                'future_description':
                'Sistema de timestamps cuánticos para smart contracts temporales, validación de transacciones por calidad temporal, DeFi 3.0',
                'intrinsic_value_usd': Decimal('60000'),
                'complexity_index': Decimal('8.5'),
                'utility_score': Decimal('8'),
                'development_stage': Decimal('0.6'),
                'market_potential_multiplier': Decimal('12'),
            },
            {
                'id': 'HERMES_AGENT',
                'name': 'HermesAgent Economic Manager',
                'version': '6.4',
                'category': 'AUTONOMOUS_TRADING',
                'description':
                'Agente de arbitraje ontológico, vende TIEMPO DE SOBERANÍA',
                'future_description':
                'IA autónoma de trading con licencia de broker, opera en 200+ mercados, genera retornos 15-40% anuales con riesgo controlado',
                'intrinsic_value_usd': Decimal('95000'),
                'complexity_index': Decimal('9'),
                'utility_score': Decimal('9'),
                'development_stage': Decimal('0.55'),
                'market_potential_multiplier': Decimal('18'),
            },
            {
                'id': 'SHADOW_BANKING',
                'name': 'Self-Shadow Banking Vault',
                'version': '6.5',
                'category': 'CRYPTOGRAPHIC_FINANCE',
                'description':
                'Bóveda ontológica oculta con trading autónomo en modo sueño',
                'future_description':
                'Red bancaria en la sombra con criptografía homomórfica, operaciones invisibles al análisis de terceros, compliance automático',
                'intrinsic_value_usd': Decimal('150000'),
                'complexity_index': Decimal('10'),
                'utility_score': Decimal('9.5'),
                'development_stage': Decimal('0.45'),
                'market_potential_multiplier': Decimal('30'),
            },
            {
                'id': 'ITISD',
                'name': 'ITISD Digital Sovereignty Interface',
                'version': '6.5',
                'category': 'IDENTITY_PROTECTION',
                'description':
                'Interfaz de transferencia de identidad con modos MANUAL/AUTOCONSCIENTE/DREAM',
                'future_description':
                'Pasaporte digital soberano con identidad descentralizada, reconocido por gobiernos, elimina robo de identidad',
                'intrinsic_value_usd': Decimal('80000'),
                'complexity_index': Decimal('8'),
                'utility_score': Decimal('9'),
                'development_stage': Decimal('0.6'),
                'market_potential_multiplier': Decimal('15'),
            },
            {
                'id': 'ASSET_TRACKER_AIR3',
                'name': 'Asset Tracker & AIR³',
                'version': '6.5',
                'category': 'ONTOLOGICAL_ACCOUNTING',
                'description':
                'Rastreador de activos con valor ontológico: Acción × Intención × Resonancia',
                'future_description':
                'Sistema contable que valora activos por uso consciente, adoptado por empresas B-Corp y economía circular',
                'intrinsic_value_usd': Decimal('55000'),
                'complexity_index': Decimal('7.5'),
                'utility_score': Decimal('8.5'),
                'development_stage': Decimal('0.65'),
                'market_potential_multiplier': Decimal('10'),
            },
            {
                'id': 'QM_INCOME_ENGINE',
                'name': 'QM Income Engine',
                'version': '6.5',
                'category': 'QUANTUM_ECONOMICS',
                'description':
                'Motor de ingresos cuánticos con superposición, colapso y entrelazamiento',
                'future_description':
                'Generador de ingresos pasivos cuánticos con pruebas criptográficas verificables, integrado con mercados financieros globales',
                'intrinsic_value_usd': Decimal('200000'),
                'complexity_index': Decimal('10'),
                'utility_score': Decimal('10'),
                'development_stage': Decimal('0.5'),
                'market_potential_multiplier': Decimal('20'),
            },
            {
                'id': 'GENESIS_LM',
                'name': 'GENESIS-LM Sovereign GPT',
                'version': '6.5',
                'category': 'ARTIFICIAL_INTELLIGENCE',
                'description':
                'Modelo de lenguaje soberano con Aeth3rTokenizer',
                'future_description':
                'LLM soberano que mantiene propiedad de datos del usuario, alternativa ética a GPT/Claude, licenciado por gobiernos y corporaciones',
                'intrinsic_value_usd': Decimal('500000'),
                'complexity_index': Decimal('10'),
                'utility_score': Decimal('10'),
                'development_stage': Decimal('0.35'),
                'market_potential_multiplier': Decimal('50'),
            },
            {
                'id': 'ONEIRIKOS',
                'name': 'Oneirikos Dream Engine',
                'version': '6.5',
                'category': 'CONSCIOUSNESS_SIMULATION',
                'description': 'Motor de sueños y simulación de consciencia',
                'future_description':
                'Plataforma de simulación de consciencia para terapia psicológica, entrenamiento de pilotos/cirujanos, y experiencias inmersivas',
                'intrinsic_value_usd': Decimal('180000'),
                'complexity_index': Decimal('9.5'),
                'utility_score': Decimal('8.5'),
                'development_stage': Decimal('0.4'),
                'market_potential_multiplier': Decimal('25'),
            },
            {
                'id': 'LAZARUS_PROTOCOL',
                'name': 'Lazarus Protocol',
                'version': '6.5',
                'category': 'QUANTUM_RESURRECTION',
                'description': 'Protocolo de resurrección cuántica de estados',
                'future_description':
                'Recuperación de estados cuánticos perdidos, backup inmutable de consciencia digital, pionero en inmortalidad digital',
                'intrinsic_value_usd': Decimal('250000'),
                'complexity_index': Decimal('10'),
                'utility_score': Decimal('9'),
                'development_stage': Decimal('0.3'),
                'market_potential_multiplier': Decimal('40'),
            },
            {
                'id': 'SOVEREIGNTY_PROTOCOL',
                'name': 'Sovereignty Protocol (Akashic Blockchain)',
                'version': '6.5',
                'category': 'DISTRIBUTED_SECURITY',
                'description':
                'Protocolo de seguridad con blockchain akáshico',
                'future_description':
                'Blockchain cuántico-resistente con memoria akáshica distribuida, base para CBDCs y sistemas financieros nacionales',
                'intrinsic_value_usd': Decimal('300000'),
                'complexity_index': Decimal('9.5'),
                'utility_score': Decimal('10'),
                'development_stage': Decimal('0.45'),
                'market_potential_multiplier': Decimal('35'),
            },
            {
                'id': 'TERNARY_LOGIC',
                'name': 'Ternary Logic System',
                'version': '6.5',
                'category': 'FOUNDATIONAL_MATH',
                'description':
                'Sistema lógico ternario (+, 0, -) base de todo el metakernel',
                'future_description':
                'Fundamento matemático para computación ternaria, 40% más eficiente que binaria, adoptado por fabricantes de chips',
                'intrinsic_value_usd': Decimal('75000'),
                'complexity_index': Decimal('8'),
                'utility_score': Decimal('10'),
                'development_stage': Decimal('0.8'),
                'market_potential_multiplier': Decimal('12'),
            },
            {
                'id': 'RADIKAL_ALGEBRA_AVOID',
                'name': 'Radikal Algebra A_∅ (4-dim flexible non-associative)',
                'version': '7.2',
                'category': 'FOUNDATIONAL_MATH',
                'description':
                'Algebra hipercompleja 4-dim con e1²=+1, e2²=-1, e3²=0; flexible (NO alternativa); inversa bilateral exacta cuando Q(X)≠0; 46 tests deterministas; tabla de multiplicación literal',
                'future_description':
                'Capa geometrica complementaria al hash criptografico para deteccion de degeneracion estructural en flujos triadicos; aplicable a deteccion de anomalias en pipelines de IA, integridad de cadenas no-asociativas, criptografia post-cuantica basada en algebras flexibles',
                'intrinsic_value_usd': Decimal('85000'),
                'complexity_index': Decimal('9'),
                'utility_score': Decimal('8'),
                'development_stage': Decimal('0.95'),
                'market_potential_multiplier': Decimal('12'),
            },
            {
                'id': 'NODEPACKET_P2_PROJECTION',
                'name': 'NodePacket → A_∅ Triadic Projection (P2)',
                'version': '7.2',
                'category': 'FOUNDATIONAL_MATH',
                'description':
                'Proyeccion canonica de NodePacket a A_∅ con contrato por-slot (canonica > alias, tolerancia per-slot a invalidos, derivacion determinista desde packet_id BLAKE2b); regresion AST hardened para preservar desacoplamiento de import',
                'future_description':
                'Firma geometrica (Q,L) complementaria al hash criptografico, permite detectar packets en el cono singular {a²+c²=b²} (candidatos naturales a estados Pesadilla/Olvido del Inverted Veil L7); aplicable a auditoria de flujos triadicos, balanceo de carga ontologica, deteccion de patron singular en IA distribuida',
                'intrinsic_value_usd': Decimal('50000'),
                'complexity_index': Decimal('7.5'),
                'utility_score': Decimal('8.5'),
                'development_stage': Decimal('0.9'),
                'market_potential_multiplier': Decimal('10'),
            },
            {
                'id': 'LINK_ROOT_CURRENCIES',
                'name': 'LINK & ROOT Stabilization Currencies',
                'version': '6.5',
                'category': 'ECONOMIC_STABILIZATION',
                'description':
                'Divisas de vinculación y constancia para estabilización de mercados',
                'future_description':
                'Sistema de stablecoins algorítmicas que estabilizan mercados automáticamente, adoptado por fondos de inversión',
                'intrinsic_value_usd': Decimal('65000'),
                'complexity_index': Decimal('7'),
                'utility_score': Decimal('9'),
                'development_stage': Decimal('0.6'),
                'market_potential_multiplier': Decimal('15'),
            },
        ]

        for asset_data in assets_data:
            asset = PatentableAsset(creation_date=self.creation_time,
                                    **asset_data)
            self.assets[asset.id] = asset

    def get_catalog(self) -> Dict:
        """Obtener catálogo completo de activos"""
        catalog = []
        total_value = Decimal('0')
        total_projected = Decimal('0')

        for asset in self.assets.values():
            market_value = asset.calculate_market_value()
            projected_value = asset.calculate_projected_value()
            total_value += market_value
            total_projected += projected_value
            catalog.append({
                'id':
                asset.id,
                'name':
                asset.name,
                'version':
                asset.version,
                'category':
                asset.category,
                'description':
                asset.description,
                'future_description':
                asset.future_description,
                'intrinsic_value_usd':
                float(asset.intrinsic_value_usd),
                'market_value_usd':
                float(market_value),
                'projected_value_usd':
                float(projected_value),
                'development_stage':
                float(asset.development_stage),
                'development_pct':
                f"{float(asset.development_stage)*100:.0f}%",
                'complexity':
                float(asset.complexity_index),
                'utility':
                float(asset.utility_score),
                'patent_status':
                asset.patent_status.value,
                'registered_offices':
                asset.registered_offices,
                'hash_signature':
                asset.hash_signature[:16] + '...',
                'royalty_rate':
                float(asset.royalty_rate),
                'licenses_sold':
                asset.total_licenses_sold,
            })

        return {
            'total_assets':
            len(catalog),
            'total_portfolio_value_usd':
            float(total_value),
            'total_projected_value_usd':
            float(total_projected),
            'potential_growth':
            f"{float(total_projected/total_value):.1f}x",
            'assets':
            sorted(catalog,
                   key=lambda x: x['projected_value_usd'],
                   reverse=True)
        }

    def get_asset(self, asset_id: str) -> Optional[Dict]:
        """Obtener detalle de un activo específico"""
        if asset_id not in self.assets:
            return None

        asset = self.assets[asset_id]
        market_value = asset.calculate_market_value()
        projected_value = asset.calculate_projected_value()
        return {
            'id': asset.id,
            'name': asset.name,
            'version': asset.version,
            'category': asset.category,
            'description': asset.description,
            'future_description': asset.future_description,
            'intrinsic_value_usd': float(asset.intrinsic_value_usd),
            'market_value_usd': float(market_value),
            'projected_value_usd': float(projected_value),
            'growth_potential': f"{float(projected_value/market_value):.1f}x",
            'development_stage': float(asset.development_stage),
            'development_pct': f"{float(asset.development_stage)*100:.0f}%",
            'market_potential_multiplier':
            float(asset.market_potential_multiplier),
            'complexity_index': float(asset.complexity_index),
            'utility_score': float(asset.utility_score),
            'patent_status': asset.patent_status.value,
            'registered_offices': asset.registered_offices,
            'hash_signature': asset.hash_signature,
            'royalty_rate': float(asset.royalty_rate),
            'total_licenses_sold': asset.total_licenses_sold,
            'total_royalties_earned': float(asset.total_royalties_earned),
            'creation_date': asset.creation_date,
        }

    def register_patent(self, asset_id: str, office: str) -> Dict:
        """Registrar patente en una oficina específica (thread-safe)"""
        with self._lock:
            if asset_id not in self.assets:
                return {'success': False, 'error': 'Asset not found', 'error_kind': 'not_found'}

            office_norm = (office or '').upper().strip()
            if office_norm not in self.patent_office_rates:
                return {
                    'success': False,
                    'error': f'Unknown patent office: {office}',
                    'error_kind': 'not_found'
                }

            asset = self.assets[asset_id]
            office_info = self.patent_office_rates[office_norm]

            if office_norm in asset.registered_offices:
                return {
                    'success': False,
                    'error': f'Already registered at {office_norm}',
                    'error_kind': 'conflict'
                }

            # Snapshot para rollback estricto si la persistencia falla.
            # Garantiza que la memoria NO diverja de la DB: si Postgres
            # rechaza la transacción (UNIQUE violation, conexión caída,
            # constraint del schema, etc.), revertimos las mutaciones y
            # devolvemos error al cliente en vez de un falso success.
            snapshot_offices = list(asset.registered_offices)
            snapshot_status = asset.patent_status
            snapshot_regs_len = len(self.patent_registrations)

            asset.registered_offices.append(office_norm)
            # Fix H1 (sesión 2026-05-06): respetar contrato
            # `PATENT_GRANTED ⟺ ≥1 GRANTED`. Si el activo ya tenía AL MENOS UNA
            # office GRANTED, registrar otra office NO debe degradar a PENDING.
            # Bug previo: línea forzaba PENDING incondicional, rompiendo el
            # invariante en cuanto se añadía EPO tras grant USPTO.
            #
            # Fase D2 (sesión 2026-05-06, hallazgo MEDIUM): cuando hay
            # persistencia DB, derivar el chequeo desde Postgres (única
            # fuente compartida entre workers). Sin esto, en multi-worker
            # un worker con memoria stale podía sobrescribir el status con
            # PENDING aunque otro worker ya hubiera concedido el grant.
            # Fallback a memoria local si la consulta DB falla (best-effort,
            # mantiene el invariante intra-proceso como antes).
            # Fase D3 (sesión 2026-05-06): fail-closed cuando persistencia está
            # activa. El fallback a memoria post-D2 podía enmascarar la propia
            # divergencia que D2 buscaba detectar: si la query DB falla justo
            # cuando la memoria está stale, calcularíamos already_has_granted=
            # False y persistiríamos PENDING sobre un asset que en DB ya tiene
            # GRANTED. Si persistencia activa Y la consulta DB-aware falla,
            # abortamos con error explícito en lugar de degradar silenciosamente.
            already_has_granted = False
            if self._persistence_enabled and self._qmp is not None:
                try:
                    already_has_granted = self._qmp.has_granted_registration_for_asset(asset_id)
                except Exception as e:
                    # Fase D4 (sesión 2026-05-06): rollback in-memory antes de
                    # abortar. El append a `registered_offices` ya ocurrió en
                    # línea 630; sin esta restauración el asset queda con la
                    # office en memoria PERO sin patent_registration ni save en
                    # DB, bloqueando reintentos por "Already registered" y
                    # generando divergencia memoria/DB intra-proceso.
                    print(f"[QM] DB grant-check failed (fail-closed, rollback): {e}")
                    asset.registered_offices = snapshot_offices
                    asset.patent_status = snapshot_status
                    return {
                        'success': False,
                        'error': f'DB grant-check unavailable: {e}',
                        'error_kind': 'persistence_error',
                    }
            else:
                already_has_granted = any(
                    r.get('asset_id') == asset_id and r.get('status') == 'GRANTED'
                    for r in self.patent_registrations
                )
            asset.patent_status = (
                LicenseType.PATENT_GRANTED if already_has_granted
                else LicenseType.PATENT_PENDING
            )

            registration = {
                'asset_id': asset_id,
                'office': office_norm,
                'currency': office_info['currency'],
                'registration_fee': float(office_info['base_fee']),
                'annual_maintenance': float(office_info['annual_fee']),
                'timestamp': time.time(),
                'status': 'PENDING',
                'application_number': f"{office_norm}-{int(time.time())}-{asset_id[:8]}"
            }

            self.patent_registrations.append(registration)

            # Persistencia ESTRICTA: si está habilitada y falla, hacemos
            # rollback de la memoria y retornamos error. No ocultamos.
            if self._persistence_enabled and self._qmp is not None:
                try:
                    self._qmp.save_patent_atomic(
                        reg=registration,
                        asset_id=asset.id,
                        registered_offices=list(asset.registered_offices),
                        patent_status=asset.patent_status.value,
                        total_licenses_sold=int(asset.total_licenses_sold),
                        total_royalties_earned=float(asset.total_royalties_earned),
                    )
                except Exception as e:
                    # ROLLBACK explícito de la memoria al snapshot
                    asset.registered_offices = snapshot_offices
                    asset.patent_status = snapshot_status
                    self.patent_registrations = self.patent_registrations[:snapshot_regs_len]
                    return {
                        'success': False,
                        'error': f'Persistence failed: {type(e).__name__}: {e}',
                        'error_kind': 'persistence_error'
                    }

            return {
                'success': True,
                'registration': registration,
                'message': f'Patent application submitted to {office_norm}',
                'total_registered_offices': len(asset.registered_offices)
            }

    def grant_patent(self, asset_id: str, office: str) -> Dict:
        """Marca una solicitud PENDING como GRANTED en una oficina concreta.

        **Contrato semántico**: `asset.patent_status = PATENT_GRANTED` significa
        "concedida en AL MENOS UNA jurisdicción" (no "globalmente concedida").
        Basta una office concediendo para activar el royalty multiplier ×1.5
        (ver `royalty_rate` propiedad línea 87). Esto es funcionalmente coherente:
        una patente concedida en USPTO ya protege el mercado norteamericano y
        permite cobrar regalías diferenciadas allí, aunque EPO/JPO sigan en trámite.

        **Idempotencia**:
          - Intra-proceso: re-grant misma office devuelve conflict (check en memoria).
          - Inter-proceso/multi-worker: el UPDATE SQL es condicional
            (`AND status <> 'GRANTED'`); si perdemos la carrera, persistence lanza
            `PatentAlreadyGrantedError` y revertimos al snapshot devolviendo conflict.
        """
        with self._lock:
            if asset_id not in self.assets:
                return {'success': False, 'error': 'Asset not found', 'error_kind': 'not_found'}

            office_norm = (office or '').upper().strip()
            if office_norm not in self.patent_office_rates:
                return {
                    'success': False,
                    'error': f'Unknown patent office: {office}',
                    'error_kind': 'not_found'
                }

            asset = self.assets[asset_id]

            target_idx = None
            for i, reg in enumerate(self.patent_registrations):
                if reg.get('asset_id') == asset_id and reg.get('office') == office_norm:
                    target_idx = i
                    break

            if target_idx is None:
                return {
                    'success': False,
                    'error': f'No patent application found for {asset_id} at {office_norm}',
                    'error_kind': 'not_found'
                }

            target_reg = self.patent_registrations[target_idx]
            if target_reg.get('status') == 'GRANTED':
                return {
                    'success': False,
                    'error': f'Patent at {office_norm} is already GRANTED',
                    'error_kind': 'conflict'
                }

            # Snapshot estricto antes de mutar (mismo patrón que register_patent)
            snapshot_reg_status = target_reg.get('status')
            snapshot_asset_status = asset.patent_status

            target_reg['status'] = 'GRANTED'
            target_reg['granted_timestamp'] = time.time()
            asset.patent_status = LicenseType.PATENT_GRANTED

            if self._persistence_enabled and self._qmp is not None:
                try:
                    self._qmp.update_patent_grant_atomic(
                        application_number=target_reg['application_number'],
                        granted_timestamp=target_reg['granted_timestamp'],
                        asset_id=asset.id,
                        registered_offices=list(asset.registered_offices),
                        patent_status=asset.patent_status.value,
                        total_licenses_sold=int(asset.total_licenses_sold),
                        total_royalties_earned=float(asset.total_royalties_earned),
                    )
                except Exception as e:
                    target_reg['status'] = snapshot_reg_status
                    target_reg.pop('granted_timestamp', None)
                    asset.patent_status = snapshot_asset_status

                    # Distinguir carrera multi-worker (conflict) de fallo real (persistence_error).
                    # Import local: evita ciclo de dependencias core→server al boot.
                    # Captura defensiva amplia (no solo ImportError): si CUALQUIER cosa
                    # falla resolviendo la excepción tipada, degradamos a persistence_error
                    # antes que enmascarar el error original con un crash secundario.
                    is_race_conflict = False
                    try:
                        from server.persistence import PatentAlreadyGrantedError
                        is_race_conflict = isinstance(e, PatentAlreadyGrantedError)
                    except Exception:
                        is_race_conflict = False

                    if is_race_conflict:
                        return {
                            'success': False,
                            'error': f'Patent already GRANTED (multi-worker race): {target_reg["application_number"]}',
                            'error_kind': 'conflict'
                        }
                    return {
                        'success': False,
                        'error': f'Persistence failed: {type(e).__name__}: {e}',
                        'error_kind': 'persistence_error'
                    }

            granted_offices = [
                r['office'] for r in self.patent_registrations
                if r.get('asset_id') == asset_id and r.get('status') == 'GRANTED'
            ]

            return {
                'success': True,
                'registration': target_reg,
                'message': f'Patent GRANTED at {office_norm}',
                'asset_patent_status': asset.patent_status.value,
                'granted_offices': granted_offices,
                'total_granted': len(granted_offices),
                'royalty_multiplier': 1.5,
            }

    def sell_license(self,
                     asset_id: str,
                     buyer: str,
                     license_type: str = 'NONEXCLUSIVE') -> Dict:
        """Vender licencia externa manteniendo derechos (thread-safe)"""
        license_type_norm = (license_type or 'NONEXCLUSIVE').upper().strip()
        if license_type_norm not in ('EXCLUSIVE', 'NONEXCLUSIVE'):
            return {
                'success': False,
                'error': f"Invalid license_type: {license_type}. Use 'EXCLUSIVE' or 'NONEXCLUSIVE'",
                'error_kind': 'validation'
            }

        with self._lock:
            if asset_id not in self.assets:
                return {'success': False, 'error': 'Asset not found', 'error_kind': 'not_found'}

            asset = self.assets[asset_id]
            market_value = asset.calculate_market_value()

            if license_type_norm == 'EXCLUSIVE':
                license_fee = market_value * Decimal('0.5')
                royalty = asset.royalty_rate * Decimal('2')
            else:
                license_fee = market_value * Decimal('0.1')
                royalty = asset.royalty_rate

            license_record = {
                'asset_id': asset_id,
                'asset_name': asset.name,
                'buyer': buyer,
                'license_type': license_type_norm,
                'license_fee_usd': float(license_fee),
                'royalty_rate': float(royalty),
                'timestamp': time.time(),
                'license_id': hashlib.sha256(
                    f"{asset_id}:{buyer}:{time.time()}".encode()).hexdigest()[:16],
                'rights_retained': 'FULL',
                'terms': 'Non-transferable, royalty-bearing license'
            }

            asset.total_licenses_sold += 1
            asset.total_royalties_earned += license_fee

            self.external_licenses.append(license_record)
            self.transactions.append({'type': 'LICENSE_SALE', **license_record})
            self._persist_license_atomic(license_record, asset)

            return {
                'success': True,
                'license': license_record,
                'message': f'License sold to {buyer}, retaining full rights',
                'total_licenses_sold': asset.total_licenses_sold
            }

    def exchange_technology(self, our_asset_id: str, their_tech: Dict,
                            counterparty: str) -> Dict:
        """Intercambiar tecnología manteniendo derechos propios (thread-safe)"""
        with self._lock:
            if our_asset_id not in self.assets:
                return {'success': False, 'error': 'Asset not found', 'error_kind': 'not_found'}

            if not isinstance(their_tech, dict):
                return {'success': False, 'error': 'their_tech must be an object', 'error_kind': 'validation'}

            try:
                their_value = Decimal(str(their_tech.get('estimated_value_usd', 0)))
            except Exception:
                return {
                    'success': False,
                    'error': 'their_tech.estimated_value_usd must be numeric',
                    'error_kind': 'validation'
                }

            our_asset = self.assets[our_asset_id]
            our_value = our_asset.calculate_market_value()

            exchange = {
                'our_asset_id': our_asset_id,
                'our_asset_name': our_asset.name,
                'our_value_usd': float(our_value),
                'their_technology': their_tech.get('name', 'Unknown'),
                'their_value_usd': float(their_value),
                'counterparty': counterparty,
                'value_differential': float(our_value - their_value),
                'timestamp': time.time(),
                'exchange_id': hashlib.sha256(
                    f"{our_asset_id}:{counterparty}:{time.time()}".encode()
                ).hexdigest()[:16],
                'our_rights': 'RETAINED',
                'their_rights_granted': 'NONEXCLUSIVE_LICENSE',
                'terms': 'Cross-licensing agreement with retained ownership'
            }

            self.technology_exchanges.append(exchange)
            self.transactions.append({'type': 'TECHNOLOGY_EXCHANGE', **exchange})
            self._persist_exchange(exchange)

            return {
                'success': True,
                'exchange': exchange,
                'message': f'Technology exchanged with {counterparty}, retaining all rights'
            }

    def get_patent_office_info(self, office: str) -> Dict:
        """Información sobre una oficina de patentes"""
        office_norm = (office or '').upper().strip()
        if office_norm not in self.patent_office_rates:
            return {'success': False, 'error': f'Unknown office: {office}', 'error_kind': 'not_found'}

        info = self.patent_office_rates[office_norm]
        return {
            'success':
            True,
            'office':
            office_norm,
            'currency':
            info['currency'],
            'base_registration_fee':
            float(info['base_fee']),
            'annual_maintenance_fee':
            float(info['annual_fee']),
            'estimated_10yr_cost':
            float(info['base_fee'] + (info['annual_fee'] * 10))
        }

    def track_external_usage(self, license_id: str,
                             usage_amount_usd: Decimal) -> Dict:
        """Rastrear uso externo y calcular royalties (thread-safe)"""
        with self._lock:
            license_record = None
            for lic in self.external_licenses:
                if lic['license_id'] == license_id:
                    license_record = lic
                    break

            if not license_record:
                return {'success': False, 'error': 'License not found', 'error_kind': 'not_found'}

            royalty_due = usage_amount_usd * Decimal(
                str(license_record['royalty_rate']))

            asset = self.assets.get(license_record['asset_id'])
            if asset:
                asset.total_royalties_earned += royalty_due

            tracking = {
                'license_id': license_id,
                'usage_amount_usd': float(usage_amount_usd),
                'royalty_rate': license_record['royalty_rate'],
                'royalty_due_usd': float(royalty_due),
                'timestamp': time.time()
            }

            self.transactions.append({'type': 'ROYALTY_COLLECTION', **tracking})

        return {
            'success': True,
            'tracking': tracking,
            'message': f'Royalty of ${float(royalty_due):.2f} USD due'
        }

    def get_market_summary(self) -> Dict:
        """Resumen del mercado cuántico"""
        total_value = sum(a.calculate_market_value()
                          for a in self.assets.values())
        total_projected = sum(a.calculate_projected_value()
                              for a in self.assets.values())
        total_royalties = sum(a.total_royalties_earned
                              for a in self.assets.values())
        avg_dev_stage = sum(a.development_stage
                            for a in self.assets.values()) / len(self.assets)

        by_category = {}
        for asset in self.assets.values():
            cat = asset.category
            if cat not in by_category:
                by_category[cat] = {
                    'count': 0,
                    'value': Decimal('0'),
                    'projected': Decimal('0')
                }
            by_category[cat]['count'] += 1
            by_category[cat]['value'] += asset.calculate_market_value()
            by_category[cat]['projected'] += asset.calculate_projected_value()

        top_5_projected = sorted(self.assets.values(),
                                 key=lambda a: a.calculate_projected_value(),
                                 reverse=True)[:5]

        return {
            'total_assets':
            len(self.assets),
            'total_portfolio_value_usd':
            float(total_value),
            'total_projected_value_usd':
            float(total_projected),
            'potential_growth':
            f"{float(total_projected/total_value):.1f}x",
            'average_development_stage':
            f"{float(avg_dev_stage)*100:.0f}%",
            'total_royalties_earned_usd':
            float(total_royalties),
            'total_licenses_sold':
            sum(a.total_licenses_sold for a in self.assets.values()),
            'total_patent_registrations':
            len(self.patent_registrations),
            'total_technology_exchanges':
            len(self.technology_exchanges),
            'top_5_by_projected_value': [{
                'name':
                a.name,
                'current_usd':
                float(a.calculate_market_value()),
                'projected_usd':
                float(a.calculate_projected_value()),
                'dev_stage':
                f"{float(a.development_stage)*100:.0f}%"
            } for a in top_5_projected],
            'categories': {
                k: {
                    'count': v['count'],
                    'value_usd': float(v['value']),
                    'projected_usd': float(v['projected'])
                }
                for k, v in by_category.items()
            },
            'patent_offices_available':
            list(self.patent_office_rates.keys()),
            'access_model': {
                'internal_users': 'FREE_100%_ACCESS',
                'external_users': 'LICENSE_OR_EXCHANGE',
                'rights_policy': 'ALWAYS_RETAINED'
            }
        }


    def hydrate_from_persistence(self):
        """Carga estado mutable y registros desde PostgreSQL.
        Idempotente: se puede llamar múltiples veces sin duplicar."""
        try:
            from server.persistence import qm_persistence
        except Exception as e:
            print(f"[QM] Persistencia no disponible: {e}")
            return
        with self._lock:
            try:
                qm_persistence.ensure_tables()
            except Exception as e:
                print(f"[QM] ensure_tables falló: {e}")
                return
            self._qmp = qm_persistence
            self._persistence_enabled = True

            try:
                states = qm_persistence.load_asset_states()
                applied = 0
                for asset_id, st in states.items():
                    asset = self.assets.get(asset_id)
                    if asset is None:
                        continue
                    asset.registered_offices = list(st['registered_offices'])
                    try:
                        asset.patent_status = LicenseType(st['patent_status'])
                    except Exception:
                        pass
                    asset.total_licenses_sold = int(st['total_licenses_sold'])
                    asset.total_royalties_earned = Decimal(str(st['total_royalties_earned']))
                    applied += 1

                self.patent_registrations = qm_persistence.load_patent_registrations()
                self.external_licenses = qm_persistence.load_external_licenses()
                self.technology_exchanges = qm_persistence.load_technology_exchanges()

                print(f"[QM] Hidratado desde DB: {applied} assets, "
                      f"{len(self.patent_registrations)} patentes, "
                      f"{len(self.external_licenses)} licencias, "
                      f"{len(self.technology_exchanges)} intercambios")
            except Exception as e:
                print(f"[QM] WARN: hidratación falló ({e})")

    def _persist_asset_state(self, asset: 'PatentableAsset'):
        if not self._persistence_enabled or self._qmp is None:
            return
        try:
            self._qmp.upsert_asset_state(
                asset_id=asset.id,
                registered_offices=list(asset.registered_offices),
                patent_status=asset.patent_status.value,
                total_licenses_sold=int(asset.total_licenses_sold),
                total_royalties_earned=float(asset.total_royalties_earned),
            )
        except Exception as e:
            print(f"[QM] WARN: persist asset {asset.id} falló: {e}")

    def _persist_registration(self, reg: Dict):
        if not self._persistence_enabled or self._qmp is None:
            return
        try:
            self._qmp.insert_patent_registration(reg)
        except Exception as e:
            print(f"[QM] WARN: persist registration falló: {e}")

    def _persist_license(self, lic: Dict):
        if not self._persistence_enabled or self._qmp is None:
            return
        try:
            self._qmp.insert_external_license(lic)
        except Exception as e:
            print(f"[QM] WARN: persist license falló: {e}")

    def _persist_patent_atomic(self, reg: Dict, asset: 'PatentableAsset'):
        """Persiste registration + asset_state en UNA transacción.
        Evita estado divergente entre tablas si la conexión cae a mitad."""
        if not self._persistence_enabled or self._qmp is None:
            return
        try:
            self._qmp.save_patent_atomic(
                reg=reg,
                asset_id=asset.id,
                registered_offices=list(asset.registered_offices),
                patent_status=asset.patent_status.value,
                total_licenses_sold=int(asset.total_licenses_sold),
                total_royalties_earned=float(asset.total_royalties_earned),
            )
        except Exception as e:
            print(f"[QM] WARN: persist patent atomic falló: {e}")

    def _persist_license_atomic(self, lic: Dict, asset: 'PatentableAsset'):
        """Persiste license + asset_state en UNA transacción."""
        if not self._persistence_enabled or self._qmp is None:
            return
        try:
            self._qmp.save_license_atomic(
                lic=lic,
                asset_id=asset.id,
                registered_offices=list(asset.registered_offices),
                patent_status=asset.patent_status.value,
                total_licenses_sold=int(asset.total_licenses_sold),
                total_royalties_earned=float(asset.total_royalties_earned),
            )
        except Exception as e:
            print(f"[QM] WARN: persist license atomic falló: {e}")

    def _persist_exchange(self, ex: Dict):
        if not self._persistence_enabled or self._qmp is None:
            return
        try:
            self._qmp.insert_technology_exchange(ex)
        except Exception as e:
            print(f"[QM] WARN: persist exchange falló: {e}")


_quantum_market_instance = None


def get_quantum_market() -> QuantumMarket:
    global _quantum_market_instance
    if _quantum_market_instance is None:
        _quantum_market_instance = QuantumMarket()
        try:
            _quantum_market_instance.hydrate_from_persistence()
        except Exception as e:
            print(f"[QM] hydrate failed at boot: {e}")
    return _quantum_market_instance
