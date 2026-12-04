# Marketplace distribution

The distribution target is the complete custom integration, installed from a repository link. Its domain remains `advatek_pixlite` and all seven existing platforms are retained. The candidate version is `0.4.2-beta.1`; no matching release has been published. The existing manual beta remains available.

## Installable tree

`hacs.json` lives at repository root. `homeassistant: 2026.10.2` retains the tested integration minimum, while the native Marketplace itself requires HA 2026.11 or later. ZIP-release settings are unset, so the installer selects `custom_components/advatek_pixlite` from the release's source tree. Runtime code, the vendored client, translations and Advatek branding are inside that folder. Tests, the historical Core export, client packaging tools and review documents are not runtime files.

`hide_default_branch` directs HACS users toward releases. Do not rely on it as a native Marketplace access restriction. Publish only a reviewed source revision with a manifest version matching the release tag. The old beta tag cannot inherit `hacs.json` from a newer branch. Preserve its download assets and manual instructions.

The bundled artwork uses Advatek's supplied A icon and wordmark. Standard/double-resolution light/dark images are copied without changes from the reviewed branding preparation. Their original source and output hashes are recorded in [branding provenance](branding-provenance.json). Apache 2.0 does not grant trademark rights or imply Home Assistant certification.

## Compatibility

Firmware and API versions are separate: firmware 3.16.0 introduces management API v1.10. The client implements API v1.9. It checks `/ver` for an advertised v1 range containing minor 9 and uses `/v1.9/`; it rejects an incompatible range before authenticated requests. It does not derive an endpoint from the firmware number or silently retry another protocol.

Retain firmware 3.15 support and existing saved configurations. Future optional response fields can be ignored without accepting malformed required fields. Keep pinned Advatek certificate-chain validation, provisioned MAC verification before application data, per-entry identity checks and no automatic replay of output commands. New v1.10 features and the separate discovery proposal are outside this migration.

## Release checks

Before publishing a Marketplace beta, record evidence for:

- The exact tag's metadata, source-tree payload, complete translations and brand files. The manifest version and release tag must agree.
- Native Marketplace repository-link installation on HA 2026.11 or later, initial setup, restart and update. This requires the actual installer, not just copying a folder or running the HA loader.
- An existing manual installation moving to installer management without losing saved entries, device/entity IDs, custom names or disabled-entity preferences. Test failed-install rollback separately, with preserved backups.
- The retained manual path on the supported HA target, and the HACS custom-repository path where supported. Do not infer native Marketplace or HACS success from a manual install.
- Retained firmware 3.15 regression evidence and firmware 3.16.0 behavior within the proposed release claims. Separate A4/E16 read-only HTTPS and lifecycle tests passed on 4 December 2026; [their report](reviews/2026-12-04-marketplace-migration-verification.md) records the actual API ranges and preservation. Operating-control and optical/electrical claims require separate physical evidence. No firmware update is part of this migration.
- The current Windows runtime cleanup limitation and deployment requirements in the release notes. A private test-runtime correction is not bundled with this integration.

Local loopback tests establish client and HA behavior against simulated controllers. They do not establish physical firmware compatibility, native installer behavior, Linux support, endurance or optical output. Do not mark the release qualified while those required checks remain open.

## Distribution policy

GitHub Actions and automatic reviewers remain disabled. Default catalog submission is deferred. Its required HACS and hassfest Actions are not silently enabled for this repository-link route. Core export and PyPI publication are not prerequisites for this custom integration; the vendored client remains part of its installable tree. Historical Core tooling is retained for reference, not used as the current distribution path.

Official references, checked 4 December 2026: [custom integrations](https://contributors.home-assistant.io/marketplace/guides/integrations/), [hacs.json](https://contributors.home-assistant.io/marketplace/reference/hacs-json/), [releases](https://contributors.home-assistant.io/marketplace/guides/releases/) and [Marketplace behavior](https://contributors.home-assistant.io/marketplace/how-it-works/).

This preparation and its review are AI-generated. Human maintainers remain responsible for review and release decisions.
