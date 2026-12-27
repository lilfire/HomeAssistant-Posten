# Info

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]][license]

_Component to integrate with [posten][posten]._

**This component will set up the following platforms.**

| Platform | Description         |
| -------- | ------------------- |
| `sensor` | Show info from API. |
| `sensor_next` | Show the next delivery date. |
| `binary_sensor` | Show info from API as True or False based on mail. |

{% if not installed %}

## Installation

1. Click install.
1. In the HA UI go to "Configuration" -> "Integrations" click "+" and search for "Når kommer posten".

{% endif %}

## Configuration is done in the UI

<!---->

---

[posten]: https://posten.no
[commits-shield]: https://img.shields.io/github/commit-activity/y/lilfire/HomeAssistant-Posten.svg?style=for-the-badge
[commits]: https://github.com/lilfire/HomeAssistant-Posten/commits/main
[license]: https://github.com/lilfire/HomeAssistant-Posten/blob/main/LICENSE
[license-shield]: https://img.shields.io/github/license/lilfire/HomeAssistant-Posten.svg?style=for-the-badge
[releases-shield]: https://img.shields.io/github/release/lilfire/HomeAssistant-Posten.svg?style=for-the-badge
[releases]: https://github.com/lilfire/HomeAssistant-Posten/releases
