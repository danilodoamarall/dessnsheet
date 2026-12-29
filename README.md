<p align="center">
  <img src="./apps/native/apps/compound-design/icons/icon.png" width="112" height="112" alt="Compound Design" />
</p>

<h1 align="center">Compound Design 2.0</h1>

<p align="center">
  <a href="#run-from-source"><strong>Build locally</strong></a>
  · <a href="./docs/README.md">Documentation</a>
  · <a href="./docs/attributions.md">Credits and licenses</a>
</p>

Compound Design 2.0 is an independent experimental branch of [Sheet](https://github.com/DeepanshuMishraa/sheet) by Deepanshu Mishra and contributors. Its Rust desktop editor uses [Rune](https://github.com/anomalyco/rune), local SQLite storage and a loopback [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server. You can design by hand or connect an agent to edit the same canvas.

**This checkout is source only.** Version 2.0.0 is a development build. No 2.0 release or installer has been published. The existing Compound Design downloads belong to an earlier version with different data paths and MCP settings. Compound Design 2.0 has no hosted editor, cloud sync or public sharing service. Automatic updates are disabled until the project has its own signing key and verified release channel.

## Verify this experiment

The [graphics validation guide](./docs/graphics-validation.md) covers the eight Windows failures, how to save comparisons and how to run the full suite on each platform.

Run `node tools/verify-identity.mjs` from a full Git checkout with Node 24. It compares the workspace and the machine-readable MCP schemas with [the source revision](https://github.com/DeepanshuMishraa/sheet/tree/4ae109a49fbe7165f2fe8437cb6c3f510328c7a1), verifies the extension ID against its public manifest key, and checks the desktop languages, data locations, server settings and update channel. After rebuilding the web editor, run `node tools/verify-identity.mjs --artifacts` to inspect the compressed JavaScript and WebAssembly as well.

The application uses `compound-design` for MCP, `compound-design://` for design links and a separate `compound-design.db`. It leaves earlier installations and libraries in place. For compatibility testing, work with a disposable copy of a library and its assets. Keep backups until imports, history, components and exports have been checked. A source comparison cannot establish pixel or behavioral parity.

## What you can do

- **Design with real web layout and CSS.** Arrange frames, pages, text, vector paths, and nested boxes on an infinite canvas powered by a CSS cascade engine and [Taffy](https://github.com/DioxusLabs/taffy) layout (block, flexbox, grid, `calc()`, `min()`, `max()`, `clamp()`, `@container` queries, CSS custom properties, and variable modes).
- **Build reusable components and sync with JSX/TSX.** Author components with props, variants, and slots; paste a named JSX or TSX function directly onto the canvas without executing JavaScript; or use an agent to import project components and review scoped code sync patches.
- **Try designs on the canvas.** Playable designs open in **Live**. Click controls in any frame, scroll lists and type into fields while comparing screens side by side. Use the expand arrows to focus one frame or open a browser comparison. Switch to **Design** to edit layers.
- **Import existing designs and websites.** Choose [Import](./docs/images/home-import.png) on Home for Figma, Paper, Sketch or Penpot. Paste a public Paper link or a Figma Design URL with a personal access token, or choose a local `.fig`, `.sketch` or `.penpot` file. You can also paste layers from Paper or Figma, import HTML, or capture websites as editable layers with the Chrome extension or the `captureWebsite` MCP tool.
- **Browse components.** Search your design and component libraries together in the **Components** tab. Start with shadcn/ui or add a library from the directory or a registry link.
- **Build [Three.js scenes](./docs/mcp-and-agents.md#build-a-threejs-scene).** Have an agent write a scene, arrange it on the canvas, then drag to orbit and scroll to zoom in **Live**. Export it as an editable TypeScript module.
- **Use built-in icons, GPU shaders, and local assets.** Search 6,990 Hugeicons, 2,100 Lucide and 1,512 Phosphor icons (in all six weights), drop in 30 live GPU Paper shaders, and manage per-design or shared image assets locally.
- **Review with comments.** Pin comments, regions, markup, and image attachments to the canvas and assign threads to an agent, which fixes the design and resolves them.
- **[Version designs with Git](./docs/git.md).** Open your project folder and Compound Design keeps each design in `designs/` as readable files, always in sync. Commit them with your code, see and restore those commits in History, and compare changed frames in a pull request.
- **Preview locally in a browser.** Open a playable frame on the same computer using [Browser Play](./docs/workflows.md#native-play-and-browser-preview).
- **Export one-way or share a local hand-off link.** Export PNG, JPG, WebP, SVG, PDF, HTML or whole-document JSON — or generate a signed, expiring local hand-off link for external tools. Agents can also export React (`.tsx`/`.jsx`) and Tailwind.

## Install

Use the source instructions below. The [installation guide](./docs/installation.md) covers local builds, platform dependencies and the separate website. Use an empty test library or a backup when evaluating this build. It does not automatically import an existing Sheet or Compound Design v1.0.2 library.

## Run from source

### Prerequisites

- **Rust via [rustup](https://rustup.rs/):** `apps/native/rust-toolchain.toml` pins **Rust 1.99.1** (edition 2024) with `clippy` and `rustfmt`.
- **A GPU** supported by `wgpu` (Metal on macOS, Vulkan/DX12 on Windows, Vulkan on Linux).
- **Linux (Ubuntu/Debian) system libraries:**
  ```sh
  sudo apt-get update && sudo apt-get install -y \
    libxkbcommon-dev libxkbcommon-x11-0 libwayland-dev libx11-dev libxcursor-dev \
    libxrandr-dev libxi-dev libvulkan-dev libfontconfig1-dev \
    libdbus-1-dev build-essential
  ```
- **Windows:** Visual Studio Build Tools with the C++ workload (standard Rust MSVC toolchain).

### Build and run the desktop app

The embedded editor build requires Bash, Python 3, Clang, Bun, esbuild and gzip. See the [build prerequisites](./docs/installation.md#prerequisites) for details.

Run these commands from this checkout using Bash. The first two prepare the toolchain. Rebuild the embedded editor before launching the native app.

```sh
cd apps/native
rustup target add wasm32-unknown-unknown
cargo install wasm-bindgen-cli --version 0.2.130 --locked
bash scripts/build-web.sh
cargo run --locked -p compound-design
```

This starts **Compound Design Dev**, with a separate library and MCP endpoint at `http://127.0.0.1:4201/mcp`. An optimized build uses `http://127.0.0.1:4200/mcp`. The placeholder `web.compound-design.invalid` intentionally has no service behind it.

### Run the standalone MCP server (optional)

After building the embedded assets, choose one command from `apps/native`. The HTTP server shares the desktop port, so stop the app and its background server before starting a second HTTP process.

```sh
cargo run --locked -p compound-design-server --bin compound-design-mcp
cargo run --locked -p compound-design-server --bin compound-design-mcp -- --stdio
```

## Quick start: your first design

1. **Create a design.** Open Compound Design and click **New design** from the Home grid (or press `⌘K` / `Ctrl+K` to search existing designs).
2. **Add a frame and layers.** Press **F** to place a frame from the device preset list (Phone, Tablet, Desktop, Slide, Smartwatch, Paper, Social media), then use **R** (Rectangle), **T** (Text), **P** (Pen), or the **Icons**, **Shaders**, and **Assets** tabs. Use the right-hand inspector for flex/grid layout, CSS rules, variables, and motion.
3. **Try the interaction.** Add a hover rule, animation or prototype interaction and switch to **Live**. Click the frame to use it in place. The expand arrows above it open a focused preview (`⌘↩` on macOS, `Ctrl+Enter` on Windows and Linux). Press `Esc` to return to the canvas.
4. **Collaborate or export.** Press **C** to pin a review comment for a connected AI agent, or open **Export** to save PNG, JPG, WebP, SVG, PDF, HTML, or JSON.

## Connect an AI agent (MCP)

Open **Settings → Agents** and [choose a transport](./docs/mcp-and-agents.md#connecting-supported-agents). **HTTP endpoint** (default) shares one server while Compound Design or its background server is running. **Stdio** lets each agent start the bundled `compound-design-mcp --stdio` on demand, even with Compound Design closed and **Stay connected when Compound Design is closed** turned off.

Click **Set up** beside Claude Code, Codex, Grok Build, VS Code, GitHub Copilot, OpenCode, Antigravity, Pi, or Prime Agent. To change an existing connection, click **Use stdio** or **Use HTTP**, then restart the agent.

For manual setup, register `compound-design` with `http://127.0.0.1:4201/mcp` for the development app or `http://127.0.0.1:4200/mcp` for an optimized build. For stdio, copy the executable path from **Settings → Agents → Stdio** and pass `--stdio` as a separate argument. See the [client-specific settings](./docs/mcp-and-agents.md#configuration-files).

Use **Install skill** in **Settings → Agents** to copy the bundled [Compound Design Guide](./skills/compound-design-guide/SKILL.md) into your local agent skill directories so agents follow Compound Design's authoring, visual-verification, and review workflows.

## Agent & native benchmarks

The [performance guide](./docs/performance.md) includes measurements from the original Sheet project and steps for repeating them. Those measurements have not been reproduced on this 2.0 build.

### Local data and privacy

The database is `compound-design.db`. Use `COMPOUND_DESIGN_DATA_DIR` to select an isolated directory. Keep the full data directory together when backing up, including `assets/`, `ui-kits/` and any `compound-design.db.packs.json`. Back up project folders separately.

| OS | Development directory | Optimized build directory |
| --- | --- | --- |
| macOS | `~/Library/Application Support/Compound Design Dev/` | `~/Library/Application Support/Compound Design/` |
| Windows | `%APPDATA%\Compound Design Dev\` | `%APPDATA%\Compound Design\` |
| Linux | `${XDG_DATA_HOME:-~/.local/share}/compound-design-dev/` | `${XDG_DATA_HOME:-~/.local/share}/compound-design/` |

See [local storage](./docs/mcp-and-agents.md#local-data-storage-and-backups) and the [Privacy status](./docs/legal/PRIVACY.md).

## Documentation

| Guide | What it covers |
| --- | --- |
| [Documentation Index](./docs/README.md) | Map of every guide, benchmark, skill reference, and legal page |
| [Installation & Packaging](./docs/installation.md) | OS prerequisites, building from source, embedded web assets, local packaging, optional website |
| [Editor Workflows](./docs/workflows.md) | Canvas, CSS/Taffy layout, components & JSX/TSX sync, Play & motion, design and HTML imports, comments, history, exports, shortcuts |
| [MCP Server & Agents](./docs/mcp-and-agents.md) | HTTP & stdio MCP setup, all nine agent configs, skill installation, tool catalog, data storage, environment variables |
| [Browser Capture](./docs/browser-capture.md) | [Compound Design Web Capture](./extensions/browser-capture/README.md) Chrome extension and `captureWebsite` MCP tool |
| [Developer & Testing Guide](./docs/development.md) | Rust + Rune workspace, crate map, rendering & compositor notes, tests, headless snapshots, Play smoke replay |
| [Figma Acceptance Checks](./docs/figma-acceptance.md) | Optional Figma corpus compatibility, geometry, and rendered-thumbnail verification |
| [Performance & Benchmarks](./docs/performance.md) | Agent design benchmarks (speed, tokens, environment) plus native Rune latency, Play, and MCP load suites |
| [Troubleshooting](./docs/troubleshooting.md) | Solutions for common build, update, MCP, agent config, Figma, capture, and export issues |
| [Attributions & Licenses](./docs/attributions.md) | MIT license and bundled third-party licenses (icons, fonts, shaders, vendored crates) |

## Repository layout

```text
apps/native/                Native Rust + Rune desktop app, workspace crates, and compound-design-mcp server
apps/site/                  Optional static website (Vite + React) and sponsorship Worker
apps/web/                   Browser relay source for local development
benchmark/                  Isolated Signal MCP agent benchmark runner (timing, tokens, review)
docs/                       User & developer documentation, README images, and legal pages
extensions/browser-capture/ Chrome extension ("Compound Design Web Capture") for importing live web pages
skills/compound-design-guide/  Bundled agent skill installed by Compound Design's Settings → Agents
```

The native desktop app (`apps/native`) does not depend on `apps/site`; the website is an optional standalone package.

## Troubleshooting

- **Missing Design / Live switch?** It appears on pages with a working interaction, such as a checkbox, a link, a scrollable list or a CSS hover state. [Check what makes a frame playable.](./docs/troubleshooting.md#i-cant-find-live-or-maximize-a-frame)
- **Port `4200` already in use:** Set `COMPOUND_DESIGN_MCP_ADDR=127.0.0.1:<port>` before starting `compound-design` or `compound-design-mcp`, then repair agent configs from **Settings → Agents**.
- **`captureWebsite` cannot find Chrome:** Install Chrome/Chromium or set `COMPOUND_DESIGN_CHROME` to the browser executable path.
- **Linux compile errors:** Ensure the X11/Wayland/Vulkan/Fontconfig/D-Bus `-dev` packages listed under [Prerequisites](#prerequisites) are installed.

See [docs/troubleshooting.md](./docs/troubleshooting.md) for full diagnostics.

## License and legal

Compound Design is released under the [MIT License](./LICENSE). Bundled third-party components, icon sets, fonts, and shaders carry their own licenses — see [docs/attributions.md](./docs/attributions.md).

Read the [privacy status](./docs/legal/PRIVACY.md) and [service status](./docs/legal/TERMS.md) for this build. The [original Sheet drafts](./docs/legal/history/sheet/README.md) are preserved separately for provenance.

## Moving a deployment between domains

For the optional hosted editor, set WEB_ORIGIN and LEGACY_WEB_ORIGIN to HTTPS origins that you control. Bind both hosts to the same web Worker. Only the editor page and shared design pages redirect. The previous host continues serving desktop connections and assets. Leave the migration variables unset for a single-domain deployment. The site has [separate migration settings](apps/site/SPONSORS.md).
