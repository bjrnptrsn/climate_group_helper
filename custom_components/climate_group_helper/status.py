"""Status and analytics aggregation for ClimateGroupHelper extra_state_attributes."""

from __future__ import annotations

from dataclasses import fields
from typing import TYPE_CHECKING, Any

from homeassistant.components.climate import HVACMode
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_TEMPERATURE,
)
from homeassistant.util import dt as dt_util

from .climate_keys import (
    ATTR_FAN_MODE,
    ATTR_HUMIDITY,
    ATTR_HVAC_MODE,
    ATTR_PRESET_MODE,
    ATTR_SWING_HORIZONTAL_MODE,
    ATTR_SWING_MODE,
    ATTR_TARGET_TEMP_HIGH,
    ATTR_TARGET_TEMP_LOW,
)
from .const import (
    ATTR_ACTIVE_MEMBER_COUNT,
    ATTR_ACTIVE_SCHEDULE_BYPASS_ENTITY,
    ATTR_ACTIVE_SCHEDULE_ENTITY,
    ATTR_ACTIVE_SCHEDULE_LAYER,
    ATTR_ACTIVE_SCHEDULE_SLOT_TITLE,
    ATTR_ACTIVE_VIRTUAL_PRESET,
    ATTR_ASSUMED_STATE,
    ATTR_BLOCKING_REASON,
    ATTR_BLOCKING_SOURCES,
    ATTR_BOOST_TEMPERATURE,
    ATTR_BOOST_UNTIL,
    ATTR_CONFIG_OVERRIDES,
    ATTR_CURRENT_HVAC_MODES,
    ATTR_EFFECTIVE_SYNC_ATTRIBUTES,
    ATTR_EFFECTIVE_SYNC_MODE,
    ATTR_ENABLED_FEATURES,
    ATTR_GROUP_OFFSET,
    ATTR_ISOLATED_MEMBERS,
    ATTR_LAST_ACTIVE_HVAC_MODE,
    ATTR_LAST_CHANGED,
    ATTR_LAST_ENTITY,
    ATTR_LAST_SOURCE,
    ATTR_MAIN_SWITCH_ACTION,
    ATTR_MAIN_SWITCH_ENTITY_ID,
    ATTR_MASTER_ENTITY_ID,
    ATTR_MASTER_FALLBACK_ACTIVE,
    ATTR_MEMBER_DIVERGENCE,
    ATTR_MEMBER_ENTITIES,
    ATTR_MEMBER_OFFSETS,
    ATTR_OFFSET_ENTITY_ID,
    ATTR_OOB_MEMBERS,
    ATTR_OOB_OFF_MEMBERS,
    ATTR_RUNTIME_GROUP_PRESETS,
    ATTR_SCHEDULE_BYPASS_CLAIMS,
    ATTR_SCHEDULE_BYPASS_ENTITY_OVERRIDDEN,
    ATTR_SCHEDULE_ENTITY_OVERRIDDEN,
    ATTR_SCHEDULE_FALLBACK_PAYLOAD,
    ATTR_SCHEDULE_FALLBACK_PAYLOAD_ACTIVE,
    ATTR_SCHEDULE_HOLD_DURATION,
    ATTR_SCHEDULE_HOLD_UNTIL,
    ATTR_TARGET_STATE,
    ATTR_TOTAL_MEMBER_COUNT,
    ATTR_UNAVAILABLE_SENSORS,
    CONF_PRESENCE_MODE,
    CONF_PRESENCE_SENSOR,
    CONF_ROOM_SENSOR,
    CONF_SCHEDULE_BYPASS_ENTITY,
    CONF_SCHEDULE_ENTITY,
    CONF_SWITCH_ACTION,
    CONF_SYNC_MODE,
    CONF_WINDOW_MODE,
    CONF_ZONE_SENSOR,
    FLOAT_TOLERANCE,
    IsolationTrigger,
    PresenceMode,
    SwitchAction,
    SyncMode,
    WindowControlMode,
)
from .state import ClimateState, RunState, is_available, oob_member_ids

if TYPE_CHECKING:
    from .climate import ClimateGroupHelper


# Highest-priority blocking source first — mirrors the group's blocking
# hierarchy (switch > window > presence). The card renders the resolved reason
# directly instead of re-deriving the priority from the raw array.
_BLOCK_PRIORITY = ("switch", "window", "presence")


def _blocking_reason(run_state: RunState) -> dict[str, Any] | None:
    """Return the dominant active block (highest priority) and when it began."""
    for source in _BLOCK_PRIORITY:
        if source in run_state.blocking_sources:
            reason: dict[str, Any] = {"source": source}
            since = run_state.blocking_since.get(source)
            if since is not None:
                reason["since"] = since.isoformat()
            return reason
    return None


def _compute_member_divergence(group: ClimateGroupHelper) -> dict[str, dict[str, Any]]:
    """Compute divergence across members for tracked attributes.

    Source: aggregator.states only (excludes isolated and offline members).
    Comparison is done on the logical level (offset-corrected if active),
    while reported values are the raw member values.

    `hvac_mode` is read via `display_mode()`, never `state.state`: for a
    template-covered member the latter reports the *physical* mode as soon as it
    differs from the expected one, so a member in the deadband or mid-changeover
    would report a divergence that is template mechanics, not disagreement.
    """
    states = group.aggregator.states
    if not states or len(states) < 2:
        return {}

    divergence: dict[str, dict[str, Any]] = {}
    temp_offset_map = group._temp_offset_map
    # Same condition as the display aggregation (`_resolve_master_or_avg`): the
    # check must run on whichever level the group actually shows.
    temp_offset_correction = group.has_member_offset and group._member_offset_correction

    # 1. HVAC Mode (via display_mode so template-covered members report heat_cool)
    hvac_modes: dict[str, str] = {}
    for state in states:
        mode = group.range_template_manager.display_mode(state)
        if mode is not None:
            hvac_modes[state.entity_id] = mode
    if len(hvac_modes) >= 2 and len(set(hvac_modes.values())) > 1:
        divergence[ATTR_HVAC_MODE] = hvac_modes

    # 2. Temperature attributes, in a fixed order: the result is written to a
    # dict that becomes a user-visible entity attribute, and iterating the
    # frozenset directly would reshuffle the keys on every restart.
    for attr in (ATTR_TEMPERATURE, ATTR_TARGET_TEMP_LOW, ATTR_TARGET_TEMP_HIGH):
        raw_map: dict[str, Any] = {}
        cmp_vals: list[float] = []
        for state in states:
            val = state.attributes.get(attr)
            if val is not None:
                try:
                    fval = float(val)
                except (ValueError, TypeError):
                    continue
                raw_map[state.entity_id] = val
                offset = temp_offset_map.get(state.entity_id, 0.0) if temp_offset_correction else 0.0
                cmp_vals.append(fval - offset)

        if len(cmp_vals) >= 2 and (max(cmp_vals) - min(cmp_vals)) > FLOAT_TOLERANCE:
            divergence[attr] = raw_map

    # 3. Humidity (always raw float comparison)
    raw_humidity: dict[str, Any] = {}
    cmp_humidity: list[float] = []
    for state in states:
        val = state.attributes.get(ATTR_HUMIDITY)
        if val is not None:
            try:
                fval = float(val)
            except (ValueError, TypeError):
                continue
            raw_humidity[state.entity_id] = val
            cmp_humidity.append(fval)

    if len(cmp_humidity) >= 2 and (max(cmp_humidity) - min(cmp_humidity)) > FLOAT_TOLERANCE:
        divergence[ATTR_HUMIDITY] = raw_humidity

    # 4. Discrete string attributes (fan_mode, swing_mode, swing_horizontal_mode, preset_mode)
    for attr in (ATTR_FAN_MODE, ATTR_SWING_MODE, ATTR_SWING_HORIZONTAL_MODE, ATTR_PRESET_MODE):
        discrete_map: dict[str, Any] = {}
        for state in states:
            val = state.attributes.get(attr)
            if val is not None:
                discrete_map[state.entity_id] = val
        if len(discrete_map) >= 2 and len(set(discrete_map.values())) > 1:
            divergence[attr] = discrete_map

    return divergence


def watched_sensor_ids(group: ClimateGroupHelper) -> list[str]:
    """Return the sorted, deduplicated sensors the group reads for its features.

    Only sensors of a feature that runs are included — Advanced Mode on and the
    feature configured. External temperature and humidity sensors count whenever
    they are configured: they feed the group's current reading also without
    calibration targets, so the `calibration` feature flag (which is about the
    targets) must not gate them.
    """
    cfg = group.config
    sensors: set[str] = set()
    if group.advanced_mode:
        if cfg.get(CONF_PRESENCE_MODE, PresenceMode.DISABLED) != PresenceMode.DISABLED:
            sensors.update(cfg.get(CONF_PRESENCE_SENSOR, []))
        if cfg.get(CONF_WINDOW_MODE, WindowControlMode.DISABLED) != WindowControlMode.DISABLED:
            for key in (CONF_ROOM_SENSOR, CONF_ZONE_SENSOR):
                if sensor_id := cfg.get(key):
                    sensors.add(sensor_id)
        # Populated from the advanced config only and filtered for own CGH
        # entities by filter_sensor_entities() before the entity is added.
        sensors.update(group.temp_sensor_entity_ids)
        sensors.update(group.humidity_sensor_entity_ids)
    # The handlers exist only for the rules up to the configured count; rules
    # beyond it are hidden and must not be reported.
    sensors.update(
        sensor_id
        for handler in group.member_isolation_handlers
        if (sensor_id := handler.trigger_sensor_id) is not None
    )
    return sorted(sensors)


def build_extra_state_attributes(group: ClimateGroupHelper) -> dict[str, Any]:
    """Collect all status, analytics, and source data into a single dict."""
    run_state = group.run_state
    target = group.shared_target_state
    attrs: dict[str, Any] = {}

    # --- Always present ---
    attrs[ATTR_ASSUMED_STATE] = group._attr_assumed_state
    attrs[ATTR_LAST_ACTIVE_HVAC_MODE] = run_state.last_active_hvac_mode
    if run_state.active_virtual_preset:
        attrs[ATTR_ACTIVE_VIRTUAL_PRESET] = run_state.active_virtual_preset
    if runtime_presets := group.preset_manager.persisted_runtime_presets:
        attrs[ATTR_RUNTIME_GROUP_PRESETS] = {key: dict(value) for key, value in runtime_presets.items()}
    attrs[ATTR_CURRENT_HVAC_MODES] = group._current_hvac_modes
    attrs[ATTR_GROUP_OFFSET] = run_state.group_offset
    attrs[ATTR_MEMBER_DIVERGENCE] = _compute_member_divergence(group)
    # The options form stores an entry per member, 0.0 included.
    if group.has_member_offset:
        attrs[ATTR_MEMBER_OFFSETS] = {
            entity_id: offset for entity_id, offset in group._temp_offset_map.items() if offset != 0.0
        }
    attrs[ATTR_TARGET_STATE] = target.to_dict(
        attributes=[f.name for f in fields(ClimateState)]
    )

    if group.advanced_mode and group.offset_entity_id:
        attrs[ATTR_OFFSET_ENTITY_ID] = group.offset_entity_id
    if group._master_entity_id:
        attrs[ATTR_MASTER_ENTITY_ID] = group._master_entity_id
    if group.main_switch_entity_id:
        attrs[ATTR_MAIN_SWITCH_ENTITY_ID] = group.main_switch_entity_id
        # Tells a dashboard whether "switch" in blocking_sources means off,
        # a fixed setpoint, or released devices.
        attrs[ATTR_MAIN_SWITCH_ACTION] = group.config.get(CONF_SWITCH_ACTION, SwitchAction.OFF)

    # --- Source information ---
    if target.last_source:
        attrs[ATTR_LAST_SOURCE] = target.last_source
    if target.last_timestamp:
        attrs[ATTR_LAST_CHANGED] = dt_util.utc_from_timestamp(target.last_timestamp).isoformat()
    if target.last_entity:
        attrs[ATTR_LAST_ENTITY] = target.last_entity

    # --- Member statistics ---
    # Both counts are always emitted: the total is derived from the configured
    # member list, not from live states, and an all-members-unavailable group is
    # exactly the situation where a dashboard needs to show "0 of N active".
    attrs[ATTR_ACTIVE_MEMBER_COUNT] = sum(
        1 for state in (group.aggregator.states or ())
        if is_available(state) and state.state != HVACMode.OFF
    )
    attrs[ATTR_TOTAL_MEMBER_COUNT] = len(group.climate_entity_ids)

    # --- Blocking sources ---
    if run_state.blocking_sources:
        attrs[ATTR_BLOCKING_SOURCES] = sorted(run_state.blocking_sources)
        reason = _blocking_reason(run_state)
        if reason is not None:
            attrs[ATTR_BLOCKING_REASON] = reason

    # --- Fallback flags ---
    if run_state.master_fallback_active:
        attrs[ATTR_MASTER_FALLBACK_ACTIVE] = True

    # --- Sensor health ---
    # A sensor the group cannot read changes its decision silently: presence
    # counts it as present, window keeps the last value, readings fall back to
    # the members. Reported by name, without requiring an active block.
    if unavailable := [
        sensor_id
        for sensor_id in watched_sensor_ids(group)
        if not is_available(group.hass.states.get(sensor_id))
    ]:
        attrs[ATTR_UNAVAILABLE_SENSORS] = unavailable

    # --- Isolated / OOB members ---
    if run_state.isolated_members:
        attrs[ATTR_ISOLATED_MEMBERS] = sorted(run_state.isolated_members)
    if oob := oob_member_ids(group):
        attrs[ATTR_OOB_MEMBERS] = sorted(oob)
    if run_state.oob_off_members:
        attrs[ATTR_OOB_OFF_MEMBERS] = sorted(run_state.oob_off_members)

    # --- Config overrides (schedule meta-keys) ---
    if run_state.config_overrides:
        attrs[ATTR_CONFIG_OVERRIDES] = dict(run_state.config_overrides)

    # --- Member entity IDs ---
    # entity_id is opt-in: it renders the native member list in the More-Info
    # dialog, but is HA-reserved and can break templates/cards expecting a string.
    attrs[ATTR_MEMBER_ENTITIES] = group.climate_entity_ids
    if group._expose_member_entities:
        attrs[ATTR_ENTITY_ID] = group.climate_entity_ids

    # Configured features — always emitted (even as []) so the card knows the
    # attribute exists and can distinguish "not configured" from "not yet received".
    # Simple mode handlers are not initialised, so we guard handler access.
    cfg = group.config
    features: list[str] = []
    if group.advanced_mode and cfg.get(CONF_WINDOW_MODE, WindowControlMode.DISABLED) != WindowControlMode.DISABLED:
        features.append("window")
    if group.advanced_mode and cfg.get(CONF_PRESENCE_MODE, PresenceMode.DISABLED) != PresenceMode.DISABLED:
        features.append("presence")
    if group.advanced_mode and group.schedule_handler.schedule_entity_id:
        features.append("schedule")
    # Configured or switched on by a slot: a slot switching sync off pauses
    # the module (the card reads `effective_sync_mode`), it does not remove it.
    if group.advanced_mode and (
        cfg.get(CONF_SYNC_MODE, SyncMode.DISABLED) != SyncMode.DISABLED
        or group.sync_mode_handler.sync_mode != SyncMode.DISABLED
    ):
        features.append("sync")
    # Based on the instantiated handlers, not the raw config rules: rules
    # beyond CONF_ISOLATION_RULES_COUNT are hidden and must not count as an
    # active feature.
    if any(
        handler._trigger != IsolationTrigger.DISABLED  # noqa: SLF001
        for handler in group.member_isolation_handlers
    ):
        features.append("isolation")
    if group.range_template_manager.range_template is not None:
        features.append("range_template")
    if group.advanced_mode and (
        group.temp_update_target_entity_ids or group.humidity_update_target_entity_ids
    ):
        features.append("calibration")
    if group._master_entity_id:
        features.append("master")
    attrs[ATTR_ENABLED_FEATURES] = features

    # --- Advanced mode only ---
    if not group.advanced_mode:
        return attrs

    # Effective sync config (resolves schedule overrides at call-time)
    attrs[ATTR_EFFECTIVE_SYNC_MODE] = group.sync_mode_handler.sync_mode
    attrs[ATTR_EFFECTIVE_SYNC_ATTRIBUTES] = [
        key for key, value in group.sync_mode_handler.filter_state.to_dict().items() if value
    ]

    # Schedule entities. The `*_overridden` flags are derived, not remembered:
    # active ≠ configured holds after a restore, an explicit switch back and an
    # options change alike. The restore reads them as "set via service".
    if schedule_entity := group.schedule_handler.schedule_entity_id:
        attrs[ATTR_ACTIVE_SCHEDULE_ENTITY] = schedule_entity
        if schedule_entity != cfg.get(CONF_SCHEDULE_ENTITY):
            attrs[ATTR_SCHEDULE_ENTITY_OVERRIDDEN] = True
        if group.schedule_handler.active_layer == "fallback":
            attrs[ATTR_SCHEDULE_FALLBACK_PAYLOAD_ACTIVE] = True
        # Gated on the entity: the startup slot read also runs without one.
        if run_state.active_schedule_layer is not None:
            attrs[ATTR_ACTIVE_SCHEDULE_LAYER] = run_state.active_schedule_layer
    # Only a value set via service, never the configured one: the restore reads
    # presence as "set via service" (same rule as the hold duration below).
    if group.schedule_handler.fallback_payload != group.schedule_handler.config_fallback_payload:
        attrs[ATTR_SCHEDULE_FALLBACK_PAYLOAD] = dict(group.schedule_handler.fallback_payload)
    if bypass_entity := group.schedule_bypass_handler.bypass_entity_id:
        attrs[ATTR_ACTIVE_SCHEDULE_BYPASS_ENTITY] = bypass_entity
        if bypass_entity != cfg.get(CONF_SCHEDULE_BYPASS_ENTITY):
            attrs[ATTR_SCHEDULE_BYPASS_ENTITY_OVERRIDDEN] = True
    if run_state.active_slot_title:
        attrs[ATTR_ACTIVE_SCHEDULE_SLOT_TITLE] = run_state.active_slot_title

    # Boost attributes (temporary override)
    if run_state.boost_temperature is not None:
        attrs[ATTR_BOOST_TEMPERATURE] = run_state.boost_temperature
    if run_state.boost_until is not None:
        attrs[ATTR_BOOST_UNTIL] = run_state.boost_until.isoformat()

    # Manual schedule hold deadline (also the persistence vehicle across restarts)
    if run_state.schedule_hold_until is not None:
        attrs[ATTR_SCHEDULE_HOLD_UNTIL] = run_state.schedule_hold_until.isoformat()

    # Only a runtime override — never the configured value. The restore reads
    # presence as "set via service"; a configured value here would come back as
    # an override after the options were changed.
    if (hold_override := group.schedule_hold_manager.duration_override) is not None:
        attrs[ATTR_SCHEDULE_HOLD_DURATION] = hold_override

    # Persisted schedule bypass claims (for restore)
    if run_state.schedule_bypass_claims:
        attrs[ATTR_SCHEDULE_BYPASS_CLAIMS] = {key: list(value) for key, value in run_state.schedule_bypass_claims.items()}

    return attrs
