"""Support for Climate Group sensors."""
from __future__ import annotations

import json
import logging
from collections.abc import Callable
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, EntityCategory
from homeassistant.core import HomeAssistant, State, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.entity_registry import async_get as async_get_entity_registry
from homeassistant.helpers.event import (
    async_track_entity_registry_updated_event,
    async_track_state_change_event,
)

from .climate_keys import (
    ATTR_CURRENT_HUMIDITY,
    ATTR_CURRENT_TEMPERATURE,
)
from .const import (
    ATTR_SETTINGS_JSON,
    CONF_ADVANCED_MODE,
    CONF_EXPOSE_CONFIG,
    CONF_EXPOSE_SMART_SENSORS,
    CONF_HUMIDITY_SENSORS,
    CONF_TEMP_SENSORS,
    DOMAIN,
    IDENTITY_KEYS,
)
from .device import group_device_info, group_name

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up climate group sensors based on climate group state."""
    entity_registry = async_get_entity_registry(hass)
    climate_group_entity_id = (
        entity_registry.async_get_entity_id("climate", DOMAIN, config_entry.unique_id)
        if config_entry.unique_id else None
    )

    if not climate_group_entity_id:
        _LOGGER.warning("[%s] Climate group entity not found for config entry", config_entry.title)
        return

    # Initial entities to add
    new_entities: list[SensorEntity] = []
    advanced_mode = bool(config_entry.options.get(CONF_ADVANCED_MODE, False))

    # Handle Smart Sensors lifecycle
    if not advanced_mode or not config_entry.options.get(CONF_EXPOSE_SMART_SENSORS, False):
        # Clean up existing entities if they were previously enabled
        for sensor_type in ["temperature", "humidity"]:
            entity_id = entity_registry.async_get_entity_id("sensor", DOMAIN, f"{config_entry.unique_id}_{sensor_type}")
            if entity_id:
                entity_registry.async_remove(entity_id)
                _LOGGER.debug("[%s] Removed disabled sensor %s", config_entry.title, entity_id)
    else:
        # Create each sensor if external sensors are configured, it exists from a previous
        # run, or the group exposes that value. A previous sensor is kept because the group
        # shows no value while its members are still loading after a restart, or while all
        # of them are off with off members ignored.
        def registered(sensor_type: str) -> bool:
            return entity_registry.async_get_entity_id(
                "sensor", DOMAIN, f"{config_entry.unique_id}_{sensor_type}"
            ) is not None

        group_state = hass.states.get(climate_group_entity_id)
        has_temp = (
            bool(config_entry.options.get(CONF_TEMP_SENSORS))
            or registered("temperature")
            or group_state is None
            or group_state.attributes.get(ATTR_CURRENT_TEMPERATURE) is not None
        )
        has_humidity = (
            bool(config_entry.options.get(CONF_HUMIDITY_SENSORS))
            or registered("humidity")
            or group_state is None
            or group_state.attributes.get(ATTR_CURRENT_HUMIDITY) is not None
        )
        if has_temp:
            new_entities.append(ClimateGroupHelperTemperatureSensor(hass, config_entry, climate_group_entity_id))
        if has_humidity:
            new_entities.append(ClimateGroupHelperHumiditySensor(hass, config_entry, climate_group_entity_id))

    # Handle Configuration Sensor lifecycle
    if advanced_mode and config_entry.options.get(CONF_EXPOSE_CONFIG, False):
        new_entities.append(ClimateGroupHelperConfigurationSensor(hass, config_entry))
        _LOGGER.debug("[%s] Adding configuration sensor", config_entry.title)
    else:
        # Clean up existing entity if it was previously enabled
        entity_id = entity_registry.async_get_entity_id("sensor", DOMAIN, f"{config_entry.unique_id}_configuration")
        if entity_id:
            entity_registry.async_remove(entity_id)
            _LOGGER.debug("[%s] Removed disabled configuration sensor %s", config_entry.title, entity_id)

    if new_entities:
        async_add_entities(new_entities)


class ClimateGroupHelperBaseSensor(SensorEntity):
    """Base class for a climate group sensor."""

    _attr_has_entity_name = True

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        climate_group_entity_id: str,
    ) -> None:
        """Initialize the sensor."""
        self.hass = hass
        self.config_entry = config_entry
        self._attr_should_poll = False
        self._climate_group_entity_id = climate_group_entity_id
        self._climate_group_state: State | None = None
        self._untrack_callbacks: list[Callable[[], None]] = []

    async def async_added_to_hass(self) -> None:
        """Register callbacks."""
        await super().async_added_to_hass()

        self._climate_group_state = self.hass.states.get(self._climate_group_entity_id)
        self._track_group(self._climate_group_entity_id)
        # One cleanup for whatever is subscribed at the time — a rename swaps the
        # subscriptions, so registering one per subscription would leave stale ones.
        self.async_on_remove(self._untrack_group)

    @callback
    def _track_group(self, group_entity_id: str) -> None:
        """Follow the group's state and its registry entry under `group_entity_id`."""

        @callback
        def state_changed_listener(event: Any) -> None:
            """Handle state changes."""
            if (new_state := event.data.get("new_state")) is None:
                return
            self._climate_group_state = new_state
            self.async_write_ha_state()

        @callback
        def registry_updated_listener(event: Any) -> None:
            """Re-key the subscriptions when the group is renamed."""
            new_entity_id = event.data.get("entity_id")
            if event.data.get("action") != "update" or new_entity_id == self._climate_group_entity_id:
                return
            self._untrack_group()
            self._climate_group_entity_id = new_entity_id
            self._climate_group_state = self.hass.states.get(new_entity_id)
            self._track_group(new_entity_id)
            self.async_write_ha_state()

        self._untrack_callbacks = [
            async_track_state_change_event(self.hass, [group_entity_id], state_changed_listener),
            async_track_entity_registry_updated_event(
                self.hass, group_entity_id, registry_updated_listener
            ),
        ]

    @callback
    def _untrack_group(self) -> None:
        """Drop the current subscriptions."""
        for unsub in self._untrack_callbacks:
            unsub()
        self._untrack_callbacks = []

    @callback
    def async_entity_id_changed(self, old_entity_id: str) -> None:
        """Opt in to the in-place rename; the group is followed via the registry event."""
        super().async_entity_id_changed(old_entity_id)

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device info."""
        return group_device_info(self.config_entry.unique_id, group_name(self.config_entry))


class ClimateGroupHelperTemperatureSensor(ClimateGroupHelperBaseSensor):
    """Representation of a climate group temperature sensor."""

    _attr_device_class = SensorDeviceClass.TEMPERATURE
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        climate_group_entity_id: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(hass, config_entry, climate_group_entity_id)
        self._attr_translation_key = "temperature"
        self._attr_unique_id = f"{config_entry.unique_id}_temperature"
        self._attr_native_unit_of_measurement = hass.config.units.temperature_unit

    @property
    def native_value(self) -> float | int | None:
        """Return the state of the sensor."""
        if not self._climate_group_state:
            return None

        value = self._climate_group_state.attributes.get(ATTR_CURRENT_TEMPERATURE)
        if value is not None and not isinstance(value, (int, float)):
            _LOGGER.debug("[%s] Invalid temperature value: %s", self.entity_id, value)
            return None

        return value


class ClimateGroupHelperHumiditySensor(ClimateGroupHelperBaseSensor):
    """Representation of a climate group humidity sensor."""

    _attr_device_class = SensorDeviceClass.HUMIDITY
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = PERCENTAGE

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
        climate_group_entity_id: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(hass, config_entry, climate_group_entity_id)
        self._attr_translation_key = "humidity"
        self._attr_unique_id = f"{config_entry.unique_id}_humidity"

    @property
    def native_value(self) -> float | int | None:
        """Return the state of the sensor."""
        if not self._climate_group_state:
            return None

        value = self._climate_group_state.attributes.get(ATTR_CURRENT_HUMIDITY)
        if value is not None and not isinstance(value, (int, float)):
            _LOGGER.debug("[%s] Invalid humidity value: %s", self.entity_id, value)
            return None

        return value


class ClimateGroupHelperConfigurationSensor(SensorEntity):
    """Representation of a climate group configuration sensor."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        hass: HomeAssistant,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize the sensor."""
        self.hass = hass
        self.config_entry = config_entry
        self._attr_translation_key = "configuration"
        self._attr_unique_id = f"{config_entry.unique_id}_configuration"

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device info."""
        return group_device_info(self.config_entry.unique_id, group_name(self.config_entry))

    @property
    def native_value(self) -> int:
        """Return the configuration version."""
        return self.config_entry.version

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the configuration as portable JSON."""
        portable_config = {
            key: value
            for key, value in self.config_entry.options.items()
            if key not in IDENTITY_KEYS
        }
        return {ATTR_SETTINGS_JSON: json.dumps(portable_config)}

