# [Climate Group Helper](https://github.com/bjrnptrsn/climate_group_helper) for Home Assistant

<p align="center">
  <a href="https://github.com/bjrnptrsn/climate_group_helper"><img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/icon@2x.png" alt="Climate Group Helper for Home Assistant logo" width="160"/></a>
</p>

<p align="center">
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Default-orange.svg" alt="HACS - Home Assistant Community Store"/></a>
  <a href="https://github.com/bjrnptrsn/climate_group_helper/releases"><img src="https://img.shields.io/github/v/release/bjrnptrsn/climate_group_helper" alt="Release"/></a>
  <a href="https://github.com/bjrnptrsn/climate_group_helper/stargazers"><img src="https://img.shields.io/github/stars/bjrnptrsn/climate_group_helper?style=flat" alt="GitHub stars"/></a>
</p>

<p align="center">
  🇬🇧 English · <a href="LIESMICH.md">🇩🇪 Deutsch</a>
</p>

<p align="center">
  <strong>The advanced logic layer for your Home Assistant climate devices.</strong><br>
  Sync, automate, and fix your thermostats — set up entirely in the UI.
</p>

<p align="center">
  🔗 <b>Group devices</b> into one virtual controller.<br>
  🌡️ <b>Fix inaccurate sensors</b> with external calibration.<br>
  🔄 <b>React to manual changes</b> on members with Mirror, Lock, Master or Adopt Only sync modes.<br>
  🪟 <b>Detect open windows</b> to pause heating automatically.<br>
  👤 <b>Automate presence</b> using away offsets and temperatures.<br>
  📅 <b>Schedule automation</b> via Schedule and Calendar entities.<br>
  🎯 <b>Define your own presets</b> that set the whole group at once.<br>
  🔥 <b>Boost the temperature</b> for a while, then fall back automatically.<br>
  🚧 <b>Isolate single devices</b> from the group while a condition holds.<br>
  🧩 <b>Add a heat/cool range or an off mode</b> to devices that lack one, with the Member Template.<br>
  ➕ <b>Shift the whole group</b> up or down with a single offset.<br>
  🎛️ <b>Dashboard card included</b> — shows what the group is doing.
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/card_demo.png" alt="Climate Group Helper card next to its editor" width="600"/>
</p>

<p align="center">
  ⭐ <b>Like Climate Group Helper?</b> A <a href="https://github.com/bjrnptrsn/climate_group_helper">star on GitHub</a> shows it — and helps others find it.
</p>

---

## Why this exists
Managing climate in Home Assistant can be messy: TRVs measure the wrong temperature at the radiator, native groups lack synchronization, and complex automations are hard to maintain.

**Climate Group Helper acts as the intelligent "Logic Layer"** for your home. It wraps your existing devices into a single controller that handles the "If this, then that" behavior for you automatically.

It works with any `climate.*` entity — a single thermostat as well as a whole group.

## Quick Start

| Step | Action |
| :--- | :--- |
| **1. Install** | Add via the **Marketplace** (Home Assistant 2026.11 or newer) or **HACS** (older versions) and restart Home Assistant. <br> [![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=bjrnptrsn&repository=climate_group_helper&category=integration) |
| **2. Add** | Go to *Settings → Devices & Services → Helpers → Create Helper*. |
| **3. Setup** | Give your group a name and select your thermostats (TRVs, ACs, heaters — mix freely). |
| **4. Done!** | You now have a single entity controlling everything. <br> *Tip: Enable **Advanced Features** in the options to unlock all features.* |

<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/helper_selection.png" alt="Select Climate Group Helper in Home Assistant" width="400"/>
</p>
<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/setup_flow.png" alt="Configure Climate Group Helper" width="400"/>
</p>

<!-- ha-marketplace:exclude-start -->
<details>
<summary>Manual installation (without Marketplace or HACS)</summary>

1. Download the [latest release](https://github.com/bjrnptrsn/climate_group_helper/releases).
2. Copy `custom_components/climate_group_helper` to your `custom_components` folder.
3. **Restart Home Assistant**.

</details>
<!-- ha-marketplace:exclude-end -->

---

## Table of Contents

- [Core Concept](#core-concept-the-unified-foundation)
  - [Simple Mode](#simple-mode-core-capabilities)
- [Advanced Features](#power-user-advanced-features)
  - [Master Entity](#master-entity)
  - [External Sensors](#external-sensors)
  - [Device Calibration](#device-calibration)
  - [Sync Modes](#advanced-sync-modes)
  - [Window Control](#window-control)
  - [Presence Control](#presence-control)
  - [Schedule Automation](#schedule-automation)
    - [Schedule Meta-Keys](#schedule-configuration--meta-keys)
  - [Respect Member Off State](#respect-member-off-state)
  - [Device Presets](#device-presets)
  - [Group Presets](#group-presets)
  - [Member Offsets](#member-offsets)
  - [Member Isolation](#member-isolation)
  - [Member Template](#member-template)
- [Management Entities (Switch & Slider)](#management-entities-switch--slider)
  - [Main Switch](#main-switch)
  - [Group Offset](#group-offset)
- [Dashboard Card](#dashboard-card)
- [What the Group Reports About Itself](#what-the-group-reports-about-itself)
- [Configuration Options](#configuration-options)
- [Services](#services)
  - [Values Set via Service](#values-set-via-service)
- [Backup & Migration](#backup--migration)
- [Troubleshooting](#troubleshooting)

## Core Concept: The Unified Foundation

The Climate Group Helper provides a robust "Single Source of Truth" for your climate devices. It creates a unified management layer that ensures your devices work together as one cohesive system while maintaining accurate room states.

How the features fit together — who decides what your devices do, what takes priority, and why the group sometimes shows something different from what you set — is explained in [HOW_IT_WORKS.md](HOW_IT_WORKS.md). Ready-made setups for common situations are in [EXAMPLES.md](EXAMPLES.md).

### Simple Mode (Core Capabilities)

These features are active by default and provide a streamlined "Plug & Play" experience:

*   **Unified Control:** Change settings on the group, and all member devices update to match. No more managing multiple thermostats individually.
*   **Smart State Aggregation:** The group calculates the **average** of member readings to represent the true room state (Mean, Median, Min, or Max).
*   **HVAC Strategy:** Intelligent logic to determine the group's state (Normal, Off Priority, or Auto).
*   **Rounding:** Show the group's target temperature in steps of 0.5° or 1°, even if the average of the devices lies in between.

<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/configuration_simple.png" alt="Climate Group Helper Simple Configuration Options Overview" width="400"/>
</p>

---

## Power User: Advanced Features

Unlock the full potential of your climate system. New groups start in Simple Mode; these specialized features are enabled by toggling **Advanced Features** in the group's configuration. Toggling back to Simple Mode hides these options and puts the features into **hibernation** — they stop running functionally, but your configuration remains intact and is restored when you switch back.

<p align="center">
  <img src="https://raw.githubusercontent.com/bjrnptrsn/climate_group_helper/main/assets/configuration_advanced.png" alt="Climate Group Helper Advanced Configuration Options Overview" width="400"/>
</p>

### Master Entity

Designate a single climate member as the **Reference Point** or **Leader** for the group. It is set in the **Members & Modes** section and requires **Advanced Features** — once set, it unlocks additional options in several sections (Sync Mode and Temperature/Humidity averaging).

*   **Centralized Target Display:** Show the Master's target settings (temperature, humidity) as the group's displayed target, rather than calculated averages across all members. This affects only how the group state is displayed — it does not control or synchronize members (use **Sync Mode: Master/Lock** for that).
*   **Hierarchical Sync (Master/Lock):** Enables a "Follow the Leader" sync mode: the group follows changes on the Master and reverts changes on other devices. See [Sync Modes](#advanced-sync-modes).

### External Sensors

Use **one or more external sensors** for temperature and humidity. The group then uses their readings instead of those of its members.

### Device Calibration

Write the external sensor value back to your TRVs to fix their internal temperature reading.

*   **Modes:** Absolute (default) writes the sensor value itself, Scaled the same value times 100 (for Danfoss Ally). Offset writes the difference between the sensor and the device's own reading. The group finds out by itself which member an entity belongs to; if it finds none, it uses the average of the group.
*   **Inverted Offset:** For devices where a higher offset makes them report a *lower* temperature, select them under **Inverted Offset Targets** — the offset is then written with the opposite sign.
*   **Heartbeat:** Periodically re-sends the calibration value to prevent sensor timeouts on Zigbee devices.
*   **Ignore Off Members:** Prevents sending calibration updates to TRVs that are currently turned `off`, preserving battery life on wireless devices.

### Advanced Sync Modes

Controls what happens when a member device is changed directly (e.g. via its own app or physical buttons) — not when you control the group itself.

You choose a **Sync Mode** and the **Sync Attributes**, such as HVAC mode, temperature or preset. What happens to a change on a device depends on whether the changed attribute is selected:

| Sync Mode | Sync Attribute selected | Sync Attribute not selected |
|---|---|---|
| **Disabled** | ignored | ignored |
| **Mirror** | mirrored to all devices | ignored |
| **Lock** | reverted | ignored |
| **Mirror/Lock** | mirrored to all devices | reverted |
| **Master/Lock** | on the **Master Entity**: mirrored to all devices<br>on any other device: reverted | ignored |
| **Adopt Only** | adopted by the group, the other devices stay as they are | ignored |

*   **Ignored** means that the change stays on that device until the group sends its own settings again, for example when the next schedule slot starts.
*   **Turning a device off** counts as a change of the HVAC mode: with **Mirror**, the whole group turns off; with **Lock**, the device is turned on again. If you don't want that, enable [Respect Member Off State](#respect-member-off-state). With **Adopt Only**, the group turns off only once no device is running any more, even without this option.

A few cases do not follow the Sync Mode, such as a change while a window is open. They are listed in [HOW_IT_WORKS.md](HOW_IT_WORKS.md#when-someone-changes-a-device-directly).

### Window Control

Turns the devices off while a window or door is open, or sets them to a fixed temperature, for example as frost protection (**Window Open Action**). After closing, they get the group's target again. Binary sensors, `input_boolean` helpers and cover entities work as sensors.

What commands sent to the group do while a window is open, and what applies if nobody is home at the same time, is described in [HOW_IT_WORKS.md](HOW_IT_WORKS.md#what-takes-priority-for-a-while).

*   **Room and Zone Sensor:** A room sensor triggers quickly, a zone sensor, for example for the whole floor, only later. When you use both, the zone sensor **must include the room sensor** (add the room sensor to your zone group). Otherwise the configured delays no longer apply.
*   **Delays:** Set separately for opening (room and zone) and closing.
*   **Restore When Window Closes:** **Full Target** (default) sends everything. **Only the Changed Setting** sends just what the Window Open Action changed: the mode or the temperature. Anything else the schedule or an adopted device change has changed in the meantime then reaches the devices only when the target is sent the next time. After a command to the group, the full target is always sent.
*   **Adopt Manual Changes:** Adopts changes made **directly on a device** while a window is open into the target. The [Sync Mode](#advanced-sync-modes) decides which changes count. They take effect only after closing. With the option off (default), they are discarded.

### Presence Control

Sets the devices to an away value while nobody is there. `binary_sensor`, `input_boolean`, `calendar`, `device_tracker` and `person` entities work as sensors. It is enough if **any** sensor reports presence. People and device trackers can be restricted to specific **zones**, such as "Home". Leaving and returning each have their own delay.

The **Away Action** sets what the devices get:

*   **Turn Off** (default): All devices are turned off.
*   **Away Offset:** The group's target temperature, shifted by a fixed value (e.g. −2°C). If the target changes during the absence, for example through the schedule, the away value changes with it.
*   **Away Temperature (Fixed):** A fixed temperature.
*   **Away Temperature (Limit):** When heating, the lower of target temperature and away temperature applies, when cooling the higher one. A lower night target therefore stays as it is. In all other modes the away temperature applies.
*   **Away Preset:** A [group preset](#group-presets) applies to all devices, a device preset only to the devices that know it.

On return, all devices get the group's target again. What commands sent to the group do during the absence, and what applies if a window is open at the same time, is described in [HOW_IT_WORKS.md](HOW_IT_WORKS.md#what-takes-priority-for-a-while). The group can leave devices alone that are already switched off, see [Respect Member Off State](#respect-member-off-state).

### Schedule Automation

Integrate native HA `schedule` or `calendar` helpers to automate your climate settings per time slot. You can set temperature and HVAC mode directly in the schedule's data, and the group intelligently handles transitions: if a schedule change occurs while **Window Control** is active (e.g. heating is paused), the new target is applied immediately once everything is closed (with **Full Target**, the default for what a closing window restores).

Schedules can be switched on the fly via service (e.g. for "Vacation" or "Guest" modes), see [`set_schedule_entity`](#climate_group_helperset_schedule_entity).

*   **Calendar support:** `calendar.*` entities work the same as `schedule.*` entities. Slot data is read from each event's **Description** field using the same `key: value` YAML format as schedule Additional data. See [Schedule Configuration & Meta-Keys](#schedule-configuration--meta-keys) for details.
*   **Bypass Layer:** A second `schedule.*` or `calendar.*` entity can act as a **priority layer** on top of your main schedule. When a bypass slot is active, its attributes override the main slot (bypass wins on conflicts).
*   **Inactive Schedule Fallback:** An optional state (e.g. night setback or turning off) that stands in for the main schedule outside its active slots — no need for gapless 24/7 schedules. The bypass layer keeps working as usual and overrides it while active. See [Inactive Schedule Fallback](#inactive-schedule-fallback).
*   **Retain Changes Made via Service (Schedule):** Keeps a main schedule, bypass entity, fallback state or manual hold duration set via service across a restart. See [Values Set via Service](#values-set-via-service).
*   **Respect Member Off State (Schedule):** Leaves devices that are switched off alone. See [Respect Member Off State](#respect-member-off-state).
*   **Manual Hold:** A manual change to the group — any setting, also one the Sync Mode adopts from a device — holds for a configurable duration, after which the schedule resumes with the slot that is current *then*. A duration of `0` disables the hold — your change then stays until the next slot starts. Resetting the schedule with the reset service ends a running hold early. The duration can also be changed via service, see [`set_schedule_hold_duration`](#climate_group_helperset_schedule_hold_duration).

### Schedule Configuration & Meta-Keys

#### Using a Schedule Helper

1. Create a **Schedule Helper** in Home Assistant (Settings > Devices & Services > Helpers).
2. Open the schedule and add your time slots.
3. **Crucial:** Each slot needs **additional data** to tell the group what to do.
   - Click on a time block to edit it.
   - Expand **Advanced settings**.
   - Enter your desired state in the **Additional data** field.

**Example (Additional data for a single slot):**
```yaml
hvac_mode: heat
temperature: 21.5
```

#### Using a Calendar Entity

Any `calendar.*` entity works — including calendars imported via integrations like Google Calendar, Apple Calendar, or Nextcloud. Slot data is read from each event's **Description** field.

> [!IMPORTANT]
> The **Description** field must contain **only** valid YAML. Any other text (e.g. a plain-text event description) will cause the event to be skipped. Keep the description field exclusively for the slot data.

**Example (Calendar event description):**
```yaml
hvac_mode: heat
temperature: 21.5
```

You can use any climate attribute or meta-key in both schedule and calendar slots — the format is identical.

You can omit attributes you don't need — for example, use only `hvac_mode: off` for a slot that turns heating off.

**Supported climate attributes:**

| Attribute | Example value | Notes |
|---|---|---|
| `hvac_mode` | `heat`, `cool`, `off` | Depends on your devices |
| `temperature` | `21.5` | Single setpoint |
| `target_temp_low` | `19.0` | Lower bound (dual setpoint) |
| `target_temp_high` | `24.0` | Upper bound (dual setpoint) |
| `humidity` | `50` | Target humidity (%) |
| `preset_mode` | `eco`, `comfort` | Device-specific, or a [Group Preset](#group-presets) |
| `fan_mode` | `auto`, `high` | Device-specific |
| `swing_mode` | `on`, `off` | Device-specific |
| `swing_horizontal_mode` | `on`, `off` | Device-specific |

**Schedule Meta-Keys** — these control the group itself rather than its members, and are active for the entire duration of the slot:

| Key | Possible values | Example | Effect |
|---|---|---|---|
| `group_offset` | Float −5.0 … 5.0 | `group_offset: 1.5` | Temporarily sets the **Group Offset** for the slot duration. If you move the offset slider manually while this slot is active, your value takes over and the slot-end reset is skipped. |
| `sync_mode` | `disabled`, `lock`, `mirror`, `mirror_lock`, `master_lock`, `adopt_only` | `sync_mode: disabled` | Temporarily overrides the configured **Sync Mode** for the slot duration. Useful for slots where you want members to be left alone (e.g. a "sleep" slot where manual adjustments are allowed). |
| `sync_attributes` | Any subset of: `hvac_mode`, `temperature`, `target_temp_low`, `target_temp_high`, `humidity`, `fan_mode`, `preset_mode`, `swing_mode`, `swing_horizontal_mode` | `sync_attributes: [hvac_mode]` | Temporarily overrides which **Sync Attributes** are synchronized for the slot duration. Useful for slots where you want to sync only the mode but let members manage their own temperature. Restores to the configured Sync Attributes setting when the slot ends. |
| `turn_off` | `true` / `false` | `turn_off: true` | Explicit two-state trigger: `true` blocks the group with the configured **Main Switch Action** (equivalent to toggling the **Main Switch** off). `false` restores all members (equivalent to toggling the **Main Switch** back on). A slot without `turn_off` has no effect on the current state. The Main Switch and this meta-key are equal, interchangeable controls for the same block — whichever acts last wins, so you can always turn the Main Switch back on in the UI, even while a `turn_off: true` slot is active, and a later `turn_off: false` slot will likewise release a block you set manually via the Main Switch. |
| `window_mode` | `disabled` | `window_mode: disabled` | Pauses **Window Control** for the slot duration — an open window no longer switches the heating off. If a window is already open when the slot starts, the heating comes back on. |
| `presence_mode` | `disabled`, `away` | `presence_mode: disabled` | Pauses **Presence Control** for the slot duration. `disabled` keeps the heating running regardless of what the sensors report (guests, pre-heating); `away` forces the away behaviour for the whole slot, again regardless of the sensors (holidays). |
| `calibration_mode` | `disabled` | `calibration_mode: disabled` | Pauses **Calibration** for the slot duration — no calibration values are written to the devices. At the slot end the current value is written once, so the devices are up to date again. |
| `isolation_bypass` | `all`, a rule number, or a list of them | `isolation_bypass: 2` | Pauses the named **Member Isolation** rules for the slot duration, so their devices heat along. Rules are numbered by their position in the settings (1–4); `all` pauses every rule. |

The last four keys **pause** a feature that is switched on in the settings. Only `presence_mode: away` also works while **Presence Control** is switched off: it forces the away behaviour. When the slot ends, what the sensors report then applies again: if the window is still open, the heating goes back off. If the room is still empty, the away behaviour starts.

**Example — night slot that turns everything off:**
```yaml
turn_off: true
```

**Example — comfort slot that keeps all rooms 1.5 °C warmer than the preset and allows local adjustments:**
```yaml
preset_mode: comfort
group_offset: 1.5
sync_mode: disabled
```
The group normally runs in Lock mode. During this slot, `sync_mode: disabled` lets occupants tweak their own device without being reverted — useful when comfort preferences vary.

#### Inactive Schedule Fallback

Configure an optional fallback state in YAML under the group's **Schedule Automation** settings (**Fallback State for Inactive Main Schedule / Calendar (YAML)**). This state applies whenever the schedule is off or no calendar event is active, without requiring gapless 24/7 schedules. It uses the same format as a slot.

**Example (Inactive Schedule Fallback — e.g. night setback):**
```yaml
hvac_mode: heat
temperature: 17.0
```

To turn the group off outside the active slots, set `hvac_mode: off` here, not the `turn_off` meta-key. `turn_off: true` turns the Main Switch off, and it stays off until a slot sets `turn_off: false` or you turn it on again. Until then, no heating slot reaches the devices.

### Respect Member Off State

If you turn off a single device yourself, such as the radiator in an unused room, the next automatic command turns it on again, or the Sync Mode turns the other devices off as well. Three options prevent this and leave devices that are switched off alone:

| Option | Applies to |
|---|---|
| **Respect Member Off State (Sync)** | the [Sync Mode](#advanced-sync-modes). It neither turns the device on again nor turns the others off with it. |
| **Respect Member Off State (Schedule)** | the schedule, including the bypass and the fallback state. |
| **Respect Member Off State (Presence)** | leaving, returning or both, whichever you pick. It has no effect if the away action itself turns the devices off, such as **Turn Off** or a group preset with `hvac_mode: off`: then the group turns them all on again when you return. |

**When all devices are off**

*   **Sync:** if you turn off the last device that is still running, the group turns off as well.
*   **Schedule:** the next slot that heats or cools turns the devices on again. Otherwise the group could not start again after a slot that turned it off.
*   **Presence:** the devices stay off.

All other commands still reach a device that is switched off and can turn it on again: a command to the group, a closing window or the end of a boost.

### Device Presets

A preset the devices offer themselves (such as `eco` or `away`) is passed on to the devices that know it, and each runs its own temperature for it — devices set differently run different temperatures. For one temperature on every device, use a [group preset](#group-presets) with the same name.

*   While a device preset runs, the group does not send its target temperature to the devices in it. Devices without the preset keep the group's temperature.
*   Setting a temperature on the group ends the preset; "None" brings the group's temperature back.
*   Presets that stand for presence or manual control, such as Tado's "Home" and "Away" or "Manual", are better not chosen through the group.

### Group Presets

A group preset is a name with a set of values, for example `eco` with 17 °C. Selecting it on the group applies its values to all members at once. Define your presets in YAML in the group's settings; a preset can set the same [climate attributes](#schedule-configuration--meta-keys) as a schedule slot, but it cannot select another preset.

**Example (Group Presets configuration):**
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

A preset sets only what it lists: `ventilate` turns the devices off and leaves the target temperature alone.

**Leaving a preset**

*   **Selecting "None"** leaves the preset. The temperature and modes it set stay until something changes them.
*   **Changing a value the preset sets** leaves it too, whether you do it on the group, a schedule slot does it, or the Sync Mode adopts it from a device. Changing anything else keeps the preset selected.

**Same name as a device preset**

If a device offers a preset of the same name, the group preset applies and the device's own version is never sent. If the device switches to that preset by itself and the Sync Mode adopts the change, the group switches to its group preset. The settings page warns you about a shared name.

**Meta-keys in a preset**

A preset can also carry the [meta-keys](#schedule-configuration--meta-keys) of a schedule slot, for example to pause a feature. They apply while the preset is selected:

```yaml
guest:
  temperature: 21.5
  presence_mode: disabled   # heating stays on even if the sensors report nobody
shower:
  temperature: 23.0
  isolation_bypass: 2       # the towel radiator from the second isolation rule heats along
```

*   A preset may consist of meta-keys alone.
*   If the preset and the current schedule slot set the same meta-key, the preset's value applies. The slot's value takes over when you leave the preset.
*   `turn_off` is not available in presets. The Main Switch stays under your control and the schedule's.

**Presets from an automation**

Presets can also be set with the service [`set_group_preset`](#climate_group_helperset_group_preset), for example with temperatures from a dashboard slider (see [Example 10](EXAMPLES.md#10-setpoints-from-a-dashboard-slider) and [Example 11](EXAMPLES.md#11-schedule-as-onoff-sliders-for-the-temperatures)). They work the same way, but do not appear in the settings; see [Values Set via Service](#values-set-via-service). To take the temperatures from a separate thermostat instead, see [Example 9](EXAMPLES.md#9-presets-via-a-master-thermostat).

### Member Offsets

Apply permanent individual offsets (±20°C) to each group member to account for physical room differences. The group intelligently handles these offsets during averaging and synchronization: for example, if the group is set to 21°C, a bedroom with a −1°C offset receives 20°C while the living room (+0.5°C) receives 21.5°C. Your logical setting remains a consistent 21°C across all group interfaces.

*   **Correct Member Offset:** Subtracts member offsets before averaging to show the room's logical setpoint instead of the raw physical temperature average.

### Member Isolation

Takes individual devices out of the group for a while. An isolated device does not count towards the readings and gets no commands from the group. When the isolation ends, it belongs to the group again and gets the group's target. At least one device always stays in the group.

You can create **up to 4 rules**, each for different devices. The **Trigger Type** sets when a rule applies:

*   **Binary Sensor:** while a sensor reports `on`, e.g. a curtain sensor.
*   **HVAC Mode:** while the group is set to one of the selected modes.
*   **Member Off:** when someone switches a device off by hand, until it is switched back on. The rule applies to each device separately.

The first two can have delays, and the **Isolation Action** sets what the device gets when it is isolated: an HVAC mode (default: `off`) or a preset. The preset is meant for devices without an off mode, e.g. `building_protection` for KNX floor heating. With **Member Off** neither has an effect, because the device is already off.

**Example:** In a room with a radiator and an AC, one rule isolates the AC when the group heats, and a second one isolates the radiator when it cools. See [Example 19](EXAMPLES.md#19-mixed-radiator--ac-one-device-per-mode).

### Member Template

A **Member Template** extends devices with something they do not offer themselves: a heat/cool range or an off mode. The group and all of its features then treat such a device as if it could do it. The device itself is not changed.

#### Range Template

Some devices can heat and cool but only take a single target temperature, others can only heat or only cool. With the Range Template (**Enable Range Template**), the group still offers **Heat/Cool** with a lower and an upper temperature. It switches each of these devices according to the temperature the device itself reports:

| The device reports | It gets |
|---|---|
| less than the lower temperature | Heat, set to the lower temperature |
| more than the upper temperature | Cool, set to the upper temperature |
| something in between (the deadband) | the **Deadband Action** |

A device that cannot heat or cool when it would have to gets the Deadband Action as well.

*   **Deadband Action:** **None** (default), **Turn Off** or **Fan Only**. With **None**, the device keeps its mode; if it is still heating or cooling, it stays set to the lower or the upper temperature.
*   **Dehumidify in Deadband:** while the temperature is in the deadband, the group switches devices to **Dry** (or **Fan Only**) when the humidity is above the target humidity. Heating and cooling always come first. A hysteresis and an adjustable delay keep the devices from switching back and forth. This needs a humidity sensor added to the group or a member that measures humidity; without either, the group offers no target humidity.
*   **Which devices are covered:** all members without a Heat/Cool mode of their own, automatically. The others are left as they are. A group made up only of heaters and cooling devices can therefore offer Heat/Cool too.
*   **Conditional Heat/Cool:** optionally, the group offers Heat/Cool only while at least one reachable member can heat and one can cool, for example when a seasonal cooling device is offline.
*   **Covered devices follow the group:** a mode or temperature changed by hand on a covered device is set back, regardless of the Sync Mode. To change it, change the range on the group.

#### Off Template

Some heaters — many radiator thermostats among them — have no off mode at all. On their own they ignore every "off" from the group and keep heating: when you turn the group off, under the Main Switch, with an open window, during absence or in a schedule slot set to off. With the **Off Template** (**Enable Off Template**), the group turns such a heater off by setting it to heat at its own minimum temperature — also from auto, fan or dry.

*   **Minimum temperature counts as off.** A heater standing on heat at its minimum temperature is shown and treated as off, no matter how it got there. A schedule slot for frost protection at the minimum temperature, or a window or away temperature that low, turns it "off" as well: the group then shows off, and the options that leave switched-off devices alone apply to it. This does not apply while the group runs in Heat/Cool through the Range Template.
*   **High minimum temperatures:** on a device with a high minimum temperature (floor heating, for example), "off" means holding that minimum temperature.
*   **Changes while off:** a temperature set while the group is off is kept and arrives when the group is turned back on — sending it right away would wake the heater.
*   **Temperature display:** if switched-off devices are left out of the group's temperature, this applies to these heaters too (not in Heat/Cool through the Range Template).
*   **Heaters only:** devices that can cool are not covered. Devices that have an off mode are switched off as usual — for them, **Minimum Temperature when Off** is the matching option.
*   **Offering Off:** the group offers **Off** only when at least one of its devices can turn off. A group made up only of heaters without an off mode offers it once this option is enabled.

## Management Entities (Switch & Slider)

Alongside the main climate entity, the integration creates additional helper entities to provide direct control points for your dashboards and automations.

### Main Switch

A `switch` entity that **puts the entire group on hold**, e.g. in summer, during a longer absence, or when you want to operate a room directly at the thermostats for a while. Your schedules and target settings stay as they are.

While the switch is `off`, window and presence control, sync and isolation rules are paused, and a boost cannot be started. The schedule and commands sent to the group keep updating the target, which the devices get when the switch is turned back on. Only turning the group off takes effect right away.

What the devices get while the switch is off is set by **Main Switch Action** (Advanced Settings):

*   **Turn Off** (default): all members are turned off and kept off.
*   **Set Temperature:** all members get a fixed setpoint (**Main Switch Temperature**), e.g. for frost protection, and keep it. Only the setpoint changes, not the mode: a device that is off usually stays off, and a device that is cooling would cool to this value — so this option is meant for heating groups. Devices that only have a temperature range instead of a single setpoint are not reached.
*   **Release Devices:** hands the devices over to manual control — the group sends nothing and leaves them alone, so you operate them directly by hand as if they were not grouped. Sensor calibration keeps running, and turning the group itself off still reaches all members.

When the switch changes:

*   **Switch OFF:** Applies the action above, aborts any active boost and lifts all device isolations. Isolation rules do not act while the switch is off. The group remains blocked until the switch is turned back on.
*   **Switch ON:** Releases the block and restores all members to the group's current target state — including the schedule slot that is current at that moment. Isolation rules then decide anew.
*   **Restart:** the switch state survives a Home Assistant restart; the schedule does not touch the devices while the group starts up.

### Group Offset

A dedicated `number` entity allows you to apply a global temperature shift (±5.0°C) to all group members. Use it to temporarily adjust the room's comfort level without modifying your underlying schedule or target settings. The offset acts as a non-destructive layer: a +1.5°C offset shifts a 20°C morning setpoint to 21.5°C and automatically follows a schedule transition to 23.5°C in the evening.

*   **Auto-reset:** Setting a temperature directly on the group (via UI or service) resets the offset to `0` automatically. Selecting a group preset does not: like a schedule slot, its temperature is shifted by the offset.
*   **Persistence:** The offset value survives Home Assistant restarts.

## Dashboard Card

The integration ships its own dashboard card. Add it like any other card — it
appears in the card picker as **Climate Group Helper Card**, and under **By
entity** it is suggested for every group. It needs no extra resource entry or
separate repository.

Each part can be shown or hidden in the card editor:

*   **Header**
    *   **Name** — the group's name or your own
    *   **Main switch**
    *   **History**, **Settings** and **More info** buttons
*   **Controls**
    *   **Slider** with **−/+ buttons** and a **view switch** between temperature, humidity and group offset
    *   **Feature tiles** — mode, preset, fan and swing
    *   **Boost button** — starts a boost with a set temperature and duration; the next tap ends it.
    *   **Reset button** — resets temporary changes, such as a manual change against the schedule, a boost or the offset.
*   **Status area**
    *   **Panel** — what blocks the group or where its target comes from, the schedule, the members and the weakest **battery**. Tap the member dots or the battery for the list of devices, with each device's battery. "Service" marks a schedule set by a service call. The **deviations badge** opens the deviations over the card.
    *   **Badges** — one per feature: lit while it acts, faded with a pause sign while a schedule slot or preset pauses it.
    *   **Deviations** — isolated, out-of-bounds or unreachable devices, sensors the group cannot read, low batteries and settings the devices disagree on.
*   **Demo mode** — the card with made-up data, without a group.

**Developer guide**: the card's source code and a [guide for building your own card or changing this one](frontend/README.md) are in the repository.

## What the Group Reports About Itself

Beyond the usual climate values, the group publishes its own state as attributes — what it currently intends, why it is or isn't acting, and where its devices stand. You can read them in the more-info dialog under **Attributes**, show them on a dashboard, or branch on them in an automation.

Most are self-explanatory. The ones worth knowing about, grouped by the question they answer.

### Which devices disagree

Two radiators in the living room, one set to 21° and the other to 23°: the group shows the average as its target temperature, and nothing about that number reveals that the devices have drifted apart. `member_divergence` lists exactly that — per setting, which device is on which value:

```yaml
member_divergence:
  temperature:
    climate.living_left: 21.0
    climate.living_right: 23.0
```

When everything agrees, it is empty. Two details make it trustworthy:

*   **Isolated and offline devices are left out.** An isolated device is meant to differ — counting it would report a disagreement for as long as the isolation lasts.
*   **Member offsets are accounted for.** With offsets configured, the comparison happens on the logical setting while the listed values stay the real ones on the devices. Two thermostats at +1 and −1 therefore count as agreeing — that difference is what you asked for.

Around it, the group lists its devices:

*   **`member_entities`** — all member devices, always present. With **Expose Member List** turned on, the same list also appears as `entity_id`, which lets the more-info dialog show the members.
*   **`member_offsets`** — the per-device temperature offsets you configured, only those other than 0. It explains why a device runs on a different setpoint than the group. Absent when there are none.
*   **`current_hvac_modes`** — the modes of the devices the group currently counts, without isolated and offline ones.

### Why the group isn't doing what you expect

*   **`blocking_sources`** — present whenever something is holding the group back, listing what: `window`, `presence`, `switch`. While one of these is listed, the group doesn't push changes to its devices. Absent when nothing blocks.
*   **`blocking_reason`** — of everything listed there, the one currently in charge, and since when (`source` and `since`): the Main Switch outranks a window, a window outranks Presence Control. After a Home Assistant restart the time counts from the restart. Absent when nothing blocks.
*   **`main_switch_entity_id`** — the group's Main Switch, so a dashboard or automation can find it without guessing its name.
*   **`main_switch_action`** — what the Main Switch does while it is off: `off`, `temperature` or `release`. Present together with `main_switch_entity_id`.
*   **`isolated_members`** — devices an isolation rule currently excludes. They keep their own state and are left out of the group's readings.
*   **`oob_members`** — devices whose own temperature range the group target lies outside of.
*   **`master_entity_id`** — which device is currently set as the group's Master Entity. Present only when one is configured.
*   **`master_fallback_active`** — the configured master entity is unavailable and the group is aggregating without it.
*   **`unavailable_sensors`** — the sensors the group cannot read: missing, unknown or unavailable. Absent when all of them can be read.

### What the group intends, and where it came from

*   **`target_state`** — the settings the group is holding for its devices. This is what a window closing (with **Full Target**) or an isolation ending restores to, and it survives restarts.
*   **`last_source`, `last_entity`, `last_changed`** — what last changed the target state: a schedule, a direct command, a device under Mirror sync — and when.
*   **`last_active_hvac_mode`** — the last non-`off` mode. Used to wake devices when a boost starts on a group that is off.
*   **`active_member_count` / `total_member_count`** — how many devices are actually running, out of how many are configured.
*   **`group_offset`** — the current **Group Offset**, always present, also at 0. The devices run on the group's setpoint plus this offset.
*   **`offset_entity_id`** — the Group Offset slider entity, so a dashboard can find it. Present when the slider exists.

### What is currently in effect

*   **`enabled_features`** — which features are configured at all (`window`, `presence`, `schedule`, `sync`, `isolation`, `range_template`, `calibration`, `master`), so a dashboard can tell "off" from "not set up".
*   **`effective_sync_mode` / `effective_sync_attributes`** — the sync settings in force *right now*, including a schedule slot's or preset's temporary override — not necessarily what the settings page shows.
*   **`config_overrides`** — the meta-keys a slot or preset currently applies.
*   **`active_schedule_entity` / `active_schedule_bypass_entity`** — the schedule or calendar and the bypass calendar the group is following right now.
*   **`schedule_entity_overridden` / `schedule_bypass_entity_overridden`** — present while a service call has replaced the configured schedule or bypass entity.
*   **`active_schedule_layer`** — where the current slot comes from: `main`, `bypass`, `fallback` or `none`.
*   **`schedule_fallback_payload_active`** — the fallback applies because the schedule has no active slot.
*   **`schedule_fallback_payload`** — the fallback state, when it was set via service. Absent while the one from the group's settings applies.
*   **`active_schedule_slot_title`** — the title of the running calendar event, when a calendar drives the schedule.
*   **`active_virtual_preset`** — the group preset in effect, if any.
*   **`runtime_group_presets`** — the group presets set via service, with their values. Absent when there are none.
*   **`boost_temperature` / `boost_until`** — setpoint and end time of a running boost.
*   **`schedule_hold_until`** — when a manual change stops holding and the schedule takes over again. Absent when nothing is holding.
*   **`schedule_hold_duration`** — the manual hold duration in minutes, when it was set via service. Absent while the duration from the group's settings applies.

## Configuration Options

What each option does and its default. How the features work is explained in the sections linked here.

### Members & Group Behavior

| Option | Description |
|--------|-------------|
| **Climate Devices** | The members of the group. |
| **Master Entity** | *(Optional)* The member that leads the group. See [Master Entity](#master-entity). |
| **HVAC Mode Strategy** | Which mode the group shows when its devices differ, see below. |
| **Feature Strategy** | Which features the group offers, see below. |
| **Out-of-Bounds Action** | *(Union only)* What happens when a target temperature is outside a device's range, see below. |
| **Unsupported HVAC Mode Action** | *(Union only)* What happens to devices that do not support the chosen mode, see below. |

### HVAC Mode Strategy

| Strategy | Behavior |
|----------|----------|
| **Normal (Default)** | The group shows the most common mode, and `off` only when all devices are off. |
| **Off Priority** | The group shows `off` as soon as *any* device is off. |
| **Auto** | The group shows a new mode only once all devices have followed: `off` once all are off, any other mode once none is off any more. Useful for automations that wait for a command to reach every device. |

### Feature Strategy

| Strategy | Behavior |
|----------|----------|
| **Intersection (Default)** | The group offers only what *all* devices support, for example fan modes. Its temperature range is the one all devices have in common. |
| **Union** | The group offers everything that *any* device supports. Its temperature range runs from the lowest to the highest value of all devices. |

### Out-of-Bounds Action *(Union only)*

| Action | Behavior |
|--------|----------|
| **Turn Off (Default)** | The device is turned off, and on again once the target is back in its range. |
| **Clamp to Limit** | The device is set to the nearest temperature it supports. |

### Unsupported HVAC Mode Action *(Union only)*

| Action | Behavior |
|--------|----------|
| **Ignore (Default)** | The device stays in its current mode. Exception: while the group is on Auto, heaters without their own Auto mode run in Heat and follow the group's temperature. |
| **Turn Off** | The device is turned off, for example an AC while the group heats. |

### Temperature & Humidity Settings

How it works: [External Sensors](#external-sensors) and [Device Calibration](#device-calibration).

| Option | Description |
|--------|-------------|
| **Target Temperature** / **Current Temperature** (and the same for humidity) | How the values of the devices are combined: **Mean** (default), **Median**, **Minimum** or **Maximum**. |
| **Target Temperature Precision** / **Target Humidity Precision** | Rounds the target value the group shows to half or whole numbers. The values sent to the devices stay as they are. Default: no rounding. |
| **Use Master Target Temperature** / **Use Master Target Humidity** | *(Requires Master Entity)* The group shows the master's target value instead of the combined one, as long as the master is available. This only affects the display. |
| **Minimum Temperature when Off** | When the group turns a device off, it also sets it to its own minimum temperature. For TRVs that do not close their valve fully when off. For devices without an off mode, see [Off Template](#off-template). |
| **External Temperature Sensors** / **External Humidity Sensors** | One or more sensors whose readings the group uses instead of those of its members. |
| **Write External Temp to Entities** / **Write External Humidity to Entities** | The number entities of the devices that receive the sensor value. |
| **Calibration Mode** | **Absolute** (default), **Offset** or **Scaled**. |
| **Inverted Offset Targets** | *(Offset mode only)* Devices that report a lower temperature when the offset is raised. Save the devices under **Write External Temp to Entities** first, then they appear in this list. |
| **Calibration Heartbeat** | Sends the calibration value again every so many minutes. Default: 0 (off). |
| **Ignore Off Members** | Sends no calibration values to devices that are off. This saves battery. |
| **Exclude Off Members from Temperature** | Leaves devices that are off out of the current and the target temperature, so that a cold radiator does not pull the average down. |

### Sync Mode

How it works: [Sync Modes](#advanced-sync-modes).

| Option | Description |
|--------|-------------|
| **Sync Mode** | What happens when a device is changed directly: **Disabled** (default), **Mirror**, **Lock**, **Mirror/Lock**, **Master/Lock** *(requires Master Entity)* or **Adopt Only**. |
| **Sync Attributes** | The attributes the mode distinguishes by, such as HVAC mode or temperature. Default: all. |
| **Respect Member Off State (Sync)** | The Sync Mode leaves devices that are switched off alone. See [Respect Member Off State](#respect-member-off-state). |

### Window Control

How it works: [Window Control](#window-control).

| Option | Description |
|--------|-------------|
| **Window Control Mode** | **Disabled** (default) or **Enabled**. |
| **Adopt Manual Changes** | Adopts changes made directly on a device while windows are open. Disabled by default. |
| **Window Open Action** | **Turn Off** (default) or **Set Temperature**. |
| **Window Open Temperature** | The temperature for **Set Temperature**. |
| **Restore When Window Closes** | What closing the window sends: **Full Target** (default) or **Only the Changed Setting**. |
| **Room Window Sensor** | *(Optional)* The sensor for a fast reaction: a binary sensor, an `input_boolean` or a cover. A cover counts as open unless it is fully closed. If a sensor is unavailable, its last known state applies. |
| **Zone Window Sensor** | *(Optional)* The sensor for a slow reaction, such as one for the whole floor. It must include the room sensor when both are used. |
| **Room Open Delay** / **Zone Open Delay** | How long a window must be open before the group reacts. Default: 15 seconds / 5 minutes. |
| **Close Delay** | How long the windows must be closed before the group restores the devices. Default: 30 seconds. |

### Presence Control

How it works: [Presence Control](#presence-control).

| Option | Description |
|--------|-------------|
| **Presence Control Mode** | **Disabled** (default) or **Enabled**. |
| **Presence Trigger** | One or more entities that report presence. `off`, `not_home` and `away` count as absent, everything else as present, including an unavailable sensor. |
| **Presence Zone** | *(Optional)* A person or device tracker only counts as present in one of these zones. |
| **Away Action** | **Turn Off** (default), **Away Offset**, **Away Temperature (Fixed)**, **Away Temperature (Limit)** or **Away Preset**. |
| **Away Temperature Offset** | The offset for **Away Offset**, e.g. `−2.0°C`. |
| **Away Temperature** | The temperature or the limit for the two **Away Temperature** actions. |
| **Away Preset** | The preset for **Away Preset**. |
| **Away Delay** / **Return Delay** | How long everyone must be away or someone must be back before the group reacts. Default: 0 seconds. |
| **Respect Member Off State (Presence)** | Leaves devices that are switched off alone: **Disabled** (default), **When going away**, **When returning**, or **When going away and returning**. See [Respect Member Off State](#respect-member-off-state). |

### Schedule Automation

How it works: [Schedule Automation](#schedule-automation).

| Option | Description |
|--------|-------------|
| **Main Schedule / Calendar Entity** | The `schedule.*` or `calendar.*` entity that controls the group. |
| **Fallback State for Inactive Main Schedule / Calendar (YAML)** | *(Optional)* What applies outside the active slots, see [Inactive Schedule Fallback](#inactive-schedule-fallback). |
| **Bypass Schedule / Calendar Entity** | *(Optional)* A second schedule or calendar that overrides the main schedule while one of its slots is active. |
| **Retain Changes Made via Service (Schedule)** | Keeps values set via service across a restart. See [Values Set via Service](#values-set-via-service). |
| **Respect Member Off State (Schedule)** | The schedule leaves devices that are switched off alone. See [Respect Member Off State](#respect-member-off-state). |
| **Manual Hold Duration** | How long a manual change to the group holds before the schedule takes over again. Default: 0 (until the next slot). |

### Group Presets

How it works: [Group Presets](#group-presets).

| Option | Description |
|--------|-------------|
| **Group Presets (YAML)** | Your presets, each name with the values it sets. |
| **Retain Changes Made via Service (Presets)** | Keeps presets set via service across a restart. See [Values Set via Service](#values-set-via-service). |

### Member Offsets

How it works: [Member Offsets](#member-offsets).

| Option | Description |
|--------|-------------|
| **Member Offsets** (one field per member) | How much warmer or cooler this device runs than the group's target, up to ±20°C in steps of 0.5°C. |
| **Correct member offset** | The group shows its temperature without the offsets. Enabled by default. |

### Member Isolation

How it works: [Member Isolation](#member-isolation).

| Option | Description |
|--------|-------------|
| **Number of Rules** | 1 to 4 rules. Save after a change to show or hide the sections of the rules. |
| **Entities to Isolate** | The members this rule isolates. With **Member Off**, empty means all members. |
| **Trigger Type** | **Disabled** (default), **Binary Sensor**, **HVAC Mode** or **Member Off**. |
| **Isolation Sensor** | The sensor for **Binary Sensor**. |
| **HVAC Mode Trigger** | The group modes for **HVAC Mode**. |
| **Activate Delay** / **Restore Delay** | How long the trigger must be active or over before the rule reacts. Default: 0 seconds. |
| **Isolation Action** | What the device gets when it is isolated: **Set HVAC mode** (default) or **Set preset mode**. |
| **HVAC Mode** | The mode for **Set HVAC mode**. Default: `off`. |
| **Preset Mode** | The preset for **Set preset mode**. A device that does not support it is turned off instead. |

### Member Template

How it works: [Range Template](#range-template) and [Off Template](#off-template).

| Option | Description |
|--------|-------------|
| **Enable Range Template** | The group offers Heat/Cool for devices that only take a single target temperature. |
| **Deadband Action** | What a device gets while its temperature is between the two target temperatures: **None** (default), **Turn Off** or **Fan Only**. |
| **Heating Devices** / **Cooling Devices** | *(Optional)* Restricts listed devices to heating or cooling; devices in both lists or in neither do whatever they can. |
| **Conditional Heat/Cool** | The group offers Heat/Cool only while at least one reachable member can heat and one can cool. |
| **Dehumidify in Deadband** | Lowers the humidity while the temperature is in the deadband. |
| **Humidity Action** | How devices dehumidify: **Dry** (default) or **Fan Only**. |
| **Humidity Hysteresis** | How wide the band around the target humidity is in which nothing is switched. Default: 3%. |
| **Deactivation Delay** | How long the Humidity Action keeps running after the humidity has dropped far enough. Default: 0 seconds. |
| **Enable Off Template** | Heaters without an off mode are set to their minimum temperature instead of being turned off. |

### Advanced Settings

| Option | Description |
|--------|-------------|
| **Main Switch Action** | What the devices get while the Main Switch is off: **Turn Off** (default), **Set Temperature** or **Release Devices**. See [Main Switch](#main-switch). |
| **Main Switch Temperature** | The temperature for **Set Temperature**, e.g. 6 °C for frost protection. |
| **Debounce Delay** | A short wait before commands are sent, so that moving a slider does not send every value in between. Default: 0.3 seconds. |
| **Retry Attempts** | How often a failed command is sent again. Default: 0 (off). |
| **Retry Delay** | The time between two attempts. Default: 2.5 seconds. |
| **Force Retry** | Always sends commands to all members, even if they already report the target state. For devices that do not report their state reliably, such as AC units controlled by infrared. |
| **Member Command Delay** | A pause between the commands to the individual members. Helps when addressing all devices at once overloads your network or bridge, for example with IR blasters and some Zigbee coordinators. Default: 0 seconds (off). |
| **Optimistic UI Grace Period** | How long the group shows the value you set while slow devices have not confirmed it yet. Default: 3 seconds. |
| **Expose Smart Sensors** | Creates a temperature and a humidity sensor with the group's values, for example for history graphs. |
| **Expose Member List** | Adds the member list as `entity_id`, so that Home Assistant's more-info dialog shows the members and templates can use `expand()`. |
| **Expose Configuration Sensor** | Creates a diagnostic sensor with the group's settings, see [Backup & Migration](#backup--migration). |

The switch **Expand all sections by default** opens all sections of the options dialog right away.

---

## Services

In addition to standard Home Assistant climate services, the integration provides the following services. All of them except `climate_group_helper.apply_config` require **Advanced Features** to be enabled on the target group.

### Values Set via Service

The main schedule, the bypass schedule, the fallback state, the manual hold duration and the group presets can be set in the group's settings or via service. The same rules apply to all of them:

*   **The value set via service takes priority.** The settings stay as they are, and the settings page keeps showing their values. What was set via service is listed in the [group's attributes](#what-is-currently-in-effect).
*   **Calling the service without a value** removes the value set via service, and the one from the settings applies again. The [reset service](#climate_group_helperreset) does the same.
*   **A restart or saving the group's settings** discards the value, unless **Retain Changes Made via Service** is enabled (there is one option for the schedule and one for presets).

For group presets, this applies per preset: the group offers the presets from the settings and those set via service together. If two have the same name, the one set via service applies. Calling the service without presets removes all those set via service.

### `climate_group_helper.boost`

Temporarily set the group to a target temperature for a fixed duration. When the timer expires, the group restores automatically to the active schedule slot (if configured) or its previous target state.

**Service Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `hvac_mode` | No | The mode the boost runs in: `heat`, `cool`, `dry` or `fan_only`. Without it, the boost runs in the group's current mode, or in its last active mode if the group is off. Heat/Cool and Auto have no single target temperature; there the boost runs in `heat`. |
| `temperature` | No* | Absolute target temperature during boost (e.g. `24.0`). |
| `temperature_offset` | No* | Relative offset added to the current target temperature (e.g. `+3.0` or `−2.0`). |
| `duration` | **Yes** | Duration in minutes (minimum 1). |

*\*Give either `temperature` or `temperature_offset`. The offset only works in the group's own mode, and not in Heat/Cool or Auto; use `temperature` there.*

**While the boost runs**

*   **The schedule and the bypass continue in the background.** What they set applies once the boost ends. Even if a slot turns the group off, the devices run on until then.
*   **Changes made directly on a device** are not taken over. When the boost ends, the device gets the group's target again.

**What ends the boost early**

*   **A command to the group**, such as a new temperature.
*   **A block:** a window opens, the last person leaves, or the Main Switch is turned off. During a block, a boost cannot be started either.
*   **Turning a device off**, if the Sync Mode then turns the whole group off: any device with Mirror and Mirror/Lock, only the master with Master/Lock. With **Respect Member Off State (Sync)**, it must also be the last device still running; this then applies to Lock as well. In all other cases, the boost runs on.

**Which devices take part**

With the **Union** feature strategy, only devices that offer the boost's mode take part; with **Intersection**, it is sent like any other group command. If no device can take the boost, the service reports an error and nothing is changed.

**Example (absolute):**
```yaml
service: climate_group_helper.boost
target:
  entity_id: climate.my_group
data:
  temperature: 24.0
  duration: 30
```

**Example (offset):**
```yaml
service: climate_group_helper.boost
target:
  entity_id: climate.my_group
data:
  temperature_offset: 3.0
  duration: 30
```

### `climate_group_helper.set_schedule_entity`

Switch the group to another schedule or calendar. See [Values Set via Service](#values-set-via-service) for how it relates to the group's settings.

**Service Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `schedule_entity` | No | The entity ID of the new schedule or calendar (e.g. `schedule.*` or `calendar.*`). If omitted, the group reverts to its configured default schedule entity. |

Every call applies the current slot right away, also one without an entity — unless a [manual hold](#schedule-automation) is running, which the slot waits for. The active schedule is shown in the status area of the dashboard card.

**Example:**
```yaml
service: climate_group_helper.set_schedule_entity
target:
  entity_id: climate.my_group
data:
  schedule_entity: schedule.guest_mode
```

### `climate_group_helper.reset`

Removes values set via service and temporary changes such as a boost or the group offset. Useful for ending temporary automation states or returning a group to its baseline.

**Service Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `everything` | No | Resets all options below at once. The individual fields are then ignored. |
| `boost` | No | Aborts an active boost override and restores the group target state. |
| `offset` | No | Resets the global group temperature offset to 0.0. |
| `schedule` | No | Reverts the active schedule entity and the manual hold duration to their configured defaults and ends a manual hold, so the current slot applies right away. |
| `bypass` | No | Reverts the active bypass entity to the configured default and unwinds bypass adjustments. |
| `fallback` | No | Reverts the fallback state to the configured default. |
| `presets` | No | Removes all presets set via service. The presets from the settings stay as they are. |

Set at least one option to `true`, or use `everything: true` to reset all of them. A call that selects nothing is rejected.

**Example — Reset everything:**
```yaml
service: climate_group_helper.reset
target:
  entity_id: climate.my_group
data:
  everything: true
```

**Example — Reset only boost and offset:**
```yaml
service: climate_group_helper.reset
target:
  entity_id: climate.my_group
data:
  boost: true
  offset: true
```

### `climate_group_helper.set_schedule_bypass_entity`

Switch the group to another bypass schedule or calendar. See [Values Set via Service](#values-set-via-service) for how it relates to the group's settings.

The bypass schedule acts as a priority layer that overrides the main schedule. While a bypass is active, the group keeps tracking the main schedule in the background; when the bypass ends, the currently valid main state is restored (attributes only the bypass changed fall back to their pre-bypass values).

**Service Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `schedule_bypass_entity` | No | The entity ID of the new bypass schedule or calendar (e.g. `schedule.*` or `calendar.*`). If omitted, the group reverts to its configured default bypass schedule entity.  |

**Example:**
```yaml
service: climate_group_helper.set_schedule_bypass_entity
target:
  entity_id: climate.my_group
data:
  schedule_bypass_entity: calendar.holiday_schedule
```

Every call applies the current slot right away, unless a manual hold is running; a bypass slot that is already active ends the hold. Without an entity and without a bypass schedule in the settings, the group runs without a bypass.

### `climate_group_helper.set_schedule_fallback_payload`

Set the [fallback state](#inactive-schedule-fallback) that applies whenever the schedule is off, for example for seasonal setpoint changes. If the schedule is off at that moment, the new state applies right away, unless a manual hold is running. See [Values Set via Service](#values-set-via-service) for how it relates to the group's settings.

**Service Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `fallback_payload` | No | The new fallback state in the same YAML format as the "Inactive Schedule Fallback" setting (e.g. `temperature: 17.0`, `hvac_mode: heat`). If omitted or empty, the group reverts to its configured fallback state. |

**Example:**
```yaml
service: climate_group_helper.set_schedule_fallback_payload
target:
  entity_id: climate.my_group
data:
  fallback_payload: |
    temperature: 19.0
    hvac_mode: heat
```

### `climate_group_helper.set_schedule_hold_duration`

Change the **Manual Hold** duration. See [Values Set via Service](#values-set-via-service) for how it relates to the group's settings.

**Service Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `duration` | No | Hold duration in minutes, `0` to `480`. `0` turns the hold off, even if the group's settings name a duration. If omitted, the group returns to the duration from its settings. |

A running hold keeps its end time: a new duration applies from the next manual change. Only `0` ends a running hold right away, and the current slot takes over.

**Example:**
```yaml
service: climate_group_helper.set_schedule_hold_duration
target:
  entity_id: climate.my_group
data:
  duration: 120
```

### `climate_group_helper.set_group_preset`

Create, change, or remove [group presets](#group-presets). A call changes only the presets it names; every other preset stays as it is. See [Values Set via Service](#values-set-via-service) for how it relates to the group's settings.

If you change the preset that is currently selected on the group, its new values are applied immediately. Changing any other preset only changes its definition.

**Service Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `payload` | No | The presets to set, in the same YAML format as in the group's settings (e.g. `guest:` with `temperature: 21.5`). An empty preset or `null` removes that one preset, an omitted or empty `payload` removes all presets set via service. Presets from the settings are never removed. |

**Example — Add or update presets:**
```yaml
service: climate_group_helper.set_group_preset
target:
  entity_id: climate.my_group
data:
  payload: |
    evening:
      temperature: 22.0
      hvac_mode: heat
    guest:
      temperature: 21.5
```

**Example — Remove a specific preset:**
```yaml
service: climate_group_helper.set_group_preset
target:
  entity_id: climate.my_group
data:
  payload:
    guest: null
```

### `climate_group_helper.apply_config`

Apply a portable JSON configuration to a group. This is useful for copying logic settings between groups or restoring a backup from a configuration sensor.

**Afterwards, open the group's settings and save once.** The service checks single values only; whether the combination makes sense is checked by the settings dialog, which points out anything that needs fixing.

A value the group cannot use, such as one from an older version, is skipped: the setting keeps its current value, everything else is applied, and an error message lists what was skipped.

**Service Fields:**

| Field | Required | Description |
|-------|----------|-------------|
| `settings` | **Yes** | A JSON object containing the configuration. Source: `settings_json` attribute from a Configuration Sensor. |
| `include_member_list` | No | If `true`, overwrites the member list, the master entity, the per-device heat/cool role assignment, and the member lists of the isolation rules. Defaults to `false`. |
| `include_entity_selectors` | No | If `true`, overwrites linked sensors, the calibration target entities, per-member offsets, and isolation sensors. Defaults to `false`. |

By default, only logic settings (Sync Modes, Window Control, Schedules, etc.) are transferred. Set the two inclusion flags to `true` if you also want to copy the member list, the linked sensors, and the isolation rules with their member lists and sensors. The group name is always preserved.

> [!IMPORTANT]
> **Reload Behavior:** Calling this service triggers a full reload of the group entity. All active, non-persisted timers (e.g., Boost, Window delays) will be reset immediately. This is the same behavior as when making changes through the UI.

## Backup & Migration

The integration provides built-in ways to snapshot, restore, and clone your logic settings.

*   **Configuration Sensor:** Enable **Expose Configuration Sensor** (Advanced Settings) to create a diagnostic `sensor` entity. Its `settings_json` attribute contains a portable snapshot of all logic settings.
*   **Diagnostics Download:** Click **Download diagnostics** directly in the **Device info** panel (or via the integration's ⋮ menu).

**Example — Copy settings from one group to another:**
1. Enable the configuration sensor on the **source** group.
2. Call the `apply_config` service on the **target** group:

```yaml
service: climate_group_helper.apply_config
target:
  entity_id: climate.bedroom_group
data:
  settings: "{{ state_attr('sensor.living_room_group_configuration', 'settings_json') }}"
  include_member_list: false
  include_entity_selectors: false
```

3. Open the **target** group's settings and save once.

## Troubleshooting

### Issues after updating?
If you experience strange behavior after an update (e.g. settings not saving), first try restarting Home Assistant. If that does not help, re-creating the group usually resolves any remaining migration-related problems. Save its settings first, see [Backup & Migration](#backup--migration).

### Debug Logging

#### Option 1: Via UI (for issues you can reproduce)
1. Go to **Settings** > **Devices & Services** > **Devices**.
2. Search for your **Climate Group** and click it.
3. In the **Device info** panel, click the **Climate Group Helper** link (next to the icon).
4. On the integration page, click the **⋮ menu** (top right) and select **Enable debug logging**.
5. Reproduce the issue, then disable logging. The file will download automatically.
   *(Note: For startup-related issues, restart HA after enabling logging.)*

#### Option 2: Via YAML (for sporadic issues)
Add this to your `configuration.yaml` (requires restart):

```yaml
logger:
  default: info
  logs:
    custom_components.climate_group_helper: debug
```

Debug logging then stays active permanently, across restarts — so when an issue shows up that you can't trigger on purpose, the log already contains the details. Remove the entry again once you're done, as the log grows considerably.

#### Finding and sharing the log
Go to **Settings** > **System** > **Logs**. The page shows a condensed list of errors and warnings by default — debug entries only appear after selecting **Show raw logs** in the **⋮ menu**. The download button next to it saves the log as a file.

Ideally, share the full log file. If you prefer not to share unrelated data, you can strip it down to only the integration's entries:

```bash
grep 'climate_group_helper' home-assistant_*.log > cgh.log
```

## Contributing

Found a bug or have an idea? [Open an issue](https://github.com/bjrnptrsn/climate_group_helper/issues) on GitHub.

## License

MIT License
