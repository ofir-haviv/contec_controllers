"""State and commands shared by switch and light outputs."""

from ContecControllers.ContecOnOffActivation import ContecOnOffActivation
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import callback

from .entity import ContecEntity


class ContecRelayEntity(ContecEntity):
    """A switched output backed by a Contec relay."""

    def __init__(
        self,
        entry: ConfigEntry,
        activation: ContecOnOffActivation,
        legacy_unique_id: str | None = None,
    ) -> None:
        super().__init__(entry, activation, legacy_unique_id)
        self._activation = activation

    @property
    def is_on(self) -> bool:
        """Return the last state reported by the controller."""
        return self._activation.IsOn

    async def async_added_to_hass(self) -> None:
        """Subscribe to updates from the controller."""
        self.async_on_remove(
            self._activation.SetStateChangedCallback(self._async_state_updated)
        )

    @callback
    def _async_state_updated(self, is_on: bool) -> None:
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs) -> None:
        """Turn the relay on."""
        await self._activation.SetActivationState(True)

    async def async_turn_off(self, **kwargs) -> None:
        """Turn the relay off."""
        await self._activation.SetActivationState(False)
