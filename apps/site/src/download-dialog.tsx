import { useEffect, useRef, useState } from 'react'
import { checksums, downloads, platforms, releasePage, sourceZip, type Platform } from './download'
import { t } from './i18n'
import { DownloadIcon, Icon } from './icons'
import { PlatformMark } from './marks'

export function DownloadDialog({ initial, onClose }: { initial: Platform; onClose: () => void }) {
  const ref = useRef<HTMLDialogElement>(null)
  const [platform, setPlatform] = useState(initial)
  const file = downloads[platform]

  useEffect(() => {
    if (!ref.current?.open) ref.current?.showModal()
  }, [])

  return (
    <dialog className="download-dialog" aria-labelledby="download-title" ref={ref} onClose={onClose}
      onClick={(event) => {
        if (event.target === event.currentTarget) ref.current?.close()
      }}
    >
      <div className="download-inner">
        <button className="icon-button close-dialog" aria-label={t('Close')} onClick={() => ref.current?.close()}>
          <Icon name="close" />
        </button>
        <img src="/compound-design.png" alt="" width="62" height="62" />
        <h2 id="download-title">Compound Design 2.0</h2>
        <p>{t('Free and open source. No account required.')}</p>
        <div className="platforms" role="group" aria-label={t('Operating system')}>
          {platforms.map((name) => (
            <button key={name} aria-pressed={platform === name} onClick={() => setPlatform(name)}>
              <PlatformMark target={name} />{name}
            </button>
          ))}
        </div>
        <div className="install" aria-live="polite">
          {platform === 'Windows' ? <>
            <h3>Windows x64 · {t('Pilot 2')}</h3>
            <p>{t('Run the installer and open Compound Design. Choose your AI agent in the welcome screen, then restart the agent.')}</p>
            <p>{t('To start without AI, pick one of four editable examples on Home.')}</p>
            <p className="unsigned-note">{t('Windows may warn you because this pilot is unsigned. If blocked, contact your IT team.')}</p>
          </> : platform === 'Linux' ? <>
            <h3>Linux x64 · {t('Experimental preview')}</h3>
            <p>{t('Extract the archive and run Compound Design/{0}. Requires Vulkan and Wayland or X11.', 'compound-design')}</p>
            <p>{t('Earlier build for local editing and export. Browser pairing and public sharing are unavailable.')}</p>
          </> : <>
            <h3>macOS · Apple silicon / Intel</h3>
            <p>{t('No build is available for this platform in Compound Design {0}.', '2.0.0')}</p>
          </>}
        </div>
        {file && (
          <>
            <a className="button primary" href={file.url}>
              <DownloadIcon /> {file.format === 'EXE' ? t('Download installer (.exe)') : `${t('Download {0}', file.format)} · ${file.size}`}
            </a>
            {file.format === 'EXE' && (
              <a className="portable-download" href={file.portableUrl}>{t('Download portable ZIP')}</a>
            )}
          </>
        )}
        <p className="build-note">
          <a href={releasePage}>{t('Release notes')}</a>
          <a href={checksums}>SHA-256</a>
          <a href={sourceZip}>{t('Source code')}</a>
        </p>
      </div>
    </dialog>
  )
}
