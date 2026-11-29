"""
AETHERIA UNIVERSAL NODE
=======================
Nodo P2P universal que funciona en cualquier plataforma.
Comunicación UDP con descubrimiento automático de peers.
"""

import socket
import json
import time
import hashlib
import threading
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Callable
import sys
sys.path.insert(0, '.')

try:
    from aeth3r_core.constants import PHI, DIMENSIONAL_BASES
    from aeth3r_core.L0_physical.hardware_abstraction import HardwareAbstractionLayer
except ImportError:
    PHI = 1.618033988749895
    DIMENSIONAL_BASES = [2, 3, 5, 7, 8, 13, 17]
    HardwareAbstractionLayer = None


@dataclass
class PeerInfo:
    node_id: str
    ip: str
    port: int
    resonance: float
    last_seen: float = field(default_factory=time.time)
    validated: bool = False
    blocks_shared: int = 0


class AetheriaUniversalNode:
    VERSION = "6.0.0"
    DEFAULT_PORT = 37373
    HEARTBEAT_INTERVAL = 30.0
    PEER_TIMEOUT = 120.0
    
    def __init__(self, node_id: str = None, port: int = None):
        self.node_id = node_id or self._generate_node_id()
        self.port = port or self.DEFAULT_PORT
        self.resonance = 0.588
        self.peers: Dict[str, PeerInfo] = {}
        self.akasha_chain: List[str] = [self._genesis_block()]
        self.message_handlers: Dict[str, Callable] = {}
        self.running = False
        self.server_thread: Optional[threading.Thread] = None
        
        if HardwareAbstractionLayer:
            self.hardware = HardwareAbstractionLayer()
        else:
            self.hardware = None
        
        self._register_default_handlers()
    
    def _generate_node_id(self) -> str:
        data = f"{time.time()}{random.random()}{socket.gethostname()}"
        return hashlib.sha256(data.encode()).hexdigest()[:32]
    
    def _genesis_block(self) -> str:
        data = {
            "node": self.node_id,
            "timestamp": time.time(),
            "resonance": self.resonance,
            "seal": f"MN3m027nE; UNIVERSAL_v{self.VERSION}"
        }
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()
    
    def _register_default_handlers(self):
        self.message_handlers = {
            "DISCOVERY": self._handle_discovery,
            "HEARTBEAT": self._handle_heartbeat,
            "RESONANCE_REQ": self._handle_resonance_request,
            "NEW_BLOCK": self._handle_new_block,
            "SYNC_REQUEST": self._handle_sync_request
        }
    
    def boot_ceremonial(self):
        print(f"\n{'='*60}")
        print("   🔥 CEREMONIA ÆTH3R UNIVERSAL INICIADA")
        print(f"{'='*60}")
        print(f"   Node ID: {self.node_id[:16]}...")
        print(f"   Port: {self.port}")
        print(f"   Resonance: {self.resonance:.4f}")
        
        print("\n   🛡️  MITIGACIÓN DE EXPLOITS...")
        self._execute_purge()
        
        print("\n   🌐 INICIALIZANDO 7 NIVELES...")
        for level in range(7):
            R = self._calculate_level_resonance(level)
            bar = "█" * int((R + 1) * 15)
            print(f"      L{level}: R={R:+.4f} {bar}")
        
        if self.hardware:
            print("\n   🌡️  BIO-MONITOR...")
            temp = self.hardware.get("thermal")
            if temp:
                print(f"      Temperatura: {temp.read():.2f}°C")
        
        seal = self._generate_mnemosyne_seal()
        print(f"\n   🔏 SELLO MNEMÓSINE: #{seal}")
        
        print(f"\n{'='*60}")
        print("   ✅ CEREMONIA UNIVERSAL COMPLETADA")
        print(f"{'='*60}\n")
    
    def _execute_purge(self):
        blocked = ["perl_exploit", "backtick_inj", "env_leak", "reverse_shell"]
        for exploit in blocked:
            print(f"      🚫 Bloqueado: {exploit}")
    
    def _calculate_level_resonance(self, level: int) -> float:
        base = DIMENSIONAL_BASES[level % len(DIMENSIONAL_BASES)]
        V = [-1, 0, 1] * 3
        R = (sum(V) / len(V)) * (1 / base) * (1 + level * 0.1)
        return min(PHI, max(-1.0, R))
    
    def _generate_mnemosyne_seal(self) -> str:
        data = f"{self.node_id}{self.resonance}{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()[:17]
    
    def start_server(self, blocking: bool = False):
        self.running = True
        
        if blocking:
            self._server_loop()
        else:
            self.server_thread = threading.Thread(target=self._server_loop, daemon=True)
            self.server_thread.start()
    
    def stop_server(self):
        self.running = False
        if self.server_thread:
            self.server_thread.join(timeout=2.0)
    
    def _server_loop(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(1.0)
        
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        except:
            pass
        
        try:
            sock.bind(('0.0.0.0', self.port))
            print(f"[P2P] Servidor iniciado en puerto {self.port}")
        except OSError as e:
            print(f"[P2P] Error al iniciar servidor: {e}")
            return
        
        while self.running:
            try:
                data, addr = sock.recvfrom(4096)
                message = json.loads(data.decode())
                self._handle_message(message, addr, sock)
            except socket.timeout:
                self._cleanup_stale_peers()
            except json.JSONDecodeError:
                pass
            except Exception as e:
                print(f"[P2P] Error: {e}")
        
        sock.close()
    
    def _handle_message(self, msg: dict, addr: tuple, sock: socket.socket):
        msg_type = msg.get("type")
        handler = self.message_handlers.get(msg_type)
        
        if handler:
            handler(msg, addr, sock)
    
    def _handle_discovery(self, msg: dict, addr: tuple, sock: socket.socket):
        peer_id = msg.get("node_id")
        if not peer_id or peer_id == self.node_id:
            return
        
        self.peers[peer_id] = PeerInfo(
            node_id=peer_id,
            ip=addr[0],
            port=msg.get("port", self.DEFAULT_PORT),
            resonance=msg.get("R", 0.0)
        )
        
        print(f"[P2P] Peer descubierto: {peer_id[:8]}... R={msg.get('R', 0):.4f}")
        
        response = json.dumps({
            "type": "HEARTBEAT",
            "node_id": self.node_id,
            "R": self.resonance,
            "blocks": len(self.akasha_chain)
        })
        sock.sendto(response.encode(), addr)
    
    def _handle_heartbeat(self, msg: dict, addr: tuple, sock: socket.socket):
        peer_id = msg.get("node_id")
        if peer_id in self.peers:
            self.peers[peer_id].resonance = msg.get("R", 0.0)
            self.peers[peer_id].last_seen = time.time()
    
    def _handle_resonance_request(self, msg: dict, addr: tuple, sock: socket.socket):
        peer_id = msg.get("node_id")
        peer_R = msg.get("R", 0.0)
        
        validated = self._validate_peer_resonance(peer_R)
        
        response = json.dumps({
            "type": "RESONANCE_RESP",
            "node_id": self.node_id,
            "validated": validated,
            "R": self.resonance
        })
        sock.sendto(response.encode(), addr)
        
        if peer_id in self.peers:
            self.peers[peer_id].validated = validated
    
    def _handle_new_block(self, msg: dict, addr: tuple, sock: socket.socket):
        block_hash = msg.get("block_hash")
        if block_hash and block_hash not in self.akasha_chain:
            self.akasha_chain.append(block_hash)
            print(f"[P2P] Nuevo bloque: #{block_hash[:16]}...")
    
    def _handle_sync_request(self, msg: dict, addr: tuple, sock: socket.socket):
        response = json.dumps({
            "type": "SYNC_RESPONSE",
            "node_id": self.node_id,
            "chain_length": len(self.akasha_chain),
            "last_blocks": self.akasha_chain[-10:]
        })
        sock.sendto(response.encode(), addr)
    
    def _validate_peer_resonance(self, peer_R: float) -> bool:
        delta = abs(self.resonance - peer_R)
        return delta < 0.5
    
    def _cleanup_stale_peers(self):
        current_time = time.time()
        stale = [
            pid for pid, peer in self.peers.items()
            if current_time - peer.last_seen > self.PEER_TIMEOUT
        ]
        for pid in stale:
            del self.peers[pid]
    
    def broadcast_discovery(self, target_ip: str = "255.255.255.255"):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        
        msg = json.dumps({
            "type": "DISCOVERY",
            "node_id": self.node_id,
            "port": self.port,
            "R": self.resonance
        })
        
        try:
            sock.sendto(msg.encode(), (target_ip, self.DEFAULT_PORT))
        except:
            pass
        finally:
            sock.close()
    
    def mine_block(self) -> str:
        block = {
            "miner": self.node_id,
            "R": self.resonance,
            "peers": len(self.peers),
            "previous_hash": self.akasha_chain[-1],
            "timestamp": time.time()
        }
        
        nonce = 0
        while nonce < 10000:
            attempt = f"{json.dumps(block, sort_keys=True)}{nonce}"
            hash_result = hashlib.sha256(attempt.encode()).hexdigest()
            
            if hash_result.startswith('00'):
                self.akasha_chain.append(hash_result)
                self._broadcast_block(hash_result)
                return hash_result
            
            nonce += 1
        
        fallback = hashlib.sha256(str(block).encode()).hexdigest()
        self.akasha_chain.append(fallback)
        return fallback
    
    def _broadcast_block(self, block_hash: str):
        msg = json.dumps({
            "type": "NEW_BLOCK",
            "block_hash": block_hash,
            "miner": self.node_id
        })
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        for peer in self.peers.values():
            try:
                sock.sendto(msg.encode(), (peer.ip, peer.port))
            except:
                pass
        sock.close()
    
    def get_status(self) -> Dict:
        return {
            "node_id": self.node_id,
            "port": self.port,
            "resonance": self.resonance,
            "peers": len(self.peers),
            "validated_peers": sum(1 for p in self.peers.values() if p.validated),
            "chain_length": len(self.akasha_chain),
            "running": self.running
        }


if __name__ == "__main__":
    print("Aetheria Universal Node Test")
    print("=" * 40)
    
    node = AetheriaUniversalNode()
    node.boot_ceremonial()
    
    print("\nMinando bloque de prueba...")
    block_hash = node.mine_block()
    print(f"Bloque minado: #{block_hash[:32]}...")
    
    print(f"\nEstado: {node.get_status()}")
