# Changelog

## 0.4.3 (2026-12-24)

- Privacy policy: what the plugin reads, which sites it contacts, what is kept and how to delete it.

## 0.4.2 (2026-12-24)

- The DNS warning now covers every service known to leave a country, with the dates: Quad9 (France), OpenDNS (France, Portugal, Belgium) and Cloudflare 1.1.1.1 (Belgium, from 2 January 2027).
- The DNS advice no longer suggests 1.1.1.1 to everyone.

## 0.4.1 (2026-12-24)

- When a console does not answer through Site Manager, the audit says why: outage of the UniFi cloud, console disconnected and since when, no answer from the Network application, or missing rights.
- DNS help when nothing opens although the line works. In France, the audit warns when a network uses Quad9 (9.9.9.9), which stopped serving the country on 24 November 2026.

## 0.4.0 (2026-12-24)

- Fixes by symptom: slow internet or WiFi, smart devices that will not join, AirPlay and Sonos, offline or unadopted devices, port forwards, backup line. A few tips come from forum users and are marked as such.
- Claude can search the official help center, help.ui.com, when it does not know. It reads visible text only and does not search forums, where anyone can hide instructions for an AI.
- The audit no longer reports a weekly cloud backup as old.

## 0.3.0 (2026-12-24)

- Everyday requests: who is connected, unknown devices, provider or WiFi, blocking a device on a schedule, restarting a PoE port. Blocking and PoE restart have not been tried on a real console yet.
- The audit is now a script, with an optional live WiFi measurement. It needs Python 3.9 or later.
- Confirmation prompt before a shell command that may change your network.
- VPN guide, including two places that use the same addresses.
- MIT license.

## 0.2.1 (2026-12-24)

- UniFi icon and trademark notice.

## 0.2.0 (2026-12-24)

- Configuration audit and live troubleshooting guide.

## 0.1.0 (2026-12-24)

- First version: read and manage a UniFi network through the official cloud API.
