import { useEffect, useState, useRef, ReactNode } from 'react';
import { motion } from 'framer-motion';

interface AdaptiveAuraFieldProps {
  children: ReactNode;
  resonance?: number;
  entropy?: number;
  stress?: number;
  category?: 'orden' | 'vector' | 'kha0z' | 'bioetiko';
  intensity?: number;
  active?: boolean;
}

const CATEGORY_COLORS = {
  orden: { primary: '#00ffff', secondary: '#0088ff', name: 'cyan' },
  vector: { primary: '#ffbf00', secondary: '#ff8800', name: 'amber' },
  kha0z: { primary: '#bf00ff', secondary: '#ff00aa', name: 'purple' },
  bioetiko: { primary: '#00ff88', secondary: '#00ffcc', name: 'emerald' },
};

export function AdaptiveAuraField({ 
  children, 
  resonance = 50, 
  entropy = 0.3, 
  stress = 0.2,
  category = 'orden',
  intensity = 1,
  active = true
}: AdaptiveAuraFieldProps) {
  const [pulsePhase, setPulsePhase] = useState(0);
  const [auraIntensity, setAuraIntensity] = useState(intensity);
  const animationRef = useRef<number>(0);

  const colors = CATEGORY_COLORS[category];

  useEffect(() => {
    if (!active) return;

    const animate = () => {
      setPulsePhase(prev => (prev + 0.02) % (Math.PI * 2));
      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [active]);

  useEffect(() => {
    const baseIntensity = intensity;
    const resonanceBoost = (resonance / 100) * 0.5;
    const stressModifier = stress > 0.7 ? 1.5 : stress > 0.4 ? 1.2 : 1;
    const entropyFlicker = 1 + (entropy * Math.sin(pulsePhase * 3) * 0.2);
    
    setAuraIntensity(baseIntensity * (1 + resonanceBoost) * stressModifier * entropyFlicker);
  }, [intensity, resonance, stress, entropy, pulsePhase]);

  if (!active) {
    return <>{children}</>;
  }

  const glowSize = 8 + auraIntensity * 12;
  const pulseScale = 1 + Math.sin(pulsePhase) * 0.02 * auraIntensity;
  const hue = stress > 0.7 ? -30 : 0;

  return (
    <motion.div
      className="relative"
      animate={{ scale: pulseScale }}
      transition={{ duration: 0.1 }}
    >
      <div 
        className="absolute -inset-1 rounded-lg pointer-events-none"
        style={{
          background: `radial-gradient(ellipse at center, ${colors.primary}${Math.round(auraIntensity * 15).toString(16).padStart(2, '0')} 0%, transparent 70%)`,
          filter: `blur(${glowSize}px) hue-rotate(${hue}deg)`,
          opacity: 0.6 + Math.sin(pulsePhase) * 0.2,
        }}
      />

      <motion.div
        className="absolute -inset-2 rounded-lg pointer-events-none"
        style={{
          background: `conic-gradient(from ${pulsePhase * 57.3}deg at 50% 50%, ${colors.primary}22, ${colors.secondary}11, transparent, ${colors.primary}22)`,
          filter: `blur(${glowSize / 2}px)`,
        }}
        animate={{
          rotate: [0, 360],
        }}
        transition={{
          repeat: Infinity,
          duration: 20 / auraIntensity,
          ease: 'linear',
        }}
      />

      {stress > 0.5 && (
        <motion.div
          className="absolute -inset-1 rounded-lg pointer-events-none"
          style={{
            border: `1px solid ${colors.primary}44`,
          }}
          animate={{
            opacity: [0.3, 0.6, 0.3],
            scale: [1, 1.02, 1],
          }}
          transition={{
            repeat: Infinity,
            duration: 0.5 + (1 - stress) * 2,
          }}
        />
      )}

      {entropy > 0.6 && (
        <>
          {[...Array(3)].map((_, i) => (
            <motion.div
              key={i}
              className="absolute w-1 h-1 rounded-full pointer-events-none"
              style={{
                background: colors.primary,
                boxShadow: `0 0 4px ${colors.primary}`,
              }}
              animate={{
                x: [
                  Math.cos(pulsePhase + i * 2) * 30,
                  Math.cos(pulsePhase + i * 2 + Math.PI) * 30,
                ],
                y: [
                  Math.sin(pulsePhase + i * 2) * 20,
                  Math.sin(pulsePhase + i * 2 + Math.PI) * 20,
                ],
                opacity: [0.8, 0.3, 0.8],
              }}
              transition={{
                repeat: Infinity,
                duration: 2 + i * 0.5,
                ease: 'easeInOut',
              }}
            />
          ))}
        </>
      )}

      <div className="relative z-10">
        {children}
      </div>
    </motion.div>
  );
}

interface AuraWindowWrapperProps {
  children: ReactNode;
  windowId: string;
  category: 'orden' | 'vector' | 'kha0z' | 'bioetiko';
  isActive?: boolean;
  resonance?: number;
  entropy?: number;
  stress?: number;
}

export function AuraWindowWrapper({
  children,
  windowId,
  category,
  isActive = false,
  resonance = 50,
  entropy = 0.3,
  stress = 0.2,
}: AuraWindowWrapperProps) {
  return (
    <AdaptiveAuraField
      category={category}
      resonance={resonance}
      entropy={entropy}
      stress={stress}
      intensity={isActive ? 1.5 : 0.5}
      active={isActive}
    >
      {children}
    </AdaptiveAuraField>
  );
}
