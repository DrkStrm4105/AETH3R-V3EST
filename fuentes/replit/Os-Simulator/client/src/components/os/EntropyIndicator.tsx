import { useEntropyTheme, EntropyLevel } from '@/contexts/EntropyThemeContext';
import { Flame, Snowflake, Scale } from 'lucide-react';

const LEVEL_CONFIG: Record<EntropyLevel, { icon: typeof Flame; label: string; description: string }> = {
  orden: {
    icon: Snowflake,
    label: 'ORDEN',
    description: 'Sistema cristalizado',
  },
  equilibrio: {
    icon: Scale,
    label: 'EQUILIBRIO',
    description: 'Flujo armónico',
  },
  caos: {
    icon: Flame,
    label: 'CAOS',
    description: 'Entropía máxima',
  },
};

export function EntropyIndicator() {
  const { theme } = useEntropyTheme();
  const config = LEVEL_CONFIG[theme.level];
  const Icon = config.icon;
  
  return (
    <div 
      className="entropy-indicator entropy-glitch-text"
      data-level={theme.level}
      data-testid="entropy-indicator"
      title={`${config.description} (${Math.round(theme.entropy)}%)`}
    >
      <Icon className="w-3 h-3" />
      <span>{config.label}</span>
      <span className="opacity-60 text-[10px]">{Math.round(theme.entropy)}%</span>
    </div>
  );
}
