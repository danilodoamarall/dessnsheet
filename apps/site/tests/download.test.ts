import assert from 'node:assert/strict'
import { test } from 'node:test'
import { getRelease, REPO } from '../src/download.ts'

const windows = 'Compound-Design-windows-x64.zip'
const linux = 'Compound-Design-linux-x64.tar.gz'

test('resolves only Compound Design release assets and reports missing macOS builds', async () => {
  const original = globalThis.fetch
  globalThis.fetch = async input => {
    assert.equal(input, 'https://api.github.com/repos/danilodoamarall/dessnsheet/releases/latest')
    return Response.json({ tag_name: 'v1.0.2', assets: [windows, linux, 'Sheet.dmg'].map(name => ({ name })) })
  }
  try {
    const release = await getRelease()
    assert.equal(REPO, 'https://github.com/danilodoamarall/dessnsheet')
    assert.equal(release.latest, true)
    assert.equal(release.file('Windows', 'arm64'), windows)
    assert.equal(release.file('Linux', 'arm64'), linux)
    assert.equal(release.file('macOS', 'arm64'), undefined)
    assert.equal(release.file('macOS', 'x64'), undefined)
  } finally { globalThis.fetch = original }
})

test('recognizes future macOS builds independently by architecture', async () => {
  const original = globalThis.fetch
  globalThis.fetch = async () => Response.json({ tag_name: 'v1.0.3', assets: [{ name: 'Compound-Design-macos-arm64.dmg' }] })
  try {
    const release = await getRelease()
    assert.equal(release.version, 'v1.0.3')
    assert.equal(release.file('macOS', 'arm64'), 'Compound-Design-macos-arm64.dmg')
    assert.equal(release.file('macOS', 'x64'), undefined)
    assert.equal(release.file('Windows', 'arm64'), undefined)
  } finally { globalThis.fetch = original }
})

test('keeps verified downloads available on rate limits, network errors and malformed data', async () => {
  const original = globalThis.fetch
  try {
    for (const respond of [
      async () => new Response('', { status: 403 }),
      async () => { throw new Error('offline') },
      async () => Response.json({ tag_name: 'v9.0.0', assets: [null] }),
    ]) {
      globalThis.fetch = respond
      const release = await getRelease()
      assert.equal(release.latest, false)
      assert.equal(release.version, 'v1.0.2')
      assert.equal(release.file('Windows', 'arm64'), windows)
      assert.equal(release.file('macOS', 'arm64'), undefined)
    }
  } finally { globalThis.fetch = original }
})
