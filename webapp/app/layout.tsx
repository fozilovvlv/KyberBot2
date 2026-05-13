import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'CyberMind Uz — Kiberxavfsizlik Platforma',
  description: 'O\'zbek kiberxavfsizlik ta\'lim va tahlil platformasi. Cyber security platform for Uzbekistan.',
  keywords: 'cybersecurity, kiberxavfsizlik, uzbekistan, phishing, password, security',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="uz" suppressHydrationWarning>
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1" />
        <meta name="theme-color" content="#0a0e1a" />
        <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>🛡️</text></svg>" />
        {/* Telegram WebApp SDK */}
        <script src="https://telegram.org/js/telegram-web-app.js" async />
      </head>
      <body suppressHydrationWarning>
        {children}
      </body>
    </html>
  )
}
