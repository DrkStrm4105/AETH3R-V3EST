import { motion, AnimatePresence } from "framer-motion";
import { X, Star, Zap, Trophy } from "lucide-react";
import type { TourReward } from "@/hooks/useTourSystem";

const CURRENCY_META: Record<string, { label: string; icon: string; color: string }> = {
  air:   { label: 'AIR',   icon: '🔵', color: '#38bdf8' },
  pulse: { label: 'PULSE', icon: '💚', color: '#4ade80' },
  karma: { label: 'KARMA', icon: '⚡', color: '#facc15' },
  glow:  { label: 'GLOW',  icon: '✨', color: '#c084fc' },
  root:  { label: 'ROOT',  icon: '🌱', color: '#86efac' },
  link:  { label: 'LINK',  icon: '🔗', color: '#67e8f9' },
};

const RARITY_META: Record<string, { label: string; color: string; glow: string; border: string }> = {
  COMMON:    { label: 'COMÚN',      color: '#a1a1aa', glow: 'rgba(161,161,170,0.2)', border: '#52525b' },
  UNCOMMON:  { label: 'INUSUAL',    color: '#4ade80', glow: 'rgba(74,222,128,0.25)', border: '#16a34a' },
  RARE:      { label: 'RARO',       color: '#60a5fa', glow: 'rgba(96,165,250,0.3)',  border: '#2563eb' },
  EPIC:      { label: 'ÉPICO',      color: '#c084fc', glow: 'rgba(192,132,252,0.35)', border: '#7c3aed' },
  LEGENDARY: { label: 'LEGENDARIO', color: '#fbbf24', glow: 'rgba(251,191,36,0.4)',  border: '#d97706' },
};

interface TourRewardModalProps {
  reward: TourReward | null;
  onClaim: () => void;
}

export function TourRewardModal({ reward, onClaim }: TourRewardModalProps) {
  if (!reward) return null;

  const rarity = RARITY_META[reward.rarity] ?? RARITY_META.COMMON;
  const creditedEntries = Object.entries(reward.credited).filter(([, v]) => v > 0);
  const bonusCreditedEntries = reward.bonus?.granted
    ? Object.entries(reward.bonus.credited ?? {}).filter(([, v]) => v > 0)
    : [];

  return (
    <AnimatePresence>
      <motion.div
        key="reward-overlay"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 z-[60] flex items-center justify-center pointer-events-auto"
      >
        {/* Backdrop */}
        <div className="absolute inset-0 bg-black/75 backdrop-blur-sm" onClick={onClaim} />

        {/* Main card */}
        <motion.div
          initial={{ opacity: 0, scale: 0.85, y: 30 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.9, y: 20 }}
          transition={{ type: 'spring', damping: 20, stiffness: 280, delay: 0.05 }}
          className="relative z-10 w-full max-w-sm mx-4"
          data-testid="tour-reward-modal"
        >
          <div
            className="rounded-2xl overflow-hidden border"
            style={{
              borderColor: rarity.border,
              boxShadow: `0 0 40px ${rarity.glow}, 0 0 80px ${rarity.glow}40`,
              background: 'linear-gradient(135deg, #09090b 0%, #111 100%)',
            }}
          >
            {/* Header shimmer bar */}
            <motion.div
              className="h-1 w-full"
              style={{ background: `linear-gradient(90deg, transparent, ${rarity.color}, transparent)` }}
              animate={{ backgroundPosition: ['0% 0%', '200% 0%'] }}
              transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
            />

            <div className="p-6">
              {/* Trophy icon + rarity */}
              <div className="flex items-center justify-between mb-4">
                <motion.div
                  initial={{ rotate: -10, scale: 0 }}
                  animate={{ rotate: 0, scale: 1 }}
                  transition={{ delay: 0.15, type: 'spring', stiffness: 300 }}
                  className="w-14 h-14 rounded-xl flex items-center justify-center"
                  style={{ backgroundColor: rarity.color + '15', border: `1px solid ${rarity.color}44` }}
                >
                  <Trophy size={28} style={{ color: rarity.color }} />
                </motion.div>

                <div className="text-right">
                  <div
                    className="text-[10px] font-mono font-bold px-2 py-0.5 rounded"
                    style={{ backgroundColor: rarity.color + '18', color: rarity.color }}
                  >
                    {rarity.label}
                  </div>
                  <div className="text-zinc-600 text-[9px] mt-1 font-mono">TOUR COMPLETADO</div>
                </div>
              </div>

              {/* Title */}
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
              >
                <h2 className="text-white font-bold text-lg leading-tight mb-1">{reward.title}</h2>
                <p className="text-zinc-400 text-xs leading-relaxed mb-4">{reward.description}</p>
              </motion.div>

              {/* Currency rewards */}
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.3 }}
                className="space-y-1.5 mb-4"
              >
                <div className="text-[10px] text-zinc-600 font-mono uppercase mb-2">Recompensas acreditadas</div>
                {creditedEntries.map(([currency, amount], i) => {
                  const meta = CURRENCY_META[currency] ?? { label: currency.toUpperCase(), icon: '●', color: '#888' };
                  return (
                    <motion.div
                      key={currency}
                      initial={{ opacity: 0, x: -10 }}
                      animate={{ opacity: 1, x: 0 }}
                      transition={{ delay: 0.35 + i * 0.07 }}
                      className="flex items-center justify-between px-3 py-2 rounded-lg"
                      style={{ backgroundColor: meta.color + '0d', border: `1px solid ${meta.color}22` }}
                    >
                      <div className="flex items-center gap-2">
                        <span className="text-base leading-none">{meta.icon}</span>
                        <span className="text-[11px] font-mono font-bold" style={{ color: meta.color }}>
                          {meta.label}
                        </span>
                      </div>
                      <motion.span
                        initial={{ scale: 0 }}
                        animate={{ scale: 1 }}
                        transition={{ delay: 0.4 + i * 0.07, type: 'spring' }}
                        className="text-sm font-mono font-bold"
                        style={{ color: meta.color }}
                      >
                        +{amount % 1 === 0 ? amount.toFixed(0) : amount.toFixed(2)}
                      </motion.span>
                    </motion.div>
                  );
                })}
              </motion.div>

              {/* Bonus section */}
              {reward.bonus?.granted && (
                <motion.div
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: 0.55 }}
                  className="mb-4 p-3 rounded-xl border"
                  style={{
                    borderColor: RARITY_META.LEGENDARY.border,
                    backgroundColor: RARITY_META.LEGENDARY.color + '0a',
                    boxShadow: `0 0 20px ${RARITY_META.LEGENDARY.glow}`,
                  }}
                >
                  <div className="flex items-center gap-2 mb-2">
                    <Star size={14} style={{ color: RARITY_META.LEGENDARY.color }} />
                    <span className="text-[11px] font-mono font-bold" style={{ color: RARITY_META.LEGENDARY.color }}>
                      BONUS LEGENDARIO
                    </span>
                  </div>
                  <div className="text-white text-xs font-bold mb-1">{reward.bonus.title}</div>
                  <div className="flex flex-wrap gap-2">
                    {bonusCreditedEntries.map(([currency, amount]) => {
                      const meta = CURRENCY_META[currency] ?? { label: currency.toUpperCase(), icon: '●', color: '#888' };
                      return (
                        <span key={currency} className="text-[10px] font-mono" style={{ color: meta.color }}>
                          {meta.icon} +{typeof amount === 'number' && amount % 1 === 0 ? amount.toFixed(0) : Number(amount).toFixed(2)} {meta.label}
                        </span>
                      );
                    })}
                  </div>
                </motion.div>
              )}

              {/* New balances preview */}
              <div className="mb-4 p-2 rounded-lg bg-zinc-900/60 border border-zinc-800">
                <div className="text-[9px] text-zinc-600 font-mono mb-1.5">BALANCE ACTUALIZADO</div>
                <div className="flex flex-wrap gap-x-3 gap-y-1">
                  {Object.entries(reward.newBalances).filter(([, v]) => v > 0).map(([c, v]) => {
                    const meta = CURRENCY_META[c] ?? { label: c.toUpperCase(), icon: '●', color: '#888' };
                    return (
                      <span key={c} className="text-[10px] font-mono" style={{ color: meta.color + 'cc' }}>
                        {meta.icon} {Number(v).toFixed(c === 'karma' ? 2 : 1)}
                      </span>
                    );
                  })}
                </div>
              </div>

              {/* CTA Button */}
              <motion.button
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                onClick={onClaim}
                className="w-full py-2.5 rounded-xl font-mono font-bold text-sm transition-all"
                style={{
                  background: `linear-gradient(135deg, ${rarity.color}dd, ${rarity.color}88)`,
                  color: '#000',
                  boxShadow: `0 4px 20px ${rarity.glow}`,
                }}
                data-testid="button-claim-reward"
              >
                <Zap size={14} className="inline mr-1.5" />
                Reclamar Recompensa
              </motion.button>
            </div>
          </div>
        </motion.div>

        {/* Floating particles */}
        {[...Array(6)].map((_, i) => (
          <motion.div
            key={i}
            className="absolute w-1.5 h-1.5 rounded-full pointer-events-none"
            style={{
              backgroundColor: rarity.color,
              left: `${20 + i * 12}%`,
              top: `${30 + (i % 3) * 15}%`,
            }}
            animate={{
              y: [0, -40, 0],
              opacity: [0, 0.8, 0],
              scale: [0.5, 1.5, 0.5],
            }}
            transition={{
              duration: 2 + i * 0.4,
              repeat: Infinity,
              delay: i * 0.3,
              ease: 'easeInOut',
            }}
          />
        ))}
      </motion.div>
    </AnimatePresence>
  );
}
