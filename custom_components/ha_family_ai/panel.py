"""Frontend panel registration for HA Family AI."""

from __future__ import annotations

from pathlib import Path
import asyncio
import hashlib

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant

from .const import (
    DOMAIN,
    PANEL_COMPONENT_NAME,
    PANEL_ICON,
    PANEL_TITLE,
    PANEL_URL_PATH,
    STATIC_URL_BASE,
    VERSION,
)

_DATA_STATIC_REGISTERED = f"{DOMAIN}_static_registered"
_DATA_PANEL_REGISTERED = f"{DOMAIN}_panel_registered"


async def async_register_panel(
    hass: HomeAssistant,
    *,
    sidebar_title: str = PANEL_TITLE,
) -> None:
    """Register static frontend assets and sidebar custom panel."""
    www_dir = Path(__file__).parent / "www"
    if not hass.data.get(_DATA_STATIC_REGISTERED):
        await hass.http.async_register_static_paths(
            [
                StaticPathConfig(
                    url_path=STATIC_URL_BASE,
                    path=str(www_dir),
                    cache_headers=False,
                )
            ]
        )
        hass.data[_DATA_STATIC_REGISTERED] = True

    if hass.data.get(_DATA_PANEL_REGISTERED):
        frontend.async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
        hass.data[_DATA_PANEL_REGISTERED] = False

    panel_file = www_dir / "ha-family-ai-panel.js"
    def _read_bundle_tag() -> str:
        try:
            return hashlib.sha256(panel_file.read_bytes()).hexdigest()[:8]
        except OSError:
            return "0"

    bundle_tag = await asyncio.to_thread(_read_bundle_tag)

    await panel_custom.async_register_panel(
        hass,
        webcomponent_name=PANEL_COMPONENT_NAME,
        frontend_url_path=PANEL_URL_PATH,
        sidebar_title=sidebar_title,
        sidebar_icon=PANEL_ICON,
        module_url=f"{STATIC_URL_BASE}/ha-family-ai-panel.js?v={VERSION}-{bundle_tag}",
        require_admin=False,
    )
    hass.data[_DATA_PANEL_REGISTERED] = True


def async_unregister_panel(hass: HomeAssistant) -> None:
    """Remove custom panel if currently registered."""
    if hass.data.get(_DATA_PANEL_REGISTERED):
        frontend.async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
        hass.data[_DATA_PANEL_REGISTERED] = False
