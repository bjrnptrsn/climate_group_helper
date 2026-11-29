# Example Configurations

Real-world scenarios, ordered by complexity. Each example describes the situation, then lists **only the settings that matter** — everything else stays at its default.

> All examples beyond the Basic tier require **Advanced Features: on**.

- [Basic](#basic) — no Advanced Features needed, works out of the box
  - [1. Target Temperature Precision](#1-target-temperature-precision)
  - [2. HVAC Mode Strategy: Auto](#2-hvac-mode-strategy-auto)
- [Advanced](#advanced) — the setups most users end up with, all require Advanced Features: on
  - [3. Multi-Room House with a Weekly Schedule](#3-multi-room-house-with-a-weekly-schedule)
  - [4. Single Thermostat with Window Control](#4-single-thermostat-with-window-control)
  - [5. Window Control with a Cover (Roller Shutter)](#5-window-control-with-a-cover-roller-shutter)
  - [6. Turn Off Heating When Nobody's Home](#6-turn-off-heating-when-nobodys-home)
  - [7. Reliable External Thermostat as Master](#7-reliable-external-thermostat-as-master)
  - [8. Presets for Simple TRVs](#8-presets-for-simple-trvs)
  - [9. Presets via a Master Thermostat](#9-presets-via-a-master-thermostat)
  - [10. Setpoints from a Dashboard Slider](#10-setpoints-from-a-dashboard-slider)
  - [11. Schedule as On/Off, Sliders for the Temperatures](#11-schedule-as-onoff-sliders-for-the-temperatures)
  - [12. External Sensor Calibration for TRVs](#12-external-sensor-calibration-for-trvs)
  - [13. Thermostats with Their Own Regulation](#13-thermostats-with-their-own-regulation)
  - [14. Schedule with Temporary Local Overrides](#14-schedule-with-temporary-local-overrides)
  - [15. Seasonal Shutdown via Schedule](#15-seasonal-shutdown-via-schedule)
  - [16. Pausing Automatic Features for One Slot](#16-pausing-automatic-features-for-one-slot)
  - [17. Calendar Bypass on Top of a Main Schedule](#17-calendar-bypass-on-top-of-a-main-schedule)
  - [18. Night Setback when the Schedule is Inactive](#18-night-setback-when-the-schedule-is-inactive)
- [Edge Cases](#edge-cases) — mixed hardware, multiple constraints, edge cases from real support issues
  - [19. Mixed Radiator + AC, One Device per Mode](#19-mixed-radiator--ac-one-device-per-mode)
  - [20. Underfloor Heating That Can't Turn Off](#20-underfloor-heating-that-cant-turn-off)
  - [21. Union Group with Out-of-Bounds Devices](#21-union-group-with-out-of-bounds-devices)
  - [22. Multi-Head Mini-Split, Shared Mode Only](#22-multi-head-mini-split-shared-mode-only)
  - [23. Interlocking Heat/Cool Across Two Systems](#23-interlocking-heatcool-across-two-systems)
  - [24. Notice When a Device Swallows Commands](#24-notice-when-a-device-swallows-commands)
  - [25. Heat/Cool for Thermostats That Only Have One Setpoint](#25-heatcool-for-thermostats-that-only-have-one-setpoint)
  - [26. Dehumidify While the Room Sits at Temperature](#26-dehumidify-while-the-room-sits-at-temperature)
  - [27. IR-Controlled Air Conditioners That Overload the Bridge](#27-ir-controlled-air-conditioners-that-overload-the-bridge)
  - [28. Union Group with a Shortened Mode List](#28-union-group-with-a-shortened-mode-list)
  - [29. Radiator Thermostats Without an Off Mode](#29-radiator-thermostats-without-an-off-mode)

---

## Basic

### 1. Target Temperature Precision

Two radiators in the same room, grouped as one entity. One only accepts whole-degree setpoints (1° steps); the other supports half-degree steps. Setting the group to 21.3°C would silently round differently — or fail — on the coarser device.

**Entities:** `climate.living_room_trv1` (0.5° steps), `climate.living_room_trv2` (1° steps only)

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv1`, `climate.living_room_trv2` |
| Target Temperature Precision | 1° |

**Result:** Every setpoint sent to members is rounded to whole degrees before dispatch — 21.3°C becomes 21°C for both devices, so the coarser TRV always receives a value it actually supports instead of silently clamping or rejecting it.

> **Tip:** This works with a single member too — CGH isn't just for groups.

---

### 2. HVAC Mode Strategy: Auto

Two radiators grouped as one entity, controlled by an external automation (not CGH's own Window Control) that turns the group off and on and needs to know from the group's reported `hvac_mode` whether its command has fully landed yet, so it can re-send if not.

**Entities:** `climate.living_room_trv1`, `climate.living_room_trv2`

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv1`, `climate.living_room_trv2` |
| HVAC Mode Strategy | Auto |

**Result:** `Auto` only reports the new mode once *every* member has actually reached it — in both directions:
- **Turning off** (behaves like **Normal**): the automation sends `off` to the group. The group keeps showing `heat` until *every* member has actually turned off; if one radiator lags behind, that's the automation's cue to re-send `off`. Only once all are off does the group report `off`.
- **Turning on** (behaves like **Off Priority**): the automation sends `heat` to the group. The group keeps showing `off` until *every* member has actually reached `heat`; if one radiator is still catching up, that's the automation's cue to re-send `heat`. Only once all are heating does the group report `heat`.

---

## Advanced

### 3. Multi-Room House with a Weekly Schedule

Three rooms, each with one TRV, following the same weekly schedule. Manual adjustments should hold until the schedule takes over again.

**Entities:** `climate.bedroom_trv`, `climate.living_room_trv`, `climate.kitchen_trv`, `schedule.house_weekly`

| Setting | Value |
|---|---|
| Members | `climate.bedroom_trv`, `climate.living_room_trv`, `climate.kitchen_trv` |
| Sync Mode | Lock |
| Main Schedule / Calendar Entity | `schedule.house_weekly` |

**Schedule slots (YAML in additional data):**
```yaml
# Morning (06:00–08:00)
hvac_mode: heat
temperature: 21.0

# Day (08:00–17:00)
hvac_mode: heat
temperature: 19.5

# Evening (17:00–22:00)
hvac_mode: heat
temperature: 21.5

# Night (22:00–06:00)
hvac_mode: heat
temperature: 18.0
```

**Result:** The schedule drives all rooms. A manual change is respected until the next slot begins, which then takes over again.

> **Tip:** to keep a manual change for a set time instead — even across slot boundaries — set **Manual Hold Duration** in the schedule settings. When it runs out, the schedule resumes with whichever slot is current *then*.

---

### 4. Single Thermostat with Window Control

One thermostat, but heating should pause automatically while a window is open — no grouping needed at all.

**Entities:** `climate.living_room_trv`, `binary_sensor.living_room_window`

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv` |
| Window Control | on |
| Room Window Sensor | `binary_sensor.living_room_window` |
| Window Open Action | Turn Off |

**Result:** Window opens → heater turns off. Window closes → previous state restores.

> **Tip:** This works with a single member too — CGH isn't just for groups.

> **Tip — a whole floor:** add a slow zone sensor (e.g. a group helper for all floor windows) with a longer delay next to the room sensor. Keep the room sensor inside that zone group — the zone must include the room, otherwise the delays no longer apply.

---

### 5. Window Control with a Cover (Roller Shutter)

Same idea as Example 4, but the "window sensor" is a roller shutter, and instead of turning off completely it should drop to a frost-protection setpoint.

**Entities:** `climate.bedroom_trv`, `cover.bedroom_shutter`

| Setting | Value |
|---|---|
| Members | `climate.bedroom_trv` |
| Window Control | on |
| Room Window Sensor | `cover.bedroom_shutter` |
| Window Open Action | Set Temperature |
| Window Open Temperature | 16.0 |

**Result:** Shutter open/opening/closing → treated as "window open", temperature drops to 16 °C. Shutter closed → heating restores. (`open`, `opening` and `closing` count as open; `unknown`/`unavailable` keep the last known state.)

---

### 6. Turn Off Heating When Nobody's Home

Save energy automatically based on presence, without writing a separate automation.

**Entities:** `climate.living_room_trv`, `person.wife`, `person.husband`

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv` |
| Presence Control | on |
| Presence Trigger | `person.wife`, `person.husband` |
| Away Action | Turn Off |
| Away Delay | 300 (seconds) |
| Return Delay | 60 (seconds) |

**Result:** Once *all* trigger entities report "away" for 5 minutes, heating turns off. As soon as anyone returns, it restores after a 1-minute confirmation delay.

> **Variant:** Set **Away Action: Away Offset** with **Away Temperature Offset: -3.0** instead of turning off completely — useful if the room shouldn't go fully cold (e.g. a room with plants or pets). With this action, **Respect Member Off State (Presence)** additionally keeps a radiator you switched off yourself from being turned on again when you get home.

> **Variant — Group Preset as Away Action:** If you have defined group presets (Example 8), you can also set **Away Action: Away Preset** and choose one of your group presets (e.g. `eco`) to activate whenever nobody is home.

---

### 7. Reliable External Thermostat as Master

Cheap TRVs measure the room temperature poorly. Let one accurate device be the source of truth, and mirror it to the rest.

**Entities:** `climate.generic_thermostat` (master, external sensor), `climate.trv1`, `climate.trv2`

| Setting | Value |
|---|---|
| Members | `climate.generic_thermostat`, `climate.trv1`, `climate.trv2` |
| Master Entity | `climate.generic_thermostat` |
| Sync Mode | Master/Lock |

**Result:** Changes on the master propagate to every member. Direct changes on `climate.trv1` or `climate.trv2` are reverted.

---

### 8. Presets for Simple TRVs

Simple TRVs don't support presets at all — no "Eco"/"Comfort" concept, just a setpoint. Define the presets on the group instead. No helper entity, no particular sync mode required.

**Entities:** `climate.trv1`, `climate.trv2`

| Setting | Value |
|---|---|
| Members | `climate.trv1`, `climate.trv2` |
| Group Presets | see below |

```yaml
eco:
  temperature: 17.0
  hvac_mode: heat
comfort:
  temperature: 21.0
  hvac_mode: heat
ventilate:
  hvac_mode: off
```

**Result:** The group's preset selector lists `comfort`, `eco` and `ventilate`. Picking one applies its settings to both TRVs at once. A preset only sets the values it lists — `ventilate` above changes the mode and leaves the setpoint alone.

Adjusting something the active preset defines (here: the temperature) returns the group to its normal, preset-free state, so the shown preset and the actual values never drift apart. Adjusting something it doesn't define leaves the preset selected.

If you name a group preset the same as one a member device already offers (e.g. both call it `eco`), the group's own definition wins and the device's version is never sent. The settings page warns you when you save, so you can rename one of them if that wasn't intended.

> **Tip:** An automation can also set presets, as runtime presets alongside the config presets above — see Example 10.

---

### 9. Presets via a Master Thermostat

Same goal as Example 8, but the preset temperatures live in a separate `generic_thermostat` instead of the group's settings. Worth it when automations already read them there, or when the master doubles as a reliable external sensor (Example 7).

**Entities:** `climate.generic_thermostat` (master, fixed preset temperatures), `climate.trv1`, `climate.trv2`

| Setting | Value |
|---|---|
| Members | `climate.generic_thermostat`, `climate.trv1`, `climate.trv2` |
| Master Entity | `climate.generic_thermostat` |
| Sync Mode | Master/Lock |

Configure the `generic_thermostat`'s away/home presets with the temperatures you want (e.g. Eco = 17 °C, Comfort = 21 °C).

**Result:** Selecting a preset on the group changes the master's target temperature accordingly, which then syncs to `climate.trv1` and `climate.trv2`. A member that knows the preset itself keeps its own value for it. Selecting "None" brings back the master's own manual temperature, and the TRVs follow — if a window, absence or boost moved the master during the preset, that is the last temperature it had.

---

### 10. Setpoints from a Dashboard Slider

Keep the temperatures in a runtime preset that an automation writes, so the values can come from anywhere in Home Assistant — an `input_number` on your dashboard, a calculated sensor, a price forecast. How runtime presets relate to the presets in the group's settings is explained in [README § Group Presets](README.md#group-presets).

**Entities:** the group, plus `input_number.comfort_temperature` as the slider

```yaml
alias: "Sync Comfort Temperature to Climate Group"
trigger:
  - platform: state
    entity_id: input_number.comfort_temperature
  - platform: homeassistant
    event: start
action:
  - service: climate_group_helper.set_group_preset
    target:
      entity_id: climate.living_room_group
    data:
      payload:
        comfort:
          temperature: "{{ states('input_number.comfort_temperature') | float }}"
          hvac_mode: heat
```

**Result:** Moving the slider updates the `comfort` preset. If that preset is the one currently selected on the group, the new temperature is applied right away; otherwise it takes effect the next time the preset is picked. The `homeassistant.start` trigger re-syncs after a restart, in case the slider moved while Home Assistant was down.

Enable **Retain Changes Made via Service (Presets)** so the values also survive a restart on their own.

> **Tip:** Schedule slots can request a preset by name instead of carrying temperatures themselves — see Example 11 for that combination.

---

### 11. Schedule as On/Off, Sliders for the Temperatures

The schedule decides *when* to heat, two sliders decide *how warm*. The schedule itself holds no temperatures at all — its slot asks for a preset by name, and so does the fallback that covers the hours outside it. Adjusting a slider is all that's needed to change the setpoints; the schedule is never touched again.

**Entities:** `climate.living_room_trv`, `schedule.house_weekly`, `input_number.eco_temp`, `input_number.comfort_temp`

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv` |
| Main Schedule / Calendar Entity | `schedule.house_weekly` |
| Fallback State for Inactive Main Schedule / Calendar | see below |
| Retain Changes Made via Service (Presets) | on |

**Heating slot (e.g. 06:00–22:00):**
```yaml
preset_mode: comfort
```

**Inactive Schedule Fallback** (options flow → Schedule section, YAML):
```yaml
preset_mode: eco
```

**Automation — keep both presets in sync with the sliders:**
```yaml
alias: "Sync Heating Temperatures to Climate Group"
trigger:
  - platform: state
    entity_id:
      - input_number.eco_temp
      - input_number.comfort_temp
  - platform: homeassistant
    event: start
action:
  - service: climate_group_helper.set_group_preset
    target:
      entity_id: climate.living_room_group
    data:
      payload:
        eco:
          temperature: "{{ states('input_number.eco_temp') | float }}"
          hvac_mode: heat
        comfort:
          temperature: "{{ states('input_number.comfort_temp') | float }}"
          hvac_mode: heat
```

**Result:** During the slot the group runs the `comfort` preset, outside it the `eco` preset. Moving a slider updates its preset — and if that preset is the one currently active, the group follows immediately.

> **Tip:** This replaces the common "gapless 24/7 schedule" setup, where every hour needs its own block with its own temperature. Here the schedule only marks the heating hours, and there are exactly two temperatures to maintain — both on your dashboard.

---

### 12. External Sensor Calibration for TRVs

A TRV's built-in sensor sits right next to a hot pipe and reads too high. Correct it using a real room sensor.

> **Which mode?** **Absolute** (the default) writes the value unchanged — use it when the target expects the room temperature itself, e.g. a valve's external temperature input (SONOFF TRVZB, Aqara W600). **Offset** writes a correction against the device's own reading — use it for a calibration number, as in the table below. **Scaled** is Danfoss Ally's x100 format.

**Entities:** `climate.living_room_trv`, `sensor.living_room_temperature`, `number.living_room_trv_calibration`

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv` |
| External Temperature Sensors | `sensor.living_room_temperature` |
| Write External Temp to Entities | `number.living_room_trv_calibration` |
| Calibration Mode | Offset |
| Calibration Heartbeat | 5 (minutes) |

**Result:** CGH computes the offset between the TRV's internal reading and the external sensor, writes it to the calibration `number` entity, and re-sends it periodically to prevent battery-device timeouts.

> Skip this if a regulation integration already calibrates these devices — see Example 13.

**Variant — SONOFF TRVZB with its own Adaptive Mode:**

Newer TRVZB firmware regulates the valve opening itself (*Adaptive Mode* / *Smart Temperature Control*). Leave that regulation to the valve and let CGH supply the room temperature it should use — its external input expects the measured temperature itself, so this is the **Absolute** case from above.

**Entities:** `climate.living_room_trv`, `sensor.living_room_temperature`, `number.living_room_trv_external_temperature_input`

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv` |
| External Temperature Sensors | `sensor.living_room_temperature` |
| Write External Temp to Entities | `number.living_room_trv_external_temperature_input` |
| Calibration Mode | Absolute |
| Calibration Heartbeat | 5 (minutes) |

**Result:** The room temperature is written to the valve's external temperature input, which its Adaptive Mode uses for regulation. Set the valve itself to use the external sensor and enable Adaptive Mode on the device side (Zigbee integration or SONOFF app) — CGH only supplies the value.

---

### 13. Thermostats with Their Own Regulation

You already use a dedicated regulation integration (for example Better Thermostat or Versatile Thermostat) — each device regulates its own valve/output independently. CGH doesn't need to (and generally shouldn't) force a shared setpoint on top of that; its job is the orchestration each regulation integration doesn't do by itself: Schedule, Window Control, Presence, a combined overview entity.

**Variant A — independent rooms, shared orchestration only (most common):**

Each room keeps its own setpoint, set on its own regulated thermostat. CGH only switches the rooms on and off together.

**Entities:** `climate.living_room_regulated`, `climate.bedroom_regulated`

| Setting | Value |
|---|---|
| Members | `climate.living_room_regulated`, `climate.bedroom_regulated` |
| Sync Mode | Disabled |
| Main Schedule / Calendar Entity | `schedule.house_weekly`, with `hvac_mode` only in its slots |
| Window Control | on — centralize this in CGH instead of configuring it per-device |
| Window Open Action | Turn Off |
| Restore When Window Closes | Only the Changed Setting |
| Calibration | off — the regulation integration handles this |
| External Temperature Sensors | off — the regulation integration uses its own |

**Result:** Each regulated thermostat keeps regulating its own device independently. CGH only pushes the schedule's `hvac_mode` to each room and switches the rooms off and back on with the windows — it leaves their setpoints alone.

**Variant B — one accurately regulated thermostat leads plain TRVs (Master/Lock):**

A room has one well-regulated thermostat (good external sensor, proper regulation) and one or more plain, unregulated TRVs elsewhere that should simply follow its target rather than run their own crude on-device logic — the plain TRVs profit from its better sensor without needing a regulation of their own.

**Entities:** `climate.living_room_regulated` (own regulation, external sensor), `climate.bedroom_trv`, `climate.hallway_trv` (plain TRVs)

| Setting | Value |
|---|---|
| Members | `climate.living_room_regulated`, `climate.bedroom_trv`, `climate.hallway_trv` |
| Master Entity | `climate.living_room_regulated` |
| Sync Mode | Master/Lock |

**Result:** The regulated thermostat keeps regulating its own device via its own algorithm; its resulting target temperature is also pushed to `climate.bedroom_trv` and `climate.hallway_trv`, which just apply it directly. Manual changes on the plain TRVs are reverted. Avoid `Mirror`/`Mirror-Lock` here — they adopt *any* member's `hvac_mode`/temperature change as if it were deliberate user input, and a regulation integration's own window, safety or power handling can change those attributes on its own, which would get mirrored to every other member.

**In both variants:** a feature the regulation integration offers itself — window detection, presence, a timer that returns to the previous preset — belongs either there or in CGH, not in both; otherwise two controls steer the same thing.

---

### 14. Schedule with Temporary Local Overrides

During certain slots (e.g. a "comfort" evening slot), occupants should be able to nudge the temperature without the group instantly reverting it — but other slots should stay strictly locked.

**Entities:** `climate.bedroom_trv`, `schedule.bedroom_weekly`

| Setting | Value |
|---|---|
| Members | `climate.bedroom_trv` |
| Sync Mode | Lock |
| Main Schedule / Calendar Entity | `schedule.bedroom_weekly` |

**Schedule slots using meta-keys:**
```yaml
# Comfort slot — local adjustments allowed
preset_mode: comfort
sync_mode: disabled

# Boost slot — elevated setpoint, no sync interference
preset_mode: comfort
group_offset: 1.5
sync_mode: disabled
```

**Result:** The `sync_mode: disabled` meta-key temporarily suspends Lock enforcement for that slot only — outside of it, the schedule is back in full control.

---

### 15. Seasonal Shutdown via Schedule

Turn a group off for an extended period (e.g. summer) and back on again automatically via a calendar event, instead of flipping the Main Switch by hand.

**Entities:** `climate.living_room_trv`, `schedule.house_weekly` (or a `calendar.*` entity)

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv` |
| Main Schedule / Calendar Entity | `schedule.house_weekly` |

**Schedule slots using the `turn_off` meta-key:**
```yaml
# Summer slot — block the group entirely
turn_off: true

# Autumn slot — release the block again
turn_off: false
hvac_mode: heat
temperature: 20.0
```

**Result:** `turn_off: true` blocks the group exactly like turning the Main Switch off — with the default action **Turn Off** all members turn off and stay blocked. If **Main Switch Action** is set to **Set Temperature** or **Release Devices**, that action applies here too. `turn_off` is a one-shot trigger, not a state tied to the slot: it stays active until a later slot explicitly sets `turn_off: false` again, so the slot that should end the shutdown must set it explicitly.

---

### 16. Pausing Automatic Features for One Slot

Some situations need a protective feature out of the way for a while: a party with
the terrace door open, guests in a room the presence sensor reports as empty, a
towel radiator that should run during a wellness evening even though a rule keeps
it off.

**Entities:** `climate.living_room_trv`, `calendar.house_events`

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv` |
| Main Schedule / Calendar Entity | `calendar.house_events` |

**Calendar event descriptions:**
```yaml
# "Party" — the terrace door may stand open, and the room counts as occupied
temperature: 21.5
window_mode: disabled
presence_mode: disabled

# "Holiday" — force the away behaviour regardless of what the sensors report
presence_mode: away

# "Wellness evening" — let the second isolation rule's device heat along
temperature: 23.0
isolation_bypass: 2

# "Airing out" — stop writing calibration values to the radiators
calibration_mode: disabled
```

**Result:** Each key pauses its feature for as long as the event runs, and the
starting state does not matter: if the door is already open when the party begins,
the heating comes back on. When the event ends, the sensors are read fresh and take
over again — the door still open means the heating goes back off, the room still
empty means the away behaviour starts.

Two details worth knowing:

- **These keys only ever pause a feature, never switch one on.** A feature that is
  switched off in the settings has nothing running that a schedule could take over,
  so only `disabled` is accepted — plus `away` for presence, which forces the away
  behaviour for the duration of the event.
- **Isolation rules are addressed by their position in the settings** — `1` to `4`,
  the order the rules appear in. `isolation_bypass: all` pauses every rule, and a
  list such as `[1, 3]` pauses several. A device covered by two rules stays off as
  long as the rule you did *not* pause still applies.

---

### 17. Calendar Bypass on Top of a Main Schedule

A weekly `schedule.*` entity already drives day-to-day heating. On top of that, a shared household `calendar.*` (e.g. a Google Calendar everyone can add events to) should be able to temporarily override it — a guest staying over, a day working from home, a party — without touching the main schedule at all.

**Entities:** `climate.living_room_trv`, `schedule.house_weekly` (main), `calendar.household_overrides` (bypass)

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv` |
| Main Schedule / Calendar Entity | `schedule.house_weekly` |
| Bypass Schedule / Calendar Entity | `calendar.household_overrides` |

**Main schedule slot (unchanged):**
```yaml
hvac_mode: heat
temperature: 19.5
```

**Calendar bypass event** ("Guest Room" event, 18:00–23:00, Description field):
```yaml
hvac_mode: heat
temperature: 22.0
```

**Result:** Outside the calendar event, `climate.living_room_trv` follows the main schedule (19.5 °C). While the "Guest Room" event is active, its 22.0 °C wins — the main schedule keeps running in the background and is restored automatically the moment the event ends, no need to touch the weekly schedule at all.

> **Tip — invalid YAML only breaks at the worst moment:** a calendar event's Description field must contain *only* valid YAML (see [README § Using a Calendar Entity](README.md#using-a-calendar-entity)) — a stray word, a missing colon, or wrong indentation makes CGH skip the event entirely, silently, and you'll only notice when the slot was supposed to start and nothing happened. Don't type the YAML freehand into each new event: keep one known-good event as a template and **copy or duplicate it** for every new override (most calendar UIs support duplicating an event), then only edit the times and the values — this avoids reintroducing a syntax error from scratch each time. If you're unsure about a new block, paste it into a local editor with YAML syntax checking (e.g. VS Code) before saving the event.

---

### 18. Night Setback when the Schedule is Inactive

`schedule.*` entities report `off` without any slot attributes outside the configured time blocks. Instead of building a gapless 24/7 schedule (an explicit low-temperature block for every inactive hour), define one fallback state that the group applies whenever no slot is active.

**Entities:** `climate.living_room_trv`, `schedule.house_weekly`

| Setting | Value |
|---|---|
| Members | `climate.living_room_trv` |
| Main Schedule / Calendar Entity | `schedule.house_weekly` |
| Fallback State for Inactive Main Schedule / Calendar | see below |

**Inactive Schedule Fallback** (options flow → Schedule section, YAML):
```yaml
temperature: 17.0
hvac_mode: heat
```

**Heating slot (e.g. 06:00–22:00):**
```yaml
hvac_mode: heat
temperature: 21.0
```

**Result:** During the active slot the room is heated to 21 °C. The moment the slot ends, the group automatically applies the fallback and lowers the setpoint to 17 °C — no 24/7 blocks needed.

> **Note — turning the group fully off:** for a complete shutdown outside active hours, use `hvac_mode: off` as the fallback, not the `turn_off` meta-key. `turn_off: true` is a one-shot trigger for the Main Switch block that stays active until a slot explicitly releases it with `turn_off: false` — put it in the fallback, and the next heating slot would remain blocked.

**Changing the fallback seasonally without touching the options flow:** call `climate_group_helper.set_schedule_fallback_payload` from an automation (e.g. a yearly summer/winter trigger) instead of reconfiguring the group each time:
```yaml
service: climate_group_helper.set_schedule_fallback_payload
target:
  entity_id: climate.living_room
data:
  fallback_payload: |
    temperature: 19.0
    hvac_mode: heat
```
The override takes effect immediately (if the slot is currently inactive). Enable **Retain Changes Made via Service (Schedule)** if it should also survive a restart. Call the service again with `fallback_payload:` omitted or empty to revert to the configured default.

---

## Edge Cases

### 19. Mixed Radiator + AC, One Device per Mode

A room has a heat-only radiator (Wiser) and a heat/cool AC (Daikin/Faikin). The AC must **never** heat, even though it advertises `heat` — and each device needs different handling depending on which mode is active. (Based on a real mixed-hardware setup.)

**Entities:** `climate.wiser_radiator` (heat/off only), `climate.daikin_ac` (heat_cool/cool/heat/dry/fan_only/off)

| Setting | Value |
|---|---|
| Members | `climate.wiser_radiator`, `climate.daikin_ac` |
| Feature Strategy | Union |
| Unsupported HVAC Mode Action | Turn Off |
| Sync Mode | Disabled |
| Member Isolation | on |
| **Isolation Rule 1** | Trigger: HVAC Mode `heat` → Isolate `climate.daikin_ac` (Set HVAC Mode `off`) |
| **Isolation Rule 2** | Trigger: HVAC Mode `cool` → Isolate `climate.wiser_radiator` (Set HVAC Mode `off`) |

**Result:** In `heat`, the AC is fully isolated (turned off and no longer driven, but its presets/fan/swing stay offered by the group). In `cool`, the radiator is isolated the same way — symmetric behavior on both sides, no mode bleed-through. This needs **multiple isolation rules**, one per device/trigger pair.

---

### 20. Underfloor Heating That Can't Turn Off

Water-based underfloor heating has no `off` mode — it only supports `heat`. When the group needs to stop heating (e.g. switching to cooling elsewhere in summer), the floor loop needs a safe fallback instead of a real `off` call. (Based on a real underfloor heating setup.)

**Entities:** `climate.floor_heating` (heat only, no off), `climate.bedroom_ac` (heat/cool)

| Setting | Value |
|---|---|
| Members | `climate.floor_heating`, `climate.bedroom_ac` |
| Feature Strategy | Union |
| Member Isolation | on |
| Isolation Rule 1 | Trigger: HVAC Mode `cool`, `dry`, `fan_only` → Isolate `climate.floor_heating` (Set Preset Mode `building_protection`) |

**Result:** Switching the group to `cool` isolates the floor heating into a low, safe preset instead of sending it an unsupported `off`. Switching back to `heat` restores it to the group.

When the whole group is turned off, the floor loop keeps heating on its own — with the **Off Template** (see [29](#29-radiator-thermostats-without-an-off-mode)) it is set to heat at its minimum temperature instead, which on floor heating usually means holding a low but noticeable temperature.

---

### 21. Union Group with Out-of-Bounds Devices

Mixing devices with different temperature ranges — a low-range TRV and an AC with a higher minimum. When the target falls outside a device's range, that device should be excluded rather than clamped to a nonsensical value.

**Entities:** `climate.trv` (range 5–30 °C), `climate.ac` (range 16–30 °C)

| Setting | Value |
|---|---|
| Members | `climate.trv`, `climate.ac` |
| Feature Strategy | Union |
| Out-of-Bounds Action | Turn Off |

**Result:** Target set to 14 °C → the AC can't reach it (min 16 °C) and turns off; the TRV keeps heating. Target set to 22 °C → both are within range and stay active.

---

### 22. Multi-Head Mini-Split, Shared Mode Only

A 4-head mini-split system (e.g. Daikin via Faikin) requires all heads to share the same HVAC mode to function correctly, but each room still needs its own setpoint and fan speed. Full Mirror/Lock would wrongly force temperature and fan speed to match too. (Based on a real multi-head setup.)

**Entities:** `climate.head_living_room`, `climate.head_bedroom`, `climate.head_office`, `climate.head_kitchen`

| Setting | Value |
|---|---|
| Members | all four heads |
| Sync Mode | Mirror |
| Sync Attributes | `hvac_mode` only |

**Result:** Changing `hvac_mode` on any head (e.g. switching one to `cool`) mirrors that mode to the rest of the group. Temperature and fan speed are *not* in `sync_attributes`, so each head keeps its own independent setpoint — Mirror ignores unselected attributes entirely.

---

### 23. Interlocking Heat/Cool Across Two Systems

An HRV (heat recovery ventilator) with heat/cool/auto acts as the "conductor". Several independent underfloor heating zones must turn fully off whenever the HRV is cooling, and back on when it's heating — pure interlocking, no shared setpoint. (Based on a real multi-system setup.)

**Entities:** `climate.hrv` (master), `climate.floor_zone_1` … `climate.floor_zone_5`

| Setting | Value |
|---|---|
| Members | `climate.hrv`, `climate.floor_zone_1` … `climate.floor_zone_5` |
| Master Entity | `climate.hrv` |
| Sync Mode | Master/Lock |
| Feature Strategy | Union |
| Unsupported HVAC Mode Action | Turn Off |

**Result:** The HRV drives the group's `hvac_mode`. When it enters `cool` (manually or via `auto`), the floor zones — which don't support `cool` — are automatically turned off via Union's unsupported-mode handling. Switching the HRV back to `heat` restores them.

---

### 24. Notice When a Device Swallows Commands

Battery TRVs occasionally miss a command — the group sends 21°, the device stays at 23°, and nothing tells you. The group already spots this and lists it under `member_divergence`; this turns it into a notification.

**Entities:** any group with two or more members, e.g. `climate.living_room`

The delay is the whole point: a short disagreement is normal — commands go out one after another, devices report back at their own pace, and a schedule slot takes a moment to reach everyone. Only a difference that *persists* is worth a message.

```yaml
automation:
  - alias: "Heating: devices disagree"
    trigger:
      - platform: template
        value_template: >
          {{ state_attr('climate.living_room', 'member_divergence') | count > 0 }}
        for: "00:15:00"
    action:
      - service: notify.persistent_notification
        data:
          title: "Living room heating"
          message: >
            {% set d = state_attr('climate.living_room', 'member_divergence') %}
            {% for setting, devices in d.items() %}
            {{ setting }}: {% for entity, value in devices.items() -%}
            {{ entity }} = {{ value }}{{ ", " if not loop.last }}
            {%- endfor %}
            {% endfor %}
```

**Result:** If the devices are still set differently a quarter of an hour later, you get a message naming the setting, the devices and their values — e.g. `temperature: climate.living_left = 21.0, climate.living_right = 23.0`.

Two things this deliberately does *not* fire on: an isolated device (it is meant to differ, and it is left out of the attribute) and devices with member offsets configured (they are compared on the logical setting, so an intentional +1/−1 counts as agreement).

> A dashboard variant of the same idea: a conditional card that appears only while `member_divergence` is non-empty, so an agreeing group shows nothing at all.

### 25. Heat/Cool for Thermostats That Only Have One Setpoint

Several thermostats (e.g. Honeywell Lyric T5) physically support auto-changeover, but their integration only exposes a single target temperature — so the group inherits that and can never offer a range. The Range Template synthesizes `heat_cool` by switching each device's physical mode from its own `current_temperature` against the commanded band. (Based on a real single-setpoint thermostat setup.)

**Entities:** `climate.lyric_living`, `climate.lyric_bedroom` (both heat/cool/off, single setpoint only)

| Setting | Value |
|---|---|
| Members | `climate.lyric_living`, `climate.lyric_bedroom` |
| Enable Range Template | on |
| Deadband Action | Fan Only |

**Result:** The group offers `heat_cool` with a low/high band even though no member advertises range support. Below the band a device gets `heat` with the low setpoint, above it `cool` with the high one, and inside it the Deadband Action. Members are detected automatically — anything already advertising `heat_cool` natively is left alone.

**Deadband Action "None"** changes no mode inside the band: each device regulates itself, and one that keeps heating or cooling is held on the matching setpoint (heating on the low one, cooling on the high one), so it follows when you change the band. Use it for devices that regulate themselves; use "Turn Off" or "Fan Only" when the group should actively idle them.

---

### 26. Dehumidify While the Room Sits at Temperature

An AC covered by the Range Template idles on Fan Only inside the band — but on humid days the room stays comfortable in temperature and clammy in humidity. The group can switch it to Dry instead whenever humidity runs above target, without giving up temperature control.

**Entities:** `climate.bedroom_ac` (heat/cool/dry/fan_only/off, single setpoint), `sensor.bedroom_humidity`

| Setting | Value |
|---|---|
| Members | `climate.bedroom_ac` |
| External Humidity Sensors | `sensor.bedroom_humidity` |
| Enable Range Template | on |
| Deadband Action | Fan Only |
| Dehumidify in Deadband | on |
| Humidity Action | Dry |
| Humidity Hysteresis | 3.0 % |
| Deactivation Delay | 600 s |

**Result:** Inside the temperature band the AC runs Fan Only while humidity is on target, and switches to Dry once it climbs above the target humidity. Leaving the band always wins — heating and cooling take priority over dehumidifying. The delay keeps a shower or a pot of pasta from cycling the unit straight back.

A humidity reading is required: either a sensor as above, or a member that reports one. Without it the group offers no target humidity, and the option stays inactive. Devices that can't do Dry fall back to the Deadband Action, and if heating/cooling roles are assigned, Dry counts as cooling — a heat-only device never gets it.

---

### 27. IR-Controlled Air Conditioners That Overload the Bridge

Three IR-controlled AC units, all commanded through the same IR blaster. Turning the group on sends all three commands in the same instant, which occasionally overwhelms the blaster and drops one of them.

**Entities:** `climate.bedroom_ac`, `climate.office_ac`, `climate.guest_room_ac` (all via one IR blaster)

| Setting | Value |
|---|---|
| Members | `climate.bedroom_ac`, `climate.office_ac`, `climate.guest_room_ac` |
| Member Command Delay | 0.3 s |

**Result:** Instead of three commands firing together, each member gets its command roughly 0.3 seconds after the previous one, giving the blaster time to send each signal cleanly. The same option helps with Zigbee coordinators that struggle when several devices are addressed in the same instant.

---

### 28. Union Group with a Shortened Mode List

A room with two ACs — one that also heats, one that only cools. For the group to offer Heat at all, it needs **Union** — *Intersection* would keep only what both members can do and leave Heat out.

Both units can also dry and run as fan only. Union offers every mode a member reports, so Dry and Fan Only would show up in the selection as well. The group is only meant to offer Off, Heat and Cool.

**Entities:** `climate.living_ac` (heat/cool/dry/fan_only/off), `climate.bedroom_ac` (cool/dry/fan_only/off)

| Setting | Value |
|---|---|
| Members | `climate.living_ac`, `climate.bedroom_ac` |
| Feature Strategy | Union |
| Unsupported HVAC Mode Action | Turn Off |

The group offers the modes its members report, so you shorten the list on the members. Home Assistant's own `customize` replaces the mode list an entity reports; the group's union then follows the shortened lists. Add it to `configuration.yaml` and restart Home Assistant:

```yaml
homeassistant:
  customize:
    climate.living_ac:
      hvac_modes:
        - "off"
        - heat
        - cool
    climate.bedroom_ac:
      hvac_modes:
        - "off"
        - cool
```

**Result:** The group offers Off, Heat and Cool only. While it heats, the cooling-only unit is switched off through the Unsupported HVAC Mode Action. The same approach shortens the Preset, Fan and Swing lists a group offers.

Only modes the device really has belong in the list — the group treats it as the truth. The `customize` entry also changes the entity everywhere in Home Assistant, not only inside the group.

---

### 29. Radiator Thermostats Without an Off Mode

Some radiator thermostats only offer Heat — there is no off mode to switch to. Turning the group off does nothing for them: they keep heating, also when a window opens, the Main Switch goes off or a schedule slot sets `hvac_mode: off`.

**Entities:** `climate.kitchen_trv`, `climate.hallway_trv` (heat only, minimum temperature 5 °C)

| Setting | Value |
|---|---|
| Members | `climate.kitchen_trv`, `climate.hallway_trv` |
| Enable Off Template | on |

**Result:** The group now offers Off. Whatever turns it off — you, the Main Switch, an open window, absence or a schedule slot — sets each thermostat to heat at its own minimum temperature, and the group shows it as off. Turning the group back on sends the target temperature again. A temperature you set while the group is off is kept and arrives once the group is turned back on.

A thermostat standing at its minimum temperature counts as off no matter how it got there — a frost-protection slot at 5 °C makes the group show off as well. Devices that have a real off mode are switched off as usual; for them, **Minimum Temperature when Off** is the matching option.

---

## Tips

- **Start simple:** get basic grouping working first (just Members, no other settings), then layer on features one at a time.
- **Advanced Features:** toggle it on in the group's configuration to unlock everything beyond Basic-tier settings — every example past the Basic section needs it.
- **Sync Mode:** use `Lock` if the group should be the single source of truth; use `Mirror` if manual member changes should be adopted and mirrored to peers; use `Adopt Only` if member changes should update the group target without touching other devices; use `Mirror` with limited **Sync Attributes** when only some attributes should sync and the rest be left alone (Example 22).
- **Blocking priority:** Main Switch > Window Control > Presence Control — if several are active at once, only the highest-ranked one's action is sent to members.
- **Schedule + Boost:** Boost outranks the schedule. Schedule slot changes still run in the background during a boost.
- **Calibration:** only use CGH's own calibration if no regulation integration already calibrates the device — it handles its own (Example 13).
- **Multiple Isolation Rules:** when different member devices need different reactions to the same trigger (or different triggers entirely), add one isolation rule per device — see Examples 19 and 20.
