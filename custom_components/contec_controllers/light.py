"""On/off light entities retained during the switch migration."""

from ContecControllers.ContecOnOffActivation import ContecOnOffActivation
from homeassistant.components.light import ColorMode, LightEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import channel_id, keep_light_entity
from .relay import ContecRelayEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Keep the light entities selected for the transition."""
    controller_manager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        ContecLight(entry, activation)
        for activation in controller_manager.OnOffActivations
        if keep_light_entity(entry, activation)
    )


class ContecLight(ContecRelayEntity, LightEntity):
    """A light fixture with an on/off relay."""

    _attr_color_mode = ColorMode.ONOFF

    def __init__(self, entry: ConfigEntry, activation: ContecOnOffActivation) -> None:
        legacy_unique_id = f"light_{channel_id(activation)}"
        super().__init__(entry, activation, legacy_unique_id)
        self._attr_name = f"Contec Light {legacy_unique_id}"
        self._attr_supported_color_modes = {ColorMode.ONOFF}
