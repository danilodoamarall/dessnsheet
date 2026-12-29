import { useEffect, useRef, useState } from 'react'
import { getRelease, macChips, platforms, RELEASES, REPO, type MacChip, type Platform } from './download'
import { t } from './i18n'
import { DownloadIcon, Icon } from './icons'
import { PlatformMark } from './marks'

function instructions(platform: Platform, file: string, version: string) {
  if (platform === 'macOS') {
    return t('Open the disk image and drag Compound Design into Applications.')
  }
  if (platform === 'Windows') {
    return file.endsWith('.exe')
      ? t('Run the installer and follow the prompts. Windows may flag the unsigned installer.')
      : t('Extract the entire ZIP, open the Compound Design folder, then open Compound Design.exe. Windows may flag the unsigned app.')
  }
  return file.endsWith('.AppImage')
    ? t('Make the AppImage executable in its file properties, then open it to launch Compound Design.')
    : t('Extract the archive and run Compound Design/{0}. Requires Vulkan and Wayland or X11.', version === 'v1.0.2' ? 'sheet' : 'compound-design')
}

export function DownloadDialog({ initial, onClose }: { initial: Platform; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null)
  const [platform, setPlatform] = useState(initial)
  const [release, setRelease] = useState<Awaited<ReturnType<typeof getRelease>> | null>()
  const [chip, setChip] = useState<MacChip>('arm64')
  const file = release?.file(platform, chip)
  const noBuild = release && !file

  useEffect(() => {
    const dialog = ref.current
    if (!dialog || dialog.open) return
    dialog.showModal()
    getRelease().then(setRelease, () => setRelease(null))
  }, [])

  return (
    <dialog
      className="download-dialog"
      aria-labelledby="download-title"
      ref={ref}
      onClose={onClose}
      onClick={(event) => {
        if (event.target === event.currentTarget) ref.current?.close()
      }}
    >
      <div className="download-inner">
        <button className="icon-button close-dialog" aria-label={t('Close')} onClick={() => ref.current?.close()}>
          <Icon name="close" />
        </button>
        <img src="/compound-design.png" alt="" width="62" height="62" />
        <h2 id="download-title">{t('Download Compound Design')}</h2>
        <p>{t('Free and open source. No account required.')}</p>
        <div className="platforms" role="group" aria-label={t('Operating system')}>
          {platforms.map((name) => (
            <button key={name} aria-pressed={platform === name} onClick={() => setPlatform(name)}>
              <PlatformMark target={name} />{name}
            </button>
          ))}
        </div>
        {platform === 'macOS' && (
          <div className="platforms chips" role="group" aria-label={t('Mac chip')}>
            {(Object.keys(macChips) as MacChip[]).map((name) => (
              <button key={name} aria-pressed={chip === name} onClick={() => setChip(name)}>{t(macChips[name])}</button>
            ))}
          </div>
        )}
        <div className="install" aria-live="polite">
          <h3>{platform} · {platform === 'macOS' ? t(macChips[chip]) : 'x86-64'}</h3>
          <p>
            {release === undefined ? t('Checking the latest release…') : file && release
              ? instructions(platform, file, release.version)
              : noBuild ? t('No build is available for this platform in Compound Design {0}.', release.version) : t('Choose the latest available build for your system on GitHub.')}
          </p>
          {platform === 'macOS' && (
            <p className="chip-hint">{t('Not sure which Mac you have? Open Apple menu → About This Mac and look for Chip or Processor.')}</p>
          )}
        </div>
        {release === undefined ? (
          <button className="button primary" disabled>{t('Checking release…')}</button>
        ) : file && release ? (
          <a className="button primary" href={`${RELEASES}/download/${encodeURIComponent(release.version)}/${encodeURIComponent(file)}`}>
            <DownloadIcon /> {t('Download {0}', file.slice(file.indexOf('.')))}
          </a>
        ) : (
          <a className="button primary" href={`${RELEASES}/latest`}>{t('Find downloads on GitHub')} <Icon name="external" /></a>
        )}
        <p className="build-note">
          {release?.latest === false && `${t('GitHub is unavailable. Showing verified downloads for {0}.', release.version)} `}
          {!release && release !== undefined && `${t('The native preview may be ahead of the latest release.')} `}
          <a href={`${REPO}#run-from-source`}>{t('Build from source')} <Icon name="external" /></a>
        </p>
      </div>
    </dialog>
  )
}
