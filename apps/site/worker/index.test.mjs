import assert from 'node:assert/strict'
import { test } from 'node:test'
import { build } from 'esbuild'
import { Miniflare, Response, convertV4MiniflareOptions } from 'miniflare'

const script = (await build({
  entryPoints: ['worker/index.ts'], bundle: true, write: false, format: 'esm', external: ['cloudflare:workers'],
})).outputFiles[0].text

test('the old domain redirects to the new one, except for the sponsors API', async t => {
  const mf = new Miniflare(convertV4MiniflareOptions({
    script, modules: true, compatibilityDate: '2026-10-01',
    bindings: { SPONSOR_ORIGIN: 'https://compound-design.example', LEGACY_SITE_ORIGIN: 'https://previous.compound-design.example' },
    durableObjects: { SPONSORS: { className: 'Sponsors', useSQLite: true } },
    ratelimits: { CHECKOUT_LIMIT: { namespace_id: '1002', simple: { limit: 10, period: 60 } } },
    serviceBindings: { ASSETS: () => new Response('site') },
  }))
  t.after(() => mf.dispose())
  const get = url => mf.dispatchFetch(url, { redirect: 'manual' })

  for (const path of ['/', '/social.jpg?v=editor', '//other.invalid/x', '/api/sponsorship']) {
    const response = await get('https://previous.compound-design.example' + path)
    assert.equal(response.status, 301)
    assert.equal(response.headers.get('location'), 'https://compound-design.example' + path)
  }
  assert.equal((await get('https://previous.compound-design.example/api/sponsors')).status, 200)
  const webhook = await mf.dispatchFetch('https://previous.compound-design.example/api/sponsors/webhook', { method: 'POST', redirect: 'manual' })
  assert.equal(webhook.status, 503) // Reached the sponsors code, which has no Dodo keys here.
  const page = await get('https://compound-design.example/')
  assert.equal(page.status, 200)
  assert.equal(await page.text(), 'site')
})
