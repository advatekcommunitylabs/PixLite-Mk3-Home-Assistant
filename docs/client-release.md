# Client publication handoff

`advatek-pixlite-client` 0.1.0 remains an unpublished proposal. This preparation keeps `Private :: Do Not Upload`, repository Actions disabled and the installed Python environment unchanged. No PyPI project ownership or trusted publisher is assumed.

Home Assistant requires the client to have an OSI-approved licence, a public source repository, a PyPI release including a source distribution, a matching source tag, and a public CI build/publication record. A locally built archive cannot close `dependency-transparency`.

## Prepared source distribution

`MANIFEST.in` includes the client sources, type marker, Apache LICENSE and NOTICE, client/HTTPS documentation, the independent HTTP/TLS tests and their synthetic certificate fixtures. It excludes HA-dependent tests and compiled Python files. The package's wheel configuration continues to contain only `advatek_pixlite_client`; HA is not a runtime dependency.

The local source archive was built from a retained shadow tree using checksum-verified Setuptools 84.2.1 with `sdist --keep-temp`. A Python audit hook rejected deletion, subprocesses and network connections during the build. No files or installed packages were removed or changed. The usual wheel backend removes generated metadata even with `--keep-temp`, so it was not run under the local no-deletion restriction. A release pipeline must build and test the real wheel before publishing.

Verify a source archive from this checkout with:

```powershell
python -B script/check_client_sdist.py --archive C:/path/to/advatek_pixlite_client-0.1.0.tar.gz --output C:/path/to/a/new/retained-check
```

The checker validates archive paths, source bytes, version, dependencies, Python requirement and licence metadata. It runs the archive's HTTP/TLS tests using only loopback peers, retains all fixtures and verifies that the client loaded from the extracted archive without importing Home Assistant. It does not upload anything or qualify a wheel. Install `packaging` and the protocol test dependencies in the caller's environment first.

## Proposed release-only pipeline

This is a proposal for human approval, not an enabled workflow:

1. Limit the source event to a reviewed client-release tag matching `pyproject.toml`, for example `client-v0.1.0`. Verify that the tag points to the approved source revision; reject mismatched versions and unexpected repository identities.
2. Use a Windows runner, consistent with the current prohibition on Linux execution. Pin the runner's Python and build/test tools and third-party Actions to reviewed versions or commit hashes. Ordinary pushes, pull requests and automatic reviewers have no trigger.
3. Build the wheel and source distribution from that tag in the public job. Check metadata and licences, run the protocol/TLS tests against the built distribution, and verify that no HA dependency or unrelated integration code is packaged. Retain hashes, logs and artifacts from both passing and failed runs.
4. Separate publishing from build/test. Require approval of a protected `pypi-client-release` environment by the human release owner. Give only the publishing job `id-token: write`; do not store a long-lived PyPI token.
5. Configure the PyPI pending trusted publisher for this exact owner, repository, workflow filename and environment. The proposed Windows route uses Twine 7.0.0's built-in trusted publishing (`id.detect_credential` and the PyPI OIDC token exchange), rather than PyPA's Linux-only Docker action. Give Twine no stored username/password/token and use non-interactive mode. This route has been source-reviewed, not executed or qualified; verify it in the approved job before a production release.
6. Remove `Private :: Do Not Upload` only in the human-approved client-release change. Publish the tested artifact bytes, never rebuild after approval. Read back PyPI metadata/file hashes and public source tag/job provenance before pinning the version in the Core manifest.

The existing prohibition on GitHub automation requires an explicit exception before this workflow can be added or enabled. Account setup and protected-environment approval remain human actions. Do not infer that a draft plan, a tag, or this document authorizes publication.

References checked on 30 November 2026: [HA dependency transparency](https://contributors.home-assistant.io/core/quality-scale/dependency-transparency/), [HA library requirements](https://contributors.home-assistant.io/core/integrations/api-library/), [PyPI trusted publishing](https://docs.pypi.org/trusted-publishers/using-a-publisher/), and [Twine 7.0.0 authentication source](https://github.com/pypa/twine/blob/7.0.0/twine/auth.py).
