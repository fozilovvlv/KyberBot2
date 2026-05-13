'use client'
import { motion } from 'framer-motion'

const MOCK_LEADERS = [
  { rank: 1, name: 'Abdulloh K.', xp: 4850, badge: '👑', streak: 45 },
  { rank: 2, name: 'Dilnoza M.', xp: 3200, badge: '🎯', streak: 30 },
  { rank: 3, name: 'Jasur T.', xp: 2800, badge: '🥷', streak: 21 },
  { rank: 4, name: 'Malika R.', xp: 2100, badge: '🔬', streak: 15 },
  { rank: 5, name: 'Bobur A.', xp: 1750, badge: '⚔️', streak: 12 },
  { rank: 6, name: 'Nilufar S.', xp: 1320, badge: '🛡️', streak: 8 },
  { rank: 7, name: 'Sherzod I.', xp: 980, badge: '🛡️', streak: 5 },
  { rank: 8, name: 'Feruza N.', xp: 720, badge: '🥚', streak: 3 },
  { rank: 9, name: 'Akbar U.', xp: 510, badge: '🥚', streak: 2 },
  { rank: 10, name: 'Zulfiya H.', xp: 280, badge: '🥚', streak: 1 },
]

const MEDALS = ['🥇', '🥈', '🥉']
const MEDAL_COLORS = [
  'from-yellow-400/20 border-yellow-400/40',
  'from-gray-300/20 border-gray-300/40',
  'from-orange-400/20 border-orange-400/40',
]

export default function LeaderboardPage() {
  return (
    <div className="px-4 pt-6 pb-4 space-y-5">
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }}>
        <p className="text-xs text-cyan-400/60 uppercase tracking-widest">CyberMind Uz</p>
        <h1 className="text-2xl font-bold text-white mt-1">🏆 Reyting</h1>
        <p className="text-sm text-gray-400 mt-1">Top cyber mutaxassislar</p>
      </motion.div>

      {/* Top 3 Podium */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1 }}
        className="grid grid-cols-3 gap-2 mt-4"
      >
        {[MOCK_LEADERS[1], MOCK_LEADERS[0], MOCK_LEADERS[2]].map((leader, i) => {
          const podiumIndex = i === 0 ? 1 : i === 1 ? 0 : 2
          const heights = ['h-24', 'h-32', 'h-20']
          return (
            <motion.div
              key={leader.rank}
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 + i * 0.1 }}
              className={`bg-gradient-to-b ${MEDAL_COLORS[podiumIndex]} border rounded-xl p-3 text-center flex flex-col items-center justify-end ${heights[i]}`}
            >
              <div className="text-2xl mb-1">{leader.badge}</div>
              <p className="text-xs font-bold text-white truncate w-full text-center">
                {leader.name.split(' ')[0]}
              </p>
              <p className="text-xs text-cyan-400">{leader.xp.toLocaleString()} XP</p>
              <div className="text-lg mt-1">{MEDALS[podiumIndex]}</div>
            </motion.div>
          )
        })}
      </motion.div>

      {/* Full List */}
      <div className="space-y-2">
        {MOCK_LEADERS.map((leader, i) => (
          <motion.div
            key={leader.rank}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.3 + i * 0.05 }}
            className={`glass-card p-4 flex items-center gap-3 ${
              leader.rank <= 3 ? 'border-cyan-400/20' : ''
            }`}
          >
            <div className="w-8 text-center">
              {leader.rank <= 3 ? (
                <span className="text-xl">{MEDALS[leader.rank - 1]}</span>
              ) : (
                <span className="text-sm text-gray-500 font-mono">#{leader.rank}</span>
              )}
            </div>
            <div className="w-10 h-10 rounded-full bg-gradient-to-br from-cyan-400/20 to-purple-600/20 border border-cyan-400/20 flex items-center justify-center text-xl">
              {leader.badge}
            </div>
            <div className="flex-1">
              <p className="font-semibold text-white text-sm">{leader.name}</p>
              <div className="flex items-center gap-2 mt-0.5">
                <span className="text-xs text-orange-400">🔥 {leader.streak}d</span>
              </div>
            </div>
            <div className="text-right">
              <p className="text-sm font-bold text-cyan-400">{leader.xp.toLocaleString()}</p>
              <p className="text-xs text-gray-500">XP</p>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
