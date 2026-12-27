# Contributing

Keep changes focused and include tests for observable behavior. Use functional docstrings and concise comments about non-obvious code behavior. Keep review history, agent instructions and internal discussions out of runtime code.

## Current distribution target

The full custom integration in `custom_components/advatek_pixlite` is being prepared for Marketplace repository-link installation. Preserve all seven platforms, saved configurations and entity identities. Manual installation and firmware 3.15 remain supported. [Distribution details and release checks](docs/marketplace.md) describe the source-tree layout, versioning and remaining installer/firmware qualification.

GitHub Actions and automatic reviewers remain disabled. Do not enable or dispatch them. Default catalog submission is deferred. Its required Actions are a separate policy decision, not an implicit part of repository-link installation.

## Local checks

The retained test target is Home Assistant 2026.10.2 and Python 3.14.2 or later. In an isolated environment with those dependencies, pytest, pytest-asyncio, Ruff and pyOpenSSL installed:

```sh
python -m pytest tests/test_marketplace.py tests/test_api.py tests/test_controls.py tests/test_colour_contract.py tests/test_file_display.py tests/test_tls.py tests/test_advatek_tls.py -q
python -m pytest tests/test_device_runtime.py -q
ruff check tests/test_marketplace.py tests/test_api.py tests/test_device_runtime.py
```

The device-runtime tests use actual HA config entries, platforms and registries against loopback controller simulators. Their temporary config folders must remain available until asynchronous HA teardown completes. Windows checks can use a retained-path fixture override without the Linux-dependent custom-component pytest plugin. Keep warnings visible, retain failed attempts and prohibit non-loopback traffic for offline runs. Simulator results do not qualify physical controllers or the native Marketplace installer.

The separate `tests/ha` suite uses `pytest-homeassistant-custom-component`, whose plugin has platform-specific dependencies. Keep its results distinct from the direct HA runtime checks. Do not infer native Marketplace support from HA 2026.10.2, which predates that installer.

## Protocol and release changes

Use the controller's advertised API range, not its firmware version, to establish compatibility. The current client implements `/v1.9/`. Keep full pinned Advatek HTTPS certificate-path and provisioned-MAC checks before API data, per-entry isolation and no automatic replay of operating commands. Compare changed requests with the applicable versioned API reference and test both retained and new firmware before claiming physical compatibility.

Translations belong in `translations/en.json` for the custom integration. Keep `strings.json` aligned for retained tooling. Bundle branding under `brand/`; its [provenance](docs/branding-provenance.json) records original artwork and exact PNG hashes. Do not ship private QA documents.

The historical sensor-only Core export and client package tools remain in the repository. They are not the Marketplace install payload or prerequisites for this route. The [archived Core preparation guide](docs/core-contribution-archive.md) records that earlier approach. Home Assistant's [1 December 2026 announcement](https://contributors.home-assistant.io/blog/2026/12/01/new-integrations-go-to-the-marketplace/) directs new integrations to Marketplace first.

## Human review

Follow Home Assistant's [AI policy](https://contributors.home-assistant.io/start/ai-policy/). Human maintainers must review, understand and explain contributions, and own release decisions. AI assistance does not establish approval, certification or engineering-team ownership. Label AI-generated public reviews and distinguish local checks, physical evidence and release status.
