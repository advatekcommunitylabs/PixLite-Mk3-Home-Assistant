# Prepared Home Assistant submissions

These are AI-assisted preparation files for James and Sam to review and understand. No upstream contribution has been posted. Home Assistant's [AI policy](https://contributors.home-assistant.io/start/ai-policy/) requires human ownership and review before submission, including documentation and branding. The Labs implementation remains in [draft PR #4](https://github.com/advatekcommunitylabs/PixLite-Mk3-Home-Assistant/pull/4).

## Documentation

Copy `advatek_pixlite.markdown` to `source/_integrations/advatek_pixlite.markdown` on the `next` branch of a human-owned Home Assistant documentation fork. `documentation-pr-draft.md` preserves the entire upstream template, with the proposed change filled in and human checklists left unchecked. Supply the actual Core and branding PR links after those submissions exist. Do not substitute the Labs PR for an upstream Core PR.

The provisional `ha_release` is `2027.1`, matching Core `dev` at source revision `19f41c346b7b001cb8672b91f72eea513d554c9a` when checked on 30 November 2026. This is a review target, not a promised shipping date. Confirm it again before submission and update it if the contribution targets another release.

The page covers the three documentation rules: product/brand context, setup with prerequisites and connection fields, and removal with its effects. It uses Home Assistant's standard setup/removal includes. The described scope is the initial sensor-only contribution, with the full beta's operating controls and ADAR kept separate.

## Branding

Copy `branding/core_integrations/advatek_pixlite` from this repository to the same path in a human-owned fork of `home-assistant/brands`, based on `master`. `branding-pr-draft.md` preserves the current complete upstream template. Review the actual images, confirm the Advatek artwork is appropriate for this contribution, and supply the real documentation and Core PR links. There are eight PNGs and no additional files in the domain directory; source vectors and provenance remain in Labs.

## Client

The [release handoff](../client-release.md) records the tested source distribution, the remaining wheel/publication requirements and the proposed release-only automation boundary. No PyPI project, release tag, trusted publisher, enabled workflow or public CI qualification exists by preparing this bundle. `dependency-transparency` stays pending.

## Checks and status

The source and artifacts can be prepared without contacting controllers. Local documentation and image checks are distinct from a full Home Assistant website build, brand acceptance or Core CI. A prepared submission is not an accepted upstream requirement. Keep the five formal external rules pending until the corresponding contributions and package publication actually exist; each rule's prepared evidence is linked in `quality_scale.yaml`.

Upstream template snapshots used here: documentation `953493f43359b74ba919252c7175b5376a7e82d2`, brands `2c4ef0122aa01609b6eb77953ca580cda1dd087b`. Preserve every template section and answer checkboxes honestly before opening a PR.
