# Compound Design website

The Vite site downloads desktop builds from `danilodoamarall/dessnsheet` on GitHub.
It does not host the Rust application or require a running local MCP server.

## Local development

Use Node.js 24 and run from `apps/site`:

```sh
npm ci
npm run dev
```

Before publishing:

```sh
npm run check
npm test
npm run build
npm audit
```

## Vercel

Import `danilodoamarall/dessnsheet` with Root Directory `apps/site` and the Vite
preset. `vercel.json` sets installation to `npm ci`, checks types before building,
serves `dist`, and supports the existing client-side guide routes.
The static site needs no environment variables or backend credentials. The
interactive demo runs locally in the browser. There is no hosted web editor link.
Sponsorships are optional and disabled in the Vercel build. See [SPONSORS.md](SPONSORS.md)
for the standalone Worker and its isolated test mode.

Keep access to files outside the root directory enabled. The site imports agent
icons, onboarding artwork and a font from the native workspace.
For a CLI deployment, run from the **repository root**, so those files are uploaded:

```sh
npx vercel link --project compound-design-desktop
npx vercel --prod
```

## Desktop releases

`src/download.ts` discovers supported assets from the fork's latest stable release.
Missing operating systems or architectures are shown as unavailable, with a link
to the releases page. No upstream builds or Homebrew packages are offered.

If GitHub's public API is unavailable, the dialog explicitly identifies its fallback
as the verified v1.0.2 release (Windows and Linux only). Update that snapshot when
a newer release has been checked. Keep the version pinned to the matching assets.

Windows builds are portable ZIPs: extract the entire archive and open
`Compound Design/Compound Design.exe`. Keep the bundled MCP launcher alongside it.

The independent desktop build uses the compound-design MCP server at
http://127.0.0.1:4200/mcp and the compound-design-guide skill. Users of the
published v1.0.2 build should use its built-in Settings → Agents instructions.
