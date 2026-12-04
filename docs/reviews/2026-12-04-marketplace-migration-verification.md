# Marketplace migration verification

**Fully AI-generated implementation and review.** This is a draft distribution candidate, not an installer-qualified release. The tested implementation is commit `2516ed34a070b8270ee8148887e0d8d4090410f6`, based on main `91039eaa18f5ad3069de0a55e0f1b540a3f5a5ed`. Subsequent changes only document these results. Runtime Python files, the domain, all seven platforms and saved identities remain unchanged by the migration.

## Local checks

- 372 Windows checks passed on CPython 3.14.2 and actual HA 2026.10.2, including loopback client/TLS security, controls, config-entry lifecycle and registry persistence. Warnings remained visible.
- 13 focused checks passed from an extracted Git source archive, including metadata, translations, branding, HTTPS lifecycle and saved-entry preferences. This is source-archive/HA-loader evidence, not native Marketplace installation.
- 30 representative existing requests matched the versioned API v1.10 QA schemas. This is not exhaustive semantic or physical qualification. Private QA inputs are not included in the repository.

## Physical read-only checks, 4 December 2026

| Check | A4-S | E16-S |
| --- | --- | --- |
| Firmware | 3.16.0 | 3.16.0 |
| Advertised API | v1, minor range 0 through 10 | v1, minor range 0 through 10 |
| Implemented endpoint | `/v1.9/` | `/v1.9/` |
| Successful run, UTC | 21:46:25 to 21:46:48 | 23:29:20 to 23:29:43 |
| Logical invocations | 43 | 43 |
| Registered entities | 36 | 26 |
| Tracked TLS transports, all closed | 48 | 48 |
| HA setup, polling, reload, unload/setup | Passed | Passed |
| Stable state, full config and catalogue metadata preservation | Passed | Passed |
| Supervisor exit, owned processes stopped | 0, yes | 0, yes |

Each controller was tested separately after the previous consumer stopped. Both used full pinned Advatek certificate-path and independently provisioned MAC verification before application data over HTTPS 4443. There was no insecure fallback, automatic operating replay or integration/runtime patch. Stock Python and the installed Proactor file remained unchanged. No prohibited operations or loop errors were recorded.

The preserved state included mode/parameters, Identify, intensity factors and priorities, the full configuration response and scene/playlist catalogue metadata. Media contents were not read. No operating, configuration, media, firmware, Identify, IP or discovery writes were sent.

The first E16 attempt stopped on an incorrect test-harness assertion: it required entities in every platform domain. RGB with its auxiliary port Off correctly produces no number entity. The original integration was unchanged. The corrected harness separately checked all seven configured platforms and capability-dependent entity domains, after actual HA loopback qualification covering eight positive capability cases and four negative domain cases. The read-only guard also passed 15 cases. The failed attempt is retained; its 17 tracked transports closed, and its process stopped. The successful E16 run compared its baseline and final state with that first baseline and verified preservation across both attempts.

Raw configurations, catalogue responses, source/runtime hashes, warnings, failed attempts, supervisor records and stopped-client evidence are retained privately. The E16 was explicitly released back to its previous consumer after verification. These results do not establish simultaneous paired operation, operating controls on 3.16.0, optical/electrical output, endurance, Linux support or resolution of the Windows cleanup deployment issue. Prior firmware 3.15 evidence remains separate.

## Remaining before release

- Actual Marketplace repository-link installation on HA 2026.11 or later, initial setup, restart and update.
- Adoption of an existing manual installation, preserving entry/device/entity IDs, custom names and disabled preferences, plus failed-install rollback.
- Actual legacy HACS custom-repository installation and transition behavior.
- Any further firmware 3.16.0 operating-control or optical/electrical qualification required by the release claims, under a separately authorised physical scope.
- Human review of source and release notes, including the existing Windows runtime deployment limitation. A new reviewed release must match its tag and manifest. The old manual beta tag lacks the new installer metadata.

Installer qualification could not be completed in this environment. It has HA 2026.10.2, which predates native Marketplace; attempts to provision an official 2026.11.3 runtime remained incomplete. No installer pass is claimed. GitHub Actions and automatic reviewers remain disabled. Default catalog submission and new discovery features are deferred.
