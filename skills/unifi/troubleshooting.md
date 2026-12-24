# Fixes by symptom

Taken from the official help center (help.ui.com) and checked in December 2026. The number is the article, to read with `kb.py` or to give as `https://help.ui.com/hc/en-us/articles/<number>`. "User report" marks advice from a forum, not from Ubiquiti: present it as such, after the official fixes.

Check with the API first, change one thing at a time, and note the old value. Most of these settings can only be changed in the UniFi interface: say where, and let the user do it.

## Console not reachable from Site Manager

`audit.py` says which case applies. By hand: `https://status.ui.com/api/v2/status.json` for an outage of the UniFi cloud, then `reportedState.state` and `lastConnectionStateChange` in `/v1/hosts`.

- **Not connected:** power, internet line, then, on the local network: Remote Management on, right time, working DNS, outgoing TCP 443 and 8883 not blocked. 115012240067
- **Connected, but no answer:** the Network application may be updating or restarting. Try again in a few minutes.

The local network keeps working without Site Manager: ask whether the internet works at home before you announce an outage.

## Nothing opens, but the line works (DNS)

Signs: every site fails on every device, while the provider's line is up and `ping 8.8.8.8` answers. Compare `nslookup ui.com` with `nslookup ui.com 8.8.8.8`: if only the second works, the configured DNS server is the cause.

- **DNS is set in up to three places:** Settings > Internet (the gateway), Settings > Networks (what devices receive), and inside a local filter such as Pi-hole or AdGuard, which asks another server. The API shows only the second: ask the user about the others.
- **Some public DNS services left a country** after court orders on sports piracy. They refuse requests that seem to come from there, so filters that rely on them fail too:

  | Service | No longer serves |
  |---|---|
  | Quad9 (9.9.9.9) | France since 24 November 2026 |
  | OpenDNS (208.67.222.222) | France and Portugal since June 2024, Belgium since 17 December 2026 |
  | Cloudflare (1.1.1.1) | Belgium from 2 January 2027 |

  From press articles read in December 2026. More may follow or return: say that the list may be out of date, and suggest the announcements of the service.
- **Fix:** the DNS of the provider is the safest choice, or a public one that serves the user's country. Ubiquiti suggests 1.1.1.1 or 8.8.8.8, without regard to this list. Quad9 and OpenDNS also blocked malicious sites: tell the user that this protection goes away. Two servers from two different companies avoid a full outage. 17484948645015
- Devices keep the old server until their address is renewed, up to 24 hours: reconnect or restart them.
- **A console without working DNS can disappear from Site Manager.** Its DNS settings are then out of reach of the API, so do not claim to know them. Guide the user on site: open the gateway at its local address (often 192.168.1.1) from a device on the home network, look at the DNS under Settings > Internet, and change it there.
- Claude itself needs DNS: on a computer at home it may stop working too. The user can continue on a phone with mobile data, or set 8.8.8.8 on that computer for the time of the repair.

## Internet slower than the subscription

1. Test with a cable. If the cable is fine and WiFi is not, go to the WiFi section.
2. **Smart Queues** caps the speed at the values entered in it. The articles recommend it only below about 250 to 300 Mbps. User report, confirmed: 75 Mbps on a 200 Mbps line, solved by turning it off. 12648661321367
3. **Port speed:** a port at 100 Mbps instead of 1000 usually means a damaged or badly seated cable. Reseat it, then replace it. 6949005136919
4. Intrusion prevention and Smart Queues can cost up to 30%, and PPPoE uses a lot of processor. Turning off intrusion prevention lowers security: do it only to compare, then decide with the user. 6949005136919

## WiFi slow or unstable

- **Signal**, read by the user in Client Devices or the WiFiman app: above -60 dBm excellent, down to -70 acceptable, below -80 unstable. "Experience: excellent" does not prove a good signal. 32064585817495
- High airtime with high interference: change channel. High airtime with low interference: too many devices or too much multicast. 32064585817495
- **WiFi disappears for 1 to 10 minutes on 5 GHz:** the access point may be on a DFS channel and have detected a radar. If it repeats, use a channel outside DFS. 15510834696599
- **A device is disconnected again and again at the edge of the house:** check Minimum RSSI on that access point. Set too high, it keeps removing the device. There is no value that suits everyone. 221321728
- **Access point linked by WiFi:** two hops at most, and a signal of at least -60 dBm to its parent. Do not enable Mesh Connect on a wired access point: it can create a loop. 115002262328

## A smart device will not join the WiFi

Create a separate WiFi for these devices: 2.4 GHz only, WPA2, PMF off, band steering off, fast roaming off, Multicast Enhancement off, or turn on the IoT option. WPA3 and mixed WPA2/WPA3 do not allow PMF to be turned off. Changing the main WiFi instead would affect every device. 23283660456599

If no device at all can join one WiFi, suspect its VLAN: it must be allowed on every switch port up to the gateway, and must not be the native network of the port of the access point. 9592924981911

**ESP32 devices (ESPHome, Tasmota) shown offline while still on the WiFi.** User reports, mixed results: first turn Multicast Enhancement off. For those that also use Bluetooth, a fixed minimum data rate of 11 or 12 Mbps instead of automatic solved it for one user, but another had drops again after two weeks. The help center advises automatic, and older devices may no longer connect: try it only on the WiFi for these devices, and put it back if nothing improves.

## AirPlay, Chromecast, printer or Sonos not found

- **Different networks:** Multicast DNS must be on for both networks. Then check that the firewall lets them talk. 12648701398807
- **Matter device that pairs, then stops responding,** with the hub on another network: Matter uses IPv6, and the two networks may have no IPv6 route between them. User report, one case: solved by giving both networks local IPv6 addresses. The simplest test is to put the hub and the device on the same network. IPv6 between networks also needs its own firewall rules.
- **Same network:** check Client Device Isolation on the WiFi. 18965560820247
- **Sonos:** a mix of wired and wireless speakers can create a loop that slows the whole network. Use all wired or all wireless, on one network, with SonosNet off when possible. 18930473041047

## Device offline, isolated or not adopted

- **Offline:** power light, then cable, then another port. A switch screen can stay dark for a few minutes after an update. 14177743124759
- **Offline after a change to ports or networks:** undo that change first. A static address or a management network that no longer matches the port is a common cause. 9592924981911
- **Isolated:** the access point lost the console but still works with its last settings. Undo recent changes, or bring a wireless one closer. Factory reset comes last. 16230412350487
- **"Managed by other":** it still belongs to an older installation. Restore a backup that contains it, let the owner reassign it in the mobile app, or factory-reset it and adopt it again. 205143490

A factory reset erases the settings of the device. Never suggest it first.

## Port forward does not work

Compare the WAN address of the gateway: 10.x, 172.16 to 172.31 or 192.168.x means another router is in front, and 100.64 to 100.127 usually means the provider shares the address. With another router, use bridge mode or forward the port there too. With a shared address, ask the provider for a public one. Also check UPnP, a second rule on the same port, and the firewall of the target machine. Test from outside the home. 235723207

## Backup line does not take over

The gateway tests three targets and changes line when two fail. A slow line that still answers does not trigger it. Traffic returns to the main line once it recovers. 360052548713

## Isolation between networks

Test it from a device on each network, above all after a move to zone-based firewalls: the migration keeps the old behavior but can leave redundant rules. Remove those one by one, after a backup. 28223082254743
