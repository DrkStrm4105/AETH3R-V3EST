import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  BookOpen, ChevronRight, ChevronLeft, Check, 
  Coins, Globe, Shield, Zap, Target, AlertTriangle,
  Play, RotateCcw
} from 'lucide-react';

interface TutorialStep {
  id: string;
  title: string;
  content: string;
  icon: React.ReactNode;
  action?: {
    label: string;
    endpoint: string;
    method: string;
    body?: object;
  };
  highlight?: string;
}

const TUTORIAL_STEPS: TutorialStep[] = [
  {
    id: 'intro',
    title: 'Bienvenido a Æth3R Economía Fractal',
    content: 'Este sistema implementa una economía basada en lógica ternaria (CAOS/VECTOR/ORDEN) con monedas fractales AIR y GLOW. La economía respeta 7 axiomas constitucionales que garantizan su integridad.',
    icon: <BookOpen className="w-6 h-6" />
  },
  {
    id: 'air',
    title: 'Moneda AIR (Activo de Intercambio Resonante)',
    content: 'AIR es la moneda principal con un suministro máximo de 367 unidades. Cada generación aplica la Regla Ego (0.99x para transacciones no-anónimas) y el Derrame Klein (3% sobre 100 AIR va al Fondo Común).',
    icon: <Coins className="w-6 h-6" />,
    action: {
      label: 'Generar 10 AIR',
      endpoint: '/api/economy/generate',
      method: 'POST',
      body: { user_id: 'tutorial', amount: 10, anonymous: true }
    },
    highlight: 'text-air-total'
  },
  {
    id: 'glow',
    title: 'Moneda GLOW (Luz de Gratitud)',
    content: 'GLOW es la moneda de prestigio. Se obtiene convirtiendo AIR usando la proporción áurea φ=1.618. GLOW representa contribuciones significativas al sistema.',
    icon: <Zap className="w-6 h-6" />,
    action: {
      label: 'Convertir 5 AIR a GLOW',
      endpoint: '/api/economy/convert',
      method: 'POST',
      body: { user_id: 'tutorial', amount: 5 }
    }
  },
  {
    id: 'fractal',
    title: 'Motor Fractal',
    content: 'El motor fractal calcula métricas en tiempo real: DOE (Dinamica Ontológica), NX (factor de incertidumbre cuántica), Fase del reloj cósmico, y Resonancia del sistema. Estos valores fluctúan según la actividad.',
    icon: <Zap className="w-6 h-6" />
  },
  {
    id: 'markets',
    title: 'Mercados Regionales',
    content: 'Existen 8 mercados regionales (USA, CHN, EU, LAT, AFR, RUS, ARA, IND). Cada uno tiene tasas de adopción, crecimiento y resistencia únicas. El matching de ofertas/demandas usa resonancia multidimensional.',
    icon: <Globe className="w-6 h-6" />,
    action: {
      label: 'Crear oferta en mercado USA',
      endpoint: '/api/markets/offer',
      method: 'POST',
      body: { user_id: 'tutorial', resource_offered: 'knowledge', amount: 10, region: 'USA' }
    }
  },
  {
    id: 'geopolitics',
    title: 'Alianzas Geopolíticas',
    content: 'Las regiones pueden formar alianzas (comerciales, tecnológicas, culturales, militares). Los conflictos simulados afectan las tasas de adopción. Las alianzas fracturadas pueden repararse con tiempo.',
    icon: <Shield className="w-6 h-6" />,
    action: {
      label: 'Simular un año geopolítico',
      endpoint: '/api/geopolitics/simulate',
      method: 'POST'
    }
  },
  {
    id: 'missions',
    title: 'Sistema de Misiones',
    content: 'Completa misiones para ganar AIR, GLOW y karma. Las misiones tienen 3 dificultades (fácil, media, difícil) y 8 tipos incluyendo trading, staking, exploración y eventos especiales.',
    icon: <Target className="w-6 h-6" />,
    action: {
      label: 'Generar misión',
      endpoint: '/api/missions/generate',
      method: 'POST',
      body: { user_id: 'tutorial', difficulty: 'facil' }
    }
  },
  {
    id: 'lastday',
    title: 'Sistema LastDay (Apocalipsis)',
    content: 'Cuando 3 de 4 condiciones críticas se cumplen (90% AIR usado, 95% disposición milagro, 7+ NFTs conscientes, última hora cósmica), el sistema entra en modo LastDay con eventos apocalípticos.',
    icon: <AlertTriangle className="w-6 h-6" />
  },
  {
    id: 'constitution',
    title: 'Axiomas Constitucionales',
    content: 'El sistema respeta 7 axiomas: I) Consentimiento para destrucción, II) Prioridad de preservación, III) NX sin juicio, IV) Incertidumbre cuántica, V) Datos vivos, VI) BioSimbiosis, VII) Fractalidad. Las operaciones que violan axiomas son bloqueadas.',
    icon: <Shield className="w-6 h-6" />
  },
  {
    id: 'complete',
    title: '¡Tutorial Completado!',
    content: 'Ahora conoces los fundamentos de la Economía Fractal Æth3R. Explora las pestañas del dashboard para ver la economía, mercados, geopolítica y misiones en tiempo real.',
    icon: <Check className="w-6 h-6" />
  }
];

export function InteractiveTutorial({ onClose }: { onClose?: () => void }) {
  const [currentStep, setCurrentStep] = useState(0);
  const [completedSteps, setCompletedSteps] = useState<Set<string>>(new Set());
  const [actionResult, setActionResult] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const step = TUTORIAL_STEPS[currentStep];
  const progress = ((currentStep + 1) / TUTORIAL_STEPS.length) * 100;

  const executeAction = async () => {
    if (!step.action) return;
    
    setLoading(true);
    setActionResult(null);
    
    try {
      const response = await fetch(step.action.endpoint, {
        method: step.action.method,
        headers: { 'Content-Type': 'application/json' },
        body: step.action.body ? JSON.stringify(step.action.body) : undefined
      });
      const data = await response.json();
      
      if (data.success !== false) {
        setActionResult('✓ Acción ejecutada correctamente');
        setCompletedSteps(prev => new Set(Array.from(prev).concat(step.id)));
      } else {
        setActionResult(`⚠ ${data.error || data.axiom_violation || 'Error en la acción'}`);
      }
    } catch (err) {
      setActionResult('✗ Error de conexión');
    } finally {
      setLoading(false);
    }
  };

  const nextStep = () => {
    if (currentStep < TUTORIAL_STEPS.length - 1) {
      setCurrentStep(currentStep + 1);
      setActionResult(null);
    }
  };

  const prevStep = () => {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
      setActionResult(null);
    }
  };

  const restart = () => {
    setCurrentStep(0);
    setCompletedSteps(new Set());
    setActionResult(null);
  };

  return (
    <div className="bg-black/90 rounded-lg border border-cyan-500/50 p-4 max-w-lg mx-auto" data-testid="interactive-tutorial">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2 text-cyan-400">
          <BookOpen className="w-5 h-5" />
          <span className="font-bold text-sm">TUTORIAL INTERACTIVO</span>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={restart}
            className="p-1 text-gray-400 hover:text-cyan-400 transition-colors"
            title="Reiniciar"
            data-testid="button-restart-tutorial"
          >
            <RotateCcw className="w-4 h-4" />
          </button>
          {onClose && (
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-white text-lg"
              data-testid="button-close-tutorial"
            >
              ×
            </button>
          )}
        </div>
      </div>

      <div className="h-1 bg-gray-700 rounded-full mb-4">
        <motion.div
          className="h-full bg-cyan-500 rounded-full"
          initial={{ width: 0 }}
          animate={{ width: `${progress}%` }}
        />
      </div>

      <div className="text-xs text-gray-400 mb-2">
        Paso {currentStep + 1} de {TUTORIAL_STEPS.length}
      </div>

      <AnimatePresence mode="wait">
        <motion.div
          key={step.id}
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: -20 }}
          className="space-y-4"
        >
          <div className="flex items-center gap-3">
            <div className={`p-2 rounded-lg ${completedSteps.has(step.id) ? 'bg-green-500/20 text-green-400' : 'bg-cyan-500/20 text-cyan-400'}`}>
              {completedSteps.has(step.id) ? <Check className="w-6 h-6" /> : step.icon}
            </div>
            <h3 className="text-white font-bold">{step.title}</h3>
          </div>

          <p className="text-gray-300 text-sm leading-relaxed">
            {step.content}
          </p>

          {step.action && (
            <div className="bg-cyan-500/10 rounded-lg p-3 border border-cyan-500/30">
              <button
                onClick={executeAction}
                disabled={loading}
                className="w-full py-2 bg-cyan-500/20 text-cyan-400 rounded border border-cyan-500/50 hover:bg-cyan-500/30 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
                data-testid={`button-action-${step.id}`}
              >
                {loading ? (
                  <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity }}>
                    <Zap className="w-4 h-4" />
                  </motion.div>
                ) : (
                  <>
                    <Play className="w-4 h-4" />
                    {step.action.label}
                  </>
                )}
              </button>
              
              {actionResult && (
                <motion.div
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className={`mt-2 text-xs text-center ${actionResult.startsWith('✓') ? 'text-green-400' : actionResult.startsWith('⚠') ? 'text-yellow-400' : 'text-red-400'}`}
                >
                  {actionResult}
                </motion.div>
              )}
            </div>
          )}
        </motion.div>
      </AnimatePresence>

      <div className="flex justify-between mt-6">
        <button
          onClick={prevStep}
          disabled={currentStep === 0}
          className="px-4 py-2 text-gray-400 hover:text-white disabled:opacity-30 flex items-center gap-1 transition-colors"
          data-testid="button-prev-step"
        >
          <ChevronLeft className="w-4 h-4" />
          Anterior
        </button>
        
        {currentStep < TUTORIAL_STEPS.length - 1 ? (
          <button
            onClick={nextStep}
            className="px-4 py-2 bg-cyan-500/20 text-cyan-400 rounded border border-cyan-500/50 hover:bg-cyan-500/30 flex items-center gap-1 transition-all"
            data-testid="button-next-step"
          >
            Siguiente
            <ChevronRight className="w-4 h-4" />
          </button>
        ) : (
          <button
            onClick={onClose}
            className="px-4 py-2 bg-green-500/20 text-green-400 rounded border border-green-500/50 hover:bg-green-500/30 flex items-center gap-1 transition-all"
            data-testid="button-finish-tutorial"
          >
            <Check className="w-4 h-4" />
            Finalizar
          </button>
        )}
      </div>

      <div className="flex justify-center gap-1 mt-4">
        {TUTORIAL_STEPS.map((s, i) => (
          <button
            key={s.id}
            onClick={() => { setCurrentStep(i); setActionResult(null); }}
            className={`w-2 h-2 rounded-full transition-all ${
              i === currentStep 
                ? 'bg-cyan-400 w-4' 
                : completedSteps.has(s.id) 
                  ? 'bg-green-500' 
                  : 'bg-gray-600'
            }`}
            data-testid={`dot-step-${i}`}
          />
        ))}
      </div>
    </div>
  );
}
