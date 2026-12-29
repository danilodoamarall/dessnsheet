export const REPO = 'https://github.com/danilodoamarall/dessnsheet'

// GitHub's latest release is the stable 1.x line. Pin the entire pilot as one unit.
const tag = 'piloto-2.0.0-2'
export const releasePage = `${REPO}/releases/tag/${tag}`
export const sourceTree = `${REPO}/tree/${tag}`
const asset = (file: string) => `${REPO}/releases/download/${tag}/${file}`
export const WEB_CAPTURE = asset('Compound-Design-Captura-Chrome-1.3.1.zip')
export const sourceZip = asset('Compound-Design-2.0.0-codigo-fonte.zip')
export const checksums = asset('SHA256SUMS.txt')
export const platforms = ['Windows', 'Linux', 'macOS'] as const
export type Platform = typeof platforms[number]

export const downloads = {
  Windows: {
    url: asset('Compound-Design-2.0.0-piloto.2-windows-x64-Setup.exe'),
    format: 'EXE',
    portableUrl: asset('Compound-Design-2.0.0-piloto.2-windows-x64.zip'),
  },
  Linux: { url: asset('Compound-Design-2.0.0-linux-x64.tar.gz'), format: 'TAR.GZ', size: '60.3 MiB' },
  macOS: null,
} as const

export function detectPlatform(ua = navigator.userAgent, touches = navigator.maxTouchPoints): Platform | null {
  if (/Android|iPhone|iPad|iPod|CrOS/.test(ua) || (/Macintosh/.test(ua) && touches > 1)) return null
  if (/Windows/.test(ua)) return 'Windows'
  if (/Linux|X11/.test(ua)) return 'Linux'
  if (/Macintosh/.test(ua)) return 'macOS'
  return null
}
