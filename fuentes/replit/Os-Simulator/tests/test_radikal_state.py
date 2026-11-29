"""
Tests de `RadikalState` — wrapper de aplicación sobre A_∅.

Estos tests verifican únicamente la lógica del wrapper:
  - estado inicial limpio
  - registro de torsión en transiciones
  - cap FIFO del historial
  - coherencia en función del historial
  - predicado colapso_inminente
  - validación de parámetros
  - inmutabilidad de Radikal subyacente

NO duplican la verificación del kernel A_∅ (eso lo cubren los 46 tests de
`test_radikal_algebra.py`). Sólo asumen su API pública.
"""
import unittest

from aeth3r_core.radikal_algebra import Radikal
from aeth3r_core.radikal_state import RadikalState


ONE = Radikal(1.0, 0.0, 0.0, 0.0)
E1 = Radikal(0.0, 1.0, 0.0, 0.0)
E2 = Radikal(0.0, 0.0, 1.0, 0.0)
E3 = Radikal(0.0, 0.0, 0.0, 1.0)
ZERO = Radikal()


class RadikalStateInitTests(unittest.TestCase):
    """Construcción y validación de parámetros."""

    def test_default_state_is_zero(self):
        s = RadikalState()
        self.assertEqual(s.state, ZERO)
        self.assertEqual(s.historial_torsion, [])
        self.assertEqual(s.etiqueta, "")

    def test_initial_coherencia_is_one(self):
        s = RadikalState(state=E1)
        self.assertEqual(s.coherencia(), 1.0)

    def test_initial_colapso_inminente_is_false(self):
        s = RadikalState(state=E1)
        self.assertFalse(s.colapso_inminente())

    def test_torsion_media_empty_is_none(self):
        s = RadikalState()
        self.assertIsNone(s.torsion_media())

    def test_invalid_max_history_raises(self):
        with self.assertRaises(ValueError):
            RadikalState(max_history=0)
        with self.assertRaises(ValueError):
            RadikalState(max_history=-5)

    def test_invalid_coherence_scale_raises(self):
        with self.assertRaises(ValueError):
            RadikalState(coherence_scale=0)
        with self.assertRaises(ValueError):
            RadikalState(coherence_scale=-1.0)

    def test_invalid_torsion_z_type_raises(self):
        # Endurecimiento sugerido por code review: validar tipo del Z
        # de torsión en construcción, no en runtime de actualizar().
        with self.assertRaises(TypeError):
            RadikalState(torsion_z=None)
        with self.assertRaises(TypeError):
            RadikalState(torsion_z=[0, 0, 0, 1])
        with self.assertRaises(TypeError):
            RadikalState(torsion_z=42)

    def test_invalid_state_type_raises(self):
        with self.assertRaises(TypeError):
            RadikalState(state="not a radikal")
        with self.assertRaises(TypeError):
            RadikalState(state=(1, 0, 0, 0))


class RadikalStateActualizarTests(unittest.TestCase):
    """Lógica de `actualizar()` y registro de torsión."""

    def test_actualizar_changes_state(self):
        s = RadikalState(state=ONE)
        s.actualizar(E1)
        self.assertEqual(s.state, E1)

    def test_actualizar_returns_torsion_value(self):
        s = RadikalState(state=ONE + E1)
        t = s.actualizar(E2 + E3)
        self.assertIsInstance(t, float)
        self.assertGreaterEqual(t, 0.0)

    def test_first_transition_from_void_does_not_record(self):
        # state inicial = ZERO → la primera "alta" no es evolución
        s = RadikalState()
        t = s.actualizar(E1)
        self.assertEqual(t, 0.0)
        self.assertEqual(s.historial_torsion, [])
        self.assertEqual(s.state, E1)

    def test_subsequent_transitions_do_record(self):
        s = RadikalState(state=E1)  # state previo NO es void
        s.actualizar(E2)
        self.assertEqual(len(s.historial_torsion), 1)
        s.actualizar(ONE + E3)
        self.assertEqual(len(s.historial_torsion), 2)

    def test_actualizar_rejects_non_radikal(self):
        s = RadikalState(state=ONE)
        with self.assertRaises(TypeError):
            s.actualizar("not a radikal")
        with self.assertRaises(TypeError):
            s.actualizar(42)

    def test_actualizar_does_not_mutate_previous_state(self):
        # Radikal es frozen dataclass: garantizamos que el wrapper tampoco
        # intenta mutar la instancia anterior por accidente.
        prev = E1
        s = RadikalState(state=prev)
        s.actualizar(E2)
        self.assertEqual(prev, E1)  # E1 sigue siendo E1


class RadikalStateHistoryCapTests(unittest.TestCase):
    """FIFO cap del historial_torsion."""

    def test_history_capped_at_max_history(self):
        s = RadikalState(state=ONE, max_history=3)
        for _ in range(10):
            s.actualizar(E1 + E2)
            s.actualizar(ONE + E3)  # otro estado para evitar prev_is_void en la próxima
        self.assertEqual(len(s.historial_torsion), 3)

    def test_history_keeps_most_recent(self):
        # Verificación FIFO robusta a valores repetidos: comparamos con un
        # cálculo INDEPENDIENTE usando la API pública del kernel.
        s = RadikalState(state=ONE, max_history=2)
        s.actualizar(E1)             # T1: A(1, e1, e3)
        s.actualizar(E2)             # T2: A(e1, e2, e3) → drop nada (cap=2)
        s.actualizar(E1 + E2)        # T3: A(e2, e1+e2, e3) → drop T1
        s.actualizar(E1 + E3)        # T4: A(e1+e2, e1+e3, e3) → drop T2

        self.assertEqual(len(s.historial_torsion), 2)

        # Recalcula T3 y T4 directamente usando la misma API que el wrapper.
        expected_t3 = E2.torsion_magnitude(E1 + E2, E3)
        expected_t4 = (E1 + E2).torsion_magnitude(E1 + E3, E3)
        self.assertAlmostEqual(s.historial_torsion[0], expected_t3, places=9)
        self.assertAlmostEqual(s.historial_torsion[1], expected_t4, places=9)


class RadikalStateCoherenciaTests(unittest.TestCase):
    """Comportamiento de coherencia() en función del historial."""

    def test_no_history_means_coherencia_one(self):
        s = RadikalState(state=ONE)
        self.assertEqual(s.coherencia(), 1.0)

    def test_zero_torsion_means_coherencia_one(self):
        # Forzamos historial con valores cero: coherencia = 1.0
        s = RadikalState(state=ONE)
        s.historial_torsion = [0.0, 0.0, 0.0]
        self.assertEqual(s.coherencia(), 1.0)

    def test_high_torsion_decreases_coherencia(self):
        s = RadikalState(state=ONE, coherence_scale=10.0)
        s.historial_torsion = [5.0, 5.0, 5.0]  # media = 5.0
        # 1 - 5/10 = 0.5
        self.assertAlmostEqual(s.coherencia(), 0.5, places=6)

    def test_coherencia_clamped_at_zero(self):
        s = RadikalState(state=ONE, coherence_scale=1.0)
        s.historial_torsion = [100.0]
        self.assertEqual(s.coherencia(), 0.0)

    def test_coherence_scale_parametrizable(self):
        # Misma torsión, distinto scale → distinta coherencia
        s_strict = RadikalState(state=ONE, coherence_scale=1.0)
        s_lax = RadikalState(state=ONE, coherence_scale=100.0)
        s_strict.historial_torsion = [0.5]
        s_lax.historial_torsion = [0.5]
        self.assertLess(s_strict.coherencia(), s_lax.coherencia())


class RadikalStateColapsoTests(unittest.TestCase):
    """Predicado colapso_inminente()."""

    def test_no_history_no_colapso(self):
        s = RadikalState(state=ONE)
        self.assertFalse(s.colapso_inminente(umbral=0.0001))

    def test_below_umbral_no_colapso(self):
        s = RadikalState(state=ONE)
        s.historial_torsion = [0.5]
        self.assertFalse(s.colapso_inminente(umbral=2.0))

    def test_above_umbral_colapso(self):
        s = RadikalState(state=ONE)
        s.historial_torsion = [3.0]
        self.assertTrue(s.colapso_inminente(umbral=2.0))

    def test_only_last_value_matters(self):
        # Aunque haya historial pasado alto, sólo cuenta el último.
        s = RadikalState(state=ONE)
        s.historial_torsion = [10.0, 10.0, 10.0, 0.1]
        self.assertFalse(s.colapso_inminente(umbral=2.0))


class RadikalStateResetTests(unittest.TestCase):
    """reset() limpia historial sin tocar state."""

    def test_reset_clears_history(self):
        s = RadikalState(state=ONE)
        s.historial_torsion = [1.0, 2.0, 3.0]
        s.reset()
        self.assertEqual(s.historial_torsion, [])

    def test_reset_preserves_state(self):
        s = RadikalState(state=E1 + E2)
        s.historial_torsion = [1.0]
        s.reset()
        self.assertEqual(s.state, E1 + E2)


class RadikalStateDocumentBugRegressionTest(unittest.TestCase):
    """Regresión explícita: si alguien copia el bug del documento X4+Grok
    (usar NULL como Z en torsion), la coherencia siempre da 1.0. Aquí
    verificamos que NUESTRO default (Z=e3) SÍ produce torsiones reales
    en ternas conocidas con asociador no nulo."""

    def test_default_z_e3_produces_nonzero_torsion_on_known_triple(self):
        # Terna canónica con asociador no nulo proyectado sobre Z=e3:
        # (e2, e2, e3) → A(e2, e2, e3) = e3·e3·... documentada en el docstring
        # de `torsion_components` línea 203 del kernel: Q=0, L=1.
        # Por tanto torsion_magnitude = sqrt(|0| + 1²) = 1.0 estrictamente > 0.
        s = RadikalState(state=E2)  # state previo NO void
        s.actualizar(E2)             # mide A(e2, e2, e3) con torsion_z=e3 default
        self.assertEqual(len(s.historial_torsion), 1)
        self.assertGreater(s.historial_torsion[0], 0.0,
                           "Con Z=e3 default y terna (e2,e2,e3) la torsión debe "
                           "ser >0 (kernel documenta Q=0, L=1).")
        # Refuerzo: comparamos con el cálculo directo del kernel.
        expected = E2.torsion_magnitude(E2, E3)
        self.assertAlmostEqual(s.historial_torsion[0], expected, places=9)

    def test_null_z_would_always_give_zero(self):
        # Documentamos el bug del documento: usar Z=NULL anula la medición.
        # Si alguien intenta esto explícitamente, demostramos que no funciona.
        s = RadikalState(state=ONE + E1, torsion_z=Radikal())  # explicit NULL
        s.actualizar(ONE + E3)
        self.assertEqual(s.historial_torsion[0], 0.0,
                         "Con Z=NULL, A(X,Y,0) siempre vale 0. Nunca usar NULL como Z.")


if __name__ == "__main__":
    unittest.main()
