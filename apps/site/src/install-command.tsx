import { CopyButton } from './copy-button'

export function InstallCommand({ text, label }: { text: string; label: string }) {
  return (
    <div className="install-command">
      <code>{text}</code>
      <CopyButton text={text} label={label} />
    </div>
  )
}
