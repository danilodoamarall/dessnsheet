# Compound Design desktop validation

All three workflows below require manual dispatch. Install them on the default branch of a repository controlled by the project owner. Check the account's runner allowance, artifact visibility and environment protections before starting. The workflows do not create releases or tags.

## Staging relay

1. Run **Validate and optionally deploy the staging relay** with **deploy** unchecked. This builds the embedded editor, exports a fresh asset directory, runs a Wrangler dry run, exercises the local Worker and pairs an isolated native client. A dry run does not reserve a hostname.
2. For a hosted test, use a Cloudflare account controlled by the project owner. Confirm its Workers subdomain and check that the name `compound-design-staging` and rate limit namespace `1002` are available for this project. The Worker serves editor assets and owns a separate SQLite Durable Object namespace. Its workers.dev URL is public. Test only with disposable content.
3. Protect the GitHub environment `relay-staging` with branch restrictions and required reviewers where available. Add `CLOUDFLARE_ACCOUNT_ID` and an account-scoped Workers deployment token as `CLOUDFLARE_API_TOKEN` there. Keep private keys and tokens out of source control and logs.
4. Only after approval, run the workflow on the default branch with **deploy** checked. Verify the URL reported by Wrangler, the account and the TLS certificate. The top-level environment and production routes remain disabled. This operation does not change the Vercel download page.
5. Set the repository variable `COMPOUND_DESIGN_RELAY_HOST` to that verified lowercase hostname without a scheme, port, credentials or path. Rebuild the desktop and MCP together. Release connections use WSS on port 443. A blank variable selects the offline edition. Loopback is available only in debug builds compiled with `COMPOUND_DESIGN_LOCAL_RELAY=1`.
6. In the new build, open Pair and enter the code on the verified site. Confirm the expected library, an edit and reconnection. Remove the browser in the desktop app and reload the page. It must request a new code. Test synchronization with a disposable project before allowing private content.

Each configured hostname gets a separate default library directory beside the offline database. Existing projects, browser authorizations and sharing secrets are never automatically migrated. Explicit `COMPOUND_DESIGN_DATA_DIR` and `COMPOUND_DESIGN_SQLITE_PATH` overrides take precedence. Give each test a fresh location and never point these overrides at an existing library.

To roll back, revoke test browsers while connected, clear the host variable and rebuild, or return to the previous offline binary. A previously distributed binary keeps its compiled host. Disable the staging Worker through the owning account if necessary. Preserve the Durable Object namespace until any queued test changes have been reviewed. No DNS, database or credential deletion is required.

## Platform tests

**Validate macOS and Linux packages** has separate test and packaging jobs for Apple Silicon, Intel Macs and Linux x64. Test jobs run the entire Rust workspace with no extra exclusions. Package jobs build the release profile, install from a mounted DMG or extracted archive and require a visible window. They check the version, HTTP readiness, stdio and HTTP MCP, an HTML edit, a 640 by 360 PNG and persistence after reopening. A successful package job cannot compensate for a failing test job. Artifacts are retained for three days.

Run `python3 apps/native/scripts/check-macos-resources.py` with Python 3.11+, PyYAML and Bash for a portable inspection of the macOS packaging inputs. This cannot establish that a Mach-O binary runs or passes Gatekeeper.

On a native host, run `python3 scripts/validate-platform.py PATH_TO_EXTRACTED_APP 2.0.0 PATH_TO_ARCHIVE` from `apps/native`. Use an isolated graphical session with X11 and xdotool on Linux, or a logged-in WindowServer session on macOS. The default expects a stable binary. Only a development build should be checked with `--profile dev`. The script writes a report and a PNG beside the archive.

## Signing and distribution

Use **Sign desktop packages** with the [owner's signing identities](../apps/native/scripts/sign-desktop.md) for the reviewed commit. Check the publisher, timestamp, notarization and downloaded contents. A self-signed test certificate does not establish publisher trust. Do not install one in the operating system trust store.

The existing tag-based Release workflow independently rebuilds packages. It does not promote the signed artifacts or prove that public distribution is ready. Keep tags and public downloads unchanged until this handoff has been verified. The updater also requires its own public key, private signing material and verified release channel. Never reuse a platform signing credential as the updater key.
