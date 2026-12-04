# Advatek PixLite Mk3 for Home Assistant

Control pixel brightness, colour and existing SHOWTime playback, and monitor your PixLite Mk3 controllers locally through Home Assistant.

**[Download the beta](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/releases/tag/v0.4.1-beta.1)** · [Installation guide](custom_components/advatek_pixlite/BETA.md) · [Community discussion](https://community.home-assistant.io/t/1034575)

![Home Assistant dashboard connected to an A4 and E16, with independent controls and live monitoring](docs/images/two-controllers.jpg)

*Example dashboard connected to real A4/E16 controllers. Development capture, 23 October 2026; layout uses standard Home Assistant cards.*

## What you can do

- **Lighting:** master brightness, RGB/RGBW colour, palette presets and transitions.
- **SHOWTime playback:** select existing scenes and playlists, with play/pause and playlist navigation.
- **Auxiliary outputs:** adjust intensity for ports configured as DMX outputs.
- **Monitoring:** temperature, voltage, current, frame rates and playback status, where supported by the controller.
- **Multiple controllers:** separate entries and controls, with Advatek-specific HTTPS support.

## Get started

1. Download the beta ZIP and follow the [installation guide](custom_components/advatek_pixlite/BETA.md), including its backup and checksum steps.
2. Restart Home Assistant, then open **Settings > Devices & services > Add integration > Advatek PixLite Mk3**.
3. Enter the controller address and credentials. Add each controller separately. For Advatek HTTPS, use port **4443** and the MAC from the controller label.

Requires **PixLite Mk3 API v1.9**. Recorded verification covers HA **2026.10.2**, A4-S/E16-S and firmware **3.15.0**. See the [release notes](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/releases/tag/v0.4.1-beta.1) for runtime requirements and verification limits.

Repository-link installation through Marketplace is being prepared for the next beta. The published `0.4.1-beta.1` remains a manual download. Firmware **3.15** and manual installation remain supported. A4/E16 read-only HTTPS and HA lifecycle checks passed on firmware **3.16.0**; installer and operating-control checks remain open. [Verification limits](docs/reviews/2026-12-04-marketplace-migration-verification.md) · [Installation paths](custom_components/advatek_pixlite/BETA.md#installation-paths).

<details>
<summary>More screenshots: colour controls and the playlist browser</summary>

<table>
<tr><th>Colour and white brightness</th><th>Existing SHOWTime playlists</th></tr>
<tr>
<td align="center"><a href="docs/images/colour-controls.jpg"><img src="docs/images/colour-controls.jpg" width="200" alt="Native Home Assistant colour picker and white brightness controls for the A4"></a></td>
<td align="center"><a href="docs/images/playlist-browser.jpg"><img src="docs/images/playlist-browser.jpg" width="460" alt="Home Assistant media browser listing playlists stored on the controller"></a></td>
</tr>
</table>

Development captures from the same connected session. [Screenshot notes](docs/images/README.md).

</details>

## Project status

**Experimental community beta.** Built by Advatek product managers and product specialists with substantial AI assistance in implementation and review. This is not an official Home Assistant integration or a release from Advatek's engineering team, and is not production-qualified.

[Full controls and automation examples](docs/usage.md) · [HTTPS details](docs/https.md) · [Contributing](CONTRIBUTING.md) · [Report an issue](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/issues) · [Apache 2.0](LICENSE)
