'use client'
import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import { api, saveToken, isLoggedIn, saveLang, getLang, saveTheme, getTheme, i18n, type Lang } from '../../lib/auth'

export default function LoginPage() {
  const router = useRouter()
  const [lang, setLang] = useState<Lang>('uz')
  const [theme, setTheme] = useState<'dark'|'light'>('dark')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPwd, setShowPwd] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const t = i18n[lang]

  useEffect(() => {
    const l = getLang(); const th = getTheme()
    setLang(l); setTheme(th)
    document.documentElement.setAttribute('data-theme', th)
    if (isLoggedIn()) router.replace('/')
  }, [])

  useEffect(() => { document.documentElement.setAttribute('data-theme', theme) }, [theme])

  const toggleTheme = () => { const n = theme==='dark'?'light':'dark'; setTheme(n); saveTheme(n) }
  const changeLang = (l: Lang) => { setLang(l); saveLang(l) }

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    setError(''); setLoading(true)
    try {
      const res = await api.login(username.replace('@',''), password)
      saveToken(res.access_token)
      router.replace('/')
    } catch (err: any) {
      const code = err?.code || ''
      if (code==='NOT_REGISTERED') setError(t.errorUserNotFound)
      else if (code==='WRONG_PASSWORD') setError(t.errorWrongPassword)
      else setError(t.errorWrongPassword)
    } finally { setLoading(false) }
  }

  return (
    <div className="auth-page">
      <div className="cyber-bg">
        {[...Array(15)].map((_,i) => (
          <div key={i} className="cyber-particle" style={{
            left:`${Math.random()*100}%`,
            animationDelay:`${Math.random()*6}s`,
            animationDuration:`${4+Math.random()*5}s`,
          }}/>
        ))}
      </div>

      {/* Topbar */}
      <div className="auth-topbar">
        <div style={{display:'flex',alignItems:'center',gap:'0.5rem'}}>
          <span style={{fontFamily:"'IBM Plex Mono',monospace",fontSize:'0.75rem',fontWeight:600,color:'var(--text3)',letterSpacing:'0.06em'}}>
            🛡 CYBERMIND
          </span>
          <span className="official-badge">Rasmiy</span>
        </div>
        <div style={{display:'flex',gap:'0.5rem',alignItems:'center'}}>
          <div className="lang-switcher">
            {(['uz','ru','en'] as Lang[]).map(l => (
              <button key={l} onClick={()=>changeLang(l)} className={`lang-btn ${lang===l?'active':''}`}>{l.toUpperCase()}</button>
            ))}
          </div>
          <button onClick={toggleTheme} className="theme-btn">{theme==='dark'?'☀️':'🌙'}</button>
        </div>
      </div>

      <motion.div className="auth-card" initial={{opacity:0,y:32,scale:0.97}} animate={{opacity:1,y:0,scale:1}} transition={{duration:0.45,ease:'easeOut'}}>
        {/* Logo */}
        <div className="auth-logo">
          <div className="logo-seal">🛡️</div>
          <div>
            <div className="logo-title">Cyber<span>Mind</span></div>
          </div>
        </div>
        <div style={{textAlign:'center',marginBottom:'0.25rem'}}>
          <span className="logo-sub">UZ · KIBERXAVFSIZLIK PLATFORMA</span>
        </div>
        <p className="auth-tagline">{t.tagline}</p>

        {/* Form */}
        <form onSubmit={handleLogin} className="auth-form">
          <div className="input-group">
            <span className="input-icon">@</span>
            <input id="login-username" type="text" placeholder={t.username}
              value={username} onChange={e=>setUsername(e.target.value)}
              className="auth-input" autoComplete="username" required/>
          </div>

          <div className="input-group">
            <span className="input-icon">🔑</span>
            <input id="login-password" type={showPwd?'text':'password'} placeholder={t.password}
              value={password} onChange={e=>setPassword(e.target.value)}
              className="auth-input" autoComplete="current-password" required/>
            <button type="button" onClick={()=>setShowPwd(!showPwd)}
              style={{background:'none',border:'none',cursor:'pointer',padding:'0 0.75rem',color:'var(--text3)',fontSize:'0.85rem'}}>
              {showPwd?'🙈':'👁️'}
            </button>
          </div>

          <AnimatePresence>
            {error && (
              <motion.div className="auth-error" initial={{opacity:0,height:0}} animate={{opacity:1,height:'auto'}} exit={{opacity:0,height:0}}>
                ⚠ {error}
              </motion.div>
            )}
          </AnimatePresence>

          <button type="submit" id="login-submit" className="auth-btn primary" disabled={loading}>
            {loading ? <span className="btn-spinner"/> : `→ ${t.login}`}
          </button>
        </form>

        {/* Links */}
        <div className="auth-links">
          <a href="/forgot-password" className="auth-link">{t.forgotPassword}</a>
          <span className="auth-divider">|</span>
          <a href="/register" className="auth-link">{t.noAccount} {t.register}</a>
        </div>

        {/* Official footer */}
        <div style={{marginTop:'1.25rem',paddingTop:'0.875rem',borderTop:'1px solid var(--border)',textAlign:'center'}}>
          <p style={{fontSize:'0.65rem',color:'var(--text3)',letterSpacing:'0.04em'}}>
            © 2025 CyberMind Uz · {t.officialPlatform}
          </p>
        </div>
      </motion.div>
    </div>
  )
}
