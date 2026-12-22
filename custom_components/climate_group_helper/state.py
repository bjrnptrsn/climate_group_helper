"""Immutable state representation for Climate Group."""
from __future__ import annotations

import logging
import time
from dataclasses import asdict, dataclass, field, fields, replace
from datetime import datetime
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, Self

from homeassistant.components.climate import (
    PRESET_NONE,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE
from homeassistant.core import Event, State

from .climate_keys import (
    ATTR_HVAC_MODE,
    ATTR_HVAC_MODES,
    ATTR_MAX_TEMP,
    ATTR_MIN_TEMP,
    ATTR_PRESET_MODE,
    ATTR_TARGET_TEMP_HIGH,
    ATTR_TARGET_TEMP_LOW,
)
from .const import (
    CONF_FEATURE_STRATEGY,
    CONF_IGNORE_OFF_MEMBERS_SYNC,
    FLOAT_TOLERANCE,
    SETPOINT_ATTRS,
    SINGLE_SETPOINT_MODES,
    TEMP_TARGET_ATTRS,
    TRANSIENT_STATES,
    AdoptManualChanges,
    FeatureStrategy,
)
from .meta_processor import SOURCE_PRESET
from .number import reset_group_offset

if TYPE_CHECKING:
    from .climate import ClimateGroupHelper

_LOGGER = logging.getLogger(__name__)


def available_state(state: State | None) -> State | None:
    """Return `state` if it carries a usable value, else None.

    `unavailable` and `unknown` both mean "nothing to read here". Returning the
    state rather than a verdict lets the read and the check collapse into one
    walrus statement and narrows the type for the reads that follow; where only
    the verdict is wanted, use `is_available()`.
    """
    if state is None:
        return None
    # Read through `.state` by attribute, not by `isinstance(state, State)`:
    # a state-like object must be read the same way, or it is compared as an
    # object and silently counts as available.
    return state if getattr(state, "state", state) not in TRANSIENT_STATES else None


def is_available(state: State | str | None) -> bool:
    """Return True if this state carries a usable value.

    The predicate half of `available_state()`, for filters and condition
    chains. It also takes a bare state string, which that one cannot: event
    handlers frequently hold `new_state.state` where the object itself is no
    longer in reach, and a string has no useful falsy form to return.
    """
    if isinstance(state, str):
        return state not in TRANSIENT_STATES
    return available_state(state) is not None


def _values_match(val1: Any, val2: Any) -> bool:
    """Whether two attribute values count as equal (FLOAT_TOLERANCE for numbers)."""
    if val1 is None or val2 is None:
        return False
    if val1 == val2:
        return True
    try:
        return abs(float(val1) - float(val2)) < FLOAT_TOLERANCE
    except (TypeError, ValueError):
        return False


def _member_target_value(group: ClimateGroupHelper, entity_id: str | None, attr: str) -> Any:
    """The target value an attribute is compared against, as the member was sent it.

    The member reports what it was sent, so it carries the member offset and —
    outside a temporary state — the group offset; compared without them, a value
    equal to the plain target would show no deviation. During a block or boost
    the pushes are offset-free, so the group offset stays out. Shared with
    `ChangeState.from_event`, so deviation and off-induced checks judge against
    the same number.
    """
    target_val = getattr(group.shared_target_state, attr, None)
    if attr in TEMP_TARGET_ATTRS and target_val is not None:
        target_val += group._temp_offset_map.get(entity_id, 0.0)
        if not group.run_state.temporary_state_active:
            target_val += group.run_state.group_offset
    return target_val


def _attribute_changed_in_event(old_state: State, new_state: State, attr: str) -> bool:
    """Whether `attr` differs between the two states of one event.

    Numeric attributes compare with FLOAT_TOLERANCE; a value missing on either
    side counts as unchanged (carried).
    """
    old_val = old_state.attributes.get(attr)
    new_val = new_state.attributes.get(attr)
    if old_val is None or new_val is None:
        return False
    return not _values_match(old_val, new_val)


def is_member_change(
    group: ClimateGroupHelper,
    entity_id: str | None,
    attr: str,
    old_state: State,
    new_state: State,
) -> bool:
    """Whether `attr` is the member's own change in this event.

    Deviation (`new_state` vs target) only says there is something to adopt;
    this says whether the member did it. By attribute class:

    - `hvac_mode` lives in the state, never in the attributes.
    - Fan, preset and swing follow the plain delta — a member switching off can
      change them in the same event, and that is its own change.
    - Setpoints: while the member is `off` the reported value is a placeholder,
      dropped when the off-switch carried it (`old_state.state != off`), when the
      event repeats it unchanged, or when the member fell from the target value
      onto it (`old == target`). On `off` -> active, a setpoint missing in
      `old_state` counts as changed; any other follows the plain delta, so a
      value merely carried over is not adopted.
    """
    if attr == ATTR_HVAC_MODE:
        return old_state.state != new_state.state

    if attr not in SETPOINT_ATTRS:
        return _attribute_changed_in_event(old_state, new_state, attr)

    if new_state.state == HVACMode.OFF:
        if old_state.state != HVACMode.OFF:
            return False
        if _values_match(old_state.attributes.get(attr), new_state.attributes.get(attr)):
            return False
        target_val = _member_target_value(group, entity_id, attr)
        return not _values_match(old_state.attributes.get(attr), target_val)

    if old_state.attributes.get(attr) is None:
        return new_state.attributes.get(attr) is not None
    return _attribute_changed_in_event(old_state, new_state, attr)


def keep_member_changes(
    group: ClimateGroupHelper,
    candidates: dict[str, Any],
    entity_id: str | None,
    old_state: State | None,
    new_state: State | None,
) -> dict[str, Any]:
    """`candidates` reduced to the attributes the member itself changed.

    Adoption takes the intersection of deviation and change: a member's event
    carries its full deviation, but only what the member changed itself is its
    intent. Without `old_state`/`new_state` (first event) there is no delta to
    judge against, so every candidate passes.
    """
    if old_state is None or new_state is None:
        return candidates
    return {
        key: value
        for key, value in candidates.items()
        if is_member_change(group, entity_id, key, old_state, new_state)
    }


def other_active_members(group: ClimateGroupHelper, entity_id: str | None) -> list[str]:
    """Members other than `entity_id` that are still running.

    Isolated members are excluded — they don't participate in group state —
    as are unavailable ones: an offline device must not keep the group from
    going off.
    """
    return [
        entity for entity in group.climate_entity_ids
        if entity != entity_id
        and entity not in group.run_state.isolated_members
        and (state := available_state(group.aggregator.read_member_state(entity)))
        and state.state != HVACMode.OFF
    ]


def target_bounds(group: ClimateGroupHelper, state: State) -> list[tuple[str, float]]:
    """The target bounds the member gets, each with member and group offset.

    Only what the pipeline sends counts: a bound the member carries as an
    attribute (so a range bound cannot exclude a single-setpoint member), and
    for the target mode — `heat_cool` sends no single setpoint, `auto` and the
    single-setpoint modes no band, though the target keeps both. A Range
    Template member gets only the band side its template can drive.
    """
    target = group.shared_target_state
    if target.hvac_mode == HVACMode.HEAT_COOL:
        attrs = (ATTR_TARGET_TEMP_LOW, ATTR_TARGET_TEMP_HIGH)
    elif target.hvac_mode == HVACMode.AUTO or target.hvac_mode in SINGLE_SETPOINT_MODES:
        attrs = (ATTR_TEMPERATURE,)
    else:
        attrs = TEMP_TARGET_ATTRS
    manager = group.range_template_manager
    if manager.is_covered_state(state):
        modes = state.attributes.get(ATTR_HVAC_MODES)
        attrs = tuple(
            attr for attr in attrs
            if (attr == ATTR_TARGET_TEMP_LOW and manager.mode_allowed(HVACMode.HEAT, modes, state.entity_id))
            or (attr == ATTR_TARGET_TEMP_HIGH and manager.mode_allowed(HVACMode.COOL, modes, state.entity_id))
        )
    offset = group._temp_offset_map.get(state.entity_id, 0.0) + group.run_state.group_offset
    return [
        (attr, value + offset)
        for attr in attrs
        if (value := getattr(target, attr)) is not None and attr in state.attributes
    ]


def is_target_oob(group: ClimateGroupHelper, entity_id: str) -> bool:
    """Whether the permanent target puts the member outside its limits.

    Says nothing about a call's own setpoint; the OOB guard judges those. An
    unavailable member counts as out of range, so nothing is sent to it.
    """
    if all(getattr(group.shared_target_state, attr) is None for attr in TEMP_TARGET_ATTRS):
        return False
    if (state := available_state(group.aggregator.read_member_state(entity_id))) is None:
        return True
    min_temp = state.attributes.get(ATTR_MIN_TEMP)
    max_temp = state.attributes.get(ATTR_MAX_TEMP)
    return any(
        (min_temp is not None and value < min_temp) or (max_temp is not None and value > max_temp)
        for _, value in target_bounds(group, state)
    )


def oob_member_ids(group: ClimateGroupHelper) -> frozenset[str]:
    """Members the group target puts outside their limits — the `oob_members` status.

    Union only; available, not isolated members under a target mode other than
    off. Shown also while a block or boost holds the OOB action back: the
    target is what is out of range, not a call.
    """
    if group.config.get(CONF_FEATURE_STRATEGY) != FeatureStrategy.UNION:
        return frozenset()
    if group.shared_target_state.hvac_mode in (None, HVACMode.OFF):
        return frozenset()
    return frozenset(
        entity_id for entity_id in group.climate_entity_ids
        if entity_id not in group.run_state.isolated_members
        and available_state(group.aggregator.read_member_state(entity_id)) is not None
        and is_target_oob(group, entity_id)
    )


@dataclass(frozen=True)
class RunState:
    """Immutable operational status for the climate group.

    Centralises the factors that restrict controllability plus runtime markers;
    the non-obvious fields carry a comment where they are declared.

    Updates are performed via dataclasses.replace(), consistent with TargetState.
    """

    active_schedule_layer: str | None = None  # layer of the last slot read; display only, None until the first read
    active_slot_title: str | None = None
    active_virtual_preset: str | None = None
    blocking_sources: frozenset[str] = field(default_factory=frozenset)
    # Per-source start, maintained with blocking_sources in override.py; feeds `blocking_reason`.
    blocking_since: MappingProxyType[str, datetime] = field(default_factory=lambda: MappingProxyType({}))
    boost_temperature: float | None = None
    boost_until: datetime | None = None
    # Deadline of a manual schedule hold; while set, the main schedule's climate payload is not applied to the members.
    schedule_hold_until: datetime | None = None
    schedule_bypass_claims: MappingProxyType[str, tuple[Any, Any]] = field(default_factory=lambda: MappingProxyType({}))
    config_overrides: MappingProxyType[str, Any] = field(default_factory=lambda: MappingProxyType({}))
    group_offset: float = 0.0
    isolated_members: frozenset[str] = field(default_factory=frozenset)
    last_active_hvac_mode: str | None = None  # last mode other than OFF
    master_fallback_active: bool = False
    # Members whose OFF the OOB guard sent; only the return reads it, persisted.
    oob_off_members: frozenset[str] = field(default_factory=frozenset)
    # Monotonic timestamp, only ever used as an interval — wall-clock jumps must not affect it.
    startup_time: float | None = None

    @property
    def blocked(self) -> bool:
        """True if any blocking source is active."""
        return bool(self.blocking_sources)

    @property
    def temporary_state_active(self) -> bool:
        """True if any temporary state (blocking source or boost) is active."""
        return bool(self.blocking_sources) or self.boost_temperature is not None

    def set_config_override(self, key: str, value: Any) -> RunState:
        """Return a new RunState with a config override added/updated."""
        new_overrides = dict(self.config_overrides)
        new_overrides[key] = value
        return replace(self, config_overrides=MappingProxyType(new_overrides))

    def clear_config_overrides(self, keys: set[str]) -> RunState:
        """Return a new RunState with specific config overrides removed."""
        new_overrides = dict(self.config_overrides)
        for key in keys:
            new_overrides.pop(key, None)
        return replace(self, config_overrides=MappingProxyType(new_overrides))

    def set_bypass_claims(self, claims: dict[str, tuple[Any, Any]]) -> RunState:
        """Return a new RunState with updated schedule bypass claims."""
        return replace(self, schedule_bypass_claims=MappingProxyType(dict(claims)))

    def clear_bypass_claims(self) -> RunState:
        """Return a new RunState with cleared schedule bypass claims."""
        return replace(self, schedule_bypass_claims=MappingProxyType({}))


@dataclass(frozen=True)
class ClimateState:
    """Base class for climate state representations."""
    # Core Attributes
    hvac_mode: str | None = None
    temperature: float | None = None
    target_temp_low: float | None = None
    target_temp_high: float | None = None
    humidity: float | None = None
    preset_mode: str | None = None
    fan_mode: str | None = None
    swing_mode: str | None = None
    swing_horizontal_mode: str | None = None

    def update(self, **kwargs: Any) -> Self:
        """Return a new state with updated values.

        Unknown keys are dropped rather than raising: callers pass whole
        attribute dicts (schedule payloads, member states) that legitimately
        carry keys this state does not model. A typo at a `StateManager.update()`
        call site looks the same from here, so log what was discarded.
        """
        valid_fields = {f.name for f in fields(self)}
        filtered_kwargs = {key: value for key, value in kwargs.items() if key in valid_fields}
        if _LOGGER.isEnabledFor(logging.DEBUG) and (dropped := set(kwargs) - valid_fields):
            _LOGGER.debug("%s.update() ignored unknown keys: %s", type(self).__name__, sorted(dropped))
        return replace(self, **filtered_kwargs)

    def to_dict(self, attributes: list[str] | None = None) -> dict[str, Any]:
        """Convert state to dictionary. Excludes None values."""
        full = asdict(self)
        if attributes is None:
            return {key: value for key, value in full.items() if value is not None}
        return {key: value for key, value in full.items() if key in attributes and value is not None}

    def __repr__(self) -> str:
        """Only show attributes that are present."""
        data = asdict(self)
        filtered = {key: value for key, value in data.items() if value is not None and value != ""}
        attrs = ", ".join(f"{key}={repr(value)}" for key, value in filtered.items())
        return f"{self.__class__.__name__}({attrs})"


@dataclass(frozen=True)
class TargetState(ClimateState):
    """Current target state of the group with source metadata."""
    last_source: str | None = None
    last_entity: str | None = None
    last_timestamp: float | None = None


@dataclass(frozen=True)
class CurrentState(ClimateState):
    """Actual current state of the group (aggregated)."""
    pass


@dataclass(frozen=True)
class FilterState(ClimateState):
    """Masking state for attribute access control."""
    hvac_mode: bool = True  # type: ignore[assignment]
    temperature: bool = True
    target_temp_low: bool = True
    target_temp_high: bool = True
    humidity: bool = True
    fan_mode: bool = True  # type: ignore[assignment]
    preset_mode: bool = True  # type: ignore[assignment]
    swing_mode: bool = True  # type: ignore[assignment]
    swing_horizontal_mode: bool = True  # type: ignore[assignment]

    @classmethod
    def from_keys(cls, attributes: list[str]) -> FilterState:
        """Create a FilterState with values set to True for the given attributes."""
        data = {f.name: False for f in fields(cls)}
        for attr in attributes:
            if attr in data:
                data[attr] = True
        return cls(**data)


@dataclass(frozen=True)
class ChangeState(ClimateState):
    """Deviation between a member's current state and the group's TargetState.

    Only attributes that deviate from the target are populated — all others are
    None. Float attributes use FLOAT_TOLERANCE to suppress noise; the member
    and group offsets are applied to the target before comparison, so a member
    that only mirrors them shows no deviation.

    This is the *deviation* (`new_state` vs target), not the event's own change
    (`old_state` vs `new_state`) — whether the member did it is decided by the
    caller (`keep_member_changes()` / `is_member_change()`).
    """
    entity_id: str | None = None

    @classmethod
    def from_event(
        cls,
        event: Event,
        group: ClimateGroupHelper,
    ) -> ChangeState:
        """Build a ChangeState from a state_changed event vs. the group's TargetState."""
        entity_id = event.data.get("entity_id")
        new_state = event.data.get("new_state")
        if new_state is None or group.shared_target_state is None:
            return cls(entity_id=entity_id)

        deviations: dict[str, Any] = {}
        # Iterate over ClimateState fields only — ignores ChangeState metadata (entity_id)
        for f in fields(ClimateState):
            key = f.name
            target_val = _member_target_value(group, entity_id, key)

            if key == "hvac_mode":
                member_val = new_state.state
            else:
                member_val = new_state.attributes.get(key, None)

            if target_val is None or member_val is None or member_val == target_val:
                continue

            # Tolerance only for the setpoints; modes and presets are strings
            # and compare exactly.
            if key in SETPOINT_ATTRS and _values_match(target_val, member_val):
                continue

            deviations[key] = member_val

        return cls(entity_id=entity_id, **deviations)

    def attributes(self) -> dict[str, Any]:
        """Return deviated attributes, excluding entity_id metadata."""
        data = self.to_dict()
        data.pop("entity_id", None)
        return data


class BaseStateManager:
    """Base state management with Template Method pattern.
    
    Architecture:
    - All managers share the same TargetState via _group.shared_target_state
    - Source-based access control via `update()`
    - Immutable state updates via TargetState.update()
    
    Hooks (override in derived classes):
    - `_filter_update()`: Block or allow an update (return bool)
    - `_before_apply()`: Act on an accepted update before it is applied

    Helpers (shared logic, used by hooks):
    - `_check_partial_sync()`: Check Last Man Standing logic
    
    Derived classes should override SOURCE to set their identity.
    """

    SOURCE: str = "state_manager"  # Default source, override in derived classes
    # Whether a setpoint written by this source ends a device preset in the
    # target. A user or the schedule asks for a temperature; an adoption only
    # reports one, and a device in its preset reports the preset's value.
    ENDS_DEVICE_PRESET: bool = False

    def __init__(self, group: ClimateGroupHelper) -> None:
        """Initialize the state manager."""
        self._group = group

    @property
    def target_state(self) -> TargetState:
        """Return the current target state from central source."""
        return self._group.shared_target_state

    def _resolve_group_preset(self, kwargs: dict[str, Any]) -> dict[str, Any]:
        """Merge a virtual group preset's payload and track activation/exit on run_state.

        This is the sole owner of `run_state.active_virtual_preset`. It sits
        behind `_filter_update()` on purpose: a rejected update (a blocked
        device adoption, partial sync, or an isolated entity) must not mark a
        preset active either — the name and the setpoints have to stay in step.

        Display and execution are separate: the virtual name lives only in
        `run_state.active_virtual_preset`; `target_state.preset_mode` carries the
        native expectation (a native name or `PRESET_NONE`). The preset is exited
        when a native preset replaces it, or when kwargs touches one of its
        attributes.
        """
        # `kwargs` is always a dict here (update() passes **kwargs), so the
        # empty-payload pass-through in resolve_preset() cannot return None.
        kwargs = self._group.preset_manager.resolve_preset(kwargs) or kwargs
        preset_mode = kwargs.get("preset_mode")
        is_virtual = self._group.preset_manager.is_virtual(preset_mode)
        was_active = self._group.run_state.active_virtual_preset

        if is_virtual:
            # Switching between virtual presets.
            if was_active != preset_mode:
                self._group.run_state = replace(self._group.run_state, active_virtual_preset=preset_mode)
            # The target keeps the native expectation, not the virtual name.
            kwargs["preset_mode"] = PRESET_NONE
        elif was_active:
            if preset_mode is not None:
                # A native preset replaces the virtual one — it owns preset_mode now.
                self._group.run_state = replace(self._group.run_state, active_virtual_preset=None)
            else:
                active_payload = self._group.preset_manager.get_payload(was_active)
                if active_payload and set(kwargs.keys()) & set(active_payload.keys()):
                    self._group.run_state = replace(self._group.run_state, active_virtual_preset=None)
                    kwargs["preset_mode"] = PRESET_NONE

        # Re-selecting the preset that is already active counts as a fresh
        # instruction, not a repeat: the user asked for its values again, and a
        # takeover (reset, manual slider) may have withdrawn some in between.
        # Dropping the claims first makes the sync below re-apply them — the
        # registry never has to know why it is being called.
        if is_virtual and preset_mode == was_active:
            self._group.slot_meta_processor.ownership.release_all(SOURCE_PRESET)
            self._group.preset_manager.sync_meta_claims()
        elif self._group.run_state.active_virtual_preset != was_active:
            self._group.preset_manager.sync_meta_claims()

        return kwargs

    def update(self, entity_id: str | None = None, **kwargs: Any) -> bool:
        """Update target_state with source tracking; False if the filter blocked it.

        Template Method workflow:
        1. Filter via `_filter_update()` (hook)
        2. Act on the accepted update before it is applied via `_before_apply()` (hook)
        3. Resolve virtual group presets (`_resolve_group_preset()`)
        4. Add metadata (source, entity_id, timestamp)
        5. Update the central shared_target_state
        """
        # HA may pass entity_id as a list (e.g. from async_set_temperature kwargs) — normalize to str
        if isinstance(entity_id, list):
            entity_id = entity_id[0] if entity_id else None

        if not self._filter_update(entity_id, kwargs):
            return False

        self._before_apply(kwargs)
        kwargs = self._resolve_group_preset(kwargs)
        self._apply_preset_rules(kwargs)

        # Inject source metadata (source, entity, timestamp)
        context = self._group._context
        if self.SOURCE == "group" and bool(context and context.user_id and not context.parent_id):
            kwargs["last_source"] = "ui"
        else:
            kwargs["last_source"] = self.SOURCE
            
        last_entity = entity_id or self._group.entity_id
        kwargs["last_entity"] = last_entity
        kwargs["last_timestamp"] = time.time()

        self._group.shared_target_state = self._group.shared_target_state.update(**kwargs)
        _LOGGER.debug("[%s] TargetState updated (source=%s): %s", self._group.entity_id, kwargs["last_source"], kwargs)

        # Notify isolation handlers if hvac_mode changed (for HVAC_MODE trigger)
        if "hvac_mode" in kwargs:
            for handler in self._group.member_isolation_handlers:
                handler.on_target_hvac_mode_changed(kwargs["hvac_mode"])

        # Unlike every other target attribute, this one is never echoed back by
        # a device, so no member event follows to drive the aggregation — the
        # only other place the humidity condition is evaluated.
        if "humidity" in kwargs:
            self._group.range_template_manager.check_humidity(
                self._group._attr_current_humidity, kwargs["humidity"]
            )

        if "temperature" in kwargs:
            self._group.presence_override_manager.on_target_temperature_changed()

        # A manual write (user command or MIRROR adoption) starts/renews the
        # hold that defers the schedule's climate payload; the schedule's own
        # writes and restores pass through the source filter.
        self._group.schedule_hold_manager.on_target_state_write(kwargs["last_source"])

        return True

    def _apply_preset_rules(self, kwargs: dict[str, Any]) -> None:
        """Rewrite `preset_mode` in `kwargs` for the two rules every write follows.

        `none` reaches the target only where the group offers it — the reported
        value must never fall outside `preset_modes`, and a device may report
        `none` it does not offer. A setpoint from a user or the schedule ends a
        device preset the target holds: preset and own temperature exclude each
        other on the devices. Runs after `_resolve_group_preset()`, which has
        already turned a group preset into `none`.
        """
        preset_manager = self._group.preset_manager
        preset = kwargs.get(ATTR_PRESET_MODE)
        if preset == PRESET_NONE:
            if not preset_manager.offers_preset_none():
                kwargs[ATTR_PRESET_MODE] = None
        elif (
            preset is None
            and self.ENDS_DEVICE_PRESET
            and any(kwargs.get(attr) is not None for attr in TEMP_TARGET_ATTRS)
            and preset_manager.is_device_preset(self.target_state.preset_mode)
        ):
            kwargs[ATTR_PRESET_MODE] = PRESET_NONE if preset_manager.offers_preset_none() else None

    def _filter_update(self, entity_id: str | None, kwargs: dict[str, Any]) -> bool:
        """Filter hook — return False to block this update.

        `kwargs` is mutable: an override may drop or rewrite single attributes
        instead of blocking the whole update.
        """
        return True

    def _before_apply(self, kwargs: dict[str, Any]) -> None:
        """Hook — runs once the filter accepted the update. No-op by default.

        Sees the raw `kwargs`, before a group preset is resolved into them and
        before the target is written.
        """

    def _check_partial_sync(self, entity_id: str | None, kwargs: dict[str, Any]) -> bool:
        """Check Partial Sync / Last Man Standing logic.

        Blocks updating TargetState HVACMode.OFF unless this is the last active member.
        """
        if not self._group.config.get(CONF_IGNORE_OFF_MEMBERS_SYNC):
            return True

        if kwargs.get(ATTR_HVAC_MODE) != HVACMode.OFF:
            return True

        if active_members := other_active_members(self._group, entity_id):
            _LOGGER.debug("[%s] Blocking sync_mode OFF update due to partial sync (Active members: %s)", self._group.entity_id, active_members)
            return False

        _LOGGER.debug("[%s] Allowing sync_mode OFF update (Last Man Standing logic)", self._group.entity_id)
        return True


class ClimateStateManager(BaseStateManager):
    """State Manager for ClimateGroupHelper operations.

    Direct group commands always update `shared_target_state`, even while a
    blocking source is active — blocks hold back member actuation, not the
    group's intended target.
    """

    SOURCE = "group"
    ENDS_DEVICE_PRESET = True

    def __init__(self, group: ClimateGroupHelper) -> None:
        """Initialize the climate state manager."""
        super().__init__(group)

    def _filter_update(self, entity_id: str | None, kwargs: dict[str, Any]) -> bool:  # noqa: ARG002
        """Filter user updates (isolated entity guard only; blocks never reject group commands)."""
        if entity_id and entity_id in self._group.run_state.isolated_members:
            _LOGGER.debug("[%s] TargetState update blocked: %s is isolated", self._group.entity_id, entity_id)
            return False
        return True

    def _before_apply(self, kwargs: dict[str, Any]) -> None:
        """A direct temperature replaces the user's offset intent — reset it.

        Runs before the group preset is resolved, so a preset's temperature
        keeps the offset, and before the target write, so the presence hooks it
        triggers already see 0.0.
        """
        if TEMP_TARGET_ATTRS & set(kwargs) and ATTR_PRESET_MODE not in kwargs:
            reset_group_offset(self._group)

    def update(self, entity_id: str | None = None, **kwargs: Any) -> bool:
        """Update target_state and notify the blocks a group command may concern.

        The hooks run after every accepted update and check their own source: a
        preset's meta-key can start a block during the update itself, so
        `blocked` before the update is not enough.
        """
        was_off = self.target_state.hvac_mode == HVACMode.OFF
        was_blocked = self._group.run_state.blocked
        if not super().update(entity_id, **kwargs):
            return False
        self._group.window_override_manager.on_group_target_changed()
        if was_off and self.target_state.hvac_mode not in (None, HVACMode.OFF):
            self._group.presence_override_manager.on_group_switched_on()
        if (
            was_blocked
            or self._group.run_state.blocked
            or (SETPOINT_ATTRS | {ATTR_PRESET_MODE}) & set(kwargs)
        ):
            # A command held back by a block, a setpoint the members already run or
            # none takes (humidity without a humidistat), or a preset (group state,
            # no member echoes a group preset) produces no member echo, and the
            # entity does not poll — publish so the card and restart restore stay
            # current.
            self._group.async_defer_or_update_ha_state()
        return True


class SyncModeStateManager(BaseStateManager):
    """State Manager with Sync Mode specific filters."""

    SOURCE = "sync_mode"

    def __init__(self, group: ClimateGroupHelper) -> None:
        """Initialize the sync mode state manager."""
        super().__init__(group)

    def _is_blocked(self, entity_id: str | None) -> bool:
        """Return True if an active block holds a member-originated update back.

        Adopt Manual Changes is a Window Control option for direct device
        changes: it can only let an update through while the window is the sole
        block.
        """
        sources = self._group.run_state.blocking_sources
        if not sources:
            return False
        if sources != {"window"}:
            _LOGGER.debug("[%s] TargetState update blocked by %s (source=%s)", self._group.entity_id, sorted(sources), self.SOURCE)
            return True
        adopt = self._group._window_adopt_manual_changes
        if adopt == AdoptManualChanges.ALL:
            _LOGGER.debug("[%s] Window open, adopting change (Passive Tracking, source=%s)", self._group.entity_id, self.SOURCE)
            return False
        if adopt == AdoptManualChanges.MASTER_ONLY and entity_id == self._group._master_entity_id:
            _LOGGER.debug("[%s] Window open, adopting master change (Passive Tracking, source=%s)", self._group.entity_id, self.SOURCE)
            return False
        _LOGGER.debug("[%s] TargetState update from %s blocked by open window (source=%s)", self._group.entity_id, entity_id, self.SOURCE)
        return True

    def _filter_update(self, entity_id: str | None, kwargs: dict[str, Any]) -> bool:
        """Apply sync-mode specific filters."""
        if entity_id and entity_id in self._group.run_state.isolated_members:
            _LOGGER.debug(
                "[%s] TargetState update blocked: %s is isolated. Current set: %s",
                self._group.entity_id, entity_id, list(self._group.run_state.isolated_members)
            )
            return False

        # 1. Blocking Mode Filter
        if self._is_blocked(entity_id):
            return False

        # 2. Partial Sync Filter (Last Man Standing)
        return self._check_partial_sync(entity_id, kwargs)


class AdoptStateManager(SyncModeStateManager):
    """State Manager for the adopt_only sync mode.

    Adoption is identical to MIRROR — the mode differs only in not pushing the
    result at the members, which is decided in `resync()`, not here. So every
    filter of the sync-mode manager applies unchanged, Last Man Standing
    included: it *is* the "is anything still running?" threshold this mode is
    built around.

    Only two things are its own:
    - `SOURCE`, so `last_source` tells this adoption from the mirroring one.
    - The boost filter. MIRROR aborts a running boost when it adopts and then
      pushes the new target; without a push the boost would keep the members on
      its own setpoint while the target silently moved underneath it.
    """

    SOURCE = "adopt_only"

    def _filter_update(self, entity_id: str | None, kwargs: dict[str, Any]) -> bool:
        """Apply the sync-mode filters, plus a boost guard."""
        if self._group.run_state.boost_temperature is not None:
            _LOGGER.debug("[%s] AdoptState update blocked (boost active)", self._group.entity_id)
            return False

        return super()._filter_update(entity_id, kwargs)

    def _check_partial_sync(self, entity_id: str | None, kwargs: dict[str, Any]) -> bool:
        """Last Man Standing, independent of the "respect member off state" option.

        For the other sync modes that option answers "should an off member be
        left alone by the enforcement", and gating the target update on it is
        consistent there: a mode that pushes can correct a target it took too
        eagerly. This mode never pushes, so a premature OFF just stands — and
        the group would report itself off while members keep heating, with the
        next restore turning them off for real.

        The threshold is what this mode is: the group is off once nothing runs
        any more, not as soon as one device does.
        """
        if kwargs.get(ATTR_HVAC_MODE) != HVACMode.OFF:
            return True

        if active_members := other_active_members(self._group, entity_id):
            _LOGGER.debug(
                "[%s] Blocking adopt_only OFF update — still active: %s",
                self._group.entity_id, active_members,
            )
            return False

        return True


class WindowControlStateManager(BaseStateManager):
    """State Manager for Window Control.
    
    Window Control does NOT modify target_state at all.
    This manager blocks ALL updates - it's effectively read-only.
    Window Control uses call_immediate() directly.
    """

    SOURCE = "window_control"

    def __init__(self, group: ClimateGroupHelper) -> None:
        """Initialize the window control state manager."""
        super().__init__(group)

    def _filter_update(self, entity_id: str | None, kwargs: dict[str, Any]) -> bool:
        """Block all updates - Window Control is read-only."""
        _LOGGER.debug("[%s] TargetState update blocked for WindowControl", self._group.entity_id)
        return False


class ScheduleStateManager(BaseStateManager):
    """State Manager for Schedule updates.

    No filter overrides - Schedule updates are ALWAYS allowed.
    This is intentional: the schedule must be able to prepare target_state
    even when blocking_mode is active (background prep for window close).
    """

    SOURCE = "schedule"
    ENDS_DEVICE_PRESET = True

    def __init__(self, group: ClimateGroupHelper) -> None:
        """Initialize the schedule state manager."""
        super().__init__(group)
