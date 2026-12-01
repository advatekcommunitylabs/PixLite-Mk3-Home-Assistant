---
title: Advatek PixLite Mk3
description: Monitor an Advatek PixLite Mk3 controller locally in Home Assistant.
ha_category:
  - Sensor
ha_release: "2027.1"
ha_iot_class: Local Polling
ha_config_flow: true
ha_codeowners:
  - '@SamAdvatek'
ha_domain: advatek_pixlite
ha_platforms:
  - sensor
ha_integration_type: device
---

The **Advatek PixLite Mk3** integration connects Home Assistant to [Advatek Lighting](https://www.advateklighting.com) controllers to monitor health, output measurements and playback status over the local network. Each controller has its own device and integration entry. Internet access is not required for controller communication.

PixLite controllers receive lighting data and drive connected pixels or lighting outputs. SHOWTime is Advatek's software for preparing and managing recorded lighting content for installations. This integration reads the controller's existing playback status; it does not create, upload or start SHOWTime scenes or playlists.

## Prerequisites

1. Check that the controller is a PixLite Mk3 advertising support for API v1.9.
2. Obtain its network address and the credentials of an enabled controller user. The operator account is sufficient for the reads used here.
3. Check that Home Assistant has a network route to the controller. For a direct connection, place them on the same subnet. An address reachable from a different computer is not necessarily reachable from Home Assistant.
4. For Advatek HTTPS, obtain the controller's IPv4 address and MAC address independently from its physical label.

The integration uses API-reported capabilities to select sensors. A4-S and E16-S firmware 3.15.0 have retained physical verification; other models and firmware are not covered by that verification.

{% include integrations/config_flow.md %}

{% configuration_basic %}
IP address or hostname:
  description: "Controller address without a scheme, path or port. Use a literal IPv4 address for Advatek HTTPS."
User type:
  description: "Select admin for Administrator or oper for Operator to match the controller account."
Password:
  description: "Password for the selected controller account. Leave empty only if that account has no password."
Use HTTPS:
  description: "Enable encrypted controller communication. Advatek HTTPS uses port 4443 by default."
Controller MAC:
  description: "For Advatek HTTPS, enter the MAC from the controller label. Colons, hyphens or no separators are accepted. Leave empty only for conventional certificate authority and hostname verification."
Port:
  description: "Enter 0 for the protocol default: HTTP 80 or HTTPS 4443. Set another port only if required by your network."
{% endconfiguration_basic %}

Add each controller separately. The controller MAC identifies the entry, so adding the same controller twice is prevented even if its address changes.

## Supported functionality

This initial integration provides sensors only. It does not send lighting commands or change network settings, configuration, firmware or media.

| Sensor | Availability | Enabled by default |
| --- | --- | --- |
| Temperature | Controller-reported temperature | Yes |
| Mode | Current controller operating mode | Yes |
| Bank voltage | One per reported input power bank | Yes |
| Output power status | One per pixel output when output power monitoring is supported | Yes |
| CPU usage | Controller CPU load | No |
| Input and output frame rate | Pixel input and output frame rates | No |
| Output current | One per output when output power monitoring is supported | No |
| Output voltage | One per output when output voltage monitoring is supported | No |
| Playback file | Existing playback file, when reported | No |
| Playlist item, item type and item file | Current playlist state, when reported | No |

Enable optional sensors from the device's entity list. Names and enabled states already chosen by a user are preserved. Health and power measurements are grouped as diagnostics. Scene and playlist labels omit the final `.scn` or `.pl` extension.

Voltage and current are converted from controller millivolts and milliamps to volts and amps. A supported measurement with no current value is shown as unknown. Sensors become unavailable if polling fails and recover after a successful poll.

## Data updates

One coordinator polls each loaded controller every 10 seconds and shares its snapshot across all enabled sensors. This interval provides useful playback and health status without polling separately for every entity. Measurements are not a real-time safety monitor or an electrical protection system. Unloading the entry removes the sensor subscriptions and stops its polling when there are no listeners.

## HTTPS

Advatek HTTPS checks the certificate path against the bundled, pinned Advatek root and compares the certificate identity with the independently supplied MAC before API data is sent. The API MAC is also checked during setup and before each poll. There is no automatic fallback to HTTP or option to disable verification.

If certificate validation fails, check the address, label MAC and Home Assistant clock. A trust, purpose or validity error requires correcting the certificate setup or contacting Advatek, rather than bypassing validation. HTTP provides no authenticated certificate identity and exposes controller traffic on the network.

## Known limitations

This sensor-only contribution does not include the separate custom beta's lighting, intensity, playback-control or media-browser platforms. ADAR discovery is not included. There is no automatic address discovery, reconfigure flow or reauthentication flow in this initial contribution. If connection settings change, remove the entry and add the same controller again. A different controller must have a separate entry.

## Removing the integration

{% include integrations/remove_device_service.md %}

Removing the entry stops Home Assistant monitoring for that controller. It does not reset the controller, alter its output or remove its recorded files. User-created dashboards and automations referencing removed entities may need to be updated.
