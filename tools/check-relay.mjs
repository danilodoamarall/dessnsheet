// Node 24. Start Wrangler separately in apps/web with --env local --port 8790.
// In apps/native, set COMPOUND_DESIGN_LOCAL_RELAY=1 and run
// cargo build --locked -p compound-design-server --example check_relay.
import { spawn } from 'node:child_process'
import { mkdtemp, rm } from 'node:fs/promises'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { createInterface } from 'node:readline'
import { fileURLToPath } from 'node:url'

const origin = 'http://127.0.0.1:8790'
const native = fileURLToPath(new URL('../apps/native/', import.meta.url))
const target = resolve(native, process.env.CARGO_TARGET_DIR || 'target')
const binary = join(target, 'debug', 'examples', process.platform === 'win32' ? 'check_relay.exe' : 'check_relay')

// Only fixed diagnostics may be logged. A JSON parser error can contain credentials.
class CheckError extends Error {}
function check(condition, message) {
  if (!condition) throw new CheckError(message)
}

async function request(path, status, { token, code } = {}) {
  const headers = { Origin: origin }
  if (token) headers.Authorization = 'Bearer ' + token
  if (code) headers['Content-Type'] = 'application/json'
  const response = await fetch(origin + path, {
    method: code ? 'POST' : 'GET', headers, redirect: 'error',
    body: code ? JSON.stringify({ code, name: 'Local relay check' }) : undefined,
    signal: AbortSignal.timeout(10_000),
  })
  if (response.status !== status || status !== 200) await response.body?.cancel()
  check(response.status === status, path + ' expected HTTP ' + status + ', got ' + response.status)
  return response
}

async function firstLibrary(response) {
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
  try {
    let text = ''
    while (!text.includes('\n\n')) {
      const { done, value } = await reader.read()
      check(!done, 'Library stream ended before its first event.')
      text += value
      check(text.length <= 1024 * 1024, 'Unexpectedly large test library.')
    }
    check(text.startsWith('data: '), 'Missing library event.')
    return JSON.parse(text.slice(6, text.indexOf('\n\n')))
  } finally {
    await reader.cancel()
  }
}

async function run(directory) {
  const child = spawn(binary, [], {
    cwd: directory, windowsHide: true, stdio: ['pipe', 'pipe', 'ignore'],
    env: { ...process.env, TMPDIR: directory, TEMP: directory, TMP: directory, COMPOUND_DESIGN_DATA_DIR: directory },
  })
  const closed = new Promise(resolve => child.once('close', resolve))
  const stop = () => child.kill()
  const watchdog = setTimeout(stop, 60_000)
  process.once('SIGINT', stop)
  process.once('SIGTERM', stop)
  let failedToStart = false
  child.on('error', () => { failedToStart = true })
  child.stdin.on('error', () => {}) // Early termination is reported by the pipe below.
  const lines = createInterface({ input: child.stdout })[Symbol.asyncIterator]()
  try {
    child.stdin.write('start\n')
    const ready = await lines.next()
    check(!failedToStart, 'Build the check_relay debug example first.')
    check(!ready.done, 'No code registered. Check the debug build flag and local Wrangler on port 8790.')
    const { code, id } = JSON.parse(ready.value)
    check(/^[A-HJ-NP-Z2-9]{4}-[A-HJ-NP-Z2-9]{4}$/.test(code) && typeof id === 'string', 'Invalid desktop handshake.')
    const { token, sync } = await (await request('/pair', 200, { code })).json()
    check(/^[a-f0-9]{64}\.[\w-]{43}$/.test(token) && sync === false, 'Invalid live pairing.')
    await request('/pair', 403, { code })
    const library = await firstLibrary(await request('/library', 200, { token }))
    check(library.designs?.length === 1 && library.designs[0].id === id &&
      library.designs[0].name === 'Compound Design relay check' && library.public?.length === 0,
    'Expected only the private test design.')
    child.stdin.write('revoke\n')
    check((await lines.next()).value === 'revoked', 'The desktop did not confirm revocation.')
    await request('/library', 403, { token })
  } finally {
    child.stdin.end()
    const fallback = setTimeout(stop, 3000)
    await closed
    clearTimeout(fallback)
    clearTimeout(watchdog)
    process.off('SIGINT', stop)
    process.off('SIGTERM', stop)
  }
  check(await closed === 0, 'The test desktop exited abnormally.')
}

try {
  check(process.argv.length === 2, 'This check accepts no host or library arguments.')
  check(process.env.NODE_USE_ENV_PROXY !== '1' && !process.execArgv.includes('--use-env-proxy') &&
    !process.env.NODE_OPTIONS?.includes('--use-env-proxy'), 'Run without an environment proxy.')
  // Own the outer directory so even a killed process cannot leave a test database behind.
  const directory = await mkdtemp(join(tmpdir(), 'compound-design-relay-'))
  try {
    await run(directory)
  } finally {
    await rm(directory, { recursive: true, force: true, maxRetries: 5 })
  }
  console.log('Local relay passed. One-use pairing, private design, revocation and HTTP 403 verified.')
} catch (error) {
  console.error(error instanceof CheckError ? error.message : 'Local relay check failed. Verify the native build and local Worker.')
  process.exitCode = 1
}
