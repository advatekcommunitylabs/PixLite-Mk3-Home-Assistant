"""Test connection validation and entry identity through Home Assistant."""

from unittest.mock import MagicMock

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.advatek_pixlite.api import (
    InvalidAuth,
    InvalidCertificate,
    InvalidMAC,
    PixLiteError,
    UnsupportedDevice,
)
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType


async def test_user_flow(
    hass: HomeAssistant,
    mock_client: MagicMock,
) -> None:
    """Create a controller entry after validating its connection."""
    result = await hass.config_entries.flow.async_init(
        "advatek_pixlite", context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "host": "192.0.2.10",
            "username": "admin",
            "password": "",
            "use_ssl": False,
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Garden"
    assert result["result"].unique_id == "aabbccddeeff"
    assert result["data"]["password"] == ""
    await hass.async_block_till_done()


@pytest.mark.parametrize("port", [0, 8080])
async def test_port_selection(
    hass: HomeAssistant, mock_client: MagicMock, port: int
) -> None:
    """Persist protocol defaults and explicit connection ports without ambiguity."""
    result = await hass.config_entries.flow.async_init(
        "advatek_pixlite",
        context={"source": SOURCE_USER},
        data={
            "host": "192.0.2.10",
            "username": "admin",
            "use_ssl": False,
            "port": port,
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"]["port"] == (port or None)
    assert result["result"].unique_id == "aabbccddeeff"
    await hass.async_block_till_done()


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (InvalidAuth("Rejected"), "invalid_auth"),
        (UnsupportedDevice("Unsupported"), "unsupported_device"),
        (PixLiteError("Offline"), "cannot_connect"),
        (InvalidCertificate(20), "certificate_untrusted"),
        (InvalidCertificate(64), "certificate_identity"),
        (InvalidCertificate(26), "certificate_purpose"),
        (InvalidCertificate(10), "certificate_validity"),
        (InvalidCertificate(), "certificate_invalid"),
    ],
)
async def test_connection_error_and_recovery(
    hass: HomeAssistant,
    mock_client: MagicMock,
    error: Exception,
    expected: str,
) -> None:
    """Show controller errors and allow the same flow to recover."""
    mock_client.initialize.side_effect = error
    result = await hass.config_entries.flow.async_init(
        "advatek_pixlite", context={"source": SOURCE_USER}
    )
    data = {"host": "192.0.2.10", "username": "admin", "password": "", "use_ssl": False}
    result = await hass.config_entries.flow.async_configure(result["flow_id"], data)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": expected}
    mock_client.initialize.side_effect = None
    result = await hass.config_entries.flow.async_configure(result["flow_id"], data)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == "aabbccddeeff"
    await hass.async_block_till_done()


async def test_invalid_host_and_recovery(
    hass: HomeAssistant, mock_client: MagicMock
) -> None:
    """Reject URLs in the host field and retain a usable setup flow."""
    result = await hass.config_entries.flow.async_init(
        "advatek_pixlite", context={"source": SOURCE_USER}
    )
    data = {
        "host": "https://192.0.2.10",
        "username": "admin",
        "password": "",
        "use_ssl": False,
    }
    result = await hass.config_entries.flow.async_configure(result["flow_id"], data)
    assert result["errors"] == {"host": "invalid_host"}
    data["host"] = "192.0.2.10"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], data)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == "aabbccddeeff"
    await hass.async_block_till_done()


async def test_duplicate_controller(
    hass: HomeAssistant,
    mock_client: MagicMock,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Prevent the same MAC from becoming a second controller entry."""
    mock_config_entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        "advatek_pixlite", context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {
            "host": "192.0.2.10",
            "username": "admin",
            "password": "",
            "use_ssl": False,
        },
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"


async def test_invalid_mac_and_recovery(
    hass: HomeAssistant, mock_client: MagicMock
) -> None:
    """Reject a malformed provisioned identity and finish after correcting it."""
    from unittest.mock import patch

    data = {
        "host": "192.0.2.10",
        "username": "oper",
        "use_ssl": True,
        "expected_mac": "invalid",
    }
    with patch(
        "custom_components.advatek_pixlite.config_flow.PixLiteClient",
        side_effect=InvalidMAC("Invalid MAC"),
    ):
        result = await hass.config_entries.flow.async_init(
            "advatek_pixlite",
            context={"source": SOURCE_USER},
            data=data,
        )
    assert result["errors"] == {"expected_mac": "invalid_mac"}
    data["expected_mac"] = "AA:BB:CC:DD:EE:FF"
    result = await hass.config_entries.flow.async_configure(result["flow_id"], data)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["result"].unique_id == "aabbccddeeff"
    await hass.async_block_till_done()


async def test_product_name_fallback(
    hass: HomeAssistant, mock_client: MagicMock
) -> None:
    """Use the API product name when no nickname is configured."""
    mock_client.version = {"nickname": ""}
    result = await hass.config_entries.flow.async_init(
        "advatek_pixlite",
        context={"source": SOURCE_USER},
        data={"host": "192.0.2.10", "username": "oper", "use_ssl": False},
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "PixLite A4-S Mk3"
    assert result["result"].unique_id == "aabbccddeeff"
    await hass.async_block_till_done()
