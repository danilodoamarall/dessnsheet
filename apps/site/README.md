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

Share [the Portuguese download link](https://compound-design-desktop.vercel.app/baixar)
to open the platform chooser directly. A saved language takes priority. The home
page also uses Portuguese for browsers set to Portuguese.

`src/download.ts` pins the desktop files, Chrome extension, source archive and
checksums to [piloto-2.0.0-2](https://github.com/danilodoamarall/dessnsheet/releases/tag/piloto-2.0.0-2).
The stable channel still serves 1.0.2. The chooser needs no GitHub API request.
For the next pilot, verify the package hashes after downloading anonymously, then
update the manifest, sizes, installation guidance and tests together. Keep
unavailable systems such as macOS without a binary link.

For Windows x64 the main action downloads the pilot 2 installer (`.exe`). Open
the installed app, choose a trusted agent in the welcome screen and restart
the agent. The website’s Agents section includes a sample prompt. Manual
HTTP commands are available under advanced setup. To start without AI, open
one of the four examples on Home. Each click creates an editable copy.

The secondary Windows link downloads a portable ZIP. Extract the entire
archive and open `Compound Design/Compound Design.exe`. Keep the bundled
launcher next to it. Both Windows options are unsigned. If a work device
blocks either option, contact IT and leave system protections enabled.

The Linux x64 preview comes from an earlier
revision and supports local editing and export without browser pairing. See the
release notes before using it. The desktop app uses the compound-design MCP
server at http://127.0.0.1:4200/mcp and the compound-design-guide skill.
