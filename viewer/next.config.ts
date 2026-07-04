import type { NextConfig } from 'next'

const nextConfig: NextConfig = {
  turbopack: {},
  reactStrictMode: false,
  experimental: {
    optimizePackageImports: ['@thatopen/components', '@thatopen/fragments', 'web-ifc']
  }
}

export default nextConfig