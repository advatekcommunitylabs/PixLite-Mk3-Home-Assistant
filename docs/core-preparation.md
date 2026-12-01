# Home Assistant Core preparation

This repository maintains two integration surfaces. `custom_components/advatek_pixlite` is the published experimental beta with seven platforms. `core/advatek_pixlite` is the initial, sensor-only contribution candidate. Do not submit the full beta to Core. Sam's existing Home Assistant use and verification are the current user evidence; this preparation does not require a recruitment campaign.

## Source layout and ownership

| Source | Responsibility |
| --- | --- |
| `core/advatek_pixlite/config_flow.py` | Validate a connection, show fixed errors, reject duplicate MACs and save credentials and TLS settings. |
| `core/advatek_pixlite/coordinator.py` | Create one client per entry, validate identity before setup and polling, and share a 10-second monitoring snapshot. |
| `core/advatek_pixlite/__init__.py` | Load and unload the sensor platform using typed `ConfigEntry.runtime_data`. |
| `custom_components/advatek_pixlite/entity.py` | Supply stable entity/device identities and common device metadata. |
| `custom_components/advatek_pixlite/sensor.py` | Select capability-dependent sensors, convert measurement units and expose translated entity names. |
| `custom_components/advatek_pixlite/file_names.py` | Remove display-only scene and playlist extensions without changing API filenames. |
| `custom_components/advatek_pixlite/_client` | Own HTTP, response validation and Advatek TLS. This becomes the separately installed `advatek_pixlite_client` dependency. |
| `script/prepare_core.py` | Export the candidate, shared sensor files and adapted native Core tests. |
| `script/test_core_candidate.py` | Exercise an exported copy through the real HA custom loader while retaining every file and restricting tests to loopback. |
| `docs/upstream/advatek_pixlite.markdown` | Proposed user documentation for `home-assistant/home-assistant.io`. |

Source comments describe behavior and constraints. Review history, AI disclosure and release decisions belong in PRs and review documents, not runtime comments.

## Connection and lifecycle contract

Setup obtains the normal HA-owned aiohttp session. The integration never closes that shared session. Each entry owns its client and coordinator, and its sensors subscribe through `CoordinatorEntity`. Successful setup validates product/API support, reads capabilities and takes a first identity-checked snapshot before forwarding entities. Temporary transport failures use the coordinator's retry path. Invalid credentials raise `ConfigEntryAuthFailed`; unsupported devices and certificate failures during initialization raise `ConfigEntryError`. A different saved MAC blocks setup. Polling checks identity before reading measurement or playback objects and publishes errors through HA's coordinator boundary.

Advatek TLS is unchanged by the Core preparation: full pinned-root validation, certificate restrictions, provisioned MAC before HTTP, leaf fingerprint verification, bounded requests, no redirects, no HTTP fallback and no write replay. See [the client contract](client.md) and [HTTPS details](https.md). An HTTP MAC check detects address reuse; it is not authentication or an atomic binding across separate reads.

The monitoring coordinator reads constants for identity, selected `statistic` fields and `status`. It does not enumerate or read file contents, send operating commands or access ADAR. Capability counts determine entity creation. Missing measurements remain unknown; failed snapshots become unavailable. The shared sensor code does not give the Core export the beta's control platforms.

## Bronze evidence

`core/advatek_pixlite/quality_scale.yaml` records source-level completion and exemptions. A `done` entry is not an upstream acceptance claim. Config-flow coverage is measured on the exported copy with actual HA interfaces and a mocked client boundary, including recovery after every displayed error and entry unique-ID assertions. Keep the final Core checkout checks separate from this local evidence.

| Rule group | Evidence or remaining action |
| --- | --- |
| Polling, common modules, typed runtime data | Coordinator interval, `coordinator.py`, exported `entity.py` and typed entry setup. |
| Config flow, connection-before-configure, duplicate entry prevention | `tests/components/advatek_pixlite/test_config_flow.py`, including TLS errors, invalid host/MAC, default/custom ports and duplicate identity. |
| Config-flow coverage | Retained exported-candidate `coverage.json`; require 100% statements and branches and a passing test run. |
| Connection-before-setup | `test_init.py`: temporary failure/recovery, auth, certificate, unsupported-device and replacement identity. |
| Entity identity and names | `test_sensor.py`: registry identities, translated names, diagnostics, capability filtering and preservation of user choices. |
| Entity event setup | Exempt: entities use `CoordinatorEntity` subscriptions, not custom event subscriptions. |
| Actions, conditions and triggers documentation | Exempt: the initial candidate registers none. |
| User description, installation and removal documentation | The upstream page and complete PR draft are prepared under `docs/upstream/`, including provisional release metadata, numbered prerequisites, connection fields, standard setup/removal includes and effects. Local checks cover all three rules. Formal closure awaits the human-reviewed companion contribution. |
| Brand assets | Eight PNGs, original vector sources, provenance and the complete PR draft are prepared under `branding/` and `docs/upstream/`. Normal/dark and standard/double-resolution variants meet the checked [image specifications](https://github.com/home-assistant/brands#image-specification). Formal closure awaits the upstream branding contribution. |
| Dependency transparency | A retained source distribution passes 196 protocol/TLS cases from the extracted archive. The release handoff and remaining public CI/PyPI/wheel requirements are in [client publication](client-release.md). The upload block remains; local artifacts do not close this rule. |

## Client release boundary

The integration and client use Apache 2.0 with LICENSE and NOTICE included. `pyproject.toml` still deliberately blocks accidental PyPI upload with `Private :: Do Not Upload`. No existing package release or trusted-publisher configuration is implied.

Before Core submission, create a reviewed client release with a public source tag matching its version, a wheel and source distribution, and automatic publication from public source. Home Assistant's [library requirements](https://contributors.home-assistant.io/core/integrations/api-library/#requirements) require automatic publication. This conflicts with the project's current prohibition on GitHub automation. Resolve that decision before enabling any workflow or removing the upload block. This branch creates no new workflow and does not publish a package.

The [client release handoff](client-release.md) defines a Windows-only, release-tag-only proposal with a protected publishing environment. It remains inactive. The source archive is now built and tested independently; a real wheel, public job and PyPI readback remain required. A local source import or source archive alone does not verify an installed wheel.

## Reproduce the offline export check

From an environment containing the documented HA target and test dependencies:

```powershell
python -B script/test_core_candidate.py --windows --output C:/path/to/a/new/retained-run
```

The destination must be new. All export files, fixtures, coverage and results remain there. The Windows fixture loads real HA registries, config flows, entities and a loopback-only HTTP service; only controller methods are mocked. It uses the existing installed interpreter, with no private runtime patch or global interpreter change. The Python audit hook rejects file deletion, subprocesses, UDP and non-loopback sockets during the tests. This is not the official Core fixture environment, a physical-controller test, or a qualification of another HA/Python version.

Before a human submits upstream, run the target Core checkout's integration tests, hassfest, translations, generated requirements and hooks using its own environment. No Linux, WSL, VM, container or CI execution is authorized here. Preserve Sam's verification and human ownership separately from automated test results. The published beta is not replaced by exporting this candidate.

## Submission scope

The exporter now prepares three separate trees: a small Core sensor integration and tests, user documentation, and branding assets. The complete documentation and branding PR drafts are under `docs/upstream/`; their human checklists remain unchecked. The client must already have a verifiable release before Core submission. Retain AI disclosure and the experimental Labs stance; the human contributor must understand the code and personally answer upstream review. No Works with Home Assistant, engineering-team support, Bronze acceptance or other certification is implied.

References checked on 30 November 2026: [initial integration scope](https://contributors.home-assistant.io/core/integrations/create/), [quality rules](https://contributors.home-assistant.io/core/quality-scale/rules/), [library requirements](https://contributors.home-assistant.io/core/integrations/api-library/), [submission and AI policy](https://contributors.home-assistant.io/core/development/submitting/), and Advatek's versioned API v1.9 document dated 17 June 2026. The shared protocol reference provenance is recorded in the parent project's `references/advatek/protocols/README.md`.
