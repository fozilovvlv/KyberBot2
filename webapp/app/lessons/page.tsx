'use client'
import { motion } from 'framer-motion'
import { useState } from 'react'

const LESSONS = [
  {
    id: 1, emoji: '🎣', topic: 'Phishing', difficulty: 'Boshlang\'ich',
    title: 'Phishing nima va undan qanday saqlanish?',
    xp: 20, time: 5,
    color: 'from-red-500/20 to-red-500/5',
    border: 'border-red-500/30',
    content: [
      { type: 'intro', text: 'Phishing — bu kiberjinoyatchilar tomonidan soxta email, link yoki saytlar orqali maxfiy ma\'lumotlarni o\'g\'irlash usuli.' },
      { type: 'danger', title: '🔴 Asosiy belgilar:', items: ['Shoshilinch chaqiriq', 'Soxta email manzili', 'Noto\'g\'ri domen', 'Maxfiy ma\'lumot so\'rash'] },
      { type: 'tip', title: '🟢 Himoya:', items: ['URL ni tekshiring', '2FA yoqing', 'Parolni hech kimga bermang'] },
    ]
  },
  {
    id: 2, emoji: '🔐', topic: 'Parol', difficulty: 'Boshlang\'ich',
    title: 'Kuchli parol yaratish sirlari',
    xp: 20, time: 4,
    color: 'from-cyan-500/20 to-cyan-500/5',
    border: 'border-cyan-500/30',
    content: [
      { type: 'intro', text: 'Zaif parol — akkaunt buzilishining asosiy sababi. To\'g\'ri parol tanlash hayotiy ahamiyatga ega.' },
      { type: 'danger', title: '❌ Yomon parollar:', items: ['123456, qwerty, password', 'Tug\'ilgan sana', 'Ism yoki familiya'] },
      { type: 'tip', title: '✅ Kuchli parol qoidalari:', items: ['Kamida 12 ta belgi', 'Katta+kichik harf', 'Raqam va maxsus belgilar'] },
    ]
  },
  {
    id: 3, emoji: '🦠', topic: 'Malware', difficulty: 'O\'rta',
    title: 'Malware turlari va himoya usullari',
    xp: 25, time: 6,
    color: 'from-green-500/20 to-green-500/5',
    border: 'border-green-500/30',
    content: [
      { type: 'intro', text: 'Malware — zararli dasturlar bo\'lib, qurilmangizga zarar yetkazadi, ma\'lumotlaringizni o\'g\'irlaydi yoki shifrlaydi.' },
      { type: 'danger', title: '🔴 Malware turlari:', items: ['Virus — fayllarni yuqtiradi', 'Trojan — foydali dastur sifatida keladi', 'Ransomware — fayllarni shifrlaydi', 'Spyware — ma\'lumot o\'g\'irlaydi'] },
      { type: 'tip', title: '🟢 Himoya:', items: ['Dasturlarni faqat rasmiy manbadan', 'Antivirus ishlating', 'Tizimni yangilab turing'] },
    ]
  },
  {
    id: 4, emoji: '📶', topic: 'WiFi', difficulty: 'Boshlang\'ich',
    title: 'Ommaviy WiFi xavflari',
    xp: 20, time: 4,
    color: 'from-blue-500/20 to-blue-500/5',
    border: 'border-blue-500/30',
    content: [
      { type: 'intro', text: 'Ommaviy WiFi tarmoqlari qulay bo\'lsa ham, ular katta xavfsizlik xavfini tug\'diradi.' },
      { type: 'danger', title: '🔴 Xavflar:', items: ['Man-in-the-middle hujumi', 'Paket sniffing', 'Soxta hotspot'] },
      { type: 'tip', title: '🟢 Himoya:', items: ['VPN ishlating', 'Bank operatsiyalarini qilmang', 'Auto-connect ni o\'chiring'] },
    ]
  },
  {
    id: 5, emoji: '💰', topic: 'Kripto', difficulty: 'O\'rta',
    title: 'Kripto va NFT firibgarliklari',
    xp: 25, time: 7,
    color: 'from-yellow-500/20 to-yellow-500/5',
    border: 'border-yellow-500/30',
    content: [
      { type: 'intro', text: 'Kripto sohasida firibgarlik juda keng tarqalgan — rug pull, fake exchange, pump & dump sxemalar.' },
      { type: 'danger', title: '🔴 Eng keng firibgarliklar:', items: ['Rug pull — loyiha pul yig\'ib qochadi', 'Fake exchange — soxta birja', 'Giveaway scam — Elon Musk nomi bilan', 'Fake NFT — qimmatbaho deb sotiladigan soxta'] },
      { type: 'tip', title: '🟢 Himoya:', items: ['DYOR — o\'zingiz tekshiring', 'Juda yuqori daromad = scam', 'Seed phrase ni hech kimga bermang'] },
    ]
  },
]

export default function LessonsPage() {
  const [selected, setSelected] = useState<typeof LESSONS[0] | null>(null)
  const [completed, setCompleted] = useState<Set<number>>(new Set())

  if (selected) {
    return (
      <div className="px-4 pt-6 pb-4 space-y-5">
        <div className="flex items-center gap-2">
          <button onClick={() => setSelected(null)} className="text-cyan-400 text-sm">◀️ Orqaga</button>
        </div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className={`bg-gradient-to-br ${selected.color} border ${selected.border} rounded-xl p-5`}
        >
          <div className="text-4xl mb-2">{selected.emoji}</div>
          <h1 className="text-lg font-bold text-white">{selected.title}</h1>
          <div className="flex gap-3 mt-2">
            <span className="text-xs text-gray-400">⏱️ {selected.time} daqiqa</span>
            <span className="text-xs text-cyan-400">⚡ +{selected.xp} XP</span>
            <span className="text-xs text-gray-400">📊 {selected.difficulty}</span>
          </div>
        </motion.div>

        <div className="space-y-4">
          {selected.content.map((section, i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
              className="glass-card p-4"
            >
              {section.type === 'intro' && (
                <p className="text-gray-300 text-sm leading-relaxed">{section.text}</p>
              )}
              {(section.type === 'danger' || section.type === 'tip') && (
                <>
                  <p className="font-semibold text-white text-sm mb-2">{section.title}</p>
                  <ul className="space-y-1">
                    {section.items?.map((item, j) => (
                      <li key={j} className="text-sm text-gray-300 flex items-start gap-2">
                        <span className="text-gray-500 mt-0.5">•</span> {item}
                      </li>
                    ))}
                  </ul>
                </>
              )}
            </motion.div>
          ))}
        </div>

        {!completed.has(selected.id) ? (
          <motion.button
            whileTap={{ scale: 0.97 }}
            onClick={() => { setCompleted(prev => new Set([...prev, selected.id])) }}
            className="cyber-btn w-full py-4 text-center"
          >
            ✅ Darsni tugatdim — +{selected.xp} XP
          </motion.button>
        ) : (
          <div className="glass-card p-4 text-center border-green-400/30">
            <p className="text-green-400 font-bold">✅ Dars tugallandi!</p>
            <p className="text-sm text-gray-400 mt-1">+{selected.xp} XP olindi</p>
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="px-4 pt-6 pb-4 space-y-5">
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }}>
        <p className="text-xs text-cyan-400/60 uppercase tracking-widest">CyberMind Uz</p>
        <h1 className="text-2xl font-bold text-white mt-1">📚 Darslar</h1>
        <p className="text-sm text-gray-400 mt-1">
          <span className="text-cyan-400">{completed.size}</span> / {LESSONS.length} dars tugallandi
        </p>
      </motion.div>

      <div className="space-y-3">
        {LESSONS.map((lesson, i) => (
          <motion.div
            key={lesson.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.08 }}
            onClick={() => setSelected(lesson)}
            className={`glass-card p-4 flex items-center gap-4 cursor-pointer hover:scale-[1.02] active:scale-[0.98] transition-transform ${
              completed.has(lesson.id) ? 'border-green-400/20' : ''
            }`}
          >
            <div className={`w-14 h-14 rounded-xl bg-gradient-to-br ${lesson.color} border ${lesson.border} flex items-center justify-center text-2xl flex-shrink-0`}>
              {lesson.emoji}
            </div>
            <div className="flex-1 min-w-0">
              <p className="font-semibold text-white text-sm leading-tight">{lesson.title}</p>
              <div className="flex items-center gap-2 mt-1">
                <span className="text-xs text-gray-500">⏱️ {lesson.time}m</span>
                <span className="text-xs text-cyan-400">⚡ +{lesson.xp}</span>
                <span className={`text-xs px-2 py-0.5 rounded-full ${
                  lesson.difficulty === 'Boshlang\'ich' ? 'bg-green-400/10 text-green-400' : 'bg-yellow-400/10 text-yellow-400'
                }`}>{lesson.difficulty}</span>
              </div>
            </div>
            <div className="flex-shrink-0">
              {completed.has(lesson.id) ? (
                <span className="text-2xl">✅</span>
              ) : (
                <span className="text-gray-500 text-lg">▶️</span>
              )}
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
