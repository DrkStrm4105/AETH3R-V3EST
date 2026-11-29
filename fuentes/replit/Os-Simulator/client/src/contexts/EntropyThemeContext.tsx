import { createContext, useContext, useEffect, useState, ReactNode, useCallback } from 'react';

export type EntropyLevel = 'orden' | 'equilibrio' | 'caos';

interface EntropyTheme {
  level: EntropyLevel;
  entropy: number;
  primaryHue: number;
  glitchIntensity: number;
  chromaticAberration: number;
  scanlineOpacity: number;
}

const THEME_CONFIGS: Record<EntropyLevel, Omit<EntropyTheme, 'entropy'>> = {
  orden: {
    level: 'orden',
    primaryHue: 180,
    glitchIntensity: 0,
    chromaticAberration: 0,
    scanlineOpacity: 0.02,
  },
  equilibrio: {
    level: 'equilibrio',
    primaryHue: 150,
    glitchIntensity: 0,
    chromaticAberration: 0,
    scanlineOpacity: 0.03,
  },
  caos: {
    level: 'caos',
    primaryHue: 0,
    glitchIntensity: 2,
    chromaticAberration: 1,
    scanlineOpacity: 0.05,
  },
};

interface EntropyThemeContextType {
  theme: EntropyTheme;
  setEntropy: (value: number) => void;
  forceLevel: (level: EntropyLevel | null) => void;
}

const EntropyThemeContext = createContext<EntropyThemeContextType | null>(null);

function calculateLevel(entropy: number): EntropyLevel {
  if (entropy < 33) return 'orden';
  if (entropy < 66) return 'equilibrio';
  return 'caos';
}

function interpolateTheme(entropy: number): EntropyTheme {
  const normalizedEntropy = Math.max(0, Math.min(100, entropy));
  const level = calculateLevel(normalizedEntropy);
  const config = THEME_CONFIGS[level];
  
  let primaryHue: number;
  let glitchIntensity: number;
  let chromaticAberration: number;
  let scanlineOpacity: number;
  
  if (normalizedEntropy < 33) {
    const t = normalizedEntropy / 33;
    primaryHue = 180 - (30 * t);
    glitchIntensity = 0;
    chromaticAberration = 0;
    scanlineOpacity = 0.02 + (0.01 * t);
  } else if (normalizedEntropy < 66) {
    const t = (normalizedEntropy - 33) / 33;
    primaryHue = 150 - (90 * t);
    glitchIntensity = 0.5 * t;
    chromaticAberration = 0.3 * t;
    scanlineOpacity = 0.03 + (0.01 * t);
  } else {
    const t = (normalizedEntropy - 66) / 34;
    primaryHue = 60 - (60 * t);
    glitchIntensity = 0.5 + (2.5 * t);
    chromaticAberration = 0.3 + (1.2 * t);
    scanlineOpacity = 0.04 + (0.02 * t);
  }
  
  return {
    level,
    entropy: normalizedEntropy,
    primaryHue: Math.round(primaryHue),
    glitchIntensity,
    chromaticAberration,
    scanlineOpacity,
  };
}

function applyThemeToDOM(theme: EntropyTheme) {
  const root = document.documentElement;
  
  const hue = theme.primaryHue;
  
  root.style.setProperty('--primary', `${hue} 100% 40%`);
  root.style.setProperty('--accent', `${hue} 100% 40%`);
  root.style.setProperty('--ring', `${hue} 100% 40%`);
  root.style.setProperty('--border', `${hue} 40% 25%`);
  root.style.setProperty('--foreground', `${hue} 60% 85%`);
  root.style.setProperty('--card-foreground', `${hue} 60% 85%`);
  root.style.setProperty('--popover-foreground', `${hue} 60% 85%`);
  root.style.setProperty('--secondary-foreground', `${hue} 60% 85%`);
  root.style.setProperty('--muted-foreground', `${hue} 30% 60%`);
  
  root.style.setProperty('--glitch-intensity', `${theme.glitchIntensity}px`);
  root.style.setProperty('--chromatic-aberration', `${theme.chromaticAberration}px`);
  root.style.setProperty('--scanline-opacity', `${theme.scanlineOpacity}`);
  
  root.setAttribute('data-entropy-level', theme.level);
}

export function EntropyThemeProvider({ children }: { children: ReactNode }) {
  const [entropy, setEntropyValue] = useState(50);
  const [forcedLevel, setForcedLevel] = useState<EntropyLevel | null>(null);
  const [theme, setTheme] = useState<EntropyTheme>(interpolateTheme(50));
  
  const setEntropy = useCallback((value: number) => {
    if (forcedLevel === null) {
      setEntropyValue(value);
    }
  }, [forcedLevel]);
  
  const forceLevel = useCallback((level: EntropyLevel | null) => {
    setForcedLevel(level);
    if (level !== null) {
      const mockEntropy = level === 'orden' ? 15 : level === 'equilibrio' ? 50 : 85;
      setEntropyValue(mockEntropy);
    }
  }, []);
  
  useEffect(() => {
    const newTheme = interpolateTheme(entropy);
    setTheme(newTheme);
    applyThemeToDOM(newTheme);
  }, [entropy]);
  
  return (
    <EntropyThemeContext.Provider value={{ theme, setEntropy, forceLevel }}>
      {children}
    </EntropyThemeContext.Provider>
  );
}

export function useEntropyTheme() {
  const context = useContext(EntropyThemeContext);
  if (!context) {
    throw new Error('useEntropyTheme must be used within EntropyThemeProvider');
  }
  return context;
}
