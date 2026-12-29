# PixLite Mk3 installation and feedback

This custom integration connects Home Assistant to Advatek PixLite Mk3 controllers. It lets Home Assistant users monitor controller health and automate pixel brightness, colour and existing SHOWTime playback. Advatek Assistant and SHOWTime remain the tools for commissioning controllers and creating/managing show content.

## Installation paths

Manual installation remains supported on the tested Home Assistant 2026.10.2 target. Native Marketplace starts with Home Assistant 2026.11; that does not change this integration's minimum version. Existing HACS users can retain their custom-repository installation. Do not let two installers manage the same folder.

### Marketplace on Home Assistant 2026.11 or later

1. Back up Home Assistant. If upgrading, keep a copy of the entire integration folder outside `custom_components`.
2. As an administrator, open **Settings > Marketplace**, search for **Advatek PixLite Mk3** and open its listing. The integration is included in the default catalogue; a custom repository and GitHub connection are not needed.
3. Select the latest published release. This guide accompanies version `1.0.0`; if that version is not yet published, use a published version with its matching instructions.
4. Restart Home Assistant. For upgrades, keep the existing entries. If the installer refuses to take over an existing folder, keep your working installation and use the manual route.

On Home Assistant 2026.10.2 with HACS, search for **Advatek PixLite Mk3** in HACS. Existing custom-repository installations can be retained. If the repository has not appeared in your catalogue, use the manual installation route below. Migration from legacy HACS to native Marketplace still needs separate verification.

### Manual installation

1. Back up Home Assistant and your current integration folder.
2. Download **Source code (zip)** from the [GitHub releases](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/releases).
3. Inside the extracted repository, copy only `custom_components/advatek_pixlite` into your configuration directory under `custom_components`. Replace the entire folder when upgrading. Check that `/config/custom_components/advatek_pixlite/manifest.json` contains the version you downloaded (for this guide, `1.0.0`). Keep `_client`, `translations` and `brand` together with it.
4. Restart Home Assistant.

### Add a controller

1. Open **Settings > Devices & services > Add integration > Advatek PixLite Mk3**.
2. Enter the reachable controller address and existing Operator or Administrator credentials. Add each controller separately. On a simple network, use the same subnet as the Home Assistant host.
3. For Advatek HTTPS, use port **4443** and enter the Ethernet MAC from the controller label. Stop if certificate or identity verification fails. HTTP defaults to port 80. A port of 0 clears a saved override.

### Compatibility

Firmware 3.15 remains supported. The integration uses `/v1.9/` when the controller advertises that API version. Read-only HTTPS checks on A4-S and E16-S controllers covered firmware 3.16.0 and 4.0.0 in separate sessions. They covered setup, polling, reload and unload. They did not measure optical output or endurance. Earlier Windows checks on 3.15.0 used a private Python cleanup change that is not bundled here. On 29 December 2026, a fresh default Marketplace catalogue installation of v0.4.2 and restart passed on Linux with Home Assistant 2026.12.3, without connecting GitHub. This was an installation check only; controller pairing and operating controls on that instance, and updates between published Marketplace versions, remain unverified.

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
