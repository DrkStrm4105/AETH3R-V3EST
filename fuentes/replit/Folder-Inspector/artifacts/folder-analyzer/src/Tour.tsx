import { useState, useEffect, useLayoutEffect, useCallback } from 'react';
import type { CSSProperties } from 'react';
import { buildTreeFromFiles, type FolderNode } from './folderTree';

export interface TourStep {
  selector: string;
  title: string;
  body: string;
}

const DEMO_FILES: [string, number][] = [
  ['Mi Proyecto/README.md', 4_300],
  ['Mi Proyecto/fotos/playa-01.jpg', 3_400_000],
  ['Mi Proyecto/fotos/playa-02.jpg', 2_900_000],
  ['Mi Proyecto/fotos/montaña.png', 5_100_000],
  ['Mi Proyecto/fotos/familia.jpg', 4_200_000],
  ['Mi Proyecto/videos/cumpleaños.mp4', 184_000_000],
  ['Mi Proyecto/videos/concierto.mp4', 122_000_000],
  ['Mi Proyecto/documentos/contrato.pdf', 1_200_000],
  ['Mi Proyecto/documentos/informe.docx', 480_000],
  ['Mi Proyecto/documentos/presupuesto.xlsx', 320_000],
  ['Mi Proyecto/documentos/notas.txt', 12_000],
  ['Mi Proyecto/música/cancion-01.mp3', 8_300_000],
  ['Mi Proyecto/música/cancion-02.mp3', 7_600_000],
  ['Mi Proyecto/código/src/App.tsx', 24_000],
  ['Mi Proyecto/código/src/index.ts', 8_400],
  ['Mi Proyecto/código/src/utils.ts', 11_200],
  ['Mi Proyecto/código/assets/logo.svg', 6_500],
  ['Mi Proyecto/código/assets/icono.png', 42_000],
];

export const DEMO_TREE: FolderNode = buildTreeFromFiles(
  DEMO_FILES.map(([webkitRelativePath, size]) => ({ webkitRelativePath, size })),
)!;

interface Rect {
  top: number;
  left: number;
  width: number;
  height: number;
}

const PAD = 8;
const TT_W = 340;

export function Tour({ steps, onFinish }: { steps: TourStep[]; onFinish: () => void }) {
  const [i, setI] = useState(0);
  const [rect, setRect] = useState<Rect | null>(null);

  const step = steps[i];
  const isLast = i === steps.length - 1;

  const measure = useCallback(() => {
    const el = document.querySelector(step.selector) as HTMLElement | null;
    if (!el) {
      setRect(null);
      return;
    }
    const r = el.getBoundingClientRect();
    setRect({ top: r.top, left: r.left, width: r.width, height: r.height });
  }, [step.selector]);

  useLayoutEffect(() => {
    const el = document.querySelector(step.selector) as HTMLElement | null;
    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    measure();
    const t = setTimeout(measure, 340);
    return () => clearTimeout(t);
  }, [step.selector, measure]);

  useEffect(() => {
    const onChange = () => measure();
    window.addEventListener('resize', onChange);
    window.addEventListener('scroll', onChange, true);
    return () => {
      window.removeEventListener('resize', onChange);
      window.removeEventListener('scroll', onChange, true);
    };
  }, [measure]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onFinish();
      else if (e.key === 'ArrowRight') setI(v => Math.min(v + 1, steps.length - 1));
      else if (e.key === 'ArrowLeft') setI(v => Math.max(v - 1, 0));
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onFinish, steps.length]);

  let ttStyle: CSSProperties;
  if (rect) {
    const placeBelow = rect.top + rect.height / 2 < window.innerHeight / 2;
    const left = Math.min(Math.max(rect.left, 16), window.innerWidth - TT_W - 16);
    ttStyle = placeBelow
      ? { top: rect.top + rect.height + PAD + 12, left }
      : { bottom: window.innerHeight - rect.top + PAD + 12, left };
  } else {
    ttStyle = { top: '50%', left: '50%', transform: 'translate(-50%, -50%)' };
  }

  return (
    <div className="fixed inset-0 z-50">
      {rect ? (
        <div
          className="absolute pointer-events-none transition-all duration-300"
          style={{
            top: rect.top - PAD,
            left: rect.left - PAD,
            width: rect.width + PAD * 2,
            height: rect.height + PAD * 2,
            boxShadow: '0 0 0 9999px rgba(0, 0, 0, 0.72)',
            outline: '2px solid rgba(77, 126, 255, 0.9)',
            borderRadius: 10,
          }}
        />
      ) : (
        <div className="absolute inset-0 bg-black/70" />
      )}

      <div
        className="absolute w-[340px] max-w-[calc(100vw-32px)] rounded-xl bg-card border border-border shadow-2xl p-4 animate-[fadeIn_0.2s_ease]"
        style={ttStyle}
      >
        <div className="flex items-center justify-between mb-2">
          <span className="text-xs font-medium text-primary">
            Paso {i + 1} de {steps.length}
          </span>
          <button
            onClick={onFinish}
            aria-label="Cerrar"
            className="text-muted-foreground/60 hover:text-foreground text-sm leading-none"
          >
            ✕
          </button>
        </div>

        <h3 className="text-sm font-semibold text-foreground mb-1">{step.title}</h3>
        <p className="text-sm text-muted-foreground leading-relaxed">{step.body}</p>

        <div className="flex items-center justify-between mt-4">
          <div className="flex gap-1.5 items-center">
            {steps.map((_, idx) => (
              <span
                key={idx}
                className={`h-1.5 rounded-full transition-all ${
                  idx === i ? 'w-5 bg-primary' : 'w-1.5 bg-white/20'
                }`}
              />
            ))}
          </div>
          <div className="flex items-center gap-2">
            {i > 0 && (
              <button
                onClick={() => setI(v => v - 1)}
                className="px-3 py-1.5 rounded-md text-xs text-muted-foreground hover:text-foreground border border-border transition-colors"
              >
                Anterior
              </button>
            )}
            <button
              onClick={() => (isLast ? onFinish() : setI(v => v + 1))}
              className="px-3 py-1.5 rounded-md text-xs font-medium bg-primary text-primary-foreground hover:opacity-90 transition-opacity"
            >
              {isLast ? 'Entendido' : 'Siguiente'}
            </button>
          </div>
        </div>

        {!isLast && (
          <button
            onClick={onFinish}
            className="mt-3 text-xs text-muted-foreground/50 hover:text-muted-foreground transition-colors"
          >
            Saltar tutorial
          </button>
        )}
      </div>
    </div>
  );
}
