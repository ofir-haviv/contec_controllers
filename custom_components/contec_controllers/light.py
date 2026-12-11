"""Contec relay outputs configured as on/off lights."""

from ContecControllers.ContecOnOffActivation import ContecOnOffActivation
from homeassistant.components.light import ColorMode, LightEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import channel_id, relay_type
from .relay import ContecRelayEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Add the relays assigned to the light domain."""
    controller_manager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        ContecLight(entry, activation)
        for activation in controller_manager.OnOffActivations
        if relay_type(entry, activation) == Platform.LIGHT
    )


class ContecLight(ContecRelayEntity, LightEntity):
    """A light fixture with an on/off relay."""

    _attr_color_mode = ColorMode.ONOFF

    def __init__(self, entry: ConfigEntry, activation: ContecOnOffActivation) -> None:
        legacy_unique_id = f"light_{channel_id(activation)}"
        super().__init__(entry, activation, legacy_unique_id)
        self._attr_name = f"Contec Light {legacy_unique_id}"
        self._attr_supported_color_modes = {ColorMode.ONOFF}
