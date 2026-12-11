"""Shared identity and controller device information."""

from ContecControllers.ContecActivation import ContecActivation
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import CONF_DEFAULT_RELAY_TYPE, CONF_RELAY_TYPES, DOMAIN


def channel_id(activation: ContecActivation) -> str:
    """Identify the channel within the configured controller network."""
    return f"{activation.ControllerUnit.UnitId}-{activation.StartActivationNumber}"


def keep_light_entity(entry: ConfigEntry, activation: ContecActivation) -> bool:
    """Use the saved relay types to decide which light entities to keep."""
    default_type = entry.data.get(CONF_DEFAULT_RELAY_TYPE, Platform.LIGHT)
    relay_types = entry.options.get(CONF_RELAY_TYPES, {})
    return relay_types.get(channel_id(activation), default_type) == Platform.LIGHT


class ContecEntity(Entity):
    """An entity attached to a physical Contec controller."""

    _attr_should_poll = False

    def __init__(
        self,
        entry: ConfigEntry,
        activation: ContecActivation,
        legacy_unique_id: str | None = None,
    ) -> None:
        unit = activation.ControllerUnit.UnitId
        device_key = f"{entry.entry_id}:{unit}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_key)},
            name=f"Contec Controller {unit}",
        )
        if legacy_unique_id is not None and CONF_DEFAULT_RELAY_TYPE not in entry.data:
            self._attr_unique_id = legacy_unique_id
        else:
            self._attr_unique_id = f"{entry.entry_id}:{channel_id(activation)}"
