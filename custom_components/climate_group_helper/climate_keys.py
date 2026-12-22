"""Keys of the climate platform: state attributes, action fields and action names.

From Home Assistant 2027.1 the `ATTR_*` and `SERVICE_*` constants of the climate
platform are deprecated (removed in 2028.2), and every import of one from a custom
integration logs a warning. Their replacements, the `ClimateService*` and
`ClimateEntity*Attribute` enums, exist only from Home Assistant 2026.11 on. So every
module takes these keys from here, never from `homeassistant.components.climate`.

Plain strings rather than the enums: they are the same values on every Home Assistant
version, and the integration uses most keys in both roles — it reads a member's state
attribute and sends it as the action field of the same name, where the enums are split
by role. `ATTR_TEMPERATURE` comes from `homeassistant.const`, which is not deprecated.
"""

ATTR_CURRENT_HUMIDITY = "current_humidity"
ATTR_CURRENT_TEMPERATURE = "current_temperature"
ATTR_FAN_MODE = "fan_mode"
ATTR_FAN_MODES = "fan_modes"
ATTR_HUMIDITY = "humidity"
ATTR_HVAC_ACTION = "hvac_action"
ATTR_HVAC_MODE = "hvac_mode"
ATTR_HVAC_MODES = "hvac_modes"
ATTR_MAX_HUMIDITY = "max_humidity"
ATTR_MAX_TEMP = "max_temp"
ATTR_MIN_HUMIDITY = "min_humidity"
ATTR_MIN_TEMP = "min_temp"
ATTR_PRESET_MODE = "preset_mode"
ATTR_PRESET_MODES = "preset_modes"
ATTR_SWING_HORIZONTAL_MODE = "swing_horizontal_mode"
ATTR_SWING_HORIZONTAL_MODES = "swing_horizontal_modes"
ATTR_SWING_MODE = "swing_mode"
ATTR_SWING_MODES = "swing_modes"
ATTR_TARGET_HUMIDITY_STEP = "target_humidity_step"
ATTR_TARGET_TEMP_HIGH = "target_temp_high"
ATTR_TARGET_TEMP_LOW = "target_temp_low"
ATTR_TARGET_TEMP_STEP = "target_temp_step"

SERVICE_SET_FAN_MODE = "set_fan_mode"
SERVICE_SET_HUMIDITY = "set_humidity"
SERVICE_SET_HVAC_MODE = "set_hvac_mode"
SERVICE_SET_PRESET_MODE = "set_preset_mode"
SERVICE_SET_SWING_HORIZONTAL_MODE = "set_swing_horizontal_mode"
SERVICE_SET_SWING_MODE = "set_swing_mode"
SERVICE_SET_TEMPERATURE = "set_temperature"
