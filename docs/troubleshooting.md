# Troubleshooting

Solutions to common build, runtime, MCP, import, and export issues in Compound Design.

## Building from source

### Missing system libraries on Linux

Compilation or linking fails with missing `xkbcommon`, `wayland`, `x11`, `vulkan`, `fontconfig`, or `dbus` symbols.

Install the required Ubuntu/Debian development headers (see [.github/actions/setup-native/action.yml](../.github/actions/setup-native/action.yml)):

```sh
sudo apt-get update && sudo apt-get install -y \
  libxkbcommon-dev libwayland-dev libx11-dev libxcursor-dev \
  libxrandr-dev libxi-dev libvulkan-dev libfontconfig1-dev \
  libdbus-1-dev build-essential
```

### Wrong Rust version or edition errors

Compound Design uses **Rust 2024** and pins toolchain `1.99.1` in [apps/native/rust-toolchain.toml](../apps/native/rust-toolchain.toml). Run Cargo commands from inside `apps/native` with [rustup](https://rustup.rs/) installed so the pinned toolchain is selected automatically.

### Missing or stale embedded browser assets

From `apps/native`, run `bash scripts/build-web.sh` before compiling the desktop app or MCP server. See the [toolchain and build steps](installation.md#running-in-development). Running the script with `--check` alone only checks types.

## In-app updates

Automatic updates are disabled until Compound Design has its own signing key and verified release channel. No experimental release is published. Rebuild from your trusted 2.0 checkout to test changes.

### Hosted editor unavailable

`web.compound-design.invalid` is an intentional placeholder. Pairing, cloud sync and public design links require a separate service that has not been provisioned. [Browser Play](workflows.md#native-play-and-browser-preview) uses a local server and does not require that service.

## Play and editor UI

### I can’t find Live or maximize a frame

The **Design / Live** switch appears when the current page has a working control, link, scrollable area, prototype interaction, CSS state change or animation. A disabled input, a button with no action and a transition without a state change have nothing to run.

In **Live**, click the frame to show the expand arrows above its top-right corner. In **Design**, select one interactive layer or frame. Use the arrows or press `⌘↩` (`Ctrl+Enter` on Windows and Linux) to maximize it. Press `Esc` to return.

### Browser Play says it requires `127.0.0.1`

Browser Play requires Compound Design's loopback HTTP server on `127.0.0.1`. If you overrode `COMPOUND_DESIGN_MCP_ADDR`, make sure it uses `127.0.0.1:<port>`.

## MCP server and agents

### "Compound Design's MCP server is offline" or port `4200` is already in use

Development builds use port `4201`. Optimized builds use `4200`. Check the port for your build. Another process (such as an already-running `compound-design` or standalone `compound-design-mcp`) may already be bound to that address. Compound Design's own [background server](./mcp-and-agents.md#when-compound-design-is-closed) gives the port up when the app opens.

- Check if Compound Design's server is already answering: `curl http://127.0.0.1:4200/ready` (returns `{"ready":true}`).
- To run on another port, set `COMPOUND_DESIGN_MCP_ADDR=127.0.0.1:4210` before launching `compound-design` or `compound-design-mcp`, then open **Settings → Agents** and click **Repair** next to your agent so its config points at the new URL.

### Agent setup needs attention

Open **Settings → Agents** and select the transport you want to use.

- **Stdio unavailable** means Compound Design couldn't find a usable `compound-design-mcp` beside the app. Install the complete package, move it off the disk image on macOS, and click **Check configuration**. For a source build, run `cargo build -p compound-design -p compound-design-server` from `apps/native`.
- **Use stdio** or **Use HTTP** switches that agent from the other transport. If you see `ECONNREFUSED` after quitting Compound Design, choose **Stdio**, apply it to that agent and restart the agent.
- **Repair** updates an old URL or executable path and enables a disabled entry. Restart the agent after repairing it.
- **Check config** means Compound Design left the [agent file](./mcp-and-agents.md#configuration-files) untouched. Check the syntax and the `compound-design` entry. A custom command or settings specific to the old transport, such as headers or environment variables, may require a manual edit.
- Compound Design refuses to overwrite symlinked files. Update the symlink's target file manually.

### Agent is connected but doesn't follow Compound Design design workflows

Connecting the MCP server and installing the skill are separate steps. Click **Install skill** in **Settings → Agents**, then start a fresh agent session so it picks up `compound-design-guide`.

### HTTP server refuses an in-memory database

Standalone HTTP workers require a real SQLite file on disk. Point `COMPOUND_DESIGN_DATA_DIR` at a writable directory or `COMPOUND_DESIGN_SQLITE_PATH` at a writable database file, or pass `--stdio` for stdio mode.

## Imports and browser capture

### An older design exceeds 128 nested elements

Compound Design won't render a tree deeper than 128 elements, counting frames, page elements and expanded components. It leaves the stored design unchanged. Back up the [library and assets](mcp-and-agents.md#local-data-storage-and-backups) before repairing it.

1. Call `context` with `{"op":"listDesigns"}`. Omit `name` to skip the outline that failed. Use the matching entry's `id` as `designId`. Call `inspect` with `op:"getWebDocument"`, `designId`, and `fields:["roots","nodes"]` to read the flat `parentId` links and revision without rendering.
2. Call `edit` with `op:"applyWebTransaction"`, `designId`, that `expectedRevision`, `dryRun:true` and a `transaction`. Include only `node.move` operations, for example `{"type":"node.move","id":"deep-section","parentId":"frame","order":2}`. Use actual IDs and move enough subtrees to bring every branch within the limit in one transaction.
3. When `valid` and `fresh` are both true, repeat the same transaction without `dryRun`. Reopen the design and check its layout. Moving a subtree can change inherited styles and positioning.

For a project whose files can't be imported, correct the `parentId` links in the affected `designs/<name>/frames/*.json` file in Git, keeping each layer under its frame, then reopen the project.

### `captureWebsite` can't start Chrome or find `DevToolsActivePort`

Install Google Chrome or Chromium, or export `COMPOUND_DESIGN_CHROME=/path/to/chrome` before launching Compound Design or `compound-design-mcp`.

On Linux, Snap Chromium uses a private `/tmp`. Compound Design creates its disposable profile under `~/snap/chromium/common` for the Snap launcher and Ubuntu's `chromium-browser` wrapper. If the startup error mentions AppArmor, access denied or a missing `DevToolsActivePort`, try `COMPOUND_DESIGN_CHROME=/usr/bin/google-chrome-stable` with a non-Snap installation. Keep the browser sandbox enabled. The extension can also capture an already-open tab without launching another browser.

### The Chrome extension connects but Compound Design refuses the capture

Use the [extension from the same checkout](../extensions/browser-capture/README.md). Build it and load its `dist` folder. Keep the extension manifest key unchanged. Check `/ready` on your 2.0 server and reload the extension in Chrome after each rebuild.

### Chrome cannot load the extension because of `_metadata`

Chrome reserves names starting with `_`. Use the clean `dist` directory generated by `npm run build` in `extensions/browser-capture`. Avoid extracted copies of an installed extension.

### The Chrome extension reminder disappeared

See the [local capture guide](./browser-capture.md#capture-a-browser-tab-chrome-extension). This build has no store listing.

### Figma clipboard paste is missing image fills

Figma's clipboard payload does not always include embedded image fill bytes. Export a local `.fig` file from Figma and drop it onto Compound Design, or use **File → Import Figma Link…** with a Figma personal access token (`file_content:read` scope) or `FIGMA_TOKEN`.

## Assets, exports, and data isolation

### Export fails because a local image is missing

HTML and React exports embed local images and stop if an asset file is missing. If you moved or restored `compound-design.db` from a backup, make sure you also copied the adjacent `assets/` directory (which stores assets larger than 8 MiB).

### Testing or scripting without touching personal designs

Set `COMPOUND_DESIGN_DATA_DIR` to a temporary directory before running `compound-design` or `compound-design-mcp`:

```sh
cd apps/native
bash scripts/build-web.sh
tmp=$(mktemp -d)
COMPOUND_DESIGN_DATA_DIR="$tmp" cargo run -p compound-design
```

## Reporting a bug

Record the OS, the output of `git rev-parse --short HEAD`, any local changes, the build profile and steps to reproduce. Mark the report as a 2.0 development build so it is distinguishable from published Compound Design releases. Remove private content, tokens and personal paths before sharing logs.
