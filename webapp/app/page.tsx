'use client'
import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { motion } from 'framer-motion'
import { api, getToken, clearToken, getLang, getTheme, saveTheme, saveLang, i18n, type Lang } from '../lib/auth'

interface UserData { xp:number;streak:number;rank:string;rankEmoji:string;quizzesCompleted:number;lessonsCompleted:number;gamesPlayed:number;level:number }
interface UserInfo { username:string;first_name:string;language:string }

const RANKS=[
  {name:'Newbie',emoji:'🥚',minXp:0},
  {name:'Firewall Defender',emoji:'🛡️',minXp:100},
  {name:'Cyber Warrior',emoji:'⚔️',minXp:300},
  {name:'Cyber Ninja',emoji:'🥷',minXp:700},
  {name:'SOC Analyst',emoji:'🔬',minXp:1500},
  {name:'Threat Hunter',emoji:'🎯',minXp:3000},
  {name:'Elite Analyst',emoji:'👑',minXp:5000},
]

export default function Dashboard() {
  const router = useRouter()
  const [lang, setLang] = useState<Lang>('uz')
  const [theme, setTheme] = useState<'dark'|'light'>('dark')
  const [user, setUser] = useState<UserInfo|null>(null)
  const [data, setData] = useState<UserData>({xp:0,streak:0,rank:'Newbie',rankEmoji:'🥚',quizzesCompleted:0,lessonsCompleted:0,gamesPlayed:0,level:1})
  const [loading, setLoading] = useState(true)
  const t = i18n[lang]

  useEffect(()=>{
    const savedLang=getLang(); const savedTheme=getTheme()
    setLang(savedLang); setTheme(savedTheme)
    document.documentElement.setAttribute('data-theme',savedTheme)
    if(!getToken()){router.replace('/login');return;}
    const load=async()=>{
      try{
        const [meRes,dataRes]=await Promise.all([api.me(),api.userData()])
        setUser(meRes);setData(dataRes)
        setLang((meRes.language||savedLang) as Lang)
      }catch{clearToken();router.replace('/login')}
      finally{setLoading(false)}
    }
    load()
  },[])

  useEffect(()=>{document.documentElement.setAttribute('data-theme',theme)},[theme])
  const toggleTheme=()=>{const n=theme==='dark'?'light':'dark';setTheme(n);saveTheme(n)}
  const changeLang=(l:Lang)=>{setLang(l);saveLang(l)}
  const handleLogout=()=>{clearToken();router.replace('/login')}

  const xpToNext=100*(data.level+1)
  const xpPct=Math.min((data.xp/xpToNext)*100,100)

  if(loading) return (
    <div style={{display:'flex',alignItems:'center',justifyContent:'center',minHeight:'100vh',background:'var(--bg)',flexDirection:'column',gap:'1rem'}}>
      <motion.div animate={{rotate:360}} transition={{duration:1,repeat:Infinity,ease:'linear'}}
        style={{width:40,height:40,border:'2px solid',borderColor:'var(--primary) transparent transparent transparent',borderRadius:'50%'}}/>
      <p style={{color:'var(--text3)',fontSize:'0.8rem',fontFamily:"'IBM Plex Mono',monospace"}}>LOADING...</p>
    </div>
  )

  const navItems=[
    {icon:'⚡',label:t.quizzes,href:'/arena',color:'#0066cc'},
    {icon:'📚',label:t.lessons,href:'/lessons',color:'#006633'},
    {icon:'🏆',label:t.leaderboard,href:'/leaderboard',color:'#cc9900'},
    {icon:'🎖️',label:t.achievements,href:'/achievements',color:'#660099'},
    {icon:'🎮',label:t.games,href:'/games',color:'#cc4400'},
    {icon:'🔐',label:t.tools,href:'/tools/password',color:'#006699'},
  ]

  return (
    <div style={{minHeight:'100vh',background:'var(--bg)',paddingBottom:'2rem'}}>
      {/* Header */}
      <div style={{background:'var(--card)',borderBottom:'1px solid var(--border)',padding:'0.65rem 1.25rem',display:'flex',justifyContent:'space-between',alignItems:'center',backdropFilter:'blur(16px)',position:'sticky',top:0,zIndex:40}}>
        <div style={{display:'flex',alignItems:'center',gap:'0.625rem'}}>
          <span style={{fontSize:'1.2rem'}}>🛡️</span>
          <span style={{fontFamily:"'IBM Plex Mono',monospace",fontWeight:600,fontSize:'0.9rem',color:'var(--text)',letterSpacing:'0.04em'}}>
            Cyber<span style={{color:'var(--primary)'}}>Mind</span>
          </span>
          <span className="official-badge" style={{display:'none'}}>UZ</span>
        </div>
        <div style={{display:'flex',gap:'0.4rem',alignItems:'center'}}>
          <div className="lang-switcher">
            {(['uz','ru','en'] as Lang[]).map(l=>(
              <button key={l} onClick={()=>changeLang(l)} className={`lang-btn ${lang===l?'active':''}`}>{l.toUpperCase()}</button>
            ))}
          </div>
          <button onClick={toggleTheme} className="theme-btn" style={{fontSize:'1rem'}}>{theme==='dark'?'☀️':'🌙'}</button>
          <button onClick={handleLogout} style={{background:'rgba(204,34,0,0.08)',border:'1px solid rgba(204,34,0,0.2)',borderRadius:'var(--radius)',padding:'0.25rem 0.625rem',color:'var(--error)',fontSize:'0.72rem',fontWeight:600,cursor:'pointer',fontFamily:"'Inter',sans-serif"}}>
            {t.logout}
          </button>
        </div>
      </div>

      {/* Gov strip */}
      <div style={{height:'2px',background:`linear-gradient(90deg,var(--primary),var(--accent),var(--primary))`,backgroundSize:'200% 100%'}}/>

      <div style={{padding:'1.25rem 1rem',maxWidth:520,margin:'0 auto'}}>
        {/* Welcome */}
        <motion.div initial={{opacity:0,y:-12}} animate={{opacity:1,y:0}} style={{marginBottom:'1rem'}}>
          <p style={{color:'var(--text3)',fontSize:'0.65rem',letterSpacing:'0.1em',textTransform:'uppercase',fontFamily:"'IBM Plex Mono',monospace"}}>
            CYBERMIND UZ · {t.dashboard.toUpperCase()}
          </p>
          <h1 style={{fontSize:'1.2rem',fontWeight:700,color:'var(--text)',marginTop:4}}>
            {lang==='uz'?'Xush kelibsiz':lang==='ru'?'Добро пожаловать':'Welcome'},{' '}
            <span style={{color:'var(--primary)'}}>{user?.first_name||user?.username}</span>
          </h1>
        </motion.div>

        {/* XP Card */}
        <motion.div className="glass-card" style={{padding:'1.125rem',marginBottom:'1rem'}} initial={{opacity:0,y:16}} animate={{opacity:1,y:0}} transition={{delay:0.1}}>
          <div style={{display:'flex',justifyContent:'space-between',alignItems:'flex-start',marginBottom:'0.75rem'}}>
            <div>
              <p style={{fontSize:'0.62rem',color:'var(--text3)',textTransform:'uppercase',letterSpacing:'0.08em',fontFamily:"'IBM Plex Mono',monospace"}}>{t.rank}</p>
              <p style={{fontSize:'1rem',fontWeight:700,color:'var(--primary)',marginTop:2}}>
                {data.rankEmoji} {data.rank}
              </p>
            </div>
            <div style={{textAlign:'right'}}>
              <p style={{fontSize:'0.62rem',color:'var(--text3)',fontFamily:"'IBM Plex Mono',monospace"}}>XP</p>
              <p style={{fontSize:'1.6rem',fontWeight:800,color:'var(--text)',fontFamily:"'IBM Plex Mono',monospace",lineHeight:1}}>
                {data.xp.toLocaleString()}
              </p>
            </div>
          </div>
          <div className="xp-bar-track">
            <motion.div className="xp-bar-fill" initial={{width:0}} animate={{width:`${xpPct}%`}} transition={{duration:1.2,ease:'easeOut',delay:0.4}}/>
          </div>
          <div style={{display:'flex',justifyContent:'space-between',marginTop:4}}>
            <span style={{fontSize:'0.65rem',color:'var(--text3)',fontFamily:"'IBM Plex Mono',monospace"}}>{data.xp} XP</span>
            <span style={{fontSize:'0.65rem',color:'var(--text3)',fontFamily:"'IBM Plex Mono',monospace"}}>{xpToNext} XP</span>
          </div>
        </motion.div>

        {/* Stats Row */}
        <div style={{display:'grid',gridTemplateColumns:'repeat(4,1fr)',gap:'0.5rem',marginBottom:'1rem'}}>
          {[
            {icon:'🔥',label:t.streak,val:data.streak,color:'#cc6600'},
            {icon:'📝',label:t.quizzes,val:data.quizzesCompleted,color:'var(--primary)'},
            {icon:'📚',label:t.lessons,val:data.lessonsCompleted,color:'#006633'},
            {icon:'🎮',label:t.games,val:data.gamesPlayed,color:'#660099'},
          ].map((s,i)=>(
            <motion.div key={s.label} className="stat-card" initial={{opacity:0,scale:0.88}} animate={{opacity:1,scale:1}} transition={{delay:0.2+i*0.06}}>
              <div style={{fontSize:'1.2rem',marginBottom:3}}>{s.icon}</div>
              <div style={{fontSize:'1.2rem',fontWeight:800,color:s.color,fontFamily:"'IBM Plex Mono',monospace"}}>{s.val}</div>
              <div style={{fontSize:'0.6rem',color:'var(--text3)',marginTop:1}}>{s.label}</div>
            </motion.div>
          ))}
        </div>

        {/* Quick Actions */}
        <motion.div className="glass-card" style={{padding:'1.125rem',marginBottom:'1rem'}} initial={{opacity:0,y:16}} animate={{opacity:1,y:0}} transition={{delay:0.3}}>
          <p style={{fontSize:'0.62rem',fontWeight:600,color:'var(--text3)',textTransform:'uppercase',letterSpacing:'0.1em',marginBottom:'0.875rem',fontFamily:"'IBM Plex Mono',monospace"}}>
            ▶ {lang==='uz'?'TEZKOR HARAKATLAR':lang==='ru'?'БЫСТРЫЕ ДЕЙСТВИЯ':'QUICK ACTIONS'}
          </p>
          <div style={{display:'grid',gridTemplateColumns:'repeat(3,1fr)',gap:'0.5rem'}}>
            {navItems.map((item,i)=>(
              <div key={item.href} className="nav-card-3d">
                <motion.a href={item.href} style={{textDecoration:'none'}} whileTap={{scale:0.95}}>
                  <div className="nav-card-inner" style={{background:`rgba(${item.color==='#0066cc'?'0,102,204':item.color==='#006633'?'0,102,51':item.color==='#cc9900'?'204,153,0':item.color==='#660099'?'102,0,153':item.color==='#cc4400'?'204,68,0':'0,102,153'},0.06)`}}>
                    <div style={{fontSize:'1.5rem',marginBottom:4}}>{item.icon}</div>
                    <p style={{fontSize:'0.65rem',color:'var(--text)',fontWeight:500}}>{item.label}</p>
                  </div>
                </motion.a>
              </div>
            ))}
          </div>
        </motion.div>

        {/* Ranks Table */}
        <motion.div className="glass-card" style={{padding:'1.125rem'}} initial={{opacity:0,y:16}} animate={{opacity:1,y:0}} transition={{delay:0.45}}>
          <p style={{fontSize:'0.62rem',fontWeight:600,color:'var(--text3)',textTransform:'uppercase',letterSpacing:'0.1em',marginBottom:'0.875rem',fontFamily:"'IBM Plex Mono',monospace"}}>
            🏅 {lang==='uz'?'DARAJALAR':lang==='ru'?'ЗВАНИЯ':'RANKS'}
          </p>
          <div style={{display:'flex',flexDirection:'column',gap:'0.3rem'}}>
            {RANKS.map(r=>{
              const unlocked=data.xp>=r.minXp; const current=data.rank===r.name
              return (
                <div key={r.name} style={{display:'flex',alignItems:'center',gap:'0.625rem',padding:'0.45rem 0.625rem',borderRadius:'var(--radius)',background:current?'rgba(0,102,204,0.06)':'transparent',border:current?'1px solid var(--border2)':'1px solid transparent',opacity:unlocked?1:0.35,transition:'all 0.2s'}}>
                  <span style={{fontSize:'1rem'}}>{r.emoji}</span>
                  <div style={{flex:1}}>
                    <p style={{fontSize:'0.8rem',fontWeight:600,color:current?'var(--accent)':'var(--text)'}}>{r.name}</p>
                    <p style={{fontSize:'0.62rem',color:'var(--text3)',fontFamily:"'IBM Plex Mono',monospace"}}>{r.minXp.toLocaleString()} XP</p>
                  </div>
                  {current && <span style={{fontSize:'0.62rem',color:'var(--accent)',background:'rgba(0,170,255,0.08)',padding:'1px 8px',borderRadius:99,border:'1px solid rgba(0,170,255,0.2)'}}>
                    {lang==='uz'?'Hozir':lang==='ru'?'Сейчас':'Now'}
                  </span>}
                  {unlocked&&!current && <span style={{color:'var(--success)',fontSize:'0.8rem'}}>✓</span>}
                </div>
              )
            })}
          </div>
        </motion.div>

        {/* Footer */}
        <div style={{marginTop:'1.5rem',textAlign:'center',borderTop:'1px solid var(--border)',paddingTop:'1rem'}}>
          <p style={{fontSize:'0.62rem',color:'var(--text3)',letterSpacing:'0.04em',fontFamily:"'IBM Plex Mono',monospace"}}>
            © 2025 CYBERMIND UZ · {t.officialPlatform.toUpperCase()}
          </p>
        </div>
      </div>
    </div>
  )
}
