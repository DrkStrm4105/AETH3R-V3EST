"""
FRACTAL WALLET - Gestor Multidivisa en Tiempo Real ÆTH3R v6.3
================================================================
Núcleo integrador: Economía_Fractal-Wallet-Inventario-Soberanía-|Biblioteca-Memoria-HHYPERNAV|

PRINCIPIO: "El valor no se acumula, FLUYE - como el agua encuentra su nivel."

INTEGRACIONES:
- DATAKAI → Soberanía (genera AIR por protección de datos)
- Akashic Memory → Biblioteca-Inventario (índices fonémicos)
- Fractal Economy → AIR/GLOW/PULSE/KLEIN
- HHYPERNAV → Navegación ontológica entre dimensiones

DIVISAS:
- AIR: Moneda base, generada por DATAKAI y actividad
- PULSE: Energía vital, se consume en operaciones
- GLOW: Iluminación/conocimiento acumulado
- KLEIN: Flujo redistributivo (botella de Klein económica)
- ROOT: Raíz fractal, acceso a sistemas profundos
- LINK: Conexiones entre nodos
"""

import math
import time
import hashlib
import random
import threading
from decimal import Decimal, getcontext
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict

getcontext().prec = 28

PHI = Decimal('1.618033988749895')
TAU = Decimal('6.283185307179586')
SQRT2 = Decimal('1.414213562373095')
E = Decimal('2.718281828459045')
PI = Decimal('3.141592653589793')

MAX_AIR_SUPPLY = Decimal('367.0')
KLEIN_THRESHOLD = Decimal('100.0')
KLEIN_RATE = Decimal('0.23')
EGO_PENALTY = Decimal('0.99')
PULSE_DECAY = Decimal('0.001')


class WalletMode(Enum):
    SOVEREIGN = "sovereign"
    COLLECTIVE = "collective"
    STEALTH = "stealth"
    HYPERNAV = "hypernav"


class TransactionType(Enum):
    DATAKAI_REWARD = "datakai_reward"
    SOVEREIGNTY_INCOME = "sovereignty_income"
    TRANSFER = "transfer"
    CONVERSION = "conversion"
    KLEIN_SPILLOVER = "klein_spillover"
    PULSE_CONSUMPTION = "pulse_consumption"
    AKASHIC_STORAGE = "akashic_storage"
    HYPERNAV_TRAVEL = "hypernav_travel"
    MINING = "mining"


@dataclass
class Currency:
    """Divisa con propiedades fractales"""
    code: str
    name: str
    symbol: str
    phi_scale: Decimal = Decimal('1.0')
    decay_rate: Decimal = Decimal('0')
    max_supply: Decimal = Decimal('0')
    is_redistributable: bool = False
    mantra: str = ""


@dataclass
class WalletBalance:
    """Balance de todas las divisas"""
    air: Decimal = Decimal('0')
    pulse: Decimal = Decimal('100.0')
    glow: Decimal = Decimal('0')
    klein: Decimal = Decimal('0')
    root: Decimal = Decimal('0')
    link: Decimal = Decimal('0')
    karma: Decimal = Decimal('0.5')
    sovereignty_index: Decimal = Decimal('0')
    
    def total_value_in_air(self) -> Decimal:
        """Valor total convertido a AIR"""
        return (
            self.air +
            self.pulse * Decimal('0.1') +
            self.glow * PHI +
            self.klein * Decimal('0.5') +
            self.root * Decimal('2.0') +
            self.link * Decimal('0.3')
        )


@dataclass
class WalletTransaction:
    """Transacción del wallet"""
    id: str
    tx_type: TransactionType
    currency: str
    amount: Decimal
    from_address: str
    to_address: str
    timestamp: float = field(default_factory=time.time)
    metadata: Dict = field(default_factory=dict)
    mantra_sello: str = ""
    bloch_geometry: Dict = field(default_factory=dict)


@dataclass
class InventoryItem:
    """Item de inventario con índice fonémico"""
    item_id: str
    name: str
    mantra_key: str
    category: str
    value_air: Decimal
    frequencies: List[float]
    crystallized: bool = False
    akashic_hash: str = ""
    metadata: Dict = field(default_factory=dict)
    acquired_at: float = field(default_factory=time.time)


class HypernavNode:
    """Nodo de navegación ontológica"""
    def __init__(self, node_id: str, dimension: str, coordinates: Tuple[float, float, float]):
        self.node_id = node_id
        self.dimension = dimension
        self.coordinates = coordinates
        self.connections: List[str] = []
        self.entry_cost_pulse = Decimal('1.0')
        self.discovery_reward_glow = Decimal('0.1')


class FractalWallet:
    """
    Gestor Multidivisa en Tiempo Real
    Integra: DATAKAI + Akashic Memory + Fractal Economy + HHYPERNAV
    """
    
    CURRENCIES = {
        'AIR': Currency(
            code='AIR', name='Aether', symbol='Æ',
            phi_scale=PHI, max_supply=MAX_AIR_SUPPLY,
            mantra="Aaaaa"
        ),
        'PULSE': Currency(
            code='PULSE', name='Pulso Vital', symbol='♥',
            phi_scale=Decimal('1.0'), decay_rate=PULSE_DECAY,
            mantra="Pmmpm"
        ),
        'GLOW': Currency(
            code='GLOW', name='Iluminación', symbol='✧',
            phi_scale=PHI * PHI,
            mantra="Glmmgl"
        ),
        'KLEIN': Currency(
            code='KLEIN', name='Flujo Klein', symbol='∞',
            phi_scale=Decimal('0.23'), is_redistributable=True,
            mantra="Klmmkl"
        ),
        'ROOT': Currency(
            code='ROOT', name='Raíz Fractal', symbol='√',
            phi_scale=SQRT2,
            mantra="Rmmtr"
        ),
        'LINK': Currency(
            code='LINK', name='Enlace', symbol='⟷',
            phi_scale=Decimal('1.0'),
            mantra="Lmmkl"
        )
    }
    
    def __init__(self, wallet_id: str = None):
        self.wallet_id = wallet_id or self._generate_wallet_id()
        self.balance = WalletBalance()
        self.transactions: List[WalletTransaction] = []
        self.inventory: Dict[str, InventoryItem] = {}
        self.mode = WalletMode.SOVEREIGN
        
        self.hypernav_nodes: Dict[str, HypernavNode] = {}
        self.current_node: Optional[str] = None
        self.explored_dimensions: set = set()
        
        self.datakai_link = None
        self.akashic_link = None
        self.economy_link = None
        
        self.statistics = {
            'total_air_earned': Decimal('0'),
            'total_sovereignty_income': Decimal('0'),
            'total_pulse_consumed': Decimal('0'),
            'total_klein_redistributed': Decimal('0'),
            'contracts_honored': 0,
            'data_protected': 0,
            'dimensions_explored': 0,
            'items_crystallized': 0
        }
        
        self._init_hypernav_dimensions()

        self._hlc_seq: int = -1
        self._hlc_last_event_hash: bytes = b'\x00' * 32
        self._hlc_last_line_hash: bytes = b'\x00' * 32
        self._persistence_enabled: bool = False
        self._wallet_persistence = None
        self._node_hlc = None
        self._validator = None
        self._producer_id: bytes = b''
        # Lock reentrante para serializar mutaciones del wallet entre threads
        # de Flask (record_hlc_event, _persist_state, balance mutations).
        self._chain_lock: threading.RLock = threading.RLock()

        print(f"[WALLET] FractalWallet {self.wallet_id[:8]}... inicializado")

    def hydrate_from_persistence(self):
        """
        Carga balances + estado de cadena HLC desde PostgreSQL.
        Crea las tablas si no existen. Idempotente y thread-safe.

        Restaura también `seen_event_ids` para que INV-3 (unicidad fuerte
        de event_id) siga siendo enforced a través de reinicios.
        """
        from server.persistence import wallet_persistence
        from aeth3r_core.hlc import (
            get_node_hlc, get_validator, get_local_producer_id,
            set_local_producer_id, ZERO_HASH
        )

        with self._chain_lock:
            wallet_persistence.ensure_tables()
            self._wallet_persistence = wallet_persistence
            self._persistence_enabled = True
            self._node_hlc = get_node_hlc()
            self._validator = get_validator()

            state = wallet_persistence.load_state()
            if state is None:
                self._producer_id = get_local_producer_id()
                print(f"[WALLET] Cold start (no hay estado previo). producer={self._producer_id.hex()[:16]}...")
                self._persist_state()
                return

            self.wallet_id = state['wallet_id']
            producer_id_bytes = bytes.fromhex(state['producer_id'])
            set_local_producer_id(producer_id_bytes)
            self._producer_id = producer_id_bytes

            self.balance.air = Decimal(state['air'])
            self.balance.pulse = Decimal(state['pulse'])
            self.balance.glow = Decimal(state['glow'])
            self.balance.klein = Decimal(state['klein'])
            self.balance.root = Decimal(state['root'])
            self.balance.link = Decimal(state['link'])
            self.balance.karma = Decimal(state['karma'])
            self.balance.sovereignty_index = Decimal(state['sovereignty_index'])

            for k, v in (state.get('statistics') or {}).items():
                try:
                    if k in self.statistics and isinstance(self.statistics[k], Decimal):
                        self.statistics[k] = Decimal(str(v))
                    else:
                        self.statistics[k] = v
                except Exception:
                    pass

            self._hlc_seq = int(state['last_seq'])
            self._hlc_last_event_hash = bytes.fromhex(state['last_event_hash'])
            self._hlc_last_line_hash = bytes.fromhex(state['last_line_hash'])

            if state.get('hlc_l') and state.get('hlc_l') > 0:
                self._node_hlc.restore(int(state['hlc_l']), int(state['hlc_c']))

            chain = self._validator._chain(producer_id_bytes)
            chain.restore(self._hlc_seq, self._hlc_last_event_hash)

            # CRÍTICO: rehidratar seen_event_ids desde DB para preservar INV-3.
            # Sin esto, después de un restart un atacante podría reusar event_ids
            # antiguos con payloads diferentes y pasarían silenciosamente.
            try:
                event_id_pairs = wallet_persistence.load_event_ids(producer_id_bytes.hex())
                for ev_id_hex, ev_hash_hex in event_id_pairs:
                    chain.seen_event_ids[bytes.fromhex(ev_id_hex)] = bytes.fromhex(ev_hash_hex)
                print(f"[WALLET] Restaurados {len(event_id_pairs)} event_ids para INV-3.")
            except Exception as e:
                print(f"[WALLET] WARN: no se pudieron restaurar event_ids ({e}). INV-3 podría debilitarse.")

            # Spec §A2: backfill de MAC para eventos legacy persistidos antes de
            # que la columna `mac` existiera. Recomputa canonical_bytes desde las
            # columnas y verifica que el event_hash almacenado coincida — si no,
            # el row está corrupto/tampered y se reporta sin backfill.
            try:
                if self._validator and self._validator.session_key:
                    bf = wallet_persistence.backfill_legacy_macs(self._validator.session_key)
                    if bf['backfilled'] > 0:
                        print(f"[WALLET] §A2 backfill MAC: {bf['backfilled']} eventos legacy autenticados.")
                    if bf['tampered'] > 0:
                        print(f"[WALLET] ⚠ §A2 ALERTA TAMPER: {bf['tampered']} rows con event_hash inválido. seqs={bf['tampered_seqs']}")
            except Exception as e:
                print(f"[WALLET] WARN: backfill MAC falló ({e}). Eventos legacy seguirán con mac=NULL.")

            print(f"[WALLET] Hidratado desde DB: AIR={float(self.balance.air):.2f}, "
                  f"seq={self._hlc_seq}, eventos previos OK")

            try:
                from server.persistence import wallet_inventory_persistence
                wallet_inventory_persistence.ensure_tables()
                items = wallet_inventory_persistence.load_items_for_wallet(self.wallet_id)
                for it in items:
                    self.inventory[it['item_id']] = InventoryItem(
                        item_id=it['item_id'],
                        name=it['name'],
                        mantra_key=it['mantra_key'],
                        category=it['category'],
                        value_air=Decimal(str(it['value_air'])),
                        frequencies=list(it['frequencies']),
                        crystallized=bool(it['crystallized']),
                        akashic_hash=it['akashic_hash'] or '',
                        metadata=it.get('metadata') or {},
                        acquired_at=float(it['acquired_at']),
                    )
                print(f"[WALLET] Inventario hidratado: {len(items)} items")
            except Exception as e:
                print(f"[WALLET] WARN: inventario no hidratado ({e})")

    def _persist_inventory_item(self, item: 'InventoryItem'):
        """Guarda/actualiza un item del inventario en DB. No-op si DB no activa."""
        if not self._persistence_enabled:
            return
        try:
            from server.persistence import wallet_inventory_persistence
            wallet_inventory_persistence.upsert_item(
                wallet_id=self.wallet_id,
                item_id=item.item_id,
                name=item.name,
                mantra_key=item.mantra_key,
                category=item.category,
                value_air=float(item.value_air),
                frequencies=list(item.frequencies),
                crystallized=bool(item.crystallized),
                akashic_hash=item.akashic_hash or '',
                metadata=item.metadata or {},
                acquired_at=float(item.acquired_at),
            )
        except Exception as e:
            print(f"[WALLET] WARN: persist inventory item {item.item_id} falló: {e}")

    def _persist_state(self):
        """Guarda estado completo del wallet (balances + cadena HLC) en DB.
        Thread-safe via _chain_lock."""
        if not self._persistence_enabled or self._wallet_persistence is None:
            return
        with self._chain_lock:
            self._persist_state_unlocked()

    def _persist_state_unlocked(self):
        """Versión sin lock — solo llamar desde dentro de _chain_lock."""
        if not self._persistence_enabled or self._wallet_persistence is None:
            return
        balances = {
            'air': str(self.balance.air),
            'pulse': str(self.balance.pulse),
            'glow': str(self.balance.glow),
            'klein': str(self.balance.klein),
            'root': str(self.balance.root),
            'link': str(self.balance.link),
            'karma': str(self.balance.karma),
            'sovereignty_index': str(self.balance.sovereignty_index),
        }
        statistics = {k: (str(v) if isinstance(v, Decimal) else v)
                     for k, v in self.statistics.items()}
        hlc_state = self._node_hlc.state() if self._node_hlc else {'L': 0, 'C': 0}
        self._wallet_persistence.save_state(
            wallet_id=self.wallet_id,
            producer_id_hex=self._producer_id.hex(),
            balances=balances,
            statistics=statistics,
            last_seq=self._hlc_seq,
            last_event_hash_hex=self._hlc_last_event_hash.hex(),
            last_line_hash_hex=self._hlc_last_line_hash.hex(),
            hlc_l=hlc_state['L'],
            hlc_c=hlc_state['C'],
        )

    def record_hlc_event(self, kind: str, payload: Dict, tx_meta: Dict) -> Dict:
        """
        Registra un evento en la cadena HLC v0.4 + persistencia.

        Thread-safe: serializa a través de `self._chain_lock` para evitar
        races en `_hlc_seq`, `_hlc_last_event_hash`, `_hlc_last_line_hash`
        y en el ProducerChain del validator.

        kind: tipo lógico (ej: "wallet.tour_reward", "wallet.transfer")
        payload: dict serializable con datos económicos del evento
        tx_meta: {tx_type, currency, amount, from_address, to_address, metadata}

        Aplica todas las invariantes del HLC v0.4:
          INV-1: seq estrictamente creciente
          INV-2: prev_core_hash encadenado
          INV-3: event_id único (en memoria + restaurado de DB)
          INV-4: line_hash de integridad del log

        Devuelve: {ok, event_hash, seq, hlc, alarm}
        """
        if not self._persistence_enabled:
            return {'ok': False, 'reason': 'persistence_disabled'}

        from aeth3r_core.hlc import (
            make_event, event_to_db_row, line_hash as compute_line_hash,
            compute_mac
        )
        import json as _json

        with self._chain_lock:
            new_seq = self._hlc_seq + 1
            hlc = self._node_hlc.generate()

            try:
                payload_bytes = _json.dumps(payload, sort_keys=True,
                                            separators=(',', ':'),
                                            default=str).encode()
            except Exception:
                payload_bytes = str(payload).encode()

            ev = make_event(
                producer_id=self._producer_id,
                kind=kind,
                payload=payload_bytes,
                seq=new_seq,
                hlc=hlc,
                prev_core_hash=self._hlc_last_event_hash,
            )

            # Spec §A2: computar MAC HMAC-SHA256 con session_key del validator.
            mac_bytes = None
            if self._validator.session_key is not None:
                mac_bytes = compute_mac(ev, self._validator.session_key)

            result = self._validator.accept_event(ev, mac=mac_bytes)
            if not result['ok']:
                return {
                    'ok': False,
                    'reason': result['reason'],
                    'alarm': result.get('alarm'),
                }

            ev_hash = result['event_hash']
            past_gap_mark = result.get('past_gap_mark', False)
            new_line_hash = compute_line_hash(self._hlc_last_line_hash, ev_hash)

            row = event_to_db_row(ev, ev_hash, new_line_hash,
                                  mac=mac_bytes,
                                  past_gap_mark=past_gap_mark)
            try:
                self._wallet_persistence.append_transaction(row, tx_meta)
            except Exception as e:
                # CRÍTICO: revertir el estado del validator si DB falla,
                # para que un reintento posterior pueda reusar el mismo seq.
                chain = self._validator._chain(ev.producer_id)
                chain.last_seq = self._hlc_seq  # restaurar al seq previo
                chain.last_hash = self._hlc_last_event_hash
                chain.seen_event_ids.pop(ev.event_id, None)
                return {'ok': False, 'reason': f'db_error: {e}'}

            # Solo mutamos el estado del wallet tras commit exitoso del DB
            self._hlc_seq = new_seq
            self._hlc_last_event_hash = ev_hash
            self._hlc_last_line_hash = new_line_hash

            # Spec §2: checkpoint atómico cada 1024 eventos. No bloquea
            # la transacción del cliente si falla — el checkpoint es metadata
            # de aceleración del replay, no de aceptación.
            checkpoint_meta = None
            try:
                if new_seq > 0 and new_seq % 1024 == 0:
                    checkpoint_meta = self._wallet_persistence.write_checkpoint()
            except Exception:
                checkpoint_meta = None

            return {
                'ok': True,
                'event_hash': ev_hash.hex(),
                'line_hash': new_line_hash.hex(),
                'seq': new_seq,
                'hlc': {'timestamp': hlc.timestamp, 'counter': hlc.counter},
                'alarm': result.get('alarm'),
                'past_gap_mark': past_gap_mark,
                'checkpoint': checkpoint_meta,
            }

    def chain_status(self) -> Dict:
        """Estado de la cadena HLC del wallet (sin tocar DB)."""
        return {
            'persistence_enabled': self._persistence_enabled,
            'producer_id': self._producer_id.hex()[:32] + '...' if self._producer_id else None,
            'last_seq': self._hlc_seq,
            'last_event_hash': self._hlc_last_event_hash.hex(),
            'last_line_hash': self._hlc_last_line_hash.hex(),
            'hlc_state': self._node_hlc.state() if self._node_hlc else None,
        }
    
    def _generate_wallet_id(self) -> str:
        """Genera ID único basado en PHI y tiempo"""
        seed = f"{time.time()}{random.random()}{PHI}"
        return hashlib.sha256(seed.encode()).hexdigest()
    
    def _init_hypernav_dimensions(self):
        """Inicializa nodos de navegación ontológica"""
        dimensions = [
            ("HOME", "material", (0, 0, 0)),
            ("AKASHIC", "memoria", (PHI, 0, 0)),
            ("DATAKAI", "soberania", (0, PHI, 0)),
            ("GENESIS", "creacion", (0, 0, PHI)),
            ("ONEIRIKOS", "sueno", (PHI, PHI, 0)),
            ("LAZARUS", "resurreccion", (0, PHI, PHI)),
            ("SONOVOX", "vibracion", (PHI, 0, PHI)),
            ("VEIL", "velo_invertido", (PHI, PHI, PHI))
        ]
        
        for node_id, dim, coords in dimensions:
            node = HypernavNode(
                node_id=node_id,
                dimension=dim,
                coordinates=tuple(float(c) for c in coords)
            )
            if len(self.hypernav_nodes) > 0:
                prev_id = list(self.hypernav_nodes.keys())[-1]
                node.connections.append(prev_id)
                self.hypernav_nodes[prev_id].connections.append(node_id)
            
            self.hypernav_nodes[node_id] = node
        
        self.current_node = "HOME"
        self.explored_dimensions.add("HOME")
    
    def link_datakai(self, datakai_instance):
        """Vincula con el sistema DATAKAI para ingresos por soberanía"""
        self.datakai_link = datakai_instance
        print("[WALLET] Vinculado a DATAKAI - Ingresos por soberanía activados")
    
    def link_akashic(self, akashic_instance):
        """Vincula con Akashic Memory para inventario fonémico"""
        self.akashic_link = akashic_instance
        print("[WALLET] Vinculado a Akashic Memory - Inventario fonémico activado")
    
    def link_economy(self, economy_instance):
        """Vincula con el sistema económico fractal"""
        self.economy_link = economy_instance
        print("[WALLET] Vinculado a Economía Fractal")
    
    def process_datakai_reward(self, contract_data: Dict) -> Dict:
        """Procesa recompensa de DATAKAI por protección de datos"""
        air_amount = Decimal(str(contract_data.get('compensacion_valor', 0)))
        if air_amount <= 0:
            return {'success': False, 'error': 'No hay compensación'}
        
        self.balance.air += air_amount
        self.balance.sovereignty_index += Decimal('0.01')
        self.statistics['total_air_earned'] += air_amount
        self.statistics['total_sovereignty_income'] += air_amount
        self.statistics['contracts_honored'] += 1
        self.statistics['data_protected'] += 1
        
        tx = WalletTransaction(
            id=hashlib.sha256(f"{time.time()}{air_amount}".encode()).hexdigest()[:16],
            tx_type=TransactionType.DATAKAI_REWARD,
            currency='AIR',
            amount=air_amount,
            from_address='DATAKAI',
            to_address=self.wallet_id,
            mantra_sello=contract_data.get('sello_fonemico', ''),
            bloch_geometry=contract_data.get('bloch_geometry', {})
        )
        self.transactions.append(tx)
        
        self._check_klein_spillover()
        
        return {
            'success': True,
            'air_earned': float(air_amount),
            'new_balance': float(self.balance.air),
            'sovereignty_index': float(self.balance.sovereignty_index),
            'tx_id': tx.id
        }
    
    def consume_pulse(self, amount: Decimal, purpose: str) -> Dict:
        """Consume PULSE para operaciones"""
        if self.balance.pulse < amount:
            return {'success': False, 'error': 'Pulso insuficiente'}
        
        self.balance.pulse -= amount
        self.statistics['total_pulse_consumed'] += amount
        
        tx = WalletTransaction(
            id=hashlib.sha256(f"{time.time()}{purpose}".encode()).hexdigest()[:16],
            tx_type=TransactionType.PULSE_CONSUMPTION,
            currency='PULSE',
            amount=amount,
            from_address=self.wallet_id,
            to_address='SYSTEM',
            metadata={'purpose': purpose}
        )
        self.transactions.append(tx)
        
        return {
            'success': True,
            'pulse_consumed': float(amount),
            'remaining_pulse': float(self.balance.pulse),
            'purpose': purpose
        }
    
    def _check_klein_spillover(self):
        """Aplica derrame de Klein si el balance excede el umbral"""
        if self.balance.air > KLEIN_THRESHOLD:
            excess = self.balance.air - KLEIN_THRESHOLD
            spillover = excess * KLEIN_RATE
            
            self.balance.air -= spillover
            self.balance.klein += spillover
            self.statistics['total_klein_redistributed'] += spillover
            
            tx = WalletTransaction(
                id=hashlib.sha256(f"klein_{time.time()}".encode()).hexdigest()[:16],
                tx_type=TransactionType.KLEIN_SPILLOVER,
                currency='KLEIN',
                amount=spillover,
                from_address=self.wallet_id,
                to_address='COMMON_FUND',
                metadata={'threshold': float(KLEIN_THRESHOLD), 'rate': float(KLEIN_RATE)}
            )
            self.transactions.append(tx)
    
    def convert_currency(self, from_currency: str, to_currency: str, amount: Decimal) -> Dict:
        """Convierte entre divisas usando escalas PHI"""
        from_curr = self.CURRENCIES.get(from_currency.upper())
        to_curr = self.CURRENCIES.get(to_currency.upper())
        
        if not from_curr or not to_curr:
            return {'success': False, 'error': 'Divisa no reconocida'}
        
        from_balance = getattr(self.balance, from_currency.lower(), Decimal('0'))
        if from_balance < amount:
            return {'success': False, 'error': f'Balance insuficiente de {from_currency}'}
        
        conversion_rate = from_curr.phi_scale / to_curr.phi_scale
        converted_amount = amount * conversion_rate
        
        setattr(self.balance, from_currency.lower(), from_balance - amount)
        current_to = getattr(self.balance, to_currency.lower(), Decimal('0'))
        setattr(self.balance, to_currency.lower(), current_to + converted_amount)
        
        tx = WalletTransaction(
            id=hashlib.sha256(f"conv_{time.time()}".encode()).hexdigest()[:16],
            tx_type=TransactionType.CONVERSION,
            currency=f"{from_currency}→{to_currency}",
            amount=amount,
            from_address=self.wallet_id,
            to_address=self.wallet_id,
            metadata={
                'from_currency': from_currency,
                'to_currency': to_currency,
                'rate': float(conversion_rate),
                'received': float(converted_amount)
            }
        )
        self.transactions.append(tx)
        
        return {
            'success': True,
            'from': from_currency,
            'to': to_currency,
            'amount_sent': float(amount),
            'amount_received': float(converted_amount),
            'rate': float(conversion_rate)
        }
    
    def add_to_inventory(self, item_name: str, category: str, 
                        value_air: Decimal, frequencies: List[float] = None,
                        metadata: Dict = None) -> Dict:
        """Añade item al inventario con índice fonémico (Akashic).

        Serializado por `_chain_lock` (RLock) para evitar races con
        consume_pulse y otras mutaciones del wallet entre threads."""
        with self._chain_lock:
            return self._add_to_inventory_unlocked(
                item_name, category, value_air, frequencies, metadata)

    def _add_to_inventory_unlocked(self, item_name: str, category: str,
                                   value_air: Decimal, frequencies: List[float] = None,
                                   metadata: Dict = None) -> Dict:
        pulse_cost = Decimal('0.5')
        pulse_result = self.consume_pulse(pulse_cost, f"add_inventory:{item_name}")
        if not pulse_result['success']:
            return pulse_result
        
        mantra_key = self._generate_item_mantra(item_name, category)
        item_id = hashlib.sha256(f"{item_name}{time.time()}".encode()).hexdigest()[:12]
        
        akashic_hash = ""
        if self.akashic_link:
            try:
                result = self.akashic_link.sembrar(
                    mantra_key,
                    {
                        'item_name': item_name,
                        'category': category,
                        'value_air': float(value_air),
                        'owner': self.wallet_id[:8]
                    },
                    base='PHI'
                )
                akashic_hash = result.get('hash', '')
            except Exception:
                pass
        
        item = InventoryItem(
            item_id=item_id,
            name=item_name,
            mantra_key=mantra_key,
            category=category,
            value_air=value_air,
            frequencies=frequencies or [432.0, 528.0],
            akashic_hash=akashic_hash,
            metadata=metadata or {}
        )
        
        self.inventory[item_id] = item
        self._persist_inventory_item(item)
        
        tx = WalletTransaction(
            id=hashlib.sha256(f"inv_{item_id}".encode()).hexdigest()[:16],
            tx_type=TransactionType.AKASHIC_STORAGE,
            currency='INVENTORY',
            amount=value_air,
            from_address='ACQUISITION',
            to_address=self.wallet_id,
            metadata={'item_id': item_id, 'mantra': mantra_key}
        )
        self.transactions.append(tx)
        
        return {
            'success': True,
            'item_id': item_id,
            'mantra_key': mantra_key,
            'akashic_hash': akashic_hash,
            'category': category
        }
    
    def _generate_item_mantra(self, name: str, category: str) -> str:
        """Genera mantra fonémico para item"""
        seed = f"{name}{category}".lower()
        phonemes = {
            'a': 'a', 'e': 'e', 'i': 'i', 'o': 'o', 'u': 'u',
            'b': 'b', 'c': 'k', 'd': 't', 'f': 'p', 'g': 'g',
            'h': '', 'j': 'y', 'k': 'k', 'l': 'l', 'm': 'm',
            'n': 'ng', 'p': 'p', 'q': 'k', 'r': 'r', 's': 's',
            't': 't', 'v': 'b', 'w': 'u', 'x': 'ks', 'y': 'i', 'z': 's'
        }
        
        mantra = ""
        for char in seed[:8]:
            if char in phonemes:
                mantra += phonemes[char]
        
        while len(mantra) < 5:
            mantra += 'a'
        
        return mantra[:10]
    
    def crystallize_item(self, item_id: str) -> Dict:
        """Cristaliza item en Akashic Memory (permanente).

        Serializado por `_chain_lock` (RLock) para hacer atómico el
        check-and-set de `crystallized` + balance + persistencia, evitando
        doble cristalización por requests concurrentes."""
        with self._chain_lock:
            item = self.inventory.get(item_id)
            if not item:
                return {'success': False, 'error': 'Item no encontrado'}

            if item.crystallized:
                return {'success': False, 'error': 'Item ya cristalizado'}

            glow_cost = item.value_air / PHI
            if self.balance.glow < glow_cost:
                if self.balance.air >= glow_cost:
                    conv_result = self.convert_currency('AIR', 'GLOW', glow_cost)
                    if not conv_result['success']:
                        return {'success': False, 'error': 'No hay suficiente GLOW ni AIR para cristalizar'}
                else:
                    return {'success': False, 'error': 'GLOW insuficiente para cristalizar'}

            self.balance.glow -= glow_cost
            item.crystallized = True
            self.statistics['items_crystallized'] += 1
            self._persist_inventory_item(item)

            if self.akashic_link:
                try:
                    self.akashic_link.crystallize(item.mantra_key)
                except Exception:
                    pass

            return {
                'success': True,
                'item_id': item_id,
                'mantra': item.mantra_key,
                'glow_spent': float(glow_cost),
                'message': 'Item cristalizado en memoria eterna'
            }
    
    def hypernav_travel(self, destination: str) -> Dict:
        """Viaja a una dimensión del HYPERNAV"""
        dest_node = self.hypernav_nodes.get(destination.upper())
        if not dest_node:
            return {'success': False, 'error': 'Dimensión no encontrada'}
        
        current = self.hypernav_nodes.get(self.current_node)
        if destination.upper() not in current.connections and self.current_node != destination.upper():
            return {'success': False, 'error': 'Dimensión no conectada desde posición actual'}
        
        pulse_result = self.consume_pulse(dest_node.entry_cost_pulse, f"travel:{destination}")
        if not pulse_result['success']:
            return pulse_result
        
        is_new_exploration = destination.upper() not in self.explored_dimensions
        self.current_node = destination.upper()
        
        if is_new_exploration:
            self.explored_dimensions.add(destination.upper())
            self.statistics['dimensions_explored'] += 1
            self.balance.glow += dest_node.discovery_reward_glow
        
        tx = WalletTransaction(
            id=hashlib.sha256(f"nav_{destination}_{time.time()}".encode()).hexdigest()[:16],
            tx_type=TransactionType.HYPERNAV_TRAVEL,
            currency='PULSE',
            amount=dest_node.entry_cost_pulse,
            from_address=current.node_id if current else 'ORIGIN',
            to_address=destination.upper(),
            metadata={
                'dimension': dest_node.dimension,
                'coordinates': dest_node.coordinates,
                'new_discovery': is_new_exploration
            }
        )
        self.transactions.append(tx)
        
        return {
            'success': True,
            'current_dimension': destination.upper(),
            'dimension_name': dest_node.dimension,
            'coordinates': dest_node.coordinates,
            'connections': dest_node.connections,
            'new_discovery': is_new_exploration,
            'glow_reward': float(dest_node.discovery_reward_glow) if is_new_exploration else 0
        }
    
    def get_hypernav_map(self) -> Dict:
        """Obtiene mapa de navegación"""
        return {
            'current_node': self.current_node,
            'explored': list(self.explored_dimensions),
            'nodes': {
                node_id: {
                    'dimension': node.dimension,
                    'coordinates': node.coordinates,
                    'connections': node.connections,
                    'explored': node_id in self.explored_dimensions,
                    'entry_cost': float(node.entry_cost_pulse)
                }
                for node_id, node in self.hypernav_nodes.items()
            }
        }
    
    def tick(self) -> Dict:
        """Pulso del wallet - decaimiento y regeneración"""
        if self.balance.pulse < Decimal('100.0'):
            regeneration = (Decimal('100.0') - self.balance.pulse) * Decimal('0.01')
            self.balance.pulse += regeneration
        
        if self.balance.klein > Decimal('0'):
            redistribution = self.balance.klein * Decimal('0.01')
            self.balance.air += redistribution
            self.balance.klein -= redistribution
        
        if self.balance.air > Decimal('0'):
            passive_glow = self.balance.air * Decimal('0.0001')
            self.balance.glow += passive_glow
        
        self._check_klein_spillover()
        
        return self.get_status()
    
    def get_status(self) -> Dict:
        """Estado completo del wallet"""
        return {
            'wallet_id': self.wallet_id[:16] + '...',
            'mode': self.mode.value,
            'balances': {
                'air': float(self.balance.air),
                'pulse': float(self.balance.pulse),
                'glow': float(self.balance.glow),
                'klein': float(self.balance.klein),
                'root': float(self.balance.root),
                'link': float(self.balance.link),
                'karma': float(self.balance.karma),
                'sovereignty_index': float(self.balance.sovereignty_index)
            },
            'total_value_air': float(self.balance.total_value_in_air()),
            'inventory_count': len(self.inventory),
            'crystallized_items': sum(1 for i in self.inventory.values() if i.crystallized),
            'transactions_count': len(self.transactions),
            'hypernav': {
                'current_node': self.current_node,
                'explored_dimensions': len(self.explored_dimensions)
            },
            'statistics': {k: float(v) if isinstance(v, Decimal) else v 
                         for k, v in self.statistics.items()},
            'integrations': {
                'datakai': self.datakai_link is not None,
                'akashic': self.akashic_link is not None,
                'economy': self.economy_link is not None
            }
        }
    
    def get_transactions(self, limit: int = 20) -> List[Dict]:
        """Obtiene últimas transacciones"""
        return [
            {
                'id': tx.id,
                'type': tx.tx_type.value,
                'currency': tx.currency,
                'amount': float(tx.amount),
                'from': tx.from_address[:12] + '...' if len(tx.from_address) > 12 else tx.from_address,
                'to': tx.to_address[:12] + '...' if len(tx.to_address) > 12 else tx.to_address,
                'timestamp': tx.timestamp,
                'mantra': tx.mantra_sello,
                'metadata': tx.metadata
            }
            for tx in self.transactions[-limit:]
        ]
    
    def get_inventory(self) -> List[Dict]:
        """Obtiene inventario completo"""
        return [
            {
                'item_id': item.item_id,
                'name': item.name,
                'mantra': item.mantra_key,
                'category': item.category,
                'value_air': float(item.value_air),
                'crystallized': item.crystallized,
                'frequencies': item.frequencies
            }
            for item in self.inventory.values()
        ]


_global_wallet = None

def get_global_wallet() -> FractalWallet:
    """
    Obtiene la instancia global del wallet.

    En el primer acceso intenta hidratar desde PostgreSQL (vía wallet_persistence)
    para que los balances + cadena HLC sobrevivan reinicios del servidor.
    Si falla la hidratación (DB no disponible o tablas no creadas), arranca limpio.
    """
    global _global_wallet
    if _global_wallet is None:
        _global_wallet = FractalWallet()
        try:
            _global_wallet.hydrate_from_persistence()
        except Exception as e:
            print(f"[WALLET] No se pudo hidratar desde PostgreSQL ({e}). Iniciando limpio.")
    return _global_wallet


def reset_global_wallet():
    """Forzar recarga del wallet (testing/debug)."""
    global _global_wallet
    _global_wallet = None


def link_wallet_to_datakai(datakai_instance):
    """Vincula wallet global a DATAKAI"""
    wallet = get_global_wallet()
    wallet.link_datakai(datakai_instance)
    return wallet


def link_wallet_to_akashic(akashic_instance):
    """Vincula wallet global a Akashic Memory"""
    wallet = get_global_wallet()
    wallet.link_akashic(akashic_instance)
    return wallet
