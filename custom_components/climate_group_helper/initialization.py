"""Setup, restoration, and entity filtering helpers for ClimateGroupHelper."""

from __future__ import annotations

import logging
from dataclasses import fields, replace
from typing import TYPE_CHECKING, Any

from homeassistant.components.climate import (
    DEFAULT_MAX_HUMIDITY,
    DEFAULT_MAX_TEMP,
    DEFAULT_MIN_HUMIDITY,
    DEFAULT_MIN_TEMP,
    PRESET_NONE,
    HVACMode,
)
from homeassistant.const import ATTR_SUPPORTED_FEATURES, ATTR_TEMPERATURE
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er

from . import temperature_attrs as temp_attrs
from .climate_keys import (
    ATTR_CURRENT_HUMIDITY,
    ATTR_CURRENT_TEMPERATURE,
    ATTR_FAN_MODES,
    ATTR_HUMIDITY,
    ATTR_HVAC_ACTION,
    ATTR_HVAC_MODES,
    ATTR_MAX_HUMIDITY,
    ATTR_MAX_TEMP,
    ATTR_MIN_HUMIDITY,
    ATTR_MIN_TEMP,
    ATTR_PRESET_MODES,
    ATTR_SWING_HORIZONTAL_MODES,
    ATTR_SWING_MODES,
    ATTR_TARGET_HUMIDITY_STEP,
    ATTR_TARGET_TEMP_HIGH,
    ATTR_TARGET_TEMP_LOW,
    ATTR_TARGET_TEMP_STEP,
)
from .const import (
    ATTR_ACTIVE_SCHEDULE_BYPASS_ENTITY,
    ATTR_ACTIVE_SCHEDULE_ENTITY,
    ATTR_ACTIVE_VIRTUAL_PRESET,
    ATTR_BLOCKING_SOURCES,
    ATTR_GROUP_OFFSET,
    ATTR_ISOLATED_MEMBERS,
    ATTR_LAST_ACTIVE_HVAC_MODE,
    ATTR_OOB_OFF_MEMBERS,
    ATTR_RUNTIME_GROUP_PRESETS,
    ATTR_SCHEDULE_BYPASS_CLAIMS,
    ATTR_SCHEDULE_BYPASS_ENTITY_OVERRIDDEN,
    ATTR_SCHEDULE_ENTITY_OVERRIDDEN,
    ATTR_SCHEDULE_FALLBACK_PAYLOAD,
    ATTR_SCHEDULE_HOLD_DURATION,
    ATTR_SCHEDULE_HOLD_UNTIL,
    ATTR_TARGET_STATE,
    CONF_HUMIDITY_UPDATE_TARGETS,
    CONF_ISOLATION_ENTITIES,
    CONF_ISOLATION_RULES,
    CONF_ISOLATION_SENSOR,
    CONF_PRESENCE_SENSOR,
    CONF_PRESENCE_ZONE,
    CONF_RETAIN_SERVICE_CHANGES_PRESETS,
    CONF_RETAIN_SERVICE_CHANGES_SCHEDULE,
    CONF_ROOM_SENSOR,
    CONF_SCHEDULE_BYPASS_ENTITY,
    CONF_SCHEDULE_ENTITY,
    CONF_TEMP_UPDATE_TARGETS,
    CONF_ZONE_SENSOR,
    DOMAIN,
    MAX_SCHEDULE_HOLD_DURATION,
    SUPPORTED_FEATURES,
    IsolationTrigger,
)
from .member_template import is_off_template_or_physical
from .number import clean_offset
from .payload import normalize_yaml_bool_modes
from .state import ClimateState

if TYPE_CHECKING:
    from .climate import ClimateGroupHelper

_LOGGER = logging.getLogger(__name__)


def strip_self_reference(group: ClimateGroupHelper) -> None:
    """Remove the group itself from climate_entity_ids (loop protection).

    The config flow only filters by domain, and a group is a climate entity like
    any other — so it can be selected as its own member. Self-reference makes the
    group aggregate its own output and command itself. Other CGH groups stay
    allowed: nesting a floor group out of room groups is a legitimate setup
    ("Climate Wars" is a separate, documented concern about two groups fighting
    over one device).

    Must run before `restore_state()` — see the call site in `climate.py`.
    """
    if group.entity_id in group.climate_entity_ids:
        _LOGGER.warning(
            "[%s] Loop protection: the group is listed as its own member — ignoring. "
            "Remove it from the member list in the integration options.",
            group.entity_id,
        )
        group.climate_entity_ids = [
            entity_id for entity_id in group.climate_entity_ids if entity_id != group.entity_id
        ]


def filter_cgh_entities(
    hass: HomeAssistant,
    entity_ids: list[str],
    label: str,
    group_entity_id: str = "",
) -> list[str]:
    """Remove own CGH entities from a list and log a warning for each one found."""
    registry = er.async_get(hass)
    valid_entities: list[str] = []
    for entity_id in entity_ids:
        entry = registry.async_get(entity_id)
        if entry and entry.platform == DOMAIN:
            _LOGGER.warning(
                "[%s] Loop protection: '%s' is a CGH entity and cannot be used as "
                "external %s input — ignoring. Remove it in the integration options.",
                group_entity_id,
                entity_id,
                label,
            )
        else:
            valid_entities.append(entity_id)
    return valid_entities


def filter_sensor_entities(group: ClimateGroupHelper) -> None:
    """Drop own CGH entities from sensor/calibration lists, rebuild _entity_ids.

    Guards against feedback loops from misconfigured CGH sensors: `_entity_ids`
    drives the state listener, so a group's own sensor left in these lists would
    make it react to itself.

    Runs from `async_added_to_hass`, i.e. after every handler has been built in
    the entity's `__init__`. Handlers therefore read these lists off the group at
    call time and never copy them — a copy taken in a constructor would keep the
    unfiltered list and act on entities this function has just rejected.
    """
    group.temp_sensor_entity_ids = filter_cgh_entities(
        group.hass, group.temp_sensor_entity_ids, "temperature sensor", group.entity_id
    )
    group.humidity_sensor_entity_ids = filter_cgh_entities(
        group.hass, group.humidity_sensor_entity_ids, "humidity sensor", group.entity_id
    )
    group.temp_update_target_entity_ids = filter_cgh_entities(
        group.hass,
        group.temp_update_target_entity_ids,
        "temperature calibration target",
        group.entity_id,
    )
    group.humidity_update_target_entity_ids = filter_cgh_entities(
        group.hass,
        group.humidity_update_target_entity_ids,
        "humidity calibration target",
        group.entity_id,
    )
    group._entity_ids = (
        group.climate_entity_ids
        + group.temp_sensor_entity_ids
        + group.humidity_sensor_entity_ids
    )


def warn_missing_entities(
    hass: HomeAssistant, config: dict[str, Any], group_entity_id: str
) -> None:
    """Log a warning for each configured entity that no longer exists in the state machine."""
    registry = er.async_get(hass)
    checks: list[tuple[str, str]] = []
    for key in (
        CONF_ROOM_SENSOR,
        CONF_ZONE_SENSOR,
        CONF_SCHEDULE_ENTITY,
        CONF_SCHEDULE_BYPASS_ENTITY,
    ):
        if val := config.get(key):
            checks.append((key, val))
    for key in (
        CONF_PRESENCE_SENSOR,
        CONF_PRESENCE_ZONE,
        CONF_TEMP_UPDATE_TARGETS,
        CONF_HUMIDITY_UPDATE_TARGETS,
    ):
        for entity_id in config.get(key, []):
            checks.append((key, entity_id))
    # Isolation entities and sensors are nested inside CONF_ISOLATION_RULES
    for rule in config.get(CONF_ISOLATION_RULES, []):
        if sensor := rule.get(CONF_ISOLATION_SENSOR):
            checks.append((CONF_ISOLATION_SENSOR, sensor))
        for entity_id in rule.get(CONF_ISOLATION_ENTITIES, []):
            checks.append((CONF_ISOLATION_ENTITIES, entity_id))
    for key, entity_id in checks:
        if hass.states.get(entity_id) is None and registry.async_get(entity_id) is None:
            _LOGGER.warning(
                "[%s] Configured entity '%s' (option '%s') does not exist — "
                "it may have been deleted. Update the integration options.",
                group_entity_id,
                entity_id,
                key,
            )


def release_stale_isolation(group: ClimateGroupHelper) -> None:
    """Release an isolation no rule holds any more (startup).

    A restored isolation whose trigger ended while Home Assistant was down (a
    sensor that switched back, a member switched on again) has no transition
    left to release it. Run twice: right after `restore_state()`, so the
    member is free before the startup pushes (bypass, window, presence) — and
    again after every rule's `async_setup()`, for a sensor that reads off only
    in between (its listener subscribes too late for that change).

    Only when every rule reads the member as certainly not held. That also
    rules out every valid claim: at startup a continuous trigger claims only
    what it reads as held, MEMBER_OFF only a member that is off (unknown). A
    trigger still unknown (sensor not loaded, unavailable) keeps it; its first
    definite reading decides later. No push.
    """
    handlers = group.member_isolation_handlers
    # Per rule first: a claim its own trigger reads as ended goes even while
    # another rule still holds the member — left behind, it would count as a
    # foreign claim and block that rule's later release.
    for handler in handlers:
        handler._claims -= {
            entity_id for entity_id in handler._claims if handler.trigger_reading(entity_id) is False
        }
    stale = {
        entity_id
        for entity_id in group.run_state.isolated_members
        if all(handler.trigger_reading(entity_id) is False for handler in handlers)
    }
    if not stale:
        return
    _LOGGER.debug("[%s] Releasing isolation no rule holds: %s", group.entity_id, sorted(stale))
    group.run_state = replace(
        group.run_state, isolated_members=group.run_state.isolated_members - stale
    )


def should_restore_switch_block(group: ClimateGroupHelper, last_state: State | None) -> bool:
    """Return True if the group was persisted with its main switch off.

    Read from the group's own `blocking_sources` attribute. An `unknown` group
    state counts too: the attribute is computed from run_state, so it is
    reliable whatever mode the group reported. An `unavailable` state carries
    none. A block without a usable switch entity could never be released again.
    """
    if last_state is None:
        return False
    saved_sources = last_state.attributes.get(ATTR_BLOCKING_SOURCES)
    if not isinstance(saved_sources, list) or "switch" not in saved_sources:
        return False
    registry = er.async_get(group.hass)
    entity_id = registry.async_get_entity_id("switch", DOMAIN, f"{group.unique_id}_control_switch")
    if entity_id is None or (entry := registry.async_get(entity_id)) is None:
        return False
    return not entry.disabled


def restore_state(group: ClimateGroupHelper, last_state: State) -> None:
    """Restore state from last known state."""
    last_attrs = last_state.attributes
    valid_hvac_modes = {mode.value for mode in HVACMode}

    # Restore group offset first to ensure it's available for TargetState restoration.
    # Clamped like every other write (see `clean_offset`): this path decides the
    # offset only when no number entity exists — the number platform sets up after
    # climate and its own restore overwrites this one — so the single case where
    # this value survives is the one where nothing else would bound it.
    if group.advanced_mode and (last_offset := last_attrs.get(ATTR_GROUP_OFFSET)) is not None:
        if (restored_offset := clean_offset(last_offset, group.entity_id)) is not None:
            group.run_state = replace(group.run_state, group_offset=restored_offset)

    # Restore Persistent Target State (prefer ATTR_TARGET_STATE dictionary over flat state/attributes)
    if (saved := last_attrs.get(ATTR_TARGET_STATE)) and isinstance(saved, dict):
        group.shared_target_state = group.shared_target_state.update(**saved)
        _LOGGER.debug(
            "[%s] Restored Persistent Target State from attribute: %s",
            group.entity_id,
            group.shared_target_state,
        )
    else:
        # We filter for ClimateState fields to ensure we only store relevant climate attributes
        restored_data: dict[str, Any] = {}
        for f in fields(ClimateState):
            key = f.name
            if key == "hvac_mode":
                if last_state.state in valid_hvac_modes:
                    restored_data[key] = last_state.state
            elif (value := last_attrs.get(key)) is not None:
                restored_data[key] = value

        if restored_data:
            group.shared_target_state = group.shared_target_state.update(**restored_data)
            _LOGGER.debug(
                "[%s] Restored Persistent Target State (fallback): %s",
                group.entity_id,
                group.shared_target_state,
            )

    # Restore modes and features
    if last_state.state in valid_hvac_modes:
        group._attr_hvac_mode = HVACMode(last_state.state)
        group._attr_available = True
        group._attr_assumed_state = True
    if ATTR_HVAC_ACTION in last_attrs:
        group._attr_hvac_action = last_attrs[ATTR_HVAC_ACTION]
    if modes := last_attrs.get(ATTR_HVAC_MODES):
        group._attr_hvac_modes = group.aggregator._sort_hvac_modes(modes)
    if ATTR_FAN_MODES in last_attrs:
        group._attr_fan_modes = last_attrs[ATTR_FAN_MODES]
    if ATTR_PRESET_MODES in last_attrs:
        group._attr_preset_modes = last_attrs[ATTR_PRESET_MODES]
    if ATTR_SWING_MODES in last_attrs:
        group._attr_swing_modes = last_attrs[ATTR_SWING_MODES]
    if ATTR_SWING_HORIZONTAL_MODES in last_attrs:
        group._attr_swing_horizontal_modes = last_attrs[ATTR_SWING_HORIZONTAL_MODES]
    if ATTR_SUPPORTED_FEATURES in last_attrs:
        group._attr_supported_features = (
            last_attrs[ATTR_SUPPORTED_FEATURES] & SUPPORTED_FEATURES
        )

    # Restore temperature and humidity values
    temp_attrs.write(group, temp_attrs.TARGET_TEMPERATURE, last_attrs.get(ATTR_TEMPERATURE))
    temp_attrs.write(group, temp_attrs.TARGET_TEMPERATURE_LOW, last_attrs.get(ATTR_TARGET_TEMP_LOW))
    temp_attrs.write(group, temp_attrs.TARGET_TEMPERATURE_HIGH, last_attrs.get(ATTR_TARGET_TEMP_HIGH))
    group._attr_target_temperature_step = last_attrs.get(ATTR_TARGET_TEMP_STEP)
    group._attr_target_humidity = last_attrs.get(ATTR_HUMIDITY)
    temp_attrs.write(group, temp_attrs.CURRENT_TEMPERATURE, last_attrs.get(ATTR_CURRENT_TEMPERATURE))
    group._attr_current_humidity = last_attrs.get(ATTR_CURRENT_HUMIDITY)
    group._attr_min_temp = last_attrs.get(ATTR_MIN_TEMP, DEFAULT_MIN_TEMP)
    group._attr_max_temp = last_attrs.get(ATTR_MAX_TEMP, DEFAULT_MAX_TEMP)
    group._attr_min_humidity = last_attrs.get(ATTR_MIN_HUMIDITY, DEFAULT_MIN_HUMIDITY)
    group._attr_max_humidity = last_attrs.get(ATTR_MAX_HUMIDITY, DEFAULT_MAX_HUMIDITY)
    if ATTR_TARGET_HUMIDITY_STEP in last_attrs:
        group._attr_target_humidity_step = last_attrs.get(ATTR_TARGET_HUMIDITY_STEP)

    # Restore schedule changes made via service (main entity, bypass entity,
    # fallback payload, hold duration). All four are governed by the same flag —
    # without it the group falls back to its configured defaults after a restart.
    # Only a value set via service is restored: the active entities are published
    # whatever their origin, so their `*_overridden` flag decides.
    if group.advanced_mode and group.config.get(CONF_RETAIN_SERVICE_CHANGES_SCHEDULE):
        if last_attrs.get(ATTR_SCHEDULE_ENTITY_OVERRIDDEN) is True and (
            restored_schedule := last_attrs.get(ATTR_ACTIVE_SCHEDULE_ENTITY)
        ):
            group.schedule_handler.restore_schedule_entity(restored_schedule)
            _LOGGER.debug(
                "[%s] Restored active schedule entity: %s",
                group.entity_id,
                restored_schedule,
            )

        if last_attrs.get(ATTR_SCHEDULE_BYPASS_ENTITY_OVERRIDDEN) is True and (
            restored_bypass := last_attrs.get(ATTR_ACTIVE_SCHEDULE_BYPASS_ENTITY)
        ):
            group.schedule_bypass_handler.restore_bypass_entity(restored_bypass)
            _LOGGER.debug(
                "[%s] Restored active bypass entity: %s",
                group.entity_id,
                restored_bypass,
            )

        if (
            (restored_fallback := last_attrs.get(ATTR_SCHEDULE_FALLBACK_PAYLOAD))
            is not None
            and isinstance(restored_fallback, dict)
        ):
            # Re-normalize in case the persisted attribute predates the YAML on/off-as-boolean fix.
            restored_fallback = normalize_yaml_bool_modes(restored_fallback)
            if restored_fallback != group.schedule_handler.config_fallback_payload:
                group.schedule_handler.restore_fallback_payload(restored_fallback)
                _LOGGER.debug(
                    "[%s] Restored schedule fallback payload override: %s",
                    group.entity_id,
                    restored_fallback,
                )

        # Before the hold deadline restore below: an override of 0 must drop a
        # persisted deadline, one above 0 keeps it alive under a configured 0.
        restored_hold = last_attrs.get(ATTR_SCHEDULE_HOLD_DURATION)
        if (
            isinstance(restored_hold, int)
            and not isinstance(restored_hold, bool)
            and 0 <= restored_hold <= MAX_SCHEDULE_HOLD_DURATION
        ):
            group.schedule_hold_manager.restore_duration(restored_hold)
            _LOGGER.debug(
                "[%s] Restored schedule hold duration override: %dmin",
                group.entity_id,
                restored_hold,
            )

    # Restore last active HVAC mode. Validated here rather than at the consumers:
    # the boost wake-up path writes it straight into a member service call, so an
    # unusable persisted value would survive every restart and only ever surface
    # as an invalid outgoing command. OFF is rejected the same way — it is a
    # valid HVACMode so the enum conversion alone would not catch it, but
    # aggregation.py's live writer excludes it by definition (the field exists
    # to answer "what to turn back on to"), and a persisted OFF (older version,
    # hand-edited storage) would otherwise turn async_turn_on() back off.
    if (last_active := last_attrs.get(ATTR_LAST_ACTIVE_HVAC_MODE)) is not None:
        try:
            restored_mode = HVACMode(last_active)
            if restored_mode == HVACMode.OFF:
                raise ValueError(last_active)
            group.run_state = replace(
                group.run_state, last_active_hvac_mode=restored_mode
            )
        except ValueError:
            _LOGGER.warning(
                "[%s] Ignoring unusable restored last active HVAC mode '%s'",
                group.entity_id, last_active,
            )

    # Restore runtime group presets before checking active virtual preset
    if (
        group.advanced_mode
        and group.config.get(CONF_RETAIN_SERVICE_CHANGES_PRESETS)
        and (restored_runtime_presets := last_attrs.get(ATTR_RUNTIME_GROUP_PRESETS))
        is not None
        and isinstance(restored_runtime_presets, dict)
    ):
        normalized_presets = {
            preset_name: normalize_yaml_bool_modes(preset)
            for preset_name, preset in restored_runtime_presets.items()
            if isinstance(preset, dict)
        }
        group.preset_manager.restore_runtime_presets(normalized_presets)
        _LOGGER.debug(
            "[%s] Restored runtime group presets: %s",
            group.entity_id,
            list(normalized_presets.keys()),
        )

    # Must run after `restore_runtime_presets()`: a runtime-only preset is only
    # virtual from then on, and a legacy target may still carry its name. Same
    # predicate as the offered list, so target and `preset_modes` cannot drift.
    restored_preset = group.shared_target_state.preset_mode
    if (
        restored_preset is None or group.preset_manager.is_virtual(restored_preset)
    ) and group.preset_manager.offers_preset_none():
        group.shared_target_state = group.shared_target_state.update(
            preset_mode=PRESET_NONE
        )

    # Restore active virtual preset — unless it was removed or renamed in the
    # options while it was active. Warn rather than debug: the group silently
    # loses a preset the user did not switch off themselves.
    if (last_virtual := last_attrs.get(ATTR_ACTIVE_VIRTUAL_PRESET)) is not None:
        if group.preset_manager.is_virtual(last_virtual):
            group.run_state = replace(
                group.run_state, active_virtual_preset=last_virtual
            )
            # Re-register the preset's meta-key claims, so its suspensions
            # survive the restart along with its name. Precedence is fixed, so
            # it does not matter whether the slot or this runs first.
            group.preset_manager.sync_meta_claims()
        else:
            _LOGGER.warning(
                "[%s] Active group preset '%s' is no longer configured — cleared.",
                group.entity_id,
                last_virtual,
            )
            # A legacy persisted target carried the virtual name; replace it with
            # the native expectation — `PRESET_NONE` where the group offers it,
            # otherwise no preset (`None`), since no device could select "none".
            if group.shared_target_state.preset_mode == last_virtual:
                group.shared_target_state = group.shared_target_state.update(
                    preset_mode=(
                        PRESET_NONE
                        if group.preset_manager.offers_preset_none()
                        else None
                    )
                )

    # Restore the manual schedule hold deadline (absolute; a past one is dropped
    # so the normal startup slot apply below/afterwards takes over).
    group.schedule_hold_manager.restore(last_attrs.get(ATTR_SCHEDULE_HOLD_UNTIL))

    # Restore schedule bypass claims
    if (saved_claims := last_attrs.get(ATTR_SCHEDULE_BYPASS_CLAIMS)) and isinstance(
        saved_claims, dict
    ):
        claim_map = {}
        for key, value in saved_claims.items():
            if isinstance(value, (list, tuple)) and len(value) == 2:
                claim_map[key] = (value[0], value[1])
        if claim_map:
            group.run_state = group.run_state.set_bypass_claims(claim_map)
            _LOGGER.debug("[%s] Restored schedule bypass claims: %s", group.entity_id, claim_map)

    # Restore the members the OOB guard switched off — nothing re-derives that
    # origin after a restart, and without it their return would never come.
    # A member reporting any mode other than off drops out (`release_oob_off()`).
    if (saved_oob_off := last_attrs.get(ATTR_OOB_OFF_MEMBERS)) and isinstance(
        saved_oob_off, (list, set, tuple)
    ):
        if valid_oob_off := set(saved_oob_off) & set(group.climate_entity_ids):
            group.run_state = replace(group.run_state, oob_off_members=frozenset(valid_oob_off))

    # Restore isolated members (with defensive full-isolation invariant check).
    # Only entities still covered by a currently instantiated
    # MemberIsolationHandler are restored — a member isolated by a rule that
    # was since removed/disabled has no handler left to ever release it
    # (no trigger transition can fire _deactivate_isolation for a rule that
    # no longer exists). Restoring it anyway would exclude it from
    # aggregation, sync, service calls and calibration forever. Dropped
    # entities are simply not written to isolated_members — the regular
    # startup sync then reaches them like any other non-isolated member.
    if (saved_isolated := last_attrs.get(ATTR_ISOLATED_MEMBERS)) and isinstance(
        saved_isolated, (list, set, tuple)
    ):
        covered: set[str] = set()
        for handler in group.member_isolation_handlers:
            if (
                handler._trigger == IsolationTrigger.MEMBER_OFF
                and not handler._isolation_entity_ids
            ):
                # An empty watchlist is this trigger's "watch every member"
                # configuration, not an empty rule — reading it as covering
                # nothing dropped the isolation on every restart.
                covered.update(group.climate_entity_ids)
            else:
                covered.update(handler._isolation_entity_ids)
        valid_isolated = (
            set(saved_isolated) & set(group.climate_entity_ids) & covered
        )
        orphaned = set(saved_isolated) & set(group.climate_entity_ids) - covered
        if orphaned:
            _LOGGER.warning(
                "[%s] Not restoring isolation for %s — no isolation rule covers them any more (rule removed/disabled since last restart)",
                group.entity_id,
                sorted(orphaned),
            )
        if len(valid_isolated) < len(group.climate_entity_ids):
            group.run_state = replace(
                group.run_state, isolated_members=frozenset(valid_isolated)
            )
            # Claims are runtime state and start empty after a restart, so every
            # rule is seeded from what was persisted. A continuous trigger can be
            # read back directly (`trigger_reading()` asks the sensor / target
            # mode), which is what its own setup will do moments later.
            for handler in group.member_isolation_handlers:
                if handler._trigger == IsolationTrigger.MEMBER_OFF:
                    continue
                handler._claims.update(
                    entity_id
                    for entity_id in valid_isolated
                    if handler.trigger_reading(entity_id) is True
                )

            # A MEMBER_OFF rule builds its claims from events, of which there are
            # none after a restart — seed them from what was persisted instead.
            # The skip is the judgement call: a physical OFF cannot say whether
            # the user or a covering rule's pre-action caused it, and claiming a
            # device an active rule holds would keep it isolated after that rule
            # releases, with nothing left to free it.
            for handler in group.member_isolation_handlers:
                if handler._trigger != IsolationTrigger.MEMBER_OFF:
                    continue
                watch_list = handler._isolation_entity_ids
                for entity_id in valid_isolated:
                    if watch_list and entity_id not in watch_list:
                        continue
                    if any(
                        other.trigger_reading(entity_id) is True
                        for other in group.member_isolation_handlers
                    ):
                        continue
                    state = group.aggregator.read_member_state(entity_id)
                    if is_off_template_or_physical(state):
                        handler._claims.add(entity_id)

            _LOGGER.debug(
                "[%s] Restored isolated members: %s", group.entity_id, valid_isolated
            )
