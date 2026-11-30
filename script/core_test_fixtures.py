"""Retain fixtures for offline Windows checks using the actual Home Assistant runtime."""

import asyncio
import hashlib
import os
from pathlib import Path
from unittest.mock import patch

from aiohttp import ThreadedResolver
import pytest
import pytest_asyncio

from homeassistant import loader
from homeassistant.auth import auth_manager_from_config
from homeassistant.config_entries import ConfigEntries
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry, entity_registry as er, frame
from homeassistant.setup import async_setup_component


@pytest.fixture
def tmp_path(request: pytest.FixtureRequest) -> Path:
    """Give each test a new directory that remains available for inspection."""
    root = Path(os.environ["PIXLITE_CORE_TEST_OUTPUT"]) / "fixtures"
    path = root / hashlib.sha256(request.node.nodeid.encode()).hexdigest()[:20]
    path.mkdir(parents=True, exist_ok=False)
    return path


@pytest.fixture
def enable_custom_integrations():
    """Allow the normal loader to discover the exported custom component."""
    yield


@pytest.fixture
def entity_registry(hass: HomeAssistant):
    """Return the runtime's loaded entity registry."""
    return er.async_get(hass)


@pytest_asyncio.fixture
async def hass(tmp_path: Path, unused_tcp_port: int):
    """Start native registries and a loopback-only HTTP service, then stop them."""

    class Resolver(ThreadedResolver):
        async def real_close(self):
            """Release the resolver through Home Assistant's session cleanup."""
            await super().close()

    runtime = HomeAssistant(str(tmp_path))
    loader.async_setup(runtime)
    frame.async_setup(runtime)
    device_registry.async_setup(runtime)
    await device_registry.async_load(runtime)
    await er.async_load(runtime)
    runtime.auth = await auth_manager_from_config(
        runtime, [{"type": "homeassistant"}], []
    )
    runtime.config_entries = ConfigEntries(runtime, {})
    await runtime.config_entries.async_initialize()
    with patch(
        "homeassistant.helpers.aiohttp_client._async_make_resolver",
        side_effect=lambda hass: Resolver(),
    ):
        try:
            assert await async_setup_component(
                runtime,
                "http",
                {"http": {"server_host": "127.0.0.1", "server_port": unused_tcp_port}},
            )
            yield runtime
        finally:
            await runtime.async_stop(force=True)
            await asyncio.sleep(0)
