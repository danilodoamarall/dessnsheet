import { useEffect, useRef, useState } from 'react'
import { getRelease, macChips, platforms, RELEASES, REPO, type MacChip, type Platform } from './download'
import { DownloadIcon, Icon } from './icons'
import { PlatformMark } from './marks'

function instructions(platform: Platform, file: string) {
  if (platform === 'macOS') {
    return 'Open the disk image and drag Compound Design into Applications.'
  }
  if (platform === 'Windows') {
    return file.endsWith('.exe')
      ? 'Open the executable. Windows may flag the unsigned app.'
      : 'Extract the entire ZIP, open the Compound Design folder, then open Compound Design.exe. No installation required. Windows may flag the unsigned app.'
  }
  return file.endsWith('.AppImage')
    ? 'Make the AppImage executable in its file properties, then open it to launch Compound Design.'
    : 'Extract the archive, open the Compound Design folder, and run ./sheet. Requires Vulkan and Wayland or X11.'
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
        <button className="icon-button close-dialog" aria-label="Close" onClick={() => ref.current?.close()}>
          <Icon name="close" />
        </button>
        <img src="/compound-design.png" alt="" width="62" height="62" />
        <h2 id="download-title">Download Compound Design</h2>
        <p>Free and open source. No account required.</p>
        <div className="platforms" role="group" aria-label="Operating system">
          {platforms.map((name) => (
            <button key={name} aria-pressed={platform === name} onClick={() => setPlatform(name)}>
              <PlatformMark target={name} />{name}
            </button>
          ))}
        </div>
        {platform === 'macOS' && (
          <div className="platforms chips" role="group" aria-label="Mac chip">
            {(Object.keys(macChips) as MacChip[]).map((name) => (
              <button key={name} aria-pressed={chip === name} onClick={() => setChip(name)}>{macChips[name]}</button>
            ))}
          </div>
        )}
        <div className="install" aria-live="polite">
          <h3>{platform} · {platform === 'macOS' ? macChips[chip] : 'x86-64'}</h3>
          <p>
            {release === undefined ? 'Checking the latest release…' : file
              ? instructions(platform, file)
              : noBuild ? `No ${platform}${platform === 'macOS' ? ` (${macChips[chip]})` : ''} build is available in Compound Design ${release.version}.` : 'Choose the latest available build for your system on GitHub.'}
          </p>
          {platform === 'macOS' && (
            <p className="chip-hint">Not sure which Mac you have? Open Apple menu → About This Mac and look for Chip or Processor.</p>
          )}
        </div>
        {release === undefined ? (
          <button className="button primary" disabled>Checking release…</button>
        ) : file && release ? (
          <a className="button primary" href={`${RELEASES}/download/${encodeURIComponent(release.version)}/${encodeURIComponent(file)}`}>
            <DownloadIcon /> Download for {platform} {file.endsWith('.tar.gz') ? '.tar.gz' : file.slice(file.lastIndexOf('.'))}
          </a>
        ) : (
          <a className="button secondary" href={`${RELEASES}/latest`}>View available releases <Icon name="external" /></a>
        )}
        <p className="build-note">
          {release && !release.latest && <>Showing verified release {release.version}. <a href={`${RELEASES}/latest`}>Check for updates</a>. </>}
          {!release && release !== undefined && <>The native preview may be ahead of the latest release. </>}
          <a href={`${REPO}#run-from-source`}>Build from source <Icon name="external" /></a>
        </p>
      </div>
    </dialog>
  )
}
