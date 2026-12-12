"""Config flow and options flow for Trợ lý gia đình AI."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_CACHE_MAX_DAYS,
    CONF_ENABLE_PANEL,
    CONF_SHOW_ALMANAC_DETAILS,
    CONF_SIDEBAR_TITLE,
    CONF_TIMEZONE,
    DEFAULT_CACHE_MAX_DAYS,
    DEFAULT_ENABLE_PANEL,
    DEFAULT_SIDEBAR_TITLE,
    DEFAULT_TIMEZONE,
    DOMAIN,
    NAME,
)


def _build_user_schema(defaults: dict[str, Any]) -> vol.Schema:
    """Build initial setup schema."""
    return vol.Schema(
        {
            vol.Required(
                CONF_TIMEZONE,
                default=defaults.get(CONF_TIMEZONE, DEFAULT_TIMEZONE),
            ): str,
            vol.Required(
                CONF_ENABLE_PANEL,
                default=defaults.get(CONF_ENABLE_PANEL, DEFAULT_ENABLE_PANEL),
            ): bool,
            vol.Required(
                CONF_SIDEBAR_TITLE,
                default=defaults.get(CONF_SIDEBAR_TITLE, DEFAULT_SIDEBAR_TITLE),
            ): str,
        }
    )


def _build_options_schema(defaults: dict[str, Any]) -> vol.Schema:
    """Build options flow schema."""
    return vol.Schema(
        {
            vol.Required(
                CONF_ENABLE_PANEL,
                default=defaults.get(CONF_ENABLE_PANEL, DEFAULT_ENABLE_PANEL),
            ): bool,
            vol.Required(
                CONF_SIDEBAR_TITLE,
                default=defaults.get(CONF_SIDEBAR_TITLE, DEFAULT_SIDEBAR_TITLE),
            ): str,
            vol.Required(
                CONF_SHOW_ALMANAC_DETAILS,
                default=defaults.get(CONF_SHOW_ALMANAC_DETAILS, True),
            ): bool,
            vol.Required(
                CONF_CACHE_MAX_DAYS,
                default=defaults.get(CONF_CACHE_MAX_DAYS, DEFAULT_CACHE_MAX_DAYS),
            ): vol.All(vol.Coerce(int), vol.Range(min=30, max=730)),
        }
    )


class HaFamilyAIConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Trợ lý gia đình AI."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle the initial configuration step."""
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()

        errors: dict[str, str] = {}
        if user_input is not None:
            sidebar_title = str(user_input.get(CONF_SIDEBAR_TITLE, "")).strip()
            if not sidebar_title:
                errors[CONF_SIDEBAR_TITLE] = "invalid_title"
            else:
                user_input[CONF_SIDEBAR_TITLE] = sidebar_title
                return self.async_create_entry(
                    title=NAME,
                    data={
                        CONF_TIMEZONE: user_input[CONF_TIMEZONE],
                    },
                    options={
                        CONF_ENABLE_PANEL: user_input[CONF_ENABLE_PANEL],
                        CONF_SIDEBAR_TITLE: sidebar_title,
                        CONF_SHOW_ALMANAC_DETAILS: True,
                        CONF_CACHE_MAX_DAYS: DEFAULT_CACHE_MAX_DAYS,
                    },
                )

        defaults = {
            CONF_TIMEZONE: self.hass.config.time_zone or DEFAULT_TIMEZONE,
            CONF_ENABLE_PANEL: DEFAULT_ENABLE_PANEL,
            CONF_SIDEBAR_TITLE: DEFAULT_SIDEBAR_TITLE,
        }
        return self.async_show_form(
            step_id="user",
            data_schema=_build_user_schema(defaults),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> HaFamilyAIOptionsFlow:
        """Return the options flow handler (uses HA-managed config_entry property)."""
        return HaFamilyAIOptionsFlow()


class HaFamilyAIOptionsFlow(config_entries.OptionsFlow):
    """Handle options flow for Trợ lý gia đình AI without deprecated init override."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage integration options."""
        errors: dict[str, str] = {}
        if user_input is not None:
            sidebar_title = str(user_input.get(CONF_SIDEBAR_TITLE, "")).strip()
            if not sidebar_title:
                errors[CONF_SIDEBAR_TITLE] = "invalid_title"
            else:
                user_input[CONF_SIDEBAR_TITLE] = sidebar_title
                return self.async_create_entry(title="", data=user_input)

        current = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(
            step_id="init",
            data_schema=_build_options_schema(current),
            errors=errors,
        )
