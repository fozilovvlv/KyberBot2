'use client'
import { motion } from 'framer-motion'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { useState, useEffect } from 'react'
import { getLang, i18n, type Lang } from '../lib/auth'

const navKeys = [
  { href: '/', icon: '🏠', key: 'navHome' },
  { href: '/arena', icon: '⚔️', key: 'navArena' },
  { href: '/lessons', icon: '📚', key: 'navLessons' },
  { href: '/leaderboard', icon: '🏆', key: 'navLeaderboard' },
  { href: '/achievements', icon: '🎖️', key: 'navAchievements' },
]

export default function Navigation() {
  const pathname = usePathname()
  const [lang, setLang] = useState<Lang>('uz')

  useEffect(() => {
    const saved = getLang()
    if (saved) setLang(saved)

    // Listen for language changes from other components
    const interval = setInterval(() => {
      const current = getLang()
      if (current !== lang) setLang(current)
    }, 500)
    return () => clearInterval(interval)
  }, [lang])

  const t = i18n[lang]

  return (
    <nav className="nav-bottom">
      <div className="flex justify-around items-center px-2">
        {navKeys.map((item) => {
          const isActive = pathname === item.href
          return (
            <Link key={item.href} href={item.href}>
              <motion.div
                className={`nav-item ${isActive ? 'active' : ''}`}
                whileTap={{ scale: 0.85 }}
                whileHover={{ scale: 1.1 }}
              >
                <motion.span
                  className="text-2xl leading-none"
                  animate={isActive ? { scale: [1, 1.2, 1] } : {}}
                  transition={{ duration: 0.3 }}
                >
                  {item.icon}
                </motion.span>
                <span className={`text-[10px] font-medium ${isActive ? 'text-cyan-400' : 'text-gray-500'}`}>
                  {(t as any)[item.key]}
                </span>
                {isActive && (
                  <motion.div
                    layoutId="activeIndicator"
                    className="absolute -top-1 w-1 h-1 rounded-full bg-cyan-400"
                    style={{ boxShadow: '0 0 6px #00d4ff' }}
                  />
                )}
              </motion.div>
            </Link>
          )
        })}
      </div>
    </nav>
  )
}
