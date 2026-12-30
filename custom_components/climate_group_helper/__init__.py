"""The Climate Group Helper integration."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ENTITIES, CONF_NAME, Platform
from homeassistant.core import HomeAssistant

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
    DOMAIN,
    IsolationTrigger,
)

# Valid configuration keys for migration whitelist
VALID_CONFIG_KEYS = {
    CONF_NAME,
    CONF_ENTITIES,
    CONF_ADVANCED_MODE,
    # HVAC options
    CONF_HVAC_MODE_STRATEGY,
    CONF_FEATURE_STRATEGY,
    CONF_UNION_OUT_OF_BOUNDS_ACTION,
    CONF_UNION_UNSUPPORTED_HVAC_ACTION,
    # Master entity
    CONF_MASTER_ENTITY,
    # Temperature options
    CONF_TEMP_CURRENT_AVG,
    CONF_TEMP_TARGET_AVG,
    CONF_TEMP_TARGET_ROUND,
    CONF_TEMP_SENSORS,
    CONF_TEMP_UPDATE_TARGETS,
    CONF_TEMP_USE_MASTER,
    CONF_TEMP_CALIBRATION_MODE,
    CONF_TEMP_INVERTED_OFFSET_TARGETS,
    CONF_CALIBRATION_HEARTBEAT,
    CONF_CALIBRATION_IGNORE_OFF,
    # Humidity options
    CONF_HUMIDITY_CURRENT_AVG,
    CONF_HUMIDITY_TARGET_AVG,
    CONF_HUMIDITY_TARGET_ROUND,
    CONF_HUMIDITY_SENSORS,
    CONF_HUMIDITY_UPDATE_TARGETS,
    CONF_HUMIDITY_USE_MASTER,
    # Service call options
    CONF_DEBOUNCE_DELAY,
    CONF_RETRY_ATTEMPTS,
    CONF_RETRY_DELAY,
    CONF_FORCE_RETRY,
    CONF_GRACE_PERIOD,
    CONF_MEMBER_COMMAND_DELAY,
    # Sync mode options
    CONF_SYNC_MODE,
    CONF_SYNC_ATTRS,
    CONF_IGNORE_OFF_MEMBERS_SYNC,
    CONF_MIN_TEMP_OFF,
    # Schedule options (partial sync)
    CONF_IGNORE_OFF_MEMBERS_SCHEDULE,
    # Temperature aggregation options
    CONF_IGNORE_OFF_MEMBERS_TEMPERATURE,
    # Main switch options
    CONF_SWITCH_ACTION,
    CONF_SWITCH_TEMPERATURE,
    # Window control options
    CONF_WINDOW_MODE,
    CONF_WINDOW_ADOPT_MANUAL_CHANGES,
    CONF_WINDOW_ACTION,
    CONF_WINDOW_RESTORE_SCOPE,
    CONF_WINDOW_TEMPERATURE,
    CONF_ROOM_SENSOR,
    CONF_ZONE_SENSOR,
    CONF_ROOM_OPEN_DELAY,
    CONF_ZONE_OPEN_DELAY,
    CONF_CLOSE_DELAY,
    # Presence control options
    CONF_PRESENCE_MODE,
    CONF_PRESENCE_SENSOR,
    CONF_PRESENCE_ZONE,
    CONF_PRESENCE_ACTION,
    CONF_PRESENCE_AWAY_OFFSET,
    CONF_PRESENCE_AWAY_TEMPERATURE,
    CONF_PRESENCE_AWAY_PRESET,
    CONF_PRESENCE_AWAY_DELAY,
    CONF_PRESENCE_RETURN_DELAY,
    CONF_IGNORE_OFF_MEMBERS_PRESENCE,
    # Schedule options
    CONF_SCHEDULE_ENTITY,
    CONF_SCHEDULE_BYPASS_ENTITY,
    CONF_SCHEDULE_FALLBACK_PAYLOAD,
    CONF_SCHEDULE_HOLD_DURATION,
    CONF_RETAIN_SERVICE_CHANGES_SCHEDULE,
    # Presets
    CONF_GROUP_PRESETS,
    CONF_RETAIN_SERVICE_CHANGES_PRESETS,
    # Other options
    CONF_EXPOSE_SMART_SENSORS,
    CONF_EXPOSE_CONFIG,
    CONF_EXPOSE_MEMBER_ENTITIES,
    CONF_EXPAND_SECTIONS,
    CONF_RANGE_TEMPLATE_ENABLED,
    CONF_OFF_TEMPLATE_ENABLED,
    CONF_RANGE_TEMPLATE_CONDITIONAL,
    CONF_RANGE_TEMPLATE_DEADBAND_ACTION,
    CONF_RANGE_TEMPLATE_HEAT_ENTITIES,
    CONF_RANGE_TEMPLATE_COOL_ENTITIES,
    CONF_RANGE_TEMPLATE_HUMIDITY_ENABLED,
    CONF_RANGE_TEMPLATE_HUMIDITY_ACTION,
    CONF_RANGE_TEMPLATE_HUMIDITY_HYSTERESIS,
    CONF_RANGE_TEMPLATE_HUMIDITY_DEACTIVATION_DELAY,

    # Member Isolation options — flat isolation_* keys are migrated into
    # CONF_ISOLATION_RULES (v11→v12) and intentionally excluded from the whitelist.
    CONF_ISOLATION_RULES_COUNT,
    CONF_ISOLATION_RULES,
    # Per-member temperature offsets
    CONF_MEMBER_TEMP_OFFSETS,
    CONF_MEMBER_OFFSET_CORRECTION,
}

# Track which platforms have been set up per entry
SETUP_PLATFORMS = "setup_platforms"

# Bundled Lovelace card: a prebuilt JS file shipped inside the integration.
CARD_JS_URL_PATH = "/climate_group_helper/climate-group-helper-card.js"
CARD_JS_FILE = Path(__file__).parent / "www" / "climate-group-helper-card.js"
CARD_JS_URL = "card_js_url"

_LOGGER = logging.getLogger(__name__)


def _bundle_mtime() -> float | None:
    """Return the card bundle's mtime, or None when it is absent.

    Runs in the executor — a stat is file I/O and must stay off the event loop.
    """
    try:
        return os.path.getmtime(CARD_JS_FILE)
    except OSError:
        return None


async def _async_register_card(hass: HomeAssistant) -> None:
    """Serve the card bundle and load it in the frontend.

    Skipped when the bundle is missing (dev checkout without a frontend build)
    or the HTTP/frontend layer is not up (e.g. minimal test setups). The mtime
    query busts the browser cache; a rebuild re-registers the URL.
    """
    if getattr(hass, "http", None) is None:
        _LOGGER.debug("HTTP layer not available — card not registered")
        return

    mtime = await hass.async_add_executor_job(_bundle_mtime)
    if mtime is None:
        _LOGGER.debug("Card bundle not built — card not registered")
        return

    url = f"{CARD_JS_URL_PATH}?v={int(mtime)}"
    data = hass.data.setdefault(DOMAIN, {})
    previous = data.get(CARD_JS_URL)
    if previous == url:
        return
    # Check and claim run together with no await between them, so concurrent
    # config entries cannot both pass the check and register the same card.
    data[CARD_JS_URL] = url

    try:
        await hass.http.async_register_static_paths(
            [StaticPathConfig(CARD_JS_URL_PATH, str(CARD_JS_FILE), False)]
        )
    except RuntimeError:
        _LOGGER.debug("Card static path already registered")

    if previous:
        try:
            remove_extra_js_url(hass, previous)
        except KeyError:
            pass
    try:
        add_extra_js_url(hass, url)
    except KeyError:
        # Frontend not set up yet — roll the claim back so a later entry retries.
        data[CARD_JS_URL] = previous
        return
    _LOGGER.debug("Card registered: %s", url)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Climate Group Helper from a config entry."""

    # One-time migration for entries that have no options yet, moving all data to options
    if not entry.options:
        hass.config_entries.async_update_entry(entry, data={}, options=entry.data)

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN].setdefault(entry.entry_id, {})
    hass.data[DOMAIN][entry.entry_id][SETUP_PLATFORMS] = set()

    # Register the bundled Lovelace card (once per build; no-op without a bundle).
    await _async_register_card(hass)

    # Climate alone first: switch and number need the group's reference in
    # hass.data, sensor needs its entity registry entry. Platforms forwarded
    # together set up concurrently, in no guaranteed order.
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.CLIMATE])
    hass.data[DOMAIN][entry.entry_id][SETUP_PLATFORMS].add(Platform.CLIMATE)

    await hass.config_entries.async_forward_entry_setups(
        entry, [Platform.SENSOR, Platform.SWITCH, Platform.NUMBER]
    )
    hass.data[DOMAIN][entry.entry_id][SETUP_PLATFORMS].add(Platform.SENSOR)
    hass.data[DOMAIN][entry.entry_id][SETUP_PLATFORMS].add(Platform.SWITCH)
    hass.data[DOMAIN][entry.entry_id][SETUP_PLATFORMS].add(Platform.NUMBER)

    # Register update listener for options changes, which will trigger a reload
    entry.async_on_unload(entry.add_update_listener(_update_listener))

    return True


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Migrate old config entries to the current version.

    Six stages: a Soft Reset to v12 for everything older, then v12→v13, v13→v14,
    v14→v15, v15→v16, and v16→v17.

    The Soft Reset combines all historical transformations (v7–v12) into a single
    pass — key renames, value renames, wrapping of flat keys — and then filters
    against the VALID_CONFIG_KEYS whitelist; each step is commented where it runs.

    v12→v13 renames persist_active_schedule → retain_service_changes_schedule.
    The rename has to happen before the whitelist drops the old key.

    v13→v14 gives every isolation rule the UI slot number it currently occupies, so
    a rule can be addressed by slot rather than by list position.

    v14→v15 re-applies the VALID_CONFIG_KEYS whitelist to drop all retired keys
    (e.g. staggered_call_delay, resync_interval, override_duration, persist_changes).

    v15→v16 renames the SyncMode value "follow_only" → "adopt_only". A value, not a
    key, so the whitelist stage cannot catch it.

    v16→v17 turns the Adopt Manual Changes choice into a switch. The text "off"
    would otherwise read as on.
    """
    current_options = dict(entry.options)

    if entry.version < 12:
        _LOGGER.info("[%s] Migrating config entry from version %s to 12", entry.title, entry.version)

        # Combine data + options (covers pre-v7 entries that still used entry.data)
        old_config = {**entry.data, **entry.options}

        # v7 → v8: split ignore_off_members; rename SyncMode.STANDARD → DISABLED
        ignore_off = old_config.pop("ignore_off_members", False)
        if CONF_IGNORE_OFF_MEMBERS_SYNC not in old_config:
            old_config[CONF_IGNORE_OFF_MEMBERS_SYNC] = ignore_off
        if CONF_IGNORE_OFF_MEMBERS_SCHEDULE not in old_config:
            old_config[CONF_IGNORE_OFF_MEMBERS_SCHEDULE] = ignore_off
        if old_config.get(CONF_SYNC_MODE) == "standard":
            old_config[CONF_SYNC_MODE] = "disabled"

        # v8 → v9: WindowControlMode "off"/"on" → "disabled"/"enabled"
        if old_config.get(CONF_WINDOW_MODE) == "off":
            old_config[CONF_WINDOW_MODE] = "disabled"
        elif old_config.get(CONF_WINDOW_MODE) == "on":
            old_config[CONF_WINDOW_MODE] = "enabled"

        # v9 → v10: CONF_PRESENCE_SENSOR str → list[str]; add CONF_ADVANCED_MODE
        presence_sensor = old_config.get(CONF_PRESENCE_SENSOR)
        if isinstance(presence_sensor, str):
            old_config[CONF_PRESENCE_SENSOR] = [presence_sensor]
        if CONF_ADVANCED_MODE not in old_config:
            old_config[CONF_ADVANCED_MODE] = True

        # v10 → v11: CONF_RANGE_TEMPLATE_ENTITIES list → CONF_RANGE_TEMPLATE_ENABLED bool
        if "range_template_entities" in old_config:
            old_config[CONF_RANGE_TEMPLATE_ENABLED] = bool(old_config.pop("range_template_entities"))

        # v11 → v12: flat isolation_* keys → CONF_ISOLATION_RULES list.
        # Only convert if not already migrated (idempotent for entries already on v12+ shape).
        if CONF_ISOLATION_RULES not in old_config:
            trigger = old_config.get(CONF_ISOLATION_TRIGGER, IsolationTrigger.DISABLED)
            if trigger != IsolationTrigger.DISABLED:
                old_config[CONF_ISOLATION_RULES] = [{
                    CONF_ISOLATION_TRIGGER: trigger,
                    CONF_ISOLATION_ENTITIES: old_config.get(CONF_ISOLATION_ENTITIES, []),
                    CONF_ISOLATION_TRIGGER_HVAC_MODES: old_config.get(CONF_ISOLATION_TRIGGER_HVAC_MODES, []),
                    CONF_ISOLATION_SENSOR: old_config.get(CONF_ISOLATION_SENSOR),
                    CONF_ISOLATION_ACTIVATE_DELAY: old_config.get(CONF_ISOLATION_ACTIVATE_DELAY, 0),
                    CONF_ISOLATION_RESTORE_DELAY: old_config.get(CONF_ISOLATION_RESTORE_DELAY, 0),
                }]
            else:
                old_config[CONF_ISOLATION_RULES] = []
            # Keep the count in sync with the rules just written — otherwise the options
            # flow (which defaults the count to "1" when absent) diverges from the actual
            # rule list until the user opens and saves it once.
            old_config[CONF_ISOLATION_RULES_COUNT] = str(max(len(old_config[CONF_ISOLATION_RULES]), 1))
        # Drop the old flat keys (removed from VALID_CONFIG_KEYS) so they don't linger.
        for key in (CONF_ISOLATION_TRIGGER, CONF_ISOLATION_ENTITIES, CONF_ISOLATION_TRIGGER_HVAC_MODES,
                    CONF_ISOLATION_SENSOR, CONF_ISOLATION_ACTIVATE_DELAY, CONF_ISOLATION_RESTORE_DELAY):
            old_config.pop(key, None)

        # Rename persist_active_schedule → retain_service_changes_schedule before the
        # whitelist filter runs — the old key is no longer whitelisted, so filtering
        # first would drop the user's setting instead of carrying it over.
        if "persist_active_schedule" in old_config:
            old_config[CONF_RETAIN_SERVICE_CHANGES_SCHEDULE] = old_config.pop("persist_active_schedule")

        # Whitelist filter: discard all deprecated/renamed keys
        new_options = {key: value for key, value in old_config.items() if key in VALID_CONFIG_KEYS}

        # Ensure defaults for keys added in earlier versions
        if CONF_EXPAND_SECTIONS not in new_options:
            new_options[CONF_EXPAND_SECTIONS] = False

        hass.config_entries.async_update_entry(entry, data={}, options=new_options, version=12)
        _LOGGER.info("[%s] Migration to v12 complete. %d valid keys preserved.", entry.title, len(new_options))

        # Carry the result into the next stage instead of re-reading entry.options —
        # the stages must chain regardless of when the entry write becomes visible.
        current_options = new_options

    if entry.version < 13:
        _LOGGER.info("[%s] Migrating config entry from version %s to 13", entry.title, entry.version)

        # Rename persist_active_schedule → retain_service_changes_schedule. The flag
        # now covers every schedule change made via service (main entity, bypass
        # entity, fallback payload), not just the active schedule entity.
        new_options = dict(current_options)
        if "persist_active_schedule" in new_options:
            new_options[CONF_RETAIN_SERVICE_CHANGES_SCHEDULE] = new_options.pop("persist_active_schedule")

        hass.config_entries.async_update_entry(entry, data={}, options=new_options, version=13)
        _LOGGER.info("[%s] Migration to v13 complete.", entry.title)

        current_options = new_options

    if entry.version < 14:
        _LOGGER.info("[%s] Migrating config entry from version %s to 14", entry.title, entry.version)

        # Give every isolation rule the UI slot number it currently occupies.
        new_options = dict(current_options)
        rules = new_options.get(CONF_ISOLATION_RULES)
        if rules:
            new_options[CONF_ISOLATION_RULES] = [
                rule if CONF_ISOLATION_SLOT in rule else {**rule, CONF_ISOLATION_SLOT: index}
                for index, rule in enumerate(rules, start=1)
            ]

        hass.config_entries.async_update_entry(entry, data={}, options=new_options, version=14)
        _LOGGER.info("[%s] Migration to v14 complete.", entry.title)

        current_options = new_options

    if entry.version < 15:
        _LOGGER.info("[%s] Migrating config entry from version %s to 15", entry.title, entry.version)

        # Re-apply the whitelist: discards all deprecated/retired keys (e.g. staggered_call_delay)
        new_options = dict(current_options)
        dropped = sorted(key for key in new_options if key not in VALID_CONFIG_KEYS)
        if dropped:
            new_options = {key: value for key, value in new_options.items() if key in VALID_CONFIG_KEYS}
            _LOGGER.info("[%s] Dropped retired config keys: %s", entry.title, ", ".join(dropped))

        hass.config_entries.async_update_entry(entry, data={}, options=new_options, version=15)
        _LOGGER.info("[%s] Migration to v15 complete.", entry.title)

        current_options = new_options

    if entry.version < 16:
        _LOGGER.info("[%s] Migrating config entry from version %s to 16", entry.title, entry.version)

        # SyncMode "follow_only" was renamed to "adopt_only". The value is not a
        # key, so the whitelist stage above never sees it — left in place, the
        # entry would fail to load with a ValueError on the enum lookup.
        new_options = dict(current_options)
        if new_options.get(CONF_SYNC_MODE) == "follow_only":
            new_options[CONF_SYNC_MODE] = "adopt_only"

        hass.config_entries.async_update_entry(entry, data={}, options=new_options, version=16)
        _LOGGER.info("[%s] Migration to v16 complete.", entry.title)

        current_options = new_options

    if entry.version < 17:
        _LOGGER.info("[%s] Migrating config entry from version %s to 17", entry.title, entry.version)

        new_options = dict(current_options)
        if CONF_WINDOW_ADOPT_MANUAL_CHANGES in new_options:
            new_options[CONF_WINDOW_ADOPT_MANUAL_CHANGES] = (
                new_options[CONF_WINDOW_ADOPT_MANUAL_CHANGES] in ("all", "master_only")
            )

        # Number isolation rules once more: apply_config used to accept rules
        # without a slot number, so an entry past v14 may still hold some.
        if rules := new_options.get(CONF_ISOLATION_RULES):
            new_options[CONF_ISOLATION_RULES] = [
                rule if CONF_ISOLATION_SLOT in rule else {**rule, CONF_ISOLATION_SLOT: index}
                for index, rule in enumerate(rules, start=1)
            ]

        hass.config_entries.async_update_entry(entry, data={}, options=new_options, version=17)
        _LOGGER.info("[%s] Migration to v17 complete.", entry.title)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""

    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id, {})
    platforms = list(entry_data.get(SETUP_PLATFORMS, {Platform.CLIMATE}))

    # Unload platforms
    unloaded = await hass.config_entries.async_unload_platforms(entry, platforms)

    # Clean up domain data
    if unloaded and entry.entry_id in hass.data.get(DOMAIN, {}):
        hass.data[DOMAIN].pop(entry.entry_id)

    return unloaded


async def _update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle options update by reloading the entry."""
    hass.config_entries.async_schedule_reload(entry.entry_id)
