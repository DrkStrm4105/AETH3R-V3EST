import { useEffect, useRef, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';

interface Agent {
  id: string;
  name: string;
  x: number;
  y: number;
  vx: number;
  vy: number;
  color: string;
  trail: { x: number; y: number; age: number }[];
  state: 'wandering' | 'thinking' | 'acting' | 'resting';
}

interface SentientAgentTrailsProps {
  agentCount?: number;
  systemActivity?: number;
}

const AGENT_TYPES = [
  { name: 'GENESIS', color: '#00ffff', symbol: 'Γ' },
  { name: 'DATAKAI', color: '#ff00ff', symbol: 'Δ' },
  { name: 'HERMES', color: '#ffbf00', symbol: 'Η' },
  { name: 'LAZARUS', color: '#00ff88', symbol: 'Λ' },
  { name: 'ONEIRIKOS', color: '#8888ff', symbol: 'Ω' },
];

export function SentientAgentTrails({ agentCount = 5, systemActivity = 0.5 }: SentientAgentTrailsProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const [agents, setAgents] = useState<Agent[]>([]);
  const animationRef = useRef<number>(0);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const rect = container.getBoundingClientRect();
    const width = rect.width;
    const height = rect.height;

    const initialAgents: Agent[] = AGENT_TYPES.slice(0, agentCount).map((type, i) => ({
      id: `agent-${i}`,
      name: type.name,
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 2,
      vy: (Math.random() - 0.5) * 2,
      color: type.color,
      trail: [],
      state: 'wandering' as const,
    }));

    setAgents(initialAgents);
  }, [agentCount]);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const rect = container.getBoundingClientRect();
    const width = rect.width;
    const height = rect.height;

    const animate = () => {
      setAgents(prevAgents => 
        prevAgents.map(agent => {
          let { x, y, vx, vy, trail, state } = agent;

          if (Math.random() < 0.02) {
            const states: Agent['state'][] = ['wandering', 'thinking', 'acting', 'resting'];
            state = states[Math.floor(Math.random() * states.length)];
          }

          const speedMultiplier = {
            wandering: 1,
            thinking: 0.2,
            acting: 2 * systemActivity,
            resting: 0.05,
          }[state];

          vx += (Math.random() - 0.5) * 0.3 * speedMultiplier;
          vy += (Math.random() - 0.5) * 0.3 * speedMultiplier;

          const speed = Math.sqrt(vx * vx + vy * vy);
          const maxSpeed = 3 * speedMultiplier;
          if (speed > maxSpeed) {
            vx = (vx / speed) * maxSpeed;
            vy = (vy / speed) * maxSpeed;
          }

          x += vx;
          y += vy;

          if (x < 0 || x > width) vx *= -1;
          if (y < 0 || y > height) vy *= -1;
          x = Math.max(0, Math.min(width, x));
          y = Math.max(0, Math.min(height, y));

          trail = [{ x, y, age: 0 }, ...trail.map(t => ({ ...t, age: t.age + 1 }))];
          trail = trail.filter(t => t.age < 30);

          return { ...agent, x, y, vx, vy, trail, state };
        })
      );

      animationRef.current = requestAnimationFrame(animate);
    };

    animate();

    return () => {
      if (animationRef.current) {
        cancelAnimationFrame(animationRef.current);
      }
    };
  }, [systemActivity]);

  return (
    <div 
      ref={containerRef}
      className="relative w-full h-full bg-black/90 rounded-lg overflow-hidden border border-amber-500/30"
    >
      <div className="absolute top-2 left-2 z-20">
        <span className="text-[10px] font-mono text-amber-400/60">SENTIENT AGENT TRAILS</span>
      </div>

      <svg className="absolute inset-0 w-full h-full pointer-events-none">
        <defs>
          {agents.map(agent => (
            <linearGradient key={`grad-${agent.id}`} id={`trail-${agent.id}`} x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor={agent.color} stopOpacity="0" />
              <stop offset="100%" stopColor={agent.color} stopOpacity="0.8" />
            </linearGradient>
          ))}
        </defs>

        {agents.map(agent => (
          <g key={agent.id}>
            {agent.trail.length > 1 && (
              <path
                d={`M ${agent.trail.map(t => `${t.x},${t.y}`).join(' L ')}`}
                fill="none"
                stroke={agent.color}
                strokeWidth="2"
                strokeOpacity={0.4}
                strokeLinecap="round"
                style={{
                  filter: `drop-shadow(0 0 3px ${agent.color})`,
                }}
              />
            )}
          </g>
        ))}
      </svg>

      <AnimatePresence>
        {agents.map(agent => (
          <motion.div
            key={agent.id}
            className="absolute pointer-events-none"
            style={{
              left: agent.x,
              top: agent.y,
              transform: 'translate(-50%, -50%)',
            }}
            animate={{
              scale: agent.state === 'thinking' ? [1, 1.2, 1] : 1,
            }}
            transition={{ repeat: Infinity, duration: 1 }}
          >
            <div 
              className="relative w-6 h-6 rounded-full flex items-center justify-center"
              style={{
                background: `radial-gradient(circle, ${agent.color}44 0%, ${agent.color}11 100%)`,
                boxShadow: `0 0 15px ${agent.color}66`,
              }}
            >
              <span 
                className="text-xs font-mono"
                style={{ color: agent.color }}
              >
                {AGENT_TYPES.find(t => t.name === agent.name)?.symbol || '?'}
              </span>
              
              {agent.state === 'thinking' && (
                <motion.div
                  className="absolute -top-4 left-1/2 -translate-x-1/2"
                  animate={{ opacity: [0.5, 1, 0.5] }}
                  transition={{ repeat: Infinity, duration: 0.5 }}
                >
                  <span className="text-[8px]" style={{ color: agent.color }}>···</span>
                </motion.div>
              )}

              {agent.state === 'acting' && (
                <motion.div
                  className="absolute w-10 h-10 rounded-full border"
                  style={{ borderColor: agent.color }}
                  animate={{ scale: [1, 1.5], opacity: [0.5, 0] }}
                  transition={{ repeat: Infinity, duration: 0.8 }}
                />
              )}
            </div>
          </motion.div>
        ))}
      </AnimatePresence>

      <div className="absolute bottom-2 left-2 right-2 flex gap-2 flex-wrap">
        {agents.map(agent => (
          <div 
            key={agent.id}
            className="flex items-center gap-1 text-[8px] font-mono px-1 rounded"
            style={{ 
              color: agent.color,
              background: `${agent.color}11`,
              border: `1px solid ${agent.color}33`
            }}
          >
            <span>{AGENT_TYPES.find(t => t.name === agent.name)?.symbol}</span>
            <span className="opacity-60">{agent.state.slice(0, 3).toUpperCase()}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
