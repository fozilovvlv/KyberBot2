// CyberMind Uz — Auth utilities + API client v2

export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// ── Token ───────────────────────────────────────────
export function saveToken(token: string) { if (typeof window !== "undefined") localStorage.setItem("cm_token", token); }
export function getToken(): string | null { if (typeof window !== "undefined") return localStorage.getItem("cm_token"); return null; }
export function clearToken() { if (typeof window !== "undefined") localStorage.removeItem("cm_token"); }
export function isLoggedIn(): boolean { return !!getToken(); }

// ── Language ────────────────────────────────────────
export type Lang = "uz" | "ru" | "en";
export const LANGS: Lang[] = ["uz", "ru", "en"];
export function saveLang(lang: Lang) { if (typeof window !== "undefined") localStorage.setItem("cm_lang", lang); }
export function getLang(): Lang { if (typeof window !== "undefined") return (localStorage.getItem("cm_lang") as Lang) || "uz"; return "uz"; }

// ── Theme ───────────────────────────────────────────
export function saveTheme(t: "dark" | "light") { if (typeof window !== "undefined") localStorage.setItem("cm_theme", t); }
export function getTheme(): "dark" | "light" { if (typeof window !== "undefined") return (localStorage.getItem("cm_theme") as "dark" | "light") || "dark"; return "dark"; }

// ── i18n ────────────────────────────────────────────
export const i18n = {
  uz: {
    appName: "CyberMind Uz", tagline: "Kiberxavfsizlik Milliy Platforma",
    login: "Kirish", register: "Ro'yxatdan o'tish",
    username: "Telegram username", password: "Parol",
    confirmPassword: "Parolni tasdiqlang",
    sendCode: "Tasdiqlash kodi yuborish", verifyCode: "Kodni tasdiqlash",
    enterCode: "Kodni kiriting", setPassword: "Yangi parol o'rnatish",
    forgotPassword: "Parolni unutdingizmi?", resetPassword: "Parolni tiklash",
    noAccount: "Akkauntingiz yo'qmi?", hasAccount: "Akkauntingiz bormi?",
    codeHint: "Bot sizga 6 raqamli tasdiqlash kodi yubordi",
    codeTimer: "soniya", resendCode: "Kodni qayta yuborish",
    errorUserNotFound: "Bu username topilmadi. Avval @CyberMindUzBot da /start bosing.",
    errorWrongPassword: "Parol noto'g'ri",
    errorInvalidCode: "Kod noto'g'ri yoki muddati o'tgan",
    errorWeakPassword: "Parol kamida 6 ta belgidan iborat bo'lsin",
    errorPasswordMatch: "Parollar mos kelmadi",
    successRegistered: "Muvaffaqiyatli ro'yxatdan o'tdingiz!",
    successReset: "Parol muvaffaqiyatli tiklandi!",
    dashboard: "Bosh sahifa", rank: "Daraja", streak: "Seriya",
    quizzes: "Testlar", lessons: "Darslar", leaderboard: "Reyting",
    achievements: "Yutuqlar", games: "O'yinlar", logout: "Chiqish",
    tools: "Vositalar", profile: "Profil",
    officialPlatform: "Rasmiy platforma",
    navHome: "Bosh", navArena: "Arena", navLessons: "Darslar", navLeaderboard: "Reyting", navAchievements: "Yutuqlar",
  },
  ru: {
    appName: "CyberMind Uz", tagline: "Национальная Платформа Кибербезопасности",
    login: "Войти", register: "Регистрация",
    username: "Telegram username", password: "Пароль",
    confirmPassword: "Подтвердите пароль",
    sendCode: "Отправить код", verifyCode: "Подтвердить код",
    enterCode: "Введите код", setPassword: "Установить пароль",
    forgotPassword: "Забыли пароль?", resetPassword: "Сбросить пароль",
    noAccount: "Нет аккаунта?", hasAccount: "Уже есть аккаунт?",
    codeHint: "Бот отправил вам 6-значный код подтверждения",
    codeTimer: "сек", resendCode: "Отправить снова",
    errorUserNotFound: "Username не найден. Сначала отправьте /start боту @CyberMindUzBot.",
    errorWrongPassword: "Неверный пароль",
    errorInvalidCode: "Неверный или просроченный код",
    errorWeakPassword: "Пароль должен содержать не менее 6 символов",
    errorPasswordMatch: "Пароли не совпадают",
    successRegistered: "Регистрация прошла успешно!",
    successReset: "Пароль успешно сброшен!",
    dashboard: "Главная", rank: "Ранг", streak: "Серия",
    quizzes: "Тесты", lessons: "Уроки", leaderboard: "Рейтинг",
    achievements: "Достижения", games: "Игры", logout: "Выйти",
    tools: "Инструменты", profile: "Профиль",
    officialPlatform: "Официальная платформа",
    navHome: "Главная", navArena: "Арена", navLessons: "Уроки", navLeaderboard: "Рейтинг", navAchievements: "Достижения",
  },
  en: {
    appName: "CyberMind Uz", tagline: "National Cybersecurity Platform",
    login: "Sign In", register: "Sign Up",
    username: "Telegram username", password: "Password",
    confirmPassword: "Confirm password",
    sendCode: "Send Code", verifyCode: "Verify Code",
    enterCode: "Enter code", setPassword: "Set Password",
    forgotPassword: "Forgot password?", resetPassword: "Reset Password",
    noAccount: "No account?", hasAccount: "Already have an account?",
    codeHint: "The bot sent you a 6-digit verification code",
    codeTimer: "sec", resendCode: "Resend code",
    errorUserNotFound: "Username not found. First send /start to @CyberMindUzBot.",
    errorWrongPassword: "Incorrect password",
    errorInvalidCode: "Invalid or expired code",
    errorWeakPassword: "Password must be at least 6 characters",
    errorPasswordMatch: "Passwords do not match",
    successRegistered: "Successfully registered!",
    successReset: "Password successfully reset!",
    dashboard: "Dashboard", rank: "Rank", streak: "Streak",
    quizzes: "Quizzes", lessons: "Lessons", leaderboard: "Leaderboard",
    achievements: "Achievements", games: "Games", logout: "Logout",
    tools: "Tools", profile: "Profile",
    officialPlatform: "Official platform",
    navHome: "Home", navArena: "Arena", navLessons: "Lessons", navLeaderboard: "Ranking", navAchievements: "Achievements",
  },
} as const;
export type I18nKey = keyof typeof i18n.uz;

// ── API ─────────────────────────────────────────────
async function apiFetch(path: string, options?: RequestInit) {
  const token = getToken();
  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options?.headers,
  };
  const res = await fetch(`${API_URL}${path}`, { ...options, headers });
  const data = await res.json();
  if (!res.ok) throw data?.detail || data;
  return data;
}

export const api = {
  requestOTP: (username: string, purpose: "register" | "reset" = "register") =>
    apiFetch("/api/auth/request-otp", { method: "POST", body: JSON.stringify({ username, purpose }) }),
  verifyOTP: (username: string, code: string) =>
    apiFetch("/api/auth/verify-otp", { method: "POST", body: JSON.stringify({ username, code }) }),
  setPassword: (username: string, code: string, password: string) =>
    apiFetch("/api/auth/set-password", { method: "POST", body: JSON.stringify({ username, code, password }) }),
  resetPassword: (username: string, code: string, new_password: string) =>
    apiFetch("/api/auth/reset-password", { method: "POST", body: JSON.stringify({ username, code, new_password }) }),
  login: (username: string, password: string) =>
    apiFetch("/api/auth/login", { method: "POST", body: JSON.stringify({ username, password }) }),
  me: () => apiFetch("/api/auth/me"),
  userData: () => apiFetch("/api/auth/user-data"),
  // Games
  getGames: () => apiFetch("/api/games/list"),
  submitScore: (game_id: string, score: number, duration_seconds?: number, level_reached?: number) =>
    apiFetch("/api/games/submit-score", { method: "POST", body: JSON.stringify({ game_id, score, duration_seconds, level_reached }) }),
  getGameLeaderboard: (game_id: string) => apiFetch(`/api/games/leaderboard/${game_id}`),
  getMyGameStats: () => apiFetch("/api/games/my-stats"),
};
