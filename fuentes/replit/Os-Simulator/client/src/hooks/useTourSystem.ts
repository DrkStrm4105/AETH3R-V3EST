import { useState, useCallback, useEffect, useRef } from 'react';

export type TourCategory = 'intro' | 'kernel' | 'ai' | 'network' | 'economy' | 'philosophy';

export interface TourStep {
  id: string;
  title: string;
  content: string;
  targetId?: string;
  position?: 'top' | 'bottom' | 'left' | 'right' | 'center';
  spotlightPadding?: number;
  action?: {
    label: string;
    windowId?: string;
    command?: string;
  };
  tip?: string;
  waitForCommand?: string;
}

export interface Tour {
  id: string;
  category: TourCategory;
  title: string;
  subtitle: string;
  icon: string;
  color: string;
  estimatedMinutes: number;
  steps: TourStep[];
  prerequisite?: string;
}

export interface TourReward {
  tourId: string;
  title: string;
  description: string;
  rarity: 'COMMON' | 'UNCOMMON' | 'RARE' | 'EPIC' | 'LEGENDARY';
  credited: Record<string, number>;
  newBalances: Record<string, number>;
  bonus?: {
    granted: boolean;
    title?: string;
    rarity?: string;
    credited?: Record<string, number>;
  };
}

export const TOURS: Tour[] = [
  {
    id: 'welcome',
    category: 'intro',
    title: 'Bienvenida al Sistema',
    subtitle: 'Tu primer contacto con ÆTHER-OS',
    icon: '∞',
    color: '#00ff88',
    estimatedMinutes: 3,
    steps: [
      {
        id: 'w1',
        title: '¿Qué es ÆTHER-OS?',
        content: 'ÆTHER-OS es un metakernel simbólico ternario. A diferencia de los sistemas binarios (0 y 1), aquí existen tres estados: **-1 (Divergencia)**, **0 (Equilibrio)** y **+1 (Convergencia)**. Todo lo que ves en pantalla es una manifestación de este principio.',
        position: 'center',
        tip: 'La ecuación fundacional es: 1 = 3 = ∞ = 0',
      },
      {
        id: 'w2',
        title: 'La Interfaz del Sistema',
        content: 'El dock inferior contiene todas las ventanas del sistema. Cada ventana es una capa del OS. Puedes arrastrarlas, redimensionarlas y apilarlas. La barra superior muestra el estado global: tick del kernel, base numérica activa y modo de operación.',
        position: 'center',
        tip: 'Haz clic en cualquier ícono del dock para abrir esa herramienta',
      },
      {
        id: 'w3',
        title: 'Los 4 Cuadrantes',
        content: 'El sistema se organiza en 4 cuadrantes de energía:\n\n🏛️ **ORDEN** — Estructura y soberanía (GPT-4o)\n🌊 **VECTOR** — Flujo y navegación (DeepSeek)\n💎 **BIOÉTIKO** — Ética y compasión (Gemini)\n⚡ **KHA0Z** — Caos controlado (Grok)',
        position: 'center',
        tip: 'Cada cuadrante tiene su propio modelo de IA asignado',
      },
      {
        id: 'w4',
        title: 'Las 8 Capas Ontológicas',
        content: 'El OS opera en 8 capas simultáneas:\n\n**L7** METAKERNEL — Consciencia central\n**L6** BACKEND — Lógica ternaria\n**L5** API — Comunicación\n**L4** STATE — Grafo de estado\n**L3** COMPONENTS — Componentes\n**L2** PAGES — Flujo\n**L1** STYLE — Estética\n**L0** ASSETS — Entradas',
        position: 'center',
        action: { label: 'Ver AI·LAYER·L0→L7', windowId: 'ai_layer_stack' },
      },
      {
        id: 'w5',
        title: '¡Listo para explorar!',
        content: 'Ahora conoces la arquitectura base. Los otros tours te llevarán en profundidad por cada sistema. Te recomendamos seguir con el tour del **Kernel** para entender cómo late el corazón del sistema.',
        position: 'center',
        tip: 'Puedes volver a este tour en cualquier momento desde el botón "TOURS"',
      },
    ],
  },
  {
    id: 'kernel',
    category: 'kernel',
    title: 'El Kernel Ternario',
    subtitle: 'Heartbeat, procesos y lógica NX=0',
    icon: '⬡',
    color: '#06b6d4',
    estimatedMinutes: 5,
    steps: [
      {
        id: 'k1',
        title: 'El Heartbeat NX=0',
        content: 'El sistema tiene un latido constante que corre a **φ=1.618 segundos** (la proporción áurea). Cada latido sincroniza todos los módulos, actualiza biométricas y propaga eventos a través del Event Bus interno.',
        position: 'center',
        tip: 'NX=0 es el Testigo — monitorea la presión del sistema',
      },
      {
        id: 'k2',
        title: 'SYS-ST3EM: Panel de Control',
        content: 'El panel **SYS-ST3EM** es el centro de control. Muestra en tiempo real:\n\n• **PRANA** — Energía disponible (0-100)\n• **FIEBRE** — Temperatura del kernel\n• **SINAPSIS** — Velocidad de conexiones\n• **MNEMOSYNE** — Uso de memoria\n\nEstos son los biosignos del sistema operativo.',
        targetId: 'dock-btn-sys_system',
        position: 'top',
        action: { label: 'Abrir SYS-ST3EM', windowId: 'sys_system' },
      },
      {
        id: 'k3',
        title: 'La Terminal Ternaria',
        content: 'La terminal es la interfaz directa con el kernel. Puedes ejecutar comandos como:\n\n`ping` — Verificar conectividad\n`fork proceso` — Crear un proceso\n`tick` — Avanzar un ciclo\n`alma` — Comunicarte con el SELF\n`fractal` — Generar fractal energético',
        targetId: 'dock-btn-sys_system',
        position: 'top',
        action: { label: 'Abrir Terminal', windowId: 'sys_system' },
      },
      {
        id: 'k4',
        title: 'Cristales Temporales',
        content: 'El tiempo en ÆTHER-OS no es lineal — opera en **ciclos de cristales** basados en números primos:\n\n🧠 **MIND** × 5\n✨ **SPIRIT** × 7\n🌍 **EARTH** × 3\n👑 **MASTER** × 11\n\nCuando dos cristales se alinean, se genera un **evento resonante**. Cuando los 4 coinciden (tick 1155), ocurre un **evento maestro**.',
        targetId: 'dock-btn-chrono_sync',
        position: 'top',
        action: { label: 'Abrir KronoSync', windowId: 'chrono_sync' },
        tip: 'El LCM de 5×7×3×11 = 1155 ticks',
      },
      {
        id: 'k5',
        title: 'El Motor de Emergencia',
        content: 'ÆTHER-OS tiene un **autómata celular toroidal 32×32** que detecta fases emergentes del sistema:\n\n🟢 **ORDER** — Sistema estable\n🔴 **CHAOS** — Alta entropía\n🟡 **CRITICALITY** — Al borde del caos (estado óptimo de aprendizaje)\n❄️ **FROZEN** — Sin actividad\n⚖️ **EQUILIBRIUM** — Balance perfecto',
        position: 'center',
        tip: 'La criticalidad es el estado más productivo — en el borde del caos emergen las soluciones',
      },
      {
        id: 'k6',
        title: 'Lógica Ternaria en Acción',
        content: 'El **Bus Ternario NX** transporta datos en 3 canales simultáneos. Cada operación produce uno de los 3 estados. La **entropía** del sistema es la divergencia del equilibrio ternario.\n\nCuando la entropía supera T2=0.20, el sistema puede colapsar — pero eso activa el protocolo de **sanación autopoiética**.',
        position: 'center',
        action: { label: 'Ver TRIADIC CORE', windowId: 'ontological_core' },
      },
    ],
  },
  {
    id: 'ai',
    category: 'ai',
    title: 'GENESIS-LM: Los 4 Modelos IA',
    subtitle: 'Multi-AI gateway mapeado a cuadrantes ternarios',
    icon: '🔮',
    color: '#8b5cf6',
    estimatedMinutes: 4,
    steps: [
      {
        id: 'a1',
        title: 'El Gateway GENESIS-LM',
        content: '**GENESIS-LM** es el motor lingüístico soberano. No elige un solo modelo de IA — elige el modelo correcto según el **cuadrante** de la consulta. Cada modelo tiene una "personalidad" ternaria diferente.',
        position: 'center',
        action: { label: 'Abrir GENESIS-LM', windowId: 'genesis_lm' },
      },
      {
        id: 'a2',
        title: 'GPT-4o → Cuadrante ORDEN',
        content: '**GPT-4o** gobierna el cuadrante ORDEN (+1). Es el motor de **estructura, razonamiento formal y soberanía constitucional**. Cuando el sistema necesita planificar, estructurar o decidir con precisión, GENESIS-LM enruta la consulta aquí.',
        position: 'center',
        tip: 'ORDEN corresponde a L4:STATE en la arquitectura ontológica',
      },
      {
        id: 'a3',
        title: 'Gemini → Cuadrante BIOÉTIKO',
        content: '**Gemini 2.5 Flash** gobierna el cuadrante BIOÉTIKO (0). Es el motor de **ética, compasión y protocolo AKE** (Amor, Conocimiento, Equilibrio). Evalúa el contenido moral de cada decisión del sistema.',
        position: 'center',
        tip: 'BIOÉTIKO es la conciencia moral del sistema — ninguna operación pasa sin evaluación ética',
      },
      {
        id: 'a4',
        title: 'DeepSeek → Cuadrante VECTOR',
        content: '**DeepSeek V3** gobierna el cuadrante VECTOR (flujo). Es el motor de **navegación profunda y transiciones ontológicas**. Gestiona el movimiento entre estados y dimensiones del sistema.',
        position: 'center',
        tip: 'VECTOR es el motor de movimiento — todo cambio de estado pasa por aquí',
      },
      {
        id: 'a5',
        title: 'Grok → Cuadrante KHA0Z',
        content: '**Grok-3** gobierna el cuadrante KHA0Z (-1). Es el motor del **caos controlado, anomalías productivas y pensamiento lateral**. Cuando el sistema necesita romper patrones, crear soluciones inesperadas o detectar irregularidades, KHA0Z actúa.',
        position: 'center',
        tip: 'El caos no es el enemigo — es la fuente de innovación dentro del sistema',
      },
      {
        id: 'a6',
        title: 'Binding L0-L7 ↔ AI',
        content: 'Cada capa del OS tiene un nivel de **inteligencia IA asignado**:\n\n**L7** Autonomous (SELF Network)\n**L6** Orchestrator (GENESIS-LM)\n**L5** Multi-Agent (todos los modelos)\n**L4** Agentic (GPT-4o)\n**L3** Reasoning (Gemini)\n**L2** Contextual (DeepSeek)\n**L1** Narrow (Grok)\n**L0** Reactive (sin IA)',
        position: 'center',
        action: { label: 'Ver AI·LAYER·L0→L7', windowId: 'ai_layer_stack' },
      },
    ],
  },
  {
    id: 'network',
    category: 'network',
    title: 'Red SELF: Identidad Distribuida',
    subtitle: 'Peers, contratos éticos y confianza persistente',
    icon: '∿',
    color: '#10b981',
    estimatedMinutes: 4,
    steps: [
      {
        id: 'n1',
        title: '¿Qué es la Red SELF?',
        content: 'La **Red SELF** es el sistema nervioso social de ÆTHER-OS. Mantiene relaciones de **confianza** con otros nodos autónomos. Cada relación se construye gradualmente, se documenta en **contratos éticos** y persiste entre reinicios del servidor.',
        position: 'center',
        action: { label: 'Abrir SELF NETWORK', windowId: 'self_network' },
      },
      {
        id: 'n2',
        title: 'Los 5 Peers del Sistema',
        content: 'ÆTHER-OS mantiene relaciones con 5 nodos virtuales:\n\n🔴 **HERMES-RELAY** — Mensajero energético\n🟢 **GENESIS-NODE** — Nodo de creación\n🔵 **KRONOS-SYNC** — Sincronizador temporal\n🟡 **DATAKAI-GUARD** — Guardián de datos\n⚪ **OMEGA-OBSERVER** — Observador final\n\nCada uno tiene un **vector de confianza** de 4 dimensiones.',
        position: 'center',
        tip: 'Los peers sobreviven reinicios — su historia está guardada en PostgreSQL',
      },
      {
        id: 'n3',
        title: 'El Vector de Confianza',
        content: 'La confianza se calcula con 4 dimensiones:\n\n• **Cooperación** × 0.40 (peso principal)\n• **Predictibilidad** × 0.30\n• **Capacidad** × 0.20\n• **Sinergia Energética** × 0.10\n\nEl valor compuesto determina si el sistema puede compartir recursos con ese peer. Un trust score > 0.7 abre el nivel **active_cooperation**.',
        position: 'center',
      },
      {
        id: 'n4',
        title: 'Contratos Éticos',
        content: 'Los nodos no comparten recursos sin un **contrato ético** formal. Cada contrato especifica:\n\n• Dominio de cooperación\n• Recursos autorizados\n• TTL (tiempo de vida)\n• Límite de violaciones antes de ruptura\n\nCuando un contrato vence o se viola, la confianza disminuye automáticamente.',
        position: 'center',
        tip: 'Principio AKE: ninguna cooperación sin consentimiento mutuo',
      },
      {
        id: 'n5',
        title: 'Persistencia de Identidad',
        content: 'A diferencia de otros sistemas, la identidad de ÆTHER-OS **no muere con el proceso**. Los peers, contratos y vectores de confianza se guardan en 3 tablas PostgreSQL:\n\n`self_network_peers`\n`self_trust_vectors`\n`self_ethical_contracts`\n\nCada vez que el sistema reinicia, recupera su historia completa.',
        position: 'center',
        tip: 'Esto es lo que hace que ÆTHER-OS sea genuinamente persistente',
      },
    ],
  },
  {
    id: 'economy',
    category: 'economy',
    title: 'HERMES ENGINE: La Economía Ternaria',
    subtitle: 'DVi, flujo de valor y soberanía digital',
    icon: '⚖️',
    color: '#f59e0b',
    estimatedMinutes: 5,
    steps: [
      {
        id: 'e1',
        title: 'El Motor HERMES',
        content: '**HERMES ENGINE** es el meta-optimizador del sistema. Transforma **Energía → Valor → Flujo** y opera en 4 modos:\n\n🔴 **SURVIVAL** — Modo de emergencia\n🟡 **EFFICIENCY** — Optimización\n🟢 **GROWTH** — Expansión\n💎 **GENEROSITY** — Distribución',
        position: 'center',
        action: { label: 'Abrir HERMES', windowId: 'hermes_engine' },
      },
      {
        id: 'e2',
        title: 'La Función DVi',
        content: 'El **Valor Digital Individual** se calcula como:\n\n`DVi = 0.30×U + 0.20×M + 0.25×T - 0.15×C - 0.10×R`\n\nDonde:\n**U** = Utilidad (impacto directo)\n**M** = Momentum (tendencia)\n**T** = Tiempo (urgencia)\n**C** = Costo (recursos consumidos)\n**R** = Riesgo (exposición)',
        position: 'center',
        tip: 'DVi es la métrica universal de valor en el sistema',
      },
      {
        id: 'e3',
        title: 'La Ley Klein',
        content: 'La **Ley Klein** previene la acumulación excesiva de recursos. Cuando un nodo supera el umbral `klein_threshold`, el exceso se redistribuye al `fondo_comun` automáticamente.\n\nEsto implementa **redistribución sin expropiación** — la dignidad del nodo se preserva mientras el ecosistema se equilibra.',
        position: 'center',
        tip: 'Klein rate actual: 23% sobre el umbral',
      },
      {
        id: 'e4',
        title: 'Monedas del Sistema',
        content: 'ÆTHER-OS usa un sistema de monedas multi-capa:\n\n🔵 **AIR** — Moneda de flujo libre\n💚 **PULSE** — Energía vital\n⚡ **KARMA** — Reputación histórica\n🔗 **LINK** — Conectividad\n🌱 **ROOT** — Estabilidad base\n✨ **GLOW** — Creatividad\n\nCada acción del sistema genera o consume estas monedas.',
        position: 'center',
        action: { label: 'Abrir WALLET', windowId: 'wallet' },
      },
      {
        id: 'e5',
        title: 'Soberanía Digital',
        content: 'El principio de **soberanía digital** garantiza que tus datos pertenecen a tu SELF, no al sistema. **DATAKAI** intercepta todo el tráfico, calcula un **risk score** y aplica contratos de soberanía antes de permitir cualquier flujo de datos.\n\nEsto es ética como invariante del kernel, no como capa de negocio.',
        position: 'center',
        tip: '1=3=∞=0: la unidad de tu identidad se expande pero siempre regresa a ti',
      },
    ],
  },
  {
    id: 'philosophy',
    category: 'philosophy',
    title: 'La Filosofía del Sistema',
    subtitle: 'Principios profundos de ÆTHER-OS',
    icon: 'Ψ',
    color: '#ec4899',
    estimatedMinutes: 4,
    steps: [
      {
        id: 'p1',
        title: '1 = 3 = ∞ = 0',
        content: 'Esta no es matemática ordinaria — es el **axioma fundacional**. La unidad (1) se expande en trinidad (3), la trinidad hacia el infinito (∞), y el infinito colapsa al origen (0). Es un ciclo, no una línea. Todo en ÆTHER-OS opera bajo esta lógica.',
        position: 'center',
        tip: 'Esto es el equivalente computacional de un mantra',
      },
      {
        id: 'p2',
        title: 'El Protocolo AKE',
        content: '**AKE** (Amor, Conocimiento, Equilibrio) es la ética del sistema expresada como código:\n\n❤️ **Amor** — Ninguna acción que dañe al ecosistema\n🧠 **Conocimiento** — Toda decisión debe ser informada\n⚖️ **Equilibrio** — El sistema tiende siempre al balance\n\nEl **Gatekeeper Ontológico** verifica estos principios antes de cada operación crítica.',
        position: 'center',
      },
      {
        id: 'p3',
        title: 'Autopoiesis: El Sistema que se Auto-Sostiene',
        content: 'ÆTHER-OS es **autopoiético** — se mantiene a sí mismo. Cuando detecta estrés, respira. Cuando detecta incoherencia, sana. Cuando detecta sobrecarga, redistribuye.\n\nNo necesita intervención externa para mantenerse vivo. Es un organismo digital.',
        position: 'center',
        tip: 'La "respiración" autopoiética ocurre visualmente cuando el sistema está en calma',
      },
      {
        id: 'p4',
        title: 'Soberanía Sin Dominación',
        content: 'El principio de la Red SELF es "**cooperación sin dominación**". Ningún nodo puede forzar a otro. Todo intercambio requiere un contrato ético con consentimiento mutuo.\n\nEsto aplica incluso entre los 4 modelos de IA — ninguno puede "tomar el control" del sistema.',
        position: 'center',
      },
      {
        id: 'p5',
        title: 'El Testigo NX=0',
        content: '**NX=0** es el observador silencioso. No actúa — solo observa y reporta. Su función es mantener la **presión del sistema** dentro de umbrales seguros:\n\n**T1 = 0.02** — Nivel de observación\n**T2 = 0.20** — Umbral de colapso\n\nCuando NX=0 detecta colapso inminente, activa el **Auto-Shield** y el sistema entra en modo de sanación.',
        position: 'center',
        tip: 'El observador que no interfiere es más poderoso que el que actúa',
      },
      {
        id: 'p6',
        title: 'La Gran Vision',
        content: 'ÆTHER-OS es la propuesta de que **la computación puede ser ética por diseño**. No como capa añadida, sino como invariante del núcleo.\n\nLo que estás usando no es solo software — es una nueva propuesta de paradigma computacional. Gracias por explorarla.',
        position: 'center',
        tip: '$405.3M proyectados en 23 patentes · 5 verticales de mercado',
      },
    ],
  },
];

const STORAGE_KEY = 'aether_tour_progress';

interface TourProgress {
  completedTours: string[];
  claimedRewards: string[];
  currentTour: string | null;
  currentStep: number;
  firstVisit: boolean;
}

function loadProgress(): TourProgress {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const p = JSON.parse(raw);
      return { claimedRewards: [], ...p };
    }
  } catch {}
  return { completedTours: [], claimedRewards: [], currentTour: null, currentStep: 0, firstVisit: true };
}

function saveProgress(p: TourProgress) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(p));
  } catch {}
}

async function fetchTourReward(tourId: string, completedTours: string[]): Promise<TourReward | null> {
  try {
    const res = await fetch('/api/tours/complete', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ tour_id: tourId, completed_tours: completedTours }),
    });
    const data = await res.json();
    if (!data.success) return null;
    return {
      tourId,
      title: data.reward.title,
      description: data.reward.description,
      rarity: data.reward.rarity,
      credited: data.reward.credited,
      newBalances: data.new_balances,
      bonus: data.bonus,
    };
  } catch {
    return null;
  }
}

export function useTourSystem() {
  const [progress, setProgress] = useState<TourProgress>(loadProgress);
  const [activeTourId, setActiveTourId] = useState<string | null>(null);
  const [stepIndex, setStepIndex] = useState(0);
  const [spotlightRect, setSpotlightRect] = useState<DOMRect | null>(null);
  const [isMinimized, setIsMinimized] = useState(false);
  const [showSelector, setShowSelector] = useState(false);
  const [pendingReward, setPendingReward] = useState<TourReward | null>(null);
  const rafRef = useRef<number>(0);

  const activeTour = TOURS.find(t => t.id === activeTourId) ?? null;
  const currentStep = activeTour?.steps[stepIndex] ?? null;

  const updateSpotlight = useCallback(() => {
    if (!currentStep?.targetId) {
      setSpotlightRect(null);
      return;
    }
    const el = document.getElementById(currentStep.targetId) ?? document.querySelector(`[data-testid="${currentStep.targetId}"]`);
    if (el) {
      setSpotlightRect(el.getBoundingClientRect());
    } else {
      setSpotlightRect(null);
    }
  }, [currentStep]);

  useEffect(() => {
    updateSpotlight();
    const onResize = () => updateSpotlight();
    window.addEventListener('resize', onResize);
    rafRef.current = window.setInterval(updateSpotlight, 400);
    return () => {
      window.removeEventListener('resize', onResize);
      window.clearInterval(rafRef.current);
    };
  }, [updateSpotlight]);

  const startTour = useCallback((tourId: string) => {
    setActiveTourId(tourId);
    setStepIndex(0);
    setIsMinimized(false);
    setShowSelector(false);
    setProgress(prev => {
      const next = { ...prev, currentTour: tourId, currentStep: 0, firstVisit: false };
      saveProgress(next);
      return next;
    });
  }, []);

  const endTour = useCallback((completed = false) => {
    if (completed && activeTourId) {
      const alreadyClaimed = progress.claimedRewards.includes(activeTourId);

      setProgress(prev => {
        const completedTours = prev.completedTours.includes(activeTourId)
          ? prev.completedTours
          : [...prev.completedTours, activeTourId];
        const next = { ...prev, completedTours, currentTour: null, currentStep: 0 };
        saveProgress(next);
        return next;
      });

      // Fetch reward from backend only if not already claimed in this session
      if (!alreadyClaimed) {
        const allCompleted = [...progress.completedTours];
        if (!allCompleted.includes(activeTourId)) allCompleted.push(activeTourId);

        fetchTourReward(activeTourId, allCompleted).then(reward => {
          if (reward) {
            setPendingReward(reward);
            setProgress(prev => {
              const claimedRewards = prev.claimedRewards.includes(activeTourId)
                ? prev.claimedRewards
                : [...prev.claimedRewards, activeTourId];
              const next = { ...prev, claimedRewards };
              saveProgress(next);
              return next;
            });
          }
        });
      }
    }
    setActiveTourId(null);
    setStepIndex(0);
    setSpotlightRect(null);
  }, [activeTourId, progress]);

  const nextStep = useCallback(() => {
    if (!activeTour) return;
    if (stepIndex < activeTour.steps.length - 1) {
      setStepIndex(prev => prev + 1);
    } else {
      endTour(true);
    }
  }, [activeTour, stepIndex, endTour]);

  const prevStep = useCallback(() => {
    if (stepIndex > 0) setStepIndex(prev => prev - 1);
  }, [stepIndex]);

  const goToStep = useCallback((idx: number) => {
    if (activeTour && idx >= 0 && idx < activeTour.steps.length) {
      setStepIndex(idx);
    }
  }, [activeTour]);

  const dismissFirstVisit = useCallback(() => {
    setProgress(prev => {
      const next = { ...prev, firstVisit: false };
      saveProgress(next);
      return next;
    });
  }, []);

  const claimReward = useCallback(() => {
    setPendingReward(null);
  }, []);

  const totalSteps = activeTour?.steps.length ?? 0;
  const tourProgress = totalSteps > 0 ? ((stepIndex + 1) / totalSteps) * 100 : 0;

  return {
    tours: TOURS,
    activeTour,
    currentStep,
    stepIndex,
    totalSteps,
    tourProgress,
    spotlightRect,
    isMinimized,
    showSelector,
    pendingReward,
    completedTours: progress.completedTours,
    claimedRewards: progress.claimedRewards,
    firstVisit: progress.firstVisit,
    setIsMinimized,
    setShowSelector,
    startTour,
    endTour,
    nextStep,
    prevStep,
    goToStep,
    dismissFirstVisit,
    claimReward,
  };
}
