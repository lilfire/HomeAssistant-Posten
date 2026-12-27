"""Fixtures for the Posten tests."""
import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.posten.const import DOMAIN

API_URL = (
    "https://www.posten.no/levering-av-post/_/service/no.posten.website/delivery-days"
)


@pytest.fixture
async def oslo(hass):
    """Use the Norwegian time zone."""
    await hass.config.async_set_time_zone("Europe/Oslo")


@pytest.fixture
def entry(hass):
    """Return a config entry as version 0.2.1 stored it, without calendar option."""
    config_entry = MockConfigEntry(
        domain=DOMAIN,
        title="1555",
        data={"postalcode": "1555"},
        options={"binary_sensor": True, "sensor": True},
    )
    config_entry.add_to_hass(hass)
    return config_entry
