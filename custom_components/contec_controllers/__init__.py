"""The Contec Controllers integration."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

from ContecControllers.ContecConectivityConfiguration import (
    ContecConectivityConfiguration,
)
from ContecControllers.ControllerManager import ControllerManager
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .const import DOMAIN
from .contec_tracer import ContecTracer

PLATFORMS = [
    Platform.LIGHT,
    Platform.SWITCH,
    Platform.COVER,
    Platform.BINARY_SENSOR,
    Platform.EVENT,
]

_LOGGER = logging.getLogger("ContecControllers")


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Contec Controllers from a config entry."""
    _LOGGER.info("Setting up Contec Controller.")
    hass.data.setdefault(DOMAIN, {})

    number_of_controllers: int = entry.data["number_of_controllers"]
    controllers_ip: str = entry.data["controllers_ip"]
    controllers_port: int = entry.data["controllers_port"]
    controller_manager: ControllerManager = ControllerManager(
        ContecTracer(_LOGGER),
        ContecConectivityConfiguration(
            number_of_controllers,
            controllers_ip,
            controllers_port,
        ),
    )

    controller_manager.Init()
    try:
        if not await controller_manager.IsConnected(timedelta(seconds=7)):
            raise ConfigEntryNotReady(
                f"Failed to connect to Contec Controllers at {controllers_ip}:{controllers_port}"
            )
        _LOGGER.info(
            "Successfully connected to Contec Controllers. Starts entity discovery."
        )
        await controller_manager.DiscoverEntitiesAsync()
    except (Exception, asyncio.CancelledError):
        await controller_manager.CloseAsync()
        raise

    hass.data[DOMAIN][entry.entry_id] = controller_manager
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    _LOGGER.info("Contec Controllers are ready.")

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    _LOGGER.info("Unloading Contec Controllers.")
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        controller_manager = hass.data[DOMAIN].pop(entry.entry_id)
        await controller_manager.CloseAsync()

        _LOGGER.info("Contec Controllers unloaded.")
    return unload_ok
