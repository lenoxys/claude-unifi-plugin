---
description: Ask Claude who is on your UniFi network, identify an unknown device, tell provider problems from WiFi problems, and block a device on a schedule.
---

# Everyday questions

Ask in your own words, in your own language. These are starting points.

## Who is on my network?

Claude lists the connected devices with their address, the access point or switch they use, and since when. It points out the ones worth identifying.

The API does not give the manufacturer, the signal strength or devices that are now disconnected. Modern phones also use a private address, which hides their maker.

## Is it my provider or my WiFi?

Claude compares the internet line over the last 24 hours with how often each access point has to send data again. A stable line and many repeats point to the WiFi.

## What is offline?

Devices lost at the same moment are grouped, because they often share one cause: a power strip, a switch, or you switching them off.

## Why does it not work?

Describe the symptom: "My smart plug will not join the WiFi", "No website opens but my line works", "AirPlay does not see my TV", "I pay for 1 Gbps and get 300", "My access point says Isolated". Claude checks your network, then uses fixes taken from the official help center, with links. If it does not know, it searches there.

## Changes

For these requests, Claude describes the change and waits for your approval.

- **"Block the tablet from 21:00 to 07:00."** A firewall rule with a schedule cuts its internet access, not its access to your local network. A phone that changes its private address can escape the rule.
- **"Restart the garden access point."**
- **"Restart the frozen camera."** This cuts and restores power on its switch port. You need to know which port it uses.
- **"Create a guest voucher."** This needs a network with a hotspot portal.

::: warning Not tried on a real console yet
Blocking a device and restarting a port follow UniFi's API documentation. Start with a device that does not matter, and check the result.
:::

## What it cannot do

The API cannot change WiFi channels, install updates, or show detailed logs. UniFi Protect is not covered. Claude tells you where to look in the UniFi interface.
