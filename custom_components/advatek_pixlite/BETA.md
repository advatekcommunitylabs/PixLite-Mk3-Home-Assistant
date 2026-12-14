# PixLite Mk3 beta installation and feedback

This custom integration connects Home Assistant to Advatek PixLite Mk3 controllers. It lets Home Assistant users monitor controller health and automate pixel brightness, colour and existing Showtime playback. Advatek Assistant and SHOWTime remain the tools for commissioning controllers and creating/managing show content.

## Installation paths

Manual installation remains supported on the tested Home Assistant 2026.10.2 target. Native Marketplace starts with Home Assistant 2026.11; that does not change this integration's minimum version. Existing HACS users can retain their custom-repository installation. Do not let two installers manage the same folder.

### Marketplace repository link (next beta)

The candidate version is `0.4.2-beta.1`, not yet released or qualified for native Marketplace installation. The published `0.4.1-beta.1` tag lacks `hacs.json`; adding metadata to a newer branch does not update that tag. Use the manual beta below until a matching release and its installation checks are complete.

After that release is published:

1. Back up your HA configuration and preserve a copy of the current integration folder outside `custom_components`.
2. In Settings > Marketplace, connect GitHub and add this repository URL: `https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant`. Choose the integration type if prompted. This is a repository-link installation, not a default catalog listing.
3. Enable pre-releases for the repository and select the reviewed release named in its release notes. The complete integration is installed from that tag's `custom_components/advatek_pixlite` source tree, not an attached ZIP asset.
4. Restart HA when prompted, then use the setup steps below. For an existing installation, retain its entries instead of adding the controllers again. If the installer refuses to take ownership of an existing manual installation, stop and retain the working copy; do not remove entries to bypass the refusal.

Before HA 2026.11, HACS users can add the same URL under Custom repositories, category Integration, then select the reviewed pre-release. HACS installation and transition to native Marketplace still need separate installer verification. Manual installation remains available if either installer cannot be used.

### Manual beta installation

1. Back up your Home Assistant configuration. This beta is a custom integration, not part of Home Assistant Core.
2. Download `advatek_pixlite-0.4.1-beta.1.zip` and `SHA256SUMS-v0.4.1-beta.1.txt` from the same GitHub prerelease. Verify the ZIP SHA-256 before extraction.
3. Extract only `custom_components/advatek_pixlite` into your HA configuration directory. The resulting path is `/config/custom_components/advatek_pixlite/manifest.json`. Preserve your existing integration folder as a backup if upgrading; do not install two copies of the same domain.
4. Restart Home Assistant. Open Settings > Devices & services > Add integration > Advatek PixLite Mk3.
5. Enter the controller address, enabled Administrator or Operator user, and its existing password. Add each controller separately.
6. For Advatek HTTPS, choose HTTPS and enter the controller's Ethernet MAC from its label, independently of discovery or API output. The default port is 4443. HTTP defaults to 80. A port value of 0 clears an override and uses the selected protocol's default. Do not bypass a certificate or identity refusal.
7. The controller API address must be reachable from the Home Assistant host. For a simple local installation, use addresses in the same subnet. Discovery, IP changes and recovery are not provided by this beta.

For a future release without an attached integration ZIP, download its tagged source archive and copy only `custom_components/advatek_pixlite` from inside the archive's top-level repository folder. Keep `manifest.json`, `_client`, `translations` and `brand` together. Root `hacs.json` is installer metadata and does not go in the HA integration folder.

The tested HA target is 2026.10.2. Newer/older versions and supported Linux deployments have not been qualified by this project. Prior physical tests used A4-S/E16-S firmware 3.15.0 on Windows with a private runtime cleanup correction that is not included here. Firmware 3.15 support is retained. Firmware 3.16.0 uses management API v1.10; this client continues using `/v1.9/` only if `/ver` advertises a range containing minor 9. Separate read-only A4-S/E16-S tests on 3.16.0 passed HTTPS setup, polling, reload and unload/setup on stock Windows Python. Both advertised v1 minors 0 through 10. Operating controls, native installer behavior and endurance remain unqualified by those tests. See [verification and remaining checks](../../docs/reviews/2026-12-04-marketplace-migration-verification.md). Read the release limitations before testing.

## Controls

Selecting a scene, playlist, palette colour or picker colour can immediately change live output. The pixel light affects pixel outputs together, not individual ports. Brightness-only control preserves playback mode; colour selection switches to solid-colour playback. W/X are raw channels, not calibrated Kelvin controls. Blank does not disconnect electrical power. Existing scene/playlist files must already be on the controller; this integration does not upload media or edit commissioning settings.

Optional diagnostic sensors and raw W/X number entities can be enabled from entity settings. Existing custom entity names and registry IDs are retained when upgrading this integration. See the [full usage guide](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/blob/main/docs/usage.md) for the complete controls and automation examples.

## Roll back or remove

For an update or a change of installer, retain your integration entries, domain `advatek_pixlite` and HA configuration. Back up the entire existing integration folder outside `custom_components`, replace it with the complete reviewed version, and restart HA. Do not merge old and new files or leave another copy in `custom_components`. Entry, device and entity identities are based on the saved configuration and controller MAC, not the installer.

If an update fails, restore your preserved earlier integration folder and HA configuration backup, then restart HA. If using an installer, also restore its recorded version through its supported rollback flow. Do not remove entries as an upgrade step. To uninstall, remove entries from Settings > Devices & services to stop polling and use your installer's normal removal process. Removing this integration does not remove scene/playlist files or controller configuration.

## Report a finding

Use the GitHub issue tracker linked in the release. Include:

- Installed integration version from `manifest.json`, release tag or exact source commit, and manual/HACS/Marketplace installation route.
- HA/Python version, controller model and firmware, HTTP/HTTPS and whether one or several entries were loaded.
- Minimal steps, expected/actual behavior and relevant redacted errors.
- Whether a peer controller was affected and whether the issue concerns monitoring or an operating command.

Do not attach passwords, tokens, full configuration dumps or private network details. Visual colour observations are useful feedback, but are not calibrated optical/electrical qualification.

This guide and release review are AI-generated. Human maintainers remain responsible for review and support.
