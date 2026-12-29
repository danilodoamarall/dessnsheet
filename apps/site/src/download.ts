export const REPO = 'https://github.com/danilodoamarall/dessnsheet'
export const RELEASES = `${REPO}/releases`
export const WEB_CAPTURE = `${REPO}/tree/main/extensions/browser-capture`
export const platforms = ['macOS', 'Windows', 'Linux'] as const
export type Platform = typeof platforms[number]

export function detectPlatform(): Platform | null {
  const ua = navigator.userAgent
  if (/Android|iPhone|iPad|iPod|CrOS/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1)) return null
  if (/Windows/.test(ua)) return 'Windows'
  if (/Linux|X11/.test(ua)) return 'Linux'
  if (/Macintosh/.test(ua)) return 'macOS'
  return null
}

export const macChips = { arm64: 'Apple silicon', x64: 'Intel' } as const
export type MacChip = keyof typeof macChips

const files = {
  macOS: { arm64: ['Compound-Design-macos-arm64.dmg'], x64: ['Compound-Design-macos-x64.dmg'] },
  Windows: ['Compound-Design-windows-x64.zip', 'Compound-Design-windows-x64.exe'],
  Linux: ['Compound-Design-linux-x64.tar.gz', 'Compound-Design-linux-x64.AppImage'],
}

type Release = { tag_name: string; assets: { name: string }[] }

// Verified published assets; keep downloads usable when GitHub's public API is unavailable.
const verifiedRelease: Release = {
  tag_name: 'v1.0.2',
  assets: [
    { name: 'Compound-Design-windows-x64.zip' },
    { name: 'Compound-Design-linux-x64.tar.gz' },
  ],
}

function releaseInfo({ tag_name, assets }: Release, latest: boolean) {
  const names = new Set(assets.map(asset => asset.name))
  return {
    version: String(tag_name),
    latest,
    file: (platform: Platform, chip: MacChip) =>
      (platform === 'macOS' ? files.macOS[chip] : files[platform]).find((name) => names.has(name)),
  }
}

export async function getRelease() {
  try {
    const response = await fetch('https://api.github.com/repos/danilodoamarall/dessnsheet/releases/latest', {
      signal: AbortSignal.timeout(5000),
    })
    if (!response.ok) throw new Error('Release lookup failed.')
    const release = await response.json()
    if (typeof release.tag_name !== 'string' || !/^v\d+\.\d+\.\d+$/.test(release.tag_name)
      || !Array.isArray(release.assets) || !release.assets.every((asset: { name?: unknown } | null) => asset && typeof asset.name === 'string')) {
      throw new Error('Invalid release data.')
    }
    return releaseInfo(release, true)
  } catch {
    return releaseInfo(verifiedRelease, false)
  }
}
