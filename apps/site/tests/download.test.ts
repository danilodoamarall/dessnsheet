import assert from 'node:assert/strict'
import { test } from 'node:test'
import { checksums, detectPlatform, downloads, platforms, releasePage, sourceTree, sourceZip, WEB_CAPTURE } from '../src/download.ts'
import { messages } from '../src/messages.ts'
import { ptBR } from '../src/pt-BR.ts'

const repo = 'https://github.com/danilodoamarall/dessnsheet'
const base = `${repo}/releases/download/piloto-2.0.0-2`

test('pins verified desktop downloads to the pilot even when stable is 1.x or the API is offline', () => {
  assert.deepEqual(platforms, ['Windows', 'Linux', 'macOS'])
  assert.equal(downloads.Windows.url, `${base}/Compound-Design-2.0.0-piloto.2-windows-x64-Setup.exe`)
  assert.equal(downloads.Windows.portableUrl, `${base}/Compound-Design-2.0.0-piloto.2-windows-x64.zip`)
  assert.equal(downloads.Linux.url, `${base}/Compound-Design-2.0.0-linux-x64.tar.gz`)
  assert.equal(downloads.macOS, null)
  assert.equal(downloads.Windows.format, 'EXE')
  assert.equal(downloads.Linux.format, 'TAR.GZ')
})

test('the extension, checksums, release notes and code use the same revision', () => {
  assert.equal(WEB_CAPTURE, `${base}/Compound-Design-Captura-Chrome-1.3.1.zip`)
  assert.equal(checksums, `${base}/SHA256SUMS.txt`)
  assert.equal(sourceZip, `${base}/Compound-Design-2.0.0-codigo-fonte.zip`)
  assert.equal(releasePage, `${repo}/releases/tag/piloto-2.0.0-2`)
  assert.equal(sourceTree, `${repo}/tree/piloto-2.0.0-2`)
})

test('selects a desktop platform while avoiding Linux on Android and macOS on iPads', () => {
  assert.equal(detectPlatform('Windows NT 10.0', 0), 'Windows')
  assert.equal(detectPlatform('X11; Linux x86_64', 0), 'Linux')
  assert.equal(detectPlatform('Macintosh; Intel Mac OS X', 0), 'macOS')
  assert.equal(detectPlatform('Macintosh; Intel Mac OS X', 5), null)
  for (const ua of ['Linux; Android 15', 'X11; CrOS', 'iPhone', 'iPad', 'unknown']) {
    assert.equal(detectPlatform(ua, 0), null)
  }
})

test('all languages include every interpolation and markup tag', () => {
  const tokens = (value: string) => (value.match(/<\/?\w+>|\{\d+\}/g) ?? []).sort()
  for (const [key, translations] of Object.entries(messages)) {
    assert.ok(ptBR[key]?.trim(), key)
    // Korean, Japanese and Chinese put this connector in the first part of the headline.
    if (key === ' with your#hero') assert.deepEqual(translations, ['', '', ''])
    else for (const translation of translations) assert.ok(translation.trim(), key)
    for (const translation of [ptBR[key], ...translations]) {
      assert.deepEqual(tokens(translation), tokens(key), key)
    }
  }
})
