import { useState, useEffect, useMemo } from 'react';
import { motion } from 'framer-motion';
import { useEntropyTheme } from '@/contexts/EntropyThemeContext';

interface AdaptiveTypographyProps {
  children: string;
  className?: string;
  as?: 'h1' | 'h2' | 'h3' | 'p' | 'span' | 'div';
  mode?: 'auto' | 'chaos' | 'ritual' | 'stable';
}

export function AdaptiveTypography({ 
  children, 
  className = '',
  as: Component = 'span',
  mode = 'auto'
}: AdaptiveTypographyProps) {
  const { theme } = useEntropyTheme();
  const [glitchPhase, setGlitchPhase] = useState(0);
  const [tickFrequency, setTickFrequency] = useState(0);
  const [lastTickTime, setLastTickTime] = useState(Date.now());

  const entropy = theme.entropy / 100;

  const detectedMode = useMemo(() => {
    if (mode !== 'auto') return mode;
    if (tickFrequency > 5) return 'chaos';
    if (entropy > 0.7) return 'chaos';
    if (entropy < 0.3) return 'ritual';
    return 'stable';
  }, [mode, entropy, tickFrequency]);

  useEffect(() => {
    const handleKeyDown = () => {
      const now = Date.now();
      const delta = now - lastTickTime;
      if (delta < 500) {
        setTickFrequency(prev => Math.min(10, prev + 1));
      }
      setLastTickTime(now);
    };

    const decayInterval = setInterval(() => {
      setTickFrequency(prev => Math.max(0, prev - 0.5));
    }, 1000);

    window.addEventListener('keydown', handleKeyDown);
    return () => {
      window.removeEventListener('keydown', handleKeyDown);
      clearInterval(decayInterval);
    };
  }, [lastTickTime]);

  useEffect(() => {
    if (detectedMode !== 'chaos') return;
    
    const interval = setInterval(() => {
      setGlitchPhase(p => (p + 1) % 100);
    }, 50);
    return () => clearInterval(interval);
  }, [detectedMode]);

  const chars = useMemo(() => (children || '').split(''), [children]);

  const glitchChars = '!@#$%^&*()_+-=[]{}|;:,.<>?/~`';
  const getGlitchChar = () => glitchChars[Math.floor(Math.random() * glitchChars.length)];

  const renderChaosText = () => {
    return chars.map((char, i) => {
      const shouldGlitch = Math.random() < 0.05 + entropy * 0.1;
      const offset = shouldGlitch ? {
        x: (Math.random() - 0.5) * 4,
        y: (Math.random() - 0.5) * 4,
        rotate: (Math.random() - 0.5) * 10
      } : { x: 0, y: 0, rotate: 0 };

      const displayChar = shouldGlitch && Math.random() > 0.7 ? getGlitchChar() : char;
      const opacity = shouldGlitch ? 0.6 + Math.random() * 0.4 : 1;

      return (
        <motion.span
          key={`${i}-${glitchPhase}`}
          animate={{
            x: offset.x,
            y: offset.y,
            rotate: offset.rotate,
            opacity
          }}
          transition={{ duration: 0.05 }}
          className="inline-block"
          style={{
            textShadow: shouldGlitch 
              ? `${Math.random() * 3}px 0 #ff0000, ${-Math.random() * 3}px 0 #00ffff` 
              : 'none',
            color: shouldGlitch && Math.random() > 0.8 ? '#ff0000' : 'inherit'
          }}
        >
          {displayChar === ' ' ? '\u00A0' : displayChar}
        </motion.span>
      );
    });
  };

  const renderRitualText = () => {
    return (
      <motion.span
        initial={{ opacity: 0.8 }}
        animate={{ 
          opacity: [0.9, 1, 0.9],
          textShadow: [
            '0 0 10px rgba(0, 255, 157, 0.3)',
            '0 0 20px rgba(0, 255, 157, 0.5)',
            '0 0 10px rgba(0, 255, 157, 0.3)'
          ]
        }}
        transition={{ 
          duration: 3,
          repeat: Infinity,
          ease: 'easeInOut'
        }}
        className="font-serif tracking-wide"
        style={{
          fontVariant: 'small-caps',
          letterSpacing: '0.15em'
        }}
      >
        {children}
      </motion.span>
    );
  };

  const renderStableText = () => {
    return (
      <span className="font-mono">
        {children}
      </span>
    );
  };

  const baseClasses = useMemo(() => {
    switch (detectedMode) {
      case 'chaos':
        return 'font-mono text-red-400';
      case 'ritual':
        return 'font-serif text-green-300';
      default:
        return 'font-mono text-green-400';
    }
  }, [detectedMode]);

  const content = useMemo(() => {
    switch (detectedMode) {
      case 'chaos':
        return renderChaosText();
      case 'ritual':
        return renderRitualText();
      default:
        return renderStableText();
    }
  }, [detectedMode, chars, glitchPhase, entropy]);

  return (
    <Component 
      className={`${baseClasses} ${className}`}
      data-testid="adaptive-text"
      data-mode={detectedMode}
    >
      {content}
    </Component>
  );
}

export function AdaptiveTitle({ children, className = '' }: { children: string; className?: string }) {
  return (
    <AdaptiveTypography as="h1" className={`text-2xl ${className}`}>
      {children}
    </AdaptiveTypography>
  );
}

export function AdaptiveSubtitle({ children, className = '' }: { children: string; className?: string }) {
  return (
    <AdaptiveTypography as="h2" className={`text-lg ${className}`}>
      {children}
    </AdaptiveTypography>
  );
}

export function AdaptiveLabel({ children, className = '' }: { children: string; className?: string }) {
  return (
    <AdaptiveTypography as="span" className={`text-sm ${className}`}>
      {children}
    </AdaptiveTypography>
  );
}
