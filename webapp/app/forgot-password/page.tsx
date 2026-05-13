'use client'
import { useState, useEffect, useRef } from 'react'
import { useRouter } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import { api, saveToken, saveLang, getLang, saveTheme, getTheme, i18n, type Lang } from '../../lib/auth'

type Step = 'username' | 'otp' | 'password'

export default function ForgotPasswordPage() {
  const router = useRouter()
  const [lang, setLang] = useState<Lang>('uz')
  const [theme, setTheme] = useState<'dark'|'light'>('dark')
  const [step, setStep] = useState<Step>('username')
  const [username, setUsername] = useState('')
  const [otp, setOtp] = useState(['','','','','',''])
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPwd, setShowPwd] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [timer, setTimer] = useState(0)
  const timerRef = useRef<NodeJS.Timeout>()
  const otpRefs = useRef<(HTMLInputElement|null)[]>([])
  const t = i18n[lang]

  useEffect(() => {
    const l = getLang(); const th = getTheme()
    setLang(l); setTheme(th)
    document.documentElement.setAttribute('data-theme', th)
  }, [])
  useEffect(() => { document.documentElement.setAttribute('data-theme', theme) }, [theme])
  useEffect(() => () => { if(timerRef.current) clearInterval(timerRef.current) }, [])

  const toggleTheme = () => { const n = theme==='dark'?'light':'dark'; setTheme(n); saveTheme(n) }
  const changeLang = (l: Lang) => { setLang(l); saveLang(l) }

  const startTimer = () => {
    setTimer(60)
    timerRef.current = setInterval(() => {
      setTimer(p => { if(p<=1){clearInterval(timerRef.current);return 0;} return p-1; })
    }, 1000)
  }

  const handleRequestOTP = async (e?: React.FormEvent) => {
    e?.preventDefault()
    setError(''); setLoading(true)
    try {
      await api.requestOTP(username.replace('@',''), 'reset')
      setStep('otp'); startTimer()
    } catch(err: any) {
      const code = err?.code || ''
      if(code==='USER_NOT_FOUND') setError(t.errorUserNotFound)
      else if(code==='NOT_REGISTERED') setError(lang==='uz'?"Avval ro'yxatdan o'ting":lang==='ru'?"Сначала зарегистрируйтесь":"Please register first")
      else setError(t.errorUserNotFound)
    } finally { setLoading(false) }
  }

  const handleOTPInput = (val: string, idx: number) => {
    const n=[...otp]; n[idx]=val.replace(/\D/,'').slice(-1); setOtp(n)
    if(val && idx<5) otpRefs.current[idx+1]?.focus()
    if(!val && idx>0) otpRefs.current[idx-1]?.focus()
  }

  const handleVerifyOTP = async (e: React.FormEvent) => {
    e.preventDefault()
    const code = otp.join('')
    if(code.length<6){setError(t.errorInvalidCode);return;}
    setError(''); setLoading(true)
    try {
      await api.verifyOTP(username.replace('@',''), code)
      setStep('password')
    } catch { setError(t.errorInvalidCode) }
    finally { setLoading(false) }
  }

  const handleResetPassword = async (e: React.FormEvent) => {
    e.preventDefault()
    if(password.length<6){setError(t.errorWeakPassword);return;}
    if(password!==confirmPassword){setError(t.errorPasswordMatch);return;}
    setError(''); setLoading(true)
    try {
      const res = await api.resetPassword(username.replace('@',''), otp.join(''), password)
      saveToken(res.access_token)
      setSuccess(t.successReset)
      setTimeout(()=>router.replace('/'), 1500)
    } catch(err: any) {
      setError(err?.code==='INVALID_OTP' ? t.errorInvalidCode : t.errorWeakPassword)
    } finally { setLoading(false) }
  }

  const stepIdx = step==='username'?0:step==='otp'?1:2
  const stepLabels = [
    lang==='uz'?"Username":lang==='ru'?"Username":"Username",
    t.enterCode,
    lang==='uz'?"Yangi parol":lang==='ru'?"Новый пароль":"New password"
  ]

  return (
    <div className="auth-page">
      <div className="cyber-bg">
        {[...Array(15)].map((_,i)=>(
          <div key={i} className="cyber-particle" style={{left:`${Math.random()*100}%`,animationDelay:`${Math.random()*6}s`,animationDuration:`${4+Math.random()*5}s`}}/>
        ))}
      </div>

      <div className="auth-topbar">
        <div style={{display:'flex',alignItems:'center',gap:'0.5rem'}}>
          <span style={{fontFamily:"'IBM Plex Mono',monospace",fontSize:'0.75rem',fontWeight:600,color:'var(--text3)',letterSpacing:'0.06em'}}>🛡 CYBERMIND</span>
          <span className="official-badge">Rasmiy</span>
        </div>
        <div style={{display:'flex',gap:'0.5rem',alignItems:'center'}}>
          <div className="lang-switcher">
            {(['uz','ru','en'] as Lang[]).map(l=>(
              <button key={l} onClick={()=>changeLang(l)} className={`lang-btn ${lang===l?'active':''}`}>{l.toUpperCase()}</button>
            ))}
          </div>
          <button onClick={toggleTheme} className="theme-btn">{theme==='dark'?'☀️':'🌙'}</button>
        </div>
      </div>

      <motion.div className="auth-card" initial={{opacity:0,y:32}} animate={{opacity:1,y:0}} transition={{duration:0.45}}>
        <div className="auth-logo">
          <div className="logo-seal">🔑</div>
          <div><div className="logo-title">Cyber<span>Mind</span></div></div>
        </div>
        <div style={{textAlign:'center',marginBottom:'0.25rem'}}>
          <span className="logo-sub">UZ · {t.resetPassword.toUpperCase()}</span>
        </div>
        <p className="auth-tagline">{t.forgotPassword}</p>

        <div className="step-indicator">
          {stepLabels.map((label,i)=>(
            <div key={i} className={`step-dot ${i<=stepIdx?'active':''} ${i<stepIdx?'done':''}`}>
              <div className="step-circle">{i<stepIdx?'✓':i+1}</div>
              <span className="step-label">{label}</span>
            </div>
          ))}
        </div>

        <AnimatePresence mode="wait">
          {step==='username' && (
            <motion.form key="s1" onSubmit={handleRequestOTP} className="auth-form"
              initial={{opacity:0,x:20}} animate={{opacity:1,x:0}} exit={{opacity:0,x:-20}}>
              <p className="step-hint">
                🔍 {lang==='uz'?"Telegram username'ingizni kiriting, bot sizga kod yuboradi":
                     lang==='ru'?"Введите username, бот отправит вам код":
                     "Enter your username, the bot will send you a code"}
              </p>
              <div className="input-group">
                <span className="input-icon">@</span>
                <input id="fp-username" type="text" placeholder="username"
                  value={username} onChange={e=>setUsername(e.target.value)} className="auth-input" required/>
              </div>
              {error && <div className="auth-error">⚠ {error}</div>}
              <button type="submit" className="auth-btn primary" disabled={loading}>
                {loading?<span className="btn-spinner"/>:`→ ${t.sendCode}`}
              </button>
            </motion.form>
          )}

          {step==='otp' && (
            <motion.form key="s2" onSubmit={handleVerifyOTP} className="auth-form"
              initial={{opacity:0,x:20}} animate={{opacity:1,x:0}} exit={{opacity:0,x:-20}}>
              <p className="step-hint">🤖 {t.codeHint}</p>
              <div className="otp-inputs">
                {otp.map((d,i)=>(
                  <input key={i} ref={el=>{otpRefs.current[i]=el}} type="text"
                    inputMode="numeric" maxLength={1} value={d}
                    onChange={e=>handleOTPInput(e.target.value,i)}
                    onKeyDown={e=>{if(e.key==='Backspace'&&!d&&i>0)otpRefs.current[i-1]?.focus()}}
                    className="otp-input"/>
                ))}
              </div>
              {timer>0
                ? <p className="otp-timer">⏱ {timer} {t.codeTimer}</p>
                : <button type="button" className="auth-link-btn" onClick={handleRequestOTP}>{t.resendCode}</button>
              }
              {error && <div className="auth-error">⚠ {error}</div>}
              <button type="submit" className="auth-btn primary" disabled={loading}>
                {loading?<span className="btn-spinner"/>:`→ ${t.verifyCode}`}
              </button>
            </motion.form>
          )}

          {step==='password' && (
            <motion.form key="s3" onSubmit={handleResetPassword} className="auth-form"
              initial={{opacity:0,x:20}} animate={{opacity:1,x:0}} exit={{opacity:0,x:-20}}>
              <p className="step-hint">
                🔐 {lang==='uz'?"Yangi parolingizni o'rnating":lang==='ru'?"Установите новый пароль":"Set your new password"}
              </p>
              <div className="input-group">
                <span className="input-icon">🔑</span>
                <input id="fp-pwd" type={showPwd?'text':'password'} placeholder={t.password}
                  value={password} onChange={e=>setPassword(e.target.value)} className="auth-input" required/>
                <button type="button" onClick={()=>setShowPwd(!showPwd)}
                  style={{background:'none',border:'none',cursor:'pointer',padding:'0 0.75rem',color:'var(--text3)'}}>
                  {showPwd?'🙈':'👁️'}
                </button>
              </div>
              <div className="input-group">
                <span className="input-icon">✅</span>
                <input id="fp-confirm" type="password" placeholder={t.confirmPassword}
                  value={confirmPassword} onChange={e=>setConfirmPassword(e.target.value)} className="auth-input" required/>
              </div>
              {error && <div className="auth-error">⚠ {error}</div>}
              {success && <div className="auth-success">✅ {success}</div>}
              <button type="submit" className="auth-btn primary" disabled={loading}>
                {loading?<span className="btn-spinner"/>:`→ ${t.resetPassword}`}
              </button>
            </motion.form>
          )}
        </AnimatePresence>

        <div className="auth-links">
          <a href="/login" className="auth-link">← {t.login}</a>
          <span className="auth-divider">|</span>
          <a href="/register" className="auth-link">{t.register}</a>
        </div>
        <div style={{marginTop:'1rem',paddingTop:'0.75rem',borderTop:'1px solid var(--border)',textAlign:'center'}}>
          <p style={{fontSize:'0.65rem',color:'var(--text3)'}}>© 2025 CyberMind Uz · {t.officialPlatform}</p>
        </div>
      </motion.div>
    </div>
  )
}
