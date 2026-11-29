/**
 * Semantic design tokens for La Balanza.
 *
 * Light + dark palettes share the same token names so the useColors() hook
 * (hooks/useColors.ts) can switch automatically with the device appearance
 * (or a manual override applied via Appearance.setColorScheme).
 */

const colors = {
  light: {
    // Legacy aliases (kept for backward compatibility)
    text: "#0f172a",
    tint: "#4f46e5",

    // Core surfaces
    background: "#ffffff",
    foreground: "#0f172a",

    // Cards / elevated surfaces
    card: "#f8fafc",
    cardForeground: "#0f172a",

    // Primary action color
    primary: "#4f46e5",
    primaryForeground: "#ffffff",

    // Secondary / less-emphasis interactive surfaces
    secondary: "#f1f5f9",
    secondaryForeground: "#0f172a",

    // Muted / subdued elements
    muted: "#f1f5f9",
    mutedForeground: "#64748b",

    // Accent highlights
    accent: "#0d9488",
    accentForeground: "#ffffff",

    // Destructive actions
    destructive: "#dc2626",
    destructiveForeground: "#ffffff",

    // Status
    warning: "#d97706",
    success: "#16a34a",

    // Borders and input outlines
    border: "#e2e8f0",
    input: "#e2e8f0",
  },

  dark: {
    text: "#f1f5f9",
    tint: "#818cf8",

    background: "#0b1120",
    foreground: "#f1f5f9",

    card: "#111827",
    cardForeground: "#f1f5f9",

    primary: "#6366f1",
    primaryForeground: "#ffffff",

    secondary: "#1e293b",
    secondaryForeground: "#f1f5f9",

    muted: "#1e293b",
    mutedForeground: "#94a3b8",

    accent: "#14b8a6",
    accentForeground: "#04201d",

    destructive: "#ef4444",
    destructiveForeground: "#ffffff",

    warning: "#fbbf24",
    success: "#22c55e",

    border: "#1e293b",
    input: "#1e293b",
  },

  // Border radius (px) applied to cards, buttons, inputs, and modals.
  radius: 14,
};

export default colors;
