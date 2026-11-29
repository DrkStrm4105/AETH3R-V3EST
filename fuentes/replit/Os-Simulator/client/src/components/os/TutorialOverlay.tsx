import { motion, AnimatePresence } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { X, ChevronLeft, ChevronRight, Sparkles, GraduationCap } from 'lucide-react';
import type { TutorialStep } from '@/hooks/useTutorial';

interface TutorialOverlayProps {
  isActive: boolean;
  currentStep: TutorialStep | undefined;
  currentStepIndex: number;
  totalSteps: number;
  progress: number;
  awaitingCommand: boolean;
  onNext: () => void;
  onPrev: () => void;
  onEnd: () => void;
}

const highlightStyles: Record<string, string> = {
  'terminal': '[data-testid="terminal-container"]',
  'processes': '[data-testid="process-viewer"]',
  'memory': '[data-testid="memory-map"]',
  'resonance': '[data-testid="resonance-radar"]',
  'qml': '[data-testid="qml-panel"]',
  'controls': '[data-testid="kernel-controls"]',
  'ternary-bus': '[data-testid="ternary-bus"]'
};

export function TutorialOverlay({
  isActive,
  currentStep,
  currentStepIndex,
  totalSteps,
  progress,
  awaitingCommand,
  onNext,
  onPrev,
  onEnd
}: TutorialOverlayProps) {
  if (!isActive || !currentStep) return null;

  const isCenter = currentStep.position === 'center';
  const isFirst = currentStepIndex === 0;
  const isLast = currentStepIndex === totalSteps - 1;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 pointer-events-none">
        {!isCenter && currentStep.highlight && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 bg-black/60 pointer-events-auto"
            onClick={onEnd}
          />
        )}
        
        {isCenter && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 bg-black/70 pointer-events-auto"
          />
        )}

        <motion.div
          initial={{ opacity: 0, y: 20, scale: 0.95 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 20, scale: 0.95 }}
          transition={{ type: 'spring', damping: 25, stiffness: 300 }}
          className={`
            pointer-events-auto absolute
            ${isCenter ? 'left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2' : ''}
            ${currentStep.position === 'right' ? 'left-4 top-1/2 -translate-y-1/2' : ''}
            ${currentStep.position === 'left' ? 'right-4 top-1/2 -translate-y-1/2' : ''}
            ${currentStep.position === 'top' ? 'left-1/2 -translate-x-1/2 bottom-4' : ''}
            ${currentStep.position === 'bottom' ? 'left-1/2 -translate-x-1/2 top-4' : ''}
          `}
        >
          <div 
            className="bg-background/95 backdrop-blur-xl border border-primary/30 rounded-xl shadow-2xl shadow-primary/20 p-6 max-w-md"
            data-testid="tutorial-card"
          >
            <div className="flex items-start justify-between gap-4 mb-4">
              <div className="flex items-center gap-2">
                <div className="w-10 h-10 rounded-full bg-gradient-to-br from-primary to-purple-500 flex items-center justify-center">
                  <GraduationCap className="w-5 h-5 text-primary-foreground" />
                </div>
                <div>
                  <div className="text-xs text-muted-foreground">
                    Paso {currentStepIndex + 1} de {totalSteps}
                  </div>
                  <h3 className="font-bold text-foreground">{currentStep.title}</h3>
                </div>
              </div>
              <Button
                variant="ghost"
                size="icon"
                onClick={onEnd}
                className="shrink-0"
                data-testid="tutorial-close"
              >
                <X className="w-4 h-4" />
              </Button>
            </div>

            <Progress value={progress} className="h-1 mb-4" />

            <p className="text-sm text-muted-foreground mb-4 leading-relaxed">
              {currentStep.description}
            </p>

            {awaitingCommand && currentStep.command && (
              <motion.div
                initial={{ opacity: 0, y: 5 }}
                animate={{ opacity: 1, y: 0 }}
                className="mb-4 p-3 bg-primary/10 border border-primary/30 rounded-lg"
              >
                <div className="flex items-center gap-2 text-sm">
                  <Sparkles className="w-4 h-4 text-primary animate-pulse" />
                  <span className="text-muted-foreground">Escribe:</span>
                  <code className="font-mono font-bold text-primary">
                    {currentStep.command}
                  </code>
                </div>
              </motion.div>
            )}

            <div className="flex items-center justify-between gap-2">
              {!isFirst ? (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={onPrev}
                  className="gap-1"
                  data-testid="tutorial-prev"
                >
                  <ChevronLeft className="w-4 h-4" />
                  Anterior
                </Button>
              ) : (
                <div />
              )}

              {awaitingCommand ? (
                <span className="text-xs text-muted-foreground animate-pulse">
                  Esperando comando...
                </span>
              ) : (
                <Button
                  size="sm"
                  onClick={isLast ? onEnd : onNext}
                  className="gap-1 bg-gradient-to-r from-primary to-purple-500 hover:from-primary/90 hover:to-purple-500/90"
                  data-testid="tutorial-next"
                >
                  {isLast ? 'Finalizar' : 'Siguiente'}
                  {!isLast && <ChevronRight className="w-4 h-4" />}
                </Button>
              )}
            </div>
          </div>
        </motion.div>

        {currentStep.highlight && (
          <style>{`
            ${highlightStyles[currentStep.highlight]} {
              position: relative;
              z-index: 51;
              box-shadow: 0 0 0 4px hsl(var(--primary) / 0.5), 0 0 30px hsl(var(--primary) / 0.3);
              border-radius: 8px;
              animation: tutorial-pulse 2s ease-in-out infinite;
            }
            @keyframes tutorial-pulse {
              0%, 100% { box-shadow: 0 0 0 4px hsl(var(--primary) / 0.5), 0 0 30px hsl(var(--primary) / 0.3); }
              50% { box-shadow: 0 0 0 6px hsl(var(--primary) / 0.7), 0 0 50px hsl(var(--primary) / 0.5); }
            }
          `}</style>
        )}
      </div>
    </AnimatePresence>
  );
}

export function TutorialButton({ onClick }: { onClick: () => void }) {
  return (
    <Button
      variant="outline"
      size="sm"
      onClick={onClick}
      className="h-6 text-[9px] font-mono gap-0.5 px-1.5 border-primary/30 hover:border-primary/50 hover:bg-primary/10"
      data-testid="start-tutorial"
    >
      <GraduationCap className="w-2.5 h-2.5" />
      TUT
    </Button>
  );
}
