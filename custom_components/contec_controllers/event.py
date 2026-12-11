"""Optional press and release events for Contec wall buttons."""

from ContecControllers.ContecPusherActivation import ContecPusherActivation
from homeassistant.components.event import EventDeviceClass, EventEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import ContecEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    """Register optional event entities for the discovered buttons."""
    controller_manager = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        ContecButtonEvent(entry, activation)
        for activation in controller_manager.PusherActivations
    )


class ContecButtonEvent(ContecEntity, EventEntity):
    """Events derived from the observed input state transitions."""

    _attr_device_class = EventDeviceClass.BUTTON
    _attr_entity_registry_enabled_default = False
    _attr_has_entity_name = True

    def __init__(self, entry: ConfigEntry, activation: ContecPusherActivation) -> None:
        super().__init__(entry, activation)
        self._activation = activation
        self._attr_event_types = ["pressed", "released"]
        self._attr_name = f"Button {activation.StartActivationNumber} events"

    async def async_added_to_hass(self) -> None:
        """Restore the previous event and subscribe to new transitions."""
        await super().async_added_to_hass()
        self.async_on_remove(
            self._activation.SetStateChangedCallback(self._async_state_updated)
        )

    @callback
    def _async_state_updated(self, is_pressed: bool) -> None:
        if self._activation.HasState:
            self._trigger_event("pressed" if is_pressed else "released")
            self.async_write_ha_state()
