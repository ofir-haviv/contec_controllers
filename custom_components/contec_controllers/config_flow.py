"""Config flow for Contec Controllers integration."""

from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

import voluptuous as vol
from ContecControllers.ContecConectivityConfiguration import (
    ContecConectivityConfiguration,
)
from ContecControllers.ControllerManager import ControllerManager
from homeassistant import config_entries
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.selector import (
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
)

from .const import (
    CONF_DEFAULT_RELAY_TYPE,
    CONF_LIGHT_CHANNELS,
    CONF_RELAY_TYPES,
    DOMAIN,
)
from .contec_tracer import ContecTracer
from .entity import channel_id, relay_type

_LOGGER = logging.getLogger("ContecControllers")

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required("controllers_ip"): str,
        vol.Required("number_of_controllers"): int,
        vol.Required("controllers_port"): int,
    }
)


async def validate_input(hass: HomeAssistant, data: dict[str, Any]) -> dict[str, Any]:
    """Validate the user input allows us to connect.
    Data has the keys from STEP_USER_DATA_SCHEMA with values provided by the user.
    """

    number_of_controllers: int = data["number_of_controllers"]
    controllers_ip: str = data["controllers_ip"]
    controllers_port: int = data["controllers_port"]
    controller_manager: ControllerManager = ControllerManager(
        ContecTracer(_LOGGER),
        ContecConectivityConfiguration(
            number_of_controllers,
            controllers_ip,
            controllers_port,
        ),
    )

    try:
        controller_manager.Init()
        if not await controller_manager.IsConnected(timedelta(seconds=7)):
            _LOGGER.warning(
                f"Failed to connect to Contec Controllers at address {controllers_ip},{controllers_port}"
            )
            raise CannotConnect
    finally:
        await controller_manager.CloseAsync()

    return {"title": "ContecControllers"}


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Contec Controllers."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> ContecOptionsFlow:
        """Open the per-channel relay settings for a configured network."""
        return ContecOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        if user_input is None:
            return self.async_show_form(
                step_id="user", data_schema=STEP_USER_DATA_SCHEMA
            )

        errors = {}

        try:
            info = await validate_input(self.hass, user_input)
        except CannotConnect:
            errors["base"] = "cannot_connect"
        except Exception:  # pylint: disable=broad-except
            _LOGGER.exception("Unexpected exception")
            errors["base"] = "unknown"
        else:
            return self.async_create_entry(
                title=info["title"],
                data={**user_input, CONF_DEFAULT_RELAY_TYPE: Platform.SWITCH},
            )

        return self.async_show_form(
            step_id="user", data_schema=STEP_USER_DATA_SCHEMA, errors=errors
        )


class ContecOptionsFlow(OptionsFlowWithReload):
    """Choose which relay channels are lighting fixtures."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self.config_entry
        manager = self.hass.data.get(DOMAIN, {}).get(entry.entry_id)
        if manager is None:
            return self.async_abort(reason="not_loaded")
        if not manager.OnOffActivations:
            return self.async_abort(reason="no_relays")

        channels = {
            channel_id(activation): activation
            for activation in sorted(
                manager.OnOffActivations,
                key=lambda activation: (
                    activation.ControllerUnit.UnitId,
                    activation.StartActivationNumber,
                ),
            )
        }
        if user_input is not None:
            lights = set(user_input[CONF_LIGHT_CHANNELS])
            relay_types = {
                **entry.options.get(CONF_RELAY_TYPES, {}),
                **{
                    channel: Platform.LIGHT if channel in lights else Platform.SWITCH
                    for channel in channels
                },
            }
            return self.async_create_entry(
                data={**entry.options, CONF_RELAY_TYPES: relay_types}
            )

        selected_lights = [
            channel
            for channel, activation in channels.items()
            if relay_type(entry, activation) == Platform.LIGHT
        ]
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_LIGHT_CHANNELS, default=selected_lights
                ): SelectSelector(
                    SelectSelectorConfig(
                        multiple=True,
                        options=[
                            SelectOptionDict(value=channel, label=channel)
                            for channel in channels
                        ],
                    )
                )
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)


class CannotConnect(HomeAssistantError):
    """Error to indicate we cannot connect."""
