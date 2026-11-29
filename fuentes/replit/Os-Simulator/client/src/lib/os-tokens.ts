/**
 * OS Tokens — paletas y tamaños compartidos por categoría.
 *
 * Antes: cada ventana hardcodeaba sus clases Tailwind y elegía colores e
 * iconos al azar. Drift visual entre BaseRadikal (verde), FitGml (verde+púrpura),
 * FractalInventory (amarillo), QuantumMarket (multi), etc.
 *
 * Ahora: las ventanas nuevas (y las que se vayan migrando) leen su paleta
 * desde acá según la categoría del cuadrante ontológico al que pertenecen.
 *
 * Mapeo (alineado con los 4 cuadrantes del README):
 *   ORDEN     → cyan   (estructura, axiomas, kernel)
 *   VECTOR    → green  (flujo, transición, experimentación)
 *   KHA0Z     → red    (caos controlado, anomalías)
 *   BIOETIKO  → purple (ética, memoria, identidad)
 */

export type OSCategory = "orden" | "vector" | "kha0z" | "bioetiko";

export interface CategoryTokens {
  /** Color principal del cuadrante (clase Tailwind text-*) */
  textAccent: string;
  /** Borde principal sólido (clase Tailwind border-*) */
  borderAccent: string;
  /** Borde sutil para subdivisiones internas */
  borderSubtle: string;
  /** Background sutil para tarjetas y headers */
  bgSubtle: string;
  /** Background sólido para selección/hover */
  bgSolid: string;
  /** Color para icono en title bar */
  iconClass: string;
  /** Etiqueta humana del cuadrante */
  label: string;
  /** Glyph corto para el badge */
  glyph: string;
}

export const OS_TOKENS: Record<OSCategory, CategoryTokens> = {
  orden: {
    textAccent: "text-cyan-300",
    borderAccent: "border-cyan-500/40",
    borderSubtle: "border-cyan-500/20",
    bgSubtle: "bg-cyan-900/10",
    bgSolid: "bg-cyan-900/30",
    iconClass: "text-cyan-400",
    label: "ORDEN",
    glyph: "L7",
  },
  vector: {
    textAccent: "text-green-300",
    borderAccent: "border-green-500/40",
    borderSubtle: "border-green-500/20",
    bgSubtle: "bg-green-900/10",
    bgSolid: "bg-green-900/30",
    iconClass: "text-green-400",
    label: "VECTOR",
    glyph: "L4",
  },
  kha0z: {
    textAccent: "text-red-300",
    borderAccent: "border-red-500/40",
    borderSubtle: "border-red-500/20",
    bgSubtle: "bg-red-900/10",
    bgSolid: "bg-red-900/30",
    iconClass: "text-red-400",
    label: "KHA0Z",
    glyph: "L1",
  },
  bioetiko: {
    textAccent: "text-purple-300",
    borderAccent: "border-purple-500/40",
    borderSubtle: "border-purple-500/20",
    bgSubtle: "bg-purple-900/10",
    bgSolid: "bg-purple-900/30",
    iconClass: "text-purple-400",
    label: "BIOETIKO",
    glyph: "L6",
  },
};

/** Tamaños canónicos para iconos lucide-react dentro de OS windows. */
export const OS_ICON_SIZE = {
  /** Iconos en líneas de datos densas (badges, status pills) */
  micro: 9,
  /** Iconos en botones / inputs / labels secundarios */
  small: 11,
  /** Iconos en headers de tab */
  medium: 13,
  /** Iconos en title bar de la ventana */
  title: 16,
} as const;

/** Tipografía monospace canónica para texto técnico de las ventanas. */
export const OS_TEXT_SIZE = {
  data: "text-[10px]",
  label: "text-[11px]",
  heading: "text-xs",
} as const;

/**
 * Helper: dado una categoría, devuelve sus tokens. Falla suave a vector
 * si la categoría llega null/undefined (no rompe la UI).
 */
export function tokensFor(category: OSCategory | string | undefined): CategoryTokens {
  if (category && category in OS_TOKENS) {
    return OS_TOKENS[category as OSCategory];
  }
  return OS_TOKENS.vector;
}
