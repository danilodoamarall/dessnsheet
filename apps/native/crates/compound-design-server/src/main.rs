//! `compound-design-mcp`: the server on its own, for agents when the window is closed.
//! `compound-design-mcp --stdio` speaks MCP on stdin and stdout instead, for clients that start it.
//! `COMPOUND_DESIGN_MCP_ADDR` picks the address (loopback port 4200 in release, 4201 in dev).
//! The database is the one the app uses (`COMPOUND_DESIGN_DATA_DIR`, `COMPOUND_DESIGN_SQLITE_PATH`, or the OS app-data folder).
//! Packaged macOS and Linux builds run the same server as `compound-design mcp` from the app binary.

#[cfg(target_arch = "wasm32")]
fn main() {}

#[cfg(not(target_arch = "wasm32"))]
fn main() {
    std::process::exit(compound_design_server::cli_main(std::env::args().skip(1)));
}
