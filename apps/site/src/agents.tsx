import { CopyButton } from './copy-button'
import { t } from './i18n'
import { Icon } from './icons'
import { AgentMark, type Agent } from './marks'
import { Picker } from './picker'
import './agents.css'

const url = 'http://127.0.0.1:4200/mcp'
// Grok Build's app was Cursor, and still opens Cursor's links.
const grokBuildLink = `cursor://anysphere.cursor-deeplink/mcp/install?name=compound-design&config=${encodeURIComponent(btoa(JSON.stringify({ url })))}`
const commands = {
  'Claude Code': `claude mcp add --transport http --scope user compound-design ${url}`,
  Codex: `codex mcp add compound-design --url ${url}`,
  'Grok Build': `grok mcp add --transport http compound-design ${url}`,
  OpenCode: `opencode mcp add compound-design --global --url ${url}`,
  'GitHub Copilot': `copilot mcp add --transport http compound-design ${url}`,
  'VS Code': `code --add-mcp '${JSON.stringify({ name: 'compound-design', type: 'http', url })}'`,
  Antigravity: `agy mcp add --type http compound-design ${url}`,
  Pi: `pi mcp add compound-design --url ${url}`,
  'Prime Agent': `prime-agent mcp add compound-design --url '${url}?client=prime-agent'`,
} satisfies Record<Agent, string>

const clients = Object.keys(commands) as Agent[]

export function Agents({ active, select }: { active: Agent; select: (agent: Agent) => void }) {
  const command = commands[active]
  const client = active === 'GitHub Copilot' ? 'Copilot CLI' : active
  const prompt = t('In Compound Design, create a new editable sales dashboard with a weekly chart and a table of orders. Use sample data and keep my other designs unchanged.')
  return (
    <section className="agents" id="agents" aria-labelledby="agents-title">
      <div className="agent-setup">
        <div>
          <h2 id="agents-title">{t('Connect your agent.')}</h2>
          <p className="description">
            {t('In the Windows welcome screen, choose a trusted agent and restart it. You can also connect later in Settings → Agents.')}
          </p>
          <div className="clients" role="group" aria-label={t('Supported agents')}>
            {clients.map((name) => (
              <button
                key={name}
                aria-label={name}
                aria-pressed={active === name}
                data-client={name}
                onClick={() => select(name)}
              >
                <AgentMark name={name} />
              </button>
            ))}
          </div>
        </div>
        <div className="connection">
          <div className="connection-bar">
            <Picker
              className="agent-picker"
              label={t('Choose agent')}
              value={active}
              displayValue={client}
              options={clients}
              onChange={select}
              icon={(name) => <AgentMark key={name} name={name} />}
            />
            <CopyButton key={prompt} text={prompt} label={t('Copy prompt')} />
          </div>
          <div className="connection-body">
            <p className="agent-prompt">{prompt}</p>
          </div>
          <p className="connection-tip" aria-live="polite">
            <span key={active}>{t('Paste this prompt into a new chat in {0}.', active)}</span>
          </p>
          <details className="advanced-setup">
            <summary>{t('Advanced setup via HTTP')}</summary>
            <div className="connection-bar">
              {active === 'Grok Build' && <a className="copy-button" href={grokBuildLink}>{t('Open in Grok Build')} <Icon name="external" /></a>}
              <CopyButton key={active} text={command} label={t('Copy command')} />
            </div>
            <div className="connection-body">
              <pre key={active}><code>{command}</code></pre>
            </div>
            <p className="connection-tip">
              {t(active === 'VS Code' ? 'Run this in Bash or PowerShell, then restart {0}.' : 'Run this in your terminal, then restart {0}.', client)}
            </p>
            <p className="agent-version">{t('Agent skill')}{' '}<code>compound-design-guide</code></p>
          </details>
        </div>
      </div>
    </section>
  )
}
