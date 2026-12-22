"""Config flow for Climate Group Helper integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
import yaml  # type: ignore[import-untyped]
from homeassistant import config_entries
from homeassistant.components.climate import (
    DEFAULT_MAX_TEMP,
    DEFAULT_MIN_TEMP,
    HVACMode,
)
from homeassistant.components.climate import (
    DOMAIN as CLIMATE_DOMAIN,
)
from homeassistant.components.number import DOMAIN as NUMBER_DOMAIN
from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.const import (
    CONF_ENTITIES,
    CONF_NAME,
    UnitOfTemperature,
)
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import selector
from homeassistant.util.unit_conversion import TemperatureConverter

from .climate_keys import (
    ATTR_HVAC_MODES,
    ATTR_MAX_TEMP,
    ATTR_MIN_TEMP,
    ATTR_PRESET_MODES,
)
from .const import (
    CONF_ADVANCED_MODE,
    CONF_CALIBRATION_HEARTBEAT,
    CONF_CALIBRATION_IGNORE_OFF,
    CONF_CLOSE_DELAY,
    CONF_DEBOUNCE_DELAY,
    CONF_EXPAND_SECTIONS,
    CONF_EXPOSE_CONFIG,
    CONF_EXPOSE_MEMBER_ENTITIES,
    CONF_EXPOSE_SMART_SENSORS,
    CONF_FEATURE_STRATEGY,
    CONF_FORCE_RETRY,
    CONF_GRACE_PERIOD,
    CONF_GROUP_PRESETS,
    CONF_HUMIDITY_CURRENT_AVG,
    CONF_HUMIDITY_SENSORS,
    CONF_HUMIDITY_TARGET_AVG,
    CONF_HUMIDITY_TARGET_ROUND,
    CONF_HUMIDITY_UPDATE_TARGETS,
    CONF_HUMIDITY_USE_MASTER,
    CONF_HVAC_MODE_STRATEGY,
    CONF_IGNORE_OFF_MEMBERS_PRESENCE,
    CONF_IGNORE_OFF_MEMBERS_SCHEDULE,
    CONF_IGNORE_OFF_MEMBERS_SYNC,
    CONF_IGNORE_OFF_MEMBERS_TEMPERATURE,
    CONF_ISOLATION_ACTION_HVAC_MODE,
    CONF_ISOLATION_ACTION_PRESET_MODE,
    CONF_ISOLATION_ACTION_TYPE,
    CONF_ISOLATION_ACTIVATE_DELAY,
    CONF_ISOLATION_ENTITIES,
    CONF_ISOLATION_RESTORE_DELAY,
    CONF_ISOLATION_RULES,
    CONF_ISOLATION_RULES_COUNT,
    CONF_ISOLATION_SENSOR,
    CONF_ISOLATION_SLOT,
    CONF_ISOLATION_TRIGGER,
    CONF_ISOLATION_TRIGGER_HVAC_MODES,
    CONF_MASTER_ENTITY,
    CONF_MEMBER_COMMAND_DELAY,
    CONF_MEMBER_OFFSET_CORRECTION,
    CONF_MEMBER_TEMP_OFFSETS,
    CONF_MIN_TEMP_OFF,
    CONF_OFF_TEMPLATE_ENABLED,
    CONF_PRESENCE_ACTION,
    CONF_PRESENCE_AWAY_DELAY,
    CONF_PRESENCE_AWAY_OFFSET,
    CONF_PRESENCE_AWAY_PRESET,
    CONF_PRESENCE_AWAY_TEMPERATURE,
    CONF_PRESENCE_MODE,
    CONF_PRESENCE_RETURN_DELAY,
    CONF_PRESENCE_SENSOR,
    CONF_PRESENCE_ZONE,
    CONF_RANGE_TEMPLATE_CONDITIONAL,
    CONF_RANGE_TEMPLATE_COOL_ENTITIES,
    CONF_RANGE_TEMPLATE_DEADBAND_ACTION,
    CONF_RANGE_TEMPLATE_ENABLED,
    CONF_RANGE_TEMPLATE_HEAT_ENTITIES,
    CONF_RANGE_TEMPLATE_HUMIDITY_ACTION,
    CONF_RANGE_TEMPLATE_HUMIDITY_DEACTIVATION_DELAY,
    CONF_RANGE_TEMPLATE_HUMIDITY_ENABLED,
    CONF_RANGE_TEMPLATE_HUMIDITY_HYSTERESIS,
    CONF_RETAIN_SERVICE_CHANGES_PRESETS,
    CONF_RETAIN_SERVICE_CHANGES_SCHEDULE,
    CONF_RETRY_ATTEMPTS,
    CONF_RETRY_DELAY,
    CONF_ROOM_OPEN_DELAY,
    CONF_ROOM_SENSOR,
    CONF_SCHEDULE_BYPASS_ENTITY,
    CONF_SCHEDULE_ENTITY,
    CONF_SCHEDULE_FALLBACK_PAYLOAD,
    CONF_SCHEDULE_HOLD_DURATION,
    CONF_SWITCH_ACTION,
    CONF_SWITCH_TEMPERATURE,
    CONF_SYNC_ATTRS,
    CONF_SYNC_MODE,
    CONF_TEMP_CALIBRATION_MODE,
    CONF_TEMP_CURRENT_AVG,
    CONF_TEMP_INVERTED_OFFSET_TARGETS,
    CONF_TEMP_SENSORS,
    CONF_TEMP_TARGET_AVG,
    CONF_TEMP_TARGET_ROUND,
    CONF_TEMP_UPDATE_TARGETS,
    CONF_TEMP_USE_MASTER,
    CONF_UNION_OUT_OF_BOUNDS_ACTION,
    CONF_UNION_UNSUPPORTED_HVAC_ACTION,
    CONF_WINDOW_ACTION,
    CONF_WINDOW_ADOPT_MANUAL_CHANGES,
    CONF_WINDOW_MODE,
    CONF_WINDOW_RESTORE_SCOPE,
    CONF_WINDOW_TEMPERATURE,
    CONF_ZONE_OPEN_DELAY,
    CONF_ZONE_SENSOR,
    DEFAULT_CLOSE_DELAY,
    DEFAULT_DEBOUNCE_DELAY,
    DEFAULT_GRACE_PERIOD,
    DEFAULT_NAME,
    DEFAULT_RANGE_TEMPLATE_HUMIDITY_ACTION,
    DEFAULT_RANGE_TEMPLATE_HUMIDITY_DEACTIVATION_DELAY,
    DEFAULT_RANGE_TEMPLATE_HUMIDITY_HYSTERESIS,
    DEFAULT_ROOM_OPEN_DELAY,
    DEFAULT_ZONE_OPEN_DELAY,
    DOMAIN,
    MAX_SCHEDULE_HOLD_DURATION,
    SYNC_TARGET_ATTRS,
    AdoptManualChanges,
    AverageOption,
    CalibrationMode,
    FeatureStrategy,
    HvacModeStrategy,
    IsolationActionType,
    IsolationTrigger,
    PresenceAction,
    PresenceMode,
    PresenceOffRespect,
    RangeTemplateDeadbandAction,
    RangeTemplateHumidityAction,
    RoundOption,
    SwitchAction,
    SyncMode,
    UnionOutOfBoundsAction,
    UnsupportedHvacAction,
    WindowControlAction,
    WindowControlMode,
    WindowRestoreScope,
)
from .initialization import filter_cgh_entities
from .state import available_state


class ClimateGroupHelperConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Climate Group."""

    VERSION = 16

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> ClimateGroupHelperOptionsFlow:
        """Create the options flow."""
        return ClimateGroupHelperOptionsFlow(config_entry)

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            if not user_input.get(CONF_ENTITIES):
                errors[CONF_ENTITIES] = "no_entities"

            # A whitespace-only name collapses to an empty unique_id below.
            if not user_input.get(CONF_NAME, "").strip():
                errors[CONF_NAME] = "empty_name"

            if not errors:
                await self.async_set_unique_id(
                    user_input[CONF_NAME].strip().lower().replace(" ", "_")
                )
                self._abort_if_unique_id_configured()

                return self.async_create_entry(
                    title=user_input[CONF_NAME], data={}, options=user_input
                )

        setup_schema = vol.Schema(
            {
                vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                vol.Required(CONF_ENTITIES): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        domain=CLIMATE_DOMAIN,
                        multiple=True,
                    )
                ),
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=setup_schema,
            errors=errors,
        )


class ClimateGroupHelperOptionsFlow(config_entries.OptionsFlow):
    """Climate Group options flow."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self._config_entry = config_entry
        # Placeholder values only — `_update_dynamic_limits()` recomputes both
        # in the system unit before any form is built (`self.hass` is not
        # available yet at this point).
        self._min_temp: float = DEFAULT_MIN_TEMP
        self._max_temp: float = DEFAULT_MAX_TEMP
        self._refresh_hint_shown = False
        self._preset_collision_warning_shown = False
        self._from_adv_mode: bool = bool(
            config_entry.options.get(CONF_ADVANCED_MODE, False)
        )
        self._isolation_rule_count: str = str(
            config_entry.options.get(CONF_ISOLATION_RULES_COUNT, "1")
        )

    @property
    def _temp_unit(self) -> str:
        """Return the system temperature unit for slider labels.

        A hard-coded °C mislabels every temperature slider in Fahrenheit
        setups: the member limits below already come in system units, so the
        scale would be °F while the label claims °C.
        """
        return self.hass.config.units.temperature_unit

    def _default_temp_limits(self) -> tuple[float, float]:
        """Return the HA climate defaults converted to the system unit.

        `DEFAULT_MIN_TEMP`/`DEFAULT_MAX_TEMP` are Celsius constants; HA core
        converts them the same way for entities without explicit limits.
        """
        unit = self._temp_unit
        return (
            TemperatureConverter.convert(
                DEFAULT_MIN_TEMP, UnitOfTemperature.CELSIUS, unit
            ),
            TemperatureConverter.convert(
                DEFAULT_MAX_TEMP, UnitOfTemperature.CELSIUS, unit
            ),
        )

    def _update_dynamic_limits(self, config: dict[str, Any]) -> None:
        """Calculate dynamic temperature limits from the members being rendered."""
        default_min, default_max = self._default_temp_limits()
        self._min_temp = default_min
        self._max_temp = default_max

        # Limits come from the config currently shown, not the stored options: a
        # re-render after a rejected save or a member change carries the edited
        # list, and bounding the sliders against stale members is wrong.
        entities = config.get(CONF_ENTITIES)
        if entities:
            valid_states = [
                state
                for entity_id in entities
                if (state := available_state(self.hass.states.get(entity_id)))
            ]
            if valid_states:
                # Min = Highest minimum
                try:
                    min_temps = [
                        float(state.attributes.get(ATTR_MIN_TEMP, default_min))
                        for state in valid_states
                    ]
                    if min_temps:
                        self._min_temp = max(min_temps)
                except (ValueError, TypeError):
                    pass

                # Max = Lowest maximum
                try:
                    max_temps = [
                        float(state.attributes.get(ATTR_MAX_TEMP, default_max))
                        for state in valid_states
                    ]
                    if max_temps:
                        self._max_temp = min(max_temps)
                except (ValueError, TypeError):
                    pass

        # Disjoint member ranges invert the intersection (highest minimum above
        # lowest maximum). HA's NumberSelector rejects every value against an
        # inverted range, which would make the window/away temperature fields
        # unsaveable — fall back to the default range.
        if self._min_temp > self._max_temp:
            self._min_temp = default_min
            self._max_temp = default_max

    def _within_limits(self, value: float | None) -> float | None:
        """Clamp a stored setpoint into the current slider range.

        The limits follow the members as they are now, the stored value was set
        against whatever they were. The form submits what it shows, and the
        selector rejects a value outside its range — shown as stored, it would
        fail every save until the user touched the slider.
        """
        if value is None:
            return None
        return min(max(value, self._min_temp), self._max_temp)

    def _normalize_options(
        self, user_input: dict[str, Any], refresh: bool = False
    ) -> dict[str, Any]:
        """Normalize and clean up options based on dependencies."""
        # Start with current config and overlay flat inputs
        current_config = {**self._config_entry.options, **user_input}
        # refresh=True means advanced sections weren't rendered — skip deletion guards.
        advanced_mode = bool(user_input.get(CONF_ADVANCED_MODE)) and not refresh
        # Section rendered? Its own required field is in user_input exactly then.
        # Never infer from the member count — that is stale across a rejected-save
        # round-trip, and it changes within the save itself when the group shrinks
        # below two members.
        rendered_isolation = CONF_ISOLATION_RULES_COUNT in user_input
        rendered_offsets = CONF_MEMBER_OFFSET_CORRECTION in user_input

        # Optional entity selectors return no key when cleared (suggested_value pattern) —
        # explicitly remove stale values so deletion is not silently ignored.
        if advanced_mode:
            for key in [
                CONF_ISOLATION_SENSOR,
                "isolation_rule_1_sensor",
                "isolation_rule_2_sensor",
                "isolation_rule_3_sensor",
                "isolation_rule_4_sensor",
                "isolation_rule_1_action_preset_mode",
                "isolation_rule_2_action_preset_mode",
                "isolation_rule_3_action_preset_mode",
                "isolation_rule_4_action_preset_mode",
                CONF_PRESENCE_AWAY_PRESET,
                CONF_PRESENCE_AWAY_TEMPERATURE,
                CONF_PRESENCE_SENSOR,
                CONF_PRESENCE_ZONE,
                CONF_ROOM_SENSOR,
                CONF_SCHEDULE_BYPASS_ENTITY,
                CONF_SCHEDULE_ENTITY,
                CONF_WINDOW_TEMPERATURE,
                CONF_ZONE_SENSOR,
            ]:
                if key not in user_input or user_input.get(key) is None:
                    current_config.pop(key, None)

            # Optional text fields return no key when cleared in the UI (same
            # suggested_value pattern as the entity selectors above) — a previously
            # stored value must be removed even when the key is absent, otherwise
            # deleting the field is silently ignored.
            fallback_val = user_input.get(CONF_SCHEDULE_FALLBACK_PAYLOAD)
            if (
                CONF_SCHEDULE_FALLBACK_PAYLOAD not in user_input
                or not fallback_val
                or (isinstance(fallback_val, str) and not fallback_val.strip())
            ):
                current_config.pop(CONF_SCHEDULE_FALLBACK_PAYLOAD, None)

            presets_val = user_input.get(CONF_GROUP_PRESETS)
            if (
                CONF_GROUP_PRESETS not in user_input
                or not presets_val
                or (isinstance(presets_val, str) and not presets_val.strip())
            ):
                current_config.pop(CONF_GROUP_PRESETS, None)

        # Master Entity Logic
        # Explicitly check for empty/None in input to allow deletion
        new_master = user_input.get(CONF_MASTER_ENTITY)

        if new_master:
            current_config[CONF_MASTER_ENTITY] = new_master
        elif not refresh:
            # Clean up all master-dependent keys. Gated on `not refresh`, not
            # `advanced_mode`: unlike a plain sensor value (window/presence),
            # which is deliberately left "hibernated" across an Advanced->Simple
            # round-trip, a removed master must not survive it — it carries active
            # side effects (MASTER_LOCK sync mode, use_master display) that would
            # otherwise silently reactivate once Advanced Mode returns.
            # An Advanced->Simple downgrade's *final* save has advanced_mode=False
            # (the Simple form has no master field either), so gating this on
            # advanced_mode skipped it on exactly the save meant to run it.
            current_config.pop(CONF_MASTER_ENTITY, None)
            current_config.pop(CONF_TEMP_USE_MASTER, None)
            current_config.pop(CONF_HUMIDITY_USE_MASTER, None)
            # Downgrade master-dependent settings
            if current_config.get(CONF_SYNC_MODE) == SyncMode.MASTER_LOCK:
                current_config[CONF_SYNC_MODE] = SyncMode.LOCK.value
            if (
                current_config.get(CONF_WINDOW_ADOPT_MANUAL_CHANGES)
                == AdoptManualChanges.MASTER_ONLY
            ):
                current_config[CONF_WINDOW_ADOPT_MANUAL_CHANGES] = (
                    AdoptManualChanges.OFF.value
                )

        # Temperature/Humidity Calibration logic
        if not current_config.get(CONF_TEMP_SENSORS) and advanced_mode:
            current_config.pop(CONF_TEMP_UPDATE_TARGETS, None)
            current_config.pop(CONF_TEMP_INVERTED_OFFSET_TARGETS, None)
        if not current_config.get(CONF_HUMIDITY_SENSORS) and advanced_mode:
            current_config.pop(CONF_HUMIDITY_UPDATE_TARGETS, None)

        # Window Control logic
        if (
            not current_config.get(CONF_ROOM_SENSOR)
            and not current_config.get(CONF_ZONE_SENSOR)
            and advanced_mode
        ):
            current_config[CONF_WINDOW_MODE] = WindowControlMode.DISABLED.value

        # Presence Control logic
        if not current_config.get(CONF_PRESENCE_SENSOR) and advanced_mode:
            current_config[CONF_PRESENCE_MODE] = PresenceMode.DISABLED.value

        # Isolation logic: assemble CONF_ISOLATION_RULES from the slot keys.
        # Slot keys only exist transiently in the rendered form (never persisted to
        # options), so this must only run while the isolation section was actually
        # rendered — otherwise an unrelated save (e.g. simple-mode form, or advanced
        # mode with fewer than 2 members — _section_factory_isolation's own render
        # gate) would find no slot keys and silently wipe previously saved rules.
        valid_members = set(current_config.get(CONF_ENTITIES, []))
        if advanced_mode and rendered_isolation:
            # rule_count comes as string from SelectSelector — keep as string for round-trip safety,
            # use int only for range() logic
            raw_count = current_config.get(CONF_ISOLATION_RULES_COUNT, "1")
            try:
                rule_count = max(1, min(4, int(raw_count)))
            except (TypeError, ValueError):
                rule_count = 1
                current_config[CONF_ISOLATION_RULES_COUNT] = "1"
            current_config[CONF_ISOLATION_RULES_COUNT] = str(rule_count)
            # By slot, from BEFORE this save — same lookup the section factory
            # uses to render the form. Needed below to tell a targeted
            # MEMBER_OFF rule whose target left the group (empty before the
            # form ever rendered it) apart from one the user emptied on this
            # submit — the submitted field looks identical in both cases,
            # since the render already filtered it against valid_members.
            saved_rules_by_slot: dict[int, dict[str, Any]] = {}
            for index, saved_rule in enumerate(
                self._config_entry.options.get(CONF_ISOLATION_RULES, []), start=1
            ):
                saved_rules_by_slot.setdefault(saved_rule.get(CONF_ISOLATION_SLOT, index), saved_rule)
            rules: list[dict[str, Any]] = []
            for index in range(1, rule_count + 1):
                slot_trigger = current_config.get(f"isolation_rule_{index}_trigger", IsolationTrigger.DISABLED)
                if slot_trigger == IsolationTrigger.DISABLED:
                    continue
                rule: dict[str, Any] = {
                    # The loop variable IS the slot number. Stored with the rule
                    # because the list position stops matching it as soon as one
                    # rule is deleted — everything behind it moves up a slot.
                    CONF_ISOLATION_SLOT: index,
                    CONF_ISOLATION_TRIGGER: slot_trigger,
                    CONF_ISOLATION_ACTION_TYPE: current_config.get(
                        f"isolation_rule_{index}_action_type", IsolationActionType.HVAC_MODE.value
                    ),
                    CONF_ISOLATION_ACTION_HVAC_MODE: current_config.get(
                        f"isolation_rule_{index}_action_hvac_mode", HVACMode.OFF.value
                    ),
                    CONF_ISOLATION_ACTION_PRESET_MODE: current_config.get(
                        f"isolation_rule_{index}_action_preset_mode"
                    ),
                }
                entities = [
                    entity for entity in current_config.get(f"isolation_rule_{index}_entities", [])
                    if entity in valid_members
                ]
                if slot_trigger == IsolationTrigger.SENSOR:
                    sensor = current_config.get(f"isolation_rule_{index}_sensor")
                    if not sensor:
                        continue  # no sensor configured — skip rule
                    rule[CONF_ISOLATION_SENSOR] = sensor
                    rule[CONF_ISOLATION_ENTITIES] = entities
                    rule[CONF_ISOLATION_ACTIVATE_DELAY] = current_config.get(f"isolation_rule_{index}_activate_delay", 0)
                    rule[CONF_ISOLATION_RESTORE_DELAY] = current_config.get(f"isolation_rule_{index}_restore_delay", 0)
                elif slot_trigger == IsolationTrigger.HVAC_MODE:
                    hvac_modes = current_config.get(f"isolation_rule_{index}_hvac_modes", [])
                    if not hvac_modes:
                        continue  # no modes configured — skip rule
                    rule[CONF_ISOLATION_TRIGGER_HVAC_MODES] = hvac_modes
                    rule[CONF_ISOLATION_ENTITIES] = entities
                    rule[CONF_ISOLATION_ACTIVATE_DELAY] = current_config.get(f"isolation_rule_{index}_activate_delay", 0)
                    rule[CONF_ISOLATION_RESTORE_DELAY] = current_config.get(f"isolation_rule_{index}_restore_delay", 0)
                elif slot_trigger == IsolationTrigger.MEMBER_OFF:
                    # MEMBER_OFF: no sensor/hvac_modes, no delays.
                    # An empty entity list reads as "watch every member", so a rule that was
                    # never targeted stays empty — materialising it into the members present at
                    # save time would leave a member added later uncovered while the form still
                    # showed "all members".
                    #
                    # A rule that WAS targeted but submits empty is dropped, the same way
                    # `apply_config` drops it: the render already filtered the default against
                    # valid_members, so the submit cannot tell a target that left the group from
                    # a field cleared by hand, and either way it must not silently widen to
                    # "all members". Selecting every member explicitly is the only way back there.
                    was_targeted = bool(saved_rules_by_slot.get(index, {}).get(CONF_ISOLATION_ENTITIES))
                    if was_targeted and not entities:
                        continue
                    rule[CONF_ISOLATION_ENTITIES] = entities
                    rule[CONF_ISOLATION_ACTIVATE_DELAY] = 0
                    rule[CONF_ISOLATION_RESTORE_DELAY] = 0
                rules.append(rule)

            # Rules beyond the chosen count are hidden, not deleted: keep the
            # previously saved ones so a later count increase reveals the old
            # rules again (matches the "reveal or hide" UI description). Only
            # the visible slots were rebuilt above.
            #
            # Selected by slot number, not by list position: a rule deleted in a
            # visible slot shortens the list, and a tail slice would then pull a
            # hidden rule into the visible range — instantiating a rule the user
            # never revealed. Rules without the field fall back to their list
            # position, which is what it meant before the migration filled it in.
            hidden_rules = [
                rule for index, rule in enumerate(current_config.get(CONF_ISOLATION_RULES, []), start=1)
                if rule.get(CONF_ISOLATION_SLOT, index) > rule_count
            ]
            current_config[CONF_ISOLATION_RULES] = rules + hidden_rules

        # Remove all slot keys and legacy flat isolation keys from stored config
        for index in range(1, 5):
            for suffix in (
                "trigger", "sensor", "hvac_modes", "entities", "activate_delay", "restore_delay",
                "action_type", "action_hvac_mode", "action_preset_mode"
            ):
                current_config.pop(f"isolation_rule_{index}_{suffix}", None)
        for legacy_key in (
            CONF_ISOLATION_TRIGGER, CONF_ISOLATION_SENSOR, CONF_ISOLATION_TRIGGER_HVAC_MODES,
            CONF_ISOLATION_ENTITIES, CONF_ISOLATION_ACTIVATE_DELAY, CONF_ISOLATION_RESTORE_DELAY,
        ):
            current_config.pop(legacy_key, None)

        # Collect per-member temperature offsets from form fields
        offset_map: dict[str, float] = {}
        for key in list(current_config.keys()):
            if (
                isinstance(key, str)
                and key.startswith("Offset: ")
                and key.endswith(")")
            ):
                # Extract entity_id from between the last parenthesis
                try:
                    entity_id = key.rsplit("(", 1)[-1].rstrip(")")
                    val = current_config.pop(key)
                    if val and val != 0.0:
                        offset_map[entity_id] = float(val)
                except IndexError:
                    pass
        if offset_map:
            current_config[CONF_MEMBER_TEMP_OFFSETS] = offset_map
        elif advanced_mode and rendered_offsets:
            # Only clear when the section was actually rendered — it is omitted
            # below two members, and a save in that state carries no offset
            # fields, indistinguishable from "user zeroed them all" otherwise.
            current_config.pop(CONF_MEMBER_TEMP_OFFSETS, None)

        # Range Template logic. Only clear when the section was actually rendered
        # (CONF_RANGE_TEMPLATE_ENABLED present in user_input) — the factory omits the
        # section entirely when no member needs it (e.g. all members natively support
        # heat_cool), and a save in that state must not wipe a saved legacy config.
        if advanced_mode and CONF_RANGE_TEMPLATE_ENABLED in user_input:
            if not user_input.get(CONF_RANGE_TEMPLATE_ENABLED, False):
                current_config.pop(CONF_RANGE_TEMPLATE_ENABLED, None)
                current_config.pop(CONF_RANGE_TEMPLATE_DEADBAND_ACTION, None)
                current_config.pop(CONF_RANGE_TEMPLATE_HEAT_ENTITIES, None)
                current_config.pop(CONF_RANGE_TEMPLATE_COOL_ENTITIES, None)
                current_config.pop(CONF_RANGE_TEMPLATE_HUMIDITY_ENABLED, None)
                current_config.pop(CONF_RANGE_TEMPLATE_HUMIDITY_ACTION, None)
                current_config.pop(CONF_RANGE_TEMPLATE_HUMIDITY_HYSTERESIS, None)
                current_config.pop(CONF_RANGE_TEMPLATE_HUMIDITY_DEACTIVATION_DELAY, None)
                current_config.pop(CONF_RANGE_TEMPLATE_CONDITIONAL, None)
            elif not user_input.get(CONF_RANGE_TEMPLATE_HUMIDITY_ENABLED, False):
                current_config.pop(CONF_RANGE_TEMPLATE_HUMIDITY_ACTION, None)
                current_config.pop(CONF_RANGE_TEMPLATE_HUMIDITY_HYSTERESIS, None)
                current_config.pop(CONF_RANGE_TEMPLATE_HUMIDITY_DEACTIVATION_DELAY, None)
            if not user_input.get(CONF_OFF_TEMPLATE_ENABLED, False):
                current_config.pop(CONF_OFF_TEMPLATE_ENABLED, None)

        return current_config

    def _section_factory_members(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for members section."""
        master_fields = {}
        if config.get(CONF_ADVANCED_MODE, False):
            members = list(config.get(CONF_ENTITIES, []))
            stored_master = config.get(CONF_MASTER_ENTITY)
            include_entities = list(members)
            if stored_master and stored_master not in include_entities:
                include_entities.append(stored_master)
            master_fields = {
                vol.Optional(
                    CONF_MASTER_ENTITY,
                    description={"suggested_value": stored_master},
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(
                        domain=CLIMATE_DOMAIN,
                        include_entities=include_entities,
                    )
                ),
            }

        return {
            vol.Required("members_section"): section(  # type: ignore[dict-item]
                vol.Schema(
                    {  # type: ignore[misc]
                        vol.Required(
                            CONF_ENTITIES, default=config.get(CONF_ENTITIES, [])
                        ): selector.EntitySelector(
                            selector.EntitySelectorConfig(
                                domain=CLIMATE_DOMAIN, multiple=True
                            )
                        ),
                        **master_fields,
                        vol.Required(
                            CONF_HVAC_MODE_STRATEGY,
                            default=config.get(
                                CONF_HVAC_MODE_STRATEGY, HvacModeStrategy.NORMAL
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[
                                    HvacModeStrategy.NORMAL,
                                    HvacModeStrategy.OFF_PRIORITY,
                                    HvacModeStrategy.AUTO,
                                ],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="hvac_mode_strategy",
                            )
                        ),
                        vol.Required(
                            CONF_FEATURE_STRATEGY,
                            default=config.get(
                                CONF_FEATURE_STRATEGY, FeatureStrategy.INTERSECTION
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[
                                    FeatureStrategy.INTERSECTION,
                                    FeatureStrategy.UNION,
                                ],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="feature_strategy",
                            )
                        ),
                        vol.Required(
                            CONF_UNION_OUT_OF_BOUNDS_ACTION,
                            default=config.get(
                                CONF_UNION_OUT_OF_BOUNDS_ACTION,
                                UnionOutOfBoundsAction.OFF,
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[
                                    UnionOutOfBoundsAction.OFF,
                                    UnionOutOfBoundsAction.CLAMP,
                                ],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="union_out_of_bounds_action",
                            )
                        ),
                        vol.Required(
                            CONF_UNION_UNSUPPORTED_HVAC_ACTION,
                            default=config.get(
                                CONF_UNION_UNSUPPORTED_HVAC_ACTION,
                                UnsupportedHvacAction.IGNORE,
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[
                                    UnsupportedHvacAction.IGNORE,
                                    UnsupportedHvacAction.OFF,
                                ],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="union_unsupported_hvac_action",
                            )
                        ),
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _entity_options(self, entity_ids: list[str]) -> list[dict[str, str]]:
        """Dropdown options labelled "Friendly Name (entity_id)"."""
        options = []
        for entity_id in entity_ids:
            state = self.hass.states.get(entity_id)
            name = state.attributes.get("friendly_name", entity_id) if state else entity_id
            options.append({"value": entity_id, "label": f"{name} ({entity_id})"})
        return options

    def _section_factory_temperature(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for temperature section."""
        master_fields = {}
        if config.get(CONF_MASTER_ENTITY):
            master_fields = {
                vol.Optional(
                    CONF_TEMP_USE_MASTER,
                    default=config.get(CONF_TEMP_USE_MASTER, False),
                ): selector.BooleanSelector()
            }

        advanced_fields = {}
        if config.get(CONF_ADVANCED_MODE, False):
            # Offered from the saved update targets: a value outside the options
            # makes HA reject the whole form, so the default is cut to them too.
            update_targets = config.get(CONF_TEMP_UPDATE_TARGETS, [])
            advanced_fields = {
                vol.Optional(
                    CONF_MIN_TEMP_OFF, default=config.get(CONF_MIN_TEMP_OFF, False)
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_TEMP_SENSORS, default=config.get(CONF_TEMP_SENSORS, [])
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=SENSOR_DOMAIN, multiple=True)
                ),
                vol.Optional(
                    CONF_TEMP_UPDATE_TARGETS,
                    default=config.get(CONF_TEMP_UPDATE_TARGETS, []),
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=NUMBER_DOMAIN, multiple=True)
                ),
                vol.Required(
                    CONF_TEMP_CALIBRATION_MODE,
                    default=config.get(
                        CONF_TEMP_CALIBRATION_MODE, CalibrationMode.ABSOLUTE
                    ),
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[opt.value for opt in CalibrationMode],
                        mode=selector.SelectSelectorMode.DROPDOWN,
                        translation_key="temp_calibration_mode",
                    )
                ),
                vol.Optional(
                    CONF_TEMP_INVERTED_OFFSET_TARGETS,
                    default=[
                        entity_id
                        for entity_id in config.get(CONF_TEMP_INVERTED_OFFSET_TARGETS, [])
                        if entity_id in update_targets
                    ],
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=self._entity_options(update_targets),  # type: ignore[typeddict-item]
                        multiple=True,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                ),
                vol.Optional(
                    CONF_CALIBRATION_HEARTBEAT,
                    default=config.get(CONF_CALIBRATION_HEARTBEAT, 0),
                ): selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=0,
                        max=480,
                        step=1,
                        unit_of_measurement="min",
                        mode=selector.NumberSelectorMode.SLIDER,
                    )
                ),
                vol.Optional(
                    CONF_CALIBRATION_IGNORE_OFF,
                    default=config.get(CONF_CALIBRATION_IGNORE_OFF, False),
                ): selector.BooleanSelector(),
                vol.Optional(
                    CONF_IGNORE_OFF_MEMBERS_TEMPERATURE,
                    default=config.get(CONF_IGNORE_OFF_MEMBERS_TEMPERATURE, False),
                ): selector.BooleanSelector(),
            }

        return {
            vol.Required("temperature_section"): section(  # type: ignore[dict-item]
                vol.Schema(
                    {  # type: ignore[misc]
                        vol.Required(
                            CONF_TEMP_TARGET_AVG,
                            default=config.get(
                                CONF_TEMP_TARGET_AVG, AverageOption.MEAN
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in AverageOption],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="temp_target_avg",
                            )
                        ),
                        **master_fields,
                        vol.Required(
                            CONF_TEMP_TARGET_ROUND,
                            default=config.get(
                                CONF_TEMP_TARGET_ROUND, RoundOption.NONE
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in RoundOption],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="temp_target_round",
                            )
                        ),
                        vol.Required(
                            CONF_TEMP_CURRENT_AVG,
                            default=config.get(
                                CONF_TEMP_CURRENT_AVG, AverageOption.MEAN
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in AverageOption],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="temp_current_avg",
                            )
                        ),
                        **advanced_fields,
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _section_factory_humidity(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for humidity section."""
        master_fields = {}
        if config.get(CONF_MASTER_ENTITY):
            master_fields = {
                vol.Optional(
                    CONF_HUMIDITY_USE_MASTER,
                    default=config.get(CONF_HUMIDITY_USE_MASTER, False),
                ): selector.BooleanSelector()
            }

        advanced_fields = {}
        if config.get(CONF_ADVANCED_MODE, False):
            advanced_fields = {
                vol.Optional(
                    CONF_HUMIDITY_SENSORS, default=config.get(CONF_HUMIDITY_SENSORS, [])
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=SENSOR_DOMAIN, multiple=True)
                ),
                vol.Optional(
                    CONF_HUMIDITY_UPDATE_TARGETS,
                    default=config.get(CONF_HUMIDITY_UPDATE_TARGETS, []),
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=NUMBER_DOMAIN, multiple=True)
                ),
            }

        return {
            vol.Required("humidity_section"): section(  # type: ignore[dict-item]
                vol.Schema(
                    {  # type: ignore[misc]
                        vol.Required(
                            CONF_HUMIDITY_TARGET_AVG,
                            default=config.get(
                                CONF_HUMIDITY_TARGET_AVG, AverageOption.MEAN
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in AverageOption],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="humidity_target_avg",
                            )
                        ),
                        **master_fields,
                        vol.Required(
                            CONF_HUMIDITY_TARGET_ROUND,
                            default=config.get(
                                CONF_HUMIDITY_TARGET_ROUND, RoundOption.NONE
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in RoundOption],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="humidity_target_round",
                            )
                        ),
                        vol.Required(
                            CONF_HUMIDITY_CURRENT_AVG,
                            default=config.get(
                                CONF_HUMIDITY_CURRENT_AVG, AverageOption.MEAN
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in AverageOption],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="humidity_current_avg",
                            )
                        ),
                        **advanced_fields,
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _section_factory_sync(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for sync section."""
        sync_options = [opt.value for opt in SyncMode if opt != SyncMode.MASTER_LOCK]
        if config.get(CONF_MASTER_ENTITY):
            sync_options.append(SyncMode.MASTER_LOCK.value)

        return {
            vol.Required("sync_section"): section(  # type: ignore[dict-item]
                vol.Schema(
                    {
                        vol.Required(
                            CONF_SYNC_MODE,
                            default=config.get(CONF_SYNC_MODE, SyncMode.DISABLED),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=sync_options,
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="sync_mode",
                            )
                        ),
                        vol.Required(
                            CONF_SYNC_ATTRS,
                            default=config.get(CONF_SYNC_ATTRS, SYNC_TARGET_ATTRS),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=SYNC_TARGET_ATTRS,
                                mode=selector.SelectSelectorMode.LIST,
                                multiple=True,
                                translation_key="sync_attributes",
                            )
                        ),
                        vol.Optional(
                            CONF_IGNORE_OFF_MEMBERS_SYNC,
                            default=config.get(CONF_IGNORE_OFF_MEMBERS_SYNC, False),
                        ): selector.BooleanSelector(),
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _section_factory_window_control(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for window control section."""
        adopt_options = [AdoptManualChanges.OFF.value, AdoptManualChanges.ALL.value]
        if config.get(CONF_MASTER_ENTITY):
            adopt_options = [opt.value for opt in AdoptManualChanges]

        # Default/Migration logic for window manual changes
        adopt_val = config.get(CONF_WINDOW_ADOPT_MANUAL_CHANGES)
        if isinstance(adopt_val, bool):
            adopt_val = AdoptManualChanges.ALL if adopt_val else AdoptManualChanges.OFF
        try:
            adopt_val = AdoptManualChanges(str(adopt_val))
        except ValueError:
            adopt_val = AdoptManualChanges.OFF

        return {
            vol.Required("window_section"): section(  # type: ignore[dict-item]
                vol.Schema(
                    {
                        vol.Required(
                            CONF_WINDOW_MODE,
                            default=config.get(
                                CONF_WINDOW_MODE, WindowControlMode.DISABLED
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in WindowControlMode],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="window_mode",
                            )
                        ),
                        vol.Required(
                            CONF_WINDOW_ADOPT_MANUAL_CHANGES, default=adopt_val
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=adopt_options,
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="window_adopt_manual_changes",
                            )
                        ),
                        vol.Required(
                            CONF_WINDOW_ACTION,
                            default=config.get(
                                CONF_WINDOW_ACTION, WindowControlAction.OFF
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in WindowControlAction],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="window_action",
                            )
                        ),
                        vol.Optional(
                            CONF_WINDOW_TEMPERATURE,
                            description={
                                "suggested_value": self._within_limits(
                                    config.get(CONF_WINDOW_TEMPERATURE)
                                )
                            },
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=self._min_temp,
                                max=self._max_temp,
                                step=0.5,
                                unit_of_measurement=self._temp_unit,
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Required(
                            CONF_WINDOW_RESTORE_SCOPE,
                            default=config.get(
                                CONF_WINDOW_RESTORE_SCOPE, WindowRestoreScope.FULL
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in WindowRestoreScope],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="window_restore_scope",
                            )
                        ),
                        vol.Optional(
                            CONF_ROOM_SENSOR,
                            description={
                                "suggested_value": config.get(CONF_ROOM_SENSOR)
                            },
                        ): selector.EntitySelector(
                            selector.EntitySelectorConfig(
                                domain=["binary_sensor", "input_boolean", "cover"]
                            )
                        ),
                        vol.Optional(
                            CONF_ZONE_SENSOR,
                            description={
                                "suggested_value": config.get(CONF_ZONE_SENSOR)
                            },
                        ): selector.EntitySelector(
                            selector.EntitySelectorConfig(
                                domain=["binary_sensor", "input_boolean", "cover"]
                            )
                        ),
                        vol.Optional(
                            CONF_ROOM_OPEN_DELAY,
                            default=config.get(
                                CONF_ROOM_OPEN_DELAY, DEFAULT_ROOM_OPEN_DELAY
                            ),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=120,
                                step=1,
                                unit_of_measurement="s",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_ZONE_OPEN_DELAY,
                            default=config.get(
                                CONF_ZONE_OPEN_DELAY, DEFAULT_ZONE_OPEN_DELAY
                            ),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=1,
                                max=900,
                                step=5,
                                unit_of_measurement="s",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_CLOSE_DELAY,
                            default=config.get(CONF_CLOSE_DELAY, DEFAULT_CLOSE_DELAY),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=300,
                                step=1,
                                unit_of_measurement="s",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _native_member_presets(self, config: dict[str, Any]) -> list[str]:
        """Return the deduplicated preset modes the configured members natively advertise.

        For a selector whose value goes straight to one physical member (e.g.
        the isolation pre-action's `set_preset_mode`, or the collision check
        against group presets) — never for a group-level selector, which must
        also see virtual group presets (`_group_level_preset_options`).
        """
        presets: list[str] = []
        seen: set[str] = set()
        for entity_id in config.get(CONF_ENTITIES, []):
            if state := self.hass.states.get(entity_id):
                for mode in state.attributes.get(ATTR_PRESET_MODES, []):
                    if mode not in seen:
                        seen.add(mode)
                        presets.append(mode)
        return presets

    def _group_level_preset_options(
        self, config: dict[str, Any], configured_value: str | None = None
    ) -> list[str]:
        """Return preset options for a selector whose value acts on the *group*.

        Unlike a member-targeted preset (`_native_member_presets`) — sent
        straight to one device, which only ever understands its own native
        presets — a group-level selection is resolved by `PresetManager`,
        which understands virtual group presets too. Those belong in its
        options on top of the native ones.
        """
        available_presets = self._native_member_presets(config)
        seen = set(available_presets)

        # Group presets are virtual — no member ever advertises them — so they
        # need their own read here. Tolerant on purpose: this only renders the
        # dropdown, and the submit-time validation elsewhere already rejects
        # invalid YAML, so a parse failure here should just contribute no
        # extra names rather than break the form.
        group_presets_raw = config.get(CONF_GROUP_PRESETS)
        if group_presets_raw and isinstance(group_presets_raw, str):
            try:
                parsed_group_presets = yaml.safe_load(group_presets_raw)
            except yaml.YAMLError:
                parsed_group_presets = None
            if isinstance(parsed_group_presets, dict):
                for name in parsed_group_presets:
                    if isinstance(name, str) and name not in seen:
                        seen.add(name)
                        available_presets.append(name)

        # As in the isolation rule options: a configured value must stay selectable
        # while the member offering it is offline, or HA rejects the form on save.
        if configured_value and configured_value not in seen:
            available_presets.append(configured_value)

        return available_presets

    def _section_factory_presence(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for presence control section."""

        # Group-level selector: understands virtual group presets too, on top
        # of what the members natively advertise.
        available_presets = self._group_level_preset_options(
            config, config.get(CONF_PRESENCE_AWAY_PRESET)
        )

        return {
            vol.Required("presence_section"): section(  # type: ignore[dict-item]
                vol.Schema(
                    {
                        vol.Required(
                            CONF_PRESENCE_MODE,
                            default=config.get(
                                CONF_PRESENCE_MODE, PresenceMode.DISABLED
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in PresenceMode],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="presence_mode",
                            )
                        ),
                        vol.Optional(
                            CONF_PRESENCE_SENSOR,
                            default=config.get(CONF_PRESENCE_SENSOR, []),
                        ): selector.EntitySelector(
                            selector.EntitySelectorConfig(
                                domain=[
                                    "binary_sensor",
                                    "input_boolean",
                                    "device_tracker",
                                    "person",
                                    "calendar",
                                ],
                                multiple=True,
                            )
                        ),
                        vol.Optional(
                            CONF_PRESENCE_ZONE,
                            default=config.get(CONF_PRESENCE_ZONE, []),
                        ): selector.EntitySelector(
                            selector.EntitySelectorConfig(domain="zone", multiple=True)
                        ),
                        vol.Required(
                            CONF_PRESENCE_ACTION,
                            default=config.get(
                                CONF_PRESENCE_ACTION, PresenceAction.OFF
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in PresenceAction],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="presence_action",
                            )
                        ),
                        vol.Optional(
                            CONF_PRESENCE_AWAY_OFFSET,
                            default=config.get(CONF_PRESENCE_AWAY_OFFSET, 0.0),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=-10,
                                max=10,
                                step=0.5,
                                unit_of_measurement=self._temp_unit,
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_PRESENCE_AWAY_TEMPERATURE,
                            description={
                                "suggested_value": self._within_limits(
                                    config.get(CONF_PRESENCE_AWAY_TEMPERATURE)
                                )
                            },
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=self._min_temp,
                                max=self._max_temp,
                                step=0.5,
                                unit_of_measurement=self._temp_unit,
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_PRESENCE_AWAY_PRESET,
                            description={
                                "suggested_value": config.get(CONF_PRESENCE_AWAY_PRESET)
                            },
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=available_presets,
                                mode=selector.SelectSelectorMode.DROPDOWN,
                            )
                        ),
                        vol.Optional(
                            CONF_PRESENCE_AWAY_DELAY,
                            default=config.get(CONF_PRESENCE_AWAY_DELAY, 0),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=3600,
                                step=1,
                                unit_of_measurement="s",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_PRESENCE_RETURN_DELAY,
                            default=config.get(CONF_PRESENCE_RETURN_DELAY, 0),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=3600,
                                step=1,
                                unit_of_measurement="s",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Required(
                            CONF_IGNORE_OFF_MEMBERS_PRESENCE,
                            default=config.get(
                                CONF_IGNORE_OFF_MEMBERS_PRESENCE,
                                PresenceOffRespect.DISABLED,
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in PresenceOffRespect],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="ignore_off_members_presence",
                            )
                        ),
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _section_factory_schedule(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for schedule section."""
        return {
            vol.Required("schedule_section"): section(  # type: ignore[dict-item]
                vol.Schema(
                    {
                        vol.Optional(
                            CONF_SCHEDULE_ENTITY,
                            description={
                                "suggested_value": config.get(CONF_SCHEDULE_ENTITY)
                            },
                        ): selector.EntitySelector(
                            selector.EntitySelectorConfig(
                                domain=["schedule", "calendar"]
                            )
                        ),
                        vol.Optional(
                            CONF_SCHEDULE_FALLBACK_PAYLOAD,
                            description={
                                "suggested_value": config.get(
                                    CONF_SCHEDULE_FALLBACK_PAYLOAD, ""
                                )
                            },
                        ): selector.TextSelector(
                            selector.TextSelectorConfig(multiline=True)
                        ),
                        vol.Optional(
                            CONF_SCHEDULE_BYPASS_ENTITY,
                            description={
                                "suggested_value": config.get(
                                    CONF_SCHEDULE_BYPASS_ENTITY
                                )
                            },
                        ): selector.EntitySelector(
                            selector.EntitySelectorConfig(
                                domain=["schedule", "calendar"]
                            )
                        ),
                        vol.Optional(
                            CONF_RETAIN_SERVICE_CHANGES_SCHEDULE,
                            default=config.get(CONF_RETAIN_SERVICE_CHANGES_SCHEDULE, False),
                        ): selector.BooleanSelector(),
                        vol.Optional(
                            CONF_IGNORE_OFF_MEMBERS_SCHEDULE,
                            default=config.get(CONF_IGNORE_OFF_MEMBERS_SCHEDULE, False),
                        ): selector.BooleanSelector(),
                        vol.Optional(
                            CONF_SCHEDULE_HOLD_DURATION,
                            default=config.get(CONF_SCHEDULE_HOLD_DURATION, 0),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=MAX_SCHEDULE_HOLD_DURATION,
                                step=5,
                                unit_of_measurement="min",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _section_factory_presets(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for group presets section."""
        return {
            vol.Required("presets_section"): section(  # type: ignore[dict-item]
                vol.Schema(
                    {
                        vol.Optional(
                            CONF_GROUP_PRESETS,
                            description={
                                "suggested_value": config.get(CONF_GROUP_PRESETS, "")
                            },
                        ): selector.TextSelector(
                            selector.TextSelectorConfig(multiline=True)
                        ),
                        vol.Optional(
                            CONF_RETAIN_SERVICE_CHANGES_PRESETS,
                            default=config.get(CONF_RETAIN_SERVICE_CHANGES_PRESETS, False),
                        ): selector.BooleanSelector(),
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _section_factory_temp_offsets(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for per-member temperature offset section."""
        entities = config.get(CONF_ENTITIES, [])
        if len(entities) < 2:
            return {}
        offsets = config.get(CONF_MEMBER_TEMP_OFFSETS, {})
        fields = {}
        for entity_id in entities:
            # Try to get a friendly name for a more readable UI label
            state = self.hass.states.get(entity_id)
            name = (
                state.attributes.get("friendly_name", entity_id) if state else entity_id
            )

            # Format: "Offset: Friendly Name (entity_id)" so HA displays it nicely
            key = f"Offset: {name} ({entity_id})"

            fields[vol.Optional(key, default=offsets.get(entity_id, 0.0))] = (
                selector.NumberSelector(
                    selector.NumberSelectorConfig(
                        min=-20,
                        max=20,
                        step=0.5,
                        unit_of_measurement="°",
                        mode=selector.NumberSelectorMode.SLIDER,
                    )
                )
            )
        fields[
            vol.Optional(
                CONF_MEMBER_OFFSET_CORRECTION,
                default=config.get(CONF_MEMBER_OFFSET_CORRECTION, True),
            )
        ] = selector.BooleanSelector()  # type: ignore[assignment]
        return {
            vol.Required("temp_offsets_section"): section(  # type: ignore[dict-item]
                vol.Schema(fields), {"collapsed": not config.get(CONF_EXPAND_SECTIONS)}
            )
        }

    def _isolation_rule_schema(
        self,
        i: int,
        slot: dict[str, Any],
        members: list[str],
        hvac_mode_options: list[str],
        member_options: list[dict[str, Any]],
        preset_options: list[str],
    ) -> dict[Any, Any]:
        """Return the voluptuous fields for one isolation rule slot (i=1..4)."""
        slot_trigger = slot.get(CONF_ISOLATION_TRIGGER, IsolationTrigger.DISABLED)
        slot_entities = [entity_id for entity_id in slot.get(CONF_ISOLATION_ENTITIES, []) if entity_id in members]
        # The saved configuration is the truth, not the current device states: a
        # member that is offline while the form renders advertises no hvac_modes,
        # so filtering the default against the live modes would silently drop the
        # configured mode — including when only one member advertises it. The
        # rule would then be saved back with a shortened mode list — or dropped
        # entirely once the list runs empty — without the user ever noticing.
        # Configured modes are therefore kept and, if missing, appended to the
        # options (a default outside `options` is rejected by the selector).
        slot_hvac_modes = list(slot.get(CONF_ISOLATION_TRIGGER_HVAC_MODES, []))
        missing_modes = [mode for mode in slot_hvac_modes if mode not in hvac_mode_options]
        if missing_modes:
            hvac_mode_options = hvac_mode_options + missing_modes
        slot_sensor = slot.get(CONF_ISOLATION_SENSOR)
        slot_activate_delay = slot.get(CONF_ISOLATION_ACTIVATE_DELAY, 0)
        slot_restore_delay = slot.get(CONF_ISOLATION_RESTORE_DELAY, 0)

        slot_action_type = slot.get(CONF_ISOLATION_ACTION_TYPE, IsolationActionType.HVAC_MODE.value)
        slot_action_hvac_mode = slot.get(CONF_ISOLATION_ACTION_HVAC_MODE, HVACMode.OFF.value)
        # Same reasoning as the trigger modes above, for the action side — and it
        # is Required, so a default outside the options blocks the whole save.
        if slot_action_hvac_mode not in hvac_mode_options:
            hvac_mode_options = hvac_mode_options + [slot_action_hvac_mode]
        slot_action_preset_mode = slot.get(CONF_ISOLATION_ACTION_PRESET_MODE)
        # Same as above: with every member offline `preset_options` is empty, and a
        # configured preset would make the selector reject the form on save.
        if slot_action_preset_mode and slot_action_preset_mode not in preset_options:
            preset_options = preset_options + [slot_action_preset_mode]

        return {
            vol.Optional(
                f"isolation_rule_{i}_entities", default=slot_entities
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=member_options,  # type: ignore[typeddict-item]
                    multiple=True,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Required(f"isolation_rule_{i}_trigger", default=slot_trigger): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[
                        IsolationTrigger.DISABLED,
                        IsolationTrigger.SENSOR,
                        IsolationTrigger.HVAC_MODE,
                        IsolationTrigger.MEMBER_OFF,
                    ],
                    mode=selector.SelectSelectorMode.DROPDOWN,
                    translation_key="isolation_trigger",
                )
            ),
            vol.Optional(
                f"isolation_rule_{i}_sensor",
                description={"suggested_value": slot_sensor},
            ): selector.EntitySelector(
                selector.EntitySelectorConfig(domain=["binary_sensor", "input_boolean"])
            ),
            vol.Optional(
                f"isolation_rule_{i}_hvac_modes", default=slot_hvac_modes
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=hvac_mode_options,
                    multiple=True,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Optional(
                f"isolation_rule_{i}_activate_delay", default=slot_activate_delay
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0, max=300, step=1, unit_of_measurement="s",
                    mode=selector.NumberSelectorMode.SLIDER,
                )
            ),
            vol.Optional(
                f"isolation_rule_{i}_restore_delay", default=slot_restore_delay
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0, max=300, step=1, unit_of_measurement="s",
                    mode=selector.NumberSelectorMode.SLIDER,
                )
            ),
            vol.Required(
                f"isolation_rule_{i}_action_type", default=slot_action_type
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[IsolationActionType.HVAC_MODE.value, IsolationActionType.PRESET_MODE.value],
                    mode=selector.SelectSelectorMode.DROPDOWN,
                    translation_key="isolation_action_type",
                )
            ),
            vol.Required(
                f"isolation_rule_{i}_action_hvac_mode", default=slot_action_hvac_mode
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=hvac_mode_options,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Optional(
                f"isolation_rule_{i}_action_preset_mode",
                description={"suggested_value": slot_action_preset_mode},
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=preset_options,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
        }

    def _section_factory_isolation(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for member isolation sections. Hidden when group has fewer than 2 members.

        Rule 1 lives inside isolation_section (always visible).
        Additional rules (2–4) appear as top-level sections after saving with a higher count.
        HA does not support nested expandable sections, so this is the only viable layout.
        """
        members = config.get(CONF_ENTITIES, [])
        if len(members) < 2:
            return {}

        member_options = [{"value": entity_id, "label": entity_id} for entity_id in members]

        available_hvac_modes: list[str] = []
        seen: set[str] = set()
        for entity_id in members:
            if state := self.hass.states.get(entity_id):
                for mode in state.attributes.get(ATTR_HVAC_MODES, []):
                    if mode not in seen:
                        seen.add(mode)
                        available_hvac_modes.append(mode)
        hvac_mode_options = available_hvac_modes if available_hvac_modes else [mode.value for mode in HVACMode]

        # Member-targeted selector: the isolation pre-action sends set_preset_mode
        # straight to one device, which only ever understands its own native
        # presets — a virtual group preset does not belong in these options.
        preset_options = self._native_member_presets(config)

        saved_rules: list[dict[str, Any]] = config.get(CONF_ISOLATION_RULES, [])
        saved_count = config.get(CONF_ISOLATION_RULES_COUNT, str(max(len(saved_rules), 1)))
        # Only render the chosen number of slots. Rules beyond the count are
        # HIDDEN, not deleted — _normalize_options keeps them in
        # CONF_ISOLATION_RULES so increasing the count later reveals them again
        # (matches the "reveal or hide" UI description).
        try:
            rule_count = max(int(saved_count), 1)
        except (TypeError, ValueError):
            rule_count = max(len(saved_rules), 1)

        # Each form slot is filled from the rule carrying that slot number, not
        # from the list position — a deleted rule leaves a gap in the numbering
        # and the rules behind it must stay where the user put them. A slot with
        # no rule renders empty.
        #
        # Rules without the field fall back to their list position: the migration
        # assigns one, but this module is also reached before it runs, and dropping
        # such a rule would blank the form the user is looking at.
        by_slot: dict[int, dict[str, Any]] = {}
        for index, rule in enumerate(saved_rules, start=1):
            by_slot.setdefault(rule.get(CONF_ISOLATION_SLOT, index), rule)
        slots: list[dict[str, Any]] = [by_slot.get(index, {}) for index in range(1, rule_count + 1)]

        collapsed = not config.get(CONF_EXPAND_SECTIONS)

        # Rule 1 is embedded directly in the isolation_section
        rule_1_fields = self._isolation_rule_schema(1, slots[0], members, hvac_mode_options, member_options, preset_options)
        isolation_section_fields: dict[Any, Any] = {
            vol.Required(CONF_ISOLATION_RULES_COUNT, default=str(rule_count)): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=["1", "2", "3", "4"],
                    mode=selector.SelectSelectorMode.DROPDOWN,
                    translation_key="isolation_rule_count",
                )
            ),
            **rule_1_fields,
        }

        result: dict[Any, Any] = {
            vol.Required("isolation_section"): section(  # type: ignore[dict-item]
                vol.Schema(isolation_section_fields),
                {"collapsed": collapsed},
            )
        }

        # Additional rules (2–4) as top-level sections
        for index, slot in enumerate(slots[1:], start=2):
            result[vol.Required(f"isolation_rule_{index}_section")] = section(  # type: ignore[index]
                vol.Schema(
                    self._isolation_rule_schema(index, slot, members, hvac_mode_options, member_options, preset_options)
                ),
                {"collapsed": collapsed},
            )

        return result

    def _section_factory_member_template(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for Range Template section.

        Shows the section only when at least one member lacks native heat_cool —
        i.e. when the Range Template would actually do something useful.
        """
        if not (members := config.get(CONF_ENTITIES, [])):
            return {}

        has_single_setpoint = any(
            HVACMode.HEAT_COOL
            not in (
                state.attributes.get(ATTR_HVAC_MODES, [])
                if (state := self.hass.states.get(entity_id))
                else []
            )
            for entity_id in members
        )
        if not has_single_setpoint:
            return {}

        # Role lists offer only members that could plausibly run the mode.
        # Hidden are only provably incapable members (state present, hvac_modes
        # reported, neither the mode nor heat_cool included). Unknown devices
        # (offline, no hvac_modes) stay selectable — the role still restricts
        # them at runtime. Saved values are always kept in the options so a
        # legacy entry is never lost on save.
        def _mode_selectable(entity_id: str, mode: str) -> bool:
            if (state := available_state(self.hass.states.get(entity_id))) is None:
                return True  # unknown/offline — capability not trustworthy, stay selectable
            modes = state.attributes.get(ATTR_HVAC_MODES)
            if not modes:
                return True  # no capability report — treated as "supports everything"
            return HVACMode.HEAT_COOL in modes or mode in modes

        heat_options = [{"value": entity_id, "label": entity_id} for entity_id in members if _mode_selectable(entity_id, HVACMode.HEAT)]
        cool_options = [{"value": entity_id, "label": entity_id} for entity_id in members if _mode_selectable(entity_id, HVACMode.COOL)]
        heat_options += [{"value": entity_id, "label": entity_id} for entity_id in config.get(CONF_RANGE_TEMPLATE_HEAT_ENTITIES, [])
                         if entity_id not in {option["value"] for option in heat_options}]
        cool_options += [{"value": entity_id, "label": entity_id} for entity_id in config.get(CONF_RANGE_TEMPLATE_COOL_ENTITIES, [])
                         if entity_id not in {option["value"] for option in cool_options}]

        return {
            vol.Required("member_template_section"): section(
                vol.Schema(
                    {
                        vol.Required(
                            CONF_RANGE_TEMPLATE_ENABLED,
                            default=config.get(CONF_RANGE_TEMPLATE_ENABLED, False),
                        ): selector.BooleanSelector(),
                        vol.Required(
                            CONF_RANGE_TEMPLATE_DEADBAND_ACTION,
                            default=config.get(
                                CONF_RANGE_TEMPLATE_DEADBAND_ACTION,
                                RangeTemplateDeadbandAction.NONE,
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in RangeTemplateDeadbandAction],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="range_template_deadband_action",
                            )
                        ),
                        vol.Optional(
                            CONF_RANGE_TEMPLATE_HEAT_ENTITIES,
                            default=config.get(CONF_RANGE_TEMPLATE_HEAT_ENTITIES, []),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=heat_options,  # type: ignore[typeddict-item]
                                multiple=True,
                                mode=selector.SelectSelectorMode.DROPDOWN,
                            )
                        ),
                        vol.Optional(
                            CONF_RANGE_TEMPLATE_COOL_ENTITIES,
                            default=config.get(CONF_RANGE_TEMPLATE_COOL_ENTITIES, []),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=cool_options,  # type: ignore[typeddict-item]
                                multiple=True,
                                mode=selector.SelectSelectorMode.DROPDOWN,
                            )
                        ),
                        vol.Optional(
                            CONF_RANGE_TEMPLATE_CONDITIONAL,
                            default=config.get(CONF_RANGE_TEMPLATE_CONDITIONAL, False),
                        ): selector.BooleanSelector(),
                        vol.Optional(
                            CONF_RANGE_TEMPLATE_HUMIDITY_ENABLED,
                            default=config.get(CONF_RANGE_TEMPLATE_HUMIDITY_ENABLED, False),
                        ): selector.BooleanSelector(),
                        vol.Optional(
                            CONF_RANGE_TEMPLATE_HUMIDITY_ACTION,
                            default=config.get(
                                CONF_RANGE_TEMPLATE_HUMIDITY_ACTION,
                                DEFAULT_RANGE_TEMPLATE_HUMIDITY_ACTION,
                            ),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in RangeTemplateHumidityAction],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="range_template_humidity_action",
                            )
                        ),
                        vol.Optional(
                            CONF_RANGE_TEMPLATE_HUMIDITY_HYSTERESIS,
                            default=config.get(
                                CONF_RANGE_TEMPLATE_HUMIDITY_HYSTERESIS,
                                DEFAULT_RANGE_TEMPLATE_HUMIDITY_HYSTERESIS,
                            ),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                # Not 0: a zero band leaves a dead point at exactly
                                # target, where neither threshold comparison is true
                                # and the last verdict would stand indefinitely.
                                min=0.5,
                                max=20.0,
                                step=0.5,
                                mode=selector.NumberSelectorMode.BOX,
                                unit_of_measurement="%",
                            )
                        ),
                        vol.Optional(
                            CONF_RANGE_TEMPLATE_HUMIDITY_DEACTIVATION_DELAY,
                            default=config.get(
                                CONF_RANGE_TEMPLATE_HUMIDITY_DEACTIVATION_DELAY,
                                DEFAULT_RANGE_TEMPLATE_HUMIDITY_DEACTIVATION_DELAY,
                            ),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=3600,
                                step=1,
                                mode=selector.NumberSelectorMode.BOX,
                                unit_of_measurement="s",
                            )
                        ),
                        vol.Optional(
                            CONF_OFF_TEMPLATE_ENABLED,
                            default=config.get(CONF_OFF_TEMPLATE_ENABLED, False),
                        ): selector.BooleanSelector(),
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _section_factory_advanced(self, config: dict[str, Any]) -> dict[str, Any]:
        """Factory for advanced section."""
        return {
            vol.Required("advanced_section"): section(  # type: ignore[dict-item]
                vol.Schema(
                    {
                        vol.Required(
                            CONF_SWITCH_ACTION,
                            default=config.get(CONF_SWITCH_ACTION, SwitchAction.OFF),
                        ): selector.SelectSelector(
                            selector.SelectSelectorConfig(
                                options=[opt.value for opt in SwitchAction],
                                mode=selector.SelectSelectorMode.DROPDOWN,
                                translation_key="switch_action",
                            )
                        ),
                        vol.Optional(
                            CONF_SWITCH_TEMPERATURE,
                            description={
                                "suggested_value": self._within_limits(
                                    config.get(CONF_SWITCH_TEMPERATURE)
                                )
                            },
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=self._min_temp,
                                max=self._max_temp,
                                step=0.5,
                                unit_of_measurement=self._temp_unit,
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_DEBOUNCE_DELAY,
                            default=config.get(CONF_DEBOUNCE_DELAY, DEFAULT_DEBOUNCE_DELAY),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=10,
                                step=0.1,
                                unit_of_measurement="s",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_RETRY_ATTEMPTS,
                            default=config.get(CONF_RETRY_ATTEMPTS, 0),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=5,
                                step=1,
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_RETRY_DELAY, default=config.get(CONF_RETRY_DELAY, 2.5)
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=10,
                                step=0.5,
                                unit_of_measurement="s",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_FORCE_RETRY,
                            default=config.get(CONF_FORCE_RETRY, False),
                        ): selector.BooleanSelector(),
                        vol.Optional(
                            CONF_MEMBER_COMMAND_DELAY,
                            default=config.get(CONF_MEMBER_COMMAND_DELAY, 0.0),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=10,
                                step=0.1,
                                unit_of_measurement="s",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_GRACE_PERIOD,
                            default=config.get(CONF_GRACE_PERIOD, DEFAULT_GRACE_PERIOD),
                        ): selector.NumberSelector(
                            selector.NumberSelectorConfig(
                                min=0,
                                max=30,
                                step=0.5,
                                unit_of_measurement="s",
                                mode=selector.NumberSelectorMode.SLIDER,
                            )
                        ),
                        vol.Optional(
                            CONF_EXPOSE_SMART_SENSORS,
                            default=config.get(CONF_EXPOSE_SMART_SENSORS, False),
                        ): selector.BooleanSelector(),
                        vol.Optional(
                            CONF_EXPOSE_MEMBER_ENTITIES,
                            default=config.get(CONF_EXPOSE_MEMBER_ENTITIES, False),
                        ): selector.BooleanSelector(),
                        vol.Optional(
                            CONF_EXPOSE_CONFIG,
                            default=config.get(CONF_EXPOSE_CONFIG, False),
                        ): selector.BooleanSelector(),
                    }
                ),
                {"collapsed": not config.get(CONF_EXPAND_SECTIONS)},
            )
        }

    def _flatten_input(self, user_input: dict[str, Any]) -> dict[str, Any]:
        """Extract and flatten nested section data from user_input.

        Home Assistant's UI sections group fields into dictionaries (e.g., 'members_section': {...}).
        This method pulls all nested fields back into a single flat dictionary to maintain
        compatibility with the integration's internal configuration structure and the
        Config Entry storage.
        """
        flattened = {}
        for key, value in user_input.items():
            if key.endswith("_section") and isinstance(value, dict):
                flattened.update(value)
            else:
                flattened[key] = value
        return flattened

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the climate group options."""
        old_master = self._config_entry.options.get(CONF_MASTER_ENTITY)

        if user_input is not None:
            flattened_input = self._flatten_input(user_input)
            current_config = {**self._config_entry.options, **flattened_input}

            # Re-render if rule count changed — shows/hides additional rule slots immediately.
            #
            # Normalized against the OLD count, and from current_config rather than
            # the submitted keys alone. A slot the form has not rendered yet carries
            # no slot keys, so normalizing it under the new count rebuilds it as
            # empty while its slot number no longer qualifies it as hidden — the
            # stored rule falls out of both halves and the next save drops it. Under
            # the old count the revealed slot stays in the hidden tail, and the
            # section factory renders it from there. The new count is applied to the
            # result afterwards, so the form shows the slots the user asked for.
            new_rule_count = flattened_input.get(CONF_ISOLATION_RULES_COUNT, self._isolation_rule_count)
            if new_rule_count != self._isolation_rule_count:
                render_config = self._normalize_options(
                    {**current_config, CONF_ISOLATION_RULES_COUNT: self._isolation_rule_count}
                )
                self._isolation_rule_count = new_rule_count
                render_config[CONF_ISOLATION_RULES_COUNT] = new_rule_count
                return await self._show_main_form(render_config)

            # Every re-render below shows the submit, not the saved options: the
            # frontend rebuilds the form from the schema defaults on each flow
            # update, so whatever the factories do not find is gone. The
            # isolation and offset factories read the maps `_normalize_options`
            # builds from the flat slot/offset keys, so the submit must pass
            # through it — exactly as a real save would.
            adv_mode_changed = (
                CONF_ADVANCED_MODE in flattened_input
                and bool(flattened_input[CONF_ADVANCED_MODE]) != self._from_adv_mode
            )
            render_config = self._normalize_options(flattened_input, refresh=adv_mode_changed)

            # Validate: the group must keep at least one member
            submitted_entities = flattened_input.get(
                CONF_ENTITIES, self._config_entry.options.get(CONF_ENTITIES, [])
            )
            if not submitted_entities:
                # Deliberately not render_config: normalizing against no members
                # drops every rule that targets one, and the form would show
                # them gone.
                return await self._show_main_form(
                    current_config,
                    form_errors={"members_section": "no_entities"},
                )

            # Validate: master entity must be a member of the group
            new_master = flattened_input.get(CONF_MASTER_ENTITY)
            if new_master and new_master not in submitted_entities:
                return await self._show_main_form(
                    render_config,
                    form_errors={"members_section": "master_not_in_members"},
                )

            # Suggest a refresh if master changed and hint not yet shown
            master_changed = (
                CONF_MASTER_ENTITY in flattened_input and new_master != old_master
            )

            if master_changed and not self._refresh_hint_shown:
                self._refresh_hint_shown = True
                return await self._show_main_form(
                    render_config,
                    form_errors={
                        "base": "master_refresh_notice",
                        "temperature_section": "master_options_notice",
                        "humidity_section": "master_options_notice",
                        "sync_section": "master_options_notice",
                        "window_section": "master_options_notice",
                        "presence_section": "master_options_notice",
                    },
                )

            # Validate: no isolation rule may isolate all members
            # (not enforced for MEMBER_OFF — dynamic per-entity trigger has no batch deadlock risk)
            entities = set(
                flattened_input.get(
                    CONF_ENTITIES, self._config_entry.options.get(CONF_ENTITIES, [])
                )
            )
            isolation_error: str | None = None
            for rule_index in range(1, 5):
                slot_trigger = flattened_input.get(f"isolation_rule_{rule_index}_trigger", IsolationTrigger.DISABLED)
                if slot_trigger in (IsolationTrigger.DISABLED, IsolationTrigger.MEMBER_OFF):
                    continue
                slot_entities = set(flattened_input.get(f"isolation_rule_{rule_index}_entities", []))
                if slot_entities and slot_entities >= entities:
                    isolation_error = f"isolation_rule_{rule_index}_section" if rule_index > 1 else "isolation_section"
                    break
            if isolation_error:
                return await self._show_main_form(
                    render_config,
                    form_errors={
                        isolation_error: "isolation_all_selected",
                    },
                )

            # Validate: a rule must carry the value its trigger and its action
            # need. Both halves report the same way, because both fail the same
            # way without it — the assembly step skips the rule, the save
            # succeeds, and the user only finds out by noticing it missing when
            # they next open the form.
            for rule_index in range(1, 5):
                slot_trigger = flattened_input.get(f"isolation_rule_{rule_index}_trigger", IsolationTrigger.DISABLED)
                if slot_trigger == IsolationTrigger.DISABLED:
                    continue
                action_type = flattened_input.get(f"isolation_rule_{rule_index}_action_type", IsolationActionType.HVAC_MODE.value)

                error: str | None = None
                if slot_trigger == IsolationTrigger.SENSOR and not flattened_input.get(
                    f"isolation_rule_{rule_index}_sensor"
                ):
                    error = "isolation_sensor_required"
                elif slot_trigger == IsolationTrigger.HVAC_MODE and not flattened_input.get(
                    f"isolation_rule_{rule_index}_hvac_modes"
                ):
                    error = "isolation_hvac_modes_required"
                elif action_type == IsolationActionType.PRESET_MODE.value and not flattened_input.get(
                    f"isolation_rule_{rule_index}_action_preset_mode"
                ):
                    error = "isolation_action_preset_required"

                if error:
                    section_key = f"isolation_rule_{rule_index}_section" if rule_index > 1 else "isolation_section"
                    return await self._show_main_form(
                        render_config,
                        form_errors={section_key: error},
                    )

            # Validate: no entity may appear in more than one isolation rule
            seen_isolation_entities: set[str] = set()
            for rule_index in range(1, 5):
                slot_trigger = flattened_input.get(f"isolation_rule_{rule_index}_trigger", IsolationTrigger.DISABLED)
                if slot_trigger == IsolationTrigger.DISABLED:
                    continue
                slot_entities = set(flattened_input.get(f"isolation_rule_{rule_index}_entities", []))
                overlap = slot_entities & seen_isolation_entities
                if overlap:
                    return await self._show_main_form(
                        render_config,
                        form_errors={f"isolation_rule_{rule_index}_section": "isolation_entity_overlap"},
                    )
                seen_isolation_entities |= slot_entities

            # Validate: an action that needs a value must have one. Without it the
            # runtime silently falls back to OFF (with a log warning) — the user gets
            # something other than what they configured and only finds out from the log.
            # Keyed on the *effective* mode: both modes are forced to DISABLED during
            # normalization when no sensor is configured, so a prepared-but-inactive
            # action must not block the save.
            window_enabled = (
                flattened_input.get(CONF_WINDOW_MODE) == WindowControlMode.ENABLED
                and (
                    flattened_input.get(CONF_ROOM_SENSOR)
                    or flattened_input.get(CONF_ZONE_SENSOR)
                )
            )
            if (
                window_enabled
                and flattened_input.get(CONF_WINDOW_ACTION) == WindowControlAction.TEMPERATURE
                and flattened_input.get(CONF_WINDOW_TEMPERATURE) is None
            ):
                return await self._show_main_form(
                    render_config,
                    form_errors={"window_section": "window_temperature_required"},
                )

            # The switch action is always effective (no mode gate): the main switch
            # exists whenever this section renders.
            if (
                flattened_input.get(CONF_SWITCH_ACTION) == SwitchAction.TEMPERATURE
                and flattened_input.get(CONF_SWITCH_TEMPERATURE) is None
            ):
                return await self._show_main_form(
                    render_config,
                    form_errors={"advanced_section": "switch_temperature_required"},
                )

            presence_enabled = (
                flattened_input.get(CONF_PRESENCE_MODE) == PresenceMode.ENABLED
                and flattened_input.get(CONF_PRESENCE_SENSOR)
            )
            if presence_enabled:
                presence_action = flattened_input.get(CONF_PRESENCE_ACTION)
                if (
                    presence_action in (PresenceAction.AWAY_TEMPERATURE, PresenceAction.AWAY_TEMPERATURE_LIMIT)
                    and flattened_input.get(CONF_PRESENCE_AWAY_TEMPERATURE) is None
                ) or (
                    presence_action == PresenceAction.AWAY_PRESET
                    and not flattened_input.get(CONF_PRESENCE_AWAY_PRESET)
                ):
                    return await self._show_main_form(
                        render_config,
                        form_errors={"presence_section": "presence_action_value_required"},
                    )

            # Validate: own CGH sensors must not be used as external sensors (feedback loop)
            for conf_key in (CONF_TEMP_SENSORS, CONF_HUMIDITY_SENSORS):
                selected = flattened_input.get(conf_key, [])
                label = "temperature" if conf_key == CONF_TEMP_SENSORS else "humidity"
                if len(filter_cgh_entities(self.hass, selected, label)) < len(selected):
                    section_key = (
                        "temperature_section"
                        if conf_key == CONF_TEMP_SENSORS
                        else "humidity_section"
                    )
                    return await self._show_main_form(
                        render_config,
                        form_errors={
                            section_key: "sensor_loop_protection",
                        },
                    )

            # Validate: own CGH entities must not be used as calibration targets (feedback loop)
            for conf_key in (CONF_TEMP_UPDATE_TARGETS, CONF_HUMIDITY_UPDATE_TARGETS):
                selected = flattened_input.get(conf_key, [])
                label = "temperature" if conf_key == CONF_TEMP_UPDATE_TARGETS else "humidity"
                if len(filter_cgh_entities(self.hass, selected, label)) < len(selected):
                    section_key = (
                        "temperature_section"
                        if conf_key == CONF_TEMP_UPDATE_TARGETS
                        else "humidity_section"
                    )
                    return await self._show_main_form(
                        render_config,
                        form_errors={
                            section_key: "sensor_loop_protection",
                        },
                    )

            # Validate: schedule_fallback_payload must be valid YAML mapping if provided
            fallback_payload_raw = flattened_input.get(CONF_SCHEDULE_FALLBACK_PAYLOAD)
            if fallback_payload_raw and isinstance(fallback_payload_raw, str) and fallback_payload_raw.strip():
                try:
                    parsed = yaml.safe_load(fallback_payload_raw)
                    if not isinstance(parsed, dict):
                        return await self._show_main_form(
                            render_config,
                            form_errors={"schedule_section": "schedule_fallback_payload_invalid"},
                        )
                except yaml.YAMLError:
                    return await self._show_main_form(
                        render_config,
                        form_errors={"schedule_section": "schedule_fallback_payload_invalid"},
                    )

            # Validate: group_presets must be valid YAML mapping if provided
            group_presets_raw = flattened_input.get(CONF_GROUP_PRESETS)
            if group_presets_raw and isinstance(group_presets_raw, str) and group_presets_raw.strip():
                try:
                    parsed_presets = yaml.safe_load(group_presets_raw)
                    if not isinstance(parsed_presets, dict):
                        return await self._show_main_form(
                            render_config,
                            form_errors={"presets_section": "group_presets_invalid"},
                        )
                except yaml.YAMLError:
                    return await self._show_main_form(
                        render_config,
                        form_errors={"presets_section": "group_presets_invalid"},
                    )

                # Each preset's payload must be a mapping too, not just the
                # document around them. The runtime drops a non-mapping payload
                # with a log warning, so without this the preset is simply absent
                # from the list the user configured, and nothing says why.
                if any(
                    not isinstance(payload, dict) for payload in parsed_presets.values()
                ):
                    return await self._show_main_form(
                        render_config,
                        form_errors={"presets_section": "group_presets_invalid"},
                    )

                # Check for name collisions with native member preset modes.
                # Deliberately member-only (_native_member_presets) — this check
                # exists to keep native and virtual names apart, so mixing group
                # presets into the comparison set would defeat its purpose.
                members = flattened_input.get(
                    CONF_ENTITIES, self._config_entry.options.get(CONF_ENTITIES, [])
                )
                native_presets = set(self._native_member_presets({CONF_ENTITIES: members}))

                colliding = set(parsed_presets.keys()) & native_presets
                if colliding and not self._preset_collision_warning_shown:
                    self._preset_collision_warning_shown = True
                    return await self._show_main_form(
                        render_config,
                        form_errors={"presets_section": "preset_name_collision_notice"},
                    )

            final_options = self._normalize_options(
                flattened_input, refresh=adv_mode_changed
            )

            if adv_mode_changed:
                return await self._show_main_form(final_options)

            # Reset markers and save
            self._refresh_hint_shown = False
            self._preset_collision_warning_shown = False

            return self.async_create_entry(title="", data=final_options)

        return await self._show_main_form(dict(self._config_entry.options))

    async def _show_main_form(
        self, config: dict[str, Any], form_errors: dict[str, str] | None = None
    ) -> ConfigFlowResult:
        """Show the unified configuration form."""
        self._update_dynamic_limits(config)

        advanced_mode = config.get(CONF_ADVANCED_MODE, False)
        self._from_adv_mode = bool(advanced_mode)

        # Compose schema from factories
        schema_dict = {}
        schema_dict.update(self._section_factory_members(config))
        schema_dict.update(self._section_factory_temperature(config))
        schema_dict.update(self._section_factory_humidity(config))

        if advanced_mode:
            schema_dict.update(self._section_factory_sync(config))
            schema_dict.update(self._section_factory_window_control(config))
            schema_dict.update(self._section_factory_presence(config))
            schema_dict.update(self._section_factory_schedule(config))
            schema_dict.update(self._section_factory_presets(config))
            schema_dict.update(self._section_factory_temp_offsets(config))
            schema_dict.update(self._section_factory_isolation(config))
            schema_dict.update(self._section_factory_member_template(config))
            schema_dict.update(self._section_factory_advanced(config))

        schema_dict[vol.Optional(CONF_ADVANCED_MODE, default=advanced_mode)] = selector.BooleanSelector()  # type: ignore[index]
        schema_dict[vol.Optional(CONF_EXPAND_SECTIONS, default=config.get(CONF_EXPAND_SECTIONS, False))] = selector.BooleanSelector()  # type: ignore[index]

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(schema_dict),
            description_placeholders={},
            errors=form_errors or {},
        )
