"""Config flow for Tool Info."""

from __future__ import annotations

import json
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_MANUFACTURER,
    CONF_MODEL,
    CONF_SENSORS,
    CONF_SW_VERSION,
    CONF_TOOL_ID,
    CONF_TOOL_NAME,
    CONF_TOOLS,
    DEFAULT_MANUFACTURER,
    DEFAULT_MODEL,
    DOMAIN,
)

DEFAULT_TOOLS_JSON = json.dumps(
    [
        {
            "id": "trademe",
            "name": "Trade Me",
            "manufacturer": "Trade Me",
            "model": "Marketplace API",
            "sw_version": "v1",
            "sensors": {
                "status": "connected",
                "last_poll": "unknown",
                "sold_items_waiting": 0,
            },
        },
        {
            "id": "printify",
            "name": "Printify",
            "manufacturer": "Printify",
            "model": "Orders API",
            "sensors": {
                "status": "connected",
                "shop": "JwsoatLimited",
                "orders_today": 0,
            },
        },
    ],
    indent=2,
)


def _validate_tools(raw_json: str) -> tuple[list[dict[str, Any]] | None, str | None]:
    """Validate and normalize the tools JSON."""
    try:
        data = json.loads(raw_json)
    except json.JSONDecodeError:
        return None, "invalid_json"

    if not isinstance(data, list):
        return None, "invalid_tools"

    normalized: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for item in data:
        if not isinstance(item, dict):
            return None, "invalid_tools"

        tool_id = str(item.get(CONF_TOOL_ID, "")).strip()
        name = str(item.get(CONF_TOOL_NAME, "")).strip()
        sensors = item.get(CONF_SENSORS)

        if not tool_id or not name or tool_id in seen_ids:
            return None, "invalid_tools"
        if not isinstance(sensors, dict) or not sensors:
            return None, "invalid_sensors"

        cleaned_sensors: dict[str, Any] = {}
        for sensor_name, value in sensors.items():
            clean_name = str(sensor_name).strip()
            if not clean_name:
                return None, "invalid_sensors"
            cleaned_sensors[clean_name] = value

        seen_ids.add(tool_id)
        normalized.append(
            {
                CONF_TOOL_ID: tool_id,
                CONF_TOOL_NAME: name,
                CONF_MANUFACTURER: str(item.get(CONF_MANUFACTURER, DEFAULT_MANUFACTURER)).strip()
                or DEFAULT_MANUFACTURER,
                CONF_MODEL: str(item.get(CONF_MODEL, DEFAULT_MODEL)).strip() or DEFAULT_MODEL,
                CONF_SW_VERSION: str(item.get(CONF_SW_VERSION, "")).strip() or None,
                CONF_SENSORS: cleaned_sensors,
            }
        )

    if not normalized:
        return None, "invalid_tools"

    return normalized, None


class ToolInfoConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Tool Info."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if self._async_current_entries():
            return self.async_abort(reason="already_configured")

        if user_input is not None:
            tools, error = _validate_tools(user_input["tools_json"])
            if error:
                errors["base"] = error
            else:
                await self.async_set_unique_id(DOMAIN)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=user_input["name"],
                    data={CONF_TOOLS: tools},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required("name", default="Tool Info"): str,
                    vol.Required("tools_json", default=DEFAULT_TOOLS_JSON): str,
                }
            ),
            errors=errors,
        )
