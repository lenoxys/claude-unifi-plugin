---
description: Fix a UniFi WireGuard VPN that connects but does not reach home. Same subnet on both sides (192.168.1.0/24), double NAT, port 51820 and allowed IPs.
---

# Fix a VPN

Describe the problem to Claude, or follow this page. Never share a VPN configuration file or a screenshot that shows keys.

## It does not connect

Test on **mobile data, with WiFi off**. WireGuard shows "active" even when nothing answers, so look at the **latest handshake** and the **received data** in the app.

| Result | Meaning |
|---|---|
| Recent handshake, home devices answer | The VPN works |
| No handshake, nothing received | The server is not reached. Check double NAT, then the server address in the app |
| Recent handshake, home devices do not answer | Routing. Check the allowed IPs, then the next section |

**Double NAT:** if your UniFi gateway is behind your provider's router, that router must forward the VPN port to the gateway. For WireGuard, this is UDP 51820 by default.

**4G or 5G backup:** an incoming VPN often cannot work there, because many mobile providers block incoming connections.

## It works, except in some places

Your home and the place you visit probably use the same addresses, such as `192.168.1.0/24`. Your device then looks for your home machines on the local network.

### Workaround

In the VPN app, add each home machine to the allowed IPs as a single address, and keep what is already there:

```
192.168.1.20/32
```

Do not add your gateway: the local router often has the same address, and you could lose the connection. This usually works on computers. Test it on phones.

### Lasting fix

Give your home network an unusual range, such as `10.73.20.0/24`. This interrupts the whole network, so do it on site, with a fresh backup and mobile data at hand.

Ask Claude to help you prepare it. Above all, set UniFi switches and access points that have a static address to DHCP **before** the change. Otherwise they lose contact with the gateway.
