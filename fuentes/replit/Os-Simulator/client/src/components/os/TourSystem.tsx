import { useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  ChevronRight, ChevronLeft, X, Minimize2, Maximize2,
  GraduationCap, CheckCircle2, Circle, Play, Clock, Sparkles, BookOpen
} from "lucide-react";
import { useTourSystem, TOURS, type Tour } from "@/hooks/useTourSystem";
import { TourRewardModal } from "./TourRewardModal";

const CATEGORY_LABELS: Record<string, string> = {
  intro: "Introducción",
  kernel: "Kernel",
  ai: "IA",
  network: "Red SELF",
  economy: "Economía",
  philosophy: "Filosofía",
};

interface TourSystemProps {
  onOpenWindow?: (windowId: string) => void;
}

export function TourSystem({ onOpenWindow }: TourSystemProps) {
  const {
    tours, activeTour, currentStep, stepIndex, totalSteps, tourProgress,
    spotlightRect, isMinimized, showSelector, completedTours, firstVisit,
    pendingReward, claimReward,
    setIsMinimized, setShowSelector, startTour, endTour, nextStep, prevStep,
    goToStep, dismissFirstVisit,
  } = useTourSystem();

  const handleAction = useCallback(() => {
    if (!currentStep?.action) return;
    if (currentStep.action.windowId && onOpenWindow) {
      onOpenWindow(currentStep.action.windowId);
    }
  }, [currentStep, onOpenWindow]);

  useEffect(() => {
    if (firstVisit) {
      const t = setTimeout(() => setShowSelector(true), 1800);
      return () => clearTimeout(t);
    }
  }, [firstVisit, setShowSelector]);

  const isLast = stepIndex === totalSteps - 1;
  const isFirst = stepIndex === 0;

  const spotlightPadding = currentStep?.spotlightPadding ?? 12;

  return (
    <>
      {/* Spotlight overlay */}
      <AnimatePresence>
        {activeTour && !isMinimized && spotlightRect && (
          <motion.div
            key="spotlight"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 pointer-events-none"
            style={{ zIndex: 48 }}
          >
            <svg className="absolute inset-0 w-full h-full" style={{ pointerEvents: 'none' }}>
              <defs>
                <mask id="spotlight-mask">
                  <rect width="100%" height="100%" fill="white" />
                  <rect
                    x={spotlightRect.left - spotlightPadding}
                    y={spotlightRect.top - spotlightPadding}
                    width={spotlightRect.width + spotlightPadding * 2}
                    height={spotlightRect.height + spotlightPadding * 2}
                    rx="8"
                    fill="black"
                  />
                </mask>
              </defs>
              <rect width="100%" height="100%" fill="rgba(0,0,0,0.72)" mask="url(#spotlight-mask)" />
              <rect
                x={spotlightRect.left - spotlightPadding}
                y={spotlightRect.top - spotlightPadding}
                width={spotlightRect.width + spotlightPadding * 2}
                height={spotlightRect.height + spotlightPadding * 2}
                rx="8"
                fill="none"
                stroke={activeTour.color}
                strokeWidth="2"
                strokeDasharray="6 3"
                opacity="0.8"
              />
            </svg>
          </motion.div>
        )}
        {activeTour && !isMinimized && !spotlightRect && currentStep?.position !== 'center' && (
          <motion.div
            key="overlay-plain"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/50 pointer-events-none"
            style={{ zIndex: 48 }}
          />
        )}
      </AnimatePresence>

      {/* First-visit welcome banner */}
      <AnimatePresence>
        {firstVisit && !activeTour && !showSelector && (
          <motion.div
            key="welcome-banner"
            initial={{ opacity: 0, y: -30 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -30 }}
            transition={{ delay: 0.8, type: 'spring', damping: 20 }}
            className="fixed top-16 left-1/2 -translate-x-1/2 z-50 pointer-events-auto"
          >
            <div className="flex items-center gap-3 bg-black/90 border border-green-500/40 rounded-xl px-4 py-3 shadow-2xl shadow-green-900/30 backdrop-blur-xl">
              <span className="text-2xl">∞</span>
              <div>
                <div className="text-green-300 font-mono text-sm font-bold">¡Bienvenido a ÆTHER-OS!</div>
                <div className="text-zinc-400 text-xs">¿Quieres un tour guiado del sistema?</div>
              </div>
              <button
                onClick={() => { dismissFirstVisit(); setShowSelector(true); }}
                className="px-3 py-1.5 bg-green-500/20 hover:bg-green-500/40 border border-green-500/50 rounded-lg text-green-300 text-xs font-mono transition-all"
                data-testid="button-open-tour-selector"
              >
                Explorar Tours
              </button>
              <button
                onClick={dismissFirstVisit}
                className="text-zinc-600 hover:text-zinc-400 transition-colors"
              >
                <X size={14} />
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Tour selector modal */}
      <AnimatePresence>
        {showSelector && !activeTour && (
          <motion.div
            key="selector"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center pointer-events-auto"
          >
            <div className="absolute inset-0 bg-black/70 backdrop-blur-sm" onClick={() => setShowSelector(false)} />
            <motion.div
              initial={{ opacity: 0, scale: 0.92, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.92, y: 20 }}
              transition={{ type: 'spring', damping: 22, stiffness: 280 }}
              className="relative bg-zinc-950 border border-zinc-700/60 rounded-2xl shadow-2xl w-full max-w-2xl mx-4 overflow-hidden"
              data-testid="tour-selector-modal"
            >
              {/* Header */}
              <div className="px-6 py-4 border-b border-zinc-800 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-lg bg-green-500/10 border border-green-500/30 flex items-center justify-center">
                    <GraduationCap size={18} className="text-green-400" />
                  </div>
                  <div>
                    <div className="text-white font-bold text-sm">Tours Guiados</div>
                    <div className="text-zinc-500 text-xs font-mono">Elige un recorrido para explorar ÆTHER-OS</div>
                  </div>
                </div>
                <button
                  onClick={() => setShowSelector(false)}
                  className="text-zinc-600 hover:text-zinc-300 transition-colors"
                  data-testid="button-close-tour-selector"
                >
                  <X size={18} />
                </button>
              </div>

              {/* Tours grid */}
              <div className="p-4 grid grid-cols-1 sm:grid-cols-2 gap-3 max-h-[480px] overflow-y-auto">
                {tours.map(tour => {
                  const isCompleted = completedTours.includes(tour.id);
                  return (
                    <motion.button
                      key={tour.id}
                      whileHover={{ scale: 1.015 }}
                      whileTap={{ scale: 0.98 }}
                      onClick={() => startTour(tour.id)}
                      className="text-left p-4 rounded-xl border transition-all relative overflow-hidden group"
                      style={{
                        borderColor: isCompleted ? tour.color + '44' : '#3f3f46',
                        backgroundColor: isCompleted ? tour.color + '08' : '#09090b',
                      }}
                      data-testid={`button-start-tour-${tour.id}`}
                    >
                      <div
                        className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity"
                        style={{ background: `radial-gradient(ellipse at top left, ${tour.color}10, transparent 70%)` }}
                      />
                      <div className="flex items-start justify-between gap-2 mb-2">
                        <div className="flex items-center gap-2">
                          <span className="text-xl leading-none">{tour.icon}</span>
                          <div>
                            <div className="text-white text-sm font-bold leading-tight">{tour.title}</div>
                            <div className="text-zinc-500 text-[11px] mt-0.5">{tour.subtitle}</div>
                          </div>
                        </div>
                        {isCompleted ? (
                          <CheckCircle2 size={16} style={{ color: tour.color }} className="flex-shrink-0 mt-0.5" />
                        ) : (
                          <Play size={14} className="text-zinc-600 flex-shrink-0 mt-0.5 group-hover:text-zinc-300 transition-colors" />
                        )}
                      </div>
                      <div className="flex items-center gap-3">
                        <span
                          className="text-[10px] px-1.5 py-0.5 rounded font-mono"
                          style={{ backgroundColor: tour.color + '18', color: tour.color }}
                        >
                          {CATEGORY_LABELS[tour.category]}
                        </span>
                        <span className="text-[10px] text-zinc-600 flex items-center gap-1">
                          <Clock size={9} />
                          ~{tour.estimatedMinutes} min
                        </span>
                        <span className="text-[10px] text-zinc-600">
                          {tour.steps.length} pasos
                        </span>
                      </div>
                      {isCompleted && (
                        <div className="mt-1.5 text-[10px]" style={{ color: tour.color + 'aa' }}>
                          ✓ Completado — clic para repetir
                        </div>
                      )}
                    </motion.button>
                  );
                })}
              </div>

              {/* Footer */}
              <div className="px-6 py-3 border-t border-zinc-800 flex items-center justify-between">
                <span className="text-zinc-600 text-[11px] font-mono">
                  {completedTours.length}/{tours.length} tours completados
                </span>
                <button
                  onClick={() => setShowSelector(false)}
                  className="text-zinc-500 hover:text-zinc-300 text-xs transition-colors"
                >
                  Explorar sin guía
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Active tour card */}
      <AnimatePresence>
        {activeTour && currentStep && (
          <motion.div
            key={`tour-card-${stepIndex}`}
            initial={{ opacity: 0, y: 16, scale: 0.96 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 8, scale: 0.97 }}
            transition={{ type: 'spring', damping: 22, stiffness: 300 }}
            className="fixed z-[52] pointer-events-auto"
            style={getCardPosition(currentStep.position, spotlightRect)}
            data-testid="tour-active-card"
          >
            {isMinimized ? (
              /* Minimized pill */
              <div
                className="flex items-center gap-2 bg-black/90 border rounded-full px-3 py-2 shadow-lg cursor-pointer backdrop-blur-xl"
                style={{ borderColor: activeTour.color + '55' }}
                onClick={() => setIsMinimized(false)}
              >
                <span className="text-base leading-none">{activeTour.icon}</span>
                <span className="text-xs font-mono" style={{ color: activeTour.color }}>
                  {activeTour.title}
                </span>
                <span className="text-zinc-600 text-[10px]">
                  {stepIndex + 1}/{totalSteps}
                </span>
                <Maximize2 size={11} className="text-zinc-500" />
              </div>
            ) : (
              /* Full card */
              <div
                className="w-80 bg-black/95 border rounded-xl shadow-2xl backdrop-blur-xl overflow-hidden"
                style={{ borderColor: activeTour.color + '44' }}
              >
                {/* Progress bar */}
                <div className="h-0.5 bg-zinc-900 w-full">
                  <motion.div
                    className="h-full"
                    style={{ backgroundColor: activeTour.color }}
                    animate={{ width: `${tourProgress}%` }}
                    transition={{ duration: 0.4 }}
                  />
                </div>

                {/* Header */}
                <div className="px-4 pt-3 pb-0 flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="text-base leading-none">{activeTour.icon}</span>
                    <div>
                      <div className="text-[10px] text-zinc-500 font-mono">{activeTour.title}</div>
                      <div className="text-[9px]" style={{ color: activeTour.color + 'aa' }}>
                        Paso {stepIndex + 1} de {totalSteps}
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center gap-1">
                    <button
                      onClick={() => setIsMinimized(true)}
                      className="text-zinc-600 hover:text-zinc-300 p-1 transition-colors"
                      data-testid="button-tour-minimize"
                    >
                      <Minimize2 size={12} />
                    </button>
                    <button
                      onClick={() => endTour(false)}
                      className="text-zinc-600 hover:text-zinc-300 p-1 transition-colors"
                      data-testid="button-tour-close"
                    >
                      <X size={12} />
                    </button>
                  </div>
                </div>

                {/* Step dots */}
                <div className="px-4 pt-2 pb-1 flex gap-1 flex-wrap">
                  {activeTour.steps.map((_, i) => (
                    <button
                      key={i}
                      onClick={() => goToStep(i)}
                      className="transition-all rounded-full"
                      style={{
                        width: i === stepIndex ? 16 : 6,
                        height: 6,
                        backgroundColor: i === stepIndex
                          ? activeTour.color
                          : i < stepIndex
                            ? activeTour.color + '55'
                            : '#3f3f46',
                      }}
                      data-testid={`button-tour-dot-${i}`}
                    />
                  ))}
                </div>

                {/* Content */}
                <div className="px-4 py-3">
                  <h3 className="text-white font-bold text-sm mb-2">{currentStep.title}</h3>
                  <div className="text-zinc-400 text-[12px] leading-relaxed whitespace-pre-line">
                    {formatContent(currentStep.content)}
                  </div>

                  {/* Tip */}
                  {currentStep.tip && (
                    <motion.div
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      transition={{ delay: 0.3 }}
                      className="mt-2.5 flex gap-2 items-start p-2 rounded-lg"
                      style={{ backgroundColor: activeTour.color + '10', borderLeft: `2px solid ${activeTour.color}44` }}
                    >
                      <Sparkles size={11} className="flex-shrink-0 mt-0.5" style={{ color: activeTour.color }} />
                      <span className="text-[10px]" style={{ color: activeTour.color + 'cc' }}>
                        {currentStep.tip}
                      </span>
                    </motion.div>
                  )}

                  {/* Action button */}
                  {currentStep.action && (
                    <button
                      onClick={handleAction}
                      className="mt-2.5 w-full py-1.5 rounded-lg text-[11px] font-mono transition-all border"
                      style={{
                        backgroundColor: activeTour.color + '14',
                        borderColor: activeTour.color + '44',
                        color: activeTour.color,
                      }}
                      data-testid={`button-tour-action-${stepIndex}`}
                    >
                      → {currentStep.action.label}
                    </button>
                  )}
                </div>

                {/* Navigation */}
                <div className="px-4 pb-3 flex items-center justify-between gap-2">
                  <button
                    onClick={() => prevStep()}
                    disabled={isFirst}
                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg border border-zinc-800 text-zinc-400 hover:text-zinc-200 hover:border-zinc-600 disabled:opacity-30 disabled:cursor-not-allowed transition-all text-[11px]"
                    data-testid="button-tour-prev"
                  >
                    <ChevronLeft size={12} />
                    Atrás
                  </button>

                  <button
                    onClick={() => { if (isLast) endTour(true); else nextStep(); }}
                    className="flex items-center gap-1 px-4 py-1.5 rounded-lg font-mono text-[11px] font-bold transition-all"
                    style={{ backgroundColor: activeTour.color, color: '#000' }}
                    data-testid="button-tour-next"
                  >
                    {isLast ? 'Completar' : 'Siguiente'}
                    {!isLast && <ChevronRight size={12} />}
                  </button>
                </div>

                {/* Skip / change tour */}
                <div className="px-4 pb-2 flex justify-center">
                  <button
                    onClick={() => { endTour(false); setShowSelector(true); }}
                    className="text-[10px] text-zinc-700 hover:text-zinc-500 transition-colors"
                    data-testid="button-tour-change"
                  >
                    Cambiar tour
                  </button>
                </div>
              </div>
            )}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Tour reward celebration modal */}
      <TourRewardModal reward={pendingReward} onClaim={claimReward} />
    </>
  );
}

/* Floating trigger button — always visible */
export function TourButton({ onClick, completedCount, totalCount }: {
  onClick: () => void;
  completedCount: number;
  totalCount: number;
}) {
  return (
    <motion.button
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
      onClick={onClick}
      className="flex items-center gap-1.5 h-7 px-2.5 rounded-lg border border-green-700/40 bg-green-900/20 hover:bg-green-900/40 text-green-400 hover:text-green-300 transition-all font-mono text-[10px]"
      data-testid="button-open-tours"
      title="Tours Guiados"
    >
      <BookOpen size={12} />
      <span>TOURS</span>
      {completedCount > 0 && (
        <span className="text-[9px] text-green-600">{completedCount}/{totalCount}</span>
      )}
    </motion.button>
  );
}

/* Helpers */
function getCardPosition(
  position: string | undefined,
  spotlightRect: DOMRect | null
): React.CSSProperties {
  const pad = 16;
  const cardW = 320;
  const cardH = 380;

  if (spotlightRect && position && position !== 'center') {
    if (position === 'right') {
      return {
        left: Math.min(spotlightRect.right + pad, window.innerWidth - cardW - pad),
        top: Math.max(pad, Math.min(spotlightRect.top, window.innerHeight - cardH - pad)),
      };
    }
    if (position === 'left') {
      return {
        right: Math.max(pad, window.innerWidth - spotlightRect.left + pad),
        top: Math.max(pad, Math.min(spotlightRect.top, window.innerHeight - cardH - pad)),
      };
    }
    if (position === 'bottom') {
      return {
        top: Math.min(spotlightRect.bottom + pad, window.innerHeight - cardH - pad),
        left: Math.max(pad, Math.min(spotlightRect.left, window.innerWidth - cardW - pad)),
      };
    }
    if (position === 'top') {
      return {
        bottom: Math.max(pad, window.innerHeight - spotlightRect.top + pad),
        left: Math.max(pad, Math.min(spotlightRect.left, window.innerWidth - cardW - pad)),
      };
    }
  }

  // Center
  return {
    left: '50%',
    top: '50%',
    transform: 'translate(-50%, -50%)',
  };
}

function formatContent(content: string): React.ReactNode {
  const parts = content.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  return parts.map((part, i) => {
    if (part.startsWith('**') && part.endsWith('**')) {
      return <strong key={i} className="text-white font-semibold">{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith('`') && part.endsWith('`')) {
      return <code key={i} className="font-mono text-green-400 bg-green-900/20 px-1 rounded text-[11px]">{part.slice(1, -1)}</code>;
    }
    return part;
  });
}
