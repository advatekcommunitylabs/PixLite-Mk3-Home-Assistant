"""Test entry setup, failure handling, and unloading."""

from copy import deepcopy
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.advatek_pixlite.api import (
    InvalidAuth,
    InvalidCertificate,
    PixLiteError,
    UnsupportedDevice,
)
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant


@pytest.mark.usefixtures("init_integration")
async def test_unload_and_reload(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Unload sensor listeners and reload the controller entry."""
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
    assert hass.states.get("sensor.garden_temperature").state == "unavailable"
    assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    assert mock_config_entry.state is ConfigEntryState.LOADED


@pytest.mark.parametrize(
    "error",
    [InvalidAuth("Rejected"), InvalidCertificate(64), UnsupportedDevice("Unsupported")],
)
async def test_setup_permanent_failure(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_client: MagicMock,
    error: Exception,
) -> None:
    """Do not repeatedly retry invalid credentials, certificates or unsupported hardware."""
    mock_client.initialize.side_effect = error
    mock_config_entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(mock_config_entry.entry_id)
    assert mock_config_entry.state is ConfigEntryState.SETUP_ERROR


async def test_setup_rejects_replacement(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry, mock_client: MagicMock
) -> None:
    """Do not attach a replacement controller's sensors to a saved identity."""
    mock_client.unique_id = "aabbccddee00"
    mock_config_entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(mock_config_entry.entry_id)
    assert mock_config_entry.state is ConfigEntryState.SETUP_ERROR
    mock_client.read.assert_not_awaited()


@pytest.mark.usefixtures("init_integration")
@pytest.mark.parametrize(
    "error", [InvalidAuth("Rejected"), PixLiteError("Different controller")]
)
async def test_poll_identity_failure(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_client: MagicMock,
    error: Exception,
) -> None:
    """Check identity before measurement reads and reject a failed check."""
    mock_client.read.reset_mock()
    mock_client.verify_identity.side_effect = error
    await mock_config_entry.runtime_data.async_refresh()
    assert not mock_config_entry.runtime_data.last_update_success
    mock_client.read.assert_not_awaited()


async def test_setup_temporary_failure_and_recovery(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_client: MagicMock,
) -> None:
    """Classify an offline controller as retryable and load it when reachable again."""
    mock_client.initialize.side_effect = PixLiteError("Offline")
    mock_config_entry.add_to_hass(hass)
    assert not await hass.config_entries.async_setup(mock_config_entry.entry_id)
    assert mock_config_entry.state is ConfigEntryState.SETUP_RETRY
    mock_client.initialize.side_effect = None
    assert await hass.config_entries.async_reload(mock_config_entry.entry_id)
    await hass.async_block_till_done()
    assert mock_config_entry.state is ConfigEntryState.LOADED


@pytest.mark.usefixtures("init_integration")
async def test_two_entries_remain_independent(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_client: MagicMock,
) -> None:
    """Keep a same-named peer polling when another entry fails and unloads."""
    second = deepcopy(mock_client)
    second.unique_id = "001122334466"
    second.constants["dev"]["macAddr"] = second.unique_id
    second.objects["statistic"]["dev"]["temp"]["current"] = 42
    second.initialize = AsyncMock(return_value=second.constants)
    second.verify_identity = AsyncMock()

    async def read_second(name: str, paths: list[str] | None = None) -> dict:
        """Return only the peer's own measurements."""
        return deepcopy(second.objects[name])

    second.read = AsyncMock(side_effect=read_second)
    with (
        patch(
            "custom_components.advatek_pixlite.config_flow.PixLiteClient",
            return_value=second,
        ),
        patch(
            "custom_components.advatek_pixlite.coordinator.PixLiteClient",
            return_value=second,
        ),
    ):
        result = await hass.config_entries.flow.async_init(
            "advatek_pixlite",
            context={"source": "user"},
            data={"host": "192.0.2.11", "username": "oper", "use_ssl": False},
        )
        assert result["type"] == "create_entry"
        await hass.async_block_till_done()
    peer = result["result"]
    coordinator = peer.runtime_data
    mock_client.verify_identity.side_effect = PixLiteError("Different controller")
    await mock_config_entry.runtime_data.async_refresh()
    assert not mock_config_entry.runtime_data.last_update_success
    await coordinator.async_refresh()
    assert coordinator.data["statistic"]["dev"]["temp"]["current"] == 42
    second.verify_identity.assert_awaited_with(peer.unique_id)
    assert await hass.config_entries.async_unload(mock_config_entry.entry_id)
    await coordinator.async_refresh()
    assert peer.runtime_data is coordinator
    assert coordinator.last_update_success
    mock_client.request.assert_not_awaited()
    second.request.assert_not_awaited()
    mock_client.files.assert_not_awaited()
    second.files.assert_not_awaited()
