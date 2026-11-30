# PixLite client library

The `advatek-pixlite-client` distribution contains the asynchronous HTTP protocol client without a Home Assistant dependency. Its canonical source is `custom_components/advatek_pixlite/_client`; the custom integration's `api.py` reexports that client so a manual custom integration installation remains self-contained. Core uses the separately installed `advatek_pixlite_client` package instead.

Build a wheel and source distribution from the repository root with `python -m build`. For development, install it with `python -m pip install -e .`.

The integration and client source are licensed under Apache 2.0. Version 0.1.0 is a proposed client release, not an existing PyPI release. The custom-integration beta does not publish this standalone package. Keep its `Private :: Do Not Upload` classifier until a separate client-release review is complete. Core use still requires a matching public release tag, a PyPI source distribution and a transparent automated publication workflow. GitHub Actions remains disabled; this beta does not authorize enabling it or publishing to PyPI.

The library uses a caller-owned aiohttp session, serializes HTTP requests, checks API v1.9 support, authenticates with the controller's password-hash query format, and returns controller objects. It does not configure Home Assistant, install entities, or manage Home Assistant state.

`InvalidCertificate` is a `PixLiteError` subclass for failed HTTPS certificate verification. Its `reason` identifies a fixed trust, identity, purpose, validity or generic certificate error without exposing peer-controlled certificate text or credential-bearing URLs. It does not modify the caller's TLS policy or retry over HTTP.

For the Advatek certificate profile, set `use_ssl=True` and `expected_mac` to the MAC independently obtained from the controller label. This path requires a literal IPv4 address. With no expected MAC, HTTPS retains the caller's conventional CA and hostname policy. Existing entries do not silently opt in. See [HTTPS verification](https.md) for the supported profile and authenticated root provenance.

The caller-owned session must be trusted application infrastructure: no explicit or environment proxy, proxy credentials, default authentication, credential-bearing default headers, request-mutating trace callbacks or custom connector behavior that bypasses TLS/fingerprint checks. Home Assistant's normal `async_get_clientsession(hass)` satisfies this contract. The vendor path rejects `trust_env` and default authentication through public session APIs; aiohttp exposes no public getter for an explicitly configured session proxy, so that remains a caller obligation. Per-request middleware is disabled and redirects are forbidden. Do not pass sessions sourced from untrusted plugins or a user-defined transport.

The vendor path uses pyOpenSSL 26.4.x and its declared cryptography dependency for in-memory X.509 path validation, and aiohttp 3.14.5 or later in the 3.x series for public fingerprint verification. `OpenSSL.crypto` has pending deprecation in the upstream documentation. Requalify the chain constraints, pre-HTTP pinning and cancellation tests before changing either dependency range; replacing path validation with individual signature checks is insufficient.

## Read-only use

The following example describes the proposed standalone package API. It requires installing a separately built client distribution; the custom beta does not make this import available system-wide. Substitute a controller address and independently obtained label MAC. Keep credentials outside source control.

```python
import asyncio
import os

import aiohttp
from advatek_pixlite_client import PixLiteClient


async def main() -> None:
    async with aiohttp.ClientSession(trust_env=False) as session:
        client = PixLiteClient(
            session,
            host="192.0.2.10",
            username="oper",
            password=os.environ["PIXLITE_PASSWORD"],
            use_ssl=True,
            expected_mac=os.environ["PIXLITE_LABEL_MAC"],
        )
        await client.initialize()
        identity = client.unique_id
        await client.verify_identity(identity)
        measurements = await client.read("statistic", ["dev.temp"])
        print(measurements)


asyncio.run(main())
```

The caller owns session creation and closure. Inside Home Assistant, pass its shared `async_get_clientsession(hass)` session instead and do not close it. Initialization checks API support, product metadata and identity. Each subsequent monitoring cycle should verify the saved identity before reading its data. Separate HTTP requests cannot provide atomic identity binding; HTTPS additionally authenticates the provisioned certificate identity before each application exchange.

| API | Result and responsibility |
| --- | --- |
| `initialize()` | Validated capability dictionary; also populates `version` and `constants`. |
| `unique_id` | Normalized unicast controller MAC from validated constants. |
| `verify_identity(saved_id)` | Fresh identity read; raises if the configured address now serves another MAC. |
| `read(object_name, paths=None)` | Object dictionary. Omitted paths request the complete object. |
| `files()` | Sorted unique scene/playlist filenames, including API extensions. No media contents are read or modified. |
| `request(name, params=None)` | Low-level API operation. This can change controller output for command names; callers must apply their own operating scope and identity checks. |

## Errors and cancellation

`InvalidAuth`, `InvalidCertificate` and `UnsupportedDevice` derive from `PixLiteError`. `PixLiteError.code` is an integer for a validated controller error envelope, or `None` for a transport/protocol failure. `InvalidCertificate.reason` is a fixed UI-safe translation key. `InvalidMAC` derives from `ValueError` and rejects malformed configured identities before a request; invalid addresses also raise `ValueError` during construction. Do not log credentials or authenticated URLs when handling failures.

Requests are serialized and bounded, with no automatic command replay or redirect following. Cancellation propagates instead of converting into a retry. A caller must stop its own tasks before releasing its session; the client does not create a background poller. Certificate-path checks, leaf pinning and cancellation/cleanup behavior are covered separately by `tests/test_advatek_tls.py`; config-flow mocks do not verify those guarantees.
