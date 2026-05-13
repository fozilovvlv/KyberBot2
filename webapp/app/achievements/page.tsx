'use client'
import { motion } from 'framer-motion'
import { useState } from 'react'

const ACHIEVEMENTS = [
  { id: 1, emoji: '🎯', name: 'Birinchi Test', desc: 'Birinchi testni tugating', xp: 50, rarity: 'common', earned: true },
  { id: 2, emoji: '📝', name: 'Test Ustasi', desc: '10 ta test bajaring', xp: 100, rarity: 'common', earned: true },
  { id: 3, emoji: '🏆', name: 'Quiz Champion', desc: '50 ta test bajaring', xp: 200, rarity: 'rare', earned: false },
  { id: 4, emoji: '⭐', name: 'Mukammal Natija', desc: '100% ball oling', xp: 75, rarity: 'rare', earned: true },
  { id: 5, emoji: '🔥', name: 'Haftalik Streak', desc: '7 kun ketma-ket kiring', xp: 100, rarity: 'rare', earned: false },
  { id: 6, emoji: '💎', name: 'Oylik Streak', desc: '30 kun ketma-ket kiring', xp: 300, rarity: 'epic', earned: false },
  { id: 7, emoji: '📚', name: 'Talaba', desc: 'Birinchi darsni tugating', xp: 50, rarity: 'common', earned: true },
  { id: 8, emoji: '⚡', name: '1000 XP Club', desc: '1000 XP to\'plan', xp: 150, rarity: 'rare', earned: false },
  { id: 9, emoji: '🌟', name: 'Elite', desc: '5000 XP to\'plan', xp: 500, rarity: 'legendary', earned: false },
  { id: 10, emoji: '🔐', name: 'Parol Ustasi', desc: '50 ta parol tekshiring', xp: 80, rarity: 'common', earned: false },
  { id: 11, emoji: '🎭', name: 'Scam Hunter', desc: '20 ta scam aniqlang', xp: 120, rarity: 'rare', earned: false },
  { id: 12, emoji: '🛡️', name: 'Phishing Expert', desc: '10 ta phishing stsenariy', xp: 150, rarity: 'epic', earned: false },
]

const RARITY_STYLES: Record<string, string> = {
  common: 'badge-common',
  rare: 'badge-rare',
  epic: 'badge-epic',
  legendary: 'badge-legendary',
}

const RARITY_LABELS: Record<string, string> = {
  common: 'Oddiy',
  rare: 'Kam uchraydigan',
  epic: 'Epik',
  legendary: '✨ Afsonaviy',
}

export default function AchievementsPage() {
  const [filter, setFilter] = useState<'all' | 'earned' | 'locked'>('all')

  const earned = ACHIEVEMENTS.filter(a => a.earned).length
  const filtered = ACHIEVEMENTS.filter(a => {
    if (filter === 'earned') return a.earned
    if (filter === 'locked') return !a.earned
    return true
  })

  return (
    <div className="px-4 pt-6 pb-4 space-y-5">
      {/* Header */}
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }}>
        <p className="text-xs text-cyan-400/60 uppercase tracking-widest">CyberMind Uz</p>
        <h1 className="text-2xl font-bold text-white mt-1">🎖️ Yutuqlar</h1>
        <p className="text-sm text-gray-400 mt-1">
          <span className="text-cyan-400 font-bold">{earned}</span> / {ACHIEVEMENTS.length} yutuq olindi
        </p>
      </motion.div>

      {/* Progress */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="glass-card p-4"
      >
        <div className="flex justify-between mb-2">
          <span className="text-sm text-gray-400">Yutuqlar progressi</span>
          <span className="text-sm text-cyan-400 font-bold">{Math.round(earned / ACHIEVEMENTS.length * 100)}%</span>
        </div>
        <div className="xp-bar-track">
          <motion.div
            className="xp-bar-fill"
            initial={{ width: 0 }}
            animate={{ width: `${earned / ACHIEVEMENTS.length * 100}%` }}
            transition={{ duration: 1.2, delay: 0.3 }}
          />
        </div>
      </motion.div>

      {/* Filter */}
      <div className="flex gap-2">
        {(['all', 'earned', 'locked'] as const).map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`flex-1 py-2 text-xs font-medium rounded-lg border transition-all ${
              filter === f
                ? 'border-cyan-400/60 text-cyan-400 bg-cyan-400/10'
                : 'border-white/10 text-gray-400 bg-white/5'
            }`}
          >
            {f === 'all' ? 'Hammasi' : f === 'earned' ? '✅ Olingan' : '🔒 Qulflangan'}
          </button>
        ))}
      </div>

      {/* Achievement Grid */}
      <div className="grid grid-cols-2 gap-3">
        {filtered.map((achievement, i) => (
          <motion.div
            key={achievement.id}
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: i * 0.05 }}
            className={`achievement-badge ${RARITY_STYLES[achievement.rarity]} ${
              !achievement.earned ? 'opacity-50 grayscale' : ''
            }`}
          >
            <div className={`text-4xl mb-2 ${achievement.earned ? '' : 'filter grayscale'}`}>
              {achievement.earned ? achievement.emoji : '🔒'}
            </div>
            <p className="text-xs font-bold text-white mb-1">{achievement.name}</p>
            <p className="text-xs text-gray-400 mb-2">{achievement.desc}</p>
            <div className="flex items-center justify-center gap-1">
              <span className="text-xs text-yellow-400">⚡ {achievement.xp} XP</span>
            </div>
            <div className="mt-1">
              <span className={`text-xs px-2 py-0.5 rounded-full ${
                achievement.rarity === 'legendary' ? 'bg-orange-400/20 text-orange-300' :
                achievement.rarity === 'epic' ? 'bg-purple-400/20 text-purple-300' :
                achievement.rarity === 'rare' ? 'bg-cyan-400/20 text-cyan-300' :
                'bg-gray-400/20 text-gray-400'
              }`}>
                {RARITY_LABELS[achievement.rarity]}
              </span>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
