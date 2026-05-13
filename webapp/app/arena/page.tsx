'use client'
import { motion } from 'framer-motion'
import { useState } from 'react'

const TOPICS = [
  { id: 'phishing', emoji: '🎣', name: 'Phishing', questions: 45, color: 'from-red-500/20 to-red-500/5', border: 'border-red-500/30' },
  { id: 'password', emoji: '🔐', name: 'Parol Xavfsizligi', questions: 38, color: 'from-cyan-500/20 to-cyan-500/5', border: 'border-cyan-500/30' },
  { id: 'malware', emoji: '🦠', name: 'Malware', questions: 32, color: 'from-green-500/20 to-green-500/5', border: 'border-green-500/30' },
  { id: 'social', emoji: '🎭', name: 'Ijtimoiy Muhandislik', questions: 28, color: 'from-purple-500/20 to-purple-500/5', border: 'border-purple-500/30' },
  { id: 'crypto', emoji: '💰', name: 'Kripto Firibgarlik', questions: 25, color: 'from-yellow-500/20 to-yellow-500/5', border: 'border-yellow-500/30' },
  { id: 'wifi', emoji: '📶', name: 'Ommaviy WiFi', questions: 20, color: 'from-blue-500/20 to-blue-500/5', border: 'border-blue-500/30' },
]

const DIFFICULTIES = [
  { id: 'easy', label: '🟢 Oson', xp: '+10 XP' },
  { id: 'medium', label: '🟡 O\'rta', xp: '+15 XP' },
  { id: 'hard', label: '🔴 Qiyin', xp: '+20 XP' },
]

export default function ArenaPage() {
  const [step, setStep] = useState<'topic' | 'difficulty' | 'quiz'>('topic')
  const [selectedTopic, setSelectedTopic] = useState<typeof TOPICS[0] | null>(null)
  const [selectedDiff, setSelectedDiff] = useState('')

  const [questionIndex, setQuestionIndex] = useState(0)
  const [score, setScore] = useState(0)
  const [answered, setAnswered] = useState<number | null>(null)

  const DEMO_QUESTIONS = [
    {
      q: 'Phishing emailini aniqlashning eng ishonchli usuli qaysi?',
      opts: ['Jo\'natuvchi email manzilini tekshirish', 'Rasm sifatiga qarab', 'Xat uzunligiga qarab', 'Imlo xatolariga qarab'],
      correct: 0,
      exp: 'Jo\'natuvchi email manzili — eng muhim ko\'rsatkich. Soxta domenlar ko\'pincha haqiqisiga o\'xshash qilib yoziladi.',
    },
    {
      q: 'Kuchli parol uchun minimal uzunlik?',
      opts: ['6 ta belgi', '8 ta belgi', '12 ta belgi', '4 ta belgi'],
      correct: 2,
      exp: 'Xavfsizlik bo\'yicha standartlar kamida 12 ta belgili parol tavsiya qiladi.',
    },
    {
      q: '2FA (ikki bosqichli tasdiqlash) nima uchun kerak?',
      opts: ['Tezroq kirish uchun', 'Ikkinchi xavfsizlik qatlami', 'Internet tezligini oshirish', 'Akkauntni o\'chirish'],
      correct: 1,
      exp: '2FA parolingiz o\'g\'irlansa ham akkauntni himoya qiladi — ikkinchi faktorni talab qiladi.',
    },
  ]

  const handleAnswer = (idx: number) => {
    if (answered !== null) return
    setAnswered(idx)
    if (idx === DEMO_QUESTIONS[questionIndex].correct) setScore(s => s + 1)
  }

  const nextQuestion = () => {
    if (questionIndex < DEMO_QUESTIONS.length - 1) {
      setQuestionIndex(i => i + 1)
      setAnswered(null)
    } else {
      setStep('topic')
      setQuestionIndex(0)
      setScore(0)
      setAnswered(null)
    }
  }

  return (
    <div className="px-4 pt-6 pb-4 space-y-5">
      <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }}>
        <p className="text-xs text-cyan-400/60 uppercase tracking-widest">CyberMind Uz</p>
        <h1 className="text-2xl font-bold text-white mt-1">⚔️ Cyber Arena</h1>
        <p className="text-sm text-gray-400 mt-1">Bilimingizni sinab ko'ring!</p>
      </motion.div>

      {/* Topic Selection */}
      {step === 'topic' && (
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-3">
          <h2 className="text-sm text-gray-400 uppercase tracking-wider">Mavzu tanlang</h2>
          <div className="grid grid-cols-2 gap-3">
            {TOPICS.map((topic, i) => (
              <motion.div
                key={topic.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.07 }}
                onClick={() => { setSelectedTopic(topic); setStep('difficulty') }}
                className={`bg-gradient-to-br ${topic.color} border ${topic.border} rounded-xl p-4 cursor-pointer hover:scale-105 active:scale-95 transition-all`}
              >
                <div className="text-3xl mb-2">{topic.emoji}</div>
                <p className="text-sm font-bold text-white">{topic.name}</p>
                <p className="text-xs text-gray-400 mt-1">{topic.questions} savol</p>
              </motion.div>
            ))}
          </div>
        </motion.div>
      )}

      {/* Difficulty Selection */}
      {step === 'difficulty' && selectedTopic && (
        <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="space-y-4">
          <div className="flex items-center gap-2">
            <button onClick={() => setStep('topic')} className="text-cyan-400 text-sm">◀️ Orqaga</button>
          </div>
          <div className={`bg-gradient-to-br ${selectedTopic.color} border ${selectedTopic.border} rounded-xl p-4`}>
            <div className="text-3xl mb-1">{selectedTopic.emoji}</div>
            <p className="font-bold text-white">{selectedTopic.name}</p>
          </div>
          <h2 className="text-sm text-gray-400 uppercase tracking-wider">Qiyinlik darajasi</h2>
          <div className="space-y-3">
            {DIFFICULTIES.map((diff) => (
              <motion.div
                key={diff.id}
                whileTap={{ scale: 0.97 }}
                onClick={() => { setSelectedDiff(diff.id); setStep('quiz') }}
                className="glass-card p-4 flex items-center justify-between cursor-pointer hover:border-cyan-400/30 transition-all"
              >
                <span className="font-medium text-white">{diff.label}</span>
                <span className="text-xs text-cyan-400 bg-cyan-400/10 px-3 py-1 rounded-full">{diff.xp}</span>
              </motion.div>
            ))}
          </div>
        </motion.div>
      )}

      {/* Quiz */}
      {step === 'quiz' && (
        <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="space-y-4">
          {/* Progress */}
          <div className="flex items-center justify-between">
            <span className="text-sm text-gray-400">Savol {questionIndex + 1}/{DEMO_QUESTIONS.length}</span>
            <span className="text-sm text-cyan-400">✅ {score} to'g'ri</span>
          </div>
          <div className="xp-bar-track">
            <div className="xp-bar-fill" style={{ width: `${(questionIndex / DEMO_QUESTIONS.length) * 100}%` }} />
          </div>

          {/* Question */}
          <div className="glass-card p-5">
            <p className="text-white font-semibold leading-relaxed">
              {DEMO_QUESTIONS[questionIndex].q}
            </p>
          </div>

          {/* Options */}
          <div className="space-y-3">
            {DEMO_QUESTIONS[questionIndex].opts.map((opt, i) => {
              const isCorrect = i === DEMO_QUESTIONS[questionIndex].correct
              const isChosen = i === answered
              let style = 'border-white/10 bg-white/5 text-gray-300'
              if (answered !== null) {
                if (isCorrect) style = 'border-green-400/60 bg-green-400/10 text-green-300'
                else if (isChosen) style = 'border-red-400/60 bg-red-400/10 text-red-300'
              }
              return (
                <motion.button
                  key={i}
                  whileTap={{ scale: 0.97 }}
                  onClick={() => handleAnswer(i)}
                  className={`w-full p-4 rounded-xl border text-left text-sm font-medium transition-all ${style}`}
                >
                  <span className="text-gray-500 mr-2">{['A', 'B', 'C', 'D'][i]}.</span> {opt}
                </motion.button>
              )
            })}
          </div>

          {/* Explanation */}
          {answered !== null && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="glass-card p-4 border-cyan-400/20"
            >
              <p className="text-xs text-cyan-400 font-semibold mb-1">💡 Tushuntirish:</p>
              <p className="text-sm text-gray-300">{DEMO_QUESTIONS[questionIndex].exp}</p>
              <button
                onClick={nextQuestion}
                className="cyber-btn mt-3 w-full text-center"
              >
                {questionIndex < DEMO_QUESTIONS.length - 1 ? '▶️ Keyingi savol' : '🏁 Yakunlash'}
              </button>
            </motion.div>
          )}
        </motion.div>
      )}
    </div>
  )
}
