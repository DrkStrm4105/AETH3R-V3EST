import { useEffect, useState, useRef } from "react"
import { Button } from "./ui/button"
import { X, ChevronRight, ChevronLeft, Play } from "lucide-react"

const HIGHLIGHT_CLASSES = [
  "ring-4",
  "ring-primary/50",
  "ring-offset-4",
  "ring-offset-background",
  "rounded-lg",
  "transition-all",
  "duration-1000",
]

type Step = {
  targetId: string
  title: string
  titleEn: string
  content: string
  contentEn: string
}

const steps: Step[] = [
  {
    targetId: "tour-start",
    title: "Bienvenido a Æth3RÍA",
    titleEn: "Welcome to Æth3RÍA",
    content: "Este es un laboratorio de investigación epistemológica. No publicamos garantías, solo exploramos el espacio de posibilidades. El principio rector es conservar posibilidades hasta que los datos obliguen a colapsarlas.",
    contentEn: "This is an epistemological research lab. We don't publish guarantees, we just explore the space of possibilities. The guiding principle is to conserve possibilities until data forces their collapse."
  },
  {
    targetId: "tour-leyenda",
    title: "El Sistema Visual",
    titleEn: "The Visual System",
    content: "Para entender la interfaz, hemos diferenciado dos capas: [ARC] Registro Archival para datos inmutables y [INT] Capa Didáctica para elementos interactivos y controles como este tour.",
    contentEn: "To understand the interface, we've differentiated two layers: [ARC] Archival Record for immutable data and [INT] Didactic Layer for interactive elements and controls like this tour."
  },
  {
    targetId: "tour-regla-0",
    title: "Regla 0",
    titleEn: "Rule 0",
    content: "La regla de no-sobreafirmación. Toda afirmación que implique una garantía debe tener respaldo empírico. Si no lo tiene, es puramente exploratoria.",
    contentEn: "The no-overclaim rule. Any statement implying a guarantee must have empirical backing. If it doesn't, it is purely exploratory."
  },
  {
    targetId: "tour-axiomas",
    title: "Axiomas (F1-F4)",
    titleEn: "Axioms (F1-F4)",
    content: "Los fundamentos irrevocables del laboratorio. F1 exige conocer el régimen (validez); F2 prohíbe metáforas inútiles; F3 previene colapsos prematuros; F4 exige construir memoria.",
    contentEn: "The irrevocable foundations of the lab. F1 demands knowing the regime (validity); F2 forbids useless metaphors; F3 prevents premature collapses; F4 demands building memory."
  },
  {
    targetId: "tour-teorema",
    title: "El Teorema Antipodal",
    titleEn: "The Antipodal Theorem",
    content: "Una demostración central. Observa cómo desglosamos las bases, las expectativas y si la hipótesis alternativa (H_a) se confirma. 'Sharpiza' muestra cómo al invertir la mirada revelamos estructuras ocultas.",
    contentEn: "A central demonstration. Notice how we break down the bases, expectations, and whether the alternative hypothesis (H_a) is confirmed. 'Sharpiza' shows how inverting the view reveals hidden structures."
  },
  {
    targetId: "tour-sellos",
    title: "Vitrina de Sellos",
    titleEn: "Seal Showcase",
    content: "La escalera de confianza: Lápiz tenue (exploratorio) → Tinta provisional (probado parcialmente) → Tinta firme (preregistrado y verificado). El color y estilo reflejan la solidez de la afirmación.",
    contentEn: "The confidence ladder: Light pencil (exploratory) → Provisional ink (partially tested) → Firm ink (preregistered and verified). Color and style reflect the solidity of the statement."
  },
  {
    targetId: "tour-protocolos",
    title: "Protocolos (Π)",
    titleEn: "Protocols (Π)",
    content: "Métodos formales (Π, Σ, Λ, Ξ) para asegurar el rigor de nuestras investigaciones y las métricas de evaluación de dichos protocolos.",
    contentEn: "Formal methods (Π, Σ, Λ, Ξ) to ensure the rigor of our research and the evaluation metrics of those protocols."
  },
  {
    targetId: "tour-glosario",
    title: "Glosario Epistemológico",
    titleEn: "Epistemological Glossary",
    content: "El vocabulario preciso del laboratorio. Aquí definimos exactamente qué significa 'ablación', 'régimen' o 'falsador'.",
    contentEn: "The precise vocabulary of the lab. Here we define exactly what 'ablation', 'regime', or 'falsifier' mean."
  }
]

export function GuidedTour() {
  const [isOpen, setIsOpen] = useState(false)
  const [currentStep, setCurrentStep] = useState(0)
  const [hasSeenTour, setHasSeenTour] = useState(true) // default true to prevent hydration mismatch
  const closeButtonRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    const seen = localStorage.getItem("aetheria-tour-seen")
    setHasSeenTour(!!seen)
    if (!seen) {
      // Auto-start after a short delay
      const timer = window.setTimeout(() => setIsOpen(true), 1500)
      return () => window.clearTimeout(timer)
    }
    return undefined
  }, [])

  const closeTour = () => {
    setIsOpen(false)
    localStorage.setItem("aetheria-tour-seen", "true")
    setHasSeenTour(true)
  }

  const startTour = () => {
    setCurrentStep(0)
    setIsOpen(true)
  }

  useEffect(() => {
    if (isOpen) {
      const targetId = steps[currentStep].targetId
      const element = document.getElementById(targetId)
      if (element) {
        element.scrollIntoView({ behavior: "smooth", block: "center" })
        // Add highlight classes temporarily
        element.classList.add(...HIGHLIGHT_CLASSES)

        return () => {
          element.classList.remove(...HIGHLIGHT_CLASSES)
        }
      }
    }
    return undefined
  }, [isOpen, currentStep])

  // Escape-to-close and focus management for the tour dialog
  useEffect(() => {
    if (!isOpen) return undefined
    closeButtonRef.current?.focus()
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") closeTour()
    }
    window.addEventListener("keydown", onKeyDown)
    return () => window.removeEventListener("keydown", onKeyDown)
  }, [isOpen])

  return (
    <>
      {!isOpen && (
        <Button
          variant="outline"
          size="sm"
          className="fixed bottom-6 right-6 md:bottom-8 md:right-8 z-50 rounded-full border-dashed border-accent/40 bg-accent/5 backdrop-blur-md hover:bg-accent/10 text-accent gap-2 h-9 px-4 font-serif shadow-sm"
          onClick={startTour}
          data-testid="button-start-tour"
        >
          <Play className="h-3 w-3" />
          <span>
            {hasSeenTour ? "Revisar Visita" : "Visita Guiada"}{" "}
            <span className="text-xs font-sans opacity-70">
              {hasSeenTour ? "(Replay Tour)" : "(Tour)"}
            </span>
          </span>
        </Button>
      )}

      {isOpen && (
        <div className="fixed inset-0 z-50 pointer-events-none flex items-end justify-center md:items-center p-4 pb-24 md:pb-4">
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="tour-step-title"
            className="bg-card/95 backdrop-blur-xl border border-dashed border-accent/40 shadow-2xl rounded-xl p-6 max-w-sm w-full pointer-events-auto animate-in fade-in slide-in-from-bottom-8 duration-500 relative"
          >
            <div className="absolute top-0 left-1/2 -translate-x-1/2 -translate-y-1/2 bg-background px-2 border border-dashed border-accent/40 text-accent font-mono text-[10px] uppercase rounded-full">
              INT
            </div>

            <button
              ref={closeButtonRef}
              onClick={closeTour}
              aria-label="Cerrar visita guiada (Close tour)"
              className="absolute top-4 right-4 text-muted-foreground hover:text-foreground transition-colors"
            >
              <X className="h-4 w-4" />
            </button>
            
            <div className="space-y-4">
              <div>
                <p className="font-mono text-xs text-accent/70 mb-1 uppercase tracking-widest">
                  Paso {currentStep + 1} de {steps.length}
                </p>
                <h3 id="tour-step-title" className="font-serif text-xl font-bold text-accent">{steps[currentStep].title}</h3>
                <p className="text-sm font-serif italic text-muted-foreground mb-3">{steps[currentStep].titleEn}</p>
                
                <p className="text-sm text-foreground leading-relaxed">{steps[currentStep].content}</p>
                <p className="text-sm text-muted-foreground leading-relaxed mt-2 italic border-l-2 border-accent/20 pl-3">{steps[currentStep].contentEn}</p>
              </div>

              <div className="flex items-center justify-between pt-4 border-t border-border/50">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setCurrentStep(prev => Math.max(0, prev - 1))}
                  disabled={currentStep === 0}
                  className="font-serif text-accent hover:text-accent hover:bg-accent/10"
                >
                  <ChevronLeft className="h-4 w-4 mr-1" />
                  Anterior
                </Button>
                
                {currentStep < steps.length - 1 ? (
                  <Button
                    size="sm"
                    onClick={() => setCurrentStep(prev => Math.min(steps.length - 1, prev + 1))}
                    className="font-serif bg-accent text-accent-foreground hover:bg-accent/90"
                  >
                    Siguiente
                    <ChevronRight className="h-4 w-4 ml-1" />
                  </Button>
                ) : (
                  <Button
                    size="sm"
                    onClick={closeTour}
                    className="font-serif bg-accent text-accent-foreground hover:bg-accent/90"
                  >
                    Finalizar
                    <X className="h-4 w-4 ml-1" />
                  </Button>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  )
}
