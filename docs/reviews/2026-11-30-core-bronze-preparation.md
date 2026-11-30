# Core Bronze preparation, 30 November 2026

Fully AI-generated implementation and review. Sam's existing Home Assistant use and verification remain the project's user evidence. The human owner confirmed runtime and human ownership are satisfactory for this preparation. This work makes no new hardware or supported-runtime qualification claim.

Base: public beta/main `c97081a484cc77b0b52c6ba664f7dbda877b7e36`. Work is isolated on `codex/ha-core-bronze-preparation-20261130`.

## Changes

- Align the sensor-only Core port schema with its documented `0 = protocol default` behavior and persist `None` for that selection.
- Classify certificate and unsupported-device failures during initial setup as permanent errors rather than transport retries. Authentication retains HA's authentication-failure path.
- Complete the exported config-flow tests, including every surfaced error followed by recovery, unique IDs, duplicate entries, product-name fallback and port handling. Fix the client mock's missing asynchronous identity method.
- Add setup, identity/polling and paired-entry failure/unload isolation tests. The recovery test checks the integration's retryable state and successful user reload; it does not attempt to qualify HA's internal retry timer.
- Retain export tests and fixtures, bind source hashes, reject non-loopback sockets and deletion during tests, and measure exported-candidate coverage. The test runner contains no private Python runtime patch.
- Supply proposed upstream user documentation and expand functional client docstrings, API/error/session documentation and the Core architecture/evidence guide. The exporter keeps user documentation separate from the Core source tree.

## Verification

Final retained Windows run `ha-core-bronze-check-20261130-06` passed **40 tests**, zero failures, errors or skips. It used the existing Python 3.14.2 and actual HA 2026.10.2 registries, flows, coordinator and entities, with controller methods mocked. `config_flow.py` and `coordinator.py` each have 100% measured statement and branch coverage. The config-flow coverage and source-before/after hash checks are enforced by the runner. JUnit, coverage, source hashes, exported source and all fixtures are retained privately outside this repository. This custom-loader/Windows-fixture result is not a native Core suite, hassfest or current Core-dev compatibility result.

Ruff checks and formatting pass for Core/export/test code. The client docstring additions pass focused E/F lint with the existing E501 exclusion. Whitespace validation passes. Existing warnings remain visible: HA custom-integration warnings, aiohttp application-key/inheritance warnings, optional compression acceleration and upstream asyncio deprecations. No warning filter or global monkeypatch was added.

Attempts 01 through 04 remain retained. Each passed the config-flow cases but failed the pre-existing timer-driven setup-retry test in the minimal Windows fixture. Initial fixture clock ordering also produced an HTTP auto-revert task error. Starting the HA runtime did not fully reproduce the official plugin's timer/task orchestration. The final test uses public entry reload after asserting `SETUP_RETRY`, testing the integration's own recovery contract. Attempt 05 passed 39 tests. Attempt 06 adds the explicit paired-entry isolation case and passes 40 tests; these are successive runs, not 79 distinct cases.

No physical device, ADAR, desktop, Linux, WSL, VM, container, GitHub Actions or paid CI was used. No files were deleted. No public release or upstream contribution is made by this document.

## Remaining submission work

- Dependency transparency: separately review and publish the client with a matching public tag, source distribution and automatic publication. The `Private :: Do Not Upload` block remains. Enabling publication automation requires a new human decision because GitHub automation is currently prohibited.
- Documentation: the user page is prepared locally; reconcile its release metadata and link the separate documentation contribution before marking those Bronze rules complete.
- Branding: provide approved Advatek assets in the upstream brands repository. The Community Labs banner is not a replacement product icon.
- Run the actual target Core checkout's required tests and generated-file checks in its supported environment before submission. This task does not authorize Linux execution.

The quality scale records ten source-level rules as done, five exemptions and five pending external/documentation rules. It does not claim a completed Bronze tier. The source layout, evidence and release boundary are described in `docs/core-preparation.md`.

## Follow-up: prepared evidence for the five pending requirements

Fully AI-generated follow-up, 30 November 2026. All five requirements now have concrete preparation artifacts, with formal upstream closure kept separate:

- The proposed user page includes the official Advatek link, numbered prerequisites, all six connection fields, standard setup/removal includes and removal effects. Its provisional release metadata matches Core dev's `2027.1` at the recorded source revision. The complete documentation PR template is preserved, with human checkboxes unchecked.
- Eight branding PNGs are prepared from Advatek's supplied dealer SVGs: normal/dark icons at 256/512 pixels and wordmarks at 2006 x 256 / 4012 x 512 pixels. Paths and colours are preserved, source hashes are recorded, and only the wordmark viewport is trimmed. All eight pass PNG verification, dimension, alpha, full-canvas bounds, hash and progressive-encoding checks. Normal icon/wordmark previews were visually inspected. The complete branding PR template is preserved.
- A checksum-verified Setuptools 84.2.1 source distribution was built with retained intermediate files and deletion/network/subprocess operations denied during the build. The archive's contents and metadata match the reviewed client, including Apache LICENSE/NOTICE and the private upload block. The extracted archive passes **196 HTTP/TLS tests**, loading its own client without importing HA. These are simulator/loopback results, not physical evidence. Two existing aiohttp authentication deprecation warnings remain visible.
- Package-check attempt 01 rejected equivalent dependency specifiers because the checker compared their serialized ordering. The checker now compares parsed PEP 508 requirements; the archive itself was unchanged. Attempt 02 passes. Both attempts are retained. No validation failure was suppressed.
- A fresh export passes **40 actual-HA Windows cases**, again with 100% config-flow coverage and unchanged source checks. The new export includes byte-identical documentation and all eight brand PNGs in separate destination trees. Local checks also verify that every original upstream template line and its unchecked human checklist remain present. This is not a full website build, native Core CI or upstream acceptance.

Private evidence is retained under `ha-core-requirements-20261130`, including `submission-verification.json`, source-archive SHA-256 `abcf0b3bac731b5feee04a936e8693dade1a26691d9e5df47883a8d884865604`, JUnit/logs and exported files. The existing installed interpreter and published beta runtime are unchanged. No controller traffic, Linux, deletion, CI dispatch or package publication occurred.

The remaining actions are public publication and human-reviewed upstream submissions, not missing documentation or image generation. `dependency-transparency` cannot close until a reviewed wheel and a matching tagged public CI/PyPI release exist. Release-only automation still requires an explicit exception to the current prohibition. Documentation/branding rules stay formally pending until their corresponding submissions are linked and reviewed; the submission files and human instructions are in `docs/upstream/README.md`.
