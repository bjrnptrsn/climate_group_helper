"""Sync mode logic for the climate group."""

from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import fields
from typing import TYPE_CHECKING, Any

from homeassistant.components.climate import HVACMode
from homeassistant.core import Event, State

from .climate_keys import ATTR_PRESET_MODE
from .const import (
    CONF_IGNORE_OFF_MEMBERS_SYNC,
    CONF_SYNC_ATTRS,
    CONF_SYNC_MODE,
    META_KEY_SYNC_ATTRS,
    META_KEY_SYNC_MODE,
    SETPOINT_ATTRS,
    STARTUP_BLOCK_DELAY,
    SYNC_TARGET_ATTRS,
    TEMP_TARGET_ATTRS,
    SyncMode,
)
from .state import (
    ClimateState,
    FilterState,
    is_available,
    is_member_change,
    keep_member_changes,
)

if TYPE_CHECKING:
    from .climate import ClimateGroupHelper
    from .service_call import SyncCallHandler
    from .state import AdoptStateManager, SyncModeStateManager, TargetState

_TRUSTED_CONTEXT_IDS = frozenset(
    {
        "service_call",
        "group",
        "sync_mode",
        "window_control",
        "presence",
        "schedule",
        "switch",
        "switch_enforce",
        "override",
        "isolation",
        "member_template",
    }
)

# Subset of _TRUSTED_CONTEXT_IDS whose echoes are suppressed wholesale early in
# resync() (blocking/restore/override side effects are never external changes).
# INVARIANT BREAK (deliberate): "isolation_restore" is NOT in _TRUSTED_CONTEXT_IDS.
# Its echo must reach the enforcement branch (own_echo=False → active blocking
# sources re-apply their state when isolation ends during a block), but it must
# never be MIRROR-adopted — hence the suppression here.
#
# That makes this check the *only* thing keeping isolation_restore out of
# adoption, so it must inspect both context paths, the same two `_is_own_echo()`
# follows — `event.context.id` first, then `origin_event.context.id`. Same
# paths, not the same guards: `_is_own_echo()` additionally requires a
# call_service/climate origin, this check follows it unconditionally. That is
# deliberate — erring looser is the safe direction, since missing the echo is
# what would let it be adopted. Production HA normally takes the second path, so
# checking only the first misses the echo.
_BLOCKING_ECHO_CONTEXT_IDS = frozenset(
    {"window_control", "isolation", "presence", "isolation_restore", "override"}
)

_LOGGER = logging.getLogger(__name__)


class SyncModeHandler:
    """Synchronizes group state with members using Lock or Mirror mode.

    Sync Modes:
    - DISABLED: No enforcement, passive aggregation only
    - ADOPT_ONLY: Adopts member changes like MIRROR, but never pushes them on.
      An incoming OFF is adopted only once no member is running any more.
    - LOCK: Reverts member deviations to group target
    - MIRROR: Adopts member changes and propagates to all members
    - MASTER_LOCK: Only the master entity can change the group target

    Uses "Persistent Target State" — the group's target_state is the
    single source of truth for what the desired state should be.
    """

    def __init__(self, group: ClimateGroupHelper):
        """Initialize the sync mode handler."""
        self._group = group
        self._hass = group.hass
        self._sync_mode = SyncMode(
            self._group.config.get(CONF_SYNC_MODE, SyncMode.DISABLED)
        ) if self._group.advanced_mode else SyncMode.DISABLED
        self._filter_state = FilterState.from_keys(
            self._group.config.get(CONF_SYNC_ATTRS, SYNC_TARGET_ATTRS)
        )
        _LOGGER.debug(
            "[%s] Initialize sync mode: %s with FilterState: %s",
            group.log_id, self._sync_mode, self._filter_state
        )
        self._active_sync_tasks: set[asyncio.Task[Any]] = set()

    @property
    def sync_mode(self) -> SyncMode:
        """Return the effective sync mode (respecting schedule overrides)."""
        if META_KEY_SYNC_MODE in self._group.run_state.config_overrides:
            try:
                return SyncMode(self._group.run_state.config_overrides[META_KEY_SYNC_MODE])
            except ValueError:
                _LOGGER.warning(
                    "[%s] Invalid sync_mode meta-key value '%s', falling back to configured mode",
                    self._group.entity_id, self._group.run_state.config_overrides[META_KEY_SYNC_MODE],
                )
        return self._sync_mode

    @property
    def state_manager(self) -> SyncModeStateManager:
        """Return the state manager for sync mode operations."""
        return self._group.sync_mode_state_manager

    @property
    def adopt_state_manager(self) -> AdoptStateManager:
        """Return the state manager for adopt_only operations."""
        return self._group.adopt_state_manager

    @property
    def call_handler(self) -> SyncCallHandler:
        """Return the call handler for sync mode operations."""
        return self._group.sync_mode_call_handler

    @property
    def target_state(self) -> TargetState:
        """Return the current target state (from central source)."""
        return self.state_manager.target_state

    @property
    def filter_state(self) -> FilterState:
        """Return the current filter state (respecting schedule overrides)."""
        if META_KEY_SYNC_ATTRS in self._group.run_state.config_overrides:
            override_value = self._group.run_state.config_overrides[META_KEY_SYNC_ATTRS]
            try:
                return FilterState.from_keys(override_value)
            except TypeError:
                # SlotMetaProcessor validates this value before it enters config_overrides,
                # but this property runs synchronously in the event-callback path — fail
                # safe to the config baseline instead of raising into resync().
                _LOGGER.warning(
                    "[%s] Invalid sync_attributes override %r — falling back to config baseline",
                    self._group.entity_id, override_value,
                )
                return self._filter_state
        return self._filter_state

    def async_teardown(self) -> None:
        """Cancel all pending enforcement tasks."""
        for task in self._active_sync_tasks:
            task.cancel()
        self._active_sync_tasks.clear()

    def resync(self) -> None:
        """Process a member state_changed event and enforce the configured sync mode.

        Call order:
        1. Startup block — reject all events during the first STARTUP_BLOCK_DELAY seconds.
        2. Transient guard — drop unavailable/unknown new_state events entirely.
        3. MEMBER_OFF isolation — always runs, even when sync_mode is DISABLED.
        4. Blocking-source enforcement — active override managers re-enforce their state.
        5. Echo detection — own echoes are filtered or selectively adopted (side-effect
           adoption for attributes we changed as a side effect of another command).
        6. Sync-mode logic — MIRROR adopts, LOCK reverts, MASTER_LOCK does both.
        7. Enforcement — call_debounced() pushes target_state to out-of-sync members.

        Range-Template-covered members are excluded from all adoption paths (steps 5 and 6);
        their changeover is driven independently by TemplateCallHandler.
        """

        # Block during startup to prevent initial state flood from overwriting target_state.
        # startup_time is always armed in async_added_to_hass(); the is-not-None guard
        # keeps the suppression window the only gate — sync can never be blocked forever.
        startup_time = self._group.run_state.startup_time
        if startup_time is not None and (time.monotonic() - startup_time) < STARTUP_BLOCK_DELAY:
            _LOGGER.debug("[%s] Startup phase, sync blocked", self._group.entity_id)
            return

        if self._group.event is None or self._group.change_state is None or self._group.change_state.entity_id is None:
            return

        event = self._group.event
        origin_event = getattr(event.context, "origin_event", None)
        member_id = self._group.change_state.entity_id
        deviations = self._group.change_state.attributes()
        old_state = event.data.get("old_state")
        new_state = event.data.get("new_state")
        own_echo = self._is_own_echo(event)

        if self._is_transient_state_event(event):
            return

        if not own_echo:
            # MEMBER_OFF isolation trigger: runs before the DISABLED guard so it works
            # even when sync enforcement is off.
            for handler in self._group.member_isolation_handlers:
                handler.check_member_off_isolation()

            if not self._has_relevant_changes(event):
                return

            # Block enforcement: each active blocking source enforces its own state.
            # Runs before the DISABLED guard so blocking is always enforced regardless
            # of sync_mode. Each enforce_override() is a no-op if its source is inactive.
            if self._group.run_state.blocking_sources:
                for enforce in (
                    self._group.switch_override_manager.enforce_override,
                    self._group.window_override_manager.enforce_override,
                    self._group.presence_override_manager.enforce_override,
                ):
                    task = self._hass.async_create_background_task(
                        enforce(), name="climate_group_block_enforcement"
                    )
                    self._active_sync_tasks.add(task)
                    task.add_done_callback(self._active_sync_tasks.discard)

        if not deviations:
            return

        # Ignore echoes from blocking operations. These side effects
        # (e.g. window_control restore, isolation restore, presence override) are
        # not external changes. Both context paths are checked, as in
        # `_is_own_echo()` — see `_BLOCKING_ECHO_CONTEXT_IDS`.
        echo_context_id = event.context.id
        if echo_context_id not in _BLOCKING_ECHO_CONTEXT_IDS and origin_event is not None:
            echo_context_id = origin_event.context.id

        if echo_context_id in _BLOCKING_ECHO_CONTEXT_IDS:
            _LOGGER.debug("[%s] Ignoring '%s' echo", self._group.entity_id, echo_context_id)
            return

        # filter_state is a property reading config_overrides on every access —
        # resolve once and reuse it for both adoption branches below.
        filter_dict = self.filter_state.to_dict()

        # Deep Origin Analysis: Did we cause this change?
        if own_echo:
            # Master/Lock: the master's preset value is a side effect of our own
            # preset command, which "Sender Wins" would discard. Taken only when the
            # master's preset changed in this event — a setpoint echoed without one
            # is its answer to a value we ordered (clamped, rounded).
            master_preset_echo = (
                self.sync_mode == SyncMode.MASTER_LOCK
                and member_id == self._group._master_entity_id
                and is_available(old_state)
                and old_state.attributes.get(ATTR_PRESET_MODE) != new_state.attributes.get(ATTR_PRESET_MODE)
            )
            if origin_event is None and not master_preset_echo:
                return
            # Same rule as the fresh-event adoption (`_adopt_fresh_change`):
            # while a boost runs no member report is adopted. A call sent just
            # before the boost started can still deliver its echo mid-boost;
            # adopting its side effect would drift target_state out from under
            # the running boost.
            if self._group.run_state.boost_temperature is not None:
                _LOGGER.debug("[%s] Ignoring own-echo side effect during boost", self._group.entity_id)
                return
            # Covered members are owned by the Range Template: like the fresh
            # branch, adopt nothing they report. "Sender Wins" alone does not
            # stop it — it is open while the target carries no origin entity.
            if self._group.range_template_manager.is_covered_state(new_state):
                return
            if master_preset_echo:
                accepted = deviations
            else:
                accepted = self._filter_echo_changes(origin_event, deviations, member_id)
            # Like the fresh-event adoption: a side effect is adopted only when
            # the event actually changed it, not merely because it deviates.
            accepted = keep_member_changes(self._group, accepted, member_id, old_state, new_state)
            if not master_preset_echo:
                accepted = self._drop_preset_setpoints(new_state, accepted)
            # The Mirror/Lock split (`sync_attributes`) applies to adopted side
            # effects too: an attribute the user excluded from mirroring must not
            # slip into target_state through an echo.
            if accepted and (
                master_preset_echo
                or self.sync_mode
                in (SyncMode.MIRROR, SyncMode.MIRROR_LOCK, SyncMode.MASTER_LOCK, SyncMode.ADOPT_ONLY)
            ):
                accepted = {
                    key: value for key, value in accepted.items() if filter_dict.get(key)
                }
            if accepted:
                _LOGGER.debug("[%s] Adopting side effects: %s", self._group.entity_id, accepted)
                accepted = self._reverse_offset_temperatures(member_id, accepted)
                # Same manager choice as the fresh-event branch below: an adopted
                # side effect is an adoption like any other, so ADOPT_ONLY's own
                # guards (boost, unconditional Last Man Standing) must cover it.
                manager = (
                    self.adopt_state_manager
                    if self.sync_mode == SyncMode.ADOPT_ONLY
                    else self.state_manager
                )
                # The master's value must reach the members: the own echo drives no
                # enforcement of its own.
                if manager.update(entity_id=member_id, **accepted) and master_preset_echo:
                    self._enforce_target()
            return

        # --- Fresh Event (external change) ---
        _LOGGER.debug("[%s] External change: %s from %s", self._group.entity_id, deviations, member_id)

        if self.sync_mode == SyncMode.DISABLED:
            return

        # While a member is off, its setpoints are either the placeholder of
        # its own off transition or a deliberate value. The member's own state
        # decides, not the target's mode — a single member switching off keeps
        # the target on (Last Man Standing). The early return also suppresses
        # enforcement when nothing but off-induced setpoints arrived.
        if old_state is not None and new_state is not None and new_state.state == HVACMode.OFF:
            for attr in list(deviations):
                if attr in SETPOINT_ATTRS and not is_member_change(
                    self._group, member_id, attr, old_state, new_state
                ):
                    del deviations[attr]
            if not deviations:
                _LOGGER.debug("[%s] Ignoring off-induced setpoint changes", self._group.entity_id)
                return

        # Adopt only what this event actually changed (see `keep_member_changes`).
        # `deviations` itself stays whole — the enforcement below and Last Man
        # Standing read it.
        adoptable = keep_member_changes(self._group, deviations, member_id, old_state, new_state)

        # 1. Mirror mode: adopt filtered changes into target_state.
        # Guard: skip adoption on reconnect (old_state was unavailable/unknown) — the device
        # is reporting its restored hardware state, not a deliberate user change.
        # LOCK enforcement below still runs to correct the member if needed.
        is_reconnect = old_state is not None and not is_available(old_state)

        # Member-Template ownership: covered members are owned by the Range Template.
        # Their physical mode is implementation detail, NOT a user intention — never adopt
        # it into target_state (would corrupt the heat_cool target and disable the template).
        # Changeover/correction for these members is driven by the TemplateCallHandler.
        # `new_state` is already template-rendered (_state_change_listener recomputes
        # entity_ids before wrapping), so this alone is authoritative.
        is_covered = self._group.range_template_manager.is_covered_state(new_state)

        # ADOPT_ONLY adopts like MIRROR and skips the enforcement at the end, so
        # it shares every guard above. What its own state manager adds is the
        # Last-Man-Standing threshold for an incoming OFF. It also leaves a
        # running boost alone: that manager refuses to adopt during one, and
        # without a push nothing would carry an adopted target to the members.
        if (
            self.sync_mode in (SyncMode.MIRROR, SyncMode.MIRROR_LOCK, SyncMode.ADOPT_ONLY)
            and not is_reconnect
            and not is_covered
        ):
            filtered = {key: value for key, value in adoptable.items() if filter_dict.get(key)}
            if filtered := self._drop_preset_setpoints(new_state, filtered):
                filtered = self._reverse_offset_temperatures(member_id, filtered)
                if self.sync_mode == SyncMode.ADOPT_ONLY:
                    self.adopt_state_manager.update(entity_id=member_id, **filtered)
                else:
                    self._adopt_fresh_change(member_id, filtered)

        # 2. Lock mode: only accept "Last Man Standing" OFF (Partial Sync).
        # Covered members excluded — a physically-off template member in the deadband is
        # logically heat_cool, not a group-off signal.
        if self.sync_mode in (SyncMode.LOCK, SyncMode.MIRROR_LOCK) and not is_covered:
            if (
                self._group.config.get(CONF_IGNORE_OFF_MEMBERS_SYNC)
                and deviations.get("hvac_mode") == HVACMode.OFF
                and self.target_state.hvac_mode != HVACMode.OFF
            ):
                if self.state_manager.update(entity_id=member_id, hvac_mode=HVACMode.OFF):
                    if self._group.run_state.boost_temperature is not None:
                        self._group.boost_override_manager.abort(push=True)
                    _LOGGER.debug("[%s] Last Man Standing: accepted OFF from %s", self._group.entity_id, member_id)

        # 3. Master/Lock mode: master adopts (MIRROR), non-master reverts (LOCK)
        if self.sync_mode == SyncMode.MASTER_LOCK:
            if self._group.run_state.master_fallback_active:
                # Master is unavailable — without a reference state there is nothing to enforce.
                # Non-masters are intentionally left free until the master returns.
                _LOGGER.debug("[%s] MASTER_LOCK enforcement skipped (master fallback active)", self._group.entity_id)
                return
            master_id = self._group._master_entity_id
            if master_id and member_id == master_id and not is_covered and not is_reconnect:
                if filtered := {key: value for key, value in adoptable.items() if filter_dict.get(key)}:
                    filtered = self._reverse_offset_temperatures(member_id, filtered)
                    self._adopt_fresh_change(member_id, filtered)
            # Non-master changes are enforced (reverted) via call_debounced below

        # ADOPT_ONLY is the adoption without the push: the target adopts the
        # members, it never drives them. The enforcement below is not staggered
        # by sync mode, so without this return the mode would send commands.
        if self.sync_mode == SyncMode.ADOPT_ONLY:
            return

        self._enforce_target()

    def _enforce_target(self) -> None:
        """Enforce target state on all members (skip during temporary state: blocking mode or boost)."""
        if not self._group.run_state.temporary_state_active:
            sync_task = self._hass.async_create_background_task(
                self.call_handler.call_debounced(), name="climate_group_sync_enforcement"
            )
            self._active_sync_tasks.add(sync_task)
            sync_task.add_done_callback(self._active_sync_tasks.discard)
        else:
            _LOGGER.debug("[%s] Enforcement skipped (temporary state active)", self._group.entity_id)

    # --- Offset Helpers ---

    def _adopt_fresh_change(self, member_id: str, filtered: dict[str, Any]) -> None:
        """Adopt a member change, unless a boost runs and suppresses it.

        While a boost runs no member report is adopted: a slow device's (possibly
        long-delayed) confirmation of the boost setpoint carries a fresh context
        and is indistinguishable from a manual change, so both are ignored and
        the boost runs to its end, which restores the untouched target. Only
        `hvac_mode: off` is exempt — the boost never sends it, so it is the
        user's intent and takes the usual path: Last Man Standing decides, and
        the boost ends only when the OFF is actually adopted.
        """
        was_boost = self._group.run_state.boost_temperature is not None
        if was_boost and filtered.get("hvac_mode") != HVACMode.OFF:
            _LOGGER.debug("[%s] Ignoring member report during boost: %s", self._group.entity_id, filtered)
            return
        if self.state_manager.update(entity_id=member_id, **filtered):
            _LOGGER.debug("[%s] TargetState updated: %s", self._group.entity_id, self.target_state)
            if was_boost:
                self._group.boost_override_manager.abort(push=True)

    def _drop_preset_setpoints(self, new_state: State | None, data: dict[str, Any]) -> dict[str, Any]:
        """Drop the setpoints of a member that stands in the target's device preset.

        Its setpoint is the preset's own value, and a late report of it (a cloud
        device) cannot be told apart from a turn of the dial — adopted, MIRROR
        would send one device's preset value to all. "The target's" preset is
        the one it holds after this adoption, so a member switching into a
        preset in the same event is covered too.
        """
        preset = data.get(ATTR_PRESET_MODE, self.target_state.preset_mode)
        if (
            new_state is None
            or not self._group.preset_manager.is_device_preset(preset)
            or new_state.attributes.get(ATTR_PRESET_MODE) != preset
        ):
            return data
        return {key: value for key, value in data.items() if key not in TEMP_TARGET_ATTRS}

    def _reverse_offset_temperatures(self, entity_id: str, data: dict[str, Any]) -> dict[str, Any]:
        """Reverse-transform member temperatures to logical group values.

        When adopting a member's temperature in Mirror/Master-Lock mode,
        the member's actual value must be converted back to the group-level
        value by subtracting both the member's individual offset and the global group offset.
        Returns a new dict; the input is never mutated.
        """
        offset_map = self._group._temp_offset_map
        global_offset = self._group.run_state.group_offset
        member_offset = offset_map.get(entity_id, 0.0) if offset_map else 0.0

        total_offset = member_offset + global_offset
        if total_offset == 0.0:
            return data

        result = dict(data)
        for key in {"temperature", "target_temp_low", "target_temp_high"}:
            if key in result and result[key] is not None:
                result[key] = result[key] - total_offset
        return result

    # --- Echo Detection Helpers ---

    @staticmethod
    def _extract_origin_entity(origin_event: Event) -> str:
        """Extract the origin entity from parent_id, set by `_get_parent_id`."""
        return origin_event.context.parent_id or ""

    def _has_relevant_changes(self, event: Event) -> bool:
        """Return True if the event changed at least one ClimateState field.

        Filters out display-only updates (e.g. current_temperature, hvac_action)
        that cannot affect sync decisions or enforcement.
        Uses event.data directly — the event is already template-rendered by
        _state_change_listener, so read_member_event would double-wrap it.
        """
        new_state = event.data.get("new_state")
        old_state = event.data.get("old_state")
        if not new_state or not old_state:
            return True
        if new_state.state != old_state.state:
            return True
        return any(
            new_state.attributes.get(f.name) != old_state.attributes.get(f.name)
            for f in fields(ClimateState)
            if f.name != "hvac_mode"
        )

    def _is_transient_state_event(self, event: Event) -> bool:
        """Return True if the event carries a transient (unavailable/unknown) new_state.

        Such events carry no meaningful climate state — the member is offline or
        initialising. There is nothing to adopt or enforce against.
        """
        new_state = event.data.get("new_state")
        if new_state is not None and not is_available(new_state):
            _LOGGER.debug(
                "[%s] Ignoring transient new_state (%s) from %s",
                self._group.entity_id, new_state.state, event.data.get("entity_id"),
            )
            return True
        return False

    def _is_own_echo(self, event: Event) -> bool:
        """Return True if the event was caused by one of our own service calls.

        Two detection paths:
        1. Direct context ID: some HA paths write state with the
           call's context directly (no origin_event chain). Check event.context.id
           against blocking-source IDs that are never external changes.
        2. Deep origin analysis: production HA wraps the state_changed event in an
           origin_event chain. Check origin_event.context.id against all trusted IDs.
        """
        if event.context.id in _TRUSTED_CONTEXT_IDS:
            return True

        origin_event = getattr(event.context, "origin_event", None)
        if (
            origin_event
            and origin_event.event_type == "call_service"
            and origin_event.data.get("domain") == "climate"
        ):
            return origin_event.context.id in _TRUSTED_CONTEXT_IDS

        return False

    def _filter_echo_changes(self, origin_event: Event, deviations: dict[str, Any], member_id: str | None) -> dict[str, Any]:
        """Filter echo changes, returning only accepted side effects.

        - Ordered attrs that match: Clean Echo -> ignored (already in sync)
        - Ordered attrs that differ: Dirty Echo -> ignored ("Order Wins")
        - Unordered attrs (side effects): Accepted only from origin entity ("Sender Wins")
        """
        service_data = origin_event.data.get("service_data", {})
        origin = self._extract_origin_entity(origin_event)
        accepted = {}

        for attr, new_value in deviations.items():
            if attr not in service_data:
                # Side effect: only accept from origin entity ("Sender Wins")
                if origin and member_id != origin:
                    _LOGGER.debug("[%s] Side effect rejected: %s != origin %s", self._group.entity_id, member_id, origin)
                    continue
                accepted[attr] = new_value
            else:
                # Ordered attr: ignore if value doesn't match ("Order Wins" / Dirty Echo)
                if service_data[attr] != new_value:
                    _LOGGER.debug("[%s] Dirty echo ignored: %s=%s (ordered %s)", self._group.entity_id, attr, new_value, service_data[attr])

        return accepted
