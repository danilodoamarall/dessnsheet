# Compound Design Documentation

These guides describe the local Compound Design 2.0 checkout. Start with the [source build](../README.md#run-from-source). No 2.0 release, automatic updater, hosted editor or public relay is available. Some historical screenshots still show Sheet.

## Guides

| Guide | Audience | Summary |
| --- | --- | --- |
| [Installation & Packaging](./installation.md) | Users & maintainers | OS prerequisites, embedded editor, local native builds, packaging status and optional website setup |
| [Editor Workflows](./workflows.md) | Designers & developers | Canvas & CSS layout, pages, frames, variables, icons, shaders, components & JSX/TSX code sync, Play & motion, Figma/HTML import, reviews, history, exports, settings, and keyboard shortcuts |
| [Project folders](./projects.md) | Everyone | Keep designs as files in `designs/` next to your code, and how files and canvas stay in sync |
| [Git & visual review](./git.md) | Designers, developers & agents | Version designs with Git, see and restore commits in History, and compare changed frames in a pull request |
| [MCP Server & Agents](./mcp-and-agents.md) | AI-assisted users & integrators | Streamable HTTP and stdio MCP server, connecting all nine supported agents, installing the design skill, overview of 19 MCP tools and 67 operations, local endpoints, data files, environment variables, and backups |
| [Browser Capture](./browser-capture.md) | Designers & agents | Using the Compound Design Web Capture Chrome extension and the MCP `captureWebsite` operation, plus fidelity limits |
| [Developer & Testing Guide](./development.md) | Contributors | Native Rust + Rune workspace architecture, crate map, rendering & compositor behavior, test suites, headless snapshot tooling, Play smoke replay, and CI release workflow |
| [Figma Acceptance Checks](./figma-acceptance.md) | Contributors | Optional external corpus checks for Figma clipboard paste, `.fig` Auto Layout geometry, and PNG thumbnail comparison |
| [Performance & Benchmarks](./performance.md) | Contributors | Agent design benchmarks (time, tokens, environment) plus native Rune latency, concurrent MCP, Play hover, and GPU shader suites |
| [Troubleshooting](./troubleshooting.md) | Everyone | Fixing build, MCP port, agent config, Figma import, browser capture, asset/export, and Play issues |

## Reference, legal, and attributions

- [Compound Design Guide Skill](../skills/compound-design-guide/SKILL.md) — The authoring, verification, and tool-workflow skill installed by **Settings → Agents → Install skill**
- [Attributions & Third-Party Licenses](./attributions.md) — Root [MIT License](../LICENSE) plus licenses for Hugeicons, Lucide, Phosphor, Paper Shaders, bundled fonts, agent logos, and vendored crates
- [Privacy status](./legal/PRIVACY.md) — Local data and optional external connections
- [Service status](./legal/TERMS.md) — Availability and licensing
- [Archived Sheet drafts](./legal/history/sheet/README.md) — Original documents and attribution
