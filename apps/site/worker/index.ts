import sponsors, { Sponsors } from './sponsors'

export { Sponsors }

type Env = Parameters<typeof sponsors.fetch>[1] & { ASSETS: Fetcher }

export default {
  async fetch(request, env) {
    const { origin, pathname, search } = new URL(request.url)
    // Stays ahead of the redirect: webhooks and open checkouts may still use the old domain.
    if (pathname === '/api/sponsors' || pathname.startsWith('/api/sponsors/')) return sponsors.fetch(request, env)
    const site = env.SPONSOR_ORIGIN
    if (site && site !== origin && origin === env.LEGACY_SITE_ORIGIN &&
        site.startsWith('https://') && new URL(site).origin === site) {
      return Response.redirect(site + pathname + search, 301)
    }
    return env.ASSETS.fetch(request)
  },
} satisfies ExportedHandler<Env>
