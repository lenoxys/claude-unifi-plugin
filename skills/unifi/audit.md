# Audit and live troubleshooting

Read-only: only GET requests. Propose fixes, and apply one only after the approval described in SKILL.md.

Mask `passphrase` and any other secret before output reaches the conversation. Fetch per-device details in parallel (at most 8 at a time): each connector call can take seconds.

## Audit

Collect `/v1/hosts`, `/v1/sites`, `/v1/devices` and both ISP metrics. Then, on the console: `/info`, and each network, WiFi broadcast, device and its latest statistics, plus `device-tags`, `clients`, `wans`, `firewall/zones`, `firewall/policies`, `vpn/servers`.

| Check | Where | Good practice |
|---|---|---|
| 5 GHz channels | device `interfaces.radios` | Neighbouring APs use different 80 MHz blocks: 36-48, 52-64, 100-112, 116-128. Channels 36, 40, 44 and 48 at 80 MHz are the same block |
| 2.4 GHz channels | same | 20 MHz wide, on 1, 6 or 11 |
| IoT and guest separation | WiFi `network`, network `vlanId` | Own VLAN and firewall zone. `"type":"NATIVE"` means the SSID shares the main LAN, whatever its name |
| WiFi security | WiFi `securityConfiguration` | WPA2/WPA3 for people; WPA2 is acceptable for IoT |
| APs broadcast the SSIDs | WiFi `broadcastingDeviceFilter`, `device-tags` | Every AP is in the tag, unless it only serves as a mesh bridge |
| Intrusion prevention | `/v1/sites` `statistics.gateway.ipsMode` | Enabled; start with detection only |
| Open ports | policies from zone External to Internal | Each target still exists in `clients` and is still wanted |
| Leftover rules | policies with `metadata.origin` `USER_DEFINED` | None that a later default already covers, none broader than needed |
| DNS | network `dnsServerIpAddressesOverride` | A local resolver needs a second one with the same filtering |
| Double NAT | WAN address in `/v1/hosts` `reportedState.wans` | A private address means that VPN and port forwards also depend on the ISP router |
| Backup and updates | `/v1/hosts` `latestBackupTime`, `reportedState.controllers` | Recent backup, no pending update |

## Live troubleshooting

1. **Offline devices:** compare `lastHeartbeatAt` in `statistics/latest`, and follow `uplink.deviceId`. Several lost within seconds on different branches suggest a shared power cause; several behind one device suggest that device. Ask first whether the user switched them off on purpose.
2. **PoE device never seen:** look for ports with `poe.enabled: false` on its uplink switch.
3. **Slow WiFi:** sample `txRetriesPct` 4 times, 15 seconds apart. Compare the APs with each other, then check the channels above. Report the range, not one value.
4. **Slow or dropping internet:** use the 5-minute ISP metrics for today and the hourly ones for history. A constant loss with a latency of 0 is probably a measurement fault, not an outage. 4G latency around 60 ms is normal.
5. **Unexplained reboot:** compare `uptimeSec` with the uptime of the PoE devices behind it. If they kept running, power was not lost.
6. **"Everything is down" while the WAN is up:** check that the DNS server from the network settings is in `clients`.

## Report

- Current faults first, then configuration by priority. For each: what was observed, why it matters, the fix.
- Keep observations apart from guesses. A device missing from `clients` may just be switched off.
- Ask before calling something a mistake if it could be deliberate, such as a VLAN that extends the ISP router's network.
- This API does not show UPnP, SSH, multi-factor login or detailed logs, and cannot change radio channels: say so, and point to the UniFi interface.
