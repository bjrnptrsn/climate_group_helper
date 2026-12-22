"""Override managers — blocking sources, override state, and timers."""
from __future__ import annotations

import logging
from dataclasses import replace
from datetime import timedelta
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

from homeassistant.components.climate import HVACMode
from homeassistant.const import ATTR_TEMPERATURE
from homeassistant.core import State, callback
from homeassistant.helpers.event import async_call_later
from homeassistant.util import dt as dt_util

from .climate_keys import (
    ATTR_HVAC_MODE,
    ATTR_HVAC_MODES,
    ATTR_PRESET_MODE,
)
from .const import (
    CONF_PRESENCE_ACTION,
    CONF_PRESENCE_AWAY_OFFSET,
    CONF_PRESENCE_AWAY_PRESET,
    CONF_PRESENCE_AWAY_TEMPERATURE,
    CONF_SWITCH_ACTION,
    CONF_SWITCH_TEMPERATURE,
    CONF_WINDOW_ACTION,
    CONF_WINDOW_RESTORE_SCOPE,
    CONF_WINDOW_TEMPERATURE,
    SINGLE_SETPOINT_MODES,
    PresenceAction,
    SwitchAction,
    WindowControlAction,
    WindowRestoreScope,
)
from .isolation import drop_all_claims, reevaluate_all
from .member_template import setpoint_reaches
from .service_call import SYNC_TARGET, SyncTarget
from .state import available_state

if TYPE_CHECKING:
    from .climate import ClimateGroupHelper
    from .service_call import (
        OverrideCallHandler,
        PresenceCallHandler,
        SwitchCallHandler,
        SwitchEnforceCallHandler,
        WindowControlCallHandler,
    )

_LOGGER = logging.getLogger(__name__)


class OverrideHandler:
    """Coordinator for the override managers.

    Owns async_setup/async_teardown and routes the direct-command trigger to
    BoostOverrideManager. Individual managers are instantiated on
    ClimateGroupHelper and accessed directly by their respective modules
    (window_control, switch, climate).
    """

    def __init__(self, group: ClimateGroupHelper) -> None:
        self._group = group

    @property
    def override_manager(self) -> BoostOverrideManager:
        return self._group.boost_override_manager

    def async_setup(self) -> None:
        """Register the call trigger that aborts the boost on user commands."""
        self._group.climate_call_handler.register_call_trigger(self._on_service_call)

    def async_teardown(self) -> None:
        """Cancel any active boost timer."""
        self.override_manager._cancel_timer()

    @callback
    def _on_service_call(self, data: dict[str, Any] | None = None) -> None:  # noqa: ARG002
        """Abort boost on any direct user command."""
        self.override_manager.abort(push=True)


class BaseOverrideManager:
    """Base class for all override managers.

    Provides shared infrastructure:
    - call_handler property (override in derived classes)
    - enforce_block(): send OFF to deviating members during a block
    - _start_timer() / _cancel_timer(): shared timer slot, one timer at a time
    """

    OVERRIDE_NAME: str = "base"

    def __init__(self, group: ClimateGroupHelper) -> None:
        self._group = group
        self._hass = group.hass
        self._timer: Any = None

    @property
    def call_handler(self) -> OverrideCallHandler:
        """Return the call handler for this override manager. Override in subclasses."""
        return self._group.override_call_handler

    def _start_timer(self, duration: float, on_expired: Any) -> None:
        """Start an override timer."""
        if duration <= 0:
            return
        self._cancel_timer()

        @callback
        def _handle_timeout(_now: Any) -> None:
            self._timer = None
            self._hass.async_create_background_task(
                on_expired(), name=f"climate_group_override_expired:{self.OVERRIDE_NAME}"
            )

        self._timer = async_call_later(self._hass, duration, _handle_timeout)
        _LOGGER.debug(
            "[%s] %s timer started: %.0fs",
            self._group.entity_id, self.OVERRIDE_NAME, duration,
        )

    def _cancel_timer(self) -> None:
        """Cancel the active timer."""
        if self._timer:
            self._timer()
            self._timer = None
            _LOGGER.debug("[%s] %s timer cancelled", self._group.entity_id, self.OVERRIDE_NAME)

    def _block(self) -> None:
        """Add OVERRIDE_NAME to blocking_sources, stamping when it began.

        Publishes the block itself: a block with nothing to send (group already
        off) gets no member echo, and the group does not poll. The main switch
        block is restored after a restart from this published attribute.
        """
        run_state = self._group.run_state
        since = dict(run_state.blocking_since)
        # setdefault: a re-assert of an already-active block keeps the original
        # start, so the reported duration does not reset.
        since.setdefault(self.OVERRIDE_NAME, dt_util.utcnow())
        self._group.run_state = replace(
            run_state,
            blocking_sources=run_state.blocking_sources | {self.OVERRIDE_NAME},
            blocking_since=MappingProxyType(since),
        )
        self._group.async_defer_or_update_ha_state()

    def _unblock(self) -> None:
        """Remove OVERRIDE_NAME from blocking_sources and its timestamp; publish like `_block()`."""
        run_state = self._group.run_state
        since = dict(run_state.blocking_since)
        since.pop(self.OVERRIDE_NAME, None)
        self._group.run_state = replace(
            run_state,
            blocking_sources=run_state.blocking_sources - {self.OVERRIDE_NAME},
            blocking_since=MappingProxyType(since),
        )
        self._group.async_defer_or_update_ha_state()

    def _any_member_not_off(self) -> bool:
        """Return True if any reachable, non-isolated member has an HVAC mode other than OFF."""
        return any(
            (member_state := available_state(self._group.aggregator.read_member_state(entity_id)))
            and member_state.state != HVACMode.OFF
            for entity_id in self._group.climate_entity_ids
            if entity_id not in self._group.run_state.isolated_members
        )

    async def _resolve_remaining_blocks(self) -> None:
        """Re-assert the remaining active block with the highest priority."""
        sources = self._group.run_state.blocking_sources
        if "switch" in sources:
            await self._group.switch_override_manager.enforce_override()
        elif "window" in sources:
            await self._group.window_override_manager.enforce_override()
        elif "presence" in sources:
            await self._group.presence_override_manager.enforce_override()


class BoostOverrideManager(BaseOverrideManager):
    """Manages the boost override directly on the actuators without mutating target_state."""

    OVERRIDE_NAME = "boost"

    BOOST_SINGLE_MODES = SINGLE_SETPOINT_MODES

    async def activate(self, temperature: float, duration: float, hvac_mode: str | None = None) -> bool:
        """Start boost override directly on members.

        Rejected if any blocking source is active, or if no reachable member can
        take the boost mode with a single setpoint. TargetState is NOT modified.
        Returns False if rejected, True if started.
        """
        if self._group.run_state.blocking_sources:
            _LOGGER.warning(
                "[%s] Boost rejected: block active (%s)",
                self._group.entity_id, self._group.run_state.blocking_sources,
            )
            return False

        boost_mode = self.resolve_boost_mode(hvac_mode)
        if not self._has_recipient(boost_mode):
            _LOGGER.warning(
                "[%s] Boost rejected: no member can take mode %s with a single setpoint",
                self._group.entity_id, boost_mode,
            )
            return False

        end_time = dt_util.now() + timedelta(seconds=duration)
        self._group.run_state = replace(
            self._group.run_state,
            boost_temperature=temperature,
            boost_until=end_time,
        )

        self._start_timer(duration, self._on_expired)

        # The mode goes out only when it differs from the group target — a boost
        # in the group's own mode is a bare setpoint change, nothing else.
        payload: dict[str, Any] = {"temperature": temperature}
        if boost_mode != self._group.shared_target_state.hvac_mode:
            payload[ATTR_HVAC_MODE] = boost_mode

        await self.call_handler.call_immediate(payload)
        self._group.async_defer_or_update_ha_state()

        _LOGGER.debug(
            "[%s] Boost started: temperature=%s, mode=%s, duration=%.0fs",
            self._group.entity_id, temperature, boost_mode, duration,
        )
        return True

    def effective_mode(self) -> str:
        """The mode whose stored setpoint the group holds: its own, or for an OFF group the last active one."""
        mode = self._group.shared_target_state.hvac_mode
        if mode == HVACMode.OFF:
            return self._group.run_state.last_active_hvac_mode or HVACMode.HEAT
        return mode

    def resolve_boost_mode(self, hvac_mode: str | None) -> str:
        """The mode the boost runs in: an explicit one, else the group's own.

        `heat_cool` and `auto` carry no single setpoint and fall back to `heat`.
        """
        mode = hvac_mode or self.effective_mode()
        return mode if mode in self.BOOST_SINGLE_MODES else HVACMode.HEAT

    def _has_recipient(self, mode: str) -> bool:
        """True when at least one reachable member offers the mode and a single setpoint."""
        for entity_id in self._group.climate_entity_ids:
            if entity_id in self._group.run_state.isolated_members:
                continue
            state = available_state(self.capable_state(entity_id))
            if state is None:
                continue
            supported_modes = state.attributes.get(ATTR_HVAC_MODES)
            if supported_modes and mode not in supported_modes:
                continue
            if ATTR_TEMPERATURE not in state.attributes:
                continue
            return True
        return False

    def capable_state(self, entity_id: str):
        """The state that decides whether a member can take the boost.

        Range-Template-covered members are single-setpoint devices behind a range
        proxy: the proxy reports neither `temperature` nor the single-setpoint
        feature, so the physical state has to decide for them.
        """
        state = self._group.aggregator.read_member_state(entity_id)
        if state is not None and self._group.range_template_manager.is_covered_state(state):
            return self._group.hass.states.get(entity_id)
        return state

    def abort(self, push: bool = True) -> None:
        """Abort active boost.

        Cancels the timer, clears boost fields from run_state, and pushes the
        full target_state back to members (unless suppressed by an incoming block).
        """
        if self._group.run_state.boost_temperature is not None:
            self._cancel_timer()
            self._group.run_state = replace(
                self._group.run_state,
                boost_temperature=None,
                boost_until=None,
            )
            if push and not self._group.run_state.blocking_sources:
                self._hass.async_create_background_task(
                    self.call_handler.call_immediate(), name="climate_group_boost_abort_push"
                )
            self._group.async_defer_or_update_ha_state()
            _LOGGER.debug("[%s] Boost aborted (push=%s)", self._group.entity_id, push)

    async def _on_expired(self) -> None:
        """Boost timer expired — push full target_state back to members."""
        if self._timer is not None:
            # A newer timer is active — this expiry is stale (a new boost
            # replaced this one before its expiry task ran). The timer handle
            # itself is the identity marker, no token needed.
            _LOGGER.debug("[%s] Stale boost _on_expired skipped (new timer active)", self._group.entity_id)
            return
        if self._group.run_state.boost_temperature is None:
            return

        self._group.run_state = replace(
            self._group.run_state,
            boost_temperature=None,
            boost_until=None,
        )
        _LOGGER.debug("[%s] Boost expired, boost_temperature cleared", self._group.entity_id)

        if not self._group.run_state.blocking_sources:
            await self.call_handler.call_immediate()
        self._group.async_defer_or_update_ha_state()


class SwitchOverrideManager(BaseOverrideManager):
    """Manages the switch blocking source (main switch).

    The main switch is the master. Its configured action decides what the
    members get while it is off: OFF, a fixed setpoint, or nothing at all
    (release — the group lets go of the devices). Whatever it sends goes out
    unconditionally (no state guard — a stale or unreported member state must
    never suppress it). The UI switch and the schedule meta-key `turn_off` are
    equal, interchangeable triggers for the same block — either one can activate
    or release it, whichever acts last wins.
    """

    OVERRIDE_NAME = "switch"

    def __init__(self, group: ClimateGroupHelper) -> None:
        super().__init__(group)
        self._switch_action = group.config.get(CONF_SWITCH_ACTION, SwitchAction.OFF)
        self._switch_temperature: float | None = group.config.get(CONF_SWITCH_TEMPERATURE)

    def _active_data(self) -> dict[str, Any] | None:
        """Return the payload the block sends, or None when it releases the members.

        The setpoint goes out without a mode, like the window's: it shifts the
        setpoint of running devices and leaves an OFF device off.
        """
        if self._switch_action == SwitchAction.RELEASE:
            return None
        if self._switch_action == SwitchAction.TEMPERATURE:
            if self._switch_temperature is not None:
                return {"temperature": self._switch_temperature}
            _LOGGER.warning(
                "[%s] Main switch action is TEMPERATURE but no switch_temperature configured — falling back to OFF",
                self._group.entity_id,
            )
        return {"hvac_mode": HVACMode.OFF}

    @property
    def call_handler(self) -> SwitchCallHandler:  # type: ignore[override]
        return self._group.switch_call_handler

    @property
    def enforce_call_handler(self) -> SwitchEnforceCallHandler:
        return self._group.switch_enforce_call_handler

    def _notify_switch_entity(self) -> None:
        """Write the new block state to the ControlSwitch entity.

        The switch's is_on is derived from blocking_sources — without this push,
        external activations (schedule meta-key turn_off, restart restore) would
        leave the switch's HA state stale until its next unrelated state write.
        """
        if self._group.switch_state_callback:
            self._group.switch_state_callback()

    async def activate(self) -> None:
        """Add 'switch' to blocking_sources, abort boost, push the action's payload.

        The payload is sent unconditionally — regardless of what members
        currently report — so the master switch is guaranteed to reach every
        device. The release action sends nothing.

        Isolation is reset like the boost, and `restore()` decides anew. While
        the block stands, the switch takes precedence over every rule.
        """
        self._group.boost_override_manager.abort(push=False)
        drop_all_claims(self._group)
        self._block()
        self._notify_switch_entity()
        if (payload := self._active_data()) is not None:
            await self.call_handler.call_immediate(payload)

    async def restore(self) -> None:
        """Remove 'switch' from blocking_sources; restore members if no other block.

        Isolation starts over: `activate()` dropped the claims, so a rule whose
        trigger still stands takes hold again here, one whose trigger ended does not.
        """
        self._unblock()
        self._notify_switch_entity()
        # Cancel our own pending debounced enforce call — it carries a stale payload
        # that must not land after the restore or the cascade re-assert.
        await self.enforce_call_handler.async_cancel_all()
        await self.call_handler.call_immediate()
        if self._group.run_state.blocking_sources:
            await self._resolve_remaining_blocks()
        # Isolation last: SwitchCallHandler bypasses isolated_members by design,
        # so the restore push reaches every member either way. Re-isolating
        # afterwards is what puts the protected ones back to OFF.
        await reevaluate_all(self._group)

    async def enforce_override(self) -> None:
        """Push the action's payload to deviating members when switch block is active.

        Uses SwitchEnforceCallHandler (bypasses blocking_sources, respects isolated_members).
        The release action corrects nothing — the members are left alone.
        """
        if "switch" not in self._group.run_state.blocking_sources:
            return
        if (payload := self._active_data()) is None:
            return
        _LOGGER.debug("[%s] Enforcing '%s' block on deviating members", self._group.entity_id, self.OVERRIDE_NAME)
        await self.enforce_call_handler.call_debounced(payload)


class WindowOverrideManager(BaseOverrideManager):
    """Manages the window blocking source."""

    OVERRIDE_NAME = "window"

    def __init__(self, group: ClimateGroupHelper) -> None:
        super().__init__(group)
        self._window_action = group.config.get(CONF_WINDOW_ACTION, WindowControlAction.OFF)
        self._window_temperature: float | None = group.config.get(CONF_WINDOW_TEMPERATURE)
        self._restore_scope = group.config.get(CONF_WINDOW_RESTORE_SCOPE, WindowRestoreScope.FULL)
        self._full_restore_due = False

    @property
    def call_handler(self) -> WindowControlCallHandler:  # type: ignore[override]
        return self._group.window_control_call_handler

    def _active_data(self) -> dict[str, Any]:
        """Return the data dict for the active window override (OFF or temperature)."""
        if self._window_action == WindowControlAction.TEMPERATURE:
            if self._window_temperature is not None:
                return {"temperature": self._window_temperature}
            _LOGGER.warning(
                "[%s] Window action is TEMPERATURE but no window_temperature configured — falling back to OFF",
                self._group.entity_id,
            )
        return {"hvac_mode": HVACMode.OFF}

    def request_full_restore(self) -> None:
        """Ask the close for the full target because an overlay left a mode behind.

        A window under restore scope `action` normally sends only the setting
        its own action changed. When that payload carries no mode, an overlay
        released under the block (isolation) would otherwise stay in its mode;
        the full target is the only push left. The decision stays here, in the
        manager that owns the payload, not in the releasing overlay.
        """
        if ATTR_HVAC_MODE not in self._active_data():
            self._full_restore_due = True

    def on_group_target_changed(self) -> None:
        """Ask the close for the full target after a direct group command under the window.

        Unconditional across window actions: a temperature, preset or mode
        commanded on the group while the window is open must reach every member
        when the window closes, even under restore scope `action`.
        """
        if "window" in self._group.run_state.blocking_sources:
            self._full_restore_due = True

    def _restore_payload(self) -> dict[str, Any] | SyncTarget:
        """Return what a closing window sends: the target, or only what the action changed."""
        if self._restore_scope == WindowRestoreScope.FULL or self._full_restore_due:
            return SYNC_TARGET
        target = self._group.shared_target_state
        # A device in the target's device preset left it for the window value:
        # the preset brings it back, the call generation keeps the setpoint from it
        # and sends it to the others. Last, so a switch-on setpoint goes out first.
        preset = (
            {ATTR_PRESET_MODE: target.preset_mode}
            if self._group.preset_manager.is_device_preset(target.preset_mode)
            and target.hvac_mode not in (None, HVACMode.OFF)
            else {}
        )
        if ATTR_HVAC_MODE in self._active_data():
            payload: dict[str, Any] = {ATTR_HVAC_MODE: target.hvac_mode}
            # Only a setpoint brings a parked heater back; `min_temp_off` adds its own.
            if self._group.off_template_manager.enabled and not self._group.min_temp_off:
                payload[ATTR_TEMPERATURE] = target.temperature
            return {**payload, **preset}
        # The target keeps a setpoint across a mode change: it must not go out with an
        # OFF target, and without a mode the pipeline's wake-up guards do not hold it back.
        if target.temperature is None or target.hvac_mode in (None, HVACMode.OFF):
            return preset
        return {ATTR_TEMPERATURE: target.temperature, **preset}

    async def activate(self) -> None:
        """Add 'window' to blocking_sources and push members.

        Sends OFF or the configured window temperature, depending on window_action.
        Skipped if already OFF and action is OFF (no-op guard based on member states).
        """
        # Boost and presence away left their values on the devices, and only a full
        # target clears them: this block ends both without a push of their own.
        run_state = self._group.run_state
        if run_state.boost_temperature is not None or "presence" in run_state.blocking_sources:
            self._full_restore_due = True
        self._group.boost_override_manager.abort(push=False)
        self._block()
        if "switch" in self._group.run_state.blocking_sources:
            _LOGGER.debug("[%s] Window activation skipped — switch block takes precedence", self._group.entity_id)
            return
        payload = self._active_data()
        if payload.get("hvac_mode") == HVACMode.OFF and not self._any_member_not_off():
            return
        await self.call_handler.call_immediate(payload)

    async def restore(self) -> None:
        """Remove 'window' from blocking_sources, restore members, re-assert any remaining block."""
        self._unblock()
        # Cancel our own pending debounced enforce call — it carries a stale payload
        # that must not land after the restore or the cascade re-assert.
        await self.call_handler.async_cancel_all()
        payload = self._restore_payload()
        self._full_restore_due = False
        if "switch" not in self._group.run_state.blocking_sources:
            await self.call_handler.call_immediate(payload)
        if self._group.run_state.blocking_sources:
            await self._resolve_remaining_blocks()

    async def enforce_override(self) -> None:
        """Push the active window override state to deviating members.

        Only runs when 'window' is in blocking_sources — SwitchOverrideManager
        handles its own enforcement.
        Uses WindowControlCallHandler (bypasses blocking_sources, respects isolated_members).
        """
        if "window" not in self._group.run_state.blocking_sources:
            return
        # Switch takes precedence — SwitchOverrideManager enforces its own action.
        if "switch" in self._group.run_state.blocking_sources:
            return
        _LOGGER.debug("[%s] Enforcing '%s' block on deviating members", self._group.entity_id, self.OVERRIDE_NAME)
        await self.call_handler.call_debounced(self._active_data())


class PresenceOverrideManager(BaseOverrideManager):
    """Owns the 'presence' blocking source.

    Identical blocking profile to WindowOverrideManager: bypasses run_state.blocked
    but respects isolated_members. Lower priority than 'window' and 'switch' —
    enforce_override() is a no-op while either of those is active.
    """

    OVERRIDE_NAME = "presence"

    def __init__(self, group: ClimateGroupHelper) -> None:
        super().__init__(group)
        self._action = group.config.get(CONF_PRESENCE_ACTION, PresenceAction.OFF)
        self._away_offset = group.config.get(CONF_PRESENCE_AWAY_OFFSET, 0.0)
        self._away_temperature = group.config.get(CONF_PRESENCE_AWAY_TEMPERATURE)
        self._away_preset = group.config.get(CONF_PRESENCE_AWAY_PRESET)

    @property
    def call_handler(self) -> PresenceCallHandler:  # type: ignore[override]
        return self._group.presence_call_handler

    @property
    def away_payload_switches_members_off(self) -> bool:
        """Return True if the away payload itself sends the members OFF.

        The respect-off guard reads an `off` member as the user's decision; when
        the away payload switched it off, the group owns that state and must wake
        it on return. Judged from the resolved payload, so it also covers a
        virtual group preset carrying `hvac_mode: off`.
        """
        resolved = self._group.preset_manager.resolve_preset(self._active_data() or {})
        return isinstance(resolved, dict) and resolved.get(ATTR_HVAC_MODE) == HVACMode.OFF

    def away_payload_parks(self, state: State) -> bool:
        """Return True if the away payload's setpoint parked this member (Off Template).

        A setpoint down to the member's own min_temp puts a parkable member on
        heat + min_temp, which reads as `off`: the group owns that `off`, as in
        `away_payload_switches_members_off`. Compared is what the member was
        sent — the setpoint plus its member offset; the group offset is
        suspended under the block.
        """
        manager = self._group.off_template_manager
        if not manager.is_parkable(state):
            return False
        resolved = self._group.preset_manager.resolve_preset(self._active_data() or {})
        temperature = resolved.get(ATTR_TEMPERATURE) if isinstance(resolved, dict) else None
        if temperature is None:
            return False
        temperature = float(temperature) + self._group._temp_offset_map.get(state.entity_id, 0.0)
        park = manager.park_setpoint(state)
        return temperature <= park or setpoint_reaches(state.attributes, temperature, park)

    def _active_data(self, hvac_mode: str | None = None) -> dict[str, Any] | None:
        """Compute the away payload against the current target_state at call time.

        AWAY_OFFSET and AWAY_TEMPERATURE_LIMIT are intentionally computed here (not
        at activate time) so that a target temperature written during absence
        reaches the members — `on_target_temperature_changed()` re-enforces the
        block after each write. `hvac_mode` carries the new mode when a group
        that was off is switched on under the block.

        Returns `None` when the configured action cannot produce a payload — an
        offset without a base temperature, or a missing temperature/preset value.
        The callers then send nothing and warn; the group must not guess a
        fallback like OFF for a setting the user did not choose.
        """
        if self._action == PresenceAction.OFF:
            return {"hvac_mode": HVACMode.OFF}
        if self._action == PresenceAction.AWAY_OFFSET:
            base = self._group.shared_target_state.temperature
            if base is None:
                return None
            group_offset = self._group.run_state.group_offset
            return {"temperature": round(base + group_offset + self._away_offset, 1)}
        if self._action == PresenceAction.AWAY_TEMPERATURE and self._away_temperature is not None:
            return {"temperature": self._away_temperature}
        if self._action == PresenceAction.AWAY_TEMPERATURE_LIMIT and self._away_temperature is not None:
            return {"temperature": self._limited_away_temperature(hvac_mode)}
        if self._action == PresenceAction.AWAY_PRESET and self._away_preset:
            return {"preset_mode": self._away_preset}
        return None

    def _limited_away_temperature(self, hvac_mode: str | None = None) -> float:
        """The away temperature, used only where it saves energy against the target.

        Heating takes the lower of target and away temperature, cooling the
        higher. Any other mode, or a target without a temperature, gets the away
        temperature as it is. The direction is the members' last active mode,
        not the target's: a mode change in the target normally does not reach
        the members under the block, so they keep running in the mode they had.
        The exception is a group switched on from off under presence, which
        passes the new mode as `hvac_mode`.
        The target carries the group offset itself — the block suspends it in
        the call pipeline.
        """
        away = self._away_temperature
        base = self._group.shared_target_state.temperature
        if base is None:
            return away
        target = round(base + self._group.run_state.group_offset, 1)
        mode = hvac_mode or self._group.run_state.last_active_hvac_mode
        if mode == HVACMode.HEAT:
            return min(target, away)
        if mode == HVACMode.COOL:
            return max(target, away)
        return away

    def _away_payload(self) -> dict[str, Any] | None:
        """The payload for an outgoing away call, or None when nothing can be built.

        A misconfiguration is reported here, at the send path; the respect-off
        guard reads `_active_data()` per member and attribute and must not log it
        each time.
        """
        payload = self._active_data()
        if payload is not None:
            return payload
        if self._action == PresenceAction.AWAY_OFFSET:
            _LOGGER.warning(
                "[%s] Presence AWAY_OFFSET: target temperature is None — no away payload sent",
                self._group.entity_id,
            )
        else:
            _LOGGER.warning(
                "[%s] Presence action '%s' produced no valid payload — no away payload sent",
                self._group.entity_id,
                self._action,
            )
        return None

    def on_target_temperature_changed(self) -> None:
        """Re-send a target-relative away payload after a target temperature write under the block.

        Applies to the actions computed against the target (offset, limit). The
        writer's own push is held back by the block, and an `activate()` started
        by a slot or preset meta-key runs before that slot's or preset's
        temperature is written — so it computed the payload on the old target.
        Immediate: the writers (slot change, preset) are calm at their source.
        """
        if self._action not in (PresenceAction.AWAY_OFFSET, PresenceAction.AWAY_TEMPERATURE_LIMIT):
            return
        if "presence" not in self._group.run_state.blocking_sources:
            return
        self._group.hass.async_create_background_task(
            self._push_away_payload(), name="climate_group_presence_away_push"
        )

    def on_group_switched_on(self) -> None:
        """Switch members on with the away payload after a group turn-on under presence."""
        if "presence" not in self._group.run_state.blocking_sources:
            return
        self._group.hass.async_create_background_task(
            self._push_switch_on(), name="climate_group_presence_switch_on"
        )

    async def _push_switch_on(self) -> None:
        # The task may land after presence ended, a higher block took over, or
        # the group was turned off again.
        if self._group.run_state.blocking_sources != {"presence"}:
            return
        hvac_mode = self._group.shared_target_state.hvac_mode
        if hvac_mode in (None, HVACMode.OFF) or self.away_payload_switches_members_off:
            return
        if (payload := self._active_data(hvac_mode)) is not None:
            # Drop any queued enforce call carrying an older away payload.
            await self.call_handler.async_cancel_all()
            await self.call_handler.call_switch_on(hvac_mode, payload)

    async def _push_away_payload(self) -> None:
        # The hook's task may land after a restore already ended the block.
        if "presence" not in self._group.run_state.blocking_sources:
            return
        # Window/switch already cover the members — don't send a conflicting command.
        if {"switch", "window"} & self._group.run_state.blocking_sources:
            return
        if (payload := self._away_payload()) is not None:
            # A queued enforce call carries a payload frozen on the old target;
            # landing after this push it would undo it.
            await self.call_handler.async_cancel_all()
            await self.call_handler.call_immediate(payload)

    async def activate(self) -> None:
        self._group.boost_override_manager.abort(push=False)
        self._block()
        await self._push_away_payload()

    async def restore(self) -> None:
        self._unblock()
        # Cancel our own pending debounced enforce call — it carries a stale payload
        # that must not land after the restore or the cascade re-assert.
        await self.call_handler.async_cancel_all()
        if not {"switch", "window"} & self._group.run_state.blocking_sources:
            await self.call_handler.call_immediate()
        if self._group.run_state.blocking_sources:
            await self._resolve_remaining_blocks()

    async def enforce_override(self) -> None:
        """Push the away payload to deviating members while 'presence' is active."""
        if "presence" not in self._group.run_state.blocking_sources:
            return
        # Window and switch take precedence — their handlers already cover the members.
        if {"switch", "window"} & self._group.run_state.blocking_sources:
            return
        _LOGGER.debug("[%s] Enforcing '%s' block on deviating members", self._group.entity_id, self.OVERRIDE_NAME)
        if (payload := self._away_payload()) is not None:
            await self.call_handler.call_debounced(payload)
