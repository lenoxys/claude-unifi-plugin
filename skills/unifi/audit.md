# Audit and live troubleshooting

Both are read-only. Propose fixes, and apply one only after the approval described in SKILL.md.

## Audit

Run `audit.py`, next to this file, with `python3`. It does the mechanical checks: offline devices, internet line, WiFi channels and retries, backup, updates, DNS, open ports, separation, intrusion prevention, double NAT. Do not repeat them by hand. If Python is missing, say so, and do a short health check with the `curl` calls of SKILL.md instead.

Then do what a script cannot:

- **Ask before you conclude.** Devices lost together may have been switched off on purpose. A port target that is not connected may be asleep.
- **Link causes.** An access point with many retries and one with a crowded channel are often the same problem.
- **Set priorities** for this user: what they would notice first, at most five things to fix. "Optional" items are choices, not faults, and common in a normal home.
- **Report "Not checked" items as not checked,** never as fine.
- **Explain in plain words, in the user's language.** Say what they would notice, then the setting to change.

## Live troubleshooting

1. **Offline devices:** follow `uplink.deviceId`. Several behind one device suggest that device; several on different branches at the same time suggest power.
2. **PoE device never seen:** look for ports with `poe.enabled: false` on its uplink switch.
3. **Slow WiFi:** run `audit.py --live`, which measures four times in 45 seconds, and compare the access points. The API has no signal strength per client: ask where the user is and which device is slow.
4. **Slow or dropping internet:** compare the 5-minute ISP metrics of today with the hourly ones. A constant loss with a latency of 0 is probably a gap in the measurement. Around 60 ms is normal on 4G.
5. **Unexplained reboot:** compare `uptimeSec` with the uptime of the PoE devices behind it. If they kept running, power was not lost.
6. **"Everything is down" while the line is up:** suspect DNS. A local server must be in `clients`; for a public one, see "Nothing opens" in [troubleshooting.md](troubleshooting.md).

This API does not show UPnP, SSH, multi-factor login or detailed logs, and cannot change radio channels: say so, and point to the UniFi interface.
