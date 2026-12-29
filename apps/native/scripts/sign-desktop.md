# Desktop distribution signing

The manual [Sign desktop packages](../../../.github/workflows/sign-desktop.yml) workflow builds one platform from the default branch and signs only the candidate from the same run. The Windows and macOS signing jobs run on new GitHub-hosted machines. They receive no installer or arbitrary artifact URL as input.

## Before the first run

1. Protect the default branch and require review of changes to workflows, local actions, native code and packaging scripts. Create the GitHub environments `desktop-windows` and `desktop-macos`. Restrict their deployment branches to the default branch, require a trusted reviewer and prevent self-review. Configure the fields below on the matching environment. A workflow alone cannot establish those protections.
2. Use the owner's distribution identities. Never commit certificates or private keys. Leave the environment unconfigured until its owner can provide the credentials and approve the signing request. The workflow stops on a missing required field.
3. Open **Actions → Sign desktop packages → Run workflow** on the default branch. Choose `windows-x64`, `macos-arm64` or `macos-x64`. Before approving the environment, review the commit SHA, source changes and build result. Rebuild if the one-day candidate has expired.

The shared Windows and macOS build reads the optional repository variable `COMPOUND_DESIGN_RELAY_HOST`. Set it only for a relay operated by the owner.

The run retains verified outputs in GitHub Actions for three days. Anyone with access to the run's artifacts can download them. The `unsigned-do-not-distribute-*` and `web-editor` artifacts are intermediate inputs. Only use the `verified-*` artifact. This workflow has read-only repository access. It creates no tag, release, updater manifest or deployment to a download site. The existing release workflow is independent and does not consume these packages.

## Windows environment

Create a [Microsoft Artifact Signing](https://github.com/Azure/artifact-signing-action) **Public Trust** certificate profile after owner identity verification. Grant the Azure application the **Artifact Signing Certificate Profile Signer** role only for this profile. Configure [GitHub OIDC federation](https://learn.microsoft.com/en-us/azure/developer/github/connect-from-azure-openid-connect) with the issuer `https://token.actions.githubusercontent.com`, audience `api://AzureADTokenExchange` and subject `repo:OWNER/REPOSITORY:environment:desktop-windows`, replacing the repository name. If the organization customizes OIDC claims, use the exact environment-bound subject it issues.

All seven entries are GitHub environment **variables**. The signing key stays with Microsoft.

| Name | Required value |
| --- | --- |
| `AZURE_CLIENT_ID` | Client ID of the federated application |
| `AZURE_TENANT_ID` | Directory tenant ID |
| `AZURE_SUBSCRIPTION_ID` | Subscription containing the signing account |
| `SIGNING_ENDPOINT` | Regional HTTPS endpoint from the signing account, such as `https://eus.codesigning.azure.net/` |
| `SIGNING_ACCOUNT` | Artifact Signing account name |
| `SIGNING_PROFILE` | Public Trust certificate profile name |
| `WINDOWS_PUBLISHER_SUBJECT` | Exact full distinguished name of the approved publisher, including order and case as returned by `(Get-AuthenticodeSignature -LiteralPath 'known-good.exe').SignerCertificate.Subject` on a previously verified sample from the same profile. Confirm against the owner's certificate before setting it. |

The signing service processes signing requests for the application and the MCP executable. Both receive SHA-256 Authenticode signatures and SHA-256 RFC 3161 timestamps. [SignTool](https://learn.microsoft.com/en-us/windows/win32/seccrypto/signtool) must validate all signatures without warnings. The script also checks the publisher and the timestamp certificate. Only these two verified executables and the repository's license files and inventory enter `Compound-Design-windows-x64.zip`.

## macOS environment

Use an Apple Developer Program team with a valid **Developer ID Application** certificate and a team App Store Connect API key authorized for [Apple notarization](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow). Export the certificate and matching private key as a password-protected PKCS#12 file. Encode the files as single-line Base64 on the owner's trusted computer and paste the encoded values directly into GitHub environment secrets. Base64 does not encrypt a key.

| Name | Field | Required value |
| --- | --- | --- |
| `APPLE_TEAM_ID` | Variable | Ten-character Apple Developer team ID |
| `APPLE_CERTIFICATE_SHA1` | Variable | The certificate's 40 uppercase hexadecimal fingerprint characters without colons, as shown by `security find-identity -v -p codesigning`. This selects the identity. |
| `ASC_KEY_ID` | Variable | Team App Store Connect API key ID |
| `ASC_ISSUER_ID` | Variable | App Store Connect API issuer UUID |
| `APPLE_CERTIFICATE_P12_BASE64` | Secret | Base64 of the Developer ID Application `.p12` |
| `APPLE_CERTIFICATE_PASSWORD` | Secret | Password protecting that file |
| `ASC_API_KEY_BASE64` | Secret | Base64 of the matching App Store Connect `.p8` private key |

The job checks the bundle ID, version, architecture and team. It signs the MCP launcher and the app with hardened runtime and secure timestamps. It sends the signed app archive and the signed disk image to Apple's notary service. Each submission must be accepted. The job staples and validates both tickets and verifies the mounted app and Applications link with Gatekeeper checks. It uses a temporary keychain and removes the key material on exit.

The final `Compound-Design-macos-arm64.dmg` or `Compound-Design-macos-x64.dmg` uses the system disk-image layout with an Applications link. The unsigned build's ad hoc disk image is discarded. A timeout, rejection or failed verification prevents a verified artifact from being uploaded.
