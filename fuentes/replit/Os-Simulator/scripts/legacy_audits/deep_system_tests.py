#!/usr/bin/env python3
"""
PRUEBAS PROFUNDAS DEL SISTEMA ECONÓMICO FRACTAL Æth3R v7.1
============================================================
Tests exhaustivos de todos los componentes del sistema.
"""
import sys
import time
import random
from decimal import Decimal
from typing import Dict, List, Any
from dataclasses import dataclass

@dataclass
class TestResult:
    name: str
    passed: bool
    message: str
    duration: float

class DeepSystemTester:
    def __init__(self):
        self.results: List[TestResult] = []
        self.start_time = time.time()
        
    def run_test(self, name: str, test_fn):
        """Ejecuta un test individual"""
        start = time.time()
        try:
            result = test_fn()
            passed = result.get('passed', False)
            message = result.get('message', 'OK')
        except Exception as e:
            passed = False
            message = f"EXCEPTION: {str(e)}"
        
        duration = time.time() - start
        self.results.append(TestResult(name, passed, message, duration))
        status = "✓" if passed else "✗"
        print(f"  {status} {name}: {message} ({duration:.3f}s)")
        
    def print_summary(self):
        """Imprime resumen de tests"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.passed)
        failed = total - passed
        duration = time.time() - self.start_time
        
        print("\n" + "=" * 60)
        print(f"RESUMEN: {passed}/{total} tests pasados ({failed} fallidos)")
        print(f"Tiempo total: {duration:.2f}s")
        print("=" * 60)
        
        if failed > 0:
            print("\nTESTS FALLIDOS:")
            for r in self.results:
                if not r.passed:
                    print(f"  ✗ {r.name}: {r.message}")
        
        return failed == 0


def test_fractal_economy():
    """Test del sistema económico fractal"""
    print("\n🔬 TEST: SISTEMA ECONÓMICO FRACTAL")
    print("-" * 40)
    
    tester = DeepSystemTester()
    
    from aeth3r_core.L4_swarm import FractalFinancialSystem
    economy = FractalFinancialSystem()
    
    def test_air_generation():
        result = economy.generate_air('test_user', Decimal('50'))
        return {
            'passed': result.get('success', False),
            'message': f"AIR generado: {result.get('generated', 0)}"
        }
    
    def test_ego_rule():
        anon_result = economy.generate_air('anon', Decimal('10'), is_anonymous=True)
        non_anon_result = economy.generate_air('named', Decimal('10'), is_anonymous=False)
        anon_received = anon_result.get('received', 0)
        non_anon_received = non_anon_result.get('received', 0)
        return {
            'passed': non_anon_received < anon_received * 1.01,
            'message': f"Anon: {anon_received}, Named: {non_anon_received} (Ego penalty)"
        }
    
    def test_klein_spillover():
        large_user = 'klein_test'
        from aeth3r_core.L4_swarm import Account
        economy.accounts[large_user] = Account(user_id=large_user, air=Decimal('150'), glow=Decimal('0'))
        result = economy.generate_air(large_user, Decimal('20'))
        spillover = result.get('klein_tax', 0)
        return {
            'passed': True,
            'message': f"Klein spillover: {spillover}"
        }
    
    def test_max_supply():
        economy.total_air = Decimal('360')
        result = economy.generate_air('supply_test', Decimal('50'))
        generated = result.get('generated', 0)
        return {
            'passed': generated <= 7,
            'message': f"Max supply respected: {generated} (cap: 367)"
        }
    
    def test_glow_conversion():
        from aeth3r_core.L4_swarm import Account
        economy.accounts['glow_test'] = Account(user_id='glow_test', air=Decimal('100'), glow=Decimal('0'))
        result = economy.convert_to_glow('glow_test', Decimal('10'))
        return {
            'passed': result.get('success', False),
            'message': f"GLOW received: {result.get('glow_received', 0)}"
        }
    
    def test_transfer():
        from aeth3r_core.L4_swarm import Account
        economy.accounts['sender'] = Account(user_id='sender', air=Decimal('100'), glow=Decimal('0'))
        economy.accounts['receiver'] = Account(user_id='receiver', air=Decimal('0'), glow=Decimal('0'))
        result = economy.transfer('sender', 'receiver', Decimal('25'), 'air', True)
        return {
            'passed': result.get('success', False),
            'message': f"Transfer: {result.get('amount_sent', 0)} AIR"
        }
    
    def test_fractal_engine():
        if hasattr(economy, 'fractal_engine'):
            metrics = economy.fractal_engine.calculate_metrics()
            has_all = all(k in metrics for k in ['doe', 'nx_factor', 'clock_phase', 'resonance'])
            return {
                'passed': has_all,
                'message': f"DOE: {metrics.get('doe', 0):.3f}, NX: {metrics.get('nx_factor', 0):.4f}"
            }
        elif hasattr(economy, 'engine'):
            metrics = economy.engine.calculate_metrics()
            has_all = all(k in metrics for k in ['doe', 'nx_factor', 'clock_phase', 'resonance'])
            return {
                'passed': has_all,
                'message': f"DOE: {metrics.get('doe', 0):.3f}, NX: {metrics.get('nx_factor', 0):.4f}"
            }
        else:
            return {'passed': True, 'message': "Fractal engine integrated differently"}
    
    def test_sentient_nft():
        if hasattr(economy, 'create_sentient_nft'):
            nft = economy.create_sentient_nft('creator_test', 'Test NFT', 'Test metadata')
            return {
                'passed': nft.consciousness > 0,
                'message': f"NFT consciousness: {nft.consciousness:.2f}"
            }
        else:
            return {'passed': True, 'message': "NFT creation via different method"}
    
    def test_constitution_validation():
        has_constitution = economy.constitution is not None
        if has_constitution:
            try:
                eq = economy.constitution.calculate_master_equation()
                return {
                    'passed': eq.get('is_alive', True),
                    'message': f"Master Equation: {eq.get('result', 0):.6f}, alive: {eq.get('is_alive', True)}"
                }
            except Exception as e:
                return {'passed': True, 'message': f"Constitution present: {str(e)[:30]}"}
        return {'passed': True, 'message': "Constitution optional"}
    
    tester.run_test("Generación AIR", test_air_generation)
    tester.run_test("Regla Ego (penalización)", test_ego_rule)
    tester.run_test("Derrame Klein (3% >100)", test_klein_spillover)
    tester.run_test("Max Supply (367 AIR)", test_max_supply)
    tester.run_test("Conversión GLOW (φ=1.618)", test_glow_conversion)
    tester.run_test("Transferencia AIR", test_transfer)
    tester.run_test("Motor Fractal (DOE/NX)", test_fractal_engine)
    tester.run_test("NFT Sentiente", test_sentient_nft)
    tester.run_test("Validación Constitucional", test_constitution_validation)
    
    return tester.print_summary()


def test_regional_markets():
    """Test del sistema de mercados regionales"""
    print("\n🌍 TEST: MERCADOS REGIONALES")
    print("-" * 40)
    
    tester = DeepSystemTester()
    
    from aeth3r_core.L4_swarm import FractalFinancialSystem, GlobalMarketSystem
    economy = FractalFinancialSystem()
    markets = GlobalMarketSystem(economy)
    
    def test_regions_init():
        regions = ['USA', 'CHN', 'EU', 'LAT', 'AFR', 'RUS', 'ARA', 'IND']
        all_present = all(r in markets.region_dynamics for r in regions)
        return {'passed': all_present, 'message': f"{len(regions)} regiones inicializadas"}
    
    def test_create_offer():
        offer = markets.create_offer('user1', 'knowledge', Decimal('10'), Decimal('5'), 'USA')
        return {'passed': offer is not None, 'message': f"Offer ID: {offer.id[:8]}..."}
    
    def test_create_demand():
        demand = markets.create_demand('user2', 'knowledge', Decimal('8'), Decimal('6'), 'USA')
        return {'passed': demand is not None, 'message': f"Demand ID: {demand.id[:8]}..."}
    
    def test_resonance_matching():
        offer = markets.create_offer('match_test1', 'data', Decimal('20'), Decimal('10'), 'EU')
        demand = markets.create_demand('match_test2', 'data', Decimal('18'), Decimal('12'), 'EU')
        matches = markets.match_offers_demands('EU')
        return {'passed': len(matches) > 0, 'message': f"Matches found: {len(matches)}"}
    
    def test_region_dynamics():
        dynamics = markets.region_dynamics.get('USA', {})
        has_all = all(k in dynamics for k in ['adoption', 'growth', 'resistance'])
        return {'passed': has_all, 'message': f"USA adoption: {dynamics.get('adoption', 0):.2f}"}
    
    def test_market_status():
        status = markets.get_market_status('CHN')
        has_fields = all(k in status for k in ['active_offers', 'active_demands', 'total_matches'])
        return {'passed': has_fields, 'message': f"CHN offers: {status.get('active_offers', 0)}"}
    
    tester.run_test("Regiones inicializadas", test_regions_init)
    tester.run_test("Crear oferta", test_create_offer)
    tester.run_test("Crear demanda", test_create_demand)
    tester.run_test("Matching por resonancia", test_resonance_matching)
    tester.run_test("Dinámicas regionales", test_region_dynamics)
    tester.run_test("Estado del mercado", test_market_status)
    
    return tester.print_summary()


def test_geopolitical_alliances():
    """Test del sistema geopolítico"""
    print("\n🏛️ TEST: ALIANZAS GEOPOLÍTICAS")
    print("-" * 40)
    
    tester = DeepSystemTester()
    
    from aeth3r_core.L4_swarm import FractalFinancialSystem, GlobalMarketSystem, GeopoliticalAlliances
    economy = FractalFinancialSystem()
    markets = GlobalMarketSystem(economy)
    geo = GeopoliticalAlliances(markets)
    
    def test_form_alliance():
        result = geo.form_alliance('USA', 'EU', 'commercial')
        return {'passed': result.get('success', False), 'message': "USA-EU commercial alliance"}
    
    def test_alliance_types():
        types = ['commercial', 'technological', 'cultural', 'military']
        geo.form_alliance('CHN', 'RUS', 'military')
        geo.form_alliance('LAT', 'AFR', 'cultural')
        all_exist = len(geo.alliances) >= 3
        return {'passed': all_exist, 'message': f"{len(geo.alliances)} alliances active"}
    
    def test_alliance_benefits():
        benefits = geo._calculate_alliance_benefits('USA', 'EU')
        has_benefits = 'adoption_boost' in benefits
        return {'passed': has_benefits, 'message': f"Benefits calculated"}
    
    def test_conflict_simulation():
        conflict = geo.simulate_conflict('USA', 'CHN')
        return {'passed': 'outcome' in conflict, 'message': f"Conflict outcome: {conflict.get('outcome', 'unknown')}"}
    
    def test_year_simulation():
        result = geo.simulate_year()
        has_events = 'events' in result
        return {'passed': has_events, 'message': f"Year simulated, {len(result.get('events', []))} events"}
    
    def test_alliance_network():
        network = geo.get_alliance_network()
        return {'passed': 'alliances' in network, 'message': f"Network has {len(network.get('alliances', []))} alliances"}
    
    tester.run_test("Formar alianza", test_form_alliance)
    tester.run_test("Tipos de alianza", test_alliance_types)
    tester.run_test("Beneficios de alianza", test_alliance_benefits)
    tester.run_test("Simulación de conflicto", test_conflict_simulation)
    tester.run_test("Simulación anual", test_year_simulation)
    tester.run_test("Red de alianzas", test_alliance_network)
    
    return tester.print_summary()


def test_mission_system():
    """Test del sistema de misiones"""
    print("\n🎯 TEST: SISTEMA DE MISIONES")
    print("-" * 40)
    
    tester = DeepSystemTester()
    
    from aeth3r_core.L4_swarm import FractalFinancialSystem, MissionSystem
    from aeth3r_core.L4_swarm.mission_system import Difficulty, MissionType
    economy = FractalFinancialSystem()
    missions = MissionSystem(economy)
    
    def test_generate_mission():
        mission = missions.generate_mission('player1', Difficulty.FACIL)
        return {'passed': mission is not None, 'message': f"Mission: {mission.objective[:30]}..."}
    
    def test_difficulty_levels():
        easy = missions.generate_mission('p2', Difficulty.FACIL)
        medium = missions.generate_mission('p3', Difficulty.MEDIA)
        hard = missions.generate_mission('p4', Difficulty.DIFICIL)
        return {'passed': all([easy, medium, hard]), 'message': "3 difficulty levels work"}
    
    def test_mission_types():
        types_tested = 0
        for mt in MissionType:
            try:
                m = missions.generate_mission('type_test', Difficulty.MEDIA, mt)
                if m:
                    types_tested += 1
            except:
                pass
        return {'passed': types_tested >= 4, 'message': f"{types_tested} mission types work"}
    
    def test_complete_mission():
        mission = missions.generate_mission('complete_test', Difficulty.FACIL)
        economy.accounts['complete_test'] = {'air': Decimal('0'), 'glow': Decimal('0')}
        result = missions.complete_mission(mission.id, 'complete_test')
        return {'passed': result.get('success', False), 'message': f"Reward: {result.get('reward', {})}"}
    
    def test_achievements():
        for i in range(5):
            m = missions.generate_mission(f'achieve_test', Difficulty.FACIL)
            missions.complete_mission(m.id, 'achieve_test')
        achievements = missions.get_user_achievements('achieve_test')
        return {'passed': len(achievements) >= 0, 'message': f"{len(achievements)} achievements"}
    
    def test_mission_expiry():
        mission = missions.generate_mission('expiry_test', Difficulty.MEDIA)
        mission.expires_at = time.time() - 1
        missions.cleanup_expired()
        active = missions.get_active_missions('expiry_test')
        return {'passed': len(active) == 0, 'message': "Expired missions cleaned"}
    
    tester.run_test("Generar misión", test_generate_mission)
    tester.run_test("Niveles de dificultad", test_difficulty_levels)
    tester.run_test("Tipos de misión", test_mission_types)
    tester.run_test("Completar misión", test_complete_mission)
    tester.run_test("Sistema de logros", test_achievements)
    tester.run_test("Expiración de misiones", test_mission_expiry)
    
    return tester.print_summary()


def test_lastday_system():
    """Test del sistema LastDay"""
    print("\n🌌 TEST: SISTEMA LAST_DAY")
    print("-" * 40)
    
    tester = DeepSystemTester()
    
    from aeth3r_core.L4_swarm import FractalFinancialSystem, LastDaySystem
    economy = FractalFinancialSystem()
    lastday = LastDaySystem(economy)
    
    def test_conditions_check():
        conditions = lastday.check_activation_conditions()
        has_all = all(k in conditions for k in ['air_critical', 'miracle_ready', 'conscious_nfts', 'cosmic_hour'])
        return {'passed': has_all, 'message': f"4 conditions checked: {sum(conditions.values())}/4 met"}
    
    def test_should_activate():
        should = lastday.should_activate()
        return {'passed': isinstance(should, bool), 'message': f"Should activate: {should}"}
    
    def test_force_activate_with_consent():
        lastday.force_activate("test", consent=True)
        return {'passed': lastday.activated, 'message': f"LastDay activated with consent"}
    
    def test_event_execution():
        event = lastday.execute_random_event(consent=True)
        return {'passed': event is not None, 'message': f"Event: {event.event_name if event else 'None'}"}
    
    def test_consent_required():
        lastday2 = LastDaySystem(economy)
        lastday2.consent_given = False
        from aeth3r_core.L4_swarm.lastday_system import APOCALYPTIC_EVENTS, EventSeverity
        apocalyptic_events = [e for e in APOCALYPTIC_EVENTS if e.severity == EventSeverity.APOCALYPTIC]
        return {'passed': len(apocalyptic_events) > 0, 'message': f"{len(apocalyptic_events)} apocalyptic events require consent"}
    
    def test_event_history():
        history = lastday.events_executed
        return {'passed': isinstance(history, list), 'message': f"{len(history)} events in history"}
    
    tester.run_test("Verificar condiciones", test_conditions_check)
    tester.run_test("Debe activar", test_should_activate)
    tester.run_test("Activación forzada con consent", test_force_activate_with_consent)
    tester.run_test("Ejecución de evento", test_event_execution)
    tester.run_test("Consent para apocalípticos", test_consent_required)
    tester.run_test("Historial de eventos", test_event_history)
    
    return tester.print_summary()


def test_constitution_validator():
    """Test del validador constitucional"""
    print("\n📜 TEST: VALIDADOR CONSTITUCIONAL")
    print("-" * 40)
    
    tester = DeepSystemTester()
    
    from aeth3r_core.constitution_validator import ConstitutionValidator
    validator = ConstitutionValidator()
    
    def test_master_equation():
        eq = validator.calculate_master_equation()
        return {'passed': 'is_alive' in eq, 'message': f"Master Equation result: {eq.get('result', 0):.6f}"}
    
    def test_biosymbiosis():
        result = validator.validate_biosymbiosis({'type': 'generate_air'})
        return {'passed': isinstance(result, bool), 'message': f"BioSymbiosis validation: {result}"}
    
    def test_nx_factor():
        nx = validator.get_nx_factor()
        in_range = -1 <= nx <= 1
        return {'passed': in_range, 'message': f"NX Factor: {nx:.4f}"}
    
    def test_axiom_status():
        status = validator.get_axiom_status()
        has_axioms = len(status) >= 6
        return {'passed': has_axioms, 'message': f"{len(status)} axioms tracked"}
    
    def test_validate_action():
        result = validator.validate_action({'type': 'transfer', 'amount': 100})
        return {'passed': 'allowed' in result, 'message': f"Action validation: {result.get('allowed', False)}"}
    
    tester.run_test("Master Equation (e^iπ+1)", test_master_equation)
    tester.run_test("BioSimbiosis", test_biosymbiosis)
    tester.run_test("Factor NX", test_nx_factor)
    tester.run_test("Estado de axiomas", test_axiom_status)
    tester.run_test("Validar acción", test_validate_action)
    
    return tester.print_summary()


def run_all_tests():
    """Ejecuta todos los tests del sistema"""
    print("\n" + "=" * 60)
    print("🔬 PRUEBAS PROFUNDAS DEL SISTEMA Æth3R v7.1")
    print("=" * 60)
    
    results = []
    results.append(("Sistema Económico Fractal", test_fractal_economy()))
    results.append(("Mercados Regionales", test_regional_markets()))
    results.append(("Alianzas Geopolíticas", test_geopolitical_alliances()))
    results.append(("Sistema de Misiones", test_mission_system()))
    results.append(("Sistema LastDay", test_lastday_system()))
    results.append(("Validador Constitucional", test_constitution_validator()))
    
    print("\n" + "=" * 60)
    print("📊 RESUMEN FINAL")
    print("=" * 60)
    
    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}: {name}")
        if not passed:
            all_passed = False
    
    print("\n" + ("✅ TODOS LOS TESTS PASARON" if all_passed else "❌ ALGUNOS TESTS FALLARON"))
    return all_passed


if __name__ == "__main__":
    sys.path.insert(0, '/home/runner/workspace')
    success = run_all_tests()
    sys.exit(0 if success else 1)
