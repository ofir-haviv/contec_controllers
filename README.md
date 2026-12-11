# Contec Controllers
This is a custom Home Assistant integration for Contec Modbus controllers. Version 1.2.0 requires Home Assistant 2025.10 or later and the `ContecControllers` 1.0.12 Python package.

## Migrate relays to switches

Version 1.2.0 provides a switch entity for every relay. Existing light entities keep their IDs and continue to work alongside the switches. Both entities show the state of the same physical relay. New installations start with switches.

Update each dashboard, automation, or scene to use the switch entity. Replace domain-specific actions such as `light.turn_on` with the corresponding switch action. During the overlap, target one entity per physical relay, especially when using Toggle.

After migrating a channel, go to **Settings → Devices & services → Contec Controllers → Configure** and clear it under **Keep light entities for**. The channel label is the controller unit and channel number, so `1-3` means controller unit 1, channel 3. Home Assistant may still show its old light entity as unavailable. Selecting the channel again restores that light with its previous ID.

The integration's native light entities are temporary. For a circuit you want to keep using as a light after the migration, you can create a [Switch as X helper](https://www.home-assistant.io/integrations/switch_as_x/) backed by its switch.

The integration groups its entities by physical controller. You can assign an individual entity to the room it serves. Shutters use cover entities with position control, and wall buttons report their pressed or released state as binary sensors.

To automate on button presses, enable the button's **events** entity from the controller's entity list. It emits `pressed` and `released` when the integration observes those transitions. Very quick taps may fall between Modbus reads.
