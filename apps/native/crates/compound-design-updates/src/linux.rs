use std::path::{Path, PathBuf};
use std::sync::Arc;

use rune_update::config::UpdaterConfig;
use rune_update::engine::UpdateEngine;
use rune_update::hooks::DefaultHooks;
use rune_update::linux::{self, InstallKind, Linux, LinuxUpdateConfig};
use rune_update::platform::Platform;

use crate::Place;

pub(crate) const APP: &str = "compound-design";
pub(crate) const MCP: &str = "compound-design-mcp";

fn options(config: &UpdaterConfig) -> LinuxUpdateConfig {
    LinuxUpdateConfig::from_updater(config).with_package_name(APP).with_version_banner_prefix("Compound Design").with_wm_class("design.compound")
}

pub(crate) fn place(exe: &Path) -> Option<Place> {
    // The release archive's folder, in a place this person can write to. Distribution packages,
    // Flatpak and Nix update Compound Design themselves.
    let InstallKind::UnpackedInPlace { root, .. } = linux::detect_install(exe, &options(&crate::platform_config(false)))? else { return None };
    let absolute = |name| std::env::var_os(name).map(PathBuf::from).filter(|path| path.is_absolute());
    let cache = absolute("XDG_CACHE_HOME").or_else(|| Some(absolute("HOME")?.join(".cache")))?;
    Some(Place { root: Some(root), updates: cache.join("compound-design/updates") })
}

pub(crate) fn updater(exe: &Path, engine: Arc<UpdateEngine>) -> Option<Arc<dyn Platform>> {
    Some(Arc::new(Linux::with_engine(exe, options(engine.config()), engine, Arc::new(DefaultHooks))?))
}

/// Finishes an update when the updater started this process for that, and never returns then.
pub fn run_if_asked() {
    if let Some(config) = crate::config(false) {
        run_apply_if_asked(&config);
    }
}

#[doc(hidden)]
pub fn run_apply_if_asked(config: &UpdaterConfig) {
    // Rune also answers `--install-linux` here, which Compound Design does not offer.
    if std::env::args_os().nth(1).is_some_and(|arg| arg == "--apply-update") {
        linux::run_if_asked_with_config(|| None, &options(config));
    }
}
