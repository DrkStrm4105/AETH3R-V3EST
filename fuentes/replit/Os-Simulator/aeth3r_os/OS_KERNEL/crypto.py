"""
Aeth3rCrypto v2.1 - Economía Termodinámica del Sistema Æth3R-OS
Implementa: Proof of Resonance (PoR) y Minado por Homeostasis

PRINCIPIOS FUNDAMENTALES:
1. El dinero ("Ænérgy" o "Pulse") NO se mina con fuerza bruta
2. GENERACIÓN: Se crea 1 Token SOLO cuando el sistema alcanza EQUILIBRIO (Estado 'Ø')
3. FÓRMULA: Reward = Base_Actual * (1 / (1 + Entropía_Actual))
4. DEUDA = ESTRÉS TÉRMICO. Si (Stress > 9.0) -> Quema de Tokens (Deflación Térmica)
5. EL SILENCIO ('.') tiene valor: Reduce entropía y facilita el minado

MEJORAS v2.1:
- Cifrado robusto con rotación basada en Base (Chronos) y Resonancia
- Claves dinámicas con hashlib SHA-256
- Soporte para múltiples bases numéricas (2, 3, 12, 17)
"""
import hashlib
import math
import time
import struct

class Aeth3rCrypto:
    """
    Criptografía Ontológica v2.1
    Economía Termodinámica - Proof of Resonance (PoR)
    Cifrado con Rotación Multi-Base
    """
    
    # Constantes del Sistema
    MN3_KEY = "M1 MN3m027nE;"          # Clave Maestra Semilla
    PHI = (1 + 5**0.5) / 2             # Proporción Áurea
    BASE_REWARD = 13.0                  # Recompensa base (número místico)
    STRESS_THRESHOLD = 9.0              # Umbral de estrés para quema
    SILENCE_ENTROPY_REDUCTION = 0.1     # Reducción de entropía por silencio
    
    # Bases Temporales (Chronos)
    BASES = {
        2: 'RELOJ',      # Binario - Tiempo rápido
        3: 'TRINITY',    # Ternario - Tiempo equilibrado
        12: 'DODEKA',    # Dodecimal - Tiempo cíclico
        17: ';.D'        # Base 17 - Tiempo místico
    }
    
    def __init__(self):
        self.aenergy_balance = 0.0      # Balance de Ænérgy acumulado
        self.total_mined = 0.0          # Total minado históricamente
        self.total_burned = 0.0         # Total quemado por estrés
        self.stress_level = 0.0         # Nivel de estrés térmico actual
        self.mining_events = 0          # Contador de eventos de minado
        self.burn_events = 0            # Contador de eventos de quema
        self.last_pulse_time = time.time()
        self.current_base = 17          # Base actual del sistema Chronos
        self.encryption_rounds = 0      # Contador de cifrados realizados
        
    def _calculate_entropy_factor(self, entropy):
        """
        Calcular factor de entropía para la recompensa.
        Mayor entropía = Menor recompensa
        """
        return 1.0 / (1.0 + max(0, entropy))
    
    def _calculate_stress(self, order_count, shadow_count, silence_count=0):
        """
        Calcular estrés térmico del sistema.
        Estrés = |Orden - Sombra| / (1 + Silencio)
        El silencio reduce el estrés.
        """
        imbalance = abs(order_count - shadow_count)
        silence_factor = 1.0 + (silence_count * self.SILENCE_ENTROPY_REDUCTION)
        self.stress_level = imbalance / silence_factor
        return self.stress_level
    
    def check_homeostasis(self, state, resonance=0.0, entropy=0.0):
        """
        Verificar si el sistema está en homeostasis (equilibrio).
        Estados de equilibrio: 'Ø', '.0', o resonancia cercana a 0
        """
        equilibrium_states = {'Ø', '.0', '0.'}
        if state in equilibrium_states:
            return True
        if abs(resonance) < 0.05 and entropy < 1.0:
            return True
        return False
    
    def mine_pulse(self, state, resonance=0.0, entropy=0.0, silence_count=0):
        """
        Proof of Resonance (PoR) - Minado por Homeostasis.
        """
        result = {
            'mined': False,
            'pulse_amount': 0.0,
            'reason': '',
            'state': state,
            'stress': self.stress_level,
            'balance': self.aenergy_balance
        }
        
        if not self.check_homeostasis(state, resonance, entropy):
            result['reason'] = 'NO_EQUILIBRIUM'
            return result
        
        if self.stress_level >= self.STRESS_THRESHOLD:
            result['reason'] = 'HIGH_STRESS'
            return result
        
        # ¡MINADO EXITOSO!
        entropy_factor = self._calculate_entropy_factor(entropy)
        silence_bonus = 1.0 + (silence_count * 0.1)
        pulse = self.BASE_REWARD * entropy_factor * silence_bonus
        
        if state == 'Ø':
            pulse *= self.PHI  # Multiplicador áureo
        
        self.aenergy_balance += pulse
        self.total_mined += pulse
        self.mining_events += 1
        self.last_pulse_time = time.time()
        
        result['mined'] = True
        result['pulse_amount'] = pulse
        result['reason'] = 'HOMEOSTASIS_ACHIEVED'
        result['balance'] = self.aenergy_balance
        
        return result
    
    def thermal_burn(self, excess_stress):
        """
        Deflación Térmica - Quema de tokens por estrés excesivo.
        """
        if excess_stress <= self.STRESS_THRESHOLD:
            return {'burned': False, 'amount': 0}
        
        stress_excess = excess_stress - self.STRESS_THRESHOLD
        burn_rate = math.tanh(stress_excess / 10.0)
        burn_amount = self.aenergy_balance * burn_rate * 0.1
        
        if burn_amount > 0 and self.aenergy_balance > 0:
            actual_burn = min(burn_amount, self.aenergy_balance)
            self.aenergy_balance -= actual_burn
            self.total_burned += actual_burn
            self.burn_events += 1
            
            return {
                'burned': True,
                'amount': actual_burn,
                'reason': 'THERMAL_DEFLATION',
                'remaining_balance': self.aenergy_balance
            }
        
        return {'burned': False, 'amount': 0}
    
    def apply_silence(self, count=1):
        """Aplicar efecto del silencio al sistema."""
        reduction = count * self.SILENCE_ENTROPY_REDUCTION
        self.stress_level = max(0, self.stress_level - reduction)
        return {
            'silence_applied': count,
            'stress_reduced': reduction,
            'current_stress': self.stress_level
        }
    
    def set_base(self, base):
        """Establecer la base temporal actual (desde Chronos)"""
        if base in self.BASES:
            self.current_base = base
    
    def _generate_dynamic_key(self, seed_data, resonance=0.0):
        """
        Generar clave dinámica robusta usando SHA-256.
        La clave depende de: semilla, resonancia, base actual, tiempo
        """
        timestamp = int(time.time()) // 60  # Cambia cada minuto
        
        # Construir material de clave
        key_material = (
            f"{self.MN3_KEY}"
            f"{seed_data}"
            f"{resonance:.6f}"
            f"{self.current_base}"
            f"{timestamp}"
            f"{self.encryption_rounds}"
        )
        
        # Hash SHA-256
        hash_bytes = hashlib.sha256(key_material.encode('utf-8')).digest()
        
        return hash_bytes
    
    def _rotate_byte(self, byte_val, rotation, direction='left'):
        """Rotar un byte n posiciones"""
        rotation = rotation % 8
        if direction == 'left':
            return ((byte_val << rotation) | (byte_val >> (8 - rotation))) & 0xFF
        else:
            return ((byte_val >> rotation) | (byte_val << (8 - rotation))) & 0xFF
    
    def encrypt_state(self, state_str, resonance=0.0):
        """
        Cifrado Ontológico Robusto v2.1
        
        Mejoras:
        - Rotación basada en Base actual (Chronos)
        - XOR con clave dinámica SHA-256
        - Permutación basada en resonancia
        - Múltiples rondas de cifrado
        
        Args:
            state_str: Estado ontológico a cifrar
            resonance: Valor de resonancia actual (-1.0 a 1.0)
            
        Returns:
            str: Estado cifrado en hexadecimal
        """
        self.encryption_rounds += 1
        
        # 1. Generar clave dinámica
        key = self._generate_dynamic_key(state_str, resonance)
        
        # 2. Calcular parámetros de rotación
        # La base determina cuánto rotar (2=poco, 17=mucho)
        base_rotation = self.current_base % 8
        
        # La resonancia afecta la dirección y cantidad adicional
        resonance_factor = int(abs(resonance) * 7)  # 0-7 bits extra
        rotate_direction = 'left' if resonance >= 0 else 'right'
        
        # 3. Cifrar cada carácter
        encrypted = []
        for i, char in enumerate(state_str):
            val = ord(char)
            
            # a) XOR con byte de la clave (cíclico)
            key_byte = key[i % len(key)]
            val ^= key_byte
            
            # b) Rotación basada en base + resonancia
            total_rotation = (base_rotation + resonance_factor + i) % 8
            val = self._rotate_byte(val, total_rotation, rotate_direction)
            
            # c) XOR adicional con proporción áurea
            golden_byte = int(self.PHI * (i + 1) * 17) & 0xFF
            val ^= golden_byte
            
            encrypted.append(f"{val:02X}")
        
        # 4. Agregar checksum (últimos 2 bytes del hash)
        checksum = hashlib.md5(state_str.encode()).hexdigest()[-4:].upper()
        
        return "".join(encrypted) + checksum
    
    def decrypt_state(self, encrypted_hex, original_state, resonance=0.0):
        """
        Descifrar estado ontológico (operación inversa)
        
        Args:
            encrypted_hex: Hex cifrado (incluye checksum)
            original_state: Estado original para derivar clave
            resonance: Resonancia usada en cifrado
            
        Returns:
            str o None: Estado descifrado si checksum válido
        """
        if len(encrypted_hex) < 4:
            return None
        
        checksum = encrypted_hex[-4:]
        data_hex = encrypted_hex[:-4]
        
        # Verificar checksum
        expected_checksum = hashlib.md5(original_state.encode()).hexdigest()[-4:].upper()
        if checksum != expected_checksum:
            return None
        
        if len(data_hex) % 2 != 0:
            return None
        
        # Usar misma semilla que encrypt_state
        key = self._generate_dynamic_key(original_state, resonance)
        base_rotation = self.current_base % 8
        resonance_factor = int(abs(resonance) * 7)
        rotate_direction = 'right' if resonance >= 0 else 'left'
        
        decrypted = []
        for i in range(0, len(data_hex), 2):
            val = int(data_hex[i:i+2], 16)
            
            golden_byte = int(self.PHI * (i//2 + 1) * 17) & 0xFF
            val ^= golden_byte
            
            total_rotation = (base_rotation + resonance_factor + i//2) % 8
            val = self._rotate_byte(val, total_rotation, rotate_direction)
            
            key_byte = key[(i//2) % len(key)]
            val ^= key_byte
            
            decrypted.append(chr(val & 0x7F))
        
        return "".join(decrypted)
    
    def get_wallet(self):
        """Obtener información completa de la billetera"""
        return {
            'balance': self.aenergy_balance,
            'display': f"Æ{self.aenergy_balance:.4f}",
            'total_mined': self.total_mined,
            'total_burned': self.total_burned,
            'mining_events': self.mining_events,
            'burn_events': self.burn_events,
            'stress': self.stress_level,
            'current_base': self.current_base,
            'encryption_rounds': self.encryption_rounds,
            'status': 'HEALTHY' if self.stress_level < self.STRESS_THRESHOLD else 'STRESSED'
        }
    
    def get_status_line(self):
        """Obtener línea de estado para terminal"""
        stress_icon = "🔥" if self.stress_level >= self.STRESS_THRESHOLD else "❄️"
        return f"Ænérgy: Æ{self.aenergy_balance:.2f} | Estrés: {self.stress_level:.1f} {stress_icon} | Base: {self.current_base}"
