# Marketplace distribution

The distribution target is the complete custom integration, installed from a repository link. Its domain remains `advatek_pixlite` and all seven existing platforms are retained. The candidate version is `0.4.2-beta.1`; no matching release has been published. The existing manual beta remains available.

## Installable tree

`hacs.json` lives at repository root. `homeassistant: 2026.10.2` retains the tested integration minimum, while the native Marketplace itself requires HA 2026.11 or later. ZIP-release settings are unset, so the installer selects `custom_components/advatek_pixlite` from the release's source tree. Runtime code, the vendored client, translations and Advatek branding are inside that folder. Tests, the historical Core export, client packaging tools and review documents are not runtime files.

`hide_default_branch` directs HACS users toward releases. Do not rely on it as a native Marketplace access restriction. Publish only a reviewed source revision with a manifest version matching the release tag. The old beta tag cannot inherit `hacs.json` from a newer branch. Preserve its download assets and manual instructions.

The bundled artwork uses Advatek's supplied A icon and wordmark. Standard/double-resolution light/dark images are copied without changes from the reviewed branding preparation. Their original source and output hashes are recorded in [branding provenance](branding-provenance.json). Apache 2.0 does not grant trademark rights or imply Home Assistant certification.

## Compatibility

Firmware and API versions are separate: firmware 3.16.0 introduces management API v1.10. The client implements API v1.9. It checks `/ver` for an advertised v1 range containing minor 9 and uses `/v1.9/`; it rejects an incompatible range before authenticated requests. It does not derive an endpoint from the firmware number or silently retry another protocol.

Retain firmware 3.15 support and existing saved configurations. Future optional response fields can be ignored without accepting malformed required fields. Keep pinned Advatek certificate-chain validation, provisioned MAC verification before application data, per-entry identity checks and no automatic replay of output commands. New v1.10 features and the separate discovery proposal are outside this migration.

## Installer results, 14 December 2026

The [validation revision](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/commit/59573b357991b1a3874ab49be2ca2ab020c1d95b) passed all 448 Windows tests on each of HA 2026.10.2 and 2026.12.2 using version-specific test fixtures. The [manual GitHub run](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/actions/runs/49343852581) passed all ten HACS checks and hassfest validated one integration with zero invalid entries. The development workflow is unchanged on the migration branch.

HA 2026.12.2 rejected normal registration because `main` lacked `hacs.json`. With the revision selected explicitly, the native Marketplace backend downloaded all 33 integration files from GitHub. Both a clean install and replacement of the manual `0.4.1-beta.1` package survived process restarts. The upgrade preserved all seven existing HA storage files. Using two simulated controllers, we verified 63 entity IDs, device and entry identities, a custom name and a disabled entity. Failed-install rollback was tested separately with local archives.

The [4 December read-only checks](reviews/2026-12-04-marketplace-migration-verification.md) used physical A4-S and E16-S controllers on firmware 3.16.0. They did not test the installer, operating controls, optical output or endurance. The [Windows cleanup limitation](windows-cleanup.md) remains open. The private runtime correction is not bundled.

## Customer installation checks

1. Once the metadata is on `main`, use a disposable HA 2026.11 or later instance as an administrator. Accept the Marketplace warning and connect GitHub when prompted. Under **Settings > Marketplace > Add from link**, enter `https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant`. Choose **Integration** if prompted. Confirm the name, icon and description without specifying a branch or commit.
2. Before publication, run the [release-target check](#release-target-check) against the exact reviewed payload and proposed target commit. Once the matching GitHub prerelease is public, select `v0.4.2-beta.1` explicitly in the version picker and opt into pre-release updates only if wanted. Install, restart and confirm version `0.4.2-beta.1` and controller setup. Check the tagged files against the reviewed package.
3. Repeat on a backed-up copy of a manual installation. Confirm existing controllers appear once, saved IDs and preferences survive, and automations still resolve their entity references. Leave output-changing automations off.
4. Test an update between two published Marketplace versions when available. Verify legacy HACS installation and migration separately. Record each result before claiming support for that route.
5. After the ordinary registration, release and installation gates pass, use a fresh browser profile to test the [candidate My Home Assistant repository link](https://my.home-assistant.io/redirect/marketplace_repository/?owner=advatekcommunitylabs&repository=PixLite-Mk3-Home-Assistant&category=integration). The [official redirect registry](https://github.com/home-assistant/my.home-assistant.io/blob/main/redirect.json) defines this route from HA 2026.11. It opens the repository on the user's own HA instance, not an automatic installation. Confirm that it reaches the same repository and installable tag (including the GitHub connection step if needed). If it does not, retain **Add from link** as the documented path. Do not advertise an install button before the customer flow passes.

See the [Home Assistant Marketplace instructions](https://www.home-assistant.io/integrations/marketplace/) and [prerelease guidance](https://contributors.home-assistant.io/marketplace/guides/releases/).

## Release-target check

A draft release can target an earlier commit while showing the same version number. Record the actual proposed target SHA from GitHub, then compare its complete installer payload with the human-reviewed revision. Use full, locally available commit SHAs rather than mutable branch names or tags. For example, this offline check compares two known historical commits:

```sh
python script/check_marketplace_release.py --reviewed 59573b357991b1a3874ab49be2ca2ab020c1d95b --target b44d0e056b009f04e6ac550a4c3f1ec94d55f5d4 --tag v0.4.2-beta.1
```

These are example verification inputs, not publication approval. The checker compares `hacs.json` and every tracked file in the integration folder, and rejects a mismatched tag or installer payload. It accepts a different commit only when those paths are unchanged. It reads local Git objects and does not create a tag, update a draft, publish, or install anything. A pass still requires reviewing the release notes, selecting the exact approved target and checking the actual published tag. Run the standalone tests with `python -m unittest discover -s tests -p test_marketplace_release.py`.

## Distribution policy

GitHub Actions and automatic reviewers remain disabled. Default catalog submission is deferred. Its required HACS and hassfest Actions are not silently enabled for this repository-link route. Core export and PyPI publication are not prerequisites for this custom integration; the vendored client remains part of its installable tree. Historical Core tooling is retained for reference, not used as the current distribution path.

Official references, checked 4 December 2026: [custom integrations](https://contributors.home-assistant.io/marketplace/guides/integrations/), [hacs.json](https://contributors.home-assistant.io/marketplace/reference/hacs-json/), [releases](https://contributors.home-assistant.io/marketplace/guides/releases/) and [Marketplace behavior](https://contributors.home-assistant.io/marketplace/how-it-works/).

This preparation and its review are AI-generated. Human maintainers remain responsible for review and release decisions.
