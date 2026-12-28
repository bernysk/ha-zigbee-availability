"""Shared fixtures."""

from __future__ import annotations

from collections.abc import Generator
from unittest.mock import AsyncMock, patch

from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    MockModule,
    mock_integration,
)


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Load custom_components/ in every test."""
    return


@pytest.fixture(autouse=True, scope="session")
def mock_bluetooth_adapters() -> Generator[None]:
    """Replace the plugin's Bluetooth fixture.

    Same patches as pytest-homeassistant-custom-component, without
    ``habluetooth.util.recover_adapter``: habluetooth 10 removed that name,
    so the plugin's patch made every test fail at setup. These tests never
    use Bluetooth, so the removed patch is not needed.
    """
    from bleak_retry_connector import bleak_manager

    bleak_manager.get_global_bluez_manager_with_timeout._has_dbus_socket = False

    with (
        patch(
            "habluetooth.channels.bluez.MGMTBluetoothCtl.setup",
            AsyncMock(side_effect=OSError),
        ),
        patch("bluetooth_auto_recovery.recover_adapter"),
        patch("bluetooth_adapters.systems.platform.system", return_value="Linux"),
        patch("bluetooth_adapters.systems.linux.LinuxAdapters.refresh"),
        patch(
            "bluetooth_adapters.systems.linux.LinuxAdapters.adapters",
            {
                "hci0": {
                    "address": "00:00:00:00:00:01",
                    "hw_version": "usb:v1D6Bp0246d053F",
                    "passive_scan": False,
                    "sw_version": "homeassistant",
                    "manufacturer": "ACME",
                    "product": "Bluetooth Adapter 5.0",
                    "product_id": "aa01",
                    "vendor_id": "cc01",
                },
            },
        ),
    ):
        yield


@pytest.fixture(autouse=True)
def mock_zha(hass: HomeAssistant) -> None:
    """Replace ZHA with a stub so the real zha library is never imported."""
    mock_integration(
        hass,
        MockModule(
            "zha",
            async_setup_entry=AsyncMock(return_value=True),
            async_unload_entry=AsyncMock(return_value=True),
        ),
    )


@pytest.fixture
def zha_entry(hass: HomeAssistant) -> MockConfigEntry:
    """A ZHA config entry marked as loaded."""
    entry = MockConfigEntry(domain="zha", title="ZHA")
    entry.add_to_hass(hass)
    entry.mock_state(hass, ConfigEntryState.LOADED)
    return entry
