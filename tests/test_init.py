"""Test the Posten integration."""
import datetime
import subprocess
import sys

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from custom_components.posten.const import DOMAIN

from .conftest import API_URL

DATES = ["2026-12-29", "2026-12-31", "2027-01-05"]

pytestmark = [pytest.mark.usefixtures("oslo")]


@pytest.fixture(autouse=True)
def _now(freezer):
    freezer.move_to("2026-12-27T12:00:00+01:00")


async def _setup(hass, entry, aioclient_mock, **response):
    aioclient_mock.get(API_URL, **response)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def _state(hass, entry, domain, suffix=""):
    entity_id = er.async_get(hass).async_get_entity_id(
        domain, DOMAIN, f"{entry.entry_id}{suffix}"
    )
    assert entity_id
    return hass.states.get(entity_id)


async def test_states(hass, entry, aioclient_mock):
    """Unique IDs and states are the same as in 0.2.1."""
    await _setup(hass, entry, aioclient_mock, json={"delivery_dates": DATES})

    assert entry.state is ConfigEntryState.LOADED
    assert _state(hass, entry, "sensor").state == str(DATES)
    assert _state(hass, entry, "sensor", "-next").state == "2026-12-29"
    assert _state(hass, entry, "sensor", "-next-relative").state == "Tirsdag"
    assert _state(hass, entry, "binary_sensor").state == "off"
    calendar = _state(hass, entry, "calendar")
    assert calendar.state == "off"
    assert calendar.attributes["start_time"] == "2026-12-29 00:00:00"


async def test_no_deprecation_warnings(hass, entry, aioclient_mock, caplog):
    """Nothing in the integration is reported as deprecated."""
    await _setup(hass, entry, aioclient_mock, json={"delivery_dates": DATES})
    assert "deprecated" not in caplog.text.lower()


def test_no_deprecated_constants():
    """Importing the modules uses no constant that Home Assistant will remove.

    Home Assistant reports each constant once per process, hence the new one.
    """
    modules = ("api", "binary_sensor", "calendar", "config_flow", "entity", "sensor")
    imports = "; ".join(f"import custom_components.posten.{name}" for name in modules)
    result = subprocess.run(
        [sys.executable, "-c", f"import logging; logging.basicConfig(); {imports}"],
        capture_output=True,
        check=True,
        text=True,
    )
    assert "deprecated constant" not in result.stderr


async def test_no_delivery_dates(hass, entry, aioclient_mock):
    """An empty list gives unknown, not an error."""
    await _setup(hass, entry, aioclient_mock, json={"delivery_dates": []})

    assert entry.state is ConfigEntryState.LOADED
    assert _state(hass, entry, "sensor", "-next").state == "unknown"
    assert _state(hass, entry, "sensor", "-next-relative").state == "unknown"
    assert _state(hass, entry, "binary_sensor").state == "off"


@pytest.mark.parametrize(
    "response", [{"status": 500}, {"text": "<html>"}, {"json": ["2026-12-29"]}]
)
async def test_bad_response_retries(hass, entry, aioclient_mock, response):
    """A bad answer from Posten makes Home Assistant try again later."""
    await _setup(hass, entry, aioclient_mock, **response)
    assert entry.state is ConfigEntryState.SETUP_RETRY


async def test_changed_options_reload(hass, entry, aioclient_mock):
    """Changing the options reloads the entry without a restart."""
    await _setup(hass, entry, aioclient_mock, json={"delivery_dates": DATES})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        result["flow_id"], {"binary_sensor": False, "calendar": True, "sensor": True}
    )
    await hass.async_block_till_done()

    assert entry.state is ConfigEntryState.LOADED
    assert _state(hass, entry, "sensor", "-next").state == "2026-12-29"
    assert _state(hass, entry, "binary_sensor").state == "unavailable"


@pytest.mark.parametrize(
    ("day", "expected"),
    [("2026-12-29", 1), ("2026-12-30", 0), ("2026-12-31", 1)],
)
async def test_calendar_uses_local_days(hass, entry, aioclient_mock, day, expected):
    """A local day returns only the delivery on that day."""
    await _setup(hass, entry, aioclient_mock, json={"delivery_dates": DATES})
    calendar = _state(hass, entry, "calendar").entity_id
    start = dt_util.start_of_local_day(datetime.date.fromisoformat(day))
    response = await hass.services.async_call(
        "calendar",
        "get_events",
        {
            "entity_id": calendar,
            "start_date_time": start,
            "end_date_time": start + datetime.timedelta(days=1),
        },
        blocking=True,
        return_response=True,
    )
    assert len(response[calendar]["events"]) == expected


async def test_user_flow(hass, aioclient_mock):
    """The integration can be added, but only once per postal code."""
    aioclient_mock.get(API_URL, json={"delivery_dates": DATES})
    for expected in ("create_entry", "abort"):
        result = await hass.config_entries.flow.async_init(
            DOMAIN, context={"source": "user"}
        )
        result = await hass.config_entries.flow.async_configure(
            result["flow_id"], {"postalcode": "1555"}
        )
        assert result["type"] == expected
