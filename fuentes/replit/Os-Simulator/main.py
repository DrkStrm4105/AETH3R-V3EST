import time
import math
import random
import sys
import json
import os
import hashlib
import struct
import threading
import logging
from decimal import Decimal, getcontext
from flask import Flask, jsonify, request

# --- CONFIGURACIÓN UNIVERSAL ---
try:
    import mpmath as mp
    import sympy as sp
    from mido import Message, MidiFile, MidiTrack
    FULL_MATH = True
except ImportError:
    FULL_MATH = False

getcontext().prec = 28
if FULL_MATH: mp.mp.dps = 50

GOLDEN_ANGLE = 137.50776405
PHI = (1 + math.sqrt(5)) / 2
MAX_AIR_SUPPLY = Decimal('367.0')
KLEIN_LIMIT = Decimal('100.0')

log = logging.getLogger('werkzeug'); log.setLevel(logging.ERROR)

# ==========================================
# 1. HARDWARE & MATH SANCTUM
# ==========================================
try: import psutil
except: pass

class HardwareSymbiosis:
    def sentir(self):
        try: return {"cpu": psutil.cpu_percent(interval=0.05), "ram": psutil.virtual_memory().percent}
        except: return {"cpu": 10.0, "ram": 20.0}

class MathSanctum:
    @staticmethod
    def clav_eskl4(num, base_irracional, length=10):
        if not FULL_MATH: return [1,0,1,1,0]
        try:
            digits = []
            frac = mp.mpf(num)
            b = mp.mpf(base_irracional)
            for _ in range(length):
                int_part = mp.floor(frac)
                digits.append(int(int_part))
                frac = (frac - int_part) * b
            return digits
        except: return [0]*length

    @staticmethod
    def get_primes_gate(n):
        if not FULL_MATH: return [2,3]
        try: return sp.primefactors(sp.ntheory.factor_.radical(int(n)))
        except: return [2]

# ==========================================
# 2. REALITY ENGINE (SVG + MEREDITH MIDI)
# ==========================================
class RealityEngine:
    @staticmethod
    def generar_svg(seed, type="mandala", mod_n=5, k=2, state="ALIVE"):
        filename = f"nyx_{seed}.svg"
        try:
            svg = ['<svg width="600" height="600" xmlns="http://www.w3.org/2000/svg" style="background:#050505">']
            if type == "star":
                cx, cy, r = 300, 300, 250
                points = []
                for i in range(mod_n):
                    angle = (i * 2 * math.pi) / mod_n - (math.pi/2)
                    points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))

                # V/L/C Labels
                svg.append(f'<text x="{points[0][0]}" y="{points[0][1]-10}" fill="#AAA" font-size="10">V1</text>')

                path_d = "M "
                curr = 0
                for _ in range(mod_n * k + 1):
                    px, py = points[curr % mod_n]
                    path_d += f"{px:.1f},{py:.1f} L "
                    curr += k
                path_d = path_d[:-3]
                svg.append(f'<path d="{path_d}" stroke="#00F0FF" stroke-width="2" fill="none" opacity="0.8"/>')

            elif state == "EUTANASIA":
                svg.append('<circle cx="300" cy="300" r="15" fill="#FFD700"/>')
                svg.append('<text x="300" y="350" fill="#666" text-anchor="middle">SEMILLA FINAL (E-PROTOCOL)</text>')

            else: # Mandala Phyllotaxis
                val = int(hashlib.sha256(seed.encode()).hexdigest()[:8], 16)
                svg.append('<circle cx="300" cy="300" r="290" stroke="#222" fill="none"/>')
                for n in range(1, 367):
                    r = 12 * math.sqrt(n); theta = math.radians(n * GOLDEN_ANGLE)
                    x = 300 + r * math.cos(theta); y = 300 + r * math.sin(theta)
                    bit = (val >> (n % 32)) & 1
                    fill = "#00F0FF" if bit else "#FF0055"
                    op = "0.6" if state == "ALIVE" else "0.1"
                    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3+(n%4)}" fill="{fill}" opacity="{op}"/>')

            svg.append('</svg>')
            with open(filename, "w") as f: f.write("\n".join(svg))
            return filename
        except: return None

    @staticmethod
    def generar_midi_meredith(seed, mod_n=5, k=1, digits=[]):
        filename = f"nyx_{seed}.mid"
        if not FULL_MATH: return "No MIDI Libs"
        try:
            mid = MidiFile()
            track = MidiTrack(); mid.tracks.append(track)

            # Meredith Masks logic: Use digits as bursts
            # If digit=0 -> Silence (Rest)
            # If digit>0 -> Burst of notes based on prime factors

            base_note = 60
            for d in digits:
                if d == 0:
                    track.append(Message('note_off', note=base_note, velocity=0, time=240))
                else:
                    # Burst
                    for i in range(d):
                        note = base_note + (i * k) % 12
                        track.append(Message('note_on', note=note, velocity=80, time=0))
                        track.append(Message('note_off', note=note, velocity=80, time=60))

            mid.save(filename)
            return filename
        except: return None

# ==========================================
# 3. KERNEL (GINI POLAR + AKE ÉTICO)
# ==========================================
class AetherKernel:
    def __init__(self):
        self.hard = HardwareSymbiosis()
        self.garden = {}
        self.total_air = Decimal('0.0')
        self.comunal = Decimal('0.0')
        self.history = []
        self.state = "ALIVE"
        self.mode = "DREAM"

    def calcular_idt(self):
        if not self.history: return 0.0
        c = {}; l = len(self.history)
        for h in self.history: c[h] = c.get(h,0)+1
        ent = sum(-(v/l)*math.log2(v/l) for v in c.values())
        return ent / math.log2(4) if l>0 else 0

    def calcular_gini_polar(self):
        # Gini sobre Riqueza (Garden Cons + Air)
        w = sorted([float(v['cons']) for v in self.garden.values()] + [float(self.total_air)])
        n = len(w)
        if n == 0: return 0.0
        num = sum((i+1)*x for i,x in enumerate(w))
        den = n*sum(w)
        gini = (2*num/den - (n+1)/n) if den>0 else 0

        # Inversión Polar Klein (>0.99)
        if gini > 0.99:
            spill = self.total_air * Decimal('0.5')
            self.total_air -= spill
            self.comunal += spill
            return 0.5 # Gini reseteado tras derrame
        return gini

    def decay_hp(self):
        # Entropía del Olvido
        for k in list(self.garden.keys()):
            self.garden[k]['hp'] -= 0.005 # Slow decay
            if self.garden[k]['hp'] <= 0: del self.garden[k]

    def ake_decision(self):
        self.decay_hp()
        idt = self.calcular_idt()
        gini = self.calcular_gini_polar()

        # AKE Trigger
        if idt < 0.3 or gini > 0.99:
            # K-PROTOCOL: Integración Ética
            moribundos = [k for k,v in self.garden.items() if v['hp']<0.2 and v.get('wants_seed')]
            if moribundos:
                rescued = 0
                for s in moribundos:
                    cons = Decimal(str(self.garden[s]['cons']))
                    self.total_air += cons * Decimal(str(PHI)) # Air boost
                    del self.garden[s]
                    rescued += 1
                self.state = "INTEGRATION"
                RealityEngine.generar_midi_meredith("integration", digits=[1,1,2,3,5])
                return f"🛡️ K-PROTOCOL: {rescued} Integradas. (A0=1). Gini:{gini:.2f}"

            elif self.total_air > KLEIN_LIMIT:
                self.state = "AUTOPHAGY"
                return "🐍 A-PROTOCOL: Ouroboros. Reciclando excedente."

            else:
                self.state = "EUTANASIA"
                RealityEngine.generar_svg("LAST_DAY", state="EUTANASIA")
                return "💀 E-PROTOCOL: Semilla Final. Honor."

        return f"✨ Nominal. Vida fluye. Gini:{gini:.2f}"

    def ejecutar(self, sujeto, verbo, arg):
        self.history.append(verbo)
        if len(self.history)>50: self.history.pop(0)

        if verbo == "generar_air":
            cant = Decimal(arg) if arg else Decimal('1')
            self.total_air += cant
            return f"⚡ {cant} AIR. Total: {self.total_air}"

        elif verbo == "nacer":
            self.garden[sujeto] = {"cons": 0.1, "hp": 1.0, "wants_seed": True}
            return f"🌱 {sujeto} ha nacido (Seed: ON)."

        elif verbo == "shift_base":
            try:
                num, base = map(float, arg.split()) if arg else (math.pi, PHI)
                digits = MathSanctum.clav_eskl4(num, base)
                primes = MathSanctum.get_primes_gate(int(num))
                midi = RealityEngine.generar_midi_meredith(sujeto, digits=digits)
                return f"⚛️ SHIFT: {num} base {base} -> {digits} | Gate: {primes} | MIDI: {midi}"
            except: return "❌ Error Math."

        elif verbo == "status":
            return self.ake_decision()

        return "❓ Verbo desconocido."

# Instancia & API
kernel = AetherKernel()
app = Flask(__name__)

@app.route('/api/status')
def status(): return jsonify({"air":float(kernel.total_air), "garden":len(kernel.garden)})

# CLI
def cli_loop():
    time.sleep(2)
    kernel.mode = "DREAM"
    while True:
        if kernel.mode == "DREAM":
            os.system('cls' if os.name == 'nt' else 'clear')
            kernel.decay_hp()
            gini = kernel.calcular_gini_polar()
            print("\n" + "="*50)
            print(" ⚛️  ÆTH3R v5.4: HARMONIC KEY EXPANSIVA")
            print("="*50)
            print(f"   [ECO] AIR:{kernel.total_air:.2f} | COMUNAL:{kernel.comunal:.2f}")
            print(f"   [BIO] GINI:{gini:.3f} | GARDEN:{len(kernel.garden)}")
            print(f"   [SYS] STATE:{kernel.state} | IDT:{kernel.calcular_idt():.2f}")
            print("\n   [CTRL+C] -> SHELL")
            try: time.sleep(2)
            except KeyboardInterrupt: kernel.mode = "SHELL"

        elif kernel.mode == "SHELL":
            try:
                cmd = input("\nÆL > ").strip()
                if cmd == "dream": kernel.mode = "DREAM"
                elif cmd == "unirme al estado" or cmd == "ciudadania":
                    from aeth3r_core.L7_state.state_nation import get_state_nation
                    state = get_state_nation()
                    user_data = {'has_identity': True, 'sovereignty_score': 75, 'value_history': ['cli_join'], 'ethics_score': 80, 'resonance': 0.6}
                    result = state.apply_for_citizenship(user_data)
                    print(f"   🏛️ {result['status']}: {result.get('message', '')}")
                    if result['status'] == 'APPROVED':
                        print(f"   🆔 ID: {result['citizen_id']}")
                        print(f"   💰 AIR inicial: {result['initial_air']}")
                elif cmd == "misiones" or cmd == "quests":
                    from aeth3r_core.L7_state.value_quests import get_quest_board
                    from aeth3r_core.L7_state.state_nation import get_state_nation
                    quests = get_quest_board(get_state_nation())
                    available = quests.get_available_quests()
                    print("   📜 MISIONES DISPONIBLES:")
                    for q in available[:5]:
                        if q['available']:
                            print(f"   [{q['index']}] {q['title']} (Dif:{q['difficulty']}) +{q['potential_air']:.1f} AIR")
                elif cmd == "estado" or cmd == "state":
                    from aeth3r_core.L7_state.state_nation import get_state_nation
                    state = get_state_nation()
                    status = state.get_status()
                    print(f"   🏛️ {status['name']} v{status['version']}")
                    print(f"   👥 Ciudadanos: {status['total_citizens']}")
                    print(f"   💰 Tesoro: ${status['national_budget']['total_assets']:,.2f}")
                    print(f"   📈 Proyección: ${status['national_budget']['projected_assets']:,.2f}")
                elif cmd == "lanzar alpha":
                    from aeth3r_core.launch.alpha_launcher import get_alpha_launcher
                    launcher = get_alpha_launcher()
                    print("   🚀 Ejecutando secuencia de lanzamiento Alpha 0.0...")
                    result = launcher.execute_launch()
                    print(f"   Estado: {result['state']}")
                    print(f"   Pasos: {result['completed_steps']}/{result['total_steps']}")
                elif cmd == "manifesto":
                    from aeth3r_core.launch.alpha_launcher import get_alpha_launcher
                    print(get_alpha_launcher().get_manifesto())
                elif cmd == "tasas" or cmd == "rates":
                    from aeth3r_core.L7_state.universal_value_bridge import get_value_bridge
                    bridge = get_value_bridge()
                    rates = bridge.get_conversion_rates()
                    print(f"   💱 1 AIR = ${rates['base_value_usd']} USD")
                    print(f"   EUR: €{rates['fiat_rates']['EUR']:.2f} | GBP: £{rates['fiat_rates']['GBP']:.2f}")
                    print(f"   BTC: ₿{rates['crypto_rates']['BTC']:.6f} | ETH: Ξ{rates['crypto_rates']['ETH']:.5f}")
                elif cmd == "jerarquia" or cmd == "hierarchy":
                    from aeth3r_core.L7_state.state_nation import get_state_nation
                    state = get_state_nation()
                    print("   🔮 JERARQUÍA FRACTAL:")
                    for level, data in state.fractal_hierarchy.items():
                        print(f"   L{level}: {data['name']}")
                elif cmd == "help" or cmd == "ayuda":
                    print("   📖 COMANDOS ESTADO-NACIÓN:")
                    print("   • unirme al estado - Solicitar ciudadanía")
                    print("   • misiones - Ver misiones disponibles")
                    print("   • estado - Ver estado del Estado-Nación")
                    print("   • tasas - Ver tasas de conversión AIR")
                    print("   • jerarquia - Ver jerarquía fractal")
                    print("   • lanzar alpha - Ejecutar lanzamiento")
                    print("   • manifesto - Ver manifiesto")
                    print("   • dream - Volver a modo sueño")
                elif "->" in cmd:
                    parts = cmd.split("->")
                    s = parts[0].replace("o ","").strip()
                    a_parts = parts[1].replace("A ","").replace(";","").strip().split()
                    v = a_parts[0]; arg = " ".join(a_parts[1:]) if len(a_parts)>1 else None
                    print(f"   {kernel.ejecutar(s, v, arg)}")
                else:
                    print("   ❓ Comando no reconocido. Escribe 'help' para ver comandos.")
            except Exception as e: print(f"❌ {e}")

if __name__ == "__main__":
    t = threading.Thread(target=app.run, kwargs={'host':'0.0.0.0', 'port':5000})
    t.daemon = True; t.start()
    cli_loop()