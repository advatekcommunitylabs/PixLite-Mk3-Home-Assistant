# Advatek PixLite Mk3

By [Advatek Community Labs](https://github.com/advatekcommunitylabs).

Control pixel brightness, colour and existing SHOWTime playback, and monitor PixLite Mk3 controllers locally through Home Assistant. Add each controller separately for independent controls and monitoring.

![Example Home Assistant dashboard connected to an A4 and E16](https://raw.githubusercontent.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/91039eaa18f5ad3069de0a55e0f1b540a3f5a5ed/docs/images/two-controllers.jpg)

Development capture from 23 October 2026. The dashboard uses standard Home Assistant cards and is an example layout, not an automatically installed dashboard.

## Features

- Pixel brightness, RGB/RGBW colour, palette presets and transitions.
- Select existing scenes and playlists, with play/pause and playlist navigation.
- Auxiliary intensity controls for ports configured as DMX outputs.
- Controller temperature, voltage, current, frame rates and playback status, where supported.
- Separate controller entries and Advatek-specific HTTPS identity verification.

For Home Assistant users connecting existing PixLite installations to automations and dashboards. Advatek Assistant remains the controller commissioning software; SHOWTime creates and manages show content. The integration uses content already stored on the controller.

## Compatibility

Requires PixLite Mk3 API v1.9. Firmware 3.15 and manual installation remain supported. Separate A4-S and E16-S read-only HTTPS and lifecycle tests also passed on firmware 3.16.0 and 4.0.0. These tests do not establish optical output, endurance or all operating controls on that firmware.

We tested the integration on Home Assistant 2026.10.2 and 2026.12.2. The Marketplace installer on 2026.12.2 installed a specific development revision from GitHub and upgraded a copy of the manual beta. On 29 December 2026, a fresh v0.4.2 installation from the default public Marketplace catalogue and restart passed on Home Assistant 2026.12.3 (Linux), without a GitHub connection. This was an installation check only; controller pairing and operating controls on that instance, and updates between published versions, remain unverified.

On Home Assistant 2026.11 or later, find **Advatek PixLite Mk3** under **Settings > Marketplace** and select **Install**. The integration is included in the default catalogue; a custom repository and GitHub connection are not needed. Restart Home Assistant, then add the integration in **Settings > Devices & services**. See the [installation guide](../custom_components/advatek_pixlite/BETA.md) for manual installation on 2026.10.2 or later.

Use an experimental Home Assistant installation and back up its configuration. Colour and playback controls can immediately change connected lighting. The integration does not upload show content, change network addresses or provide recovery.

This is an experimental community integration built by Advatek product managers and product specialists with substantial AI assistance. It is not an official Home Assistant integration or an Advatek engineering-team release, and is not production-qualified.

## Help and feedback

[Installation guide](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/blob/main/custom_components/advatek_pixlite/BETA.md) · [Controls and examples](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/blob/main/docs/usage.md) · [Report an issue](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/issues) · [Community discussion](https://community.home-assistant.io/t/1034575).

Include your integration version, Home Assistant version, controller model/firmware and HTTP/HTTPS mode when reporting an issue. Do not share passwords, tokens or full configuration dumps.

Licensed under Apache 2.0.
