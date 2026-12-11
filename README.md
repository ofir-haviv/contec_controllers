# Contec Controllers
This is a custom Home Assistant integration for Contec Modbus controllers. Version 1.1.0 requires Home Assistant 2025.10 or later and the `ContecControllers` 1.0.12 Python package.

## Configure relay types

In Home Assistant, go to **Settings → Devices & services → Contec Controllers → Configure**. Select the relays wired to light fixtures. The other listed relays appear as switches. The labels use the controller unit and channel numbers, so `1-3` means controller unit 1, channel 3.

New setups start with switches. Existing setups keep their current light entity IDs until you change their type. When you change a relay from a light to a switch, update dashboards, automations, and scenes that reference the old entity ID. Home Assistant may still list the previous entity as unavailable. Switching a channel back restores its previous identity.

The integration groups its entities by physical controller. You can assign an individual entity to the room it serves. Shutters use cover entities with position control, and wall buttons report their pressed or released state as binary sensors.

To automate on button presses, enable the button's **events** entity from the controller's entity list. It emits `pressed` and `released` when the integration observes those transitions. Very quick taps may fall between Modbus reads.
