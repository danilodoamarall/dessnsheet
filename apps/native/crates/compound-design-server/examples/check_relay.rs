//! Disposable desktop for tools/check-relay.mjs. Its stdout is a private protocol.
use std::io::{self, BufRead, IsTerminal, Write};
use std::time::{Duration, Instant};

use compound_design_db::Db;
use compound_design_server::web::Web;
use serde_json::json;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    // Keep the same compile-time guard as web/relay.rs, before opening any socket.
    if !cfg!(debug_assertions) || option_env!("COMPOUND_DESIGN_LOCAL_RELAY") != Some("1") {
        return Err("Build the debug example with COMPOUND_DESIGN_LOCAL_RELAY=1.".into());
    }
    if io::stdin().is_terminal() || io::stdout().is_terminal() {
        return Err("Run this example through tools/check-relay.mjs.".into());
    }
    let mut commands = io::stdin().lock().lines();
    if commands.next().transpose()?.as_deref() != Some("start") {
        return Err("Missing test runner handshake.".into());
    }

    let directory = tempfile::tempdir()?;
    let path = directory.path().join("compound-design.db");
    let design = Db::open(&path)?.create("Compound Design relay check")?;
    let web = Web::hosted(&path)?;
    web.new_code()?;
    let started = Instant::now();
    let code = loop {
        if let Some((code, _)) = web.ready_code() {
            break code;
        }
        if started.elapsed() >= Duration::from_secs(20) {
            return Err("The local relay did not register the pairing code.".into());
        }
        std::thread::sleep(Duration::from_millis(50));
    };
    let mut pipe = io::stdout().lock();
    writeln!(pipe, "{}", json!({ "code": code, "id": design.id }))?;
    pipe.flush()?;

    if commands.next().transpose()?.as_deref() != Some("revoke") {
        return Err("Expected a revocation request.".into());
    }
    let browsers = web.browsers();
    let [browser] = browsers.as_slice() else {
        return Err("Expected one paired browser.".into());
    };
    if web.code().is_some() || browser.sync {
        return Err("Expected a consumed code and a live-only browser.".into());
    }
    web.remove(&browser.id)?;
    writeln!(pipe, "revoked")?;
    pipe.flush()?;
    // Keep the socket alive until the runner has checked the revoked token.
    if commands.next().transpose()?.is_some() {
        return Err("Expected the test runner to close its pipe.".into());
    }
    Ok(())
}
