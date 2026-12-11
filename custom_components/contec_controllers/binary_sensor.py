"""Contec Pusher."""

from ContecControllers.ContecPusherActivation import ContecPusherActivation
from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import ContecEntity, channel_id


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Contec Pushers."""
    controller_manager = hass.data[DOMAIN][config_entry.entry_id]
    async_add_entities(
        ContecPusher(config_entry, pusher)
        for pusher in controller_manager.PusherActivations
    )


class ContecPusher(ContecEntity, BinarySensorEntity):
    """Representation of a Contec Pusher."""

    def __init__(self, entry: ConfigEntry, activation: ContecPusherActivation) -> None:
        """Initialize an ContecPusher."""
        channel = channel_id(activation)
        super().__init__(entry, activation, channel)
        self._pusher_activation = activation
        self._attr_name = f"Contec Pusher {channel}"

    @property
    def is_on(self) -> bool:
        """Return true if pusher is on."""
        return self._pusher_activation.IsPushed

    async def async_added_to_hass(self) -> None:
        """Subscribe to changes in pusher activation."""

        @callback
        def _async_state_updated(isPushed: bool) -> None:
            self.async_write_ha_state()

        self.async_on_remove(
            self._pusher_activation.SetStateChangedCallback(_async_state_updated)
        )
