# Screenshot provenance

## Native dashboard captures — 29 December 2026

These screenshots are lossless crops of two separate native Home Assistant dashboard captures connected to real PixLite A4-S Mk3 and E16-S Mk3 controllers. Both capture sessions were read-only; no controller commands or physical output tests were performed to create these screenshots. The example dashboard uses Home Assistant cards and is not installed automatically.

| File | What it shows | Source crop |
| --- | --- | --- |
| `home-assistant-lighting-controls.png` | Independent native brightness and colour controls at their displayed 100% setting | 2048 × 568 pixels, cropped from the 2560 × 1600 capture |
| `home-assistant-controller-monitoring.png` | Both operating modes and temperatures, A4 voltage and E16 playback status | 1024 × 330 pixels, cropped from the separate 1920 × 1080 capture |

Displayed values are genuine states/readings from their respective capture sessions, not fabricated or synchronised measurements. Model-specific values vary by controller; the lighting controls are not a measurement of emitted light. Crops omit unrelated interface regions without modifying displayed controls or values.

## Historical captures — 23 October 2026

These are existing browser captures from 23 October 2026, using Home Assistant 2026.10.2 connected to physical PixLite A4-S Mk3 and E16-S Mk3 controllers. The integration was development commit `d84d1715acf5b45674f03df6ef2168ce9c975c7e`. They illustrate the interface and are not a fresh run of the published beta.

| File | What it shows | Original capture |
| --- | --- | --- |
| `two-controllers.jpg` | Independent A4/E16 controls and live controller/power readings in an example dashboard | `01-two-controller-overview.jpg` |
| `colour-controls.jpg` | Native A4 colour and white-brightness controls | `07-a4-colour-controls-detail.jpg` |
| `playlist-browser.jpg` | Existing controller playlists in the HA media browser | `05-showtime-playlist-library-detail.jpg` |

The controllers were in live mode during these captures. Opening the playlist browser did not start playback, and the colour dialog does not measure emitted light. The dashboard is an example arrangement of standard HA cards; installing the integration does not automatically create that layout.

The files were copied unchanged from Advatek's retained marketing captures. They contain no Codex cursor or automation glow. Blue native Home Assistant controls remain visible. The overview is also the image already published with the beta release and forum post, SHA-256 `404562f6b957d525454d984c1ca5a56c40afe178a9c7580f412005008e951a75`.
