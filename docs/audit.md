---
description: Audit a UniFi configuration with Claude in one read-only pass. WiFi channels, backups, open ports, DNS, double NAT, network separation and more.
---

# Audit your network

Ask: "Audit my UniFi configuration."

A script reads your configuration, changes nothing, and sorts its findings. Claude then asks what it needs to know, links the causes and explains the fixes.

## What it checks

| To fix or check | Optional |
|---|---|
| Devices offline | One network shared by computers and smart devices |
| Access points on the same 5 GHz channels | WPA2 instead of WPA2/WPA3 |
| 2.4 GHz set too wide | Intrusion prevention switched off |
| WiFi that often repeats data | Ports open from the internet, custom firewall rules |
| Unstable or slow internet line | Double NAT, when you use a VPN or open ports |
| Old backup | A single local DNS server |
| Local DNS server missing | Available updates |

**Optional means optional.** Many good home networks have several of these. A check without data is reported as not checked, never as fine.

## Console not reachable

If your console does not answer through Site Manager, the audit checks whether the UniFi cloud has an outage, then whether the console is disconnected and since when, and tells you what to check.

## Slow WiFi

Ask: "Measure my WiFi live." The script measures four times in about 45 seconds, to tell a lasting problem from a short peak. It covers access points, not the signal of each device, so tell Claude where you are and what is slow.

## Run it yourself

From a copy of the repository, with `UNIFI_API_KEY` set:

```sh
python3 skills/unifi/audit.py --live
```

The report has no passwords, but it does contain device names and addresses. Remove them before you share it.
