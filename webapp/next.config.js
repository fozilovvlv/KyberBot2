/** @type {import('next').NextConfig} */
const nextConfig = {
  // Static export olib tashlandi — SSR kerak (API routes uchun)
  images: { unoptimized: true },
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
}
module.exports = nextConfig
