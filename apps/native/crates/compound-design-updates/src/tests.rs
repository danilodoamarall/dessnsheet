use super::*;

#[test]
fn launch_checks_follow_the_preference_and_do_not_shorten_downloads() {
    assert!(platform_config(true).trust.ed25519_public_keys.is_empty());
    assert!(config_with_key(true, "").is_none());
    assert!(config_with_key(true, "invalid").is_none());
    let mut test_key = [7u8; 42];
    test_key[..2].copy_from_slice(b"Ed");
    let key = STANDARD.encode(test_key);
    let automatic = config_with_key(true, &key).expect("updater config");
    assert!(automatic.auto_check);
    assert!(automatic.initial_delay.is_zero());
    assert!(!config_with_key(false, &key).expect("updater config").auto_check);
    assert!(automatic.effective_manifest_timeout() < rune_update::config::DEFAULT_MANIFEST_TIMEOUT);
    assert_eq!(automatic.effective_download_timeout(), rune_update::config::DEFAULT_DOWNLOAD_TIMEOUT);
}
