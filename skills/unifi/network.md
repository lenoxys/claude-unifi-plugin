# VPN and overlapping networks

## The VPN does not connect

The API shows whether the VPN server is enabled, not whether a client reached it. A connected client may be missing from `clients`, so do not conclude from the list alone. WireGuard also shows "active" when nothing answers. Ask the user to check, **on mobile data with WiFi off**:

1. **Latest handshake** and **received data** in the WireGuard app.
2. Whether the gateway page opens at its local address.

| Result | Meaning |
|---|---|
| Recent handshake, page opens | The VPN works |
| No handshake, nothing received | The server is not reached. Behind another router (double NAT), that router must forward the VPN port to the WAN address of the UniFi gateway (UDP 51820 by default for WireGuard). Then check that the endpoint is the current public address |
| Recent handshake, page does not open | Routing: check that the client's allowed IPs contain the home network, then the next section |

On a 4G or 5G backup line, an incoming VPN often cannot work: many mobile providers block incoming connections, and the address changes.

Never ask for a VPN configuration file, a private key or a screenshot that shows keys.

## Both places use the same addresses

If home and the place visited both use, for example, 192.168.1.0/24, the device looks for home machines on the local network. The VPN server is not at fault.

**Workaround:** in the client's allowed IPs, add each home machine as a single address, such as `192.168.1.20/32`, and keep what is there. A single address wins over the local network. Do not add the gateway address: the router of the place visited often has the same one, and the connection can drop. This usually works on computers; test it on phones.

**Lasting fix:** give the home network an unusual range, such as `10.73.20.0/24`. This interrupts the whole network. Do it on site, with a fresh backup and access to https://unifi.ui.com over mobile data. Prepare:

- The day before, set the DHCP lease time to 60 seconds, so that devices take their new address within about a minute. Restore 86400 afterwards. (help.ui.com article 16602606163991)
- UniFi switches and access points with a static address: set them to DHCP **first**, or they lose contact with the gateway.
- Machines with an address set on the machine, and DHCP reservations. The API does not show either: look in the UniFi interface.
- DNS: set it to automatic during the change if a local machine provides it, and restore it after.
- Port forwards, network boot, home automation and every VPN client that contains an old address.
- The way back: note the old values of the network before you start.

Make this change alone. Create other networks, for example for smart devices, a few days later.
