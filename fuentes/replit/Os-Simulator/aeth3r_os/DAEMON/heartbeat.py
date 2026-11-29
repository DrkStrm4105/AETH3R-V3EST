"""
HeartbeatDaemon - Latido del Sistema Æth3R-OS
Proceso de fondo que mantiene vivo el sistema y ejecuta el Minado por Homeostasis
"""
import threading
import time

class HeartbeatDaemon:
    """
    Daemon que ejecuta el heartbeat del sistema.
    En cada latido:
    1. Incrementa el tick
    2. Verifica homeostasis
    3. Intenta minado de Ænérgy si hay equilibrio
    4. Aplica quema térmica si hay estrés excesivo
    """
    
    def __init__(self, system=None):
        self.system = system
        self.running = False
        self.tick = 0
        self.interval = 60  # segundos entre latidos
        self._thread = None
        self.last_mining_result = None
        self.total_pulses_generated = 0.0
        
    def start(self):
        """Iniciar el daemon"""
        if not self.running:
            self.running = True
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()
            print("❤️ HeartbeatDaemon iniciado - Economía Termodinámica ACTIVA")
            
    def stop(self):
        """Detener el daemon"""
        self.running = False
        if self._thread:
            self._thread.join(timeout=2)
        print("💔 HeartbeatDaemon detenido")
            
    def _run(self):
        """Loop principal del daemon"""
        while self.running:
            self.tick += 1
            self._pulse()
            time.sleep(self.interval)
            
    def _pulse(self):
        """
        Ejecutar un pulso del sistema.
        Este es el corazón de la Economía Termodinámica.
        """
        pulse_log = f"❤️ Tick {self.tick:04d}"
        
        if self.system:
            # Actualizar tick en el contexto
            if hasattr(self.system, 'context'):
                self.system.context.tick = self.tick
                
            # Intentar minado por homeostasis
            mining_result = self._attempt_mining()
            if mining_result and mining_result.get('mined'):
                pulse_log += f" | 💰 +Æ{mining_result['pulse_amount']:.2f}"
                self.total_pulses_generated += mining_result['pulse_amount']
            
            # Verificar y aplicar quema térmica
            burn_result = self._check_thermal_burn()
            if burn_result and burn_result.get('burned'):
                pulse_log += f" | 🔥 -Æ{burn_result['amount']:.2f}"
        
        print(pulse_log)
    
    def _attempt_mining(self):
        """Intentar minado de Ænérgy"""
        if not self.system:
            return None
            
        if not hasattr(self.system, 'crypto'):
            return None
            
        # Obtener estado actual del sistema
        state = 'Ø'  # Estado por defecto
        resonance = 0.0
        entropy = 0.0
        silence_count = 0
        
        if hasattr(self.system, 'context'):
            state = getattr(self.system.context, 'state', 'Ø')
            resonance = getattr(self.system.context, 'resonance', 0.0)
            entropy = getattr(self.system.context, 'entropy', 0.0)
        
        if hasattr(self.system, 'physics'):
            entropy = getattr(self.system.physics, 'entropy', entropy)
        
        # Intentar minar
        result = self.system.crypto.mine_pulse(
            state=state,
            resonance=resonance,
            entropy=entropy,
            silence_count=silence_count
        )
        
        self.last_mining_result = result
        return result
    
    def _check_thermal_burn(self):
        """Verificar y aplicar quema térmica si es necesario"""
        if not self.system:
            return None
            
        if not hasattr(self.system, 'crypto'):
            return None
        
        stress = self.system.crypto.stress_level
        return self.system.crypto.thermal_burn(stress)
    
    def force_pulse(self):
        """Forzar un pulso manual (para testing)"""
        self.tick += 1
        self._pulse()
        return self.get_status()
            
    def get_status(self):
        """Obtener estado completo del daemon"""
        status = {
            'running': self.running,
            'tick': self.tick,
            'interval': self.interval,
            'total_pulses_generated': self.total_pulses_generated
        }
        
        # Agregar info de la última operación de minado
        if self.last_mining_result:
            status['last_mining'] = self.last_mining_result
        
        # Agregar info económica si está disponible
        if self.system and hasattr(self.system, 'crypto'):
            wallet = self.system.crypto.get_wallet()
            status['wallet'] = wallet
            status['aenergy_balance'] = wallet['balance']
            status['stress_level'] = wallet['stress']
        
        return status
