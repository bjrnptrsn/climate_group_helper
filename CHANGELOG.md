# Changelog

## 1.22.1 - 2026-12-30

### ✨ Improvements

*   **Adopt Manual Changes**: Now a simple on/off switch — the Sync Mode decides which devices count. Existing settings are migrated automatically.

*   **Applying a Saved Configuration**: Values the group cannot use are now skipped and listed in an error message instead of rejecting the whole configuration.

*   **Clearer Settings and Documentation**: The help texts in the group settings are shorter, and the documentation is easier to follow.

### 🐛 Bug Fixes

*   **Switching to Simple Mode**: The Group Offset and the Main Switch no longer stay behind as unavailable entities.

## 1.22.0 - 2026-12-22

### ✨ Improvements

*   **Commands During a Block Are Kept**: Commands sent to the group while a window is open, nobody is home or the Main Switch is off now take effect once the block ends instead of being discarded.

*   **Adopt Manual Changes**: Now applies only to changes made directly on a device.

*   **Turning On While Away**: Turning a switched-off group back on while nobody is home now switches the devices on to the away setting right away whenever the away action does not turn them off.

*   **Prepared for Home Assistant 2027.1**: The integration is ready for the climate changes in Home Assistant 2027.1.

### 🐛 Bug Fixes

*   **Presence Return Delay**: With multiple presence sensors, the return delay no longer keeps starting over while someone is already home.

*   **Schedule Changes in the Options**: Schedule changes made in the options are no longer undone when saving.

*   **Simple Mode**: Advanced settings and services no longer apply in Simple Mode.

## 1.21.1 - 2026-12-15

### 🐛 Bug Fixes

*   **Smart Sensors after a Restart**: The temperature and humidity sensors now also appear after a restart in which the group's devices load later than the group, or are all switched off.

## 1.21.0 - 2026-11-29

### ✨ Improvements

*   **Away Temperature as a Limit**: The new away action "Away Temperature (Limit)" lowers the heating to the away temperature but keeps a lower target, such as a night setback, as it is, and the existing one is now called "Away Temperature (Fixed)".

*   **Longer Calibration Heartbeat**: The calibration heartbeat can be set to up to 8 hours instead of 2.

*   **Traditional Chinese Reviewed**: The Traditional Chinese translation now uses Taiwanese wording and Home Assistant's own terms.

*   **Frost Preset**: The "frost" preset gets an icon and a translated name.

### 🐛 Bug Fixes

*   **Device Presets**: The group no longer sends its target temperature back to devices running a device preset, and no longer takes their preset temperature as its own, so they stay in their preset.

*   **Temperature Ends a Device Preset**: Setting a temperature on the group ends a running device preset.

*   **Master Preset Pattern**: The master's preset temperature now reaches the devices that don't know the preset.

*   **Relative Boost with Group Offset**: A relative boost now adds to the temperature the group shows, Group Offset included, instead of lowering it.

## 1.20.0 - 2026-11-21

### 🎛️ Dashboard Card

*   **Compact Status**: The status shows what blocks the group or where its target comes from, usually on one line.

*   **Schedule Line**: A line below the status shows when the current slot ends or the next one starts.

*   **Clearer Deviations**: The deviations list unreachable devices and unreadable sensors, show each disputed setting on its own line, and wait a few seconds before showing a new disagreement.

*   **Deviations Badge**: A warning symbol in the status area opens the deviations list.

*   **Visible Pause**: A feature paused by a schedule slot or preset shows a pause sign on its badge.

*   **Badges on One Line**: The feature badges stay on one line; on a narrow card they show only their icons.

*   **Theme Corners**: The buttons follow your theme's card corners.

*   **History and Settings Buttons**: Two new buttons open the group's history and settings; existing cards keep them hidden.

*   **Tidier Card Editor**: The card editor is organised into expandable sections.

*   **Suggested for Groups**: The card picker suggests the card for a group.

*   **Batteries in the Member List**: The member list shows each device's battery level; tapping the battery in the status area opens it.

### ✨ Improvements

*   **Sensor Health for Automations**: The `presence_fallback` attribute is gone; `unavailable_sensors` lists every sensor the group cannot read instead.

*   **New Languages**: The integration and the card are now available in Traditional Chinese, Brazilian Portuguese, Hungarian, Romanian and Greek.

## 1.19.0 - 2026-11-14

### ✨ Improvements

*   **Hideable Name and Menu Button in the Card**: The card editor can hide the card's name and its menu button.

*   **Group Offset in the Card**: The switch below the dial can also show the group offset, which the dial then sets directly.

*   **Choosable Dial Views in the Card**: The card editor chooses which views the dial's switch offers.

*   **Boost in the Card**: A tile starts a boost with the values set in the card editor and ends it with the next tap.

*   **Device Details from the Member List**: Tapping a device in the card's member list opens its details.

*   **Drayton Wiser Preset Icons**: The Wiser presets for boost, advancing the schedule and cancelling overrides now show their own icons.

*   **Active Calendar in the Card**: The card's status area names the active calendar or schedule and marks one set via service.

*   **Refreshed Card Look**: The card has a lighter glass look, and a tile is highlighted when its setting differs from the default.

*   **Card Source and Developer Guide**: The dashboard card's source code and a guide for building your own card against the group's attributes now ship with the integration.

### 🐛 Bug Fixes

*   **Scrolling No Longer Moves the Dial**: On touch screens, swiping across the dial's ring scrolls the page; the value changes only when the handle is dragged.

*   **−/+ Buttons Follow the Dragged Handle**: In range mode, the −/+ buttons now move the bound whose handle was last dragged on the dial.

*   **A Failing Device No Longer Stops the Others**: When one device rejects a command, the other devices still get theirs.

*   **Schedule Switched via Service Shows Right Away**: A schedule or bypass set via service now shows up immediately, not only after the next device update.

*   **Window and Presence Blocks Show Right Away**: An open window or an away state now shows up immediately, even when the group is already off.

*   **Out-of-Range Devices Come Back Reliably**: A device switched off because the target is outside its range now always comes back on once the target fits again.

*   **Group Presets Keep the Group Offset**: Selecting a group preset no longer resets the group offset; like a schedule slot, its temperature is shifted by it.

## 1.18.1 - 2026-11-08

### ✨ Improvements

*   **Main Switch in the Card**: The card can show the group's main switch at the top left.

*   **Reset in the Card**: The card can show a Reset tile; the card editor chooses what it resets.

## 1.18.0 - 2026-11-05

### ✨ Improvements

*   **Choose What a Closing Window Restores**: A new option restores either the group's whole target or only what the Window Open Action changed.

*   **Card Shows Batteries**: The card shows the group's weakest battery and marks devices whose battery is low; the card editor can turn this off.

*   **Status Cell Switch Removed from the Card Editor**: To hide the status cell, untick all its sections; dashboards that already hide it stay as they are.

### 🐛 Bug Fixes

*   **Away Offset Follows a New Target**: While presence keeps the group away, a changed target — including one from a schedule slot or preset — now reaches the devices with the away offset calculated from the new value, not the old one.

## 1.17.0 🎃 2026-10-31

### ✨ Improvements

*   **Ready for Home Assistant 2026.11**: The integration runs on Home Assistant 2026.11 from the day it is released.

*   **Change the Manual Hold Duration at Runtime**: A new service changes how long a manual change holds before the schedule takes over again, without editing the group's settings.

### 🐛 Bug Fixes

*   **Heaters Without Auto Run in Heat**: While the group is on Auto, heaters without their own Auto mode now run in Heat with the group's temperature, also after a window, presence, the main switch or isolation switched them off.

*   **Card Ignores a Tap on the Selected Option**: Tapping the mode, fan, swing or horizontal swing that is already selected no longer ends a running boost or starts the schedule's manual hold.

## 1.16.1 - 2026-10-25

### 🐛 Bug Fixes

*   **Auto Sets the Temperature per Device**: While the group is on Auto, devices without Auto follow the group's temperature, and the others keep their own program.

*   **Switching from Auto to Heat Carries the Target Temperature**: A device that leaves its own Auto schedule for Heat or Cool now receives the group's temperature with the mode change, instead of keeping its schedule's setpoint.

## 1.16.0 - 2026-10-23

### ✨ Improvements

*   **Choose What the Main Switch Does**: Besides turning everything off, the Main Switch can now hold a fixed temperature such as frost protection, or release the devices for manual control without the group stepping in.

*   **Off Template for Heaters without an Off Mode**: Heaters that have no off mode can now be turned off with the group — they are set to heat at their own minimum temperature and count as off while they stand there.

### 🐛 Bug Fixes

*   **Main Switch Off No Longer Wakes the Devices After a Restart**: With the Main Switch off, the schedule no longer briefly turns the devices back on while Home Assistant starts up.

*   **Off Is Only Offered When a Device Can Turn Off**: A group whose devices have no off mode no longer offers Off, which previously did nothing.

*   **Thermostats with a Single Mode Receive Their Temperature Again**: Devices that only offer Heat, such as the Shelly BLU TRV, now get the temperature from presets, schedule slots and window restores instead of nothing at all.

*   **Isolated Devices Are Released After a Restart When Their Trigger Ended**: A device whose isolation sensor switched back while Home Assistant was down no longer stays isolated indefinitely.

*   **Failed Commands Name the Device and the Error**: The warning for a command a device rejected now names the devices, the command and the error, instead of ending empty.

## 1.15.0 - 2026-10-16

### ✨ Improvements

*   **Prepared for Home Assistant 2026.11**: The group's temperatures are ready for the renamed climate attributes in Home Assistant 2026.11.

*   **Calibration for Devices That Work the Opposite Way**: Devices whose offset lowers the reported temperature when raised can now be selected as **Inverted Offset Targets**, so Offset mode calibrates them in the right direction.

### 🐛 Bug Fixes

*   **Temperature and Humidity Sensors Keep Working After the Group Is Renamed**: Renaming the climate group in Home Assistant no longer leaves its temperature and humidity sensors stuck on their last value.

*   **External Temperature Reaches Calibration Targets Showing `unknown`**: Targets such as a thermostat's external temperature input are now written like any other calibration target.

## 1.14.2 - 2026-10-12

### 🐛 Bug Fixes

*   **Range Template Members with an Offset No Longer Skew the Group's Target Range**: A device handled by the Range Template that has a device offset no longer shifts the group's shown upper or lower target bound and is no longer sent the same temperature again on every update.

### ✨ Improvements

*   **Sync Modes Adopt Only What a Device Actually Changed**: In the sync modes that adopt changes made on a device, only the setting the device really changed reaches the group — a value it merely still reports, such as an old temperature next to a fan or preset change, no longer replaces the group's setpoint.

## 1.14.1 - 2026-10-09

### 🐛 Bug Fixes

*   **A Temperature Set on a Switched-Off Device Is No Longer Overwritten**: In the sync modes that adopt changes made on a device, a temperature set while the device is off, or together with switching it on, now becomes the group's setpoint instead of being replaced by the group's old value.

## 1.14.0 - 2026-10-07

### 🐛 Bug Fixes

*   **Boost survives devices' late confirmations**: A member that confirms the boost setpoint only after a few seconds no longer ends the boost or becomes the group's target — the boost runs through and restores the previous state at its end.

*   **A boost that would reach no device is rejected**: If no member can take the boost's mode (no member offers it with a single setpoint), the service reports an error instead of showing an active boost that never reaches a device.

### ✨ Improvements

*   **The boost mode can be chosen**: The boost service now takes an optional `hvac_mode`.

## 1.13.1 - 2026-10-03

### 🐛 Bug Fixes

*   **Turning the Group On Sends the Current Setpoint**: A target temperature, humidity or temperature range that was changed while the group was off now reaches the devices when the group is turned on, instead of them keeping their old value.

*   **Switching a Device On No Longer Changes the Group's Setpoint**: In the sync modes that adopt changes made on a device, switching a device on no longer replaces the group's setpoint with the value the device was merely still carrying.

## 1.13.0 - 2026-09-30

### 🌟 New Features

*   **Heat/Cool Only When Both Are Available**: New option (off by default) that offers Heat/Cool and the temperature range only while at least one reachable device can heat and one can cool, so a group whose cooling device is offline stops offering Heat/Cool until it returns.

### ✨ Improvements

*   **Card Shows the Offsets**: The card's status area now shows an active group offset, and the member list shows each device's own offset, so a device setpoint that differs from the group's is explained.

*   **Card Names the Schedule Layer**: The status area now says whether the target comes from the main schedule, the bypass or the fallback, and a calendar entry's title moves to the line below.

*   **Card Controls Can Be Hidden**: The card editor can now hide the whole dial, or just its −/+ buttons or the temperature/humidity switch.

*   **Member List Shows Where Devices Disagree**: While the devices of a group disagree, the member list shows each device's own settings next to it and highlights those that differ from what the group has set, and the device's dot gets a warning ring.

## 1.12.1 - 2026-09-24

### ✨ Improvements

*   **Card Badges Show What Is Going On**: The schedule and sync badges now light up while the group's target comes from them, a feature paused by a schedule slot or preset is shown greyed out, and the master device is marked in the member list instead of having its own badge.

### 🐛 Bug Fixes

*   **Home Assistant No Longer Hangs on Its Loading Screen**: The card no longer interferes with how Home Assistant registers its own interface, which could leave the frontend stuck while loading since 1.12.0.

*   **Card Shows Presets and Modes Like Home Assistant**: Preset, fan and swing options and the deviation list now use Home Assistant's own names in your language instead of raw values such as "eco" or "none", and the demo mode no longer shows German names in every language.

*   **Dial Shows the Heating Arc in Auto Mode**: For devices that can only heat (or only cool), the card's dial in auto mode now fills up to the setpoint like Home Assistant's own thermostat card instead of filling the whole ring.

*   **Range Template Keeps Every Device on the Current Range**: A device that only heats (or only cools) now follows a changed range instead of keeping its old setpoint and working against the others, and a range set by the schedule now reaches these devices at all.

*   **Resetting the Schedule Ends a Manual Hold**: Resetting the schedule now applies the current slot right away instead of waiting for a running manual hold to expire.

### 🔧 Changes

*   **Range Template Holds Device Setpoints**: A setpoint changed by hand on a device controlled through the Range Template is now set back to the group's range, as a changed mode already was.

## 1.12.0 - 2026-09-23

### 🌟 New Features

*   **Lovelace Card**: The integration now ships a dashboard card for a group — dial, control tiles and a live status area — that is added like any other card and needs no extra resource or separate repository; this is its first version, so feedback is welcome.

### ⚠️ Breaking Changes

*   **Schedule Key `presence: away` Removed**: Use `presence_mode: away` instead — schedules and calendar events still carrying `presence` no longer pin the away block and are reported as an unknown key.

## 1.11.1 - 2026-09-19

### 🐛 Bug Fixes

*   **Presence Control Clears the Away Preset on Return**: Coming home now removes the away preset again and restores the group's own preset state, instead of leaving the away preset in place.
*   **Group Presets Can Be Switched Off Again**: A group preset you defined can now be deselected through the "None" entry in the preset list.

## 1.11.0 - 2026-09-17

### 🌟 New Features

*   **Manual Hold for Schedule Automation**: A manual change now holds for a configurable duration before the schedule takes back over with the then-current slot, instead of the schedule always taking over at the next slot change.

### 🐛 Bug Fixes

*   **Closing a Window No Longer Briefly Turns On Heating While Main Switch Is Off**: Closing a window or returning home while the group's main switch is turned off no longer briefly turns on the heating before restoring the off state.

## 1.10.0 - 2026-09-11

### 🌟 New Features

*   **Respect Member Off State (Presence)**: A new setting keeps devices you switched off yourself from being turned back on when everyone leaves, when you return, or both.

*   **Member Command Delay**: The reintroduced setting adds a pause between commands to each individual device instead of sending them all at once, helping when simultaneous control overloads an IR blaster or Zigbee bridge.

### 🐛 Bug Fixes

*   **Group Presets Now Selectable as Presence Away Preset**: Presets you defined for the group itself now show up in the Presence Control away-preset dropdown, instead of only your devices' own presets.

*   **Window Control Now Wins After a Reload**: With a window already open, saving the group settings or restarting Home Assistant could turn the heaters back on and leave them on — the window setting is now applied before anything is sent to the devices.

### 🔧 Changes

*   **Sync Mode "Follow" Renamed to "Adopt Only"**: The name now says what the mode does — the group only adopts the change from the device, and nothing is sent to the other devices.

*   **Master Entity Limited to Group Members**: Selecting a Master Entity now offers only existing members of the group, requiring a device to be added to the group before it can be designated as the master.

> ⚠️ **If you may want to go back to 1.9.0, switch away from "Adopt Only" first.** A group left on this mode will not load on the older version. Every other group is unaffected.

## 1.9.0 - 2026-09-05

### 🎂 Happy 1 Year Anniversary, Climate Group Helper!

Released exactly a year after 0.1.0. Thank you for a great first year!

### 🌟 New Features

*   **New Sync Mode "Follow"**: Turning a single device up or down at the device itself now updates the group to match, without that change being passed on to the other members.

*   **Dehumidification in Deadband for Range Template**: When enabled, the group automatically switches devices to dehumidification or fan circulation while room temperature is within the target range if humidity exceeds the target humidity.

### 🐛 Bug Fixes

*   **Debounce Now Uses a Queue — No Changes Lost**: A change arriving while an earlier one is still being sent to a slow device could previously be dropped entirely. Debounce now queues every change and sends them in order, so nothing is lost — whether it’s setting both temperature and mode at the same time or two changes made in quick succession.

*   **Restore Member List in More-Info Dialog**: Re-added the option to display member devices directly in Home Assistant's More-Info dialog.

### 🔧 Changes

*   **Range Template mode selection**: Selecting Heat/Cool now takes effect with the Deadband Action set to "None", instead of falling back to the previous mode.

*   **Staggered Call Delay Removed**: The staggered call delay option has been removed as outgoing commands are handled sequentially and reliably without artificial delays.

## 1.8.0 - 2026-09-01

### 🌟 New Features

*   **Pause Features for a Schedule Slot or a Preset**: A schedule slot, calendar event, or group preset can now suspend individual features for its duration — Window Control, Presence Control, Calibration, and individual member isolation rules or all of them at once.

*   **See Which Members Disagree**: Whenever the group's devices are set differently from one another — one radiator at 19°, another at 21° — the group lists the disagreeing devices and their values in its state attributes, ready to show on a dashboard or act on in an automation.

### 🔧 Fixes

*   **Commands No Longer Dropped When a New One Arrives While an Older One Is Still Sending**: Commands sent to group members are no longer silently lost when a new change arrives while a previous one is still being sent out (e.g. to a slow device). On busy networks this may take slightly longer, but every command now reliably reaches its target.

### 🔧 Changes

*   **Debounce Delay Now Defaults to 0.3 Seconds for New Groups**: Newly created groups wait a moment before sending, so rapid changes are combined into a single command instead of several — existing groups keep their values.

> ⚠️ **The schedule key `presence: away` is being retired.** It keeps working for now, but `presence_mode: away` replaces it and does the same thing — switch your schedules and calendar entries over when convenient. A slot carrying both uses `presence_mode`.

## 1.7.0 - 2026-08-25

> 🎛️ **Group Presets.** Define custom presets with target temperatures and modes that apply to all members at once — configured statically or updated dynamically at runtime via service — see `EXAMPLES.md` for ready-to-use automations.

### 🌟 New Features

*   **Group Presets**: Define your own named presets for the group (e.g. `eco`, `guest`, `ventilate`), each applying a set of temperature and mode settings to all members at once without touching unlisted values.

*   **Set Group Preset Service**: A new service lets you create, update, or remove group presets at runtime (e.g. from automations or scripts) without opening the group settings — updating the preset that is currently selected applies its new values right away.

*   **Retain Changes Made via Service (Presets)**: A new setting decides whether presets created or changed via service survive a restart — off by default, so they stay temporary unless you say otherwise.

*   **Reset Service**: A new service lets you reset temporary overrides and runtime states (boost, temperature offset, schedule, bypass, fallback, or presets) back to their configured defaults all at once or individually.

### ⚠️ Breaking Changes

*   **Schedule Entity Reset**: Calling the schedule-entity service without an entity now only reverts the active schedule back to the configured default instead of also ending an active boost and clearing the temperature offset.

### 🔧 Fixes

*   **Isolated Devices Released After a Reload**: Devices isolated by an isolation rule are now automatically included again after a reload if that rule has since been removed or disabled — previously they could stay excluded indefinitely with no way back.

## 1.6.0 - 2026-08-20

> ⚡ **Schedule Automation, simplified.** The schedule now only takes effect on slot changes — it no longer reverts your manual changes in between, and the cyclic resync is gone. That made three settings unnecessary: **Manual Override Duration**, **Sticky Manual Override** and **Resync Interval**. If you had them configured, there is nothing to do: your schedules keep working, with less to set up and less that can surprise you.

> ⚠️ **Going back to 1.5.0 is not possible after this update.** Your groups will not load on the older version. Create a backup before updating if you want to keep that option open — otherwise the only way back is to set the groups up again.

### 🌟 New Features

*   **Inactive Schedule Fallback**: Configure an optional fallback state in YAML (e.g. night setback or complete turn off) that automatically applies whenever the schedule is off or no calendar event is active.

*   **Set Schedule Fallback Payload Service**: A new service lets you change or clear the inactive-schedule fallback state at runtime (e.g. for seasonal setpoint changes) without editing the group's settings.

### ✨ Improvements

*   **One Setting for All Schedule Changes Made via Service**: "Retain Changes Made via Service (Schedule)" (formerly "Retain Schedule Override") now decides for the base schedule, the bypass entity and the fallback state alike whether a change made via service survives a restart — previously each behaved differently.

### 🔧 Fixes

*   **Temperature Sliders in Fahrenheit Systems**: The window and away temperature sliders in the group settings now show your system's temperature unit instead of always claiming Celsius.

*   **A Group Can No Longer Contain Itself**: If the group's own entity was picked as one of its members, it is now dropped with a warning instead of quietly feeding its own readings back into itself. Other groups remain valid members.

*   **Isolated Members No Longer Shrink the Group's Options**: Modes, presets, fan and swing options and the temperature range now stay available while a member is isolated — previously the only device offering an option could take it away with it, in one case making the mode that would end the isolation impossible to select.

*   **Preset Restored Correctly When Isolation Rules Overlap**: If two isolation rules covered the same device, the preset it had beforehand could be lost and the device was left on the preset an isolation rule had set — it is now restored whichever rule ends last.

## 1.5.0 - 2026-08-13

### 🌟 New Features

*   **Finnish & Turkish Translations**: Added full translations for Finnish (`fi`) and Turkish (`tr`), bringing the total to 17 supported languages.

*   **Range Template — Heat/Cool Role Assignment**: You can now restrict individual members to heating only or cooling only within a Range Template group — useful when a device can technically do both, but should only handle one for efficiency reasons. Members left unassigned keep working automatically based on what they support.

### ✨ Improvements

*   **Member Isolation — Preset Restored on Return**: When an isolation rule's pre-action sets a preset, the device's preset from before isolation is now restored automatically once isolation ends.

*   **Presence Delays**: Raised the slider maximum for Away Delay and Return Delay from 5 to 60 minutes, allowing longer presence-detection debounce times.

## 1.4.4 - 2026-07-10

### ✨ Improvements

*   **Schedule Meta-Key `presence`**: New meta-key `presence: away` that applies the configured Presence Action for the duration of a slot.

### 🔧 Fixes

*   **Main Switch Sync**: Toggling the group off via the `turn_off` schedule meta-key now immediately flips the Main Switch entity to `off` in the UI too, instead of it appearing stuck `on` until an unrelated state update.

*   **Override Snapshot/Restore**: Improved snapshot and restore behavior for overrides (boost) and the bypass layer — ending an override now restores the currently valid schedule state instead of a stale snapshot.

*   **Boost vs. Schedule**: A schedule slot change no longer overwrites the temperature of an active boost. The new slot is applied once the boost expires.

*   **Presence Zones**: Fixed two bugs — zone restrictions failed to match some `person` entities, and `binary_sensor`/`input_boolean` presence sensors could be wrongly treated as "away" when zones were configured.

## 1.4.3 - 2026-07-03

### 🔧 Fixes

*   **Presence Control**: Fixed an issue where an unrelated sensor update could cancel an active return-delay timer.

*   **State restore after restart**: The group's intended target state is now correctly preserved across restarts.

## 1.4.2 - 2026-06-26

### ✨ Improvements

*   **Range Template — Deadband Action "None"**: New default option. When the room temperature is within the target band, no command is sent — the device keeps its last mode and regulates itself. `Turn Off` and `Fan Only` remain available for devices that require an explicit command.

## 1.4.1 - 2026-06-19

### ✨ Improvements

*   **Member Isolation — Configurable Isolation Action**: Each isolation rule can now send a custom command when a member is isolated — either a specific HVAC mode (default: `off`) or a preset mode. Useful for devices that require a defined standby state instead of a true off.

## 1.4.0 - 2026-06-16

### 🌟 New Features

*   **Multiple Member Isolation Rules**: A group can now define up to 4 independent isolation rules instead of just one — e.g. isolating the AC when the group switches to `heat`, and the radiator when it switches to `cool`.

### ✨ Improvements

*   **Force Retry**: New option in Advanced Settings that disables the diff check before sending commands. When enabled, commands are always sent to all capable members regardless of their current reported state.

*   **Range Template**: Improved reliability — the group's HVAC mode display is now more stable, and heating/cooling switchover works correctly regardless of the configured Sync Mode.

## 1.3.0 - 2026-06-07

> [!WARNING]
> Requires Home Assistant 2026.3 or later. Replaces the withdrawn 1.2.1 release.

### ✨ Improvements

*   **Humidity Step**: The group now aggregates the `target_humidity_step` attribute from its members (using the maximum step across all members) and exposes it correctly to Home Assistant.

*   **Preset Mode Translations**: Added translations for common preset modes (`away`, `sleep`, `economy`, `building_protection`, etc.) across all supported languages. The group entity now displays these presets with the same labels as member devices.

*   **Range Template — Automatic Member Detection**: The Range Template section in the config flow is now a simple toggle instead of a manual multi-select. When enabled, all members without native `heat_cool` support are covered automatically — no manual selection needed. Existing configs are migrated automatically.

### 🔧 Fixes

*   **Range Template — Capability Awareness**: Members that only support `heat` no longer receive `cool` commands (and vice versa) when the Range Template is active. The deadband action is used as fallback instead.

## 1.2.0 - 2026-05-24

### 🌟 New Features

*   **Ignore OFF Members for Temperature**: New option to exclude members that are currently `off` from the group's temperature display. Useful when switched-off devices report unrealistic setpoints (e.g. 5 °C frost protection) that drag down the group's average.

*   **Range Template** (Member Template Pattern): Groups of single-setpoint thermostats can now act as native `heat_cool` range entities. The group exposes `target_temp_low` and `target_temp_high` setpoints; outgoing range commands are translated per-member into physical `heat` / `cool` / deadband (`off` or `fan_only`) actions based on the member's current temperature. Configured per group via a new advanced-mode section.

### 🔧 Fixes

*   **Member Isolation**: Fixed two edge cases — isolated members could prevent Last Man Standing from firing, and a member reconnecting in `off` state was not correctly picked up by the Member Off trigger.

*   **Schedule Meta-Key `turn_off` is now an explicit two-state trigger**: `true` = off, `false` = restore. A slot without `turn_off` has no effect.

## 1.1.0 - 2026-05-13

### 🌟 New Features

*   **Configurable UI Grace Period**: The optimistic UI grace period is now configurable and extended to all target state attributes — temperature, humidity, fan mode, preset mode, and swing modes, in addition to HVAC mode. Prevents dashboard flicker while slow devices catch up after a command.

### 🔧 Fixes

*   **Presence Zone Matching**: Zone IDs are now correctly matched when using zone restrictions.

*   **Presence Away State**: `device_tracker` sensors reporting `away` are now correctly treated as absent, in addition to `not_home`.

*   **Calibration Heartbeat**: The periodic heartbeat now also re-syncs humidity calibration, not just temperature.

*   **Calibration with Member Isolation**: Isolated members no longer receive calibration writes.

## 1.0.0 - 2026-05-09

**First stable release!** Based on 0.28.1 — no new features, no breaking changes.

After several months of active development and real-world usage, the integration has proven reliable and feature-complete enough to graduate to a stable 1.0 release.

## 0.28.1 - 2026-05-02

### ✨ Improvements

*   **Icons**: Extended icon coverage for `preset_mode`, `fan_mode`, and `swing_mode` to include common values from popular climate integrations (`frost_guard`, `antifrost`, `vacation`, `holiday`, `schedule`, `turbo` and more).

### 🔧 Fixes

*   **Schedule Bypass**: Fixed a bug where switching the bypass entity via `set_schedule_bypass_entity` did not take effect immediately — subsequent slot changes still used the previous bypass entity.

*   **Temperature Offsets**: Fixed a bug where the **Group Offset** had no effect when a **Member Offset** was also configured — only one of the two was applied.

*   **Mirror Mode on Reconnect**: Fixed a bug where Mirror mode adopted the restored hardware state of a reconnecting device as a deliberate change, potentially overwriting the group's target temperature.

*   **Member Isolation on Sensor Glitch**: Fixed a bug where a member briefly going offline could incorrectly release itself from **Member Off** isolation.

*   **Window Sensor on Glitch**: Fixed a bug where a window sensor briefly going offline was treated as "closed", potentially triggering a premature restore.

*   **Last Man Standing with Offline Devices**: Fixed a bug where an offline member was counted as still active, preventing **Last Man Standing** from firing when the last reachable device was turned off.

*   **Apply Config — Entity Selectors not transferred**: Fixed a bug where sensors, window sensors, and schedule entity fields were missing from the exported config even when **Include Entity Selectors** was enabled.

## 0.28.0 - 2026-04-28

### 🌟 New Features

*   **Calendar Support for Schedules**: Schedule entities now accept both `schedule.*` and `calendar.*` entities.

*   **Schedule Bypass Layer**: A second `schedule.*` or `calendar.*` entity can be configured as a priority layer on top of your base schedule. When a bypass slot is active, its attributes override the base schedule. A new `set_schedule_bypass_entity` service lets you switch the bypass entity at runtime.

### 🔧 Fixes

*   **Member Isolation**: Fixed several edge cases with the **Member Off** trigger (e.g., "Last Man Standing" and wakeup blind spot).

*   **Window Control**: Fixed a bug where opening a window could incorrectly set the group target to `off` in certain configurations.

*   **Wakeup Prevention**: Fixed two scenarios where devices received commands they should not have — unsupported mode members in Union groups, and temperature setpoints in `auto`/`heat_cool` mode.

*   **Smart Sensors**: Temperature and humidity sensors are now always available, even before the group has reported its first state.

*   **Calibration Flood Prevention**: Fixed several edge cases where rapid sensor changes or startup could trigger unnecessary or duplicate calibration writes.

## 0.27.0 - 2026-04-24

### 🌟 New Features

*   **Combined Mirror/Lock Sync Mode**: A powerful new hybrid mode that combines the flexibility of **Mirror** (adopting manual changes for specific attributes) with the strictness of **Lock** (reverting changes for everything else).

*   **Unsupported HVAC Action**: New option for the **Union** strategy. Choose whether to **Ignore** or **Turn Off** members that don't support the requested HVAC mode.

*   **Schedule Meta-Keys**: Added `sync_attributes` support to temporarily override synchronized attributes per schedule slot.

*   **Window Control**: Native support for **Cover entities** as window sensors.

*   **Backup & Migration**: New diagnostic **Configuration Sensor** and `apply_config` service for easy backup, restore, and cloning of group settings.

### ✨ Improvements

*   **Documentation**: Comprehensive revision of the `README.md` to improve clarity and structure.

## 0.26.0 - 2026-04-21

> 🎉 **A big one!** Lots of new ground covered in this release — please check the README to get the most out of it. Everything has been tested thoroughly, but with this much happening at once, stay attentive after updating and open an issue if anything feels off!

### 🌟 New Features

*   **Group Offset**: A new `number` entity (slider −5.0°C to +5.0°C, step 0.5°C) is created alongside each Climate Group Helper. Use it to shift all member temperatures globally — without touching your schedule, target settings, or Boost temperature. The offset is automatically reset when a temperature is set directly on the group, and survives Home Assistant restarts.

*   **Schedule Meta-Keys**: Schedule slots can now contain special keys that control the group itself — not just its members. Three keys are supported:
    *   `turn_off` — activates the Main Switch block for the duration of the slot (members are turned off and all commands blocked). On the next slot, the block is lifted and members are restored automatically.
    *   `sync_mode` — temporarily overrides the configured Sync Mode for the slot. Useful for "quiet hours" slots that should not react to manual changes.
    *   `group_offset` — sets the Group Offset slider for the slot. If you move the slider manually while the slot is active, your value wins and the slot-end reset is skipped.

    Meta-keys can be combined freely with climate attributes or used alone (e.g. a slot that only sets `turn_off: true` with no temperature).

*   **Advanced Features Mode**: A new top-level toggle separates the integration into **Simple** and **Advanced** tiers.
    *   **Simple Mode (default for new groups)**: Only Core Capabilities are shown. The configuration UI hides all advanced sections (Sync, Window Control, Presence, Schedule, Isolation, Calibration). No advanced handlers are initialized at runtime, keeping the integration lean.
    *   **Advanced Features**: Restores the full feature set. Toggle it in the group's General Settings — all your existing configuration is preserved and put into hibernation when you switch back to Simple Mode.
    *   **Existing groups are unaffected**: Groups upgraded from earlier versions keep **Advanced Features** active automatically.

*   **Presence Control — Multi-Sensor & Zone Support**: The Presence Control feature now accepts multiple sensors of any type (`binary_sensor`, `input_boolean`, `device_tracker`, `person`). The group is considered occupied as soon as **any** sensor reports presence. An optional **Zone** list lets you restrict presence detection to specific HA zones — ensuring a person is only counted as present when they are actually at a relevant location (e.g. 'Home'), preventing false triggers from someone who is in another zone.

*   **Staggered Service Calls**: A new **Staggered Call Delay** option (0–2s, step 0.1s) splits outgoing commands per member device and sends them sequentially with a configurable delay between each. This prevents radio flooding in large Zigbee/Matter networks. The same delay also applies to calibration writes, replacing the former fixed 0.5s calibration delay.

### ✨ Improvements

*   **Correct member offset**: When enabled (default), the group's displayed temperature reflects the logical setpoint rather than the hardware-adjusted member average. Example: group target 20°C, member offset +3°C → member receives 23°C, but the group still displays 20°C. Disable to show the raw average instead.

## 0.25.0 - 2026-04-17

### 🌟 New Features

*   **Presence Control**: Manage climate settings based on room presence. Select a presence trigger (binary sensor or device tracker), configure an away and a return delay, and choose the fallback action:
    *   **Turn Off** — members are turned off while absence is detected (default).
    *   **Away Offset** — target temperature is reduced by a configurable offset (e.g. −2°C). The offset is applied relative to the group's *current target temperature*. If a schedule is active, it automatically tracks schedule changes during absence.
    *   **Away Temperature** — members are set to a fixed absolute temperature.
    *   **Away Preset** — a preset mode is sent to members that support it.

    When presence is detected again, members are immediately restored to the group's target state. Window Control and the Main Switch always take priority — if either is active while someone is away, Presence Control defers to them.

### 🔧 Fixes

*   **Calibration**: Rapid temperature fluctuations no longer trigger a burst of simultaneous calibration writes. Updates are now batched and sent one at a time, reducing unnecessary radio traffic and preventing overwhelmed devices.

## 0.24.1 - 2026-04-16

### 🔧 Fixes

*   **Boost + Schedule Reset**: Calling `set_schedule_entity` with no arguments now also aborts any active Boost — previously `active_override` and `active_override_end` remained visible in the attributes even after the group had already returned to the schedule temperature.

*   **Override Enforcement**: When the Main Switch is off and a member turns on manually, it is immediately forced back off. When both a window block and the Main Switch are active simultaneously, the Main Switch takes precedence.

## 0.24.0 - 2026-04-15

### 🌟 New Features

*   **Main Switch**: A dedicated `switch` entity is now created alongside each Climate Group Helper. Turning it off immediately turns all members off and blocks any further commands — useful for heating-free periods, extended absences, or driving the group from external conditions via automation. Turning it back on restores all members to the current target state.

*   **Override End Time**: A new `active_override_end` attribute exposes the exact expiry time (ISO timestamp) of any active override (Boost or schedule override). Use it in your dashboard to display how long a boost has left.

### 🔧 Fixes

*   **Override Enforcement**: When a blocking source (e.g. window) is active and a member deviates, the configured override action (off or window temperature) is now reliably re-applied to the deviating member.

## 0.23.1 - 2026-04-13

### 🔧 Fixes

*   **Config Flow**: Clearing an optional entity (Schedule Entity, Room Sensor, Zone Sensor) now correctly removes the value — previously the old value was silently retained.

## 0.23.0 - 2026-04-11

### 🌟 New Features

*   **Boost**: A new `climate_group_helper.boost` service temporarily sets the group to a target temperature for a fixed duration. When the time is up, the group automatically returns to the active schedule slot — or, if no schedule is configured, to the state it was in before the boost started.

### 🔧 Fixes

*   **Master Lock — Unavailable Master**: When the Master entity becomes unavailable in `MASTER_LOCK` mode, sync enforcement is now automatically paused and the group falls back to aggregating the remaining members. Enforcement resumes as soon as the Master comes back. A new `master_fallback_active` attribute reflects this state.

*   **Schedule**: Slot transitions now send only the attributes defined in the active slot to member devices. Previously, the full group state was forwarded, which could cause unintended side effects on certain devices (e.g. an implicit mode change triggered by a temperature command).

## 0.22.1 - 2026-04-08

### ✨ Improvements

*   **Schedule Reset via Service**: Calling `set_schedule_entity` with no arguments now always resets to the configured schedule and immediately applies the current slot — even if the same entity was already active. This also cancels any running override timer, making it a reliable "return to schedule" command for automations.

*   **Active Schedule always visible**: The `active_schedule_entity` attribute is now always shown when a schedule entity is configured.

*   **Schedule Override Status**: A new `schedule_override_active` attribute appears while a manual override is active.

## 0.22.0 - 2026-04-06

### ✨ New Features

*   **Member Isolation — Member Off Trigger**: A group member is now automatically isolated when it turns off manually (e.g. via the physical device or a local automation). While isolated, it is excluded from all group commands and calculations. As soon as it turns back on, isolation is released and the group's target state is restored.

### ⚙️ Configuration Changes

*   **"Respect Member Off State" split into two independent options**: You can now configure this separately for **Sync/Lock enforcement** and **Schedule automation**. Previously, a single toggle controlled both.

### 🔧 Fixes

*   **State Restore on Startup**: Fixed a crash (`ValueError`) that could occur after an ungraceful shutdown if a member reported `unavailable` or `unknown` as its HVAC mode when Home Assistant restarted.

## 0.21.1 - 2026-04-03

### 🔧 Fixes

*   **Offline Device Resilience**: Fixed several edge cases where offline devices (`unavailable` / `unknown`) could bypass capability checks due to stale attribute caches, receive unnecessary calibration updates (Battery Saver), or trigger incorrect partial-sync logic. Service calls are now securely prevented from reaching unreachable members.

## 0.21.0 - 2026-04-02

### ✨ New Features

*   **Member Offsets**: Define an individual temperature offset (±20°C, 0.5°C steps) per group member to permanently balance temperature differences between rooms.

### 🔧 Fixes

*   **Out-of-Bounds Sync Lockout**: Members were permanently excluded from sync/schedule updates even after the target temperature moved back into their valid range.
*   **Min Temp Off**: Each device now receives its own minimum temperature when the group turns off, rather than the group's aggregated minimum.

## 0.20.4 - 2026-03-24

### 🔧 Fixes

*   **Calibration**: Calculated values are now clamped to the target entity's `min`/`max` range to prevent out-of-range errors. Especially relevant for Offset mode, where large temperature differences can exceed a device's hardware limits. A warning is logged when clamping occurs.

## 0.20.3 - 2026-03-14

### ✨ New Features

*   **Member Isolation — HVAC Mode Trigger**: Isolation can now optionally be triggered by the group's HVAC mode. When the group's target mode matches one of the configured trigger modes (e.g. `cool`), the isolated members are turned off and excluded from all group calculations. They are automatically restored when the mode changes away from the trigger set.

### 🔧 Fixes

*   **Sensor Selectors**: The **Isolation Sensor**, **Room Sensor**, and **Zone Sensor** fields now also accept `input_boolean` entities in addition to `binary_sensor`. This allows automations or manual helpers to be used directly as triggers without an additional template sensor.

## 0.20.2 - 2026-03-13

### 🔧 Fixes

*   **Setpoint Restoration**: Fixed an issue where thermostats would stay at the low "Frost Protection" temperature (e.g. 5°C) after turning the group back on. The target temperature is now correctly restored immediately upon activation.
*   **Startup Leak Prevention**: Sealed the initial synchronization block to strictly prevent unintended member updates during Home Assistant startup.
*   **State Restoration Hardening**: Improved the "Last Active HVAC Mode" memory to ensure the group correctly remembers its previous mode even if restarted while `off`.

## 0.20.1 - 2026-03-12

### 🔧 Fixes

*   **Member Isolation**: Fixed a crash (`TypeError: unhashable type: 'list'`) that occurred when controlling a group with Member Isolation configured.

## 0.20.0 - 2026-03-11

### 🌟 New Features

*   **Member Isolation**: Isolate specific group members when a binary sensor (e.g. a curtain sensor) is active. After an optional delay, isolated members are turned `off` and excluded from all group calculations. They are automatically restored (after an optional restore delay) when the sensor deactivates. Configure via the new **Member Isolation** section in the options flow.

*   **Union Temperature Limits**: The **Union** feature strategy now exposes the full temperature range across all members (widest min/max). When a target temperature falls outside a member's supported range, the new **Out-of-Bounds Action** determines what happens: **Off** (default) turns the member off, **Clamp** sets it to its nearest supported limit. Members are automatically restored when the temperature moves back into range.

## 0.19.5 - 2026-03-03

### ✨ New Features

*   **Schedule Persistence**: The active schedule entity set via the `set_schedule_entity` service can now optionally survive Home Assistant restarts. Enable the new **"Retain Schedule Override"** option in the Schedule section to persist the active schedule across restarts. When disabled (default), the group reverts to the configured default schedule on restart.

## 0.19.4 - 2026-02-25

### 🔧 Fixes

*   **Window Control**: Turning the group `OFF` (e.g. via dashboard or automation) is now always possible while a window is open, even if the "Adopt Manual Changes" option is disabled.
*   **Target Temperature**: Fixed an issue where minor, hardware-related temperature fluctuations on some thermostats could trigger unnecessary synchronization loops.
*   **Schedule**: Fixed a bug where a temporary user override could be prematurely cancelled under certain configurations.

## 0.19.3 - 2026-02-23

### 🎨 UI & UX Changes

*   **UI Menu Sections**: Reorganized the configuration menu into collapsible sections for better clarity.
*   **Expand Sections Option**: Option to expand all menu sections by default.

## 0.19.2 - 2026-02-21

### 🔧 Fixes

*   **Service Call Filtering**: Improved handling of groups with mixed hardware (e.g. ACs and simple TRVs).
    *   Commands for Presets, Fan, or Swing modes are now strictly filtered to only target members that support the specific feature and value. This resolves potential errors in Home Assistant logs when using the `Union` feature strategy.

## 0.19.1 - 2026-02-20

### ✨ New Features

*   **Calibration Battery Saver**: The group can now automatically pause calibration updates for member devices that are currently turned off. This reduces unnecessary radio traffic and conserves the battery life of sleeping devices (especially during the summer months when heating is off).
*   **Translations**: Added Slovak (`sk`) translation support.

### 🔧 Fixes

*   **UI Responsiveness & Flicker**: Resolved UI bouncing issues when rapidly clicking buttons. This was achieved through a two-layered defense:
    *   A new 3-second optimistic "Grace Period" instantly reflects your changes on the dashboard while integrations catch up.
    *   A robust safety mechanism that actively detects and aborts older, delayed commands in the background so they don't overwrite your newest inputs.
*   **Window Control Bypass**: Fix to ensure that open windows correctly block all manual changes except for explicit `OFF` commands.

### 🎨 UI Changes

*   **Config Flow Update**: Merged the "Timings" and "Other Settings" menus into a single **"Advanced Settings"** step.

## 0.19.0 - 2026-02-18

### 🌟 New Features

*   **Master Entity & Sync Logic**:
    *   **Master Entity Support**: Designate a single member as the **Leader**. The group follows this device's target state instead of calculating averages.
    *   **New Sync Mode `MASTER_LOCK`**: Changes on the Master are mirrored to the group, while changes on other members are reverted (Lock).

*   **Window Control**:
    *   **Adopt Manual Changes**: New option to adopt manual temperature changes made while a window is open.
    *   **Window Action "Set Temperature"**: Optionally set a specific temperature instead of turning `OFF` when a window opens.

*   **Dynamic Scheduling**:
    *   **Service `set_schedule_entity`**: Switch the active schedule entity at runtime via service call (e.g. for presence-based updates or vacation modes).

### 🚀 Optimizations

*   **Optimized Calibration**: Optimized logic with smart filtering, strict tolerance, and heartbeat to reduce Zigbee traffic.

*   **State Attributes**: By default, only essential attributes are exposed. Use the new `expose_config` option if you want to see all settings for debugging.

## 0.18.2 - 2026-02-05

### 🔧 Device Compatibility Fixes
*   **Min Temp Off Option**: Fixed compatibility with devices that ignore temperature updates when off.
*   **Window Control**: Fixed state restoration for devices that do not report `off` (e.g. Danfoss Ally).

## 0.18.1 - 2026-02-04

### ✨ Improvements
*   **Window Control Visibility**: New `blocking_reason` state attribute shows `window_open` when window control is active.
*   **Config Flow Validation**: Prevents setting calibration targets without external sensors.
*   **Cleaner UI**: Shortened descriptions steps for better readability.

## 0.18.0 - 2026-01-31

### 🚀 Scheduler & Timers
*   **Resync Interval:** Periodically enforce the scheduled state to fix drifting devices.
*   **Override Duration:** Manual changes are temporary. The group automatically returns to the schedule after a configured duration (e.g. 60 min).
*   **Sticky Override:** Manual changes persist until the override expires, ignoring background schedule updates.

### 🌡️ Advanced Calibration
*   **New Modes:** Added `Offset` and `Scaled` (x100) support for better TRV compatibility.
*   **Heartbeat:** Periodically re-syncs calibration values to prevent timeouts (e.g. Aqara/Sonoff).

## 0.17.0 - 2026-01-23

### ✨ New Feature

*   **Better TRV Support**: New option to send the minimum temperature (e.g. 5°C) when turning the group off. This ensures valves (like Aqara) close completely.

### 🛡️ Improvements

*   **Stability and Reliability**: Comprehensive internal redesign to make integration more reliable and easier to maintain.
*   **Conflict Prevention**: Logic overhaul to prevent conflicts between Schedules, Window Control, and User Commands.
*   **Startup State**: Restored values are now correctly displayed immediately after a restart.

## 0.16.1 - 2026-01-19

### 🔧 Robustness & Sync Stability (Major Fixes)
This patch release focuses on fixing race conditions and sync-loops.

- **Sender Wins Strategy:** Now correctly identifies the "Origin" entity for every command to prevent passive members from overwriting the group state with old data.
- **Dirty Echo Protection:** Strictly ignores values from members that don't match the valid order, preventing feedback loops.
- **Split-Brain Fix:** Fixed an edge case where Side Effects (like a thermostat acting on its own logic) broke the enforcement loop.

### ✨ New Features
- **Partial Sync:**
  - **Ignore Off Members**: Allows turning off individual rooms without the Group forcing them back on.
  - **Last Man Standing:** If you turn off the *last* active room, the Group switch to off.

## 0.16.0 - 2026-01-16

### 🚀 New Features
- **Schedule Helper Integration**: Native support for Home Assistant `schedule` entities. Automate your climate group's temperature and mode directly via a schedule helper.

- **Window Control (Redesigned)**: Simplified and more robust logic. Opening a window now directly forces members off while maintaining the group's target state. Closing the window instantly restores the group's intended state.

- **Source-Aware State Management**: The group now distinguishes between changes from users, schedules, window control and sync mode to prevent conflicts and loops.

### 🧹 Improvements
- **Simplified Configuration**: Removed complex "Restore Source" and "Window Snapshot" options in favor of a "just works" standard behavior.

- **Robustness**: Significantly improved stability in complex scenarios (rapid changes, sync conflicts).

- **Migration**: Automatic migration to Config Version 6 ensures your settings are always valid and up-to-date.

> [!IMPORTANT]
> Please check your configuration after update, as some advanced options were removed/consolidated.

## 0.15.0 - 2026-01-14

> **✨ Window Control:** Automatically turn off heating when windows open and restore it when they close!

### 🚀 Major Features

*   **Window Control**: The group can now monitor window sensors and automatically shut down heating when windows are opened.
    *   **Dual Sensor Support**: Configure a "Room" sensor (fast reaction, 15s default) and/or a "Zone" sensor (slow reaction, 5min default).
    *   **Configurable Delays**: Set custom delays for window open and close events to avoid flickering.
    *   **State Restoration**: When all windows close, the group restores the previous state from a snapshot. You can configure which attributes to restore.
    *   **Default HVAC Mode**: Configure a fallback HVAC mode for restoration after restart (when no snapshot exists).
    *   **User Blocking**: Prevents manual heating activation while windows are open.

*   **Window Control + Sync Mode Stability**: Context-based echo suppression ensures that Window Control and Sync Mode (Lock/Mirror) work together without conflicts.

### 📝 Configuration

*   **New Steps**: Two new configuration steps in the options menu:
    *   **Window Control**: Configure sensors, delays, and enable/disable the feature.
    *   **Window Control Snapshot**: Select which attributes to restore and set a default HVAC mode.

## 0.14.0 - 2026-01-12

> **⚠️ Major Architecture Update:** This release introduces a fundamental upgrade to the internal "Target State" engine. While the interface remains the same, the brain of the integration is now significantly more robust.

### ♻️ Core Refactoring

*   **Improved Stability**: Completely rewritten how the group tracks its desired state. It now uses a strict "Single Source of Truth" model, which effectively eliminates "ghost" synchronization bugs where the group and devices could drift apart silently.
*   **Robust Synchronization**: The logic for filtering attributes (Selective Sync) has been restructured to be much more robust.

### 🔧 Fixes

*   **Reliability**: Improved handling of rapid-fire command updates to prevent conflicts and race conditions.
*   **Selective Sync**: Fixed an issue where attributes excluded from synchronization might still be enforced in rare "Cold Start" scenarios.
*   **Migration Safe-Mode**: The configuration migration now performs a "Soft Reset" to automatically clean up any legacy data from older versions, ensuring a fresh start for the new engine.

## 0.13.3 - 2026-01-03

### 🔧 Fixes

*   **Sync Mode: Robust Echo Detection (Bounceback Fix)**: Implemented a new history-based mechanism to reliably detect when a device reports back a state change that was originated by the group itself. This solves the "bounceback" loop where the group would mistake its own command echo for a manual user intervention and revert it back.
*   **Sync Stability (Race Conditions)**: The new logic uses a history buffer to correctly identify echoes even if they arrive out of order or interleaved with other events.
*   **Configuration Migration**: Automatically removes deprecated `target_temp_high` and `target_temp_low` attributes from existing configurations to prevent issues in the options menu.

## 0.13.2 - 2026-01-03

### 🔧 Fixes

*   **Sync Mode: Robust Echo Detection (Bounceback Fix)**: Implemented a new history-based mechanism to reliably detect when a device reports back a state change that was originated by the group itself. This solves the "bounceback" loop where the group would mistake its own command echo for a manual user intervention and revert it back.
*   **Sync Stability (Race Conditions)**: The new logic uses a history buffer to correctly identify echoes even if they arrive out of order or interleaved with other events.

## 0.13.1 - 2026-01-01

### 🔧 Fixes

*   **Debounce Logic**: Fixed an issue where new changes occurring during the configured debounce delay did not correctly restart the waiting time. Now, the delay resets with each change, ensuring only the final value is applied after the full debounce time.
*   **Debounce Limit**: Increased the maximum configurable `Debounce Delay` from 3s to 10s to support devices that require longer settling times.

## 0.13.0 - 2025-12-29

### ✨ Configuration 2.0

*   **Menu-Based Configuration**: The overwhelming list of settings is gone! The configuration is now organized into logical categories: **Members**, **Temperature**, **Humidity**, **Timings**, **Sync Mode** and **Other Settings**.

### 🚀 Major Features

*   **Calibration Sync (Write Targets)**: A powerful new feature! The group can now write the calculated external sensor value back to specific number entities (e.g. `number.thermostat_external_input`). This keeps your physical devices aware of the *real* room temperature measured by your external sensors.
*   **Multi-Sensor Support**: Select multiple external sensors for both Temperature and Humidity. The group will calculate the average of all valid sensors to get the perfect room reading.
*   **Selective Attribute Sync**: Power users can now choose *exactly* which attributes should be synchronized in Lock/Mirror modes. Want to sync Temperature but let users set the Fan Mode individually on each device? Now you can.
*   **Split Temperature & Humidity Settings**: You can now configure averaging (Mean, Median, Min, Max) and rounding options separately for Temperature and Humidity.

### ⚡ Improvements & Fixes

*   **Sync-after-Debounce**: Synchronization actions are now strictly subject to the centralized `Debounce Delay`. The group intelligently waits for the system (and your fingers) to settle before enforcing states, preventing network flapping and Zigbee congestion.
*   **Smarter Sync Logic**: The Sync Mode (Lock/Mirror) is now smarter about "User Intent". It prioritizes what you *wanted* to set (Target) over what the group calculated, solving conflicts where the group might have fought against your command.
*   **Simplified Setup**: The initial setup screen now asks only for the Name and Members to get you started quickly. Advanced settings are available via "Configure" after creation.
*   **Unified Timings**: The separate `Sync Retry` and `Sync Delay` settings have been removed. The synchronization logic now uses the robust global `Retry Attempts`, `Retry Delay` and `Debounce` settings, simplifying configuration.

### ⚠️ Breaking Changes

*   **Configuration Migration (v4)**: Your settings will be automatically migrated.
    *   Global averaging/rounding settings are copied to both Temperature and Humidity options.
    *   Legacy sync timing options are removed.
    *   **Note:** Downgrading to previous versions is not supported without restoring a backup.

## 0.12.0 - 2025-12-11

### ✨ Features

*   **External Control Detection**: Introduced the `external_controlled` attribute. This boolean attribute helps automations distinguish between two types of updates:
    *   `true`: The group was updated because a member device was physically changed (Mirror Mode propagation).
    *   `false`: The group was controlled directly by the user (e.g. via Dashboard).
*   **Integration Icons**: Added official integration icons, improving visual consistency within Home Assistant.

### 🔧 Fixes

*   **Improved HomeKit Compatibility**: Enhanced HomeKit integration by implementing `RestoreEntity`. This ensures that `hvac_modes`, `fan_modes`, `preset_modes`, and `supported_features` are restored on startup, preventing issues where HomeKit accessories might incorrectly display limited functionalities (e.g. only "Off" mode).

### 🔀 Changes

*   **Internal Cleanup & Streamlining**: Several outdated or unused internal attributes were removed, and the overall attribute exposure logic was refactored for better clarity and maintainability.

## 0.11.1 - 2025-12-01

### 🔧 Improvements & Refactoring

*   **Sync Mode Optimization**: Refactored the synchronization logic to use a streamlined "Snapshot-on-Demand" strategy. This significantly reduces code complexity and technical debt while maintaining the established reliability of `Lock` and `Mirror` modes.
*   **Clean Shutdown**: Enhanced task management to explicitly cancel background processes when the component stops. This ensures a clean exit and resolves potential "task was destroyed but it is pending" warnings in Home Assistant logs.
*   **Internal Cleanup**: General refactoring of service call handling to improve maintainability.

## 0.11.0 - 2025-11-29

### ⚠️ Important Changes

*   **Refined Retry Logic & Migration**: The configuration for retrying failed commands has been updated.
    *   **Renamed**: "Repeat" is now "Retry" (`Retry Attempts`, `Retry Delay`) to better reflect its purpose.
    *   **Logic Change**: Previously, a value of `2` meant 2 cycles "Execute once + Repeat once". Now, `Retry Attempts: 2` means "Execute once + Retry twice if failed". A value of `0` means "Execute once, no retries".
    *   **Auto-Migration**: Your existing configuration will be automatically migrated. Old "Repeat" values will be decremented by 1 (e.g. old `2` -> new `1`) to preserve the original behavior.

### ✨ Features

*   **Active Sync Enforcement**: The `Lock` and `Mirror` sync modes are now more robust. The group actively monitors member devices and fights deviations for a configured number of attempts (`Sync Retry Attempts`). If a device stubbornly refuses to change (e.g. due to a physical lock or connection loss), the group will eventually "capitulate" and accept the new state to prevent infinite loops and log spam.

*   **Sync Retry Configuration**: You can now specifically configure how many times the group should try to enforce synchronization before giving up (`Sync Retry Attempts`).

*   **Localization**: Updated all translations to reflect the new "Retry" terminology and added descriptions for the new sync settings.

### 🔧 Fixes

*   **Internal Change Handling**: Fixed a bug in `Lock` and `Mirror` modes where user-initiated changes to the group were sometimes mistakenly fought by the sync logic. The group now intelligently waits for members to synchronize before enforcing the new state.

## 0.10.0 - 2025-11-26

> **⚠️ NOTE:** This release involves a comprehensive refactoring of the core logic to implement the new "Sync Mode" features. While extensive testing has been conducted, there might be edge cases or bugs in real-world usage. Please report any issues on GitHub.

### ✨ Features

*   **Advanced Sync Modes**: You can now choose how the group interacts with its members:
    *   **Standard**: The classic behavior. The group aggregates state but doesn't actively interfere with members.
    *   **Lock**: Enforces the group's state. If a member is changed externally (e.g. manually), the group immediately reverts it.
    *   **Mirror**: Adapts to members. If a member is changed externally, the group adopts that change and propagates it to all other members.

*   **Configurable Sync Delay**: A new `Sync Delay` option (0-30s) helps prevent "fighting" between the group and devices. It adds a pause before the group corrects a deviation, giving devices time to settle.

*   **Infinite Loop Prevention**: A safety mechanism detects if a device is permanently refusing commands (e.g. due to connection loss) and stops the group from retrying endlessly to prevent network flooding.

*   **Localization**: Added and updated translations for all supported languages (Czech, Danish, German, Spanish, French, Italian, Dutch, Polish, Portuguese, Swedish, Ukrainian, Chinese).

## 0.9.0 - 2025-11-12

### ✨ Features

*   **Reliable Service Calls (Debounce and Retry)**: Introduced a new mechanism to make controlling your climate devices more robust and reliable.
    *   **Debounce**: Prevents overwhelming your devices with rapid commands. When you make quick changes in the UI, the integration now waits for a brief, configurable moment for the changes to stop before sending the final command.
    *   **Intelligent Retry**: Ensures commands are received by your climate device. If the device doesn't update its state after a command is sent, the integration will automatically retry sending it a configurable number of times. This is "intelligent" because it stops retrying as soon as it confirms the state has changed, saving unnecessary network traffic.
    *   **Configuration**: These features can be fine-tuned via the group's options with three new settings: `Debounce Delay`, `Retry Attempts`, and `Retry Delay`.

## 0.8.1 - 2025-10-18

### 🔧 Improvement

*   **Improve HVAC *Action* Logic**: The logic for determining the group's `hvac_action` has been improved to be more robust and predictable. It now follows a clear 4-tier priority system:
    1.  **Active**: The most common active state (`heating`, `cooling`, etc), but not idle or off.
    2.  **Idle**: If no members are active, but at least one is idle.
    3.  **Off**: If no members are active or idle, but at least one is off.
    4.  **None**: As a fallback.

## 0.8.0 - 2025-10-15

### ✨ Features

*   **Expose Attributes as Sensors**: You can now enable a new option to create separate `sensor` entities for the group's aggregated temperature and humidity.
    *   This is especially useful for history tracking and for using these values in automations, even when an external temperature sensor is configured for the group.

### 🔧 Improvement

*   **Consistent UI Order**: The various modes (fan, preset, swing) for the group entity are now sorted alphabetically, providing a more predictable user interface.

## 0.7.3 - 2025-10-09

### 🔧 Fixes

*   Initialize entity with default `min/max_temp` and
     `min/max_humidity` values to prevent a race condition at startup.

## 0.7.2 - 2025-10-08

### 🔧 Fixes

*   Fix a bug where preset modes, fan modes, and swing modes could be wiped out by the HVAC mode sorting logic.

## 0.7.1 - 2025-10-06

### 🔧 Fixes

*   Fix a variable assignment issue in the options flow to prevent potential errors during configuration.
*   Correctly sort HVAC modes to ensure consistent order.

## 0.7.0 - 2025-10-02

### ✨ Features

*   **Split Averaging Methods**: The single temperature averaging option has been split into two separate settings, providing more granular control over how the group calculates its values:
    *   **Averaging for Current Values**: Determines how the group's *current* temperature and humidity are calculated from its members.
    *   **Averaging for Target Values**: Independently determines how the group's *target* temperature and humidity are calculated.

*   Configuration for existing users is automatically migrated to the new settings.

## 0.6.1 - 2025-09-24

### 🔧 Fixes
*   Improved reliability of service calls

*   `climate.set_temperature` now targets precisely the entities that should receive a command, which is essential for groups with mixed capabilities. Calls are separated by:
    * `temperature`
    * `target_temp_high` / `target_temp_low`
    * `hvac_mode`


## 0.6.0 - 2025-09-22

### ✨ Features

*   **External Temperature Sensor**: It is now possible to select an external temperature sensor to override the group's current temperature. The sensor can be added or removed at any time via the group's options.

*   **Feature Grouping Strategy**: A new option has been added to control how features (like fan modes, swing modes, presets) are combined from member devices. You can now choose between:
    *   `Intersection`: Only features supported by *all* devices are exposed.
    *   `Union`: All features supported by *any* device are exposed. Service calls are now intelligently routed only to the members that support the specific command.

## 0.5.1 - 2025-09-12

### 🔧 Fixes

*   Correctly determine climate group sync status.

### 🔀 Changes

*   Renamed the `current_member_hvac_modes` attribute to `current_hvac_modes` for consistency.

## 0.5.0 - 2025-09-09

### ✨ Features

*   **New HVAC Mode Strategy**: Replaces the "Prioritize 'Off' Mode" toggle with a new selector to provide more control over the group's HVAC mode. This is designed to make automations more reliable. The available strategies are:
    *   **Normal (Default):** The group's mode is the most frequent mode among its active members.
    *   **Off Priority:** The group's mode will be `off` if any member is `off`. This matches the behavior of the old "Prioritize 'Off' Mode" setting.
    *   **Auto:** A smart strategy that uses 'Off Priority' logic when an active mode (e.g. `heat`) is targeted and 'Normal' logic when `off` is targeted.

*   Configuration for existing users is automatically migrated to the new setting.

### 🔧 Fixes

*   Corrected a bug in the calculation for the "most common" HVAC mode and HVAC action

*   Repaired syntax errors in some translations.

## 0.4.0 - 2025-09-08

*   Add new state attributes to provide more insights into the group's state:
    *   `group_in_sync`: Indicates if all member entities are in sync with the target HVAC mode.
    *   `current_member_hvac_modes`: A list of current HVAC modes of the member entities.
    *   `target_hvac_mode`: The last HVAC mode that was requested for the group entity.

## 0.3.0 - 2025-09-07

### ✨ Features

*   Add option to prioritize 'Off' HVAC Mode.

## 0.2.0 - 2025-09-06

### ✨ Features

*   Add option to expose member entities as a state attribute.

*   Add translations for German, Spanish, French, Italian, Dutch, Polish, Portuguese, Ukrainian and simplified Chinese.

## 0.1.0 - 2025-09-05

Initial Release of the Climate Group Helper for Home Assistant.

This integration allows you to group multiple climate entities into a single, controllable entity.
It's designed to simplify climate control across multiple rooms or devices by synchronizing HVAC modes and target temperatures. The integration is fully configurable through the Home Assistant UI.

### ✨ Features

*   Group Climate Entities: Combine any number of climate entities into one group.

*   Synchronized Control: Change the HVAC mode and target temperature for all devices in the group simultaneously.

*   Aggregated Temperature: The group's current temperature is calculated as an average of the member temperatures.

*   Flexible Averaging: Choose between Mean, Median, Minimum, or Maximum for temperature averaging.

*   Temperature Rounding: Configure temperature precision to Exact, Half Degree (0.5°), or Whole Numbers (1°).

*   UI Configuration: Fully configured via the "Helpers" menu in Home Assistant. No YAML required.

*   Dynamic Updates: Modify group members and options without restarting Home Assistant.