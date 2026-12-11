"""Contec relay outputs configured as switches."""

from ContecControllers.ContecOnOffActivation import ContecOnOffActivation
from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import relay_type
from .relay import ContecRelayEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Add the relays assigned to the switch domain."""
    controller_manager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        ContecSwitch(entry, activation)
        for activation in controller_manager.OnOffActivations
        if relay_type(entry, activation) == Platform.SWITCH
    )


class ContecSwitch(ContecRelayEntity, SwitchEntity):
    """A general-purpose switched output."""

    _attr_has_entity_name = True

    def __init__(self, entry: ConfigEntry, activation: ContecOnOffActivation) -> None:
        super().__init__(entry, activation)
        self._attr_name = f"Relay {activation.StartActivationNumber}"
