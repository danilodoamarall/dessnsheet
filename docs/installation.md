# Installation & Packaging

Compound Design 2.0 is a local source build. No 2.0 binaries, installer, package manager entry or update feed have been published. Downloads on the existing Compound Design site are for an earlier branch. For this build, start from the checkout that contains this guide.

## Building from source

### Prerequisites

1. **Rust toolchain:** Install [rustup](https://rustup.rs/). The workspace pins **Rust 1.99.1** (edition 2024) with `clippy` and `rustfmt` in [apps/native/rust-toolchain.toml](../apps/native/rust-toolchain.toml). Running `cargo` inside `apps/native` activates the pinned toolchain automatically.
2. **GPU driver:** Any GPU supported by `wgpu` (Metal on macOS, Vulkan or DX12 on Windows, Vulkan on Linux).
3. **Platform libraries:**
   - **macOS:** Xcode Command Line Tools (`xcode-select --install`).
   - **Windows:** Visual Studio Build Tools with the **Desktop development with C++** workload (MSVC linker and Windows SDK).
   - **Linux (Ubuntu/Debian):**
     ```sh
     sudo apt-get update && sudo apt-get install -y \
       libxkbcommon-dev libxkbcommon-x11-0 libwayland-dev libx11-dev libxcursor-dev \
       libxrandr-dev libxi-dev libvulkan-dev libfontconfig1-dev \
       libdbus-1-dev build-essential
     ```

4. **Embedded editor build.** The [build script](../apps/native/scripts/build-web.sh) requires Bash, Python 3 available as `python3`, Clang with WebAssembly support, Bun, esbuild and gzip. Use a shell where those tools, Cargo and Rustup are on PATH. On Windows, run the Bash steps in a compatible development shell with the Windows toolchain available.
5. **Generated capture code.** The local extension sources live in [extensions/browser-capture](../extensions/browser-capture/README.md). Follow that guide if its generated scripts are missing or you change the extension.

### Running in development

Run these commands from this checkout using Bash. The first two prepare the toolchain. Rebuild the embedded editor before launching the native app.

```sh
cd apps/native
rustup target add wasm32-unknown-unknown
cargo install wasm-bindgen-cli --version 0.2.130 --locked
bash scripts/build-web.sh
cargo run --locked -p compound-design
```

The `wasm-bindgen-cli` version matches [Cargo.lock](../apps/native/Cargo.lock). The script generates `app.js.gz`, `app.wasm.br` and `index.html` in `crates/compound-design-server/web/`. The native server embeds them at compile time. Rebuild after changing shared editor code. The `--check` flag alone does not create these files.

**Compound Design Dev** uses a [separate data directory](./development.md#compound-design-dev) and serves MCP at `http://127.0.0.1:4201/mcp`. For a disposable session, set `COMPOUND_DESIGN_DATA_DIR` to an empty test directory before starting the app. Use `/ready` on the same port to check the local server.

### Standalone MCP server

After generating the embedded assets, run one command at a time from `apps/native`. The first starts HTTP on port 4201. The second runs over stdio. Avoid starting another HTTP process on the same port.

```sh
cargo run --locked -p compound-design-server --bin compound-design-mcp
cargo run --locked -p compound-design-server --bin compound-design-mcp -- --stdio
```

### Optimized builds and packaging

From `apps/native`, after generating the editor, build the desktop app, server and launcher locally.

```sh
cargo build --locked --release -p compound-design -p compound-design-mcp-launcher -p compound-design-server
```

An optimized build uses port 4200 and a different library. It does not publish a release. Keep the [notices](./attributions.md) and license files with any local package. Packaging scripts live under [apps/native/scripts](../apps/native/scripts/).

## In-app updates

Automatic updates are disabled. Compound Design 2.0 needs its own signing key and a verified release channel before installation through the updater can be enabled. Rebuild from a trusted checkout to test a change. Keep a backup of your data before switching versions.

## Optional website

The [Vite website](../apps/site/README.md) and the embedded editor are separate builds. Run these commands from the checkout root with Node.js 24.

```sh
cd apps/site
npm ci
npm run check
npm test
npm run build
npm audit
```

Use `npm run dev` in that directory for a local preview. The static Vercel configuration serves `dist/`. The sponsorship Worker is optional and inactive on the static site. There is no hosted editor or public relay for this build. The intentionally reserved `web.compound-design.invalid` hostname is a placeholder.
