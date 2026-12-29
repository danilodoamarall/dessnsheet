use std::path::PathBuf;

/// The same build-time destination is used by the desktop and standalone MCP.
/// An unset or empty repository variable selects the offline edition.
pub const RELAY_HOST: Option<&str> = match option_env!("COMPOUND_DESIGN_RELAY_HOST") {
    Some(host) if !host.is_empty() => {
        assert!(valid_host(host), "COMPOUND_DESIGN_RELAY_HOST must be a lowercase DNS hostname");
        Some(host)
    }
    _ => None,
};

const fn valid_host(host: &str) -> bool {
    let bytes = host.as_bytes();
    // Reserve space for the directory prefix and avoid Windows path aliases.
    if bytes.len() > 180 || bytes.is_empty() || !bytes[bytes.len() - 1].is_ascii_lowercase() {
        return false;
    }
    let mut label = 0;
    let mut dots = 0;
    let mut i = 0;
    while i < bytes.len() {
        let b = bytes[i];
        if b == b'.' {
            if label == 0 || bytes[i - 1] == b'-' { return false; }
            label = 0;
            dots += 1;
        } else {
            if !(b.is_ascii_lowercase() || b.is_ascii_digit() || (b == b'-' && label > 0)) {
                return false;
            }
            label += 1;
            if label > 63 { return false; }
        }
        i += 1;
    }
    dots > 0 && label >= 2
}

/// Switching providers must not silently reconnect private libraries or forward
/// pairing secrets to a new service. Explicit library overrides are caller-owned.
pub(super) fn scoped_path(path: PathBuf, host: Option<&str>) -> PathBuf {
    match host {
        Some(host) => path.with_file_name(format!("relay-{host}")).join("compound-design.db"),
        None => path,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn accepts_dns_names_only() {
        assert!(valid_host("compound-design-staging.example.workers.dev"));
        for bad in ["", "localhost", "127.0.0.1", "::1", "https://a.dev", "a.dev:443",
                    "a.dev/path", "a.dev\\x", "x@a.dev", "a.dev\r\nX", ".a.dev", "a..dev",
                    "a.dev.", "a-.dev", "-a.dev", "A.dev", "_a.dev", "a.dev?x"] {
            assert!(!valid_host(bad), "{bad:?}");
        }
        assert!(!valid_host(&format!("{}.dev", "x".repeat(64))));
    }

    #[test]
    fn default_libraries_are_isolated_by_service() {
        let original = PathBuf::from("data").join("compound-design.db");
        assert_eq!(scoped_path(original.clone(), None), original);
        let a = scoped_path(original.clone(), Some("a.example"));
        let b = scoped_path(original.clone(), Some("b.example"));
        assert_ne!(a.parent(), original.parent());
        assert_ne!(a.parent(), b.parent());
        assert_eq!(a.file_name(), original.file_name());
    }
}
