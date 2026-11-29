"""
DEVICE MAPPER - Introspección del Hardware Físico
==================================================
Lee controladores, buses y sectores del dispositivo desde el kernel,
mapeando elementos físicos: procesador, GPU, núcleos, RAM, disco.

Construye la MEMORIA FUNDACIONAL del dispositivo.
"""

import os
import platform
import hashlib
import time
import json
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Tuple
from pathlib import Path

@dataclass
class CPUInfo:
    model: str = "Unknown"
    cores: int = 1
    threads: int = 1
    frequency_mhz: float = 0.0
    architecture: str = "x86_64"
    cache_l1: int = 0
    cache_l2: int = 0
    cache_l3: int = 0

@dataclass
class MemoryInfo:
    total_mb: int = 0
    available_mb: int = 0
    used_mb: int = 0
    swap_total_mb: int = 0
    swap_used_mb: int = 0

@dataclass
class StorageDevice:
    name: str = ""
    mount_point: str = ""
    total_gb: float = 0.0
    used_gb: float = 0.0
    filesystem: str = "unknown"

@dataclass
class GPUInfo:
    name: str = "Unknown"
    memory_mb: int = 0
    driver: str = "unknown"
    cuda_available: bool = False

@dataclass
class NetworkInterface:
    name: str = ""
    mac: str = ""
    ipv4: str = ""
    ipv6: str = ""
    is_up: bool = False

@dataclass 
class DeviceIdentity:
    """Identidad única del dispositivo - Memoria Fundacional"""
    hostname: str = ""
    platform: str = ""
    platform_version: str = ""
    machine: str = ""
    processor: str = ""
    boot_time: float = 0.0
    identity_hash: str = ""
    
    cpu: CPUInfo = field(default_factory=CPUInfo)
    memory: MemoryInfo = field(default_factory=MemoryInfo)
    storage: List[StorageDevice] = field(default_factory=list)
    gpu: GPUInfo = field(default_factory=GPUInfo)
    networks: List[NetworkInterface] = field(default_factory=list)
    
    mapped_at: str = ""
    signature: str = ""


class DeviceMapper:
    """
    Introspección completa del hardware físico.
    Genera la identidad fundacional del dispositivo.
    """
    
    def __init__(self):
        self.identity: Optional[DeviceIdentity] = None
        self.topology_grid: Dict[str, any] = {}
        print("[L0] DeviceMapper: Introspección de hardware inicializada")
    
    def _read_proc_file(self, path: str) -> str:
        """Lee archivos del sistema /proc o /sys"""
        try:
            with open(path, 'r') as f:
                return f.read().strip()
        except:
            return ""
    
    def _parse_cpuinfo(self) -> CPUInfo:
        """Lee información del CPU desde /proc/cpuinfo"""
        info = CPUInfo()
        info.architecture = platform.machine()
        
        try:
            cpuinfo = self._read_proc_file('/proc/cpuinfo')
            if cpuinfo:
                lines = cpuinfo.split('\n')
                cores_set = set()
                
                for line in lines:
                    if ':' in line:
                        key, val = line.split(':', 1)
                        key = key.strip().lower()
                        val = val.strip()
                        
                        if 'model name' in key:
                            info.model = val
                        elif key == 'cpu cores':
                            info.cores = int(val)
                        elif key == 'siblings':
                            info.threads = int(val)
                        elif 'cpu mhz' in key:
                            info.frequency_mhz = float(val)
                        elif key == 'processor':
                            cores_set.add(val)
                        elif 'cache size' in key:
                            cache_kb = int(val.split()[0])
                            info.cache_l3 = cache_kb
                
                if not info.cores:
                    info.cores = len(cores_set)
                if not info.threads:
                    info.threads = len(cores_set)
        except Exception as e:
            info.model = platform.processor() or "Unknown"
            info.cores = os.cpu_count() or 1
            info.threads = info.cores
        
        return info
    
    def _parse_meminfo(self) -> MemoryInfo:
        """Lee información de memoria desde /proc/meminfo"""
        info = MemoryInfo()
        
        try:
            meminfo = self._read_proc_file('/proc/meminfo')
            if meminfo:
                for line in meminfo.split('\n'):
                    if ':' in line:
                        key, val = line.split(':', 1)
                        key = key.strip()
                        kb = int(val.strip().split()[0])
                        mb = kb // 1024
                        
                        if key == 'MemTotal':
                            info.total_mb = mb
                        elif key == 'MemAvailable':
                            info.available_mb = mb
                        elif key == 'SwapTotal':
                            info.swap_total_mb = mb
                        elif key == 'SwapFree':
                            info.swap_used_mb = info.swap_total_mb - mb
                
                info.used_mb = info.total_mb - info.available_mb
        except:
            pass
        
        return info
    
    def _scan_storage(self) -> List[StorageDevice]:
        """Escanea dispositivos de almacenamiento montados"""
        devices = []
        
        try:
            mounts = self._read_proc_file('/proc/mounts')
            if mounts:
                for line in mounts.split('\n'):
                    parts = line.split()
                    if len(parts) >= 3:
                        device, mount, fs = parts[0], parts[1], parts[2]
                        
                        if device.startswith('/dev/') and mount not in ['/boot', '/boot/efi']:
                            try:
                                statvfs = os.statvfs(mount)
                                total_gb = (statvfs.f_blocks * statvfs.f_frsize) / (1024**3)
                                used_gb = ((statvfs.f_blocks - statvfs.f_bfree) * statvfs.f_frsize) / (1024**3)
                                
                                if total_gb > 0.1:
                                    devices.append(StorageDevice(
                                        name=device,
                                        mount_point=mount,
                                        total_gb=round(total_gb, 2),
                                        used_gb=round(used_gb, 2),
                                        filesystem=fs
                                    ))
                            except:
                                pass
        except:
            pass
        
        return devices
    
    def _detect_gpu(self) -> GPUInfo:
        """Detecta información de GPU"""
        info = GPUInfo()
        
        lspci = self._read_proc_file('/proc/driver/nvidia/version')
        if lspci:
            info.driver = "nvidia"
            info.cuda_available = True
        
        for path in Path('/sys/class/drm/').glob('card*/device/'):
            vendor_path = path / 'vendor'
            if vendor_path.exists():
                vendor = self._read_proc_file(str(vendor_path))
                if '0x10de' in vendor:
                    info.name = "NVIDIA GPU"
                elif '0x1002' in vendor:
                    info.name = "AMD GPU"
                elif '0x8086' in vendor:
                    info.name = "Intel GPU"
                break
        
        return info
    
    def _scan_networks(self) -> List[NetworkInterface]:
        """Escanea interfaces de red"""
        interfaces = []
        
        try:
            net_path = Path('/sys/class/net/')
            for iface_path in net_path.iterdir():
                if iface_path.name != 'lo':
                    iface = NetworkInterface(name=iface_path.name)
                    
                    addr_path = iface_path / 'address'
                    if addr_path.exists():
                        iface.mac = self._read_proc_file(str(addr_path))
                    
                    operstate = iface_path / 'operstate'
                    if operstate.exists():
                        iface.is_up = self._read_proc_file(str(operstate)) == 'up'
                    
                    interfaces.append(iface)
        except:
            pass
        
        return interfaces
    
    def _generate_identity_hash(self, identity: DeviceIdentity) -> str:
        """Genera un hash único de la identidad del dispositivo"""
        seed = f"{identity.hostname}:{identity.platform}:{identity.cpu.model}:{identity.memory.total_mb}"
        return hashlib.sha256(seed.encode()).hexdigest()[:16]
    
    def _generate_signature(self, identity: DeviceIdentity) -> str:
        """Genera firma simbólica del dispositivo (glifo)"""
        hash_val = int(identity.identity_hash[:8], 16)
        glyph_base = 0xE000 + (hash_val % 6400)
        return chr(glyph_base)
    
    def map_device(self) -> DeviceIdentity:
        """
        Realiza el mapeo completo del dispositivo.
        Construye la Memoria Fundacional.
        """
        identity = DeviceIdentity()
        
        identity.hostname = platform.node()
        identity.platform = platform.system()
        identity.platform_version = platform.version()
        identity.machine = platform.machine()
        identity.processor = platform.processor()
        
        identity.cpu = self._parse_cpuinfo()
        identity.memory = self._parse_meminfo()
        identity.storage = self._scan_storage()
        identity.gpu = self._detect_gpu()
        identity.networks = self._scan_networks()
        
        identity.mapped_at = time.strftime("%Y-%m-%d %H:%M:%S")
        identity.identity_hash = self._generate_identity_hash(identity)
        identity.signature = self._generate_signature(identity)
        
        self.identity = identity
        self._build_topology_grid()
        
        return identity
    
    def _build_topology_grid(self):
        """
        Construye la rejilla topológica fundacional.
        Mapea hardware a geometría simbólica.
        """
        if not self.identity:
            return
        
        self.topology_grid = {
            'cpu_cylinders': [],
            'memory_cubes': [],
            'storage_spheres': [],
            'network_triangles': [],
            'gpu_circles': []
        }
        
        for i in range(self.identity.cpu.cores):
            self.topology_grid['cpu_cylinders'].append({
                'id': f"CORE_{i}",
                'geometry': 'CYLINDER',
                'capacity': self.identity.cpu.frequency_mhz,
                'state': 'ACTIVE',
                'position': (i * 10, 0, 0)
            })
        
        if self.identity.memory.total_mb > 0:
            blocks = min(8, max(1, self.identity.memory.total_mb // 1024))
            for i in range(blocks):
                self.topology_grid['memory_cubes'].append({
                    'id': f"RAM_BLOCK_{i}",
                    'geometry': 'CUBE',
                    'capacity_mb': self.identity.memory.total_mb // blocks,
                    'state': 'ALLOCATED' if i < (blocks * self.identity.memory.used_mb // self.identity.memory.total_mb) else 'FREE',
                    'position': (i * 10, 10, 0)
                })
        
        for i, storage in enumerate(self.identity.storage):
            self.topology_grid['storage_spheres'].append({
                'id': f"DISK_{i}",
                'geometry': 'SPHERE',
                'capacity_gb': storage.total_gb,
                'used_gb': storage.used_gb,
                'mount': storage.mount_point,
                'position': (i * 15, 20, 0)
            })
        
        for i, net in enumerate(self.identity.networks):
            self.topology_grid['network_triangles'].append({
                'id': f"NET_{net.name}",
                'geometry': 'TRIANGLE',
                'mac': net.mac,
                'active': net.is_up,
                'position': (i * 10, 30, 0)
            })
    
    def get_topology_summary(self) -> Dict:
        """Retorna resumen de la topología para visualización"""
        if not self.identity:
            self.map_device()
        
        return {
            'identity_hash': self.identity.identity_hash,
            'signature_glyph': self.identity.signature,
            'cpu': {
                'model': self.identity.cpu.model,
                'cores': self.identity.cpu.cores,
                'threads': self.identity.cpu.threads
            },
            'memory_mb': self.identity.memory.total_mb,
            'storage_count': len(self.identity.storage),
            'total_storage_gb': sum(s.total_gb for s in self.identity.storage),
            'gpu': self.identity.gpu.name,
            'network_interfaces': len(self.identity.networks),
            'topology_elements': sum(len(v) for v in self.topology_grid.values())
        }
    
    def export_identity(self, path: str = "data/device_identity.json"):
        """Exporta la identidad del dispositivo a JSON"""
        if not self.identity:
            self.map_device()
        
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            'hostname': self.identity.hostname,
            'platform': self.identity.platform,
            'identity_hash': self.identity.identity_hash,
            'signature': self.identity.signature,
            'mapped_at': self.identity.mapped_at,
            'cpu': asdict(self.identity.cpu),
            'memory': asdict(self.identity.memory),
            'storage': [asdict(s) for s in self.identity.storage],
            'gpu': asdict(self.identity.gpu),
            'networks': [asdict(n) for n in self.identity.networks],
            'topology_grid': self.topology_grid
        }
        
        with open(path, 'w') as f:
            json.dump(data, f, indent=2)
        
        return path


if __name__ == "__main__":
    print("\n🔍 DEVICE MAPPER - Introspección del Hardware")
    print("=" * 50)
    
    mapper = DeviceMapper()
    identity = mapper.map_device()
    
    print(f"\n📊 IDENTIDAD FUNDACIONAL")
    print(f"   Host: {identity.hostname}")
    print(f"   Platform: {identity.platform} {identity.machine}")
    print(f"   Hash: {identity.identity_hash}")
    print(f"   Glifo: {identity.signature}")
    
    print(f"\n💻 CPU")
    print(f"   Modelo: {identity.cpu.model}")
    print(f"   Núcleos: {identity.cpu.cores} ({identity.cpu.threads} threads)")
    print(f"   Frecuencia: {identity.cpu.frequency_mhz:.0f} MHz")
    
    print(f"\n🧠 MEMORIA")
    print(f"   Total: {identity.memory.total_mb} MB")
    print(f"   Usado: {identity.memory.used_mb} MB")
    print(f"   Disponible: {identity.memory.available_mb} MB")
    
    print(f"\n💾 ALMACENAMIENTO")
    for s in identity.storage:
        print(f"   {s.mount_point}: {s.used_gb:.1f}/{s.total_gb:.1f} GB ({s.filesystem})")
    
    print(f"\n🌐 RED")
    for n in identity.networks:
        print(f"   {n.name}: {'UP' if n.is_up else 'DOWN'} ({n.mac})")
    
    print(f"\n📐 TOPOLOGÍA MAPEADA")
    for key, items in mapper.topology_grid.items():
        print(f"   {key}: {len(items)} elementos")
    
    path = mapper.export_identity()
    print(f"\n✅ Identidad exportada a: {path}")
