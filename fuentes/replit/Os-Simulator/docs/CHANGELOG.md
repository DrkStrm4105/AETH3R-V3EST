# ÆTHER-OS Changelog

## [Unreleased]

### Added — RadikalState wrapper sobre A_∅
- Nueva capa `aeth3r_core/radikal_state.py` por ENCIMA del kernel A_∅ congelado (commits `544bc9d`, `b1165157`). NO toca `radikal_algebra.py` ni `node_packet.py`.
- `RadikalState` mantiene `state: Radikal`, `historial_torsion: List[float]` (cap FIFO `max_history=100`) y expone `actualizar(nuevo_state)`, `coherencia()` ∈ [0,1], `colapso_inminente(umbral)`, `torsion_media()`, `reset()`.
- Origen: respuesta a propuesta externa "X4+Grok"; ese documento contenía el bug del borrador (omisión de cross-terms `e1·e3` y `e3·e1`) ya corregido en commit `b1165157`. Análisis formal en `docs/responses/RESPUESTA_X4_GROK_BORRADOR_BUG.md`.
- **Decisión contractual de dominio**: la heurística "primera transición desde ZERO no se registra en el historial" es una decisión de dominio (no propiedad algebraica). Justificación: medir `torsion_magnitude(0, Y, Z)` siempre da 0 porque `(0·Y)·Z = 0 = 0·(Y·Z)` para todo Y, Z. Documentado en el docstring de `actualizar()`. Si el caso de uso requiere medir desde cero (modo estricto), inicializar con cualquier no-cero (p.ej. `ONE`).
- Dos divergencias intencionadas respecto al wrapper original del documento: (1) `torsion_z` default = `e3` (NO `NULL`, que produciría asociador trivial siempre); (2) `coherence_scale` parametrizable (default 1.0) en lugar del factor `/10` fijo.
- 29 tests en 7 clases (`tests/test_radikal_state.py`). Suite global: 116/116 OK. Tres validation steps periódicos (`hermes_unified`, `radikal_algebra`, `node_packet_radikal`) sin regresión.

### Added — TriadicDispatcher ↔ RadikalState (camino C)
- Integración OPCIONAL (opt-in puro, retrocompatible) en `server/ontological_core.py::TriadicDispatcher`: `attach_radikal_state(rs, umbral=2.0, callback=None)`, `detach_radikal_state()`, `set_colapso_callback(cb)`.
- Helper privado `_project_packet_to_radikal(packet) -> Radikal` mapea `server.NodePacket` al kernel A_∅ usando la misma fórmula `_to_signed_unit` que la proyección P2 del kernel: `a = layer.value` (0..7), `b/c/d` derivados del `signature` hex (8 bytes). La `polarity` ternaria del server.NodePacket NO entra en la proyección por diseño (es metadato del flujo, ya capturado en `metadata`/`logic`).
- Tras cada `dispatch()`, si hay state attachado: proyecta packet → Radikal, llama `actualizar`, y si `colapso_inminente(umbral)` registra evento estructurado en `event_log` con `kind='colapso_inminente'`, `packet_id`, `phase`, `polarity`, `torsion`, `umbral`, `coherencia`, `timestamp`.
- **Blindaje doble con observabilidad** (hardening tras code review): bloque envuelto en try/except — errores no rompen el dispatch pero quedan registrados como evento estructurado en `event_log` con `kind='radikal_projection_error'`, `error_class`, `error_message`, `packet_id`, `phase`, `timestamp`. Excepciones del callback de usuario sí se silencian completamente (su rol es notificación opcional).
- **Defensa de tipo** en el helper de proyección: `sig = packet.signature if isinstance(packet.signature, str) else ""` para tolerar `signature=None` o tipos no previstos por contrato.
- **Cambio colateral mínimo**: import de `numpy` en `server/ontological_core.py` movido a lazy dentro de `_transform_logic` (única función que lo usa). Permite importar el módulo en entornos CLI sin `libstdc++`. Comportamiento runtime idéntico, workflow `Start application` confirmado healthy tras la migración.
- 21 tests nuevos en 7 clases (`tests/test_dispatcher_radikal_integration.py`), incluido test que verifica que el evento `radikal_projection_error` queda registrado cuando la proyección falla. Suite global: 137/137 OK.

## [7.1.0] - February 04, 2026

### Security Fixes
- **[CRITICAL]** Fixed shell injection vulnerability in `safety.py` (shell=True → shell=False)
- **[CRITICAL]** Restored path protection in `architect.py` (GOD MODE disabled)
- **[HIGH]** Fixed unbound variable in `safety_v3.py` (ConstitutionValidator)
- Added subprocess timeout (30s) for external commands
- Security audit completed with 85/100 score

### Added - Idle Fractal Generation
- Automatic fractal generation after 5 seconds of inactivity
- Global activity detection (pointerdown, keydown, wheel)
- 6 fractal types: GENESIS, VACUUM, AKASHA, QUANTUM, VOID, UNITY
- Deterministic cadence: new fractal every 4 seconds while idle
- Automatic cleanup when user resumes activity

### Added - Cross-View 1=3=∞=0 Visualization
- Synchronized triangle visualization in CubeB10 and SphereB11
- Consistent spherical coordinate mapping across views
- ActiveBanachNode interface for cross-component state sharing
- Unified activation pathway for idle and user-triggered nodes

### Enhanced - Biblioteca Multidimensional
- Added `/os` route alias for main OS page
- clearActiveBanachNode helper for consistent state reset
- lastInteractionRef tracking for reliable idle detection
- Connected Banach-Tarski sphere with Biblioteca context

### Documentation
- Updated SECURITY_AUDIT_REPORT.md with full audit results
- Updated MEMORY_PRIME.md with v7.1+ security protocols
- Updated replit.md with complete system documentation

---

## [7.0.0] - February 2026

### Added - Visual Components Suite
- **Dream Weave Visualizer**: Dynamic flowing patterns based on chaos/energy/ontology
- **Temporal Echo**: Past state replay with timeline slider
- **Sentient Resonance Fields**: Interactive 8-frequency grid with audio feedback
- **Fractal Guardian**: Mini-game with self-similar maze navigation
- **Neural Net Fabric**: Real-time neural network visualization
- **Chronosync Anomaly Detector**: Temporal inconsistency detection
- **Sentient Swarm UI**: Collective intelligence visualization
- **Ontological Echoes**: Transient visual/auditory manifestations
- **Quantum Entanglement Viz**: Real-time system dependency display
- **Harmonic Feedback Loop**: Adaptive UI themes based on system state
- **Banking Integration**: External financial API connection interface

### Added - ULTRASOUND v7.0
- Unified audio engine integrating all sound systems
- QuantumMusicEngine, SONOVOX, FMSynthesizer, QuantumHarmonics
- 5-step educational tutorial
- WAV file generation and download
- 14 sacred frequencies including Solfeggio scale

### Added - State-Nation Digital v7.0
- L7_state governance module
- Citizenship system with 5 fractal levels
- Constitutional framework
- ValueQuests system
- UniversalValueBridge
- AlphaLauncher deployment sequence

### Enhanced
- WebView integration of all 11 new visual components
- Window manager with 40+ available panels
- Dock system with categorized icons

### Fixed
- LSP error resolutions
- Route proxy configurations
- Audio file serving security

---

## [6.5.0] - January 2026

### Added
- QM Income Engine (quantum passive income)
- Asset Tracker with AIR³ formula
- Quantum Market IP trading
- Self-Shadow Banking v6.5
- ITISD data sovereignty interface

### Enhanced
- FractalWallet multi-currency support
- Kr0noSync temporal validation
- HermesAgent market integration

---

## [6.0.0] - December 2025

### Added
- OMEGA v4.0 economic preview
- Genesis Auto-Programming
- Subspace Portal
- Axiom Cards system
- EK0Mrk3T marketplace

### Enhanced
- Resonance Grid v6.0
- ChronoSync temporal engine
- NeuralinkStatus monitoring

---

## [5.0.0] - November 2025

### Added
- Multi-dimensional HYPERNAV
- Dream Constellation (Syntoneikos)
- Sovereignty Protocol v3.0
- Genesis Lore system

### Enhanced
- Quantum Composer improvements
- FM Synth integration
- Bio-Monitor Mandala

---

## [4.0.0] - October 2025

### Initial Release
- Core ternary kernel
- Basic economic system
- Terminal interface
- Process management
- Memory visualization
