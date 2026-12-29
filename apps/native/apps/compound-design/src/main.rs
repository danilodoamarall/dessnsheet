#![forbid(unsafe_code)]
// Without this, opening Compound Design.exe also opens a terminal, and closing that quits Compound Design. Commands
// that print belong to `compound-design-mcp.exe` on Windows.
#![cfg_attr(all(windows, not(debug_assertions)), windows_subsystem = "windows")]

fn main() {
    #[cfg(not(target_arch = "wasm32"))]
    compound_design::main();
}
