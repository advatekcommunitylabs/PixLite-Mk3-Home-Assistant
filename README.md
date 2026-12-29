# Advatek PixLite Mk3 for Home Assistant

Control pixel brightness, colour and existing SHOWTime playback, and monitor your PixLite Mk3 controllers locally through Home Assistant.

**Version 1.0.0**

<!-- ha-marketplace:exclude-start -->
[![Open Advatek PixLite Mk3 in your Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=advatekcommunitylabs&repository=PixLite-Mk3-Home-Assistant&category=integration)

**[Download latest release](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/releases/latest)** · [Installation guide](custom_components/advatek_pixlite/BETA.md) · [Community discussion](https://community.home-assistant.io/t/1034575)
<!-- ha-marketplace:exclude-end -->

![Independent pixel brightness and colour controls for two PixLite Mk3 controllers in Home Assistant](docs/images/home-assistant-lighting-controls.png)

*Independent brightness and colour controls for two PixLite Mk3 controllers.*

## What you can do

- **Lighting:** master brightness, RGB/RGBW colour, palette presets and transitions.
- **SHOWTime playback:** select existing scenes and playlists, with play/pause and playlist navigation.
- **Auxiliary outputs:** adjust intensity for ports configured as DMX outputs.
- **Monitoring:** temperature, voltage, current, frame rates and playback status, where supported by the controller.
- **Multiple controllers:** separate entries and controls, with Advatek-specific HTTPS support.

<!-- ha-marketplace:exclude-start -->
## Get started

1. In Home Assistant 2026.11 or later, open **Settings > Marketplace**, search for **Advatek PixLite Mk3** and select **Install**. The integration is included in the default catalogue, so you do not need to add a custom repository or connect a GitHub account.
2. Restart Home Assistant, then open **Settings > Devices & services > Add integration > Advatek PixLite Mk3** (or [add the integration](https://my.home-assistant.io/redirect/config_flow_start/?domain=advatek_pixlite)).
3. Enter the controller address and credentials. Add each controller separately. For Advatek HTTPS, use port **4443** and the MAC from the controller label.

Using HACS on Home Assistant 2026.10.2? Search for **Advatek PixLite Mk3** in HACS, or use the same badge above. For backups and manual installation, see the [installation guide](custom_components/advatek_pixlite/BETA.md).
<!-- ha-marketplace:exclude-end -->

Requires **PixLite Mk3 API v1.9** and **Home Assistant 2026.10.2** or later. Firmware 3.15 and manual installation remain supported. Read-only checks on A4-S and E16-S controllers covered HTTPS setup, polling and reload on firmware 4.0.0.

<!-- ha-marketplace:exclude-start -->
[Release notes](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/releases/latest) · [About the integration](docs/marketplace-entry.md)
<!-- ha-marketplace:exclude-end -->

## Controller monitoring

![Home Assistant monitoring for PixLite A4-S Mk3 and E16-S Mk3, showing operating mode, temperature and model-specific values](docs/images/home-assistant-controller-monitoring.png)

*Controller monitoring in Home Assistant: live operating status, temperature and model-specific sensors. Captured separately from the lighting controls above.* [Screenshot notes](docs/images/README.md).

## Project status

**Community Labs release, available in the Home Assistant Marketplace.** Built by Advatek product managers and product specialists with substantial AI assistance in implementation and review. This is not an official Home Assistant integration or a release from Advatek's engineering team, and is not production-qualified.

[Full controls and automation examples](docs/usage.md) · [HTTPS details](docs/https.md) · [Contributing](CONTRIBUTING.md) · [Report an issue](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/issues) · [Apache 2.0](LICENSE)
