"""Main Switch platform for Climate Group Helper.

Provides a master on/off switch for each climate group:
- OFF: group blocked, target_state preserved; the configured action sends OFF,
  a fixed setpoint, or nothing (release)
- ON: group restored to target_state
- Persists across restarts through the group's own `blocking_sources`
  attribute; RestoreEntity remains as a fallback
"""
from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_OFF
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN

if TYPE_CHECKING:
    from .climate import ClimateGroupHelper
    from .override import SwitchOverrideManager

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the main switch for each climate group."""
    entry_data = hass.data.get(DOMAIN, {}).get(config_entry.entry_id, {})
    group = entry_data.get("group")

    if not group:
        _LOGGER.warning("[%s] Climate group entity not found for config entry, skipping switch setup", config_entry.title)
        return
    if not group.advanced_mode:
        # Left over from Advanced Mode, it would stay behind as unavailable. Home
        # Assistant restores its ID, name and area when it is added again.
        registry = er.async_get(hass)
        if entity_id := registry.async_get_entity_id("switch", DOMAIN, f"{group.unique_id}_control_switch"):
            registry.async_remove(entity_id)
            _LOGGER.debug("[%s] Removed main switch %s (Simple Mode)", config_entry.title, entity_id)
        return

    async_add_entities([ControlSwitch(group)])


class ControlSwitch(SwitchEntity, RestoreEntity):
    """Main on/off switch for a climate group (see the module docstring)."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, group: ClimateGroupHelper) -> None:
        """Initialize the main switch."""
        self._group = group
        self._attr_icon = "mdi:power"
        self._attr_translation_key = "main_switch"
        self._attr_unique_id = f"{group.unique_id}_control_switch"

    @property
    def override_manager(self) -> SwitchOverrideManager:
        return self._group.switch_override_manager

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device info (same device as the ClimateGroupHelper)."""
        return self._group.device_info

    async def async_added_to_hass(self) -> None:
        """Restore state from previous run and register the state-push callback."""
        await super().async_added_to_hass()

        # SwitchOverrideManager pushes block changes (also external ones, e.g.
        # schedule meta-key turn_off) so is_on stays in sync in the HA state machine.
        self._group.switch_state_callback = self.async_write_ha_state
        self._group.main_switch_entity_id = self.entity_id
        # Publish the attribute now — a quiet group writes no state on its own.
        self._group.async_defer_or_update_ha_state()

        # The climate entity restores the block itself, before its startup slot.
        # This is the fallback for a group state persisted without the block —
        # it was only written on a member echo before every switch change was
        # published. Only an explicit "off" counts: a restored unavailable/unknown
        # switch state (unclean shutdown) carries no user intent.
        if "switch" in self._group.run_state.blocking_sources:
            return
        if (last := await self.async_get_last_state()) is not None:
            if last.state == STATE_OFF:
                _LOGGER.debug("[%s] Restoring control switch OFF state", self._group.entity_id)
                await self.override_manager.activate()

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Follow an in-place rename: the group publishes this entity's ID."""
        super().async_entity_id_changed(old_entity_id)
        self._group.main_switch_entity_id = self.entity_id
        self._group.async_defer_or_update_ha_state()

    async def async_will_remove_from_hass(self) -> None:
        """Deregister the state-push callback."""
        await super().async_will_remove_from_hass()
        self._group.switch_state_callback = None
        self._group.main_switch_entity_id = None

    @property
    def is_on(self) -> bool:
        """Return true if the main switch is on (switch block not active)."""
        return "switch" not in self._group.run_state.blocking_sources

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn switch ON → restore group to target_state."""
        _LOGGER.debug("[%s] Main switch turned ON — restoring group", self._group.entity_id)
        await self.override_manager.restore()
        self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn switch OFF → block the group and apply the configured action."""
        _LOGGER.debug("[%s] Main switch turned OFF — blocking group", self._group.entity_id)
        await self.override_manager.activate()
        self.async_write_ha_state()
