"""Sensors for Tool Info."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType

from .const import (
    CONF_MANUFACTURER,
    CONF_MODEL,
    CONF_SENSORS,
    CONF_SW_VERSION,
    CONF_TOOL_ID,
    CONF_TOOL_NAME,
    CONF_TOOLS,
    DOMAIN,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Tool Info sensors from a config entry."""
    entities: list[ToolInfoSensor] = []

    for tool in entry.data[CONF_TOOLS]:
        for sensor_name, value in tool[CONF_SENSORS].items():
            entities.append(ToolInfoSensor(entry.entry_id, tool, sensor_name, value))

    async_add_entities(entities)


class ToolInfoSensor(SensorEntity):
    """A sensor belonging to a configured tool device."""

    _attr_has_entity_name = True

    def __init__(
        self,
        entry_id: str,
        tool: dict[str, Any],
        sensor_name: str,
        value: Any,
    ) -> None:
        """Initialize the sensor."""
        self._entry_id = entry_id
        self._tool = tool
        self._sensor_name = sensor_name
        self._value = value

        tool_id = tool[CONF_TOOL_ID]
        slug_sensor = _slug(sensor_name)
        self._attr_unique_id = f"{entry_id}_{tool_id}_{slug_sensor}"
        self._attr_translation_key = slug_sensor
        self._attr_name = _title(sensor_name)

    @property
    def native_value(self) -> StateType:
        """Return the sensor value."""
        if isinstance(self._value, bool):
            return "on" if self._value else "off"
        if isinstance(self._value, int | float | str) or self._value is None:
            return self._value
        return str(self._value)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return extra attributes for structured values."""
        if isinstance(self._value, dict):
            return self._value
        if isinstance(self._value, list):
            return {"items": self._value}
        return None

    @property
    def device_info(self) -> DeviceInfo:
        """Return device registry information for this tool."""
        device_info: DeviceInfo = {
            "identifiers": {(DOMAIN, self._tool[CONF_TOOL_ID])},
            "name": self._tool[CONF_TOOL_NAME],
            "manufacturer": self._tool[CONF_MANUFACTURER],
            "model": self._tool[CONF_MODEL],
        }
        if self._tool.get(CONF_SW_VERSION):
            device_info["sw_version"] = self._tool[CONF_SW_VERSION]
        return device_info


def _slug(value: str) -> str:
    """Return a Home Assistant friendly slug."""
    return "_".join("".join(ch.lower() if ch.isalnum() else " " for ch in value).split())


def _title(value: str) -> str:
    """Return a readable title."""
    return value.replace("_", " ").replace("-", " ").title()
