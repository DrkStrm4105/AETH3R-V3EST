"""
HARDWARE ABSTRACTION LAYER (HAL)
================================
Driver universal que funciona en cualquier plataforma.
Detecta hardware real o usa simulación transparente.
"""

import time
import random
import platform
from dataclasses import dataclass, field
from typing import Dict, Callable, Optional, Any, List
import sys
sys.path.insert(0, '.')

try:
    from aeth3r_core.constants import PHI
except ImportError:
    PHI = 1.618033988749895


@dataclass
class HardwareDriver:
    name: str
    is_real: bool = False
    read_func: Optional[Callable] = None
    write_func: Optional[Callable] = None
    last_value: Any = None
    access_count: int = 0
    
    def read(self) -> Any:
        self.access_count += 1
        if self.is_real and self.read_func:
            self.last_value = self.read_func()
        else:
            self.last_value = self._simulate_read()
        return self.last_value
    
    def write(self, value: Any) -> bool:
        self.access_count += 1
        self.last_value = value
        if self.is_real and self.write_func:
            return self.write_func(value)
        return self._simulate_write(value)
    
    def _simulate_read(self) -> Any:
        if self.name == "thermal":
            return 36.6 + random.gauss(0, 1.5)
        elif self.name == "resonance_grid":
            return [[random.uniform(-1, PHI) for _ in range(8)] for _ in range(8)]
        elif self.name == "entropy_source":
            return [random.random() for _ in range(64)]
        elif self.name == "quantum_register":
            return [random.choice([-1, 0, 1]) for _ in range(16)]
        return random.random()
    
    def _simulate_write(self, value: Any) -> bool:
        return True


class HardwareAbstractionLayer:
    def __init__(self):
        self.drivers: Dict[str, HardwareDriver] = {}
        self.platform_info = self._detect_platform()
        self.hardware_available = False
        self._initialize_default_drivers()
    
    def _detect_platform(self) -> Dict[str, str]:
        return {
            "system": platform.system(),
            "machine": platform.machine(),
            "processor": platform.processor() or "unknown",
            "python": platform.python_version(),
            "node": platform.node()
        }
    
    def _initialize_default_drivers(self):
        gpio_available = self._try_gpio()
        
        default_drivers = [
            "thermal", "resonance_grid", "entropy_source",
            "quantum_register", "led_matrix", "buzzer",
            "memory_sensor", "network_probe"
        ]
        
        for driver_name in default_drivers:
            self.register_driver(driver_name)
    
    def _try_gpio(self) -> bool:
        try:
            import RPi.GPIO as GPIO
            self.hardware_available = True
            return True
        except ImportError:
            return False
    
    def register_driver(self, name: str, 
                       read_func: Callable = None,
                       write_func: Callable = None) -> HardwareDriver:
        is_real = read_func is not None or write_func is not None
        driver = HardwareDriver(
            name=name,
            is_real=is_real,
            read_func=read_func,
            write_func=write_func
        )
        self.drivers[name] = driver
        return driver
    
    def get(self, name: str) -> Optional[HardwareDriver]:
        return self.drivers.get(name)
    
    def read_all(self) -> Dict[str, Any]:
        return {name: driver.read() for name, driver in self.drivers.items()}
    
    def get_status(self) -> Dict:
        return {
            "platform": self.platform_info,
            "hardware_available": self.hardware_available,
            "drivers": {
                name: {
                    "is_real": d.is_real,
                    "access_count": d.access_count,
                    "last_value_type": type(d.last_value).__name__
                }
                for name, d in self.drivers.items()
            }
        }


class UniversalSensorSimulator:
    def __init__(self, hal: HardwareAbstractionLayer):
        self.hal = hal
        self.simulation_time = 0.0
    
    def tick(self, dt: float = 0.1):
        self.simulation_time += dt
    
    def get_thermal_reading(self) -> float:
        driver = self.hal.get("thermal")
        if driver:
            return driver.read()
        return 36.6 + random.gauss(0, 0.5)
    
    def get_entropy_pool(self) -> List[float]:
        driver = self.hal.get("entropy_source")
        if driver:
            return driver.read()
        return [random.random() for _ in range(64)]
    
    def get_resonance_matrix(self) -> List[List[float]]:
        driver = self.hal.get("resonance_grid")
        if driver:
            return driver.read()
        return [[random.uniform(-1, PHI) for _ in range(8)] for _ in range(8)]
    
    def calculate_system_coherence(self) -> float:
        matrix = self.get_resonance_matrix()
        flat = [v for row in matrix for v in row]
        mean = sum(flat) / len(flat)
        variance = sum((x - mean) ** 2 for x in flat) / len(flat)
        
        coherence = 1.0 / (1.0 + variance)
        return coherence


if __name__ == "__main__":
    print("Hardware Abstraction Layer Test")
    print("=" * 40)
    
    hal = HardwareAbstractionLayer()
    print(f"Platform: {hal.platform_info['system']} {hal.platform_info['machine']}")
    print(f"Hardware Available: {hal.hardware_available}")
    
    print("\nDriver Status:")
    for name, driver in hal.drivers.items():
        mode = "REAL" if driver.is_real else "SIMULATED"
        print(f"  {name}: {mode}")
    
    print("\nReading sensors...")
    simulator = UniversalSensorSimulator(hal)
    print(f"  Thermal: {simulator.get_thermal_reading():.2f}°C")
    print(f"  Coherence: {simulator.calculate_system_coherence():.4f}")
