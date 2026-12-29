//! Packaged as `compound-design-mcp` next to the app binary (`Compound Design.app/Contents/MacOS/Compound Design`, or
//! `compound-design` in the Linux folder). It replaces itself with `<app> mcp <args…>`, so agents that
//! start `compound-design-mcp --stdio` talk to the same engine the app ships instead of a second copy of
//! it, and nothing is left running when the client stops the process.

#![forbid(unsafe_code)]

use std::path::PathBuf;

/// The app binary beside this one.
fn app() -> Result<PathBuf, String> {
    let me = std::env::current_exe().map_err(|e| format!("could not find this program's own path ({e})"))?;
    let dir = me.parent().ok_or("this program has no folder")?;
    ["Compound Design", "compound-design", "Compound Design.exe", "compound-design.exe"]
        .iter()
        .map(|name| dir.join(name))
        .find(|p| p.is_file())
        .ok_or_else(|| format!("no Compound Design app binary next to {}; reinstall Compound Design, or run `compound-design mcp` from the app folder", me.display()))
}

fn main() {
    let app = match app() {
        Ok(app) => app,
        Err(e) => {
            eprintln!("[compound-design-mcp] {e}");
            std::process::exit(1);
        }
    };
    let mut cmd = std::process::Command::new(&app);
    cmd.arg("mcp").args(std::env::args_os().skip(1));
    #[cfg(unix)]
    {
        use std::os::unix::process::CommandExt;
        // An update closes other running copies of Compound Design, but leaves any named `compound-design-mcp` alone.
        let e = cmd.arg0("compound-design-mcp").exec();
        eprintln!("[compound-design-mcp] could not start {} ({e})", app.display());
        std::process::exit(1);
    }
    #[cfg(not(unix))]
    match cmd.status() {
        Ok(status) => std::process::exit(status.code().unwrap_or(1)),
        Err(e) => {
            eprintln!("[compound-design-mcp] could not start {} ({e})", app.display());
            std::process::exit(1);
        }
    }
}
