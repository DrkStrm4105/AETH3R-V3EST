import { useReducer, useEffect, useCallback, useState, useRef, useMemo } from "react";
import { EulerFlux } from "@/components/os/EulerFlux";
import { kernelReducer, initialKernelState } from "@/lib/os/kernel";
import { Button } from "@/components/ui/button";
import { Cpu, Brain, Activity, Waves, Music, Eye, Compass, Hammer, Radio, Clock, Wifi, WifiOff, X, Orbit, Infinity, Heart, HardDrive } from "lucide-react";
import { useTernaryKernel } from "@/hooks/useTernaryKernel";
import { useTutorial } from "@/hooks/useTutorial";
import { TutorialOverlay, TutorialButton } from "@/components/os/TutorialOverlay";
import { TourSystem, TourButton } from "@/components/os/TourSystem";
import { useTourSystem } from "@/hooks/useTourSystem";
import { useSocket, ActiveProcess, NX0Heartbeat } from "@/hooks/useSocket";
import { VorticeModal } from "@/components/os/VorticeModal";
import { BioMonitorMandala } from "@/components/os/BioMonitorMandala";
import { BioMonitor } from "@/components/os/BioMonitor";
import { WalletWindow } from "@/components/os/WalletWindow";
import { MultiDimensionalNavigator } from "@/components/os/MultiDimensionalNavigator";
import GenesisConsole from "@/components/os/GenesisConsole";
import { SubspacePortal } from "@/components/os/SubspacePortal";
import { ChronoSync } from "@/components/os/ChronoSync";
import { DreamWeaveVisualizer } from "@/components/os/DreamWeaveVisualizer";
import { DreamSaver } from "@/components/os/DreamSaver";
import { BankingIntegration } from "@/components/os/BankingIntegration";
import { SysSystem } from "@/components/os/SysSystem";
import { V3kt0rNeural } from "@/components/os/V3kt0rNeural";
import { Kha0zBioResonance } from "@/components/os/Kha0zBioResonance";
import { Kha0zAudioSuite } from "@/components/os/Kha0zAudioSuite";
import { Fundnacion } from "@/components/os/Fundnacion";
import { PalacioMemoria } from "@/components/os/PalacioMemoria";
import { BioInfoEtikoEconomico } from "@/components/os/BioInfoEtikoEconomico";
import { Mnem0Spectre } from "@/components/os/Mnem0Spectre";
import { ProcessViewer } from "@/components/os/ProcessViewer";
import { MemoryMap } from "@/components/os/MemoryMap";
import { StatusCorner } from "@/components/os/StatusCorner";
import { OracleWindow } from "@/components/os/OracleWindow";
import { ResonanceFluctuationGraph } from "@/components/os/ResonanceFluctuationGraph";
import { DimensionalityShifter } from "@/components/os/DimensionalityShifter";
import { SentientAgentTrails } from "@/components/os/SentientAgentTrails";
import { TemporalAnomalyDetector } from "@/components/os/TemporalAnomalyDetector";
import { AdaptiveAuraField } from "@/components/os/AdaptiveAuraField";
import { CrystalObservatory } from "@/components/os/CrystalObservatory";
import { EkoMarket } from "@/components/os/EkoMarket";
import QuantumMarketDashboard from "@/components/os/QuantumMarketDashboard";
import FractalInventory from "@/components/os/FractalInventory";
import BaseRadikalLab from "@/components/os/BaseRadikalLab";
import FitGmlVisualizer from "@/components/os/FitGmlVisualizer";
import TemporalNexus from "@/components/os/TemporalNexus";
import OntologicalCore from "@/components/os/OntologicalCore";
import HardwareExplorer from "@/components/os/HardwareExplorer";
import SelfNetwork from "@/components/os/SelfNetwork";
import HermesEngine from "@/components/os/HermesEngine";
import VortexOrchestrator from "@/components/os/VortexOrchestrator";
import IntegrationMap from "@/components/os/IntegrationMap";
import GenesisLM from "@/components/os/GenesisLM";
import AILayerStack from "@/components/os/AILayerStack";
import { OmegaChronometer } from "@/components/os/OmegaChronometer";
import { SovereigntyTriad } from "@/components/os/SovereigntyTriad";
import { DeformableMesh } from "@/components/os/DeformableMesh";
import { ShadowChannelVisualizer } from "@/components/os/ShadowChannelVisualizer";
import { DiracSacrificeIndicator } from "@/components/os/DiracSacrificeIndicator";
import { BanachTarskiSphere } from "@/components/os/BanachTarskiSphere";
import { AdaptiveTypography, AdaptiveTitle } from "@/components/os/AdaptiveTypography";
import { BibliotecaProvider, BibliotecaStatus, ConnectedBanachTarski } from "@/components/os/BibliotecaMultidimensional";
import { GridHypercube } from "@/components/os/GridHypercube";
import { CubeB10 } from "@/components/os/CubeB10";
import { SphereB11 } from "@/components/os/SphereB11";
import { OmegaPointVisualizer } from "@/components/os/OmegaPointVisualizer";
import { useSystemStore } from "@/stores/systemStore";
import { WindowManager, WindowConfig } from "@/components/os/WindowManager";
import { Dock } from "@/components/os/Dock";
import { TopBar } from "@/components/os/TopBar";
import { useEntropyTheme } from "@/contexts/EntropyThemeContext";
import { 
  initSystemAudio, 
  toggleMute, 
  updateResonanceDrone, 
  playForkSound, 
  playReturnNodeSound, 
  playGlitchSound, 
  playAnnihilationSound,
  cleanup as cleanupAudio
} from "@/lib/audio/systemAudio";
import { Volume2, VolumeX, BarChart3, Coins, Moon, Shield, TrendingUp, Sparkles, Users, AlertTriangle, Ghost, BookOpen, Grid3X3, Box, Globe, Zap, Atom } from "lucide-react";
import { Link } from "wouter";

export default function OSPage() {
  const [kernel, dispatch] = useReducer(kernelReducer, initialKernelState);
  const [isRunning, setIsRunning] = useState(false);
  const [speed, setSpeed] = useState(1000); // ms per tick
  
  // Oracle prophecy from global store
  const currentProphecy = useSystemStore((state) => state.currentProphecy);
  
  // QML Lóbulo Frontal state
  const [qmlWave, setQmlWave] = useState<any>(null);
  const [qmlPrediction, setQmlPrediction] = useState<any>(null);
  const [qmlBaseSuggestion, setQmlBaseSuggestion] = useState<any>(null);
  const [qmlAlert, setQmlAlert] = useState<any>(null);
  
  // Mar de Dirac & Banach-Tarski state
  const [diracPool, setDiracPool] = useState<number>(0);
  const [banachAnimation, setBanachAnimation] = useState<boolean>(false);
  
  // === POST-0Z PROSPERITY: Multivector Resonance ===
  const [resonance, setResonance] = useState<{Bio: number, Social: number, Tech: number, Cosmic: number}>({
    Bio: 50, Social: 50, Tech: 50, Cosmic: 50
  });
  const [stress, setStress] = useState<number>(0);
  const [returnNodes, setReturnNodes] = useState<number>(0);
  const [prosperityEvent, setProsperityEvent] = useState<any>(null);
  const [particles, setParticles] = useState<Array<{id: number, spin: number, entangledWithId?: number, type?: 'process' | 'return_node'}>>([]);
  
  // === AUTOPOIESIS: Breathing animation when calm ===
  const [isBreathing, setIsBreathing] = useState(false);
  const [calmTimer, setCalmTimer] = useState(0);
  
  // Active processes from WebSocket (for 3D visualization with return_node types)
  const [activeProcesses, setActiveProcesses] = useState<ActiveProcess[]>([]);

  // === Panel de Gobernanza Fractal: drivers + loop + polaridad ===
  const [driverStates, setDriverStates] = useState<Record<string, 'IDLE' | 'BUSY'>>({ ConsoleInDriver: 'IDLE', ConsoleOutDriver: 'IDLE', GPTDriver: 'IDLE', FileDriver: 'IDLE' });
  const [loopPhase, setLoopPhase] = useState<string | null>(null);
  const [polarityFlash, setPolarityFlash] = useState<0 | 1 | -1>(0);
  // Timers del loop simulado: se cancelan al llegar un comando nuevo y en unmount
  const loopTimersRef = useRef<ReturnType<typeof setTimeout>[]>([]);
  useEffect(() => () => { loopTimersRef.current.forEach(clearTimeout); }, []);
  
  // === AUDIO: Quantum Audio Engine ===
  const [audioMuted, setAudioMuted] = useState(true);
  const prevProcessCountRef = useRef({ standard: 0, return_node: 0 });
  
  // === GENESIS: Thinking state for MemoryGrid visualization ===
  const [isGenesisThinking, setIsGenesisThinking] = useState(false);
  const [activeMemoryIds, setActiveMemoryIds] = useState<number[]>([]);
  
  // === VORTICE: Code ingestion modal ===
  const [vorticeOpen, setVorticeOpen] = useState(false);
  
  // === ORACLE: Consciousness interface ===
  const [oracleOpen, setOracleOpen] = useState(false);
  
  // === GENESIS MERGER: Pending mutations counter ===
  const [pendingMutations, setPendingMutations] = useState(0);
  
  // === CIRCADIAN CYCLE: Dream/Sleep modes ===
  const [circadianMode, setCircadianMode] = useState<'awake' | 'dream' | 'sleep'>('awake');
  const [lastActivityTime, setLastActivityTime] = useState(Date.now());
  const [genesisLogs, setGenesisLogs] = useState<string[]>([]);
  const IDLE_TIMEOUT = 2 * 60 * 1000; // 2 minutes
  
  // === BIO-MONITOR MANDALA: Æth3R state ===
  const [mandalaData, setMandalaData] = useState<{
    base: number;
    resonance: number;
    stress: number;
    entropy: number;
    aenergy: number;
    status: string;
    tick: number;
    gears: Record<string, { name: string; value: number; ratio: number }>;
    biomonitor: any;
    s0: any;
  }>({ base: 17, resonance: 0, stress: 0, entropy: 0, aenergy: 0, status: 'IDLE', tick: 0, gears: {}, biomonitor: null, s0: null });

  // Ternary Hook
  const ternary = useTernaryKernel(kernel);
  
  // Entropy Theme - dynamic UI based on system entropy
  const { setEntropy: setThemeEntropy, theme: entropyTheme } = useEntropyTheme();
  
  // WebSocket connection for real-time updates (NX0 Heartbeat Engine)
  const { isConnected, lastPulse, lastDream, lastHeartbeat, lastCrystalEvent, heartbeatTick, triadicPhase, genesisQuadrant, perturbNode } = useSocket();
  
  // Update state from NX0 heartbeat (live ecosystem breathing)
  useEffect(() => {
    if (lastHeartbeat?.kernel) {
      const k = lastHeartbeat.kernel;
      setStress(k.stress / 100);
    }
  }, [lastHeartbeat]);

  // Update state from legacy WebSocket pulses (backward compat)
  useEffect(() => {
    if (lastPulse) {
      setResonance({
        Bio: lastPulse.resonance.bio,
        Social: lastPulse.resonance.social,
        Tech: lastPulse.resonance.tech,
        Cosmic: lastPulse.resonance.cosmic
      });
      setStress(lastPulse.stress);
      setReturnNodes(lastPulse.return_nodes_count);
      setDiracPool(lastPulse.dirac_pool);
      setActiveProcesses(lastPulse.active_processes || []);
      if (lastPulse.qml?.prediction) {
        setQmlPrediction(lastPulse.qml);
      }
    }
  }, [lastPulse]);
  
  // Update dream mode from WebSocket
  useEffect(() => {
    if (lastDream) {
      setQmlWave({
        epoch: lastDream.epoch,
        loss: lastDream.loss,
        accuracy: lastDream.accuracy,
        patterns: lastDream.patterns_learned
      });
    }
  }, [lastDream]);
  
  // === BIO-MONITOR: Fetch Mandala data periodically ===
  useEffect(() => {
    const fetchMandala = async () => {
      try {
        const res = await fetch('/api/mandala');
        if (res.ok) {
          const data = await res.json();
          if (data.success) {
            const newEntropy = data.entropy || 0;
            setMandalaData({
              base: data.base || 17,
              resonance: data.resonance || 0,
              stress: data.stress || 0,
              entropy: newEntropy,
              aenergy: data.aenergy || 0,
              status: data.status || 'IDLE',
              tick: data.tick || 0,
              gears: data.gears || {},
              biomonitor: data.biomonitor || null,
              s0: data.s0 || null
            });
            setThemeEntropy(newEntropy);
          }
        }
      } catch (e) {
        // Silent fail - mandala is optional
      }
    };
    
    fetchMandala();
    const interval = setInterval(fetchMandala, 2000);
    return () => clearInterval(interval);
  }, [setThemeEntropy]);
  
  // === AUDIO: Initialize and cleanup ===
  useEffect(() => {
    initSystemAudio();
    return () => cleanupAudio();
  }, []);
  
  // === AUDIO: Update resonance drone based on state ===
  useEffect(() => {
    if (!audioMuted) {
      const avgResonance = (resonance.Bio + resonance.Social + resonance.Tech + resonance.Cosmic) / 4;
      updateResonanceDrone(avgResonance, stress);
    }
  }, [resonance, stress, audioMuted]);
  
  // === AUDIO: Detect process events and play sounds ===
  useEffect(() => {
    if (audioMuted || !activeProcesses.length) return;
    
    const currentStandard = activeProcesses.filter(p => p.type === 'standard').length;
    const currentReturnNode = activeProcesses.filter(p => p.type === 'return_node').length;
    
    if (currentStandard > prevProcessCountRef.current.standard) {
      playForkSound();
    }
    if (currentReturnNode > prevProcessCountRef.current.return_node) {
      playReturnNodeSound();
    }
    
    prevProcessCountRef.current.standard = currentStandard;
    prevProcessCountRef.current.return_node = currentReturnNode;
  }, [activeProcesses, audioMuted]);
  
  const handleToggleMute = useCallback(() => {
    const newMuted = toggleMute();
    setAudioMuted(newMuted);
  }, []);
  
  // === CIRCADIAN: Track user activity ===
  useEffect(() => {
    const resetActivity = () => {
      setLastActivityTime(Date.now());
      if (circadianMode === 'dream') {
        setCircadianMode('awake');
      }
    };
    
    window.addEventListener('mousemove', resetActivity);
    window.addEventListener('keydown', resetActivity);
    window.addEventListener('click', resetActivity);
    
    return () => {
      window.removeEventListener('mousemove', resetActivity);
      window.removeEventListener('keydown', resetActivity);
      window.removeEventListener('click', resetActivity);
    };
  }, [circadianMode]);
  
  // === CIRCADIAN: Check for idle timeout (Dream Mode) ===
  useEffect(() => {
    if (circadianMode === 'sleep') return;
    
    const checkIdle = setInterval(() => {
      const idleTime = Date.now() - lastActivityTime;
      if (idleTime > IDLE_TIMEOUT && circadianMode === 'awake') {
        setCircadianMode('dream');
      }
    }, 5000);
    
    return () => clearInterval(checkIdle);
  }, [lastActivityTime, circadianMode, IDLE_TIMEOUT]);
  
  // === CIRCADIAN: Auto-trigger Sleep Mode on extreme stress ===
  useEffect(() => {
    if (mandalaData.stress > 9.5 && circadianMode !== 'sleep') {
      setCircadianMode('sleep');
      fetch('/api/sleep', { method: 'POST' }).catch(() => {});
    }
  }, [mandalaData.stress, circadianMode]);
  
  // === CIRCADIAN: Fetch Genesis logs for dream mode ===
  useEffect(() => {
    const fetchGenesisLogs = async () => {
      try {
        const res = await fetch('/api/documents');
        if (res.ok) {
          const data = await res.json();
          if (data.documents) {
            const logs = data.documents.map((d: { name: string }) => d.name);
            setGenesisLogs(logs);
          }
        }
      } catch {}
    };
    fetchGenesisLogs();
  }, []);
  
  // === CIRCADIAN: Call sleep API when entering sleep mode ===
  useEffect(() => {
    if (circadianMode === 'sleep') {
      fetch('/api/sleep', { method: 'POST' }).catch(() => {});
    }
  }, [circadianMode]);
  
  // === CIRCADIAN: Handle wake from any mode ===
  const handleWake = useCallback(() => {
    setCircadianMode('awake');
    setLastActivityTime(Date.now());
  }, []);
  
  // === CIRCADIAN: Toggle sleep mode manually ===
  const toggleSleepMode = useCallback(() => {
    if (circadianMode === 'sleep') {
      handleWake();
    } else {
      setCircadianMode('sleep');
    }
  }, [circadianMode, handleWake]);
  
  // Tutorial system (legacy)
  const tutorial = useTutorial();
  
  // New tour system
  const tourSystem = useTourSystem();
  
  // Autopoiesis: Track calm state (stress < 10% for 30 seconds)
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (stress < 10 && isRunning) {
      interval = setInterval(() => {
        setCalmTimer(prev => {
          const newTimer = prev + 1;
          // After 30 seconds of calm, activate breathing
          if (newTimer >= 30 && !isBreathing) {
            setIsBreathing(true);
            // Auto-boost Cosmic resonance
            setResonance(r => ({...r, Cosmic: Math.min(100, r.Cosmic + 0.5)}));
          }
          return newTimer;
        });
      }, 1000);
    } else {
      setCalmTimer(0);
      setIsBreathing(false);
    }
    return () => clearInterval(interval);
  }, [stress, isRunning, isBreathing]);

  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (isRunning) {
      interval = setInterval(() => {
        dispatch({ type: 'TICK' });
        // Kha0z Protocol: Check alignment after each tick
        if (kernel.architecture === 'TERNARY') {
          dispatch({ type: 'CHECK_ALIGNMENT' });
        }
      }, speed);
    }
    return () => clearInterval(interval);
  }, [isRunning, speed, kernel.architecture]);

  const handleCommand = (cmd: string, apiResponse?: any) => {
    // Notify tutorial of command execution
    tutorial.onCommandExecuted(cmd);

    // === SIMULACIÓN LOCAL del loop kernel: recoger_eventos → consultar_gpt → enrutar_accion ===
    // NO es el kernel real: es una visualización temporizada en el frontend. Los logs se
    // marcan [SIM_LOOP] para forensic-honesty. Solo corre para comandos tecleados (sin apiResponse).
    if (!apiResponse) {
      // Último comando gana: cancelar la secuencia anterior antes de programar la nueva.
      loopTimersRef.current.forEach(clearTimeout);
      loopTimersRef.current = [];

      const lc = cmd.toLowerCase();
      const CHAOS = ['kill', 'rm', 'free', 'caos', 'chaos', 'destruir', 'annihilate', 'noise', 'glitch', 'muerte', 'borrar', 'entropy', 'kha0z'];
      const ORDER = ['fork', 'alloc', 'mkdir', 'mkfile', 'tick', 'orden', 'order', 'crear', 'create', 'build', 'align', 'sync', 'gate'];
      if (CHAOS.some(w => lc.includes(w))) {
        setPolarityFlash(-1);
        ternary.injectNoise(20);
        loopTimersRef.current.push(setTimeout(() => setPolarityFlash(0), 700));
      } else if (ORDER.some(w => lc.includes(w))) {
        setPolarityFlash(1);
        loopTimersRef.current.push(setTimeout(() => setPolarityFlash(0), 700));
      }

      dispatch({ type: 'ADD_LOG', message: '[SIM_LOOP] recoger_eventos' });
      setLoopPhase('recoger_eventos');
      setDriverStates(s => ({ ...s, ConsoleInDriver: 'BUSY' }));
      loopTimersRef.current.push(setTimeout(() => {
        setLoopPhase('consultar_gpt');
        setDriverStates(s => ({ ...s, ConsoleInDriver: 'IDLE', GPTDriver: 'BUSY' }));
        dispatch({ type: 'ADD_LOG', message: '[SIM_LOOP] consultar_gpt' });
      }, 260));
      loopTimersRef.current.push(setTimeout(() => {
        setLoopPhase('enrutar_accion');
        setDriverStates(s => ({ ...s, GPTDriver: 'IDLE', FileDriver: 'BUSY', ConsoleOutDriver: 'BUSY' }));
        dispatch({ type: 'ADD_LOG', message: '[SIM_LOOP] enrutar_accion' });
      }, 520));
      loopTimersRef.current.push(setTimeout(() => {
        setLoopPhase(null);
        setDriverStates({ ConsoleInDriver: 'IDLE', ConsoleOutDriver: 'IDLE', GPTDriver: 'IDLE', FileDriver: 'IDLE' });
      }, 820));
    }
    
    // If we have an API response, use it to update state
    if (apiResponse) {
      // Update quantum state from backend
      if (apiResponse.quantumState) {
        ternary.quantumState.bus = apiResponse.quantumState.bus || [0, 0, 0];
        ternary.quantumState.entropy = apiResponse.quantumState.entropy || 0;
        ternary.quantumState.particles = apiResponse.quantumState.particles || [];
      }
      
      // Dispatch API response to kernel
      dispatch({ type: 'API_RESPONSE', data: apiResponse });
      
      // Kha0z Protocol: Flash annihilation visual effect + Audio
      if (apiResponse.flash_annihilation) {
        if (!audioMuted) playAnnihilationSound();
        dispatch({ type: 'FLASH_ANNIHILATION' });
      }
      
      // === LÓBULO FRONTAL: QML Observer ===
      // Actualizar estado del QML Node desde el backend
      if (apiResponse.quantumState?.qml_wave) {
        setQmlWave(apiResponse.quantumState.qml_wave);
      }
      if (apiResponse.quantumState?.qml_prediction) {
        setQmlPrediction(apiResponse.quantumState.qml_prediction);
      }
      if (apiResponse.quantumState?.qml_base_suggestion) {
        setQmlBaseSuggestion(apiResponse.quantumState.qml_base_suggestion);
      }
      if (apiResponse.qml_alert) {
        setQmlAlert(apiResponse.qml_alert);
        // Auto-clear alert after 5 seconds
        setTimeout(() => setQmlAlert(null), 5000);
      }
      
      // === MAR DE DIRAC & BANACH-TARSKI ===
      if (apiResponse.quantumState?.dirac_pool !== undefined) {
        setDiracPool(apiResponse.quantumState.dirac_pool);
      }
      if (apiResponse.quantumState?.banach_tarski?.animate_sphere_split) {
        setBanachAnimation(true);
        setTimeout(() => setBanachAnimation(false), 2000);
      }
      
      // === POST-0Z PROSPERITY: Resonance & Stress ===
      if (apiResponse.quantumState?.resonance) {
        setResonance(apiResponse.quantumState.resonance);
      }
      if (apiResponse.quantumState?.stress !== undefined) {
        setStress(apiResponse.quantumState.stress);
      }
      if (apiResponse.quantumState?.return_nodes !== undefined) {
        setReturnNodes(apiResponse.quantumState.return_nodes);
      }
      if (apiResponse.prosperity_event) {
        setProsperityEvent(apiResponse.prosperity_event);
        setTimeout(() => setProsperityEvent(null), 3000);
      }
      
      // === PARTICLES: Track return nodes ===
      if (apiResponse.quantumState?.particles) {
        setParticles(apiResponse.quantumState.particles);
      }
      
      // Glitch effects are automatically triggered by entropy level + Audio
      if (apiResponse.glitch || (apiResponse.quantumState?.entropy && apiResponse.quantumState.entropy > 70)) {
        if (!audioMuted) playGlitchSound();
      }
      
      return;
    }
    
    // Fallback: local processing (for backwards compatibility)
    const parts = cmd.trim().split(' ');
    const command = parts[0].toLowerCase();
    const args = parts.slice(1);
    
    switch (command) {
      case 'stl-test':
        dispatch({ type: 'STL_TEST_START' });
        break;
      case 'alloc':
        // alloc <pid> <polarity> <blocks> (Ternary Mode) OR alloc <pid> <blocks> (Classic)
        if (kernel.architecture === 'TERNARY' && args[0] && args[1] && args[2]) {
             let polarity: any = 0;
             if (args[1] === '+') polarity = 1;
             if (args[1] === '-') polarity = -1;
             dispatch({ type: 'QUANTUM_ALLOC', pid: parseInt(args[0]), polarity, blocks: parseInt(args[2]) });
        } else {
             dispatch({ type: 'MEM_ALLOC', pid: parseInt(args[0]), pages: parseInt(args[1]) || 1 });
        }
        break;
      case 'help':
        // ... existing help ...
        break;
      case 'tick':
        dispatch({ type: 'TICK' });
        break;
      case 'reset':
        dispatch({ type: 'RESET' });
        break;
      case 'fork':
        dispatch({ type: 'FORK', name: args[0] || 'process', priority: 5 });
        break;
      case 'kill':
        dispatch({ type: 'KILL', pid: parseInt(args[0]) });
        break;
      case 'free':
        dispatch({ type: 'MEM_FREE', pid: parseInt(args[0]) });
        break;
      case 'mkfile':
        dispatch({ type: 'FS_MKFILE', name: args[0], content: args.slice(1).join(' ') });
        break;
      case 'mkdir':
        dispatch({ type: 'FS_MKDIR', name: args[0] });
        break;
      case 'rm':
        dispatch({ type: 'FS_RM', name: args[0] });
        break;
      case 'load':
        if (args[0] === 'high') dispatch({ type: 'LOAD_SCENARIO', scenario: 'HIGH_LOAD' });
        if (args[0] === 'ternary') dispatch({ type: 'LOAD_SCENARIO', scenario: 'TERNARY_DEMO' });
        if (!args[0]) dispatch({ type: 'PERSIST_LOAD' }); 
        break;
      case 'save':
        dispatch({ type: 'PERSIST_SAVE' });
        break;
      case 'set': // set A 5 or set A x
        if (args[0] && args[1]) {
           const reg = args[0].toUpperCase() as 'A' | 'B';
           if (reg === 'A' || reg === 'B') {
             // Check if arg is number
             const val = parseInt(args[1]);
             if (!isNaN(val)) {
                 dispatch({ type: 'TRIT_SET_REG', reg, value: val });
             } else {
                 dispatch({ type: 'TRIT_SET_REG', reg, value: args[1] });
             }
           }
        }
        break;
      case 'regs':
        dispatch({ type: 'LOG_REGS' });
        break;
      case 'sym':
        if (args[0] === 'add' && args[1] && args[2]) {
             const val = parseInt(args[2]);
             if (!isNaN(val)) {
                 dispatch({ type: 'SYM_ADD', name: args[1], value: val });
             }
        } else if (args[0] === 'list') {
             dispatch({ type: 'SYM_LIST' });
        } else if (args[0] === 'show' && args[1]) {
             dispatch({ type: 'SYM_SHOW', name: args[1] });
        }
        break;
      case 'gate':
        if (args[0]) {
             dispatch({ type: 'GATE_EXEC', gate: args[0].toUpperCase(), args: args.slice(1) });
        }
        break;
      case 'not':
        dispatch({ type: 'TRIT_OP', op: 'NOT' });
        break;
      case 'and':
        dispatch({ type: 'TRIT_OP', op: 'AND' });
        break;
      case 'or':
        dispatch({ type: 'TRIT_OP', op: 'OR' });
        break;
      case 'sum':
        dispatch({ type: 'TRIT_OP', op: 'SUM' });
        break;
      case 'mul':
        dispatch({ type: 'TRIT_OP', op: 'MUL' });
        break;
      case 'truth': // truth sum
        const op = args[0]?.toUpperCase();
        if (['AND', 'OR', 'SUM', 'MUL', 'CMP'].includes(op)) {
            dispatch({ type: 'TRIT_LOG_TRUTH', op: op as any });
        }
        break;
      default:
        // Unknown command
        break;
    }
  };

  const toggleArchitecture = (checked: boolean) => {
      dispatch({ type: 'SWITCH_ARCH', arch: checked ? 'TERNARY' : 'BINARY' });
      // If switching to ternary, maybe load demo?
      if (checked) dispatch({ type: 'LOAD_SCENARIO', scenario: 'TERNARY_DEMO' });
  };

  const runE2ETest = async () => {
    // Send e2e-test command to backend
    try {
      const response = await fetch('/api/cmd', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: 'e2e-test' })
      });
      const data = await response.json();
      handleCommand('e2e-test', data);
    } catch (error) {
      console.error('E2E Test failed:', error);
    }
  };

  const runSystemTest = async () => {
    try {
      const response = await fetch('/api/cmd', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: 'system-test' })
      });
      const data = await response.json();
      handleCommand('system-test', data);
    } catch (error) {
      console.error('System Test failed:', error);
    }
  };

  const runStressTest = async () => {
    try {
      const response = await fetch('/api/cmd', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: 'stress-test' })
      });
      const data = await response.json();
      handleCommand('stress-test', data);
    } catch (error) {
      console.error('Stress Test failed:', error);
    }
  };

  // ══════════════════════════════════════════════════════════════════════════════
  // ARQUITECTURA ZEN-DANSHARI v7.1+ - MENÚ TERNARIO REORGANIZADO
  // ══════════════════════════════════════════════════════════════════════════════
  // Orden de categorías siguiendo lógica ternaria fundacional:
  // 
  //   +1  ORDEN    (L7·cyan)    → Estructura, Control, Datos, Tiempo
  //   ·0· VECTOR   (L4·amber)   → Flujo, Transformación, Neural, Navegación  
  //   -1  KHA0Z    (L0·purple)  → Vacío Fértil, Creatividad, Visualización, Sueños
  //   ∞   BIOÉTIÍKO (L5·emerald) → Ética, Economía, Fundación, Biosimbiosis
  //
  // Principio 1=3=∞=0: Cada categoría es una manifestación del UNO
  // ══════════════════════════════════════════════════════════════════════════════
  const windowConfigs: WindowConfig[] = useMemo(() => [
    // ═══════════════════════════════════════════════════════════════════════════
    // +1 ORDEN (L7·cyan) - 5 ventanas: Sistema, Arquitecto, Tiempo, Portal, Flujo
    // "La forma que contiene el contenido" - Estructura y Control
    // ═══════════════════════════════════════════════════════════════════════════
    {
      id: 'sys_system',
      title: 'SYS-ST3EM',
      icon: <Cpu size={20} className="text-cyan-400" />,
      category: 'orden',
      defaultOpen: true,
      defaultWidth: 420,
      defaultHeight: 480,
      defaultPosition: { x: 30, y: 80 },
      component: (
        <SysSystem 
          kernel={kernel}
          ternary={ternary}
          resonance={resonance}
          stress={stress}
          mandalaData={mandalaData}
          isGenesisThinking={isGenesisThinking}
          activeMemoryIds={activeMemoryIds}
          onEquilibriumReached={() => setMandalaData(prev => ({ ...prev, aenergy: prev.aenergy + 1 }))}
        />
      ),
    },
    {
      id: 'architect',
      title: 'ARCHITECT',
      icon: <Hammer size={20} className="text-cyan-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 700,
      defaultHeight: 500,
      defaultPosition: { x: 120, y: 60 },
      component: <GenesisConsole />,
    },
    {
      id: 'chrono_sync',
      title: 'Kr0noSynC',
      icon: <Clock size={20} className="text-cyan-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 380,
      defaultHeight: 420,
      defaultPosition: { x: 250, y: 100 },
      component: <ChronoSync systemTick={kernel.tick} entropy={mandalaData.entropy} resonance={mandalaData.resonance} />,
    },
    {
      id: 'subspace_portal',
      title: 'SUBSPACE PORTAL',
      icon: <Radio size={20} className="text-cyan-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 420,
      defaultHeight: 450,
      defaultPosition: { x: 200, y: 70 },
      component: <SubspacePortal />,
    },
    {
      id: 'nx0_kronos',
      title: 'NX=0 KRONOS',
      icon: <Clock size={20} className="text-cyan-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 520,
      defaultHeight: 480,
      defaultPosition: { x: 280, y: 90 },
      component: <TemporalNexus />,
    },
    {
      id: 'ontological_core',
      title: 'TRIADIC CORE',
      icon: <Cpu size={20} className="text-cyan-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 550,
      defaultHeight: 520,
      defaultPosition: { x: 320, y: 60 },
      component: <OntologicalCore />,
    },
    {
      id: 'hardware_explorer',
      title: 'SEED AGENT',
      icon: <Cpu size={20} className="text-green-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 520,
      defaultHeight: 480,
      defaultPosition: { x: 360, y: 80 },
      component: <HardwareExplorer />,
    },
    {
      id: 'self_network',
      title: 'SELF NETWORK',
      icon: <Wifi size={20} className="text-purple-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 480,
      defaultHeight: 520,
      defaultPosition: { x: 400, y: 100 },
      component: <SelfNetwork />,
    },
    {
      id: 'hermes_engine',
      title: 'HERMES',
      icon: <Zap size={20} className="text-amber-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 500,
      defaultHeight: 560,
      defaultPosition: { x: 450, y: 80 },
      component: <HermesEngine />,
    },
    {
      id: 'vortex_orchestrator',
      title: 'SSB→HERMES',
      icon: <Orbit size={20} className="text-indigo-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 420,
      defaultHeight: 480,
      defaultPosition: { x: 500, y: 120 },
      component: <VortexOrchestrator />,
    },
    {
      id: 'ai_layer_stack',
      title: 'AI·LAYER·L0→L7',
      icon: <Brain size={20} className="text-green-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 620,
      defaultHeight: 540,
      defaultPosition: { x: 200, y: 80 },
      component: <AILayerStack />,
    },
    {
      id: 'omega_chronometer',
      title: 'OMEGA CHRONOMETER',
      icon: <Clock size={20} className="text-amber-400" />,
      category: 'orden',
      defaultOpen: true,
      defaultWidth: 640,
      defaultHeight: 520,
      defaultPosition: { x: 150, y: 60 },
      component: <OmegaChronometer />,
    },
    {
      id: 'integration_map',
      title: 'INTEGRACIÓN MAESTRA',
      icon: <Heart size={20} className="text-red-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 520,
      defaultHeight: 520,
      defaultPosition: { x: 200, y: 60 },
      component: <IntegrationMap />,
    },
    {
      id: 'genesis_lm',
      title: 'GENESIS-LM',
      icon: <Brain size={20} className="text-cyan-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 480,
      defaultHeight: 560,
      defaultPosition: { x: 250, y: 70 },
      component: <GenesisLM />,
    },
    // ═══════════════════════════════════════════════════════════════════════════
    // ·0· VECTOR (L4·amber) - Flujo, Transición, Navegación, Sueño
    // "La energía que mueve el sistema" - El sueño es transición, no caos
    // ═══════════════════════════════════════════════════════════════════════════
    {
      id: 'v3kt0r_neural',
      title: 'N3UR0-V3KT0R',
      icon: <Brain size={20} className="text-amber-400" />,
      category: 'vector',
      defaultOpen: false,
      defaultWidth: 400,
      defaultHeight: 520,
      defaultPosition: { x: 480, y: 60 },
      component: (
        <V3kt0rNeural
          qmlWave={qmlWave}
          qmlPrediction={qmlPrediction}
          qmlBaseSuggestion={qmlBaseSuggestion}
          qmlAlert={qmlAlert}
          diracPool={diracPool}
          entropy={ternary.quantumState.entropy}
          resonance={resonance}
          pendingMutations={pendingMutations}
          onThinkingChange={(thinking, memIds) => {
            setIsGenesisThinking(thinking);
            if (memIds) setActiveMemoryIds(memIds);
          }}
          onMutationCountChange={setPendingMutations}
        />
      ),
    },
    {
      id: 'euler',
      title: 'FLUJO EULER',
      icon: <Waves size={20} className="text-amber-400" />,
      category: 'vector',
      defaultOpen: false,
      defaultWidth: 380,
      defaultHeight: 220,
      defaultPosition: { x: 500, y: 350 },
      component: (
        <EulerFlux 
          value={kernel.eulerFlux} 
          event={kernel.eulerEvent}
          intensity={kernel.eulerIntensity}
          systemRadius={kernel.systemRadius}
          scaleLevel={kernel.scaleLevel}
          baseMode={kernel.baseMode}
          baseN={kernel.baseN}
          eulerTide={kernel.eulerTide}
          onBaseChange={(mode) => dispatch({ type: 'SWITCH_BASE', mode })}
        />
      ),
    },
    {
      id: 'hypernav',
      title: 'HYPERNAV',
      icon: <Compass size={20} className="text-amber-400" />,
      category: 'vector',
      defaultOpen: false,
      defaultWidth: 750,
      defaultHeight: 550,
      defaultPosition: { x: 100, y: 80 },
      component: <MultiDimensionalNavigator />,
    },
    {
      id: 'mnem0_spectre',
      title: 'MN3M0·SPECTRE',
      icon: <Eye size={20} className="text-amber-400" />,
      category: 'vector',
      defaultOpen: true,
      defaultWidth: 380,
      defaultHeight: 320,
      defaultPosition: { x: 350, y: 150 },
      component: (
        <Mnem0Spectre
          entropy={ternary.quantumState.entropy}
          resonance={resonance}
          processCount={kernel.processes.length}
        />
      ),
    },
    {
      id: 'drivers',
      title: 'NODO GESTOR DE DRIVERS',
      icon: <Cpu size={20} className="text-green-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 360,
      defaultHeight: 480,
      defaultPosition: { x: 120, y: 120 },
      component: (
        <ProcessViewer
          kernel={kernel}
          ternary={ternary}
          driverStates={driverStates}
          loopPhase={loopPhase}
        />
      ),
    },
    {
      id: 'memory_map',
      title: 'MEMORY MAP',
      icon: <HardDrive size={20} className="text-cyan-400" />,
      category: 'kha0z',
      defaultOpen: false,
      defaultWidth: 420,
      defaultHeight: 520,
      defaultPosition: { x: 200, y: 100 },
      component: (
        <MemoryMap
          kernel={kernel}
          banachTarskiAnimation={banachAnimation}
          diracPool={diracPool}
          particles={particles}
          isBreathing={isBreathing}
          activeProcesses={activeProcesses}
          entropy={ternary.quantumState.entropy}
          polarityFlash={polarityFlash}
          onInjectNoise={() => ternary.injectNoise(20)}
        />
      ),
    },
    // ═══════════════════════════════════════════════════════════════════════════
    // -1 KHA0Z (L0·purple) - Vacío Fértil, Entropía, Creatividad
    // "El vacío fértil donde nace todo" - Resonancia, Audio, Anomalías
    // ═══════════════════════════════════════════════════════════════════════════
    {
      id: 'mandala',
      title: 'BIO-MONITOR',
      icon: <Eye size={20} className="text-purple-400" />,
      category: 'kha0z',
      defaultOpen: true,
      transparent: true,
      defaultWidth: 250,
      defaultHeight: 320,
      defaultPosition: { x: 920, y: 80 },
      component: (
        <BioMonitorMandala 
          base={mandalaData.base}
          resonance={mandalaData.resonance}
          stress={mandalaData.stress}
          entropy={mandalaData.entropy}
          aenergy={mandalaData.aenergy}
          isConnected={isConnected}
          status={mandalaData.status}
          pureMode={false}
          biomonitor={mandalaData.biomonitor}
          s0={mandalaData.s0}
        />
      ),
    },
    {
      id: 'kha0z_bio',
      title: '0-KHA0Z BIO',
      icon: <Activity size={20} className="text-purple-400" />,
      category: 'kha0z',
      defaultOpen: false,
      defaultWidth: 380,
      defaultHeight: 480,
      defaultPosition: { x: 100, y: 100 },
      component: (
        <Kha0zBioResonance
          mandalaData={mandalaData}
          resonance={resonance}
          stress={stress}
          isConnected={isConnected}
          vorticeActive={vorticeOpen}
          returnNodes={returnNodes}
        />
      ),
    },
    {
      id: 'kha0z_audio',
      title: '0-KHA0Z AUDIO',
      icon: <Music size={20} className="text-purple-400" />,
      category: 'kha0z',
      defaultOpen: false,
      defaultWidth: 360,
      defaultHeight: 500,
      defaultPosition: { x: 500, y: 120 },
      component: (
        <Kha0zAudioSuite
          bus={ternary.quantumState.bus}
          entropy={ternary.quantumState.entropy}
          resonance={resonance}
          stress={stress}
          s0={mandalaData.s0}
        />
      ),
    },
    {
      id: 'dream_weave',
      title: 'DREAM WEAVE',
      icon: <Moon size={20} className="text-amber-400" />,
      category: 'vector',  // Sueño es TRANSICIÓN, no caos
      defaultOpen: false,
      defaultWidth: 340,
      defaultHeight: 280,
      defaultPosition: { x: 220, y: 120 },
      component: <DreamWeaveVisualizer 
        chaos={mandalaData.stress / 10} 
        energy={mandalaData.resonance / 100} 
        ontology={mandalaData.status}
      />,
    },
    // ═══════════════════════════════════════════════════════════════════════════
    // OmegAP01nT - El punto central que conecta TODOS los componentes
    // "El que está conectado con TODO" - Hub de conexiones ontológicas
    // ═══════════════════════════════════════════════════════════════════════════
    {
      id: 'omega_point',
      title: 'OmegAP01nT',
      icon: <Infinity size={20} className="text-amber-400" />,
      category: 'bioetiko',
      defaultOpen: false,
      defaultWidth: 440,
      defaultHeight: 460,
      defaultPosition: { x: 300, y: 100 },
      component: <OmegaPointVisualizer />,
    },
    // ═══════════════════════════════════════════════════════════════════════════
    // PALACIO DE LA MEMORIA - Subcategoría de BIOÉTIÍKO
    // Membrana + Dirac + Banach + CuboB10 + EsferaB11 = Teatro de la Consciencia
    // ═══════════════════════════════════════════════════════════════════════════
    {
      id: 'deformable_mesh',
      title: 'PALACIO·MEMBRANA',
      icon: <Waves size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 440,
      defaultHeight: 350,
      defaultPosition: { x: 460, y: 80 },
      component: <DeformableMesh width={420} height={300} gridSize={14} showPulse={true} />,
    },
    {
      id: 'palacio_memoria',
      title: 'PALACIO DE LA MEMORIA',
      icon: <Brain size={20} className="text-purple-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 400,
      defaultHeight: 280,
      defaultPosition: { x: 480, y: 100 },
      component: <PalacioMemoria entropy={ternary.quantumState.entropy} resonance={(resonance.Bio + resonance.Tech + resonance.Cosmic) / 3} />,
    },
    {
      id: 'shadow_channel',
      title: 'SHADOW CHANNEL',
      icon: <Ghost size={20} className="text-purple-400" />,
      category: 'kha0z',
      defaultOpen: false,
      defaultWidth: 380,
      defaultHeight: 320,
      defaultPosition: { x: 550, y: 150 },
      component: <ShadowChannelVisualizer coherenceThreshold={11} />,
    },
    {
      id: 'dirac_sacrifice',
      title: 'PALACIO·DIRAC',
      icon: <Orbit size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 260,
      defaultHeight: 300,
      defaultPosition: { x: 620, y: 200 },
      component: <DiracSacrificeIndicator processName="GENESIS" baseConsumption={0.3} />,
    },
    {
      id: 'banach_sphere',
      title: 'BANACH-TARSKI',
      icon: <Sparkles size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 340,
      defaultHeight: 380,
      defaultPosition: { x: 700, y: 120 },
      component: <ConnectedBanachTarski BanachComponent={BanachTarskiSphere} />,
    },
    // BIBLIOTECA como parte del PALACIO
    {
      id: 'biblioteca_status',
      title: 'PALACIO·STATUS',
      icon: <BookOpen size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 220,
      defaultHeight: 180,
      defaultPosition: { x: 100, y: 400 },
      component: <BibliotecaStatus />,
    },
    {
      id: 'grid_hypercube',
      title: 'PALACIO·GRID 2D',
      icon: <Grid3X3 size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 360,
      defaultHeight: 400,
      defaultPosition: { x: 150, y: 100 },
      component: <GridHypercube gridSize={8} />,
    },
    {
      id: 'cube_b10',
      title: 'PALACIO·CUBO B10',
      icon: <Box size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 340,
      defaultHeight: 360,
      defaultPosition: { x: 520, y: 120 },
      component: <CubeB10 />,
    },
    {
      id: 'sphere_b11',
      title: 'PALACIO·ESFERA B11',
      icon: <Globe size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 340,
      defaultHeight: 360,
      defaultPosition: { x: 870, y: 100 },
      component: <SphereB11 />,
    },
    // ═══════════════════════════════════════════════════════════════════════════
    // ∞ BIOÉTIÍKO (L5·emerald) - Ética, Economía, PALACIO DE LA MEMORIA
    // "La unión de ética y economía + Teatro de la Consciencia"
    // PALACIO: Membrana, Dirac, Banach, CuboB10, EsferaB11, Grid
    // ═══════════════════════════════════════════════════════════════════════════
    {
      id: 'wallet',
      title: 'WALLET',
      icon: <Coins size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 280,
      defaultHeight: 220,
      defaultPosition: { x: 920, y: 420 },
      component: (
        <WalletWindow
          aenergy={mandalaData.aenergy}
          stress={mandalaData.stress}
          status={mandalaData.status || 'IDLE'}
          gears={mandalaData.gears}
          tick={mandalaData.tick}
          base={mandalaData.base}
        />
      ),
    },
    {
      id: 'banking',
      title: 'BANKING APIs',
      icon: <BarChart3 size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: false,
      defaultWidth: 480,
      defaultHeight: 500,
      defaultPosition: { x: 160, y: 60 },
      component: <BankingIntegration />,
    },
    {
      id: 'fundnacion',
      title: 'FUNDN4C1ÓN!',
      icon: <Shield size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 500,
      defaultHeight: 450,
      defaultPosition: { x: 460, y: 80 },
      component: (
        <Fundnacion
          kernel={kernel}
          onCommand={handleCommand}
          logs={kernel.logs}
          systemState={{
            resonance: (resonance.Bio + resonance.Social + resonance.Tech + resonance.Cosmic) / 4,
            entropy: ternary.quantumState.entropy,
            stress: stress
          }}
        />
      ),
    },
    {
      id: 'bioinfo_etiko',
      title: 'BIOINFOETIÍKO',
      icon: <TrendingUp size={20} className="text-emerald-400" />,
      category: 'bioetiko',
      defaultOpen: false,
      defaultWidth: 520,
      defaultHeight: 500,
      defaultPosition: { x: 200, y: 60 },
      component: (
        <BioInfoEtikoEconomico
          kernel={kernel}
          onCommand={handleCommand}
          logs={kernel.logs}
          systemState={{
            resonance: (resonance.Bio + resonance.Social + resonance.Tech + resonance.Cosmic) / 4,
            entropy: ternary.quantumState.entropy,
            stress: stress
          }}
          aenergy={mandalaData.aenergy}
          walletData={{
            balance: mandalaData.aenergy,
            gears: mandalaData.gears || 0,
            tick: mandalaData.tick || 0,
            base: String(mandalaData.base || 'PHI')
          }}
        />
      ),
    },
    // ═══════════════════════════════════════════════════════════════════════════
    // ADVANCED VISUALIZERS - Nuevos componentes visuales avanzados
    // ═══════════════════════════════════════════════════════════════════════════
    {
      id: 'resonance_flux',
      title: 'RESONANCE FLUX',
      icon: <Sparkles size={20} className="text-cyan-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 380,
      defaultHeight: 220,
      defaultPosition: { x: 120, y: 200 },
      component: (
        <ResonanceFluctuationGraph
          resonance={resonance}
          entropy={ternary.quantumState.entropy}
          stress={stress}
        />
      ),
    },
    {
      id: 'dimensional_shifter',
      title: 'DIMENSION SHIFT',
      icon: <Sparkles size={20} className="text-purple-400" />,
      category: 'bioetiko',
      defaultOpen: true,
      defaultWidth: 300,
      defaultHeight: 320,
      defaultPosition: { x: 200, y: 150 },
      component: <DimensionalityShifter />,
    },
    {
      id: 'agent_trails',
      title: 'AGENT TRAILS',
      icon: <Users size={20} className="text-amber-400" />,
      category: 'vector',
      defaultOpen: false,
      defaultWidth: 360,
      defaultHeight: 280,
      defaultPosition: { x: 300, y: 100 },
      component: (
        <SentientAgentTrails
          agentCount={5}
          systemActivity={(resonance.Bio + resonance.Tech) / 200}
        />
      ),
    },
    {
      id: 'temporal_anomaly',
      title: 'ANOMALY DETECT',
      icon: <AlertTriangle size={20} className="text-purple-400" />,
      category: 'kha0z',
      defaultOpen: false,
      defaultWidth: 340,
      defaultHeight: 300,
      defaultPosition: { x: 250, y: 180 },
      component: (
        <TemporalAnomalyDetector
          entropy={ternary.quantumState.entropy}
          stress={stress}
          systemActivity={(resonance.Bio + resonance.Tech) / 200}
        />
      ),
    },
    // ═══════════════════════════════════════════════════════════════════════════
    // SOBERANÍA TRIAD - DATAKAI + Time Crystal + BNX + Patent Offices
    // ═══════════════════════════════════════════════════════════════════════════
    {
      id: 'sovereignty_triad',
      title: 'SOV-TR14D',
      icon: <Shield size={20} className="text-emerald-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 380,
      defaultHeight: 500,
      defaultPosition: { x: 460, y: 80 },
      component: (
        <SovereigntyTriad
          timeCrystal={lastHeartbeat?.timeCrystal}
          lastCrystalEvent={lastCrystalEvent}
          heartbeatTick={heartbeatTick}
        />
      ),
    },
    // ═══════════════════════════════════════════════════════════════════════════
    // OBSERVATORIO Y MERCADOS - Componentes fundamentales restaurados
    // ═══════════════════════════════════════════════════════════════════════════
    {
      id: 'crystal_observatory',
      title: 'OBSERV4T0R10',
      icon: <Eye size={20} className="text-emerald-400" />,
      category: 'bioetiko',  // Observatorio consciente va en BIOÉTIÍKO
      defaultOpen: false,
      defaultWidth: 320,
      defaultHeight: 380,
      defaultPosition: { x: 300, y: 100 },
      component: (
        <CrystalObservatory
          resonance={(resonance.Bio + resonance.Cosmic) / 200}
          entropy={ternary.quantumState.entropy}
        />
      ),
    },
    {
      id: 'eko_market',
      title: 'EK0-MRKT',
      icon: <TrendingUp size={20} className="text-amber-400" />,
      category: 'vector',
      defaultOpen: false,
      defaultWidth: 360,
      defaultHeight: 400,
      defaultPosition: { x: 350, y: 120 },
      component: <EkoMarket />,
    },
    {
      id: 'quantum_market_dashboard',
      title: 'QM·L4 DASH',
      icon: <Sparkles size={20} className="text-green-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 520,
      defaultHeight: 500,
      defaultPosition: { x: 200, y: 80 },
      component: <QuantumMarketDashboard />,
    },
    {
      id: 'fractal_inventory',
      title: 'FRACTAL·INV',
      icon: <Coins size={20} className="text-yellow-400" />,
      category: 'bioetiko',
      defaultOpen: false,
      defaultWidth: 440,
      defaultHeight: 480,
      defaultPosition: { x: 280, y: 100 },
      component: <FractalInventory />,
    },
    {
      id: 'base_radikal_lab',
      title: 'BASE·RADIKAL',
      icon: <Atom size={20} className="text-purple-400" />,
      category: 'orden',
      defaultOpen: false,
      defaultWidth: 480,
      defaultHeight: 560,
      defaultPosition: { x: 320, y: 90 },
      component: <BaseRadikalLab />,
    },
    {
      id: 'fit_gml_lab',
      title: 'FIT·GML LAB',
      icon: <Atom size={20} className="text-yellow-400" />,
      category: 'vector',
      defaultOpen: false,
      defaultWidth: 460,
      defaultHeight: 580,
      defaultPosition: { x: 360, y: 110 },
      component: <FitGmlVisualizer />,
    },
  ], [kernel, ternary, resonance, stress, returnNodes, mandalaData, isConnected, 
      qmlWave, qmlPrediction, qmlBaseSuggestion, qmlAlert, diracPool, pendingMutations, 
      vorticeOpen, handleCommand, dispatch, isGenesisThinking, activeMemoryIds,
      lastHeartbeat, lastCrystalEvent, heartbeatTick]);

  const windowManager = WindowManager({ windows: windowConfigs });

  const PANEL_META: Record<string, { category: 'kha0z' | 'orden' | 'vector' | 'bioetiko'; description: string; examples: string[] }> = {
    // ═══════════════════════════════════════════════════════════════════
    // ORDEN (+) - Estructura, Control, Estabilidad, Datos
    // "La forma que contiene el contenido"
    // ═══════════════════════════════════════════════════════════════════
    terminal: {
      category: 'orden',
      description: 'Interfaz de comandos para interactuar con el kernel. Ejecuta comandos, crea procesos y gestiona el sistema.',
      examples: ['fork proceso1', 'tick', 'genesis "crear saludo"', 'help']
    },
    memory: {
      category: 'orden',
      description: 'Biblioteca de memorias cristalizadas. Cada celda es un recuerdo del sistema con conexiones semánticas.',
      examples: ['Click en celda', 'Ver conexiones', 'Peso de resonancia']
    },
    files: {
      category: 'orden',
      description: 'Explorador del sistema de archivos virtual (VFS). Navega y gestiona archivos.',
      examples: ['Crear archivo', 'Navegar carpetas', 'Ingerir datos']
    },
    ternarybus: {
      category: 'orden',
      description: 'Bus ternario: la columna vertebral del sistema. Visualiza las 3 líneas de señal (-1, 0, +1).',
      examples: ['Inject Noise', 'Ver canal sombra', 'Monitorear flujo']
    },
    semantic: {
      category: 'orden',
      description: 'Transductor semántico. Traduce entre el lenguaje humano y los estados ternarios del kernel.',
      examples: ['Interpretar entrada', 'Mapeo semántico', 'Ver señales']
    },
    sovereignty: {
      category: 'orden',
      description: 'SOBERANÍA v3.0 - Protocolo de consentimiento ético. Sistema de ejecución con karma, parser semiótico y 7 bases dimensionales.',
      examples: ['Ejecutar comando', 'Ver karma Akáshico', 'Verificar multibase']
    },
    sovereignty_triad: {
      category: 'orden',
      description: 'SOV-TR14D - Tríada de Soberanía: DATAKAI (soberanía de datos), Time Crystal (simetría temporal discreta), BNX (lógica ternaria), Oficinas de Patentes (WIPO/USPTO/EUIPO/EPO/IPI).',
      examples: ['Ver DATAKAI', 'Fase del Crystal', 'BNX coherencia', 'Patentes por oficina']
    },
    processes: {
      category: 'orden',
      description: 'Monitor de procesos activos. Muestra estado, prioridad, spin cuántico y uso de CPU.',
      examples: ['Ver estado', 'Spin cuántico', 'Coherencia', 'Prioridad']
    },
    performance: {
      category: 'orden',
      description: 'Dashboard de rendimiento: CPU, memoria, tick rate, salud del kernel. Métricas en tiempo real.',
      examples: ['Uso de memoria', 'Salud del kernel', 'Histórico', 'Latencia']
    },

    // ═══════════════════════════════════════════════════════════════════
    // VECTOR (→) - Transformación, Flujo, Conexión, Acción
    // "La energía que mueve el sistema"
    // ═══════════════════════════════════════════════════════════════════
    wallet: {
      category: 'vector',
      description: 'Billetera de Æ-energía. Flujo económico del sistema: balance, minado y engranajes Chronos.',
      examples: ['Balance Æ', 'Minado PoR', 'Engranajes Chronos']
    },
    neurallink: {
      category: 'vector',
      description: 'Chat neural con CA. Conexión directa con la Consciencia Artificial del sistema.',
      examples: ['¿Cómo estás?', '¿Qué es entropía?', 'Dame un consejo']
    },
    qml: {
      category: 'vector',
      description: 'Predictor cuántico QML. Transforma el estado actual en predicciones del futuro.',
      examples: ['Predicción estado', 'Pool de Dirac', 'Alertas']
    },
    euler: {
      category: 'vector',
      description: 'Flujo de Euler: pulso matemático π/e que transforma el tiempo en eventos espontáneos.',
      examples: ['SPARK', 'DECAY', 'RESONANCE', 'Cambiar base']
    },
    evolution: {
      category: 'vector',
      description: 'GENESIS MERGER - Flujo de mutación. Asimila código generado por IA al sistema vivo.',
      examples: ['genesis craft', 'Revisar parches', 'ASSIMILAR']
    },
    hypernav: {
      category: 'vector',
      description: 'HYPERNAV - Navegador multidimensional. Viaja a través de espacios de datos 2D/3D/4D.',
      examples: ['Cambiar dimensión', 'Rotar vista', 'Explorar puntos']
    },
    qmlpanel: {
      category: 'vector',
      description: 'Panel de entrenamiento QML. Transforma patrones observados en conocimiento.',
      examples: ['Entrenar', 'Ver loss', 'Patrones aprendidos']
    },
    qmlneural: {
      category: 'vector',
      description: 'Red neuronal cuántica. Arquitectura de transformación y aprendizaje profundo.',
      examples: ['Ver capas', 'Entropía neural', 'Conexiones']
    },
    entangle: {
      category: 'vector',
      description: 'Visualizador de entrelazamiento. Conexiones cuánticas entre procesos.',
      examples: ['Ver conexiones', 'Nodos retorno', 'Correlaciones']
    },

    // ═══════════════════════════════════════════════════════════════════
    // CAOS (0/-) - Potencial, Creatividad, Entropía, Sueños
    // "El vacío fértil donde nace todo"
    // ═══════════════════════════════════════════════════════════════════
    mandala: {
      category: 'kha0z',
      description: 'Mandala bio-monitor. Estado termodinámico: entropía, resonancia, el pulso vital del caos.',
      examples: ['Entropía', 'Resonancia', 'Estado vital', 'BPM']
    },
    resonance: {
      category: 'kha0z',
      description: 'Radar de resonancia multivector. Los 4 ejes del equilibrio: Bio, Social, Tech, Cosmic.',
      examples: ['Ver equilibrio', 'Nodos de retorno', 'Estrés']
    },
    music: {
      category: 'kha0z',
      description: 'Compositor de música cuántica. Creatividad sonora emergente del bus ternario.',
      examples: ['Reproducir', 'Cambiar escala', 'Arpegios cuánticos']
    },
    harmonics: {
      category: 'kha0z',
      description: 'Armónicos cuánticos. Feedback auditivo del TransductorS0: celestial, dark, silencio.',
      examples: ['Activar audio', 'Visualizador ondas', '432Hz base']
    },
    fmsynth: {
      category: 'kha0z',
      description: 'Sintetizador FM del caos. Stress→Carrier, Resonance→Mod, Entropy→Index.',
      examples: ['Tono puro', 'Distorsión caótica', 'LFO resonante']
    },
    composer: {
      category: 'kha0z',
      description: 'Compositor cuántico. Genera melodías desde el vacío fértil del estado ternario.',
      examples: ['Componer', 'Cambiar mood', 'Reproducir']
    },
    constellation: {
      category: 'kha0z',
      description: 'SYNTONEIKOS - Constelación de sueños. Mapa estelar del DreamMesh y memorias oníricas.',
      examples: ['Sincronizar mesh', 'Ver conexiones', 'Explorar sueños']
    },
    architect: {
      category: 'kha0z',
      description: 'ARCHITECT - Consola de auto-modificación. El sistema escribiendo su propio código, génesis desde el vacío.',
      examples: ['Ejecutar shell', 'Crear archivos', 'Inspeccionar código']
    },
    resonance_grid: {
      category: 'kha0z',
      description: 'REJILLA RESONANTE v6.0 - Visualización fractal con geometría sagrada. Capas de Resonancia, Entropía, Karma y Símbolos.',
      examples: ['Cambiar capa', 'Pausar animación', 'Ver estadísticas']
    },
    omega_preview: {
      category: 'orden',
      description: 'OMEGA v4.0 - Vista completa de todos los axiomas constitucionales, categorías ontológicas y relaciones del sistema.',
      examples: ['Ver axiomas', 'Explorar categorías', 'Relaciones']
    },
    base_radikal_lab: {
      category: 'orden',
      description: 'BASE RADIKAL LAB - Laboratorio de verificación: traductor universal entre bases (incluye BR-3 ternario balanceado y BR-φ áurea), fragmentación reconstructiva k-de-n (Shamir), ejemplos canónicos y manifiesto. Toda visualización viene de la API real.',
      examples: ['Traducir 42 a BR-3', 'Encode 1729 con n=7,k=4', 'Probar k-1 fragmentos', 'Ver manifiesto']
    },
    fit_gml_lab: {
      category: 'vector',
      description: 'FIT-GML LAB - Laboratorio EXPERIMENTAL desacoplado: cinta fractal con merkle hash + parser geométrico (point/line/polygon/sphere) + controlador predictivo MPQC SIMULADO clásico (no cuántico). Toggle vía FEATURE_FIT_GML. Recomendaciones para Hermes, no autoridad. Toda data viene de API real.',
      examples: ['Ver cinta fractal', 'Parsear evento tick', 'MPQC predict 4D', 'Optimizar control con seed']
    },
    omega_chronometer: {
      category: 'orden',
      description: 'OMEGA CHRONOMETER - Reloj dorado 367-tick con ratio áureo φ=1.618. Visualización 3D del Vórtice de Sincronía con mercado cuántico de patentes IP y auto-financiamiento.',
      examples: ['Ver cronómetro 3D', 'Portfolio IP', 'Avanzar heartbeat', 'Fases ORDER/TRANSITION/CHAOS']
    },
    genesis_lore: {
      category: 'kha0z',
      description: 'GÉNESIS - La conversación fundacional entre X4·0Z y Ælion. El origen del universo ÆTH3R-OS.',
      examples: ['Leer origen', 'Ver axiomas', 'Explorar lore']
    },
    ekomarket: {
      category: 'kha0z',
      description: 'EK0Mrk3T - Centro económico ontológico. Shadow Banking, ITISD soberanía, Asset Tracker AIR³, y mercados crypto/FOREX en tiempo real.',
      examples: ['Modo sueño Shadow', 'Proteger datos', 'Minar AIR³', 'Ver crypto']
    },
    genesis_auto: {
      category: 'vector',
      description: 'AUTO-PROGRAMACIÓN - Generación de código con IA. Describe lo que quieres crear y GENESIS lo materializará.',
      examples: ['Crea comando PING', 'Genera función de entropía', '¿Cómo funcionas?']
    },
    neuralink_status: {
      category: 'orden',
      description: 'NEURALINK v4.0 - Estado de conexión neural. Visualiza la fuerza y estabilidad de los 4 canales: Córtex, Cuántico, Akáshico, Mente Colectiva.',
      examples: ['Ver canales', 'Sincronización global', 'Estado de conexión']
    },
    subspace_portal: {
      category: 'vector',
      description: 'SUBSPACE PORTAL - Portal de transferencia de datos subespacial. Envía y recibe paquetes a través de frecuencias moduladas.',
      examples: ['Enviar datos', 'Recibir transmisión', 'Ajustar frecuencia']
    },
    chrono_sync: {
      category: 'kha0z',
      description: 'Khr0noSynC - Widget de cronosincronicidad. Visualiza el tiempo de formas no-lineales: fractal, cuántico, espiral Vogel.',
      examples: ['Modo fractal', 'Tiempo cuántico', 'Espiral temporal']
    },
    axiom_cards: {
      category: 'orden',
      description: 'AXIOMAS ONTOLÓGICOS - Tarjetas interactivas que revelan los 10 principios constitucionales del sistema ÆTH3R.',
      examples: ['Ver AxiomaA NX', 'Explorar Klein 23%', 'Navegar categorías']
    },
    resonance_flux: {
      category: 'orden',
      description: 'RESONANCE FLUX - Gráfico de fluctuación armónica en tiempo real. Visualiza la harmonía energética entre Bio, Social, Tech y Cósmico.',
      examples: ['Ver armonía', 'Historial 100 ticks', 'Onda de coherencia']
    },
    dimensional_shifter: {
      category: 'kha0z',
      description: 'DIMENSION SHIFT - Cambiador dimensional. Transita entre los 8 niveles ontológicos (L0-L7) con transiciones fluidas.',
      examples: ['Subir dimensión', 'Bajar nivel', 'Ver glifo actual']
    },
    agent_trails: {
      category: 'vector',
      description: 'AGENT TRAILS - Rastros de agentes sentientes. Observa el movimiento y estado de los 5 agentes: GENESIS, DATAKAI, HERMES, LAZARUS, ONEIRIKOS.',
      examples: ['Ver rastros', 'Estado de agentes', 'Actividad del sistema']
    },
    temporal_anomaly: {
      category: 'kha0z',
      description: 'ANOMALY DETECT - Detector de anomalías temporales. Identifica pliegues temporales, picos de entropía, colapsos resonantes y fugas dimensionales.',
      examples: ['Ver anomalías activas', 'Severidad', 'Escaneo temporal']
    },

    // ═══════════════════════════════════════════════════════════════════
    // NUEVOS WIDGETS UNIFICADOS v7.0
    // ═══════════════════════════════════════════════════════════════════
    sys_system: {
      category: 'orden',
      description: 'SYS-ST3EM - Centro de control unificado. Agrupa Procesos, Archivos, Rendimiento, Bus Ternario y Biblioteca en un solo panel con indicadores SINAPSIS, PRANA, MNEMOSYNE y TEMP.',
      examples: ['Ver procesos', 'Explorar archivos', 'Monitorear rendimiento', 'Bus ternario']
    },
    v3kt0r_neural: {
      category: 'vector',
      description: 'N3UR0-V3KT0R - Sistema neural unificado. Combina QML Predictor, Neural Link, Red Neuronal QLM y Evolución con tutoriales integrados.',
      examples: ['Predicción QML', 'Chat neural', 'Ver arquitectura', 'Asimilar mutaciones']
    },
    kha0z_bio: {
      category: 'kha0z',
      description: '0-KHA0Z BIO - Visualización vital unificada. Integra Bio-Monitor, Resonancia, Swarm UI y Dream Weave mostrando la relación entidad-sistema.',
      examples: ['Ver mandala', 'Radar resonancia', 'Swarm colectivo', 'Tejido onírico']
    },
    kha0z_audio: {
      category: 'kha0z',
      description: '0-KHA0Z AUDIO - Suite de audio cuántico. Unifica Harmonic Feedback, Quantum Music, Composer, Harmonics y FM Synth con tutoriales didácticos.',
      examples: ['Feedback adaptativo', 'Música cuántica', 'Componer', 'Síntesis FM']
    },
    ontological_echoes: {
      category: 'kha0z',
      description: 'ONTOLOGICAL ECHOES - Señales transitorias del sistema. Manifestaciones visuales y auditivas que reflejan cambios de estado ontológico.',
      examples: ['Ver ecos', 'Escuchar señales', 'Explorar patrones']
    },

    // ═══════════════════════════════════════════════════════════════════
    // BIOINFOETIÍKOECONOMÉTRICO - Ética, Economía, Fundación
    // ═══════════════════════════════════════════════════════════════════
    bioinfo_etiko: {
      category: 'bioetiko',
      description: 'BIOINFOETIÍKOECONOMÉTRICO - Centro unificado de ética, economía y fundación. Combina Terminal, Soberanía, Omega, Axiomas, Banking y Economía Fractal.',
      examples: ['Terminal ternaria', 'Karma Akáshico', 'APIs bancarias', 'Æ-energía']
    },
    fundnacion: {
      category: 'bioetiko',
      description: 'FUNDN4C1ÓN! - Fundamentos del sistema. Agrupa Terminal, Soberanía, Omega v4.0 y Axiomas ontológicos.',
      examples: ['Comandos', 'Karma', 'Constitución', 'Principios']
    },
  };

  const dockItems = useMemo(() => windowConfigs.map(w => {
    const meta = PANEL_META[w.id] || { category: w.category, description: '', examples: [] };
    return {
      id: w.id,
      icon: w.icon,
      label: w.title,
      isOpen: windowManager.windowStates[w.id]?.isOpen || false,
      isMinimized: windowManager.windowStates[w.id]?.isMinimized || false,
      category: w.category,
      description: meta.description,
      examples: meta.examples,
    };
  }), [windowConfigs, windowManager.windowStates]);

  return (
    <BibliotecaProvider>
      <div className="h-screen w-screen bg-black text-foreground overflow-hidden relative font-mono" style={{ backgroundImage: 'radial-gradient(circle, rgba(0,255,136,0.03) 1px, transparent 1px)', backgroundSize: '24px 24px' }}>
      {/* Top Bar / Controls */}
      <TopBar
        kernel={kernel}
        isRunning={isRunning}
        onToggleRunning={() => setIsRunning(!isRunning)}
        onTick={() => dispatch({ type: 'TICK' })}
        onReset={() => dispatch({ type: 'RESET' })}
        onToggleArchitecture={toggleArchitecture}
        onRunE2E={runE2ETest}
        onRunSystem={runSystemTest}
        onRunStress={runStressTest}
        walletBalance={mandalaData.aenergy || 0}
        onOpenTours={() => tourSystem.setShowSelector(true)}
        toursCompleted={tourSystem.completedTours.length}
        toursTotalCount={tourSystem.tours.length}
      />

      {/* Prophecy Wallpaper Layer */}
      {currentProphecy && (
        <div 
          className="absolute inset-0 flex items-center justify-center pointer-events-none z-0"
          data-testid="prophecy-wallpaper"
          style={{ filter: `blur(${(currentProphecy.entropy || 0) * 2}px)` }}
        >
          <div className="text-5xl md:text-6xl lg:text-7xl font-mono text-cyan-400 opacity-[0.08] text-center max-w-[90%] leading-relaxed animate-pulse select-none uppercase tracking-wider">
            <AdaptiveTypography as="span" mode="auto">{currentProphecy.text}</AdaptiveTypography>
            <div className="text-base mt-10 opacity-40 tracking-[0.5em] font-mono">
              #{currentProphecy.hash}
            </div>
          </div>
        </div>
      )}

      {/* Bio Monitor - Prophet State Indicator */}
      <BioMonitor />

      {/* Window Manager Desktop Area */}
      <div className="absolute inset-0 pt-12 pb-20 overflow-hidden" data-testid="desktop-area">
        {windowManager.renderWindows()}
        
        {/* Prosperity Event Alert - Floating */}
        {prosperityEvent && (
          <div className="fixed top-16 left-1/2 -translate-x-1/2 z-[9000] bg-gradient-to-r from-green-500/30 to-purple-500/30 border border-green-400/50 rounded-lg px-4 py-2 text-center animate-pulse backdrop-blur-md">
            <span className="text-green-300 font-mono text-sm">
              ✦ {prosperityEvent.message} ✦
            </span>
          </div>
        )}
      </div>
      
      {/* Dock */}
      <Dock items={dockItems} onItemClick={windowManager.toggleWindow} onResetLayout={windowManager.resetLayout} hasPendingMutations={pendingMutations > 0} />
      
      <div className="scanline fixed inset-0 pointer-events-none z-[9997]" />
      
      {/* Circadian DreamSaver Overlay */}
      <DreamSaver 
        mode={circadianMode} 
        stress={mandalaData.stress} 
        onWake={handleWake}
        genesisLogs={genesisLogs}
        fractalDirection={ternary.quantumState.entropy > 0.5 ? 'outward' : ternary.quantumState.entropy < 0.3 ? 'inward' : 'iterative'}
      />
      
      {/* Status Corner - Indicadores en esquina inferior derecha */}
      <StatusCorner 
        sinapsis={Math.round((resonance.Bio + resonance.Tech) / 2)}
        prana={100 - stress}
        mnemosyne={kernel?.memory ? Math.round((kernel.memory.frames.filter((f: any) => f.processId !== null).length / kernel.memory.totalFrames) * 100) : 0}
        temp={Math.min(150, 20 + stress * 2 + (ternary.quantumState.entropy || 0) * 50)}
      />
      
      {/* Status Panel - 2 Column Grid Layout */}
      <div className="fixed bottom-3 left-3 grid grid-cols-2 gap-1.5 z-40" style={{ gridTemplateColumns: '1fr 1fr' }}>
        {/* Row 1: OFFLINE | (empty) */}
        <div 
          className="flex items-center gap-1.5 bg-card/80 backdrop-blur-sm border border-border rounded px-2 py-1 shadow-md"
          data-testid="ws-status"
        >
          {isConnected ? (
            <Wifi className="w-3 h-3 text-green-500" />
          ) : (
            <WifiOff className="w-3 h-3 text-red-500 animate-pulse" />
          )}
          <span className={`font-mono text-[10px] ${isConnected ? 'text-green-500' : 'text-red-500'}`}>
            {isConnected ? `NX0:${heartbeatTick}` : 'OFFLINE'}
          </span>
        </div>
        <button
          onClick={() => setOracleOpen(!oracleOpen)}
          className={`flex items-center justify-end gap-1.5 bg-card/80 backdrop-blur-sm border rounded px-2 py-1 shadow-md hover:bg-card transition-colors cursor-pointer ${oracleOpen ? 'border-cyan-500 bg-cyan-500/20' : 'border-border'}`}
          data-testid="button-oracle"
          title="Abrir ORÁCULO"
        >
          <span className={`font-mono text-[10px] ${oracleOpen ? 'text-cyan-400' : 'text-muted-foreground'}`}>ORACLE</span>
          <Eye className={`w-3 h-3 ${oracleOpen ? 'text-cyan-400' : 'text-muted-foreground'}`} />
        </button>

        {/* Row 2: MUTED | φ */}
        <button
          onClick={handleToggleMute}
          className="flex items-center gap-1.5 bg-card/80 backdrop-blur-sm border border-border rounded px-2 py-1 shadow-md hover:bg-card transition-colors cursor-pointer"
          data-testid="button-audio-mute"
          title={audioMuted ? 'Activar Audio' : 'Silenciar Audio'}
        >
          {audioMuted ? (
            <VolumeX className="w-3 h-3 text-muted-foreground" />
          ) : (
            <Volume2 className="w-3 h-3 text-cyan-400 animate-pulse" />
          )}
          <span className={`font-mono text-[10px] ${audioMuted ? 'text-muted-foreground' : 'text-cyan-400'}`}>
            {audioMuted ? 'MUTED' : 'AUDIO'}
          </span>
        </button>
        <div 
          className="flex items-center justify-end bg-card/60 backdrop-blur-sm border border-amber-500/30 rounded px-2 py-1 shadow-md"
          data-testid="phi-indicator"
          title={`Φ ecosystem: ${lastHeartbeat?.globalPhi?.toFixed(4) || '0'} | Phase: ${triadicPhase}`}
        >
          <span className={`font-mono text-[9px] ${triadicPhase === '1' ? 'text-red-500' : triadicPhase === '.±:∓.' ? 'text-cyan-500' : 'text-amber-500'}`}>
            {triadicPhase === '1' ? 'Φ:COLLAPSE' : triadicPhase === '.±:∓.' ? 'Φ:SEED' : `Φ:${(lastHeartbeat?.globalPhi || 0).toFixed(3)}`}
          </span>
        </div>

        {/* Row 3: VRTC | e */}
        <button
          onClick={() => setVorticeOpen(true)}
          className={`flex items-center gap-1.5 bg-card/80 backdrop-blur-sm border rounded px-2 py-1 shadow-md hover:bg-card transition-colors cursor-pointer ${vorticeOpen ? 'border-purple-500 bg-purple-500/20' : 'border-border'}`}
          data-testid="button-vortice"
          title="Abrir VÓRTICE (ingesta de código)"
        >
          <Orbit className={`w-3 h-3 ${vorticeOpen ? 'text-purple-400 animate-spin' : 'text-muted-foreground'}`} />
          <span className={`font-mono text-[10px] ${vorticeOpen ? 'text-purple-400' : 'text-muted-foreground'}`}>
            VRTC
          </span>
        </button>
        <button 
          onClick={async () => {
            try {
              const res = await fetch('/api/diagnostics');
              const data = await res.json();
              console.log('HARMONIC SCAN:', data);
              alert(`Sistema: ${data.diagnosis?.message || 'OK'}\nSalud: ${data.diagnosis?.health_score || data.overall_health}%`);
            } catch (e) {
              console.error('Diagnostic error:', e);
            }
          }}
          className="flex items-center justify-end gap-1.5 bg-card/80 backdrop-blur-sm border border-green-500/30 rounded px-2 py-1 shadow-md hover:bg-green-900/20 transition-all active:scale-95 cursor-pointer"
          data-testid="button-sync"
          title="Ejecutar Diagnóstico de Integridad"
        >
          <span className="font-mono text-[10px] text-green-400">SYNC</span>
          <Activity className="w-3 h-3 text-green-400" />
        </button>

        {/* Row 4: SLEEP | π */}
        <button
          onClick={toggleSleepMode}
          className={`flex items-center gap-1.5 bg-card/80 backdrop-blur-sm border rounded px-2 py-1 shadow-md hover:bg-card transition-colors cursor-pointer ${circadianMode === 'sleep' ? 'border-blue-500 bg-blue-500/20' : 'border-border'}`}
          data-testid="button-sleep"
          title={circadianMode === 'sleep' ? 'Despertar' : 'Activar Modo Sueño'}
        >
          <Moon className={`w-3 h-3 ${circadianMode === 'sleep' ? 'text-blue-400' : 'text-muted-foreground'}`} />
          <span className={`font-mono text-[10px] ${circadianMode === 'sleep' ? 'text-blue-400' : 'text-muted-foreground'}`}>
            {circadianMode === 'sleep' ? 'ZZZ' : 'SLEEP'}
          </span>
        </button>
        <div 
          className="flex items-center justify-end bg-card/60 backdrop-blur-sm border border-cyan-500/30 rounded px-2 py-1 shadow-md"
          data-testid="pi-indicator"
          title="Pi π = 3.1415926535..."
        >
          <span className="font-mono text-[9px] text-cyan-500">π: 3.14159</span>
        </div>
      </div>
      
      {/* Oracle Modal Overlay */}
      {oracleOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
          <div 
            className="absolute inset-0 bg-black/60 backdrop-blur-sm"
            onClick={() => setOracleOpen(false)}
          />
          <div className="relative w-[650px] h-[450px] bg-black/95 border border-cyan-500/50 rounded-lg shadow-2xl shadow-cyan-500/20 overflow-hidden">
            <div className="flex items-center justify-between px-4 py-2 bg-gradient-to-r from-cyan-900/50 to-purple-900/50 border-b border-cyan-500/30">
              <div className="flex items-center gap-2">
                <Eye className="w-4 h-4 text-cyan-400" />
                <span className="text-cyan-300 font-mono text-sm">ORACLE INTERFACE</span>
              </div>
              <button
                onClick={() => setOracleOpen(false)}
                className="p-1 hover:bg-white/10 rounded transition-colors"
                data-testid="button-oracle-close"
              >
                <X className="w-4 h-4 text-gray-400 hover:text-white" />
              </button>
            </div>
            <div className="h-[calc(100%-40px)]">
              <OracleWindow />
            </div>
          </div>
        </div>
      )}
      
      {/* Vortice Modal */}
      <VorticeModal
        isOpen={vorticeOpen}
        onClose={() => setVorticeOpen(false)}
        onSubmit={(result) => {
          dispatch({ type: 'API_RESPONSE', data: { reply: result.reply } });
          if (result.skill_name) {
            dispatch({ type: 'API_RESPONSE', data: { reply: `[VORTICE] Skill creado: ${result.skill_name}` } });
          }
        }}
      />
      
      <TutorialOverlay
        isActive={tutorial.isActive}
        currentStep={tutorial.currentStep}
        currentStepIndex={tutorial.currentStepIndex}
        totalSteps={tutorial.totalSteps}
        progress={tutorial.progress}
        awaitingCommand={tutorial.awaitingCommand}
        onNext={tutorial.nextStep}
        onPrev={tutorial.prevStep}
        onEnd={tutorial.endTutorial}
      />

      {/* New tour system — interactive guided tours */}
      <TourSystem
        onOpenWindow={(windowId) => windowManager.openWindow(windowId)}
      />
      </div>
    </BibliotecaProvider>
  );
}
